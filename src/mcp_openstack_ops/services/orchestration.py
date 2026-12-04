"""
OpenStack Orchestration (Heat) Service Functions

This module contains functions for managing Heat stacks and orchestration operations.
"""

import logging
import re
from typing import Any
from urllib.parse import urlsplit

import yaml

from ..paging import Page, list_page

# Configure logging
logger = logging.getLogger(__name__)


def _heat_stack_is_owned(stack: Any, project_id: str) -> bool:
    """Use Heat's self link when its list response omits the project field."""
    if not project_id:
        return False
    explicit = getattr(stack, 'project_id', None)
    if explicit and explicit != project_id:
        return False
    link_projects = set()
    for link in getattr(stack, 'links', None) or []:
        if not isinstance(link, dict) or link.get('rel') != 'self':
            continue
        parts = urlsplit(link.get('href', '')).path.strip('/').split('/')
        for index, part in enumerate(parts):
            if part == 'stacks' and index >= 2 and parts[index - 2] == 'v1':
                link_projects.add(parts[index - 1])
    if link_projects:
        return link_projects == {project_id}
    return explicit == project_id


def _find_owned_heat_stack(conn: Any, name_or_id: str) -> Any:
    for stack in conn.orchestration.stacks():
        if (name_or_id in (getattr(stack, 'name', None), getattr(stack, 'id', None))
                and _heat_stack_is_owned(stack, conn.current_project_id)):
            return stack
    return None


def _heat_stack_project(stack: dict[str, Any]) -> Any:
    """Owner project of a raw Heat stack: the field, else its self link."""
    if stack.get('project'):
        return stack['project']
    for link in stack.get('links') or []:
        if isinstance(link, dict) and link.get('rel') == 'self':
            parts = urlsplit(link.get('href', '')).path.strip('/').split('/')
            for index, part in enumerate(parts):
                if part == 'stacks' and index >= 2 and parts[index - 2] == 'v1':
                    return parts[index - 1]
    return None


def _get_global_heat_stacks() -> list[dict[str, Any]]:
    """List stacks of every project with Heat's global_tenant query.

    The SDK has no parameter for it. Heat's stacks:global_index policy decides
    access and defaults to deny_everybody, so a denial is the usual result.
    """
    from ..connection import (
        get_openstack_connection,
        get_project_names,
        raise_if_cross_project_denied,
        require_cross_project_read,
    )
    require_cross_project_read()
    conn = get_openstack_connection()
    try:
        # The proxy returns error responses unless asked to raise.
        response = conn.orchestration.get('/stacks?global_tenant=True', raise_exc=True)
    except Exception as e:
        raise_if_cross_project_denied(e)
        raise
    names = get_project_names(conn)
    stacks = []
    for stack in response.json().get('stacks', []):
        project_id = _heat_stack_project(stack)
        stacks.append({
            'id': stack.get('id'),
            'name': stack.get('stack_name'),
            'status': stack.get('stack_status'),
            'stack_status': stack.get('stack_status'),
            'stack_status_reason': stack.get('stack_status_reason', ''),
            'creation_time': stack.get('creation_time'),
            'updated_time': stack.get('updated_time'),
            'description': stack.get('description', ''),
            'tags': stack.get('tags') or [],
            'owner': stack.get('stack_owner'),
            'project_id': project_id,
            'project_name': names.get(project_id),
        })
    return stacks


