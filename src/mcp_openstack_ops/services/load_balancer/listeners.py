"""
Load Balancer Listener Management Module

This module provides comprehensive load balancer listener management operations
including creating, updating, deleting, and querying listeners.
"""

import logging
from typing import Any

from ...connection import get_openstack_connection
from ...paging import Page, list_page

logger = logging.getLogger(__name__)


def listener_load_balancer_ids(listener) -> list:
    """Return the load balancer IDs a listener is attached to.

    The SDK exposes ``load_balancer_id`` (body key ``loadbalancer_id``) and
    ``load_balancers`` (a list of ``{'id': ...}`` references).
    """
    ids = []
    lb_id = getattr(listener, 'load_balancer_id', None)
    if lb_id:
        ids.append(lb_id)
    for ref in getattr(listener, 'load_balancers', None) or []:
        ref_id = ref.get('id') if isinstance(ref, dict) else getattr(ref, 'id', None)
        if ref_id and ref_id not in ids:
            ids.append(ref_id)
    return ids


def _listener_load_balancer_id(listener):
    ids = listener_load_balancer_ids(listener)
    return ids[0] if ids else None


def listener_belongs_to_load_balancer(listener, lb_id: str) -> bool:
    """True unless the listener reports load balancer IDs that exclude lb_id."""
    ids = listener_load_balancer_ids(listener)
    return not ids or lb_id in ids


TLS_PREREQUISITE_HINT = (
    'Octavia could not use the TLS certificate. Check that the secret exists in '
    'this project, is ACTIVE, holds a PKCS#12 bundle (or is a certificate '
    'container), and that the cloud meets the Barbican prerequisites in '
    'docs/barbican-tls-guide.md.'
)


def _tls_attrs(conn, kwargs) -> dict[str, Any]:
    """Resolve TLS secret names to the Barbican hrefs Octavia expects."""
    from ..key_manager import resolve_secret_ref
    attrs = {}
    if kwargs.get('default_tls_container_ref'):
        attrs['default_tls_container_ref'] = resolve_secret_ref(
            conn, kwargs['default_tls_container_ref'])
    if kwargs.get('sni_container_refs'):
        attrs['sni_container_refs'] = [
            resolve_secret_ref(conn, ref) for ref in kwargs['sni_container_refs']]
    return attrs


def _status_info(listener) -> dict[str, Any]:
    """Octavia states; creation is asynchronous, so callers poll these."""
    return {
        'provisioning_status': getattr(listener, 'provisioning_status', None),
        'operating_status': getattr(listener, 'operating_status', None),
    }


def _tls_info(listener) -> dict[str, Any]:
    return {
        'default_tls_container_ref': getattr(listener, 'default_tls_container_ref', None),
        'sni_container_refs': getattr(listener, 'sni_container_refs', None) or [],
    }


def _with_tls_hint(message: str) -> str:
    text = message.lower()
    if any(word in text for word in ('certificate', 'tls', 'barbican', 'secret')):
        return f'{message}. {TLS_PREREQUISITE_HINT}'
    return message



def get_load_balancer_listeners(lb_name_or_id: str,
                                page: Page | None = None) -> dict[str, Any]:
    """
    Get listeners for a specific load balancer.
    
    Args:
        lb_name_or_id: Load balancer name or ID
    
    Returns:
        Dictionary containing listeners information
    """
    try:
        conn = get_openstack_connection()
        
        # Find load balancer
        lb = conn.load_balancer.find_load_balancer(lb_name_or_id)
        if not lb:
            return {
                'success': False,
                'message': f'Load balancer not found: {lb_name_or_id}'
            }
        
        # Get listeners
        # page reads only that page of the load balancer's listeners.
        listeners = list_page(page, lambda **kw: conn.load_balancer.listeners(
            load_balancer_id=lb.id, **kw))
        listener_details = []
        
        for listener in listeners:
            if not listener_belongs_to_load_balancer(listener, lb.id):
                continue
            listener_info = {
                'id': listener.id,
                'name': listener.name,
                'description': listener.description,
                'protocol': listener.protocol,
                'protocol_port': listener.protocol_port,
                'admin_state_up': listener.is_admin_state_up,
                'loadbalancer_id': _listener_load_balancer_id(listener),
                'default_pool_id': getattr(listener, 'default_pool_id', None),
                'connection_limit': listener.connection_limit,
                **_status_info(listener),
                **_tls_info(listener),
                'created_at': getattr(listener, 'created_at', None),
                'updated_at': getattr(listener, 'updated_at', None)
            }
            listener_details.append(listener_info)
        
        return {
            'success': True,
            'load_balancer': {
                'id': lb.id,
                'name': lb.name
            },
            'listeners': listener_details,
            'listener_count': len(listener_details)
        }
        
    except Exception as e:
        logger.error(f"Failed to get load balancer listeners: {e}")
        return {
            'success': False,
            'message': f'Failed to get load balancer listeners: {e!s}',
            'error': str(e)
        }


