"""Tool implementation for get_floating_ip_pools."""

import json
from datetime import datetime

from ..functions import get_floating_ip_pools as _get_floating_ip_pools
from ..mcp_main import (
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key


@mcp.tool()
async def get_floating_ip_pools(limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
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
        offset: Items to skip; pass next_offset from the previous page

    Returns:
        List of floating IP pools with capacity information in JSON format.
    """
    limit, offset = page_bounds(limit, offset)
    try:
        result_data = _get_floating_ip_pools()
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "pools": result_data,
            "total_pools": len(result_data)
        }
        
        paginate_key(result, 'pools', limit, offset, drop=('total_pools',))
        return json.dumps(result, indent=2)
        
    except Exception as e:
        error_msg = f"Error: Failed to get floating IP pools - {e!s}"
        logger.error(error_msg)
        return error_msg
