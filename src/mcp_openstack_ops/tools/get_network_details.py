"""Tool implementation for get_network_details."""

import json
from datetime import datetime
from functools import partial

from anyio import to_thread
from fastmcp.exceptions import ToolError

from ..connection import CrossProjectReadError, shared_items_scope
from ..functions import get_network_details as _get_network_details
from ..mcp_main import (
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key


@mcp.tool()
async def get_network_details(network_name: str = "all", all_projects: bool = False, limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """
    Provides detailed information for OpenStack networks and their subnets.
    
    Functions:
    - Query configuration information for specified network or all networks
    - Check subnet configuration and IP allocation status per network
    
    Use when user requests network or subnet information. For routers use
    get_routers, for security groups get_security_groups, for ports
    get_network_ports, and for a flat subnet list get_subnets.
    
    Args:
        network_name: Name of network to query or "all" for all networks (default: "all")
        all_projects: If True, list every network Neutron shows the credential
            in any project (like 'openstack network list' as an administrator);
            use only with network_name "all". Requires
            ALLOW_CROSS_PROJECT_READ=true on the server. Neutron returns only
            what the credential may see, so check scope.warning.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page

    Returns:
        Network detailed information in JSON format with networks and their subnets.
        Each network includes qos_policy_id (null when no QoS policy is attached).
    """
    limit, offset = page_bounds(limit, offset)
    if all_projects and network_name.lower() != "all":
        raise ToolError("get_network_details: all_projects=true lists every "
                        "network; omit network_name")
    try:
        logger.info(f"Fetching network details: {network_name}")
        # The default call keeps its original arguments.
        cross_project = {'all_projects': True} if all_projects else {}
        details = await to_thread.run_sync(
            partial(_get_network_details, network_name, **cross_project))
        if network_name.lower() != "all" and not details:
            # A specific lookup that matched nothing is an error, not an
            # empty inventory.
            return (f"Error: Network '{network_name}' not found or not "
                    "accessible in the current project")

        result = {
            "timestamp": datetime.now().isoformat(), 
            "requested_network": network_name,
            "network_details": details
        }
        if all_projects:
            result["scope"] = await to_thread.run_sync(
                partial(shared_items_scope, details))

        paginate_key(result, 'network_details', limit, offset, drop=())
        return json.dumps(result, indent=2, ensure_ascii=False)

    except CrossProjectReadError as error:
        raise ToolError(f"OpenStack query failed: get_network_details - {error}") from None
    except Exception as error:
        logger.error("get_network_details failed error_type=%s", type(error).__name__)
        raise ToolError("OpenStack query failed: get_network_details") from None