def set_load_balancer_listener(action: str, **kwargs) -> dict[str, Any]:
    """
    Comprehensive load balancer listener management operations.
    
    Args:
        action: Action to perform (create, delete, set, unset, show, stats)
        **kwargs: Additional parameters based on action
    
    Returns:
        Dictionary containing operation results
    """
    try:
        conn = get_openstack_connection()
        
        logger.info(f"Managing load balancer listener with action: {action}")
        
        if action == "create":
            name = kwargs.get('name')
            lb_name_or_id = kwargs.get('lb_name_or_id')
            protocol = kwargs.get('protocol')
            protocol_port = kwargs.get('protocol_port')
            
            if not all([name, lb_name_or_id, protocol, protocol_port]):
                return {
                    'success': False,
                    'message': 'name, lb_name_or_id, protocol, and protocol_port are required'
                }
            if (protocol.upper() == 'TERMINATED_HTTPS'
                    and not kwargs.get('default_tls_container_ref')):
                return {
                    'success': False,
                    'message': ('default_tls_container_ref (Barbican secret name, '
                                'ID or href) is required for TERMINATED_HTTPS')
                }

            # Find load balancer
            lb = conn.load_balancer.find_load_balancer(lb_name_or_id)
            if not lb:
                return {
                    'success': False,
                    'message': f'Load balancer not found: {lb_name_or_id}'
                }
            
            listener_params = {
                'name': name,
                'loadbalancer_id': lb.id,
                'protocol': protocol.upper(),
                'protocol_port': int(protocol_port),
                'description': kwargs.get('description', ''),
                'admin_state_up': kwargs.get('admin_state_up', True),
                'connection_limit': kwargs.get('connection_limit'),
                'default_pool_id': kwargs.get('default_pool_id'),
                **_tls_attrs(conn, kwargs),
            }

            # Remove None values
            listener_params = {k: v for k, v in listener_params.items() if v is not None}

            listener = conn.load_balancer.create_listener(**listener_params)
            
            return {
                'success': True,
                'message': f'Listener creation accepted: {listener.name}; check provisioning_status before use',
                'listener': {
                    'id': listener.id,
                    'name': listener.name,
                    'protocol': listener.protocol,
                    'protocol_port': listener.protocol_port,
                    'admin_state_up': listener.is_admin_state_up,
                    **_status_info(listener),
                    **_tls_info(listener),
                }
            }
        
        elif action == "delete":
            listener_name_or_id = kwargs.get('listener_name_or_id')
            if not listener_name_or_id:
                return {
                    'success': False,
                    'message': 'listener_name_or_id is required for deletion'
                }
            
            listener = conn.load_balancer.find_listener(listener_name_or_id)
            if not listener:
                return {
                    'success': False,
                    'message': f'Listener not found: {listener_name_or_id}'
                }
            
            conn.load_balancer.delete_listener(listener.id)
            return {
                'success': True,
                'message': f'Listener deletion accepted: {listener.name}'
            }
        
        elif action in ["set", "update"]:
            listener_name_or_id = kwargs.get('listener_name_or_id')
            if not listener_name_or_id:
                return {
                    'success': False,
                    'message': 'listener_name_or_id is required for update'
                }
            
            listener = conn.load_balancer.find_listener(listener_name_or_id)
            if not listener:
                return {
                    'success': False,
                    'message': f'Listener not found: {listener_name_or_id}'
                }
            
            update_params = {}
            for key in ['name', 'description', 'admin_state_up', 'connection_limit', 'default_pool_id']:
                if key in kwargs:
                    update_params[key] = kwargs[key]
            update_params.update(_tls_attrs(conn, kwargs))
            
            if not update_params:
                return {
                    'success': False,
                    'message': 'No update parameters provided'
                }
            
            updated_listener = conn.load_balancer.update_listener(listener.id, **update_params)
            return {
                'success': True,
                'message': f'Listener update accepted: {updated_listener.name}; check provisioning_status before use',
                'listener': {
                    'id': updated_listener.id,
                    'name': updated_listener.name,
                    'description': updated_listener.description,
                    'admin_state_up': updated_listener.is_admin_state_up,
                    **_status_info(updated_listener),
                    **_tls_info(updated_listener),
                }
            }
        
        elif action == "unset":
            listener_name_or_id = kwargs.get('listener_name_or_id')
            if not listener_name_or_id:
                return {
                    'success': False,
                    'message': 'listener_name_or_id is required for unset'
                }
            
            listener = conn.load_balancer.find_listener(listener_name_or_id)
            if not listener:
                return {
                    'success': False,
                    'message': f'Listener not found: {listener_name_or_id}'
                }
            
            unset_params = {}
            # Unset operations: clear description, connection_limit, default_pool_id
            if kwargs.get('description'):
                unset_params['description'] = ''
            if kwargs.get('connection_limit'):
                unset_params['connection_limit'] = None
            if kwargs.get('default_pool_id'):
                unset_params['default_pool_id'] = None
            
            if unset_params:
                updated_listener = conn.load_balancer.update_listener(listener.id, **unset_params)
                return {
                    'success': True,
                    'message': f'Listener settings cleared: {updated_listener.name}'
                }
            else:
                return {
                    'success': False,
                    'message': 'No unset parameters specified'
                }
        
        elif action == "stats":
            listener_name_or_id = kwargs.get('listener_name_or_id')
            if not listener_name_or_id:
                return {
                    'success': False,
                    'message': 'listener_name_or_id is required for stats'
                }
            
            listener = conn.load_balancer.find_listener(listener_name_or_id)
            if not listener:
                return {
                    'success': False,
                    'message': f'Listener not found: {listener_name_or_id}'
                }
            
            # Get listener statistics
            try:
                stats = conn.load_balancer.get_listener_statistics(listener.id)
                return {
                    'success': True,
                    'listener_stats': {
                        'bytes_in': getattr(stats, 'bytes_in', 0),
                        'bytes_out': getattr(stats, 'bytes_out', 0),
                        'active_connections': getattr(stats, 'active_connections', 0),
                        'total_connections': getattr(stats, 'total_connections', 0),
                        'request_errors': getattr(stats, 'request_errors', 0)
                    }
                }
            except Exception as e:
                return {
                    'success': False,
                    'message': f'Failed to get listener statistics: {e!s}'
                }
        
        elif action == "show":
            listener_name_or_id = kwargs.get('listener_name_or_id')
            if not listener_name_or_id:
                return {
                    'success': False,
                    'message': 'listener_name_or_id is required'
                }
            
            listener = conn.load_balancer.find_listener(listener_name_or_id)
            if not listener:
                return {
                    'success': False,
                    'message': f'Listener not found: {listener_name_or_id}'
                }
            
            return {
                'success': True,
                'listener': {
                    'id': listener.id,
                    'name': listener.name,
                    'description': listener.description,
                    'protocol': listener.protocol,
                    'protocol_port': listener.protocol_port,
                    'admin_state_up': listener.is_admin_state_up,
                    'loadbalancer_id': _listener_load_balancer_id(listener),
                    'default_pool_id': getattr(listener, 'default_pool_id', None),
                    'connection_limit': listener.connection_limit,
                    **_status_info(listener),
                    **_tls_info(listener),
                }
            }

        else:
            return {
                'success': False,
                'message': f'Unknown action "{action}". Supported: create, delete, set, unset, show, stats'
            }
            
    except Exception as e:
        logger.error(f"Failed to manage listener: {e}")
        return {
            'success': False,
            'message': _with_tls_hint(f'Failed to manage listener: {e!s}'),
            'error': str(e)
        }