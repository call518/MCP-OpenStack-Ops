"""Tool implementation for get_image_members."""

import json

from ..mcp_main import mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.image import set_image_members as _query


@mcp.tool()
async def get_image_members(image_name: str, limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                            include_total_count: bool = False) -> str:
    """List member projects for an image.

    Args:
        image_name: Image name or ID.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
    """
    page = Page(limit, marker, include_total_count)
    return json.dumps(paginate_key(_query(action="list", image_name=image_name, page=page), 'members', page, drop=('count',)), indent=2)
