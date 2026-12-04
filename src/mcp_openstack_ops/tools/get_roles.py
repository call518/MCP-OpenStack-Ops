"""Tool implementation for get_roles."""

import json

from ..functions import set_roles as _query
from ..mcp_main import mcp
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key


@mcp.tool()
async def get_roles(limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """List Keystone roles (like 'openstack role list'), subject to cloud policy.

    For which users or groups hold a role on which project, use
    get_role_assignments.

    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page

    Returns:
        JSON with roles, each with id, name, description and domain_id.
    """
    limit, offset = page_bounds(limit, offset)
    return json.dumps(paginate_key(_query(action='list'), 'roles', limit, offset, drop=('count',)), indent=2)
