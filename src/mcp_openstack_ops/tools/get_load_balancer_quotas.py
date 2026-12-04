"""Tool implementation for get_load_balancer_quotas."""

import json
from datetime import datetime

from ..functions import get_load_balancer_quotas as _get_load_balancer_quotas
from ..mcp_main import (
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key


@mcp.tool()
async def get_load_balancer_quotas(project_id: str = "", limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """
    Get load balancer quotas for a project or all projects.
    
    Args:
        project_id: Optional project ID. If empty, shows quotas for all projects.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page
    
    Returns:
        JSON string containing quota information
    """
    limit, offset = page_bounds(limit, offset)
    try:
        logger.info(f"Getting load balancer quotas for project: {project_id}")
        
        result = _get_load_balancer_quotas(project_id)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
        
        paginate_key(response["result"], 'quotas', limit, offset, drop=('quota_count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get quotas - {e!s}"
        logger.error(error_msg)
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "error": error_msg,
            "success": False
        }, indent=2)
