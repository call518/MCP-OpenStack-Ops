"""Tool implementation for get_instance_details."""

import json
from datetime import datetime
from functools import partial

from anyio import to_thread

from ..functions import get_instance_details as _get_instance_details
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, page_fields_of
from ..settings import list_max_limit


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_instance_details(
    instance_names: str = "",
    instance_ids: str = "",
    all_instances: bool = False,
    limit: int | None = None,
    marker: str = "",
    include_total_count: bool = False,
    all_projects: bool = False
) -> str:
    """
    Provides detailed information and status for OpenStack instances with pagination support.

    Functions:
    - Query basic instance information (name, ID, status, image, flavor) with efficient pagination
    - Collect network connection status and IP address information
    - Check CPU, memory, storage resource usage and allocation
    - Provide instance metadata, keypair, and security group settings
    - Support large-scale environments with configurable limits

    Use when the user needs full instance records, especially from other or
    all projects (all_projects=true). For the current project with status
    or search filters, or a short summary, use get_instance; to filter by
    status across projects use get_instances_by_status; to match partial
    names or other fields use search_instances.

    Args:
        instance_names: Comma-separated list of instance names to query (optional)
        instance_ids: Comma-separated list of instance IDs to query (optional)
        all_instances: If True, list the instances of the current project, one
            page at a time (default: False)
        limit: Most instances to return (default 50, or the server's
            LIST_MAX_LIMIT with all_instances=True; at most LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection
        all_projects: If True, include every project the credential's OpenStack
            policy allows (like 'openstack server list --all-projects'). Requires
            ALLOW_CROSS_PROJECT_READ=true on the server; a disabled or denied
            request is reported as an error, never as current-project results.

    Returns:
        One page of instance details in JSON (instance_details) with the page
        fields count, limit, has_next and next_marker (and total_count on
        request). Without names, Nova returns only this page.
    """
    if limit is None:
        limit = list_max_limit() if all_instances else DEFAULT_PAGE_LIMIT
    page = Page(limit, marker, include_total_count)
    try:
        logger.info(f"Fetching instance details - names: {instance_names}, ids: {instance_ids}, all: {all_instances}, limit: {page.limit}, marker: {page.marker}")

        names_list = None
        ids_list = None

        if instance_names.strip():
            names_list = [name.strip() for name in instance_names.split(',') if name.strip()]

        if instance_ids.strip():
            ids_list = [id.strip() for id in instance_ids.split(',') if id.strip()]

        # Call the updated function with pagination parameters
        combined_names_ids = []
        if names_list:
            combined_names_ids.extend(names_list)
        if ids_list:
            combined_names_ids.extend(ids_list)

        details_result = await to_thread.run_sync(partial(_get_instance_details,
            instance_names=(None if all_instances or not combined_names_ids
                            else combined_names_ids),
            page=page,
            all_projects=all_projects
        ))

        # A failed lookup must not be reported as "0 instances found".
        if isinstance(details_result, dict) and details_result.get('success') is False:
            error_msg = ("Error: Failed to fetch instance details - "
                         f"{details_result.get('error') or details_result.get('message', 'unknown error')}")
            logger.error(error_msg)
            return error_msg

        result = {
            "timestamp": datetime.now().isoformat(),
            "filter_applied": {
                "instance_names": names_list,
                "instance_ids": ids_list,
                "all_instances": all_instances,
                "all_projects": all_projects
            },
            "instance_details": details_result.get('instances', []),
            **page_fields_of(details_result),
        }
        if all_projects:
            result["scope"] = details_result.get("scope")

        return json.dumps(result, indent=2, ensure_ascii=False)

    except Exception as e:
        error_msg = f"Error: Failed to fetch instance details - {e!s}"
        logger.error(error_msg)
        return error_msg
