"""Tool implementation for get_roles."""

import json

from ..functions import set_roles as _query
from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_roles(limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                    include_total_count: bool = False) -> str:
    """List Keystone roles (like 'openstack role list'), subject to cloud policy.

    For which users or groups hold a role on which project, use
    get_role_assignments.

    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        JSON with roles, each with id, name, description and domain_id.
    """
    page = Page(limit, marker, include_total_count)
    return json.dumps(paginate_key(_query(action='list', page=page), 'roles', page, drop=('count',)), indent=2)
