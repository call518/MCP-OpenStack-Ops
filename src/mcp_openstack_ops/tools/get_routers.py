"""Tool implementation for get_routers."""

import json
from datetime import datetime

from fastmcp.exceptions import ToolError

from ..connection import CrossProjectReadError, shared_items_scope
from ..functions import get_routers as _get_routers
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_routers(all_projects: bool = False, limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                      include_total_count: bool = False) -> str:
    """
    Get list of routers with their configuration.

    Functions:
    - Query routers and their external gateway configurations
    - Display router interfaces (port, subnet and IP address)
    - Show static routes (routes)

    Use when user requests router information, network connectivity queries, or routing configuration.

    Args:
        all_projects: If True, list every router Neutron shows the credential
            in any project (like 'openstack router list' as an administrator).
            Requires ALLOW_CROSS_PROJECT_READ=true on the server. Neutron
            returns only what the credential may see, so check scope.warning.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        List of routers with detailed configuration in JSON format. When the
        interface lookup fails, interfaces and interface_count are null and
        interfaces_error gives the reason.
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info("Fetching routers")
        routers = _get_routers(all_projects=all_projects, page=page)
        result = {
            "timestamp": datetime.now().isoformat(),
            "total_routers": len(routers),
            "routers": routers
        }
        if all_projects:
            result["scope"] = shared_items_scope(routers)
        paginate_key(result, 'routers', page, drop=('total_routers',))
        return json.dumps(result, indent=2, ensure_ascii=False)
    except CrossProjectReadError as error:
        raise ToolError(f"OpenStack query failed: get_routers - {error}") from None
    except Exception as error:
        logger.error("get_routers failed error_type=%s", type(error).__name__)
        raise ToolError("OpenStack query failed: get_routers") from None
