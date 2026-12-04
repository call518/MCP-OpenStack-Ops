"""Tool implementation for get_compute_agents."""

import json

from ..functions import get_compute_agents as _get_compute_agents
from ..mcp_main import mcp
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_keys


@mcp.tool()
async def get_compute_agents(agent_id: str = "", host: str = "", limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """List Nova compute services with their hypervisors, or show one service
    (like 'openstack compute service list' and 'openstack hypervisor list').

    This is a cloud-wide administrative API; cloud policy usually restricts it
    to administrators. Hypervisor capacity is capacity, not measured usage.

    Args:
        agent_id: Optional compute service ID. When provided, show that
            service; otherwise list services and hypervisors.
        host: Optional host name that filters the list.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page

    Returns:
        JSON with compute_services and hypervisors (or agent_details). When
        only the hypervisor listing fails, hypervisors_error carries the error.
    """
    limit, offset = page_bounds(limit, offset)
    result = _get_compute_agents(agent_id=agent_id or None, host=host or None)
    if 'compute_services' in result:
        paginate_keys(result, ('compute_services', 'hypervisors'), limit, offset,
                      drop=('count',))
    return json.dumps(result, indent=2)
