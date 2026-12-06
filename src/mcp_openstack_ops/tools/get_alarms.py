"""Tool implementation for get_alarms."""

import json

from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.alarms import set_alarms as _query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_alarms(alarm_name: str = "", limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                     include_total_count: bool = False) -> str:
    """List the current project's Aodh alarms, or show one alarm.

    Requires an alarming endpoint in the Keystone catalog and Aodh. Missing
    services or denied API calls return failure; no simulation is used.

    Args:
        alarm_name: Optional alarm name or ID. When provided, show that alarm
            (a name shared by several alarms is an error; use the alarm ID);
            otherwise list alarms.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        JSON with alarms (or alarm_details) as Aodh returns them.
    """
    page = Page(limit, marker, include_total_count)
    if alarm_name:
        return json.dumps(_query(action="show", alarm_name=alarm_name), indent=2)
    return json.dumps(paginate_key(_query(action="list", page=page), 'alarms', page, drop=('count',)), indent=2)
