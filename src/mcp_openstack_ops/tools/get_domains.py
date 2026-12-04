"""Tool implementation for get_domains."""

import json

from ..mcp_main import mcp
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key
from ..services.identity import set_domains as _query


@mcp.tool()
async def get_domains(domain_name: str = "", limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """List Keystone domains subject to cloud policy, or show one domain.

    Args:
        domain_name: Optional domain name or ID. When provided, show that
            domain; otherwise list domains.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page
    """
    limit, offset = page_bounds(limit, offset)
    if domain_name:
        return json.dumps(_query(action="show", domain_name=domain_name), indent=2)
    return json.dumps(paginate_key(_query(action="list"), 'domains', limit, offset, drop=('count',)), indent=2)
