"""Tool implementation for get_load_balancer_pools."""

import json
from datetime import datetime

from ..functions import get_load_balancer_pools as _get_load_balancer_pools
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page
from ..services.load_balancer import set_load_balancer_pool as _pool_query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_load_balancer_pools(listener_name_or_id: str = "",
                                  pool_name_or_id: str = "",
                                  limit: int = DEFAULT_PAGE_LIMIT,
                                  marker: str = "",
                                  include_total_count: bool = False) -> str:
    """
    Get load balancer pools, optionally filtered by listener, or show one pool.
    
    Functions:
    - Lists all pools or pools for a specific listener
    - Shows pool protocols, load balancing algorithms
    - Displays members in each pool with their status
    - Provides health monitor associations
    
    Use when user requests:
    - "Show all load balancer pools"
    - "List pools for listener [name/id]"
    - "What pools are configured on [listener_name]?"
    - "Show pool members and their status"
    
    Args:
        listener_name_or_id: Optional listener name or ID to filter pools
        pool_name_or_id: Optional pool name or ID. When provided, show that
            pool with provisioning_status, operating_status and its client
            certificate (tls_container_ref); listener_name_or_id is ignored.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        JSON string containing one page of pools (result.pools) with member
        information and the page fields count, limit, has_next and
        next_marker (and total_count on request)
    """
    page = Page(limit, marker, include_total_count)
    try:
        if pool_name_or_id:
            result = _pool_query(action="show", pool_name_or_id=pool_name_or_id)
            return json.dumps({"timestamp": datetime.now().isoformat(),
                               "result": result}, indent=2, ensure_ascii=False)
        logger.info(f"Getting load balancer pools (listener filter: {listener_name_or_id if listener_name_or_id else 'none'})")
        result = _get_load_balancer_pools(
            listener_name_or_id=listener_name_or_id if listener_name_or_id else None,
            page=page,
        )
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
        
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get load balancer pools - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
