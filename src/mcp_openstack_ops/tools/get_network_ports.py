"""Tool implementation for get_network_ports."""

import json

from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.network import set_network_ports as _query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_network_ports(port_name: str = "", all_projects: bool = False, limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                            include_total_count: bool = False) -> str:
    """List Neutron ports owned by the current project, or show one port.

    Args:
        port_name: Optional port name or ID. When provided, show that port
            (with created_at and updated_at); otherwise list ports.
        all_projects: List only. If True, list every port Neutron shows the
            credential in any project, such as Octavia amphora VRRP ports,
            which belong to the project Octavia uses for its Neutron calls,
            not to the load balancer's project. Requires
            ALLOW_CROSS_PROJECT_READ=true on the server; rows then carry
            project_name, and the result has a scope (check scope.warning).
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        JSON with ports (or port). Rows include project_id, qos_policy_id
        (the policy attached to the port) and qos_network_policy_id (the
        policy inherited from its network); a null value means no policy.
    """
    page = Page(limit, marker, include_total_count)
    if port_name:
        return json.dumps(_query(action="show", port_name=port_name,
                                 all_projects=all_projects), indent=2)
    return json.dumps(paginate_key(_query(action="list", all_projects=all_projects, page=page),
                                   'ports', page, drop=('count',)), indent=2)
