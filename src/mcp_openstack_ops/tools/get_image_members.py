"""Tool implementation for get_image_members."""

import json

from ..mcp_main import mcp
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key
from ..services.image import set_image_members as _query


@mcp.tool()
async def get_image_members(image_name: str, limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """List member projects for an image.

    Args:
        image_name: Image name or ID.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page
    """
    limit, offset = page_bounds(limit, offset)
    return json.dumps(paginate_key(_query(action="list", image_name=image_name), 'members', limit, offset, drop=('count',)), indent=2)
