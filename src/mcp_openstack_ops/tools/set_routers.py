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
) -> str:
    """Create or delete project-owned routers, or set or clear the external gateway.

    Never adds or removes router interfaces (subnets); delete does not detach
    them either.

    Args:
        action: create, delete, set_external_gateway or unset_external_gateway.
        router_name: Router name (create) or project router name or ID.
        description: Router description (create only).
        external_network: External network name or ID (set_external_gateway
            only). The router must have no gateway yet; unset it first to
            change networks. Neutron picks the gateway IP, and SNAT and gateway
            QoS take Neutron's defaults.

    unset_external_gateway fails while floating IPs use the router. Gateway
    results report confirmed after reading the router back.
    """
    if not _is_modify_operation_allowed():
        return json.dumps({'success': False, 'error': 'MODIFY_OPERATIONS_DISABLED'})
    result = _set_routers(
        action=action,
        router_name=router_name,
        description=description,
        external_network=external_network,
    )
    return json.dumps(result, indent=2)
