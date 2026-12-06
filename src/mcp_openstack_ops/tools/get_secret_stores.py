"""Tool implementation for get_secret_stores."""

import json

from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.key_manager import get_secret_stores as _query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_secret_stores(limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                            include_total_count: bool = False) -> str:
    """List Barbican secret store backends. Only clouds that enable multiple
    secret store backends serve this API; others return an error.

    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
    """
    page = Page(limit, marker, include_total_count)
    return json.dumps(paginate_key(_query(), 'secret_stores', page,
                                   drop=('count',)), indent=2, default=str)