def get_heat_stacks(all_projects: bool = False,
                    page: Page | None = None) -> list[dict[str, Any]]:
    """
    Get list of Heat stacks for current project.

    Args:
        all_projects: List stacks of every project with Heat's global_tenant
            query (requires ALLOW_CROSS_PROJECT_READ=true and Heat policy)
        page: Read only this page from Heat (current project only; default:
            every stack)

    Returns:
        List of stack dictionaries for current project
    """
    if all_projects:
        return _get_global_heat_stacks()
    try:
        # Import here to avoid circular imports
        from ..connection import get_openstack_connection
        conn = get_openstack_connection()
        
        stacks_iterator = list_page(page, lambda **kw: conn.orchestration.stacks(**kw))
        current_project_id = conn.current_project_id
        if not current_project_id:
            raise ValueError('A project-scoped connection is required')
        stacks = []

        # Heat's stack list carries no timeout_mins, so it is not reported
        # here; values Heat leaves unset stay null instead of "unknown".
        for stack in stacks_iterator:
            if _heat_stack_is_owned(stack, current_project_id):
                stacks.append({
                    'id': stack.id,
                    'name': stack.name,
                    'status': stack.status,
                    'stack_status': stack.status,
                    'stack_status_reason': getattr(stack, 'status_reason', ''),
                    'creation_time': getattr(stack, 'created_at', None),
                    'updated_time': getattr(stack, 'updated_at', None),
                    'description': getattr(stack, 'description', ''),
                    'tags': getattr(stack, 'tags', []),
                    'owner': getattr(stack, 'owner_id', None),
                    'project_id': current_project_id
                })

        logger.info(f"Retrieved {len(stacks)} stacks for project {current_project_id}")
        return stacks

    except Exception as e:
        logger.error(f"Failed to get stacks: {e}")
        # Do not return a placeholder stack that is counted as a real one.
        raise


def _heat_stack_body(kwargs: dict[str, Any]) -> dict[str, Any]:
    """Optional Heat stack fields that the caller supplied."""
    body = {}
    for key in ('template', 'parameters', 'files', 'environment', 'timeout_mins'):
        if kwargs.get(key):
            body[key] = kwargs[key]
    return body


_AODH_ACTION_KEYS = ('alarm_actions', 'ok_actions', 'insufficient_data_actions')
# Heat native API signal URL (heat-api, needs a Keystone token).
_HEAT_SIGNAL_URL = re.compile(r'^https?://[^?]*/stacks/[^?]*/resources/[^/?]+/signal(\?|$)')
# Pre-signed heat-api-cfn URL (alarm_url).
_HEAT_CFN_SIGNAL_URL = re.compile(r'^https?://[^?]*/v1/signal/')
_TRUST_SIGNAL_EXAMPLE = ("str_replace: {template: trust+url, params: "
                         "{url: {get_attr: [<policy>, signal_url]}}}")


def _starts_with_trust(value: Any) -> bool:
    """Whether a HOT expression statically resolves to a 'trust+' string."""
    if isinstance(value, str):
        return value.startswith('trust+')
    if isinstance(value, dict) and len(value) == 1:
        (func, args), = value.items()
        if func == 'str_replace' and isinstance(args, dict):
            return _starts_with_trust(args.get('template'))
        if func == 'list_join' and isinstance(args, list) and len(args) == 2 \
                and isinstance(args[1], list) and args[1]:
            return _starts_with_trust(args[1][0])
    return False


def _get_attr_names(value: Any) -> set[str]:
    """Attribute names referenced by get_attr anywhere inside a HOT expression."""
    if isinstance(value, list):
        return set().union(*(_get_attr_names(v) for v in value))
    if not isinstance(value, dict):
        return set()
    names = set().union(*(_get_attr_names(v) for v in value.values()))
    attr = value.get('get_attr')
    if isinstance(attr, list) and len(attr) >= 2 and isinstance(attr[1], str):
        names.add(attr[1])
    return names


