"""Tool implementation for get_load_balancer_list."""

import json
from datetime import datetime

from ..functions import get_load_balancer_list as _get_load_balancer_list
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_load_balancer_list(
    limit: int = DEFAULT_PAGE_LIMIT,
    marker: str = "",
    include_total_count: bool = False,
    all_projects: bool = False
) -> str:
    """
    List the current project's Octavia load balancers, one page at a time
    (like 'openstack loadbalancer list'); all_projects=true widens it.

    Functions:
    - Lists the load balancers of the current project (or, with
      all_projects, of every project the credential may see)
    - Provides detailed load balancer information including VIP, vip_qos_policy_id, status, listeners
    - Supports pagination for large environments (limit/marker)
    - Shows listener count and basic listener information for each load balancer
    - Displays provisioning and operating status for troubleshooting
    
    Use when the user asks which load balancers exist. For one load
    balancer's listeners, pools, members and health monitors use
    get_load_balancer_details; for its live status tree and traffic
    statistics use get_load_balancer_status.
    
    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
        all_projects: If True, include every project the credential's Octavia
            policy allows (like 'openstack loadbalancer list' as an
            administrator); rows carry project_id and project_name. Requires
            ALLOW_CROSS_PROJECT_READ=true on the server. Octavia narrows an
            unauthorized request to the current project, so check
            result.scope.warning.
        
    Returns:
        One page of load balancers in result.load_balancers, read from
        Octavia as one page, with the page fields count, limit, has_next and
        next_marker (and total_count on request)
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info(f"Getting load balancer list (limit={page.limit}, marker={page.marker})")
        # The default call keeps its original arguments.
        cross_project = {'all_projects': True} if all_projects else {}
        result = _get_load_balancer_list(
            page=page,
            **cross_project
        )
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
        
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get load balancer list - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
