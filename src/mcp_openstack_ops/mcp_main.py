import argparse
import logging
import os
import sys
from typing import Any

from fastmcp import FastMCP
from fastmcp.server.auth import StaticTokenVerifier
from starlette.middleware import Middleware as ASGIMiddleware

from . import settings, user_connection

# Add the current directory to sys.path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Which actions OpenStack only accepts and finishes later, per operation name
# passed to handle_operation_result. An action is asynchronous when the state
# the API reports reaches its final value after the call returns. Every
# operation name a tool passes must be listed here (tests check this).
ASYNC_OPERATIONS: dict[str, dict[str, Any]] = {
    "Instance Management": {
        "async_actions": {"start", "stop", "restart", "reboot", "create", "delete",
                          "resize", "confirm_resize", "revert_resize", "rebuild",
                          "pause", "unpause", "suspend", "resume", "shelve",
                          "unshelve", "rescue", "unrescue", "snapshot"},
        "timing": "30-60 seconds",
        "verify_cmd": "Show instance status for {resource}",
    },
    "Server Backup Creation": {
        "async_actions": {"create"},
        "timing": "1-5 minutes",
        "verify_cmd": "Show the backup image by name with get_image_detail_list",
    },
    "Server Volume Management": {
        "async_actions": {"attach", "detach"},
        "timing": "10-60 seconds",
        "verify_cmd": "Show the volumes of {resource} with get_server_volumes",
    },
    "Server Network Management": {
        "async_actions": {"add_network", "remove_network", "add_port", "remove_port"},
        "timing": "10-30 seconds",
        "verify_cmd": "Show instance details for {resource}",
    },
    "Server Fixed IP Management": {
        "async_actions": {"add", "remove"},
        "timing": "10-30 seconds",
        "verify_cmd": "Show instance details for {resource}",
    },
    "Server Floating IP Management": {
        "async_actions": {"add", "remove"},
        "timing": "5-30 seconds",
        "verify_cmd": "Show the floating IP's status with get_floating_ips",
    },
    "Floating IP Management": {
        # Association changes the status from DOWN to ACTIVE later; the tool
        # decides per call, because create and set may also set a port.
        "async_actions": {"associate", "disassociate"},
        "timing": "5-30 seconds",
        "verify_cmd": "Show the floating IP's status with get_floating_ips",
    },
    "Server Migration Management": {
        "async_actions": {"migrate", "evacuate", "confirm", "revert", "abort",
                          "force_complete"},
        "timing": "minutes",
        "verify_cmd": "Show instance status for {resource} and get_server_migrations",
    },
    "Volume Management": {
        "async_actions": {"create", "delete", "extend", "attach", "detach",
                          "snapshot", "upload_to_image"},
        "timing": "10-30 seconds; upload_to_image can take minutes",
        "verify_cmd": "List all volumes",
    },
    "Snapshot Management": {
        "async_actions": {"create", "delete"},
        "timing": "10-60 seconds",
        "verify_cmd": "List volume snapshots with get_volume_snapshots",
    },
    "Heat Stack Management": {
        "async_actions": {"create", "update", "delete"},
        "timing": "2-10 minutes",
        "verify_cmd": "List all Heat stacks",
    },
    # These calls complete when the API returns. set_image create makes an
    # image record without data, which stays queued.
    "Image Management": {"async_actions": set()},
    "Flavor Management": {"async_actions": set()},
    "Project Management": {"async_actions": set()},
    "Server Group Management": {"async_actions": set()},
    "Network Management": {"async_actions": set()},
    "Quota Management": {"async_actions": set()},
    "Keypair Management": {"async_actions": set()},
    "Server Properties Management": {"async_actions": set()},
    "Server Security Group Management": {"async_actions": set()},
    # set_server_dump always reports that it is not implemented.
    "Server Dump Creation": {"async_actions": set()},
}


