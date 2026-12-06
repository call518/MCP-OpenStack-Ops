"""Tool implementation for get_server_volumes."""

import json
from datetime import datetime

from ..functions import get_server_volumes as _get_server_volumes
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..services.compute import find_server_by_name_or_id as _find_server


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_server_volumes(
    instance_name: str
) -> str:
    """
    List the Cinder volumes attached to one server in the current project
    (like 'openstack server volume list').

    Use when the user asks which volumes or devices a specific server uses.
    For all volumes of the project with their attachments, use
    get_volume_list; for the server itself, use get_instance.

    Args:
        instance_name: Name or ID of the server instance

    Returns:
        JSON with result: one row per attachment with volume_id, volume_name,
        device, size, status, volume_type, bootable, encrypted,
        attachment_id and attached_at (rows found through the volume side instead carry
        method "volume_fallback"). A row whose volume could not be read
        carries error. An unknown server returns 'Error: Server "<name>" not
        found'; a server without volumes returns an empty result.
    """
    try:
        logger.info(f"Getting volumes for server: {instance_name}")
        
        volumes_result = _get_server_volumes(instance_name=instance_name)
        
        # The volume lookup returns [] both for "no volumes" and for a server
        # that does not exist; distinguish the two explicitly.
        if not volumes_result and _find_server(instance_name) is None:
            return f'Error: Server "{instance_name}" not found'
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "operation": "get_server_volumes",
            "parameters": {
                "instance_name": instance_name
            },
            "result": volumes_result
        }
        
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get server volumes - {e!s}"
        logger.error(error_msg)
        return error_msg
