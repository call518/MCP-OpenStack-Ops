"""Tool implementation for get_network_qos_policies."""

import json

from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.network import set_network_qos_policies as _query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_network_qos_policies(policy_name: str = "", limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                                   include_total_count: bool = False) -> str:
    """List project-owned Neutron QoS policies with their rules, plus policies
    other projects share, or show one policy by name or ID.

    Args:
        policy_name: Optional QoS policy name or ID. When provided, show that
            policy and its rules; otherwise list policies.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
    """
    page = Page(limit, marker, include_total_count)
    if policy_name:
        return json.dumps(_query(action="show", policy_name=policy_name), indent=2)
    return json.dumps(paginate_key(_query(action="list"), 'policies', page, drop=('count',)), indent=2)
