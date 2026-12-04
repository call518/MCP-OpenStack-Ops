"""Tool implementation for get_services."""

import json

from ..functions import get_services as _get_services
from ..mcp_main import mcp
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key


@mcp.tool()
async def get_services(limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """List the Keystone service catalog (like 'openstack service list').

    This is the catalog of registered services, not their health; for the
    state of Nova, Neutron, Cinder and other service processes, use
    get_service_status.

    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page

    Returns:
        JSON with services, each with id, name, type, description and enabled.
    """
    limit, offset = page_bounds(limit, offset)
    return json.dumps(paginate_key(_get_services(), 'services', limit, offset, drop=('count',)), indent=2)
