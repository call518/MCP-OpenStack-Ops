"""Tool implementation for set_alarms."""

import json
from ..functions import set_alarms as _set_alarms
from ..mcp_main import (
    _is_modify_operation_allowed,
    _read_action_error,
    conditional_tool,
)

READ_ACTIONS = {'list': 'get_alarms', 'show': 'get_alarms'}


@conditional_tool
async def set_alarms(
    action: str,
    alarm_name: str = "",
    resource_id: str = "",
    threshold: float | None = None,
    comparison: str = "gt",
    metric: str = "cpu_util",
    resource_type: str = "instance",
    aggregation_method: str = "mean",
    granularity: int = 300,
    evaluation_periods: int = 1,
    alarm_actions: list[str] | None = None
) -> str:
    """
    Create or delete real project-scoped Aodh Gnocchi resource threshold
    alarms. To list or show alarms, use get_alarms.

    Args:
        action: Action to perform - create, delete
        alarm_name: Name of the alarm
        resource_id: Resource ID to monitor
        threshold: Required for create; zero and negative thresholds are valid
        comparison: Comparison operator (gt, lt, eq, ne, ge, le)
        metric: Existing Gnocchi metric name. The default cpu_util is not
            produced by Ceilometer since Stein; for CPU use metric="cpu" with
            aggregation_method="rate:mean". Check with get_gnocchi_metrics.
        resource_type: Gnocchi resource type (default instance)
        aggregation_method: Aggregation supported by the metric archive policy.
            With cpu and rate:mean, threshold is CPU nanoseconds per
            granularity window: percent / 100 * granularity * 1e9 * vCPUs
            (80% of 1 vCPU over 300 s = 2.4e11)
        granularity: Evaluation window in seconds (default 300). It must be a
            granularity of the metric's archive policy (check with
            get_gnocchi_service_info sections="archive_policies"); otherwise
            Aodh finds no measures and the alarm stays "insufficient data"
        evaluation_periods: Number of windows (default 1)
        alarm_actions: Notification URLs; empty means no notification actions

    Requires an alarming endpoint in the Keystone catalog, Aodh, and Gnocchi.
    Missing services or denied API calls return failure; no simulation is used.
        
    Returns:
        JSON string with alarm management operation results
    """
    read_error = _read_action_error(action, READ_ACTIONS)
    if read_error:
        return read_error
    
    if not _is_modify_operation_allowed() and action.lower() in ['create', 'delete']:
        return json.dumps({
            'success': False,
            'message': f'Modify operations are not allowed in current environment for action: {action}',
            'error': f'MODIFY_OPERATIONS_DISABLED'
        })
    
    try:
        result = _set_alarms(
            action=action,
            alarm_name=alarm_name if alarm_name else None,
            resource_id=resource_id if resource_id else None,
            threshold=threshold,
            comparison=comparison, metric=metric, resource_type=resource_type,
            aggregation_method=aggregation_method, granularity=granularity,
            evaluation_periods=evaluation_periods, alarm_actions=alarm_actions,
        )
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({
            'success': False,
            'message': f'Failed to manage alarms: {str(e)}',
            'error': str(e)
        }, indent=2)
