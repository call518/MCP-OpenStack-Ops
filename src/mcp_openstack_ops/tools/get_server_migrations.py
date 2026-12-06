"""Tool implementation for get_server_migrations."""

import json

from ..mcp_main import READ_ONLY_TOOL, mcp
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.compute import set_server_migration as _query


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_server_migrations(
    instance_name: str = "",
    migration_id: str = "",
    all_projects: bool = False,
    limit: int = DEFAULT_PAGE_LIMIT,
    marker: str = "",
    include_total_count: bool = False,
) -> str:
    """List server migrations of the current project, or show one migration of
    a server.

    Use when the user asks about live or cold migrations and resizes. For
    every action taken on one server (start, stop, reboot, migrate) use
    get_server_events.

    Args:
        instance_name: Optional server name or ID in the current project. When
            provided, list that server's in-progress migrations (Nova's server
            migrations API); otherwise list the current project's migrations
            from Nova's os-migrations API, which cloud policy usually restricts
            to administrators.
        migration_id: Optional migration ID; requires instance_name. When
            provided, show that migration. Nova shows only an in-progress live
            migration this way; a finished one, or a cold migration or resize,
            is not found (list without instance_name to see those).
        all_projects: Only without instance_name. If True, list the
            migrations of every server in the cloud (like 'openstack server
            migration list' as an administrator). Requires
            ALLOW_CROSS_PROJECT_READ=true on the server; rows then carry
            project_name, and the result has a scope (check scope.warning).
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        JSON with migrations (or migration): server_id, status,
        migration_type, source_node, dest_node, created_at and updated_at;
        os-migrations rows also carry project_id (null before Nova
        microversion 2.80).
    """
    page = Page(limit, marker, include_total_count)
    if migration_id:
        if not instance_name:
            return json.dumps({
                'success': False,
                'message': 'instance_name is required with migration_id',
            }, indent=2)
        return json.dumps(_query(instance_name, 'show', migration_id=migration_id,
                                 all_projects=all_projects), indent=2)
    result = _query(instance_name, 'list', all_projects=all_projects)
    return json.dumps(paginate_key(result, 'migrations', page,
                                   drop=('count',)), indent=2)
