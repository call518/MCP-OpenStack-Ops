"""Tool implementation for get_volume_transfers."""

import json

from ..mcp_main import mcp
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key
from ..services.storage import get_volume_transfers as _query


@mcp.tool()
async def get_volume_transfers(limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """List current-project Cinder volume transfer requests without authorization keys.

    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page
    """
    limit, offset = page_bounds(limit, offset)
    return json.dumps(paginate_key(_query(), 'transfers', limit, offset, drop=('count',)), indent=2)
