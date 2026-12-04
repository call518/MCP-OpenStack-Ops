"""Tool implementation for get_network_agents."""

import json

from ..mcp_main import mcp
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key
from ..services.network import set_network_agents as _query


@mcp.tool()
async def get_network_agents(limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """List Neutron agents (like 'openstack network agent list').

    This is a cloud-wide administrative API; cloud policy usually restricts it
    to administrators, and a denial is returned as a failure.

    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page

    Returns:
        JSON with agents, each as Neutron returns it (agent_type, host,
        is_alive, is_admin_state_up, ...).
    """
    limit, offset = page_bounds(limit, offset)
    return json.dumps(paginate_key(_query(action="list"), 'agents', limit, offset, drop=('count',)), indent=2)
