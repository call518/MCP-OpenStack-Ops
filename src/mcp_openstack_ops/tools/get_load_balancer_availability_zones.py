"""Tool implementation for get_load_balancer_availability_zones."""

import json
from datetime import datetime

from ..functions import (
    get_load_balancer_availability_zones as _get_load_balancer_availability_zones,
)
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_load_balancer_availability_zones(limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                                               include_total_count: bool = False) -> str:
    """
    List Octavia availability zones (like 'openstack loadbalancer
    availabilityzone list'): name, description,
    availability_zone_profile_id and enabled.

    Use when the user asks where a load balancer can be placed. These are
    Octavia's own zones; Nova, Neutron and Cinder zones are in
    get_availability_zones. Needs the Octavia service; when it is missing or
    the request fails, result.success is
    false with error.
    
    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        JSON string containing availability zones information
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info("Getting load balancer availability zones")
        
        result = _get_load_balancer_availability_zones(page=page)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
        
        paginate_key(response["result"], 'availability_zones', page, drop=('zone_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get availability zones - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
