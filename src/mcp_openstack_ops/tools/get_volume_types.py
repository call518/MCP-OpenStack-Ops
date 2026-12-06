"""Tool implementation for get_volume_types."""

import json
from datetime import datetime

from ..functions import get_volume_types as _get_volume_types
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_volume_types(limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                           include_total_count: bool = False) -> str:
    """
    Get list of volume types with their specifications.
    
    Functions:
    - Query volume types and their capabilities
    - Display extra specifications and backend configurations
    - Show public/private volume type settings
    - Provide storage backend information
    
    Use when user requests volume type information, storage backend queries, or volume creation planning.
    
    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        List of volume types with detailed specifications in JSON format.
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info("Fetching volume types")
        volume_types = _get_volume_types(page=page)
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "total_volume_types": len(volume_types),
            "volume_types": volume_types
        }
        
        paginate_key(result, 'volume_types', page, drop=('total_volume_types',))
        return json.dumps(result, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to fetch volume types - {e!s}"
        logger.error(error_msg)
        return error_msg
