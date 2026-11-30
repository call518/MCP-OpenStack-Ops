"""Tool implementation for set_quota."""

from ..functions import set_quota as _set_quota
from ..mcp_main import (
    _is_modify_operation_allowed,
    _read_action_error,
    conditional_tool,
    handle_operation_result,
    logger,
)

READ_ACTIONS = {'list': 'get_quota'}


@conditional_tool
async def set_quota(
    project_name: str, 
    action: str, 
    cores: int | None = None,
    instances: int | None = None,
    ram: int | None = None,
    volumes: int | None = None,
    snapshots: int | None = None,
    gigabytes: int | None = None,
    networks: int | None = None,
    ports: int | None = None,
    routers: int | None = None,
    floating_ips: int | None = None,
    security_groups: int | None = None,
    security_group_rules: int | None = None
) -> str:
    """
    Manage project quotas (set, delete). To read quotas, use get_quota.

    Args:
        project_name: Name of the project (required)
        action: Action to perform (set, delete)
        cores: Compute cores quota (optional, for set action)
        instances: Instance count quota (optional, for set action)
        ram: RAM in MB quota (optional, for set action)
        volumes: Volume count quota (optional, for set action)
        snapshots: Snapshot count quota (optional, for set action)
        gigabytes: Storage in GB quota (optional, for set action)
        networks: Network count quota (optional, for set action)
        ports: Port count quota (optional, for set action)
        routers: Router count quota (optional, for set action)
        floating_ips: Floating IP count quota (optional, for set action)
        security_groups: Security group count quota (optional, for set action)
        security_group_rules: Security group rules count quota (optional, for set action)
    
    Returns:
        JSON string containing the result of the quota management operation
    """
    read_error = _read_action_error(action, READ_ACTIONS)
    if read_error:
        return read_error
    try:
        logger.info(f"Managing quota - Action: {action}, Project: {project_name}")
        
        # Build quota parameters for set action
        quota_params = {}
        if cores is not None:
            quota_params['cores'] = cores
        if instances is not None:
            quota_params['instances'] = instances
        if ram is not None:
            quota_params['ram'] = ram
        if volumes is not None:
            quota_params['volumes'] = volumes
        if snapshots is not None:
            quota_params['snapshots'] = snapshots
        if gigabytes is not None:
            quota_params['gigabytes'] = gigabytes
        if networks is not None:
            quota_params['networks'] = networks
        if ports is not None:
            quota_params['ports'] = ports
        if routers is not None:
            quota_params['routers'] = routers
        if floating_ips is not None:
            quota_params['floating_ips'] = floating_ips
        if security_groups is not None:
            quota_params['security_groups'] = security_groups
        if security_group_rules is not None:
            quota_params['security_group_rules'] = security_group_rules
        
        action = action.strip().lower()
        if action not in ('set', 'delete'):
            quota_result = {'success': False, 'message': 'Use set or delete'}
        elif not _is_modify_operation_allowed():
            return '{"success": false, "error": "MODIFY_OPERATIONS_DISABLED"}'
        else:
            fields = {
                'compute': ('cores', 'instances', 'ram'),
                'network': (
                    'networks', 'ports', 'routers', 'floating_ips',
                    'security_groups', 'security_group_rules',
                ),
                'volume': ('volumes', 'snapshots', 'gigabytes'),
            }
            results = {}
            for service, keys in fields.items():
                params = {k: quota_params[k] for k in keys if k in quota_params}
                if params or action == 'delete':
                    results[service] = _set_quota(
                        project_name=project_name, service=service,
                        action=action, **params,
                    )
            failed = [s for s, r in results.items() if not r.get('success')]
            success = bool(results) and not failed
            quota_result = {
                'success': success,
                'results': results,
                'message': (
                    'Quota operation completed' if success else
                    f'Quota operation incomplete: {results or "no limits supplied"}'
                ),
            }
        
        # Use centralized result handling
        return handle_operation_result(
            quota_result,
            "Quota Management",
            {
                "Action": action,
                "Project": project_name or "Current project",
                "Parameters": f"{len(quota_params)} quota limits" if quota_params else "No limits specified"
            }
        )
        
    except Exception as e:
        error_msg = f"Error: Failed to manage quota - {e!s}"
        logger.error(error_msg)
        return error_msg
