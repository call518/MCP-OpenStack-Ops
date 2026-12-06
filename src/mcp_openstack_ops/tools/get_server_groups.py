"""Tool implementation for get_server_groups."""

import json
from datetime import datetime

from ..connection import cross_project_items_scope
from ..functions import get_server_groups as _get_server_groups
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_server_groups(all_projects: bool = False, limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                            include_total_count: bool = False) -> str:
    """
    List Nova server groups (like 'openstack server group list --long'): id,
    name, policies (affinity, anti-affinity, soft-affinity,
    soft-anti-affinity), members (instance IDs), member_count, metadata,
    project_id, user_id, created_at and updated_at.

    Use when the user asks which instances are kept together or apart, or
    before placing an instance in a group. The member instances themselves
    are in get_instance. Without all_projects it lists the current
    project's groups. A failure returns an "Error: ..." text.

    Args:
        all_projects: If True, include every project the credential's OpenStack
            policy allows (like 'openstack server group list --all-projects');
            rows carry project_id and project_name. Requires
            ALLOW_CROSS_PROJECT_READ=true on the server; a disabled or denied
            request is reported as an error. Check scope.warning.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        JSON string with server groups information
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info("Getting server groups list")

        # The default call keeps its original arguments.
        groups_result = (_get_server_groups(all_projects=True, page=page)
                         if all_projects else _get_server_groups(page=page))

        response = {
            "timestamp": datetime.now().isoformat(),
            "operation": "get_server_groups",
            "result": {
                "server_groups_count": len(groups_result),
                "server_groups": groups_result
            }
        }
        if all_projects:
            response["result"]["scope"] = cross_project_items_scope(groups_result)

        paginate_key(response["result"], 'server_groups', page, drop=('server_groups_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get server groups - {e!s}"
        logger.error(error_msg)
        return error_msg
