"""Tool implementation for get_image_members."""

import json

from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.image import set_image_members as _query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_image_members(image_name: str, limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                            include_total_count: bool = False) -> str:
    """List the projects an image is shared with (Glance image members, like
    'openstack image member list').

    Use when the user asks who can use a shared image or whether a share was
    accepted. For the image's own properties and visibility, use
    get_image_detail_list.

    Returns JSON with image_id, image_name and members (member_id, image_id,
    status: pending, accepted or rejected, created_at, updated_at) plus the
    page fields. A failed listing returns success false with a message.

    Args:
        image_name: Image name or ID.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
    """
    page = Page(limit, marker, include_total_count)
    return json.dumps(paginate_key(_query(action="list", image_name=image_name, page=page), 'members', page, drop=('count',)), indent=2)
