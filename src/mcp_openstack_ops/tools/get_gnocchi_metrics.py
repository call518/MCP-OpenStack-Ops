"""Tool implementation for get_gnocchi_metrics."""

import json

from ..functions import get_gnocchi_metrics as _get_gnocchi_metrics
from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_gnocchi_metrics(
    resource_id: str = "",
    metric: str = "",
    resource_type: str = "generic",
    limit: int = DEFAULT_PAGE_LIMIT,
    marker: str = "",
    include_total_count: bool = False,
) -> str:
    """
    List or show current-project Gnocchi metrics.

    Without arguments, lists metric names and IDs of current-project
    resources. With resource_id, shows that resource's metrics including
    archive policy and unit. With metric, shows one metric. Use it to check
    which telemetry metrics are actually collected before reading measures or
    creating alarms. These are measured telemetry series, not allocations or
    quotas.

    Args:
        resource_id: Resource ID (Nova server UUID for instances)
        metric: Metric UUID, or a metric name such as cpu or memory.usage when
            resource_id is also given
        resource_type: Gnocchi resource type used for listing (default generic)
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Requires a metric endpoint in the Keystone catalog. Results are limited to
    the current project. Missing services or denied calls return failure.

    Returns:
        JSON string with metric details, or one page of metrics with the page
        fields count, limit, has_next and next_marker (and total_count on
        request). The project listing reads every resource to collect metrics.
    """
    page = Page(limit, marker, include_total_count)
    result = _get_gnocchi_metrics(
        resource_id=resource_id or None, metric=metric or None,
        resource_type=resource_type, page=page,
    )
    return json.dumps(result, indent=2, ensure_ascii=False, default=str)