def handle_operation_result(result: dict[str, Any], operation_name: str,
                            details: dict[str, str] | None = None,
                            asynchronous: bool | None = None) -> str:
    """
    Handle operation results consistently across all MCP tools.
    
    Args:
        result: Result dictionary from core function
        operation_name: A key of ASYNC_OPERATIONS (e.g., "Instance Management")
        details: Additional details to include in error message (optional);
            details["Action"] selects the action in ASYNC_OPERATIONS
        asynchronous: Overrides the ASYNC_OPERATIONS decision when the action
            name alone does not decide it (optional)
    
    Returns:
        Success JSON or clear error message
    """
    # Check if result is None or empty
    if not result:
        error_response = f"❌ **{operation_name} Failed**\n\n**Error**: No response received from OpenStack API. The operation may have failed or timed out."
        
        if details:
            details_str = '\n'.join([f"**{k}**: {v}" for k, v in details.items()])
            error_response += f"\n\n{details_str}"
            error_response += "\n\n**Recommendation**: Please verify the operation status and try again if needed."
            
        return error_response
    
    # Check if operation failed and return clear error message
    if isinstance(result, dict) and result.get('success') is False:
        error_message = result.get('message', 'Unknown error occurred')
        
        error_response = f"❌ **{operation_name} Failed**\n\n**Error**: {error_message}"
        
        if details:
            details_str = '\n'.join([f"**{k}**: {v}" for k, v in details.items()])
            error_response += f"\n\n{details_str}"
            
        return error_response
    
    # Enhanced handling for successful operations with tool-specific async guidance
    if isinstance(result, dict) and result.get('success') is True:
        action = details.get('Action', 'operation') if details else 'operation'
        resource_name = (details.get('Instance') or details.get('Volume') or 
                        details.get('Network') or details.get('Stack') or 
                        details.get('Image') or details.get('Keypair') or 'resource') if details else 'resource'
        tool_config = ASYNC_OPERATIONS[operation_name]
        if asynchronous is None:
            asynchronous = action.lower() in tool_config["async_actions"]

        if asynchronous:
            if "message" in result:
                timing = tool_config.get("timing", "variable")
                verify_cmd = tool_config.get(
                    "verify_cmd", f"Check {operation_name.lower()} status"
                ).format(resource=resource_name)
                
                result["message"] += f"\n\n📋 Note: This is an asynchronous operation. The {action} command has been initiated successfully (expected completion: {timing}). You can verify the status using '{verify_cmd}'."
            
            result["operation_type"] = "asynchronous"
            result["verification_needed"] = True
        else:
            # For synchronous operations, just mark as completed
            result["operation_type"] = "synchronous"
            result["verification_needed"] = False
    
    # Return formatted JSON response
    try:
        return json.dumps(result, indent=2, ensure_ascii=False)
    except Exception as e:
        # Fallback for JSON serialization issues
        return f"Operation completed but response formatting failed: {e!s}"


import json

from .functions import (
    get_image_detail_list as _get_image_detail_list,
)
from .functions import (
    get_instance_by_name as _get_instance_by_name,
)
from .functions import (
    get_keypair_list as _get_keypair_list,
)
from .functions import (
    get_network_details as _get_network_details,
)
from .functions import (
    get_volume_list as _get_volume_list,
)
from .functions import (
    get_volume_snapshots as _get_volume_snapshots,
)

