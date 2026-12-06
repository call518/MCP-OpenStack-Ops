"""Tool implementation for get_volume_qos."""

import json

from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.storage import set_volume_qos as _query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_volume_qos(qos_name: str = "", limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                         include_total_count: bool = False) -> str:
    """List Cinder QoS specifications, or show one specification's volume type
    associations by name or ID. Cloud policy may require admin rights.

    Args:
        qos_name: Optional QoS specification name or ID. When provided, return
            its current volume type associations; otherwise list specifications.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
    """
    page = Page(limit, marker, include_total_count)
    action = "associations" if qos_name else "list"
    return json.dumps(paginate_key(_query(action=action, qos_name=qos_name or None), 'qos_policies', page, drop=('count',)), indent=2)
