"""Tool implementation for get_network_agents."""

import json

from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.network import set_network_agents as _query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_network_agents(limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                             include_total_count: bool = False) -> str:
    """List Neutron agents (like 'openstack network agent list').

    This is a cloud-wide administrative API; cloud policy usually restricts it
    to administrators, and a denial is returned as a failure.

    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        JSON with agents, each as Neutron returns it (agent_type, host,
        is_alive, is_admin_state_up, ...).
    """
    page = Page(limit, marker, include_total_count)
    return json.dumps(paginate_key(_query(action="list", page=page), 'agents', page, drop=('count',)), indent=2)
