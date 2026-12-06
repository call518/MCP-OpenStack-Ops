"""Tool implementation for get_services."""

import json

from ..functions import get_services as _get_services
from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_services(limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                       include_total_count: bool = False) -> str:
    """List the Keystone service catalog (like 'openstack service list').

    This is the catalog of registered services, not their health; for the
    state of Nova, Neutron, Cinder and other service processes, use
    get_service_status.

    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        JSON with services, each with id, name, type, description and enabled.
    """
    page = Page(limit, marker, include_total_count)
    return json.dumps(paginate_key(_get_services(page=page), 'services', page, drop=('count',)), indent=2)
