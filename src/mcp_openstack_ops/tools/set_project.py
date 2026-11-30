"""Tool implementation for set_project."""

from ..functions import set_project as _set_project
from ..mcp_main import (
    _read_action_error,
    conditional_tool,
    handle_operation_result,
    logger,
)

READ_ACTIONS = {'list': 'get_project_details', 'show': 'get_project_details'}


@conditional_tool
async def set_project(
    project_name: str, 
    action: str, 
    description: str = "",
    enable: bool | None = None,
    disable: bool | None = None,
    domain: str = "",
    parent: str = "",
    tags: str = ""
) -> str:
    """
    Manage OpenStack projects (create, delete, update). To list or show
    projects, use get_project_details.

    Args:
        project_name: Name of the project (required)
        action: Action to perform (create, delete, update).
                The set alias is accepted for backward compatibility.
        description: Project description (optional, for create/update)
        enable: Enable project (optional, for update action)
        disable: Disable project (optional, for update action)
        domain: Domain name or ID (optional, for create)
        parent: Not implemented (project hierarchy); a value is rejected
        tags: Not implemented (project tags); a value is rejected
    
    Returns:
        JSON string containing the result of the project management operation
    """
    read_error = _read_action_error(action, READ_ACTIONS)
    if read_error:
        return read_error
    unsupported = [name for name, value in (('parent', parent), ('tags', tags))
                   if value]
    if unsupported:
        return (f"Error: Not implemented by set_project: {', '.join(unsupported)}. "
                "Nothing was changed.")

    try:
        action = action.strip().lower()
        if action == 'set':
            action = 'update'
        logger.info(f"Managing project - Action: {action}, Project: {project_name}")
        
        # Build project parameters
        project_params = {}
        if description:
            project_params['description'] = description
        if enable is not None:
            project_params['enabled'] = enable
        if disable:
            project_params['enabled'] = False
        if domain:
            project_params['domain_id'] = domain

        project_result = _set_project(project_name=project_name, action=action, **project_params)
        
        # Use centralized result handling
        return handle_operation_result(
            project_result,
            "Project Management",
            {
                "Action": action,
                "Project Name": project_name,
                "Description": description or "Not specified",
                "Domain": domain or "Default"
            }
        )
        
    except Exception as e:
        error_msg = f"Error: Failed to manage project - {e!s}"
        logger.error(error_msg)
        return error_msg
