"""Tool implementation for get_volume_snapshots."""

import json
from datetime import datetime

from fastmcp.exceptions import ToolError

from ..connection import CrossProjectReadError, cross_project_items_scope
from ..functions import get_volume_snapshots as _get_volume_snapshots
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.storage import CINDER_UNAVAILABLE


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_volume_snapshots(all_projects: bool = False, limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                               include_total_count: bool = False) -> str:
    """
    Get list of volume snapshots.
    
    Functions:
    - Query volume snapshots and their status
    - Display source volume information
    - Show snapshot creation and modification dates
    - Provide snapshot size and usage information
    
    Use when the user asks about Cinder volume snapshots. Volume backups are
    in get_volume_backups; image snapshots of instances are images, listed
    by get_image_detail_list.
    
    Args:
        all_projects: If True, include every project the credential's OpenStack
            policy allows (like 'openstack volume snapshot list --all-projects').
            Requires ALLOW_CROSS_PROJECT_READ=true on the server; a disabled or denied
            request is reported as an error, never as current-project results.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        List of volume snapshots with detailed information in JSON format.
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info("Fetching volume snapshots")
        snapshots = _get_volume_snapshots(all_projects=all_projects, page=page)
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "total_snapshots": len(snapshots),
            "snapshots": snapshots
        }
        
        if all_projects:
            result["scope"] = cross_project_items_scope(snapshots)
        
        paginate_key(result, 'snapshots', page, drop=('total_snapshots',))
        return json.dumps(result, indent=2, ensure_ascii=False)
        
    except CrossProjectReadError as error:
        raise ToolError(f"OpenStack query failed: get_volume_snapshots - {error}") from None
    except Exception as error:
        logger.error("get_volume_snapshots failed error_type=%s", type(error).__name__)
        # Keep upstream's redacted ToolError; only the explicit, endpoint-
        # redacted "Cinder not available" reason is added to it.
        if CINDER_UNAVAILABLE in str(error):
            raise ToolError(f"OpenStack query failed: get_volume_snapshots - {error}") from None
        raise ToolError("OpenStack query failed: get_volume_snapshots") from None
