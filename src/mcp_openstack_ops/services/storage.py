"""
OpenStack Storage (Cinder) Service Functions

This module contains functions for managing volumes, snapshots, backups,
volume types, and other storage-related components.
"""

import inspect
import logging
import os
import re
from typing import Any
from urllib.parse import urlsplit

from ..paging import Page, list_page

# Configure logging
logger = logging.getLogger(__name__)

CINDER_UNAVAILABLE = 'Block Storage (Cinder) service is not available in this cloud'
_URL_PATTERN = re.compile(r"https?://[^\s'\"<>]+")


def _volume_port() -> int | None:
    from ..settings import endpoint_source
    try:
        if endpoint_source() == 'catalog':
            # Catalog endpoints do not use OS_VOLUME_PORT; an absent Cinder is
            # reported as a missing catalog entry instead.
            return None
        return int(os.environ.get('OS_VOLUME_PORT', '8776'))
    except ValueError:
        return None


def _mentions_volume_endpoint(text: str) -> bool:
    """True when an error names a URL on the configured Cinder port.

    With OS_ENDPOINT_SOURCE=configured, both connection modes build the
    block-storage endpoint override from OS_VOLUME_PORT, so a connection or
    discovery failure against that port is a failure to reach Cinder rather
    than another service.
    """
    port = _volume_port()
    for url in _URL_PATTERN.findall(text):
        try:
            if urlsplit(url).port == port:
                return True
        except ValueError:
            continue
    return False


def _is_block_storage_unavailable(exc: BaseException) -> bool:
    """Recognize the errors openstacksdk raises when Cinder is absent.

    Without Cinder the endpoint override points at an unserved URL, so the SDK
    fails while building the block-storage proxy: 4.9 dereferences missing
    endpoint data (AttributeError on ``api_version``), 4.22 raises
    ServiceDiscoveryException ("No endpoint data found").
    """
    from openstack import exceptions as sdk_exceptions
    text = str(exc)
    if isinstance(exc, AttributeError):
        return "'NoneType' object has no attribute 'api_version'" in text
    if isinstance(exc, (sdk_exceptions.EndpointNotFound,
                        sdk_exceptions.ServiceDisabledException)):
        return True
    if isinstance(exc, sdk_exceptions.ServiceDiscoveryException):
        return 'block-storage' in text or 'volume' in text
    try:
        from keystoneauth1 import exceptions as ksa_exceptions
    except ImportError:  # pragma: no cover - keystoneauth ships with the SDK
        return False
    if isinstance(exc, ksa_exceptions.EndpointNotFound):
        return True
    if isinstance(exc, (ksa_exceptions.ConnectFailure,
                        ksa_exceptions.DiscoveryFailure)):
        return _mentions_volume_endpoint(text)
    return False


def block_storage_unavailable_message(exc: BaseException) -> str | None:
    """Return a clear message when ``exc`` means Cinder is unavailable.

    The original error text is kept, with endpoint URLs replaced so private
    endpoints are not exposed. Returns None for any other error.
    """
    if not _is_block_storage_unavailable(exc):
        return None
    detail = _URL_PATTERN.sub('<endpoint>', str(exc)) or type(exc).__name__
    return f'{CINDER_UNAVAILABLE}: {detail}'


def _storage_error_text(exc: BaseException) -> str:
    """Error text for storage failures: the Cinder message when it applies."""
    return block_storage_unavailable_message(exc) or str(exc)


def _storage_failure(message: str, exc: BaseException) -> dict[str, Any]:
    unavailable = block_storage_unavailable_message(exc)
    return {'success': False, 'message': unavailable or message,
            'error': unavailable or str(exc)}


def _list_all_projects(list_resources: Any, page: Page | None = None) -> list[Any]:
    """List with all_projects=True, turning a policy denial into its message.

    With a page, only that page is read from the API.
    """
    from ..connection import raise_if_cross_project_denied
    try:
        return list_page(page, lambda **kw: list_resources(all_projects=True, **kw))
    except Exception as e:
        raise_if_cross_project_denied(e)
        raise


PROJECT_ATTRIBUTE_HIDDEN = (
    "OpenStack policy hid the owner project of every row from this credential, "
    "so the result cannot show whether other projects were included"
)


def _cross_project_list(conn: Any, list_resources: Any, key: str,
                        owners: dict[str, str] | None = None,
                        page: Page | None = None) -> dict[str, Any]:
    """List across projects; rows carry project_name and the result a scope.

    Cinder shows a backup's or group's owner project only to administrators
    (the *_project_attribute policies), so owners may fill in a missing one.
    """
    from ..connection import cross_project_items_scope, get_project_names
    rows = [resource.to_dict() for resource in _list_all_projects(list_resources, page)]
    names = get_project_names(conn)
    for row in rows:
        if not row.get('project_id') and owners:
            row['project_id'] = owners.get(row.get('id'))
        row['project_name'] = names.get(row.get('project_id'))
    scope = cross_project_items_scope(rows)
    if rows and not any(row.get('project_id') for row in rows):
        scope['warning'] = PROJECT_ATTRIBUTE_HIDDEN
    return {'success': True, key: rows, 'count': len(rows), 'scope': scope}


def _group_owners(api: Any) -> dict[str, str]:
    """Map group IDs to owner projects; Cinder returns them from 3.58 on."""
    try:
        response = api.get('/groups/detail?all_tenants=1', microversion='3.58',
                           raise_exc=True)
        return {group['id']: group['project_id']
                for group in response.json().get('groups', [])
                if group.get('project_id')}
    except Exception as e:
        logger.warning("Could not read volume group owners: %s", type(e).__name__)
        return {}


