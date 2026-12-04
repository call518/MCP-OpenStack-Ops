"""Tool implementation for get_hypervisor_details."""

import json
from datetime import datetime

from ..functions import get_hypervisor_details as _get_hypervisor_details
from ..mcp_main import (
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key


@mcp.tool()
async def get_hypervisor_details(
    hypervisor_name: str = "all",
    limit: int = DEFAULT_PAGE_LIMIT,
    offset: int = 0,
) -> str:
    """
    Get detailed information about hypervisors
    
    Args:
        hypervisor_name: Name/ID of specific hypervisor or "all" for all hypervisors
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page
    
    Returns:
        JSON string with hypervisor details and statistics
    """
    limit, offset = page_bounds(limit, offset)
    try:
        logger.info(f"Getting hypervisor details for: {hypervisor_name}")
        
        hypervisor_result = _get_hypervisor_details(hypervisor_name=hypervisor_name)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "operation": "get_hypervisor_details",
            "parameters": {
                "hypervisor_name": hypervisor_name
            },
            "result": hypervisor_result
        }
        
        paginate_key(hypervisor_result, 'hypervisors', limit, offset, drop=())
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get hypervisor details - {e!s}"
        logger.error(error_msg)
        return error_msg
