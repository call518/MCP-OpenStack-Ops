"""Tool implementation for get_load_balancer_availability_zones."""

import json
from datetime import datetime

from ..functions import (
    get_load_balancer_availability_zones as _get_load_balancer_availability_zones,
)
from ..mcp_main import (
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool()
async def get_load_balancer_availability_zones(limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                                               include_total_count: bool = False) -> str:
    """
    Get load balancer availability zones.
    
    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        JSON string containing availability zones information
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info("Getting load balancer availability zones")
        
        result = _get_load_balancer_availability_zones(page=page)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
        
        paginate_key(response["result"], 'availability_zones', page, drop=('zone_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get availability zones - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
