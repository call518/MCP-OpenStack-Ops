"""Tool implementation for get_volume_list."""

import json
from datetime import datetime
from functools import partial

from anyio import to_thread
from fastmcp.exceptions import ToolError

from ..connection import CrossProjectReadError, cross_project_items_scope
from ..functions import get_volume_list as _get_volume_list
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.storage import CINDER_UNAVAILABLE


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_volume_list(all_projects: bool = False, limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                          include_total_count: bool = False) -> str:
    """
    Get list of all volumes with detailed information.
    
    Functions:
    - List all volumes in the project
    - Show volume status, size, and type information
    - Display attachment information for volumes
    - Provide detailed metadata for each volume
    
    Use when the user asks which volumes exist or about their state. For the
    volumes of one server use get_server_volumes; snapshots, backups and
    volume types are in get_volume_snapshots, get_volume_backups and
    get_volume_types.
    
    Args:
        all_projects: If True, include every project the credential's OpenStack
            policy allows (like 'openstack volume list --all-projects'). Requires
            ALLOW_CROSS_PROJECT_READ=true on the server; a disabled or denied
            request is reported as an error, never as current-project results.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        Detailed volume list in JSON format with volume information, attachments, and metadata.
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info("Fetching volume list")
        volumes = await to_thread.run_sync(partial(_get_volume_list, all_projects=all_projects,
                                                      page=page))
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "volumes": volumes,
            "count": len(volumes),
            "operation": "list_volumes"
        }
        
        if all_projects:
            response["scope"] = await to_thread.run_sync(
                partial(cross_project_items_scope, volumes))
        
        paginate_key(response, 'volumes', page, drop=('count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except CrossProjectReadError as error:
        raise ToolError(f"OpenStack query failed: get_volume_list - {error}") from None
    except Exception as error:
        logger.error("get_volume_list failed error_type=%s", type(error).__name__)
        # Keep upstream's redacted ToolError; only the explicit, endpoint-
        # redacted "Cinder not available" reason is added to it.
        if CINDER_UNAVAILABLE in str(error):
            raise ToolError(f"OpenStack query failed: get_volume_list - {error}") from None
        raise ToolError("OpenStack query failed: get_volume_list") from None
