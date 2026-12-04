"""Tool implementation for get_secret_stores."""

import json

from ..mcp_main import mcp
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key
from ..services.key_manager import get_secret_stores as _query


@mcp.tool()
async def get_secret_stores(limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """List Barbican secret store backends. Only clouds that enable multiple
    secret store backends serve this API; others return an error.

    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page
    """
    limit, offset = page_bounds(limit, offset)
    return json.dumps(paginate_key(_query(), 'secret_stores', limit, offset,
                                   drop=('count',)), indent=2, default=str)
