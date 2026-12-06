"""Tool implementation for get_load_balancer_providers."""

import json
from datetime import datetime

from ..functions import get_load_balancer_providers as _get_load_balancer_providers
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_load_balancer_providers(limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                                      include_total_count: bool = False) -> str:
    """
    List Octavia provider drivers (like 'openstack loadbalancer provider
    list'), such as amphora or ovn, with their descriptions.

    Use when the user asks which load balancer backends the cloud offers.
    For flavors built on those providers use get_load_balancer_flavors; for
    the amphora instances of the amphora provider use
    get_load_balancer_amphorae. Needs the Octavia service; when it is
    missing or the request fails, result.success is
    false with error.
    
    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        JSON string containing providers information
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info("Getting load balancer providers")
        
        result = _get_load_balancer_providers(page=page)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
        
        paginate_key(response["result"], 'providers', page, drop=('provider_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get providers - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
