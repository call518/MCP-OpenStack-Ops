"""Tool implementation for get_heat_stack_details."""

import json

from ..mcp_main import mcp
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key
from ..services.orchestration import get_heat_stack_details as _query


@mcp.tool()
async def get_heat_stack_details(stack_name: str, section: str = 'resources',
                                 nested_depth: int = 0,
                                 limit: int = DEFAULT_PAGE_LIMIT,
                                 offset: int = 0) -> str:
    """Query resources, events, template, or outputs for a Heat stack.

    Args:
        stack_name: Stack name or ID.
        section: Detail section to return: resources, events, template, or outputs.
        nested_depth: For resources and events, also include nested stacks
            down to this depth (e.g. 2 shows AutoScalingGroup members and
            their servers). 0 shows the top-level stack only.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page
    """
    limit, offset = page_bounds(limit, offset)
    kwargs = {'nested_depth': nested_depth} if nested_depth else {}
    result = _query(stack_name=stack_name, section=section, **kwargs)
    return json.dumps(paginate_key(result, section, limit, offset), indent=2)
