"""Tool implementation for set_floating_ip."""

from ..functions import set_floating_ip as _set_floating_ip
from ..mcp_main import (
    _read_action_error,
    conditional_tool,
    handle_operation_result,
    logger,
)

READ_ACTIONS = {'list': 'get_floating_ips', 'show': 'get_floating_ips'}


@conditional_tool
async def set_floating_ip(action: str, floating_network_id: str = "", port_id: str = "", floating_ip_id: str = "",
                         floating_ip_address: str = "", description: str = "") -> str:
    """
    Manage floating IPs (create, delete, associate, disassociate, set).
    To list or show floating IPs, use get_floating_ips.

    Functions:
    - Create new floating IPs from external networks (allocate)
    - Delete existing floating IPs (release)
    - Associate floating IPs with instance ports
    - Disassociate floating IPs from instances (detach the port, keep the IP)
    - Set floating IP properties (description, fixed IP)

    Use when user requests floating IP management, external connectivity setup, or IP allocation tasks.

    Args:
        action: Action to perform (create/allocate, delete/release, associate, disassociate, set).
            Do not use "unset": no parameter selects what to clear, so it always
            returns an error. Use "disassociate" to detach the port.
        floating_network_id: ID of external network for create action
        port_id: Port ID for association operations, or to associate on create
        floating_ip_id: Floating IP ID for operations
        floating_ip_address: Floating IP address (alternative to floating_ip_id);
            on create, requests that specific address (subject to Neutron policy)
        description: Description for the floating IP (for create and set actions)
        
    Returns:
        Result of floating IP management operation in JSON format.
    """
    read_error = _read_action_error(action, READ_ACTIONS)
    if read_error:
        return read_error
    try:
        logger.info(f"Managing floating IP with action '{action}'")
        
        # Map CLI-style actions to internal actions
        action_map = {
            'create': 'allocate',
            'delete': 'release',
            'allocate': 'allocate',
            'release': 'release'
        }
        internal_action = action_map.get(action.lower(), action.lower())
        
        kwargs = {}
        if floating_network_id.strip():
            kwargs['network'] = floating_network_id.strip()
        if port_id.strip():
            kwargs['port_id'] = port_id.strip()
        if floating_ip_id.strip():
            kwargs['floating_ip_id'] = floating_ip_id.strip()
        if floating_ip_address.strip():
            kwargs['floating_ip_address'] = floating_ip_address.strip()
        if description.strip():
            kwargs['description'] = description.strip()
            
        result_data = _set_floating_ip(internal_action, **kwargs)

        # Binding or unbinding a port finishes later (status DOWN -> ACTIVE);
        # allocating, releasing or changing only the description does not.
        changes_port = internal_action in ('associate', 'disassociate') or (
            internal_action in ('allocate', 'set') and 'port_id' in kwargs)
        return handle_operation_result(
            result_data,
            "Floating IP Management",
            {
                "Action": action,
                "Network ID": floating_network_id or "Not specified",
                "Port ID": port_id or "Not specified",
                "IP Address": floating_ip_address or "Not specified"
            },
            asynchronous=changes_port,
        )
        
    except Exception as e:
        error_msg = f"Error: Failed to manage floating IP - {e!s}"
        logger.error(error_msg)
        return error_msg
