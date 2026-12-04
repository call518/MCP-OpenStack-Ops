"""Tool implementation for set_routers."""

import json

from ..mcp_main import _is_modify_operation_allowed, conditional_tool
from ..services.network import set_routers as _set_routers


@conditional_tool
async def set_routers(
    action: str,
    router_name: str,
    description: str = '',
    external_network: str = '',
    subnet: str = '',
    port: str = '',
) -> str:
    """Create or delete project-owned routers, set or clear the external
    gateway, or add or remove an interface.

    Args:
        action: create, delete, set_external_gateway, unset_external_gateway,
            add_interface or remove_interface.
        router_name: Router name (create) or project router name or ID.
        description: Router description (create only).
        external_network: External network name or ID (set_external_gateway
            only). The router must have no gateway yet; unset it first to
            change networks. Neutron picks the gateway IP, and SNAT and gateway
            QoS take Neutron's defaults.
        subnet: Project-owned subnet name or ID (add_interface and
            remove_interface). On add, Neutron gives the router the subnet's
            gateway IP.
        port: Project-owned port name or ID (add_interface and
            remove_interface), instead of subnet; the router takes the port's
            fixed IP. Give exactly one of subnet or port.

    delete does not detach interfaces; Neutron refuses to delete a router that
    still has them, so remove them first. unset_external_gateway fails while
    floating IPs use the router, and remove_interface fails while floating IPs
    reach that subnet through it. Gateway and interface results report
    confirmed after reading the router back.
    """
    if not _is_modify_operation_allowed():
        return json.dumps({'success': False, 'error': 'MODIFY_OPERATIONS_DISABLED'})
    result = _set_routers(
        action=action,
        router_name=router_name,
        description=description,
        external_network=external_network,
        subnet=subnet,
        port=port,
    )
    return json.dumps(result, indent=2)
