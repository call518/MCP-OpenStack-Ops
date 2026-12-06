"""Tool implementation for get_secret_containers."""

import json

from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page
from ..services.key_manager import get_secret_containers as _query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_secret_containers(name: str = "", limit: int = DEFAULT_PAGE_LIMIT,
                                marker: str = "",
                                include_total_count: bool = False) -> str:
    """List or show Barbican secret containers of the current project.

    A container groups secret hrefs, e.g. a certificate container with
    certificate, private_key and intermediates entries. Payloads are never
    returned.

    Args:
        name: Container name, ID or href to show one container. Empty lists
            containers.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; Barbican reports it without extra requests
    """
    page = Page(limit, marker, include_total_count)
    return json.dumps(_query(name=name, page=page), indent=2,
                      default=str)
