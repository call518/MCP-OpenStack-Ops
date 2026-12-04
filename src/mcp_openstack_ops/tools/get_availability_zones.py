"""Tool implementation for get_availability_zones."""

import json
from datetime import datetime

from ..functions import get_availability_zones as _get_availability_zones
from ..mcp_main import (
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_keys


@mcp.tool()
async def get_availability_zones(limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                                 include_total_count: bool = False) -> str:
    """
    List availability zones and their status
    
    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        JSON string with availability zones information
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info("Getting availability zones")
        
        zones_result = _get_availability_zones()
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "operation": "get_availability_zones",
            "result": zones_result
        }
        
        if isinstance(zones_result.get('availability_zones'), dict):
            paginate_keys(zones_result['availability_zones'],
                          ('compute', 'network', 'volume'), page)
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get availability zones - {e!s}"
        logger.error(error_msg)
        return error_msg
