"""Tool implementation for set_floating_ip_port_forwarding."""

import json
from datetime import datetime

from ..functions import (
    set_floating_ip_port_forwarding as _set_floating_ip_port_forwarding,
)
from ..mcp_main import (
    _read_action_error,
    conditional_tool,
    logger,
)

READ_ACTIONS = {
    'list': 'get_floating_ip_port_forwardings',
    'show': 'get_floating_ip_port_forwardings',
}


@conditional_tool
async def set_floating_ip_port_forwarding(
    action: str,
    floating_ip_id: str = "",
    floating_ip_address: str = "",
    port_forwarding_id: str = "",
    protocol: str = "tcp",
    external_port: int = 0,
    internal_port: int = 0,
    internal_ip_address: str = "",
    internal_port_id: str = "",
    description: str = ""
) -> str:
    """
    Create, delete or update floating IP port forwarding rules for NAT
    translation. To list or show rules, use get_floating_ip_port_forwardings.

    Functions:
    - Create port forwarding rules to redirect external traffic to internal IPs
    - Delete existing port forwarding rules
    - Update port forwarding settings (description, internal target)

    Use when user requests:
    - "Create port forwarding rule for floating IP [ip] from port [ext] to [int:internal]"
    - "Delete port forwarding rule [id] from floating IP [ip]"
    - "Update port forwarding rule [id] description to [text]"

    Every action needs the floating IP, by ID or address, and works only on
    floating IPs owned by the current project.

    Args:
        action: Action to perform (create, delete, set)
        floating_ip_id: Floating IP ID (alternative to floating_ip_address);
            the floating IP must belong to the current project
        floating_ip_address: Floating IP address (alternative to floating_ip_id)
        port_forwarding_id: Port forwarding rule ID (for delete/set actions)
        protocol: Protocol for port forwarding (tcp, udp, icmp) - default: tcp;
            create only, set keeps the rule's protocol
        external_port: External port number (required for create; set
            changes it when given)
        internal_port: Internal port number (required for create; set
            changes it when given)
        internal_ip_address: Internal IP address target (create/set)
        internal_port_id: Neutron port ID of the internal target. Required
            for create (Neutron does not derive it from internal_ip_address;
            find it with get_network_ports); optional for set
        description: Description for the port forwarding rule (create/set)
        
    Returns:
        Result of port forwarding management operation in JSON format.
    """
    read_error = _read_action_error(action, READ_ACTIONS)
    if read_error:
        return read_error
    try:
        logger.info(f"Managing floating IP port forwarding with action '{action}'")
        
        kwargs = {
            'floating_ip_id': floating_ip_id.strip() if floating_ip_id.strip() else None,
            'floating_ip_address': floating_ip_address.strip() if floating_ip_address.strip() else None,
            'port_forwarding_id': port_forwarding_id.strip() if port_forwarding_id.strip() else None,
            'protocol': protocol.lower() if protocol.strip() else 'tcp',
            'description': description.strip() if description.strip() else None
        }
        
        if external_port > 0:
            kwargs['external_port'] = external_port
        if internal_port > 0:
            kwargs['internal_port'] = internal_port
        if internal_ip_address.strip():
            kwargs['internal_ip_address'] = internal_ip_address.strip()
        if internal_port_id.strip():
            kwargs['internal_port_id'] = internal_port_id.strip()
        
        result_data = _set_floating_ip_port_forwarding(action, **kwargs)
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "parameters": kwargs,
            "result": result_data
        }
        
        return json.dumps(result, indent=2)
        
    except Exception as e:
        error_msg = f"Error: Failed to manage floating IP port forwarding - {e!s}"
        logger.error(error_msg)
        return error_msg