def get_volume_list(all_projects: bool = False,
                    page: Page | None = None) -> list[dict[str, Any]]:
    """
    Get list of volumes with detailed information for current project.
    
    Args:
        all_projects: List volumes of every project the credential's OpenStack
            policy allows (requires ALLOW_CROSS_PROJECT_READ=true). Each volume
            then carries project_id and project_name.
        page: Read only this page from Cinder (default: every volume)

    Returns:
        List of volume dictionaries for current project
    """
    try:
        # Import here to avoid circular imports
        from ..connection import (
            get_current_project_id,
            get_openstack_connection,
            get_project_names,
            require_cross_project_read,
            validate_resource_ownership,
        )
        if all_projects:
            require_cross_project_read()
        conn = get_openstack_connection()
        current_project_id = get_current_project_id()
        volumes = []
        project_names: dict[str, str] = {}
        if all_projects:
            listed = _list_all_projects(conn.volume.volumes, page)
            project_names = get_project_names(conn)
        else:
            listed = list_page(page, lambda **kw: conn.volume.volumes(**kw),
                               keep=lambda volume: validate_resource_ownership(volume, "Volume"))
        
        for volume in listed:
            # OpenStack policy already decided which projects are visible.
            if all_projects or validate_resource_ownership(volume, "Volume"):
                # Get attachment information
                attachments = []
                for attachment in getattr(volume, 'attachments', []):
                    attachments.append({
                        'server_id': attachment.get('server_id', 'unknown'),
                        'attachment_id': attachment.get('attachment_id', 'unknown'),
                        'device': attachment.get('device', 'unknown'),
                        'attached_at': attachment.get('attached_at', 'unknown')
                    })
                
                volumes.append({
                    'id': volume.id,
                    'name': getattr(volume, 'name', 'unnamed'),
                    'status': getattr(volume, 'status', 'unknown'),
                    'size': getattr(volume, 'size', 0),
                    'volume_type': getattr(volume, 'volume_type', 'unknown'),
                    'bootable': getattr(volume, 'is_bootable', False),
                    'encrypted': getattr(volume, 'is_encrypted', False),
                    'multiattach': getattr(volume, 'is_multiattach', False),
                    'availability_zone': getattr(volume, 'availability_zone', 'unknown'),
                    # Never default another project's volume to this project.
                    'project_id': (getattr(volume, 'project_id', None) if all_projects
                                   else getattr(volume, 'project_id', current_project_id)),
                    'created_at': str(getattr(volume, 'created_at', 'unknown')),
                    'updated_at': str(getattr(volume, 'updated_at', 'unknown')),
                    'description': getattr(volume, 'description', ''),
                    'metadata': getattr(volume, 'metadata', {}),
                    'source_volid': getattr(volume, 'source_volume_id', None),
                    'snapshot_id': getattr(volume, 'snapshot_id', None),
                    'image_id': getattr(volume, 'image_id', None),
                    'attachments': attachments,
                    'attachment_count': len(attachments)
                })
                if all_projects:
                    volumes[-1]['project_name'] = project_names.get(volumes[-1]['project_id'])
        
        logger.info(f"Retrieved {len(volumes)} volumes for project {current_project_id}")
        return volumes
    except Exception as e:
        from ..connection import CrossProjectReadError
        if isinstance(e, CrossProjectReadError):
            raise
        logger.error(f"Failed to get volume list: {e}")
        unavailable = block_storage_unavailable_message(e)
        if unavailable:
            raise RuntimeError(
                f"OpenStack resource query failed: {unavailable}") from None
        raise RuntimeError("OpenStack resource query failed") from None