def _check_aodh_alarm_actions(template: Any, files: Any) -> tuple[list[str], list[str]]:
    """Find Aodh alarm actions that cannot reach a Heat scaling policy.

    Checks the OS::Aodh::* resources of the template and of each file in
    files. Values that only resolve at stack time (get_param and others) are
    not judged.

    Returns:
        (errors, warnings). An error is a Heat signal_url without the trust+
        prefix: the Aodh REST notifier then calls Heat without a token and
        Heat rejects the signal. A warning is an alarm_url, which works only
        where heat-api-cfn is running.
    """
    documents = {'template': template}
    if isinstance(files, dict):
        documents.update(files)
    errors: list[str] = []
    warnings: list[str] = []
    for source, content in documents.items():
        if isinstance(content, str):
            try:
                content = yaml.safe_load(content)
            except yaml.YAMLError:
                continue  # Heat reports syntax errors itself.
        resources = content.get('resources') if isinstance(content, dict) else None
        if not isinstance(resources, dict):
            continue
        for res_name, res in resources.items():
            if not (isinstance(res, dict) and isinstance(res.get('type'), str)
                    and res['type'].startswith('OS::Aodh::')):
                continue
            props = res.get('properties')
            if not isinstance(props, dict):
                continue
            for key in _AODH_ACTION_KEYS:
                actions = props.get(key)
                if actions is None:
                    continue
                for action in actions if isinstance(actions, list) else [actions]:
                    where = f'{source}: resources.{res_name}.properties.{key}'
                    if _starts_with_trust(action):
                        continue
                    attrs = _get_attr_names(action)
                    url = action if isinstance(action, str) else ''
                    if 'signal_url' in attrs or _HEAT_SIGNAL_URL.match(url):
                        errors.append(
                            f'{where} uses a Heat signal_url without the trust+ '
                            'prefix. Aodh then calls Heat without a Keystone token '
                            'and the scaling policy never receives the signal. '
                            f'Use {_TRUST_SIGNAL_EXAMPLE}.')
                    elif 'alarm_url' in attrs or _HEAT_CFN_SIGNAL_URL.match(url):
                        warnings.append(
                            f'{where} uses an alarm_url (heat-api-cfn pre-signed '
                            'URL). It works only where heat-api-cfn is running and '
                            'exposes the signature in the alarm definition. The '
                            f'standard form is {_TRUST_SIGNAL_EXAMPLE}.')
    return errors, warnings


def set_heat_stack(stack_name: str, action: str, **kwargs) -> dict[str, Any]:
    """
    Manage Heat stacks (create, delete, update, validate).

    Args:
        stack_name: Name of the stack
        action: Action to perform (create, delete, update, validate)
        **kwargs: Additional parameters (template, parameters, files,
            environment, timeout_mins, existing)

    Returns:
        Result of the stack operation
    """
    try:
        # Import here to avoid circular imports
        from ..connection import get_openstack_connection
        alarm_warnings: list[str] = []
        if action.lower() in ('validate', 'create', 'update'):
            errors, alarm_warnings = _check_aodh_alarm_actions(
                kwargs.get('template'), kwargs.get('files'))
            if errors:
                message = ('Aodh alarm actions cannot signal Heat: '
                           + ' '.join(errors))
                return {'success': False, 'message': message, 'error': message}
        warning_field = {'warnings': alarm_warnings} if alarm_warnings else {}

        conn = get_openstack_connection()

        if action.lower() == 'validate':
            body = _heat_stack_body(kwargs)
            if not body.get('template'):
                return {
                    'success': False,
                    'message': 'template parameter is required for validate action'
                }
            body.pop('timeout_mins', None)
            # The SDK's validate_template cannot send files.
            response = conn.orchestration.post('/validate', json=body, raise_exc=True)
            return {
                'success': True,
                'message': 'Heat template is valid',
                'validation': response.json(),
                **warning_field,
            }

        if action.lower() == 'create':
            body = _heat_stack_body(kwargs)
            if not body.get('template'):
                return {
                    'success': False,
                    'message': 'template parameter is required for create action'
                }

            stack = conn.orchestration.create_stack(name=stack_name, **body)
            return {
                'success': True,
                'message': f'Stack "{stack_name}" creation started',
                'stack': {
                    'id': stack.id,
                    'name': stack.name,
                    'status': stack.status
                },
                **warning_field,
            }
            
        elif action.lower() == 'delete':
            conn = get_openstack_connection()
            stack = _find_owned_heat_stack(conn, stack_name)
                    
            if not stack:
                return {
                    'success': False,
                    'message': f'Heat stack "{stack_name}" not found or not accessible in current project'
                }
                
            conn.orchestration.delete_stack(stack)
            return {
                'success': True,
                'message': f'Heat stack "{stack_name}" deletion started',
                'stack_id': stack.id
            }
            
        elif action.lower() == 'update':
            conn = get_openstack_connection()
            stack = _find_owned_heat_stack(conn, stack_name)
                    
            if not stack:
                return {
                    'success': False,
                    'message': f'Heat stack "{stack_name}" not found or not accessible in current project'
                }
                
            body = _heat_stack_body(kwargs)
            if kwargs.get('existing'):
                # PATCH keeps the stored template, parameters, files and
                # environment; only the supplied fields change.
                from urllib.parse import quote
                path = ('/stacks/' + quote(stack.name, safe='') + '/'
                        + quote(stack.id, safe=''))
                conn.orchestration.patch(path, json=body, raise_exc=True)
                return {
                    'success': True,
                    'message': f'Heat stack "{stack_name}" update (existing) accepted',
                    'stack': {'id': stack.id, 'name': stack.name},
                    **warning_field,
                }

            if not body.get('template'):
                return {
                    'success': False,
                    'message': 'template parameter is required for update action '
                               'unless existing is true'
                }
            # PUT replaces the stack definition: omitted parameters revert to
            # template defaults and omitted files/environment are dropped.
            body.setdefault('parameters', {})
            updated_stack = conn.orchestration.update_stack(stack, **body)
            return {
                'success': True,
                'message': f'Heat stack "{stack_name}" update started',
                'stack': {
                    'id': updated_stack.id,
                    'name': updated_stack.name,
                    'status': updated_stack.status
                },
                **warning_field,
            }
        else:
            return {
                'success': False,
                'message': f'Unknown action "{action}". Supported: create, delete, update, validate'
            }
            
    except Exception as e:
        logger.error(f"Failed to manage stack: {e}")
        return {
            'success': False,
            'message': f'Failed to manage stack: {e!s}',
            'error': str(e)
        }

