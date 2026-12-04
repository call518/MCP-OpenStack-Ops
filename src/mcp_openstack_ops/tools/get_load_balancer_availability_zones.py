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
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key


@mcp.tool()
async def get_load_balancer_availability_zones(limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """
    Get load balancer availability zones.
    
    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page

    Returns:
        JSON string containing availability zones information
    """
    limit, offset = page_bounds(limit, offset)
    try:
        logger.info("Getting load balancer availability zones")
        
        result = _get_load_balancer_availability_zones()
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
        
        paginate_key(response["result"], 'availability_zones', limit, offset, drop=('zone_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get availability zones - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
