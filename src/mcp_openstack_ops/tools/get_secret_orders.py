"""Tool implementation for get_secret_orders."""

import json

from ..mcp_main import mcp
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds
from ..services.key_manager import get_secret_orders as _query


@mcp.tool()
async def get_secret_orders(order_id: str = "", limit: int = DEFAULT_PAGE_LIMIT,
                            offset: int = 0) -> str:
    """List or show Barbican key-generation orders of the current project.

    An ACTIVE order points to the generated secret (key orders) or container
    (asymmetric orders) through secret_ref or container_ref.

    Args:
        order_id: Order ID or href to show one order. Empty lists orders.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page
    """
    limit, offset = page_bounds(limit, offset)
    return json.dumps(_query(order_id=order_id, limit=limit, offset=offset),
                      indent=2, default=str)
