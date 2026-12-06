"""Tool implementation for get_security_groups."""

import json
from datetime import datetime
from functools import partial

from anyio import to_thread

from ..connection import shared_items_scope
from ..functions import get_security_groups as _get_security_groups
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_security_groups(all_projects: bool = False, limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                              include_total_count: bool = False) -> str:
    """
    Get list of security groups with their rules.
    
    Functions:
    - Query security groups and their rule configurations
    - Display ingress and egress rules with protocols and ports
    - Show remote IP prefixes and security group references
    - Provide comprehensive network security information
    
    Use when the user asks about firewall rules or which security groups
    exist. Which groups a port uses is in get_network_ports; which groups an
    instance uses is in get_instance.

    Args:
        all_projects: If True, list every security group Neutron shows the
            credential in any project (like 'openstack security group list
            --all-projects'). Requires ALLOW_CROSS_PROJECT_READ=true on the
            server. Neutron returns only what the credential may see, so check
            scope.warning.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        List of security groups with detailed rules in JSON format.
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info("Fetching security groups")
        security_groups = await to_thread.run_sync(
            partial(_get_security_groups, all_projects=all_projects,
                    page=page))

        result = {
            "timestamp": datetime.now().isoformat(),
            "total_security_groups": len(security_groups),
            "security_groups": security_groups
        }
        if all_projects:
            result["scope"] = await to_thread.run_sync(
                partial(shared_items_scope, security_groups))

        paginate_key(result, 'security_groups', page, drop=('total_security_groups',))
        return json.dumps(result, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to fetch security groups - {e!s}"
        logger.error(error_msg)
        return error_msg
