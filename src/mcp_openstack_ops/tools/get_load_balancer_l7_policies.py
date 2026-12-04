"""Tool implementation for get_load_balancer_l7_policies."""

import json
from datetime import datetime

from ..functions import get_load_balancer_l7_policies as _get_load_balancer_l7_policies
from ..mcp_main import (
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key


@mcp.tool()
async def get_load_balancer_l7_policies(listener_name_or_id: str = "", limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """
    Get L7 policies for a listener or all L7 policies.
    
    Args:
        listener_name_or_id: Optional listener name or ID to filter policies. If empty, shows all policies.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page
    
    Returns:
        JSON string containing L7 policies information including policy details, actions, and rules
    """
    limit, offset = page_bounds(limit, offset)
    try:
        logger.info(f"Getting L7 policies for listener: {listener_name_or_id}")
        
        result = _get_load_balancer_l7_policies(listener_name_or_id)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
        
        paginate_key(response["result"], 'l7_policies', limit, offset, drop=('policy_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get L7 policies - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
