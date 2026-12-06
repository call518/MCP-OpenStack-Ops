"""Tool implementation for get_subnets."""

import json

from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.network import set_subnets as _query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_subnets(subnet_name: str = "", all_projects: bool = False, limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                      include_total_count: bool = False) -> str:
    """List the current project's Neutron subnets, plus the subnets of shared
    and external networks, or show one subnet.

    For subnets grouped under their networks, use get_network_details.

    Args:
        subnet_name: Optional subnet name or ID. When provided, show that
            subnet (with host_routes, created_at and updated_at); otherwise
            list subnets.
        all_projects: List only. If True, list every subnet Neutron shows the
            credential in any project (like 'openstack subnet list' as an
            administrator). Requires ALLOW_CROSS_PROJECT_READ=true on the
            server; rows then carry project_name and shared, and the result
            has a scope (check scope.warning).
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        JSON with subnets (or subnet), each with description, project_id,
        network_id, cidr, gateway_ip, allocation_pools and dns_nameservers.
    """
    page = Page(limit, marker, include_total_count)
    if subnet_name:
        return json.dumps(_query(action="show", subnet_name=subnet_name,
                                 all_projects=all_projects), indent=2)
    return json.dumps(paginate_key(_query(action="list", all_projects=all_projects, page=page),
                                   'subnets', page, drop=('count',)), indent=2)
