"""Tool implementation for get_load_balancer_l7_rules."""

import json
from datetime import datetime

from ..functions import get_load_balancer_l7_rules as _get_load_balancer_l7_rules
from ..mcp_main import (
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key


@mcp.tool()
async def get_load_balancer_l7_rules(policy_name_or_id: str, limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """
    Get L7 rules for a specific L7 policy.
    
    Args:
        policy_name_or_id: L7 policy name or ID (required)
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page
    
    Returns:
        JSON string containing L7 rules information including rule types, values, and conditions
    """
    limit, offset = page_bounds(limit, offset)
    try:
        logger.info(f"Getting L7 rules for policy: {policy_name_or_id}")
        
        result = _get_load_balancer_l7_rules(policy_name_or_id)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
        
        paginate_key(response["result"], 'l7_rules', limit, offset, drop=('rule_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get L7 rules - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
