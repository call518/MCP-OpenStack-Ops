"""Tool implementation for search_instances."""

import json
from datetime import datetime
from functools import partial

from anyio import to_thread
from fastmcp.exceptions import ToolError

from ..connection import CrossProjectReadError
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, page_fields_of
from ..services.compute import search_instances as _search_instances


@mcp.tool(annotations=READ_ONLY_TOOL)
async def search_instances(
    search_term: str, 
    search_in: str = "name",
    limit: int = DEFAULT_PAGE_LIMIT,
    marker: str = "",
    include_total_count: bool = False,
    case_sensitive: bool = False,
    all_projects: bool = False
) -> str:
    """
    Search instances by partial match on name, status, host, flavor, image
    or availability zone, optionally across projects (all_projects=true).

    Use when the user knows only part of a name or another attribute. For
    exact names or IDs use get_instance or get_instance_details; for one
    exact status use get_instances_by_status. Matching needs every
    instance, so it is slower than those on large projects.
    
    Functions:
    - Search instances by name, status, host, flavor, image, or availability zone
    - Support partial matching with configurable case sensitivity
    - Return detailed information for matching instances with pagination
    - Optimized for large-scale environments with intelligent filtering
    
    Args:
        search_term: Term to search for (supports partial matching)
        search_in: Field to search in ('name', 'status', 'host', 'flavor', 'image', 'availability_zone', 'all')
        limit: Most matching instances to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
        case_sensitive: If True, performs case-sensitive search (default: False)
        all_projects: If True, include every project the credential's OpenStack
            policy allows (like 'openstack server list --all-projects'). Requires
            ALLOW_CROSS_PROJECT_READ=true on the server; a disabled or denied
            request is reported as an error, never as current-project results.
        
    Returns:
        One page of matching instances (matching_instances) with the page
        fields count, limit, has_next and next_marker (and total_count on
        request). Matching needs every instance, so the server lists them
        all and pages the matches
    """
    Page(limit, marker, include_total_count)  # reports an invalid LIST_MAX_LIMIT
    try:
        logger.info(f"Searching instances for '{search_term}' in '{search_in}' with limit {limit}, marker {marker}")
        
        search_result = await to_thread.run_sync(partial(_search_instances,
            search_term=search_term, 
            search_fields=search_in.split(',') if search_in else ['name', 'id'],
            limit=limit,
            marker=marker or None,
            include_total_count=include_total_count,
            case_sensitive=case_sensitive,
            with_pagination=True,
            all_projects=all_projects,
            include_inactive=True  # 모든 인스턴스를 검색하기 위해
        ))
        
        search_info = dict(search_result.get('search_info', {}))
        search_info.update(search_term=search_term, search_in=search_in,
                           case_sensitive=case_sensitive)
        result = {
            "timestamp": datetime.now().isoformat(),
            "search_info": search_info,
            "matching_instances": search_result.get('instances', []),
            **page_fields_of(search_result),
        }
        if all_projects:
            result["scope"] = search_result.get("scope")
        
        return json.dumps(result, indent=2, ensure_ascii=False)
        
    except CrossProjectReadError as error:
        raise ToolError(f"OpenStack query failed: search_instances - {error}") from None
    except Exception as error:
        logger.error("search_instances failed error_type=%s", type(error).__name__)
        raise ToolError("OpenStack query failed: search_instances") from None