def get_heat_stack_details(stack_name: str, section: str = 'resources',
                           nested_depth: int = 0) -> dict[str, Any]:
    """Read resources, events, the template or resolved outputs for a Heat stack.

    nested_depth includes resources or events of nested stacks that deep.
    """
    from ..connection import get_openstack_connection

    try:
        if section not in {'resources', 'events', 'template', 'outputs'}:
            raise ValueError('Supported sections: resources, events, template, outputs')
        if not stack_name.strip():
            raise ValueError('stack_name is required')
        conn = get_openstack_connection()
        api = conn.orchestration
        stack = api.find_stack(stack_name, ignore_missing=False)
        if not _heat_stack_is_owned(stack, conn.current_project_id):
            raise ValueError('Heat stack is not accessible in the current project')
        if nested_depth < 0:
            raise ValueError('nested_depth must be 0 or greater')
        query = {'nested_depth': nested_depth} if nested_depth else {}
        if section == 'resources' and nested_depth:
            # openstacksdk's Resource has no nested_depth query parameter and
            # drops it, so read the Heat API directly.
            from urllib.parse import quote

            from openstack.orchestration.v1.resource import Resource
            path = '/stacks/' + quote(stack.name, safe='') + '/' + quote(stack.id,
                safe='') + '/resources'
            response = api.get(path, params=query)
            response.raise_for_status()
            data = []
            for item in response.json()['resources']:
                resource = Resource.existing(**item).to_dict()
                if item.get('parent_resource'):
                    resource['parent_resource'] = item['parent_resource']
                data.append(resource)
        elif section == 'resources':
            data = [r.to_dict() for r in api.resources(stack)]
        elif section == 'events':
            data = [e.to_dict() for e in api.stack_events(stack, **query)]
        elif section == 'template':
            # Return the original template document, including vendor/CFN keys.
            from urllib.parse import quote
            path = '/stacks/' + quote(stack.name, safe='') + '/' + quote(stack.id,
                safe='') + '/template'
            response = api.get(path)
            response.raise_for_status()
            data = response.json()
        else:
            data = api.get_stack(stack, resolve_outputs=True).outputs
        return {'success': True, 'stack_id': stack.id, section: data}
    except Exception as exc:
        return {'success': False, 'message': 'Heat stack query failed',
            'error': str(exc)}
