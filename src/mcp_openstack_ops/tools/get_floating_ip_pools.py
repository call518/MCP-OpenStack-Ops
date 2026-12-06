"""Tool implementation for get_floating_ip_pools."""

import json
from datetime import datetime

from ..functions import get_floating_ip_pools as _get_floating_ip_pools
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_floating_ip_pools(limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                                include_total_count: bool = False) -> str:
    """
    Get list of floating IP pools (external networks).
    
    Functions:
    - List all external networks that can provide floating IPs
    - Show available and used IP counts for each pool
    - Display network configuration for floating IP allocation
    - Provide pool capacity and utilization information
    
    Use when user requests:
    - "Show floating IP pools"
    - "List available floating IP networks"
    - "Check floating IP capacity"
    - "What external networks are available?"
    
    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        List of floating IP pools with capacity information in JSON format.
    """
    page = Page(limit, marker, include_total_count)
    try:
        result_data = _get_floating_ip_pools()
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "pools": result_data,
            "total_pools": len(result_data)
        }
        
        paginate_key(result, 'pools', page, drop=('total_pools',))
        return json.dumps(result, indent=2)
        
    except Exception as e:
        error_msg = f"Error: Failed to get floating IP pools - {e!s}"
        logger.error(error_msg)
        return error_msg
