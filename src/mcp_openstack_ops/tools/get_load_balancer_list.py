"""Tool implementation for get_load_balancer_list."""

import json
from datetime import datetime

from ..functions import get_load_balancer_list as _get_load_balancer_list
from ..mcp_main import (
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds


@mcp.tool()
async def get_load_balancer_list(
    limit: int = DEFAULT_PAGE_LIMIT,
    offset: int = 0,
    all_projects: bool = False
) -> str:
    """
    Retrieve comprehensive list of OpenStack load balancers with detailed information.
    
    Functions:
    - Lists all load balancers in the OpenStack cluster
    - Provides detailed load balancer information including VIP, vip_qos_policy_id, status, listeners
    - Supports pagination for large environments (limit/offset)
    - Shows listener count and basic listener information for each load balancer
    - Displays provisioning and operating status for troubleshooting
    
    Use when user requests:
    - "Show me all load balancers"
    - "List load balancers with details"
    - "What load balancers are available?"
    - "Show load balancer status"
    
    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page
        all_projects: If True, include every project the credential's Octavia
            policy allows (like 'openstack loadbalancer list' as an
            administrator); rows carry project_id and project_name. Requires
            ALLOW_CROSS_PROJECT_READ=true on the server. Octavia narrows an
            unauthorized request to the current project, so check
            result.scope.warning.
        
    Returns:
        One page of load balancers in result.load_balancers with the page
        fields count, total_count, limit, offset, has_next and next_offset
    """
    limit, offset = page_bounds(limit, offset)
    try:
        logger.info(f"Getting load balancer list (limit={limit}, offset={offset})")
        # The default call keeps its original arguments.
        cross_project = {'all_projects': True} if all_projects else {}
        result = _get_load_balancer_list(
            limit=limit,
            offset=offset,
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
