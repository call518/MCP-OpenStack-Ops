"""Tool implementation for get_user_list."""

import json
from datetime import datetime

from fastmcp.exceptions import ToolError

from ..functions import get_user_list as _get_user_list
from ..mcp_main import (
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, page_bounds, paginate_key


@mcp.tool()
async def get_user_list(limit: int = DEFAULT_PAGE_LIMIT, offset: int = 0) -> str:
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
        offset: Items to skip; pass next_offset from the previous page

    Returns:
        List of users with detailed information in JSON format.
    """
    limit, offset = page_bounds(limit, offset)
    try:
        logger.info("Fetching user list")
        users = _get_user_list()
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "total_users": len(users),
            "users": users
        }
        
        paginate_key(result, 'users', limit, offset, drop=('total_users',))
        return json.dumps(result, indent=2, ensure_ascii=False)
        
    except Exception as error:
        logger.error("get_user_list failed error_type=%s", type(error).__name__)
        raise ToolError("OpenStack query failed: get_user_list") from None
