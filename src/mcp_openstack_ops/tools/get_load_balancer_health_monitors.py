"""Tool implementation for get_load_balancer_health_monitors."""

import json
from datetime import datetime

from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_load_balancer_health_monitors(pool_name_or_id: str = "", limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                                            include_total_count: bool = False) -> str:
    """
    Get health monitors, optionally filtered by pool.

    Functions:
    - Lists all health monitors or monitors for a specific pool
    - Shows monitor types (HTTP, HTTPS, TCP, PING, UDP-CONNECT)
    - Displays health check intervals, timeouts, and retry settings
    - Provides HTTP-specific settings (method, URL path, expected codes)

    Use when user requests:
    - "Show all health monitors"
    - "List health monitors for pool [name/id]"
    - "What health checks are configured?"
    - "Show health monitor configuration"

    Args:
        pool_name_or_id: Optional pool name or ID to filter monitors (empty for all)
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
        
    Returns:
        JSON string containing health monitor details
    """
    page = Page(limit, marker, include_total_count)
    try:
        from ..functions import get_load_balancer_health_monitors
        
        result = get_load_balancer_health_monitors(pool_name_or_id, page=page)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "filter": pool_name_or_id if pool_name_or_id else "all monitors",
            "result": result
        }
        
        paginate_key(response["result"], 'health_monitors', page, drop=('monitor_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get health monitors - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
