"""Tool implementation for get_load_balancer_l7_policies."""

import json
from datetime import datetime

from ..functions import get_load_balancer_l7_policies as _get_load_balancer_l7_policies
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_load_balancer_l7_policies(listener_name_or_id: str = "", limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                                        include_total_count: bool = False) -> str:
    """
    List Octavia L7 policies (like 'openstack loadbalancer l7policy list'),
    for one listener or all listeners: id, name, description, listener_id,
    action (REDIRECT_TO_POOL, REDIRECT_TO_URL, REJECT, ...), position,
    redirect_pool_id, redirect_url, admin_state_up, provisioning_status and
    operating_status.

    Use when the user asks how a listener routes or rejects requests. The
    match conditions of one policy are in get_load_balancer_l7_rules; the
    listeners themselves are in get_load_balancer_listeners. An unknown
    listener, a missing Octavia service, or a failed request returns
    result.success false with a message.
    
    Args:
        listener_name_or_id: Optional listener name or ID to filter policies. If empty, shows all policies.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
    
    Returns:
        JSON string containing L7 policies information including policy details, actions, and rules
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info(f"Getting L7 policies for listener: {listener_name_or_id}")
        
        result = _get_load_balancer_l7_policies(listener_name_or_id, page=page)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
        
        paginate_key(response["result"], 'l7_policies', page, drop=('policy_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get L7 policies - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
