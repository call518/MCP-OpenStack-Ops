"""Tool implementation for get_domains."""

import json

from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.identity import set_domains as _query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_domains(domain_name: str = "", limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                      include_total_count: bool = False) -> str:
    """List Keystone domains subject to cloud policy, or show one domain.

    Use when the user asks which domains exist or about one domain's
    settings. Projects are in get_project_details, groups in
    get_identity_groups, users in get_user_list.

    Args:
        domain_name: Optional domain name or ID. When provided, show that
            domain; otherwise list domains.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
    """
    page = Page(limit, marker, include_total_count)
    if domain_name:
        return json.dumps(_query(action="show", domain_name=domain_name), indent=2)
    return json.dumps(paginate_key(_query(action="list", page=page), 'domains', page, drop=('count',)), indent=2)
