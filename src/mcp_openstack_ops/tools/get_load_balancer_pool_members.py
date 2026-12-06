"""Tool implementation for get_load_balancer_pool_members."""

import json
from datetime import datetime

from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_load_balancer_pool_members(pool_name_or_id: str, limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                                         include_total_count: bool = False) -> str:
    """
    Get members for a specific OpenStack load balancer pool.

    Functions:
    - Lists all members in a specific pool
    - Shows member addresses, ports, weights, and health status
    - Displays member admin state and operational status
    - Provides monitor configuration for each member

    Use when user requests:
    - "Show members for pool [name/id]"
    - "List pool members"
    - "What members are in pool [name]?"
    - "Show pool member status"

    Args:
        pool_name_or_id: Pool name or ID to query members for
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
        
    Returns:
        JSON string containing member details for the pool
    """
    page = Page(limit, marker, include_total_count)
    try:
        from ..functions import get_load_balancer_pool_members
        
        result = get_load_balancer_pool_members(pool_name_or_id, page=page)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "pool": pool_name_or_id,
            "result": result
        }
        
        paginate_key(response["result"], 'members', page, drop=('member_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get pool members - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
