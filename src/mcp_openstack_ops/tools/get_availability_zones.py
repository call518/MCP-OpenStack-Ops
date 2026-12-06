"""Tool implementation for get_availability_zones."""

import json
from datetime import datetime

from ..functions import get_availability_zones as _get_availability_zones
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_keys


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_availability_zones(limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                                 include_total_count: bool = False) -> str:
    """
    List the availability zones of Nova (compute), Neutron (network) and
    Cinder (volume) in one call (like 'openstack availability zone list').

    Use when the user asks where instances, networks or volumes can be
    placed. Compute zones report available and hosts, network zones state
    and resource, volume zones available. Octavia's zones are in
    get_load_balancer_availability_zones. Each of the three lists is paged
    separately. A failure returns an "Error: ..." text.
    
    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        JSON string with availability zones information
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info("Getting availability zones")
        
        zones_result = _get_availability_zones()
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "operation": "get_availability_zones",
            "result": zones_result
        }
        
        if isinstance(zones_result.get('availability_zones'), dict):
            paginate_keys(zones_result['availability_zones'],
                          ('compute', 'network', 'volume'), page)
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get availability zones - {e!s}"
        logger.error(error_msg)
        return error_msg
