"""Tool implementation for get_load_balancer_quotas."""

import json
from datetime import datetime

from ..functions import get_load_balancer_quotas as _get_load_balancer_quotas
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_load_balancer_quotas(project_id: str = "", limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                                   include_total_count: bool = False) -> str:
    """
    Show Octavia quotas (like 'openstack loadbalancer quota show/list'):
    load_balancer, listener, pool, health_monitor and member limits. -1 is
    Octavia's value for unlimited, but this tool also reports -1 when
    Octavia omits a field.

    Use when the user asks how many load balancer objects a project may
    create. Nova, Neutron and Cinder quotas are in get_quota. With
    project_id the result has quota; without it, quotas lists the entries
    Octavia returns, which OpenStack policy may limit. These are limits,
    not counts of existing objects. Needs the Octavia service; when it is
    missing or the request fails, result.success is
    false with error.
    
    Args:
        project_id: Optional project ID. If empty, shows quotas for all projects.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
    
    Returns:
        JSON string containing quota information
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info(f"Getting load balancer quotas for project: {project_id}")
        
        result = _get_load_balancer_quotas(project_id, page=page)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
        
        paginate_key(response["result"], 'quotas', page, drop=('quota_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get quotas - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
