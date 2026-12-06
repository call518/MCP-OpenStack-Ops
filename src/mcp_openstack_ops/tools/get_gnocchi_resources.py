"""Tool implementation for get_gnocchi_resources."""

import json

from ..functions import get_gnocchi_resources as _get_gnocchi_resources
from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_gnocchi_resources(
    resource_type: str = "generic",
    resource_id: str = "",
    filters: str = "",
    history: bool = False,
    limit: int = DEFAULT_PAGE_LIMIT,
    marker: str = "",
    include_total_count: bool = False,
) -> str:
    """
    List, search, or show current-project Gnocchi (telemetry) resources.

    Resources are the objects Ceilometer measures, such as instances, disks,
    and network interfaces. Each resource maps metric names to metric IDs.
    Use this to find which metrics exist for a server before reading measures.

    Args:
        resource_type: Gnocchi resource type (generic, instance,
            instance_disk, instance_network_interface, ...; default generic)
        resource_id: Resource ID; for instances this is the Nova server UUID.
            When set, returns that resource with its metrics map.
        filters: JSON object of attribute equality filters for listing, for
            example {"display_name": "vm1"} or {"original_resource_id": "..."}
        history: With resource_id, return the resource's revision history
        limit: Most resources or revisions to return (default 50, at most the
            server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            matching resources; this reads every page of the search

    Requires a metric endpoint in the Keystone catalog. Results are limited to
    the current project. Missing services or denied calls return failure.

    Returns:
        JSON string with resources, a single resource, or its history. A
        listing reads one page from Gnocchi and has the page fields count,
        limit, has_next and next_marker (and total_count on request).
    """
    page = Page(limit, marker, include_total_count)
    result = _get_gnocchi_resources(
        resource_type=resource_type, resource_id=resource_id or None,
        filters=filters or None, history=history, page=page,
    )
    return json.dumps(result, indent=2, ensure_ascii=False, default=str)