def set_volume(volume_name: str, action: str, **kwargs) -> dict[str, Any]:
    """
    Manage volumes (create, delete, extend, attach, detach, snapshot).
    
    Args:
        volume_name: Name of the volume
        action: Action to perform
        **kwargs: Additional parameters depending on action
    
    Returns:
        Result of the volume operation
    """
    try:
        # Import here to avoid circular imports
        from ..connection import get_openstack_connection
        conn = get_openstack_connection()
        
        if action.lower() == 'list':
            volumes = []
            for volume in conn.volume.volumes():
                volumes.append({
                    'id': volume.id,
                    'name': getattr(volume, 'name', 'unnamed'),
                    'status': getattr(volume, 'status', 'unknown'),
                    'size': getattr(volume, 'size', 0),
                    'volume_type': getattr(volume, 'volume_type', 'unknown'),
                    'bootable': getattr(volume, 'is_bootable', False)
                })
            return {
                'success': True,
                'volumes': volumes,
                'count': len(volumes)
            }
            
        elif action.lower() == 'create':
            size = kwargs.get('size', 1)
            volume_type = kwargs.get('volume_type', kwargs.get('type'))
            description = kwargs.get('description', '')
            image_id = kwargs.get('image_id', kwargs.get('image'))
            snapshot_id = kwargs.get('snapshot_id', kwargs.get('snapshot'))
            availability_zone = kwargs.get('availability_zone', kwargs.get('az'))
            
            create_params = {
                'name': volume_name,
                'size': int(size),
                'description': description
            }
            
            if kwargs.get('source_snapshot'):
                from ..connection import find_resource_by_name_or_id
                snapshot = find_resource_by_name_or_id(
                    conn.volume.snapshots(), kwargs['source_snapshot'], "Snapshot")
                if not snapshot:
                    return {
                        'success': False,
                        'message': (f'Snapshot "{kwargs["source_snapshot"]}" not found '
                                    'or not accessible in current project')
                    }
                snapshot_id = snapshot.id
                # Cinder sizes the volume from the snapshot when size is omitted;
                # a smaller size would be rejected.
                if int(size) <= int(getattr(snapshot, 'size', 0) or 0):
                    del create_params['size']

            if volume_type:
                create_params['volume_type'] = volume_type
            if image_id:
                create_params['image_id'] = image_id
            if snapshot_id:
                create_params['snapshot_id'] = snapshot_id
            if availability_zone:
                create_params['availability_zone'] = availability_zone
            
            volume = conn.volume.create_volume(**create_params)
            
            return {
                'success': True,
                'message': f'Volume "{volume_name}" creation accepted; check status before use',
                'volume': {
                    'id': volume.id,
                    'name': getattr(volume, 'name', 'unnamed'),
                    'status': getattr(volume, 'status', 'unknown'),
                    'size': getattr(volume, 'size', 0),
                    'volume_type': getattr(volume, 'volume_type', 'unknown')
                }
            }
            
        elif action.lower() == 'delete':
            # Find the volume using secure project-scoped lookup
            from ..connection import (
                find_resource_by_name_or_id,
                get_openstack_connection,
            )
            conn = get_openstack_connection()
            
            volume = find_resource_by_name_or_id(
                conn.volume.volumes(), 
                volume_name, 
                "Volume"
            )

            if not volume:
                return {
                    'success': False,
                    'message': f'Volume "{volume_name}" not found or not accessible in current project'
                }
            
            # Check if volume is attached
            if getattr(volume, 'attachments', []):
                force = kwargs.get('force', False)
                if not force:
                    return {
                        'success': False,
                        'message': f'Volume "{volume_name}" is attached. Use force=True to delete anyway'
                    }
            
            conn.volume.delete_volume(volume, force=kwargs.get('force', False))
            
            return {
                'success': True,
                'message': f'Volume "{volume_name}" deletion accepted'
            }
            
        elif action.lower() == 'extend':
            new_size = kwargs.get('new_size') or kwargs.get('size')
            if not new_size:
                return {
                    'success': False,
                    'message': 'size parameter is required for extend action'
                }
            
            # Find the volume
            volume = None
            for vol in conn.volume.volumes():
                if getattr(vol, 'name', '') == volume_name or vol.id == volume_name:
                    volume = vol
                    break
            
            if not volume:
                return {
                    'success': False,
                    'message': f'Volume "{volume_name}" not found'
                }
            
            current_size = getattr(volume, 'size', 0)
            new_size = int(new_size)
            
            if new_size <= current_size:
                return {
                    'success': False,
                    'message': f'New size ({new_size}GB) must be greater than current size ({current_size}GB)'
                }
            
            conn.volume.extend_volume(volume, size=new_size)
            
            return {
                'success': True,
                'message': (f'Volume "{volume_name}" extension from {current_size}GB '
                            f'to {new_size}GB accepted; check status before use')
            }
            
        elif action.lower() == 'attach':
            instance = (kwargs.get('instance_name') or kwargs.get('instance_id')
                        or kwargs.get('server_id'))
            if not instance:
                return {
                    'success': False,
                    'message': 'instance_name or instance_id is required for attach action'
                }
            return set_server_volume(
                instance, 'attach', volume_name=volume_name,
                device=kwargs.get('device'),
            )

        elif action.lower() == 'detach':
            from ..connection import find_resource_by_name_or_id
            volume = find_resource_by_name_or_id(
                conn.volume.volumes(), volume_name, "Volume"
            )

            if not volume:
                return {
                    'success': False,
                    'message': f'Volume "{volume_name}" not found'
                }
            
            attachments = getattr(volume, 'attachments', [])
            if not attachments:
                return {
                    'success': False,
                    'message': f'Volume "{volume_name}" is not attached'
                }
            
            # Validate every attachment before changing any server.
            servers = list(conn.compute.servers())
            targets = [find_resource_by_name_or_id(
                servers, attachment.get('server_id'), "Instance"
            ) for attachment in attachments]
            if not all(targets):
                return {
                    'success': False,
                    'message': 'Attached server not found or not accessible in current project'
                }
            for server in targets:
                conn.compute.delete_volume_attachment(server.id, volume.id)

            return {
                'success': True,
                'message': f'Volume "{volume_name}" detachment accepted; check status before use'
            }
            
        elif action.lower() == 'snapshot':
            snapshot_name = kwargs.get('snapshot_name', f'{volume_name}-snapshot')
            description = kwargs.get('description', f'Snapshot of {volume_name}')
            force = kwargs.get('force', False)
            
            # Find the volume
            volume = None
            for vol in conn.volume.volumes():
                if getattr(vol, 'name', '') == volume_name or vol.id == volume_name:
                    volume = vol
                    break
            
            if not volume:
                return {
                    'success': False,
                    'message': f'Volume "{volume_name}" not found'
                }
            
            snapshot = conn.volume.create_snapshot(
                volume_id=volume.id,
                name=snapshot_name,
                description=description,
                force=force
            )
            
            return {
                'success': True,
                'message': f'Snapshot "{snapshot_name}" creation accepted; check status before use',
                'snapshot': {
                    'id': snapshot.id,
                    'name': getattr(snapshot, 'name', 'unnamed'),
                    'status': getattr(snapshot, 'status', 'unknown'),
                    'volume_id': getattr(snapshot, 'volume_id', 'unknown')
                }
            }
            
        elif action.lower() == 'upload_to_image':
            return _upload_volume_to_image(conn, volume_name, **kwargs)

        else:
            return {
                'success': False,
                'message': (f'Unknown action "{action}". Supported: create, delete, '
                            'extend, attach, detach, snapshot, upload_to_image, list')
            }
            
    except Exception as e:
        logger.error(f"Failed to manage volume: {e}")
        error = _storage_error_text(e)
        return {
            'success': False,
            'message': f'Failed to manage volume: {error}',
            'error': error
        }


