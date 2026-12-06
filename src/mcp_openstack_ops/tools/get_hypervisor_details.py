"""Tool implementation for get_hypervisor_details."""

import json
from datetime import datetime

from ..functions import get_hypervisor_details as _get_hypervisor_details
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_hypervisor_details(
    hypervisor_name: str = "all",
    limit: int = DEFAULT_PAGE_LIMIT,
    marker: str = "",
    include_total_count: bool = False,
) -> str:
    """
    Show Nova hypervisors (compute hosts) with their capacity (like
    'openstack hypervisor list/show --long'): status, state, host_ip,
    hypervisor_type and version, vcpus, memory_mb and local_gb with their
    *_used values, and running_vms.

    Use when the user asks about compute host capacity or host health.
    *_used values are what Nova has allocated to instances, not measured
    utilization; measured values come from get_gnocchi_measures. For
    project-level allocation use get_resource_monitoring; for Nova compute
    service state use get_compute_agents. Values Nova does not report are
    null. With "all", the result also has total_stats and, when Nova still
    offers /os-hypervisors/statistics (removed at compute microversion 2.88),
    enhanced_stats; otherwise enhanced_stats_note says why it is missing.
    Cloud policy usually restricts the hypervisor API to administrators; a
    denied or failed request returns result.success false with error.

    Args:
        hypervisor_name: Hypervisor name to show, or "all" for all hypervisors
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
    
    Returns:
        JSON string with hypervisor details and statistics
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info(f"Getting hypervisor details for: {hypervisor_name}")
        
        hypervisor_result = _get_hypervisor_details(hypervisor_name=hypervisor_name)
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "operation": "get_hypervisor_details",
            "parameters": {
                "hypervisor_name": hypervisor_name
            },
            "result": hypervisor_result
        }
        
        paginate_key(hypervisor_result, 'hypervisors', page, drop=())
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get hypervisor details - {e!s}"
        logger.error(error_msg)
        return error_msg
