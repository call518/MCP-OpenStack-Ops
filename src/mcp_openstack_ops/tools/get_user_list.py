"""Tool implementation for get_user_list."""

import json
from datetime import datetime

from fastmcp.exceptions import ToolError

from ..functions import get_user_list as _get_user_list
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_user_list(limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                        include_total_count: bool = False) -> str:
    """
    Get the OpenStack users that have a role assignment in the current project.

    Users without a role in the current project, such as other projects'
    users and service users, are not listed.

    Functions:
    - Query user accounts and their basic information
    - Display user status (enabled/disabled)
    - Show user email, description and domain information

    Use when user requests user management information, identity queries, or user administration tasks.
    
    Args:
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        List of users with detailed information in JSON format.
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info("Fetching user list")
        users = _get_user_list()
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "total_users": len(users),
            "users": users
        }
        
        paginate_key(result, 'users', page, drop=('total_users',))
        return json.dumps(result, indent=2, ensure_ascii=False)
        
    except Exception as error:
        logger.error("get_user_list failed error_type=%s", type(error).__name__)
        raise ToolError("OpenStack query failed: get_user_list") from None
