"""Tool implementation for get_floating_ips."""

import json
from datetime import datetime

from ..connection import shared_items_scope
from ..functions import get_floating_ips as _get_floating_ips
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_floating_ips(floating_ip: str = "", all_projects: bool = False, limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                           include_total_count: bool = False) -> str:
    """
    Get list of floating IPs with their associations.
    
    Functions:
    - Query floating IPs and their current status
    - Display associated fixed IPs and ports
    - Show floating IP pool and router associations
    - Provide floating IP allocation and usage information
    
    Use when the user asks which floating IPs exist or where one points.
    External networks that can supply floating IPs are in
    get_floating_ip_pools; port forwarding rules of a floating IP are in
    get_floating_ip_port_forwardings.

    Args:
        floating_ip: Optional floating IP ID or address. When provided, return
            only that floating IP (like 'openstack floating ip show'); an
            unknown one is an error.
        all_projects: If True, list every floating IP Neutron shows the
            credential in any project (like 'openstack floating ip list' as an
            administrator). Requires ALLOW_CROSS_PROJECT_READ=true on the
            server. Neutron returns only what the credential may see, so check
            scope.warning.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        List of floating IPs with detailed association information in JSON format.
        Each floating IP includes qos_policy_id (null when no QoS policy is attached).
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info("Fetching floating IPs")
        # A lookup searches every floating IP; a listing reads one page.
        floating_ips = _get_floating_ips(
            all_projects=all_projects,
            page=None if floating_ip.strip() else page)
        floating_ip = floating_ip.strip()
        if floating_ip:
            floating_ips = [
                row for row in floating_ips
                if floating_ip in (row['id'], row['floating_ip_address'])]
            if not floating_ips:
                where = ("visible to the credential" if all_projects
                         else "in the current project")
                return f"Error: Floating IP '{floating_ip}' not found {where}"

        result = {
            "timestamp": datetime.now().isoformat(),
            "total_floating_ips": len(floating_ips),
            "floating_ips": floating_ips
        }
        if all_projects:
            result["scope"] = shared_items_scope(floating_ips)

        paginate_key(result, 'floating_ips', page, drop=('total_floating_ips',))
        return json.dumps(result, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to fetch floating IPs - {e!s}"
        logger.error(error_msg)
        return error_msg
