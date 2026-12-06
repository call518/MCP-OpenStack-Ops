"""Tool implementation for get_secrets."""

import json

from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page
from ..services.key_manager import get_secrets as _query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_secrets(name: str = "", secret_type: str = "",
                      limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                      include_total_count: bool = False) -> str:
    """List or show Barbican secrets of the current project (metadata only).

    Never returns a secret payload; payload retrieval is intentionally not
    provided so key material cannot reach the LLM. Use the secret_ref from this
    tool as a reference, for example in set_load_balancer_listener, which
    exists only when the server sets ALLOW_MODIFY_OPERATIONS=true.

    Args:
        name: Secret name, ID or href to show one secret with its consumers.
            Empty lists secrets.
        secret_type: Filter for the list, e.g. opaque, certificate, private,
            symmetric, public, passphrase.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; Barbican reports it without extra requests
    """
    page = Page(limit, marker, include_total_count)
    return json.dumps(_query(name=name, secret_type=secret_type, page=page),
                      indent=2, default=str)
