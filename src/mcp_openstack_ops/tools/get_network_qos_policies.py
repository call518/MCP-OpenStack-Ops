"""Tool implementation for get_network_qos_policies."""

import json

from ..mcp_main import mcp
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key
from ..services.network import set_network_qos_policies as _query


@mcp.tool()
async def get_network_qos_policies(policy_name: str = "", limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """List project-owned Neutron QoS policies with their rules, plus policies
    other projects share, or show one policy by name or ID.

    Args:
        policy_name: Optional QoS policy name or ID. When provided, show that
            policy and its rules; otherwise list policies.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page
    """
    limit, offset = page_bounds(limit, offset)
    if policy_name:
        return json.dumps(_query(action="show", policy_name=policy_name), indent=2)
    return json.dumps(paginate_key(_query(action="list"), 'policies', limit, offset, drop=('count',)), indent=2)
