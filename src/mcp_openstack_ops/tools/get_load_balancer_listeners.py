"""Tool implementation for get_load_balancer_listeners."""

import json
from datetime import datetime

from ..functions import get_load_balancer_listeners as _get_load_balancer_listeners
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_load_balancer_listeners(lb_name_or_id: str, limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                                      include_total_count: bool = False) -> str:
    """
    Get listeners for a specific OpenStack load balancer.
    
    Functions:
    - Lists all listeners attached to a load balancer
    - Shows listener protocols, ports, and configurations
    - Displays admin state and default pool associations
    - Provides creation and update timestamps
    
    Use when user requests:
    - "Show listeners for load balancer [name/id]"
    - "List load balancer listeners"
    - "What ports are configured on load balancer [name]?"
    - "Show listener configuration for [lb_name]"
    
    Args:
        lb_name_or_id: Load balancer name or ID
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
        
    Returns:
        JSON string containing listener details for the load balancer
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info(f"Getting listeners for load balancer: {lb_name_or_id}")
        result = _get_load_balancer_listeners(lb_name_or_id, page=page)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
        
        paginate_key(response["result"], 'listeners', page, drop=('listener_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get load balancer listeners - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
