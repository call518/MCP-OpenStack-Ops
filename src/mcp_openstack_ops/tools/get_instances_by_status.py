"""Tool implementation for get_instances_by_status."""

import json
from datetime import datetime
from functools import partial

from anyio import to_thread
from fastmcp.exceptions import ToolError

from ..connection import CrossProjectReadError
from ..functions import get_instances_by_status as _get_instances_by_status
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, page_fields_of
from ..services.compute import NOVA_SERVER_STATUSES


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_instances_by_status(status: str, all_projects: bool = False,
                                  limit: int = DEFAULT_PAGE_LIMIT,
                                  marker: str = "",
                                  include_total_count: bool = False) -> str:
    """
    List instances with one Nova status, such as ERROR or SHUTOFF (like
    'openstack server list --status'), one page at a time.

    Use when the user asks for instances in a given state, including across
    projects with all_projects=true. For the current project only,
    get_instance(status=...) does the same and can also return a summary.
    The status is checked against Nova's status list before OpenStack is
    called.
    
    Args:
        status: Nova server status to filter by, case-insensitive (ACTIVE,
            BUILD, DELETED, ERROR, HARD_REBOOT, MIGRATING, PASSWORD, PAUSED,
            REBOOT, REBUILD, RESCUE, RESIZE, REVERT_RESIZE, SHELVED,
            SHELVED_OFFLOADED, SHUTOFF, SOFT_DELETED, SUSPENDED, UNKNOWN,
            VERIFY_RESIZE)
        all_projects: If True, include every project the credential's OpenStack
            policy allows (like 'openstack server list --status --all-projects'). Requires
            ALLOW_CROSS_PROJECT_READ=true on the server; a disabled or denied
            request is reported as an error, never as current-project results.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        One page of instances with the specified status, with the page fields
        count, limit, has_next and next_marker (and total_count on request);
        Nova returns only this page. An
        invalid status or a failed query raises a ToolError (an MCP error
        result)
    """
    page = Page(limit, marker, include_total_count)
    normalized = str(status or '').strip().upper()
    if normalized not in NOVA_SERVER_STATUSES:
        raise ToolError(
            f'Invalid instance status "{status}". Valid statuses: '
            + ', '.join(sorted(NOVA_SERVER_STATUSES))
        )
    try:
        logger.info(f"Getting instances with status: {normalized}")
        
        result_page = await to_thread.run_sync(partial(
            _get_instances_by_status, normalized, page=page,
            all_projects=all_projects))

        result = {
            "timestamp": datetime.now().isoformat(),
            "status_filter": normalized,
            "instances": result_page.get('instances', []),
            **page_fields_of(result_page),
        }
        if all_projects:
            # Counted over every matching instance, not only this page.
            result["scope"] = result_page.get("scope")
        
        return json.dumps(result, indent=2, ensure_ascii=False)
        
    except CrossProjectReadError as error:
        raise ToolError(f"OpenStack query failed: get_instances_by_status - {error}") from None
    except Exception as error:
        logger.error("get_instances_by_status failed error_type=%s", type(error).__name__)
        raise ToolError("OpenStack query failed: get_instances_by_status") from None
