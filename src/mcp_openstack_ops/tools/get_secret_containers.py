"""Tool implementation for get_secret_containers."""

import json

from ..mcp_main import mcp
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds
from ..services.key_manager import get_secret_containers as _query


@mcp.tool()
async def get_secret_containers(name: str = "", limit: int = DEFAULT_PAGE_LIMIT,
                                offset: int = 0) -> str:
    """List or show Barbican secret containers of the current project.

    A container groups secret hrefs, e.g. a certificate container with
    certificate, private_key and intermediates entries. Payloads are never
    returned.

    Args:
        name: Container name, ID or href to show one container. Empty lists
            containers.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        offset: Items to skip; pass next_offset from the previous page
    """
    limit, offset = page_bounds(limit, offset)
    return json.dumps(_query(name=name, limit=limit, offset=offset), indent=2,
                      default=str)