def _upload_volume_to_image(conn: Any, volume_name: str, **kwargs) -> dict[str, Any]:
    """Ask Cinder to copy a project volume into a new Glance image.

    Cinder writes the data to Glance itself; no image bytes pass through this
    server. The copy is asynchronous: the volume shows ``uploading`` and the
    image ``queued``/``saving`` until it becomes ``active``.
    """
    from ..connection import find_resource_by_name_or_id

    image_name = (kwargs.get('image_name') or '').strip()
    if not image_name:
        return {'success': False, 'message': 'image_name is required for upload_to_image'}
    volume = find_resource_by_name_or_id(conn.volume.volumes(), volume_name, "Volume")
    if not volume:
        return {
            'success': False,
            'message': f'Volume "{volume_name}" not found or not accessible in current project'
        }
    force = bool(kwargs.get('force', False))
    if volume.status != 'available' and not (force and volume.status == 'in-use'):
        return {
            'success': False,
            'message': (f'Volume "{volume_name}" is {volume.status}; upload_to_image needs '
                        'an available volume, or an in-use one with force=True (the image '
                        'may then be inconsistent)')
        }

    options = {key: kwargs[key] for key in
               ('disk_format', 'container_format', 'visibility', 'protected')
               if kwargs.get(key) is not None}
    try:
        upload = conn.volume.upload_volume_to_image(
            volume, image_name, force=force, **options)
    except Exception as exc:
        if not (force and volume.status == 'in-use'
                and 'must be available' in str(exc)):
            raise
        # Cinder accepts force only when enable_force_upload=True (default False).
        return {
            'success': False,
            'message': (
                f'Cinder refused to upload in-use volume "{volume_name}" with force: '
                'this cloud does not set enable_force_upload=True (the Cinder default '
                'is False). Without changing Cinder, use set_instance action="snapshot" '
                'on the volume-backed server (Nova creates a Cinder snapshot of the '
                'boot volume), set_volume action="create" with source_snapshot, then '
                'upload_to_image from that available volume.'),
            'error': str(exc),
        }
    image_id = upload.get('image_id')

    image: dict[str, Any] = {
        'id': image_id, 'name': upload.get('image_name', image_name),
        'disk_format': upload.get('disk_format'),
        'container_format': upload.get('container_format'),
        'visibility': upload.get('visibility'),
        'protected': upload.get('protected'),
    }
    try:
        image['status'] = conn.image.get_image(image_id).status
    except Exception as exc:
        image['status'] = None
        image['status_error'] = str(exc)
    try:
        volume_status = conn.volume.get_volume(volume.id).status
    except Exception as exc:
        volume_status = None
        image['volume_status_error'] = str(exc)

    return {
        'success': True,
        'accepted': True,
        'message': (f'Upload of volume "{volume_name}" to image "{image_name}" accepted; '
                    'the image is usable only when its status is active and the volume '
                    'returns to its previous status'),
        'image': image,
        'volume': {'id': volume.id, 'name': volume.name, 'status': volume_status},
    }


def get_volume_types(page: Page | None = None) -> list[dict[str, Any]]:
    """
    Get list of volume types.

    Args:
        page: Read only this page from Cinder (default: every type)

    Returns:
        List of volume type dictionaries
    """
    try:
        # Import here to avoid circular imports
        from ..connection import get_openstack_connection
        conn = get_openstack_connection()
        volume_types = []
        
        # Cinder lists only public types to administrators unless is_public is
        # the string "None"; a Python None is dropped from the query string.
        for vol_type in list_page(page, lambda **kw: conn.volume.types(
                is_public='None', **kw)):
            volume_types.append({
                'id': vol_type.id,
                'name': getattr(vol_type, 'name', 'unnamed'),
                'description': getattr(vol_type, 'description', ''),
                'is_public': getattr(vol_type, 'is_public', True),
                'extra_specs': getattr(vol_type, 'extra_specs', {}),
                'created_at': str(getattr(vol_type, 'created_at', 'unknown')),
                'updated_at': str(getattr(vol_type, 'updated_at', 'unknown'))
            })
        
        return volume_types
    except Exception as e:
        logger.error(f"Failed to get volume types: {e}")
        # Do not fabricate a placeholder volume type: callers report the error.
        unavailable = block_storage_unavailable_message(e)
        if unavailable:
            raise RuntimeError(unavailable) from e
        raise


def get_volume_snapshots(all_projects: bool = False,
                         page: Page | None = None) -> list[dict[str, Any]]:
    """
    Get list of volume snapshots for current project.
    
    Args:
        all_projects: List snapshots of every project the credential's
            OpenStack policy allows (requires ALLOW_CROSS_PROJECT_READ=true).
            Each snapshot then carries project_name.
        page: Read only this page from Cinder (default: every snapshot)

    Returns:
        List of snapshot dictionaries for current project
    """
    try:
        # Import here to avoid circular imports
        from ..connection import (
            get_openstack_connection,
            get_project_names,
            require_cross_project_read,
        )
        if all_projects:
            require_cross_project_read()
        conn = get_openstack_connection()
        current_project_id = conn.current_project_id
        snapshots = []
        project_names: dict[str, str] = {}
        if all_projects:
            listed = _list_all_projects(conn.volume.snapshots, page)
            project_names = get_project_names(conn)
        else:
            listed = list_page(page, lambda **kw: conn.volume.snapshots(**kw),
                               keep=lambda snapshot: getattr(snapshot, 'project_id', None)
                               == current_project_id)
        
        for snapshot in listed:
            # Filter by current project
            snapshot_project_id = getattr(snapshot, 'project_id', None)
            if all_projects or snapshot_project_id == current_project_id:
                snapshots.append({
                    'id': snapshot.id,
                    'name': getattr(snapshot, 'name', 'unnamed'),
                    'description': getattr(snapshot, 'description', ''),
                    'status': getattr(snapshot, 'status', 'unknown'),
                    'size': getattr(snapshot, 'size', 0),
                    'volume_id': getattr(snapshot, 'volume_id', 'unknown'),
                    'project_id': snapshot_project_id,
                    'created_at': str(getattr(snapshot, 'created_at', 'unknown')),
                    'updated_at': str(getattr(snapshot, 'updated_at', 'unknown')),
                    'metadata': getattr(snapshot, 'metadata', {})
                })
                if all_projects:
                    snapshots[-1]['project_name'] = project_names.get(snapshot_project_id)
        
        logger.info(f"Retrieved {len(snapshots)} snapshots for project {current_project_id}")
        return snapshots
    except Exception as e:
        from ..connection import CrossProjectReadError
        if isinstance(e, CrossProjectReadError):
            raise
        logger.error(f"Failed to get volume snapshots: {e}")
        unavailable = block_storage_unavailable_message(e)
        if unavailable:
            raise RuntimeError(
                f"OpenStack resource query failed: {unavailable}") from None
        raise RuntimeError("OpenStack resource query failed") from None


