"""Tool implementation for get_load_balancer_l7_rules."""

import json
from datetime import datetime

from ..functions import get_load_balancer_l7_rules as _get_load_balancer_l7_rules
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_load_balancer_l7_rules(policy_name_or_id: str, limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                                     include_total_count: bool = False) -> str:
    """
    List the L7 rules of one Octavia L7 policy (like 'openstack
    loadbalancer l7rule list'): id, type, compare_type, key, value, invert,
    admin_state_up, provisioning_status and operating_status, plus the
    policy's id and name.

    Use when the user asks which requests an L7 policy matches. The policy's
    action and target are in get_load_balancer_l7_policies. An unknown
    policy, a missing Octavia service, or a failed request returns
    result.success false with a message.
    
    Args:
        policy_name_or_id: L7 policy name or ID (required)
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
    
    Returns:
        JSON string containing L7 rules information including rule types, values, and conditions
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info(f"Getting L7 rules for policy: {policy_name_or_id}")
        
        result = _get_load_balancer_l7_rules(policy_name_or_id, page=page)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
        
        paginate_key(response["result"], 'l7_rules', page, drop=('rule_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get L7 rules - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
