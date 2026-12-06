"""Tool implementation for get_load_balancer_flavors."""

import json
from datetime import datetime

from ..functions import get_load_balancer_flavors as _get_load_balancer_flavors
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_load_balancer_flavors(limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                                    include_total_count: bool = False) -> str:
    """
    List Octavia load balancer flavors (like 'openstack loadbalancer flavor
    list'): the sizes or feature sets a new load balancer can be created with.

    Use when the user asks which load balancer flavors exist, for example
    before creating a load balancer. Compute flavors for instances are in
    get_flavors; Octavia provider drivers are in get_load_balancer_providers.
    Needs the Octavia service; when it is missing or the request fails,
    result.success is false with error.
    
    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        JSON string containing flavors information
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info("Getting load balancer flavors")
        
        result = _get_load_balancer_flavors(page=page)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
        
        paginate_key(response["result"], 'flavors', page, drop=('flavor_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get flavors - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
