"""Tool implementation for get_load_balancer_amphorae."""

import json
from datetime import datetime

from ..functions import get_load_balancer_amphorae as _get_load_balancer_amphorae
from ..mcp_main import (
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key


@mcp.tool()
async def get_load_balancer_amphorae(lb_name_or_id: str = "", limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """
    Get amphora instances for a load balancer or all amphorae.
    
    Args:
        lb_name_or_id: Optional load balancer name or ID. If empty, shows all amphorae.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page
    
    Returns:
        JSON string containing amphora information including compute instances and network details
    """
    limit, offset = page_bounds(limit, offset)
    try:
        logger.info(f"Getting amphorae for load balancer: {lb_name_or_id}")
        
        result = _get_load_balancer_amphorae(lb_name_or_id)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
        
        paginate_key(response["result"], 'amphorae', limit, offset, drop=('amphora_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get amphorae - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