def set_snapshot(snapshot_name: str, action: str, **kwargs) -> dict[str, Any]:
    """
    Manage volume snapshots (create, delete, restore).
    
    Args:
        snapshot_name: Name of the snapshot
        action: Action to perform
        **kwargs: Additional parameters
    
    Returns:
        Result of the snapshot operation
    """
    try:
        # Import here to avoid circular imports
        from ..connection import get_openstack_connection
        conn = get_openstack_connection()
        
        if action.lower() == 'list':
            snapshots = []
            for snapshot in conn.volume.snapshots():
                snapshots.append({
                    'id': snapshot.id,
                    'name': getattr(snapshot, 'name', 'unnamed'),
                    'status': getattr(snapshot, 'status', 'unknown'),
                    'size': getattr(snapshot, 'size', 0),
                    'volume_id': getattr(snapshot, 'volume_id', 'unknown')
                })
            return {
                'success': True,
                'snapshots': snapshots,
                'count': len(snapshots)
            }
            
        elif action.lower() == 'create':
            volume_id = kwargs.get('volume_id')
            description = kwargs.get('description', f'Snapshot {snapshot_name}')
            force = kwargs.get('force', False)
            
            if not volume_id:
                return {
                    'success': False,
                    'message': 'volume_id is required for create action'
                }
            
            snapshot = conn.volume.create_snapshot(
                volume_id=volume_id,
                name=snapshot_name,
                description=description,
                force=force
            )
            
            return {
                'success': True,
                'message': f'Snapshot "{snapshot_name}" creation accepted; check status before use',
                'snapshot': {
                    'id': snapshot.id,
                    'name': getattr(snapshot, 'name', 'unnamed'),
                    'status': getattr(snapshot, 'status', 'unknown'),
                    'volume_id': getattr(snapshot, 'volume_id', 'unknown')
                }
            }
            
        elif action.lower() == 'delete':
            # Find the snapshot
            snapshot = None
            for snap in conn.volume.snapshots():
                if getattr(snap, 'name', '') == snapshot_name or snap.id == snapshot_name:
                    snapshot = snap
                    break
            
            if not snapshot:
                return {
                    'success': False,
                    'message': f'Snapshot "{snapshot_name}" not found'
                }
            
            conn.volume.delete_snapshot(snapshot)
            
            return {
                'success': True,
                'message': f'Snapshot "{snapshot_name}" deletion accepted'
            }
            
        elif action.lower() == 'restore':
            volume_name = kwargs.get('volume_name', kwargs.get('name'))
            volume_size = kwargs.get('volume_size', kwargs.get('size'))
            
            if not volume_name:
                return {
                    'success': False,
                    'message': 'volume_name is required for restore action'
                }
            
            # Find the snapshot
            snapshot = None
            for snap in conn.volume.snapshots():
                if getattr(snap, 'name', '') == snapshot_name or snap.id == snapshot_name:
                    snapshot = snap
                    break
            
            if not snapshot:
                return {
                    'success': False,
                    'message': f'Snapshot "{snapshot_name}" not found'
                }
            
            create_params = {
                'name': volume_name,
                'size': volume_size or getattr(snapshot, 'size', 1),
                'snapshot_id': snapshot.id
            }
            
            volume = conn.volume.create_volume(**create_params)
            
            return {
                'success': True,
                'message': (f'Volume "{volume_name}" creation from snapshot '
                            f'"{snapshot_name}" accepted; check status before use'),
                'volume': {
                    'id': volume.id,
                    'name': getattr(volume, 'name', 'unnamed'),
                    'status': getattr(volume, 'status', 'unknown'),
                    'size': getattr(volume, 'size', 0)
                }
            }
            
        else:
            return {
                'success': False,
                'message': f'Unknown action "{action}". Supported: create, delete, restore, list'
            }
            
    except Exception as e:
        logger.error(f"Failed to manage snapshot: {e}")
        error = _storage_error_text(e)
        return {
            'success': False,
            'message': f'Failed to manage snapshot: {error}',
            'error': error
        }


def _restore_backup(api, backup, volume_id, name):
    """Call restore_backup across openstacksdk signatures.

    openstacksdk 4.14 renamed the target argument from ``volume_id`` to
    ``volume``; older releases (such as the locked 4.9) accept only
    ``volume_id``.
    """
    try:
        parameters = inspect.signature(api.restore_backup).parameters
    except (TypeError, ValueError):
        parameters = {}
    target = 'volume' if 'volume' in parameters else 'volume_id'
    return api.restore_backup(backup, **{target: volume_id}, name=name)


