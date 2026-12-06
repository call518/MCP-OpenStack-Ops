"""Tool implementation for get_heat_stack_details."""

import json

from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.orchestration import get_heat_stack_details as _query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_heat_stack_details(stack_name: str, section: str = 'resources',
                                 nested_depth: int = 0,
                                 limit: int = DEFAULT_PAGE_LIMIT,
                                 marker: str = "",
                                 include_total_count: bool = False) -> str:
    """Query resources, events, template, or outputs for a Heat stack.

    Use when the user asks what one stack contains, why it failed, or what
    it outputs. To list stacks and their status use get_heat_stacks.

    Args:
        stack_name: Stack name or ID.
        section: Detail section to return: resources, events, template, or outputs.
        nested_depth: For resources and events, also include nested stacks
            down to this depth (e.g. 2 shows AutoScalingGroup members and
            their servers). 0 shows the top-level stack only.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
    """
    page = Page(limit, marker, include_total_count)
    kwargs = {'nested_depth': nested_depth} if nested_depth else {}
    result = _query(stack_name=stack_name, section=section, **kwargs)
    return json.dumps(paginate_key(result, section, page), indent=2)
