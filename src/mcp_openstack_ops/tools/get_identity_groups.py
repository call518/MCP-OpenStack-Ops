"""Read-only Keystone group listing."""

import json

from ..functions import set_identity_groups
from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_identity_groups(group_name: str = "", domain_id: str = "default", limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                              include_total_count: bool = False) -> str:
    """List Keystone groups subject to cloud policy, or show one group.

    Use when the user asks which user groups exist. Users are in
    get_user_list; roles granted to users and groups on the project are in
    get_role_assignments.

    Args:
        group_name: Optional group name or ID. When provided, show that group;
            otherwise list groups.
        domain_id: Domain ID used to find group_name (default: 'default');
            ignored for the list.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
    """
    page = Page(limit, marker, include_total_count)
    if group_name:
        return json.dumps(set_identity_groups(
            action='show', group_name=group_name, domain_id=domain_id), indent=2)
    return json.dumps(paginate_key(set_identity_groups(action='list', page=page),
                                   'groups', page, drop=('count',)), indent=2)