def set_volume_backups(action: str, backup_name: str | None = None, **kwargs) -> dict[str, Any]:
    """List, create, show, delete or restore real Cinder backups."""
    from ..connection import CrossProjectReadError, get_openstack_connection

    try:
        action = action.lower()
        if action not in {'list', 'create', 'show', 'delete', 'restore'}:
            raise ValueError('Supported actions: list, create, show, delete, restore')
        if action != 'list' and not (backup_name and backup_name.strip()):
            raise ValueError('backup_name is required')
        api = get_openstack_connection().block_storage
        if action == 'list' and kwargs.get('all_projects'):
            return _cross_project_list(get_openstack_connection(), api.backups, 'backups',
                                       page=kwargs.get('page'))
        if action == 'list':
            backups = [b.to_dict() for b in list_page(
                kwargs.get('page'), lambda **kw: api.backups(**kw))]
            return {'success': True, 'backups': backups, 'count': len(backups)}
        if action == 'create':
            if not kwargs.get('volume_id'):
                raise ValueError('volume_id is required for create')
            backup = api.create_backup(
                volume_id=kwargs['volume_id'], name=backup_name,
                description=kwargs.get('description', ''),
                is_incremental=kwargs.get('incremental', False),
                force=kwargs.get('force', False),
            )
            return {'success': True, 'backup': backup.to_dict(),
                    'message': 'Backup creation accepted; check status before use'}
        backup = api.find_backup(backup_name, ignore_missing=False)
        if action == 'show':
            return {'success': True, 'backup': backup.to_dict()}
        if action == 'delete':
            api.delete_backup(backup, ignore_missing=False)
            return {'success': True, 'message': 'Backup deletion accepted'}
        restored = _restore_backup(
            api, backup, kwargs.get('volume_id'),
            kwargs.get('volume_name') or None,
        )
        return {'success': True, 'restore': restored.to_dict(),
                'message': 'Backup restoration accepted; check status before use'}
    except CrossProjectReadError:
        raise
    except Exception as exc:
        return _storage_failure('Backup operation failed', exc)


def set_volume_groups(action: str, group_name: str | None = None, **kwargs) -> dict[str, Any]:
    """List, create, show or delete Cinder generic volume groups (API >= 3.13)."""
    from ..connection import CrossProjectReadError, get_openstack_connection

    try:
        action = action.lower()
        if action not in {'list', 'create', 'show', 'delete'}:
            raise ValueError('Supported actions: list, create, show, delete')
        if action != 'list' and not (group_name and group_name.strip()):
            raise ValueError('group_name is required')
        conn = get_openstack_connection()
        api = conn.block_storage
        if action == 'list' and kwargs.get('all_projects'):
            return _cross_project_list(conn, api.groups, 'groups', _group_owners(api),
                                       page=kwargs.get('page'))
        if action == 'list':
            groups = [g.to_dict() for g in list_page(
                kwargs.get('page'), lambda **kw: api.groups(**kw))]
            return {'success': True, 'groups': groups, 'count': len(groups)}
        if action == 'create':
            volume_types = kwargs.get('volume_types') or []
            if not volume_types:
                raise ValueError('At least one volume_type is required')
            group_type = api.find_group_type(kwargs.get('group_type', 'default'),
                ignore_missing=False)
            types = [api.find_type(t, ignore_missing=False).id for t in volume_types]
            attrs = {'name': group_name, 'group_type': group_type.id,
                     'volume_types': types, 'description': kwargs.get('description',
                         '')}
            if kwargs.get('availability_zone'):
                attrs['availability_zone'] = kwargs['availability_zone']
            group = api.create_group(**attrs)
            return {'success': True, 'group': group.to_dict(),
                    'message': 'Group creation accepted; check status before use'}
        # Cinder group details may omit project_id on older microversions;
        # the default listing is scoped to the authenticated project by Cinder.
        groups = list(api.groups())
        matches = [g for g in groups if g.id == group_name]
        if not matches:
            matches = [g for g in groups if g.name == group_name]
        if len(matches) != 1:
            raise ValueError('Group not found or name is ambiguous; use an ID')
        group = matches[0]
        if action == 'show':
            return {'success': True, 'group': api.get_group(group.id).to_dict()}
        api.delete_group(group, delete_volumes=kwargs.get('delete_volumes', False))
        return {'success': True, 'message': 'Group deletion accepted'}
    except CrossProjectReadError:
        raise
    except Exception as exc:
        return _storage_failure('Volume group operation failed', exc)


