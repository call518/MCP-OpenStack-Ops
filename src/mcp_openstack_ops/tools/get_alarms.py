"""Tool implementation for get_alarms."""

import json

from ..mcp_main import mcp
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key
from ..services.alarms import set_alarms as _query


@mcp.tool()
async def get_alarms(alarm_name: str = "", limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
    """List the current project's Aodh alarms, or show one alarm.

    Requires an alarming endpoint in the Keystone catalog and Aodh. Missing
    services or denied API calls return failure; no simulation is used.

    Args:
        alarm_name: Optional alarm name or ID. When provided, show that alarm
            (a name shared by several alarms is an error; use the alarm ID);
            otherwise list alarms.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page

    Returns:
        JSON with alarms (or alarm_details) as Aodh returns them.
    """
    limit, offset = page_bounds(limit, offset)
    if alarm_name:
        return json.dumps(_query(action="show", alarm_name=alarm_name), indent=2)
    return json.dumps(paginate_key(_query(action="list"), 'alarms', limit, offset, drop=('count',)), indent=2)
