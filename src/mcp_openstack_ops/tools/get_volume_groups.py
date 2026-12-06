"""Tool implementation for get_volume_groups."""

import json

from fastmcp.exceptions import ToolError

from ..connection import CrossProjectReadError, require_cross_project_read
from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.storage import set_volume_groups as _query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_volume_groups(group_name: str = "", all_projects: bool = False, limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                            include_total_count: bool = False) -> str:
    """List current-project Cinder generic groups, or show one. Requires API
    microversion >= 3.13.

    Args:
        group_name: Optional group name or ID in the current project. When
            provided, show that group; otherwise list groups.
        all_projects: If True, include every project the credential's OpenStack
            policy allows (like 'openstack volume group list --all-projects');
            rows carry project_id and project_name. Requires
            ALLOW_CROSS_PROJECT_READ=true on the server. Cinder narrows an
            unauthorized request to the current project, so check scope.warning.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
    """
    page = Page(limit, marker, include_total_count)
    if group_name:
        if all_projects:
            raise ToolError("get_volume_groups: all_projects applies only to the list; "
                            "omit group_name")
        return json.dumps(_query(action="show", group_name=group_name), indent=2)
    if not all_projects:
        return json.dumps(paginate_key(_query(action="list", page=page), 'groups', page, drop=('count',)), indent=2)
    try:
        require_cross_project_read()
        return json.dumps(paginate_key(_query(action="list", all_projects=True, page=page), 'groups', page, drop=('count',)), indent=2)
    except CrossProjectReadError as error:
        raise ToolError(f"OpenStack query failed: get_volume_groups - {error}") from None
