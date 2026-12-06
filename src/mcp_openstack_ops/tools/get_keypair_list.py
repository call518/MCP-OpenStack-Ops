"""Tool implementation for get_keypair_list."""

import json
from datetime import datetime

from fastmcp.exceptions import ToolError

from ..functions import get_keypair_list as _get_keypair_list
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.identity import set_keypair as _keypair_query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_keypair_list(keypair_name: str = "", limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                           include_total_count: bool = False) -> str:
    """
    Get list of SSH keypairs for the current user, or show one keypair.

    Functions:
    - Query SSH keypairs and their fingerprints
    - Display keypair types and user IDs
    - Show public key information (the list truncates it to 100 characters)
    - Provide keypair management information
    
    Use when user requests SSH key management, keypair information, or security key queries.

    Args:
        keypair_name: Optional keypair name. When provided, show that keypair
            with its full public key; otherwise list keypairs.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        List of SSH keypairs with detailed information in JSON format.
    """
    page = Page(limit, marker, include_total_count)
    if keypair_name:
        return json.dumps(_keypair_query(keypair_name, 'show'), indent=2)
    try:
        logger.info("Fetching keypair list")
        keypairs = _get_keypair_list(page=page)
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "total_keypairs": len(keypairs),
            "keypairs": keypairs
        }
        
        paginate_key(result, 'keypairs', page, drop=('total_keypairs',))
        return json.dumps(result, indent=2, ensure_ascii=False)
        
    except Exception as error:
        logger.error("get_keypair_list failed error_type=%s", type(error).__name__)
        raise ToolError("OpenStack query failed: get_keypair_list") from None
