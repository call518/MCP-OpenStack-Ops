"""Tool implementation for get_volume_qos."""

import json

from ..mcp_main import mcp
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key
from ..services.storage import set_volume_qos as _query


@mcp.tool()
async def get_volume_qos(qos_name: str = "", limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """List Cinder QoS specifications, or show one specification's volume type
    associations by name or ID. Cloud policy may require admin rights.

    Args:
        qos_name: Optional QoS specification name or ID. When provided, return
            its current volume type associations; otherwise list specifications.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page
    """
    limit, offset = page_bounds(limit, offset)
    action = "associations" if qos_name else "list"
    return json.dumps(paginate_key(_query(action=action, qos_name=qos_name or None), 'qos_policies', limit, offset, drop=('count',)), indent=2)
