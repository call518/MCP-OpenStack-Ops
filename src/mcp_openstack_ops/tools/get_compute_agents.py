"""Tool implementation for get_compute_agents."""

import json

from ..functions import get_compute_agents as _get_compute_agents
from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_keys


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_compute_agents(agent_id: str = "", host: str = "", limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                             include_total_count: bool = False) -> str:
    """List Nova compute services with their hypervisors, or show one service
    (like 'openstack compute service list' and 'openstack hypervisor list').

    This is a cloud-wide administrative API; cloud policy usually restricts it
    to administrators. Hypervisor capacity is capacity, not measured usage.

    Args:
        agent_id: Optional compute service ID. When provided, show that
            service; otherwise list services and hypervisors.
        host: Optional host name that filters the list.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        JSON with compute_services and hypervisors (or agent_details). When
        only the hypervisor listing fails, hypervisors_error carries the error.
    """
    page = Page(limit, marker, include_total_count)
    result = _get_compute_agents(agent_id=agent_id or None, host=host or None)
    if 'compute_services' in result:
        paginate_keys(result, ('compute_services', 'hypervisors'), page,
                      drop=('count',))
    return json.dumps(result, indent=2)
