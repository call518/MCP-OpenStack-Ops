"""Tool implementation for get_secret_orders."""

import json

from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page
from ..services.key_manager import get_secret_orders as _query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_secret_orders(order_id: str = "", limit: int = DEFAULT_PAGE_LIMIT,
                            marker: str = "",
                            include_total_count: bool = False) -> str:
    """List or show Barbican key-generation orders of the current project.

    An ACTIVE order points to the generated secret (key orders) or container
    (asymmetric orders) through secret_ref or container_ref.

    Args:
        order_id: Order ID or href to show one order. Empty lists orders.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; Barbican reports it without extra requests
    """
    page = Page(limit, marker, include_total_count)
    return json.dumps(_query(order_id=order_id, page=page),
                      indent=2, default=str)
