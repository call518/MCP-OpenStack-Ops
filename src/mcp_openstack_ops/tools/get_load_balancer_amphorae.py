"""Tool implementation for get_load_balancer_amphorae."""

import json
from datetime import datetime

from ..functions import get_load_balancer_amphorae as _get_load_balancer_amphorae
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_load_balancer_amphorae(lb_name_or_id: str = "", limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                                     include_total_count: bool = False) -> str:
    """
    List Octavia amphorae (the service VMs behind amphora-provider load
    balancers, like 'openstack loadbalancer amphora list') for one load
    balancer or all of them.

    Use when the user troubleshoots an amphora-based load balancer. For the
    load balancer's configuration use get_load_balancer_details; for its
    status tree use get_load_balancer_status. Cloud policy usually restricts
    the amphora API to administrators, and load balancers of other
    providers, such as ovn, have no amphorae.
    
    Args:
        lb_name_or_id: Optional load balancer name or ID. If empty, shows all amphorae.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
    
    Returns:
        JSON string containing amphora information including compute instances and network details
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info(f"Getting amphorae for load balancer: {lb_name_or_id}")
        
        result = _get_load_balancer_amphorae(lb_name_or_id, page=page)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
        
        paginate_key(response["result"], 'amphorae', page, drop=('amphora_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get amphorae - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