# Set up logging (initial level from env; may be overridden by --log-level)
logging.basicConfig(
    level=os.environ.get("MCP_LOG_LEVEL", "INFO"),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("OpenStackService")

# =============================================================================
# Authentication Setup
# =============================================================================

TRUTHY_VALUES = ("true", "1", "yes", "on")


def _parse_bool_env(value: str) -> bool:
    return value.strip().lower() in TRUTHY_VALUES


def _build_static_token_auth(secret_key: str) -> StaticTokenVerifier:
    tokens = {
        secret_key: {
            "client_id": "openstack-ops-client",
            "scopes": ["read", "write"],
        }
    }
    return StaticTokenVerifier(tokens=tokens)


# Initialize MCP instance once for decorator registration.
# Runtime authentication is configured in main() before mcp.run().
logger.info("Initializing MCP instance")
# Server instructions are sent in the MCP initialize response; clients such as
# Claude Code and Open WebUI add them to the model context. Keep them under
# 4,096 characters, the length Claude Code keeps.
SERVER_INSTRUCTIONS_PATH = os.path.join(os.path.dirname(__file__), "server_instructions.md")
with open(SERVER_INSTRUCTIONS_PATH, encoding="utf-8") as _instructions_file:
    SERVER_INSTRUCTIONS = _instructions_file.read().strip()
mcp = FastMCP("mcp-openstack-ops", instructions=SERVER_INSTRUCTIONS)
mcp.add_middleware(user_connection.UserAuditMiddleware())

# =============================================================================
# Safety Control Functions
# =============================================================================

def _get_resource_status_by_name(resource_type: str, resource_name: str) -> str:
    """Helper function to get current status of a resource by name."""
    try:
        if resource_type == "instance":
            instance_info = _get_instance_by_name(resource_name.strip())
            return instance_info.get('status', 'Unknown') if instance_info else 'Not Found'
        
        elif resource_type == "volume":
            volumes = _get_volume_list()
            for volume in volumes:
                if volume.get('name') == resource_name.strip():
                    return volume.get('status', 'Unknown')
            return 'Not Found'

        elif resource_type == "snapshot":
            snapshots = _get_volume_snapshots()
            if isinstance(snapshots, list):
                for snapshot in snapshots:
                    if snapshot.get('name') == resource_name.strip():
                        return snapshot.get('status', 'Unknown')
            return 'Not Found'
            
        elif resource_type == "image":
            images = _get_image_detail_list()
            if isinstance(images, list):
                for image in images:
                    if image.get('name') == resource_name.strip():
                        return image.get('status', 'Unknown')
            return 'Not Found'
        
        elif resource_type == "network":
            # Get network details from network listing
            network_info = _get_network_details(resource_name.strip())
            if isinstance(network_info, list) and network_info:
                return network_info[0].get('status', 'Unknown')
            return 'Not Found'
            
        elif resource_type == "keypair":
            keypairs = _get_keypair_list()
            if isinstance(keypairs, list):
                for keypair in keypairs:
                    if keypair.get('name') == resource_name.strip():
                        return 'Available'  # Keypairs don't have status, just exist or not
            return 'Not Found'
            
        else:
            return 'Unknown Resource Type'
            
    except Exception as e:
        return f'Status Check Failed: {e!s}'

def _is_modify_operation_allowed() -> bool:
    """Check if modify operations are allowed based on environment variable."""
    return os.environ.get("ALLOW_MODIFY_OPERATIONS", "false").lower() == "true"


def _read_action_error(action: str, read_tools: dict[str, str]) -> str | None:
    """Refuse a read action sent to a set_* tool and name the get_* tool for it.

    set_* tools only change resources; reads live in get_* tools, which stay
    registered when modifications are disabled.

    Args:
        action: The action the caller sent.
        read_tools: Read action name -> get_* tool that serves it.

    Returns:
        A JSON error string, or None when the action is not a read action.
    """
    target = read_tools.get((action or "").strip().lower())
    if target is None:
        return None
    return json.dumps({
        "success": False,
        "message": f'"{action}" is a read action; use {target}. '
                   "set_* tools only change resources.",
        "error": "READ_ACTION_USE_GET_TOOL",
    })

def conditional_tool(func):
    """
    Decorator that conditionally registers tools based on ALLOW_MODIFY_OPERATIONS setting.
    Modify operations are only registered when explicitly enabled.
    """
    if _is_modify_operation_allowed():
        return mcp.tool()(func)
    else:
        # Return the function without registering it as a tool
        return func

# get_* and search_* tools only read; clients see readOnlyHint=true. A hint,
# not a guard: ALLOW_MODIFY_OPERATIONS still decides whether set_* exist.
READ_ONLY_TOOL = {"readOnlyHint": True}


def rally_report_tool(func):
    """Register a read-only Rally report tool only when RALLY_REPORT_DIR is set.

    Like ALLOW_MODIFY_OPERATIONS, the server's environment at start decides;
    without the setting the server reads no files outside its configuration.
    """
    if settings.rally_report_dir():
        return mcp.tool(annotations=READ_ONLY_TOOL)(func)
    return func

from .tools import register_all_tools

# Register all MCP tool implementations
register_all_tools()

# =============================================================================
# Configuration Validation
# =============================================================================

def validate_config(transport_type: str, host: str, port: int) -> None:
    """Validates the configuration parameters."""
    if transport_type not in ["stdio", "streamable-http"]:
        raise ValueError(f"Invalid transport type: {transport_type}")
    
    if transport_type == "streamable-http":
        if not host:
            raise ValueError("Host is required for streamable-http transport")
        if not (1 <= port <= 65535):
            raise ValueError(f"Port must be between 1-65535, got: {port}")
    
    logger.info(f"Configuration validated for {transport_type} transport")


# =============================================================================
# Main Function
# =============================================================================

def main(argv: list[str] | None = None) -> None:
    """Main entry point for the MCP server."""
    
    parser = argparse.ArgumentParser(
        prog="mcp-openstack-ops", 
        description="MCP OpenStack Operations Server",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--log-level",
        dest="log_level",
        help="Logging level override (DEBUG, INFO, WARNING, ERROR, CRITICAL). Overrides MCP_LOG_LEVEL env if provided.",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
    )
    parser.add_argument(
        "--type",
        dest="transport_type",
        help="Transport type (stdio or streamable-http). Default: env FASTMCP_TYPE or stdio",
        choices=["stdio", "streamable-http"],
        default=None,
    )
    parser.add_argument(
        "--host",
        dest="host",
        help="Host address for streamable-http transport. Default: 127.0.0.1",
    )
    parser.add_argument(
        "--port",
        dest="port",
        type=int,
        help="Port number for streamable-http transport. Default: 8080",
    )
    auth_group = parser.add_mutually_exclusive_group()
    auth_group.add_argument(
        "--auth-enable",
        dest="auth_enable",
        action="store_true",
        default=None,
        help="Enable Bearer token authentication for streamable-http mode.",
    )
    auth_group.add_argument(
        "--auth-disable",
        dest="auth_enable",
        action="store_false",
        default=None,
        help="Disable Bearer token authentication for streamable-http mode.",
    )
    parser.add_argument(
        "--secret-key",
        dest="secret_key",
        help="Secret key for Bearer token authentication. Required when auth is enabled.",
    )
    parser.add_argument(
        "--multi-user", action="store_true",
        help="Use request-local Application Credentials (streamable-http only).",
    )
    
    # Allow future extension without breaking unknown args usage
    args = parser.parse_args(argv)

    # Determine log level: CLI arg > environment variable > default
    log_level = args.log_level or os.getenv("MCP_LOG_LEVEL", "INFO")
    
    # Set logging level
    logging.getLogger().setLevel(log_level)
    logger.setLevel(log_level)
    logging.getLogger("aiohttp.client").setLevel("WARNING")  # reduce noise at DEBUG
    
    if args.log_level:
        logger.info("Log level set via CLI to %s", args.log_level)
    elif os.getenv("MCP_LOG_LEVEL"):
        logger.info("Log level set via environment variable to %s", log_level)
    else:
        logger.info("Using default log level: %s", log_level)

    # Priority: command line args > environment variables > defaults
    # Transport type determination
    transport_type = args.transport_type or os.getenv("FASTMCP_TYPE", "stdio")
    
    # Host determination
    host = args.host or os.getenv("FASTMCP_HOST", "127.0.0.1")
    
    # Port determination (simplified)
    port = args.port or int(os.getenv("FASTMCP_PORT", "8080"))
    
    # Authentication setting determination
    if args.auth_enable is None:
        auth_enable = _parse_bool_env(os.getenv("REMOTE_AUTH_ENABLE", "false"))
    else:
        auth_enable = args.auth_enable
    secret_key = args.secret_key or os.getenv("REMOTE_SECRET_KEY", "")
    multi_user = args.multi_user or _parse_bool_env(os.getenv("MCP_MULTI_USER", "false"))
    try:
        settings.endpoint_source()
        settings.endpoint_interface()
    except ValueError as error:
        parser.error(str(error))
    if multi_user:
        protocol = os.getenv("OS_AUTH_PROTOCOL", "http").lower()
        allow_insecure_http = _parse_bool_env(
            os.getenv("MCP_MULTI_USER_ALLOW_INSECURE_HTTP", "false")
        )
        if transport_type != "streamable-http":
            parser.error("--multi-user requires streamable-http")
        if protocol != "https" and not (protocol == "http" and allow_insecure_http):
            parser.error("Multi-user mode requires OS_AUTH_PROTOCOL=https")
        if not os.getenv("OS_AUTH_HOST"):
            parser.error("Multi-user mode requires OS_AUTH_HOST")
        if log_level.upper() == "DEBUG":
            parser.error("Multi-user mode does not allow DEBUG credential wire logging")
        if protocol == "http":
            logger.warning(
                "INSECURE TEST MODE: Multi-user OpenStack credentials will be "
                "transmitted over HTTP. Never use this setting in production."
            )
    user_connection.configure(multi_user)
    
    # Validation for streamable-http mode with authentication
    if transport_type == "streamable-http":
        if auth_enable:
            if not secret_key:
                logger.error("ERROR: Authentication is enabled but no secret key provided.")
                logger.error("Please set REMOTE_SECRET_KEY environment variable or use --secret-key argument.")
                return
            logger.info("Bearer authentication enabled for streamable-http transport")
        elif not multi_user:
            logger.warning("WARNING: streamable-http mode without authentication enabled!")
            logger.warning("This server will accept requests without Bearer token verification.")
            logger.warning("Set REMOTE_AUTH_ENABLE=true and REMOTE_SECRET_KEY to enable authentication.")

    # Configure authentication provider before server startup.
    if auth_enable and not multi_user:
        mcp.auth = _build_static_token_auth(secret_key)
    else:
        mcp.auth = None

    # Execution based on transport mode
    if transport_type == "streamable-http":
        logger.info(f"Starting streamable-http server on {host}:{port}")
        if multi_user:
            mcp.run(
                transport="streamable-http", host=host, port=port,
                stateless_http=True, json_response=True,
                middleware=[ASGIMiddleware(
                    user_connection.UserConnectionMiddleware,
                    bearer_secret=secret_key if auth_enable else None,
                )],
            )
        else:
            mcp.run(
                transport="streamable-http", host=host, port=port,
                stateless_http=True,
            )
    else:
        logger.info("Starting stdio transport for local usage")
        mcp.run(transport='stdio')

if __name__ == "__main__":
    """Entrypoint for MCP server.

    Supports optional CLI arguments while remaining backward-compatible 
    with stdio launcher expectations.
    """
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Server shutdown requested by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Failed to start server: {e}")
        sys.exit(1)
