"""Tool implementation for get_volume_transfers."""

import json

from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.storage import get_volume_transfers as _query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_volume_transfers(limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                               include_total_count: bool = False) -> str:
    """List current-project Cinder volume transfer requests without authorization keys.

    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
    """
    page = Page(limit, marker, include_total_count)
    return json.dumps(paginate_key(_query(page=page), 'transfers', page, drop=('count',)), indent=2)