def set_volume_qos(action: str, qos_name: str | None = None, **kwargs) -> dict[str, Any]:
    """Manage Cinder QoS specifications through its authenticated REST proxy."""
    from urllib.parse import quote

    from ..connection import get_openstack_connection

    try:
        action = action.lower()
        actions = {
            'list',
            'create',
            'show',
            'delete',
            'set',
            'associations',
            'associate',
            'disassociate',
            'disassociate_all',
        }
        if action not in actions:
            raise ValueError(f'Supported actions: {", ".join(sorted(actions))}')
        if action != 'list' and not (qos_name and qos_name.strip()):
            raise ValueError('qos_name is required')
        specs = kwargs.get('specs', {})
        if not isinstance(specs, dict):
            raise TypeError('specs must be a JSON object')
        if {'name', 'consumer'} & specs.keys():
            raise ValueError('Use qos_name/consumer instead of reserved spec keys')
        api = get_openstack_connection().block_storage
        if action == 'create':
            consumer = kwargs.get('consumer', 'back-end')
            if consumer not in {'front-end', 'back-end', 'both'}:
                raise ValueError('Invalid consumer')
            response = api.post('/qos-specs', json={
                'qos_specs': {**specs, 'name': qos_name, 'consumer': consumer},
            })
            response.raise_for_status()
            return {'success': True, 'qos_policy': response.json()['qos_specs']}
        response = api.get('/qos-specs')
        response.raise_for_status()
        policies = response.json()['qos_specs']
        if action == 'list':
            return {'success': True, 'qos_policies': policies, 'count': len(policies)}
        matches = [q for q in policies if q['id'] == qos_name]
        if not matches:
            matches = [q for q in policies if q['name'] == qos_name]
        if len(matches) != 1:
            raise ValueError(
                'QoS specification not found or name is ambiguous; use an ID')
        path = '/qos-specs/' + quote(matches[0]['id'], safe='')
        if action == 'associations':
            response = api.get(path + '/associations')
            response.raise_for_status()
            associations = response.json()['qos_associations']
            return {
                'success': True,
                'qos_policy': matches[0],
                'associations': associations,
                'association_count': len(associations),
            }
        if action in {'associate', 'disassociate', 'disassociate_all'}:
            volume_type = kwargs.get('volume_type')
            volume_type_id = None
            if action != 'disassociate_all':
                if not (volume_type and volume_type.strip()):
                    raise ValueError(f'volume_type is required for {action}')
                # Include private types (see get_volume_types).
                types = list(api.types(is_public='None'))
                type_matches = [t for t in types if t.id == volume_type]
                if not type_matches:
                    type_matches = [t for t in types if t.name == volume_type]
                if len(type_matches) != 1:
                    raise ValueError(
                        'Volume type not found or name is ambiguous; use an ID')
                volume_type_id = type_matches[0].id
            operation_path = path + '/' + action
            if volume_type_id is None:
                response = api.get(operation_path)
            else:
                response = api.get(
                    operation_path, params={'vol_type_id': volume_type_id})
            response.raise_for_status()
            response = api.get(path + '/associations')
            response.raise_for_status()
            associations = response.json()['qos_associations']
            associated_ids = {item['id'] for item in associations}
            if action == 'associate':
                confirmed = volume_type_id in associated_ids
            elif action == 'disassociate':
                confirmed = volume_type_id not in associated_ids
            else:
                confirmed = not associations
            state = 'confirmed' if confirmed else 'accepted but not yet confirmed'
            return {
                'success': confirmed,
                'accepted': True,
                'confirmed': confirmed,
                'message': f'QoS {action} {state}',
                'qos_policy': matches[0],
                'associations': associations,
                'association_count': len(associations),
            }
        if action == 'delete':
            response = api.delete(path, params={'force': str(kwargs.get('force',
                False)).lower()})
            response.raise_for_status()
            return {'success': True, 'message': 'QoS deletion accepted'}
        if action == 'set':
            response = api.put(path, json={'qos_specs': specs})
        else:
            response = api.get(path)
        response.raise_for_status()
        return {'success': True, 'qos_policy': response.json()['qos_specs']}
    except Exception as exc:
        return _storage_failure('Volume QoS operation failed', exc)


def get_server_volumes(instance_name: str) -> list[dict[str, Any]]:
    """
    Get volumes attached to a specific server/instance.
    
    Args:
        instance_name: Name or ID of the server
        
    Returns:
        List of attached volumes
    """
    try:
        # Import here to avoid circular imports
        from ..connection import get_openstack_connection
        conn = get_openstack_connection()
        
        # Find the server first
        server = None
        for srv in conn.compute.servers():
            if getattr(srv, 'name', '') == instance_name or srv.id == instance_name:
                server = srv
                break
        
        if not server:
            return []
        
        attached_volumes = []
        
        # Get volume attachments for this server
        try:
            for attachment in conn.compute.volume_attachments(server.id):
                # Get detailed volume information
                volume_id = getattr(attachment, 'volume_id', attachment.get('volumeId', 'unknown'))
                
                try:
                    volume = conn.volume.get_volume(volume_id)
                    volume_info = {
                        'volume_id': volume_id,
                        'volume_name': getattr(volume, 'name', 'unnamed'),
                        'device': getattr(attachment, 'device', 'unknown'),
                        'size': getattr(volume, 'size', 0),
                        'status': getattr(volume, 'status', 'unknown'),
                        'volume_type': getattr(volume, 'volume_type', 'unknown'),
                        'bootable': getattr(volume, 'is_bootable', False),
                        'encrypted': getattr(volume, 'is_encrypted', False),
                        'attachment_id': getattr(attachment, 'id', 'unknown'),
                        'attached_at': str(getattr(attachment, 'attached_at', 'unknown'))
                    }
                except Exception as e:
                    # If we can't get volume details, use basic info
                    volume_info = {
                        'volume_id': volume_id,
                        'volume_name': 'unknown',
                        'device': getattr(attachment, 'device', 'unknown'),
                        'size': 0,
                        'status': 'unknown',
                        'attachment_id': getattr(attachment, 'id', 'unknown'),
                        'error': f'Could not retrieve volume details: {_storage_error_text(e)}'
                    }
                
                attached_volumes.append(volume_info)
                
        except Exception as e:
            logger.error(f"Failed to get volume attachments: {e}")
            # Fallback: check volume attachments from volume side
            for volume in conn.volume.volumes():
                attachments = getattr(volume, 'attachments', [])
                for attachment in attachments:
                    if attachment.get('server_id') == server.id:
                        attached_volumes.append({
                            'volume_id': volume.id,
                            'volume_name': getattr(volume, 'name', 'unnamed'),
                            'device': attachment.get('device', 'unknown'),
                            'size': getattr(volume, 'size', 0),
                            'status': getattr(volume, 'status', 'unknown'),
                            'volume_type': getattr(volume, 'volume_type', 'unknown'),
                            'bootable': getattr(volume, 'is_bootable', False),
                            'attachment_id': attachment.get('attachment_id', 'unknown'),
                            'method': 'volume_fallback'
                        })
        
        return attached_volumes
        
    except Exception as e:
        logger.error(f"Failed to get server volumes: {e}")
        return [{'error': _storage_error_text(e), 'instance_name': instance_name}]


def set_server_volume(instance_name: str, action: str, **kwargs) -> dict[str, Any]:
    """
    Manage server volume attachments (attach, detach, list).
    
    Args:
        instance_name: Name or ID of the server
        action: Action to perform (attach, detach, list)
        **kwargs: Additional parameters (volume_name, device, etc.)
        
    Returns:
        Result of the volume attachment operation
    """
    try:
        # Import here to avoid circular imports
        from ..connection import (
            find_resource_by_name_or_id,
            get_openstack_connection,
        )
        conn = get_openstack_connection()
        
        server = find_resource_by_name_or_id(
            conn.compute.servers(), instance_name, "Instance"
        )

        if not server:
            return {
                'success': False,
                'message': f'Server "{instance_name}" not found'
            }
        
        if action.lower() == 'list':
            attached_volumes = get_server_volumes(instance_name)
            return {
                'success': True,
                'server_name': getattr(server, 'name', 'unnamed'),
                'server_id': server.id,
                'attached_volumes': attached_volumes,
                'count': len(attached_volumes)
            }
            
        elif action.lower() == 'attach':
            volume_name = kwargs.get('volume_name', kwargs.get('volume_id'))
            device = kwargs.get('device')
            
            if not volume_name:
                return {
                    'success': False,
                    'message': 'volume_name or volume_id is required for attach action'
                }
            
            volume = find_resource_by_name_or_id(
                conn.volume.volumes(), volume_name, "Volume"
            )
            
            if not volume:
                return {
                    'success': False,
                    'message': f'Volume "{volume_name}" not found'
                }
            
            # Check if volume is available
            volume_status = getattr(volume, 'status', 'unknown')
            if volume_status not in ['available', 'in-use'] and not getattr(volume, 'is_multiattach', False):
                return {
                    'success': False,
                    'message': f'Volume "{volume_name}" is not available (status: {volume_status})'
                }
            
            # Attach the volume
            attach_params = {}
            
            if device:
                attach_params['device'] = device
            
            try:
                attachment = conn.compute.create_volume_attachment(
                    server.id, volume.id, **attach_params
                )
                return {
                    'success': True,
                    'message': (f'Volume "{volume_name}" attachment to server '
                                f'"{instance_name}" accepted; check status before use'),
                    'attachment': {
                        'volume_id': volume.id,
                        'volume_name': getattr(volume, 'name', 'unnamed'),
                        'server_id': server.id,
                        'server_name': getattr(server, 'name', 'unnamed'),
                        'device': getattr(attachment, 'device', device or 'auto'),
                        'attachment_id': getattr(attachment, 'id', 'unknown')
                    }
                }
            except Exception as e:
                return {
                    'success': False,
                    'message': f'Failed to attach volume: {e!s}'
                }
                
        elif action.lower() == 'detach':
            volume_name = kwargs.get('volume_name', kwargs.get('volume_id'))
            
            if not volume_name:
                return {
                    'success': False,
                    'message': 'volume_name or volume_id is required for detach action'
                }
            
            volume = find_resource_by_name_or_id(
                conn.volume.volumes(), volume_name, "Volume"
            )
            
            if not volume:
                return {
                    'success': False,
                    'message': f'Volume "{volume_name}" not found'
                }
            
            # Check if volume is attached to this server
            volume_attachments = getattr(volume, 'attachments', [])
            attached_to_server = False
            
            for attachment in volume_attachments:
                if attachment.get('server_id') == server.id:
                    attached_to_server = True
                    break
            
            if not attached_to_server:
                return {
                    'success': False,
                    'message': f'Volume "{volume_name}" is not attached to server "{instance_name}"'
                }
            
            try:
                conn.compute.delete_volume_attachment(server.id, volume.id)
                return {
                    'success': True,
                    'message': (f'Volume "{volume_name}" detachment from server '
                                f'"{instance_name}" accepted; check status before use')
                }
            except Exception as e:
                return {
                    'success': False,
                    'message': f'Failed to detach volume: {e!s}'
                }
                
        else:
            return {
                'success': False,
                'message': f'Unknown action "{action}". Supported: attach, detach, list'
            }
            
    except Exception as e:
        logger.error(f"Failed to manage server volume: {e}")
        error = _storage_error_text(e)
        return {
            'success': False,
            'message': f'Failed to manage server volume: {error}',
            'error': error
        }

def set_volume_types(action: str, type_name: str, description: str = '') -> dict[str,
    Any]:
    """Create or delete volume types; requires the cloud's administrative policy."""
    from ..connection import get_openstack_connection

    try:
        if action.lower() not in {'create', 'delete'} or not type_name.strip():
            raise ValueError('Use create/delete and provide type_name')
        api = get_openstack_connection().block_storage
        if action.lower() == 'create':
            resource = api.create_type(name=type_name, description=description)
            return {'success': True, 'volume_type': resource.to_dict()}
        resource = api.find_type(type_name, ignore_missing=False)
        api.delete_type(resource, ignore_missing=False)
        return {'success': True, 'message': 'Volume type deletion accepted'}
    except Exception as exc:
        return _storage_failure('Volume type operation failed', exc)


def get_volume_transfers(page: Page | None = None) -> dict[str, Any]:
    """List transfer requests visible in the authenticated Cinder project.

    With a page, only that page is read from Cinder.
    """
    from ..connection import get_openstack_connection

    try:
        # Exclude transfer authorization keys from inventory responses.
        transfers = [{key: value for key,
            value in t.to_dict().items() if key != 'auth_key'}
                     for t in list_page(page, lambda **kw: get_openstack_connection()
                                        .block_storage.transfers(**kw))]
        return {'success': True, 'transfers': transfers, 'count': len(transfers)}
    except Exception as exc:
        return _storage_failure('Volume transfer listing failed', exc)
