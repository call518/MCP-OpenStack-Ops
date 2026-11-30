"""Results say whether OpenStack finished the work or only accepted it.

An action is asynchronous when the state the API reports reaches its final
value after the call returns. EXPECTED lists every action of every operation
name the tools pass to handle_operation_result.
"""

import ast
import importlib
import json
from pathlib import Path
from unittest.mock import Mock

import pytest

import mcp_openstack_ops.mcp_main
from mcp_openstack_ops.mcp_main import ASYNC_OPERATIONS, handle_operation_result

A, S = True, False
EXPECTED = {
    'Instance Management': {
        **dict.fromkeys(['create', 'start', 'stop', 'restart', 'reboot', 'pause',
                         'unpause', 'suspend', 'resume', 'delete', 'resize',
                         'confirm_resize', 'revert_resize', 'snapshot', 'shelve',
                         'unshelve', 'rescue', 'unrescue', 'rebuild'], A),
        **dict.fromkeys(['console', 'lock', 'unlock'], S),
    },
    'Server Backup Creation': {'create': A},
    'Server Volume Management': {'attach': A, 'detach': A},
    'Server Network Management': dict.fromkeys(
        ['add_network', 'remove_network', 'add_port', 'remove_port'], A),
    'Server Fixed IP Management': {'add': A, 'remove': A},
    'Server Floating IP Management': {'add': A, 'remove': A},
    'Floating IP Management': {'associate': A, 'disassociate': A, 'create': S,
                               'allocate': S, 'delete': S, 'release': S, 'set': S},
    'Server Migration Management': dict.fromkeys(
        ['migrate', 'evacuate', 'confirm', 'revert', 'abort', 'force_complete'], A),
    'Volume Management': dict.fromkeys(
        ['create', 'delete', 'extend', 'attach', 'detach', 'snapshot',
         'upload_to_image'], A),
    'Snapshot Management': {'create': A, 'delete': A},
    'Heat Stack Management': {'create': A, 'update': A, 'delete': A, 'validate': S},
    'Image Management': {'create': S, 'delete': S, 'update': S},
    'Flavor Management': {'create': S, 'delete': S, 'set_extra_specs': S},
    'Project Management': {'create': S, 'delete': S, 'update': S},
    'Server Group Management': {'create': S, 'delete': S},
    'Network Management': {'create': S, 'delete': S, 'update': S},
    'Quota Management': {'set': S, 'delete': S},
    'Keypair Management': {'create': S, 'delete': S, 'import': S},
    'Server Properties Management': {'set': S, 'unset': S},
    'Server Security Group Management': {'add': S, 'remove': S},
    'Server Dump Creation': {'create': S},
}
CASES = [(op, action, flag) for op, actions in EXPECTED.items()
         for action, flag in actions.items()]


def _operation_names_in_source():
    root = Path(mcp_openstack_ops.mcp_main.__file__).parent
    names = set()
    for path in root.rglob('*.py'):
        for node in ast.walk(ast.parse(path.read_text())):
            func = getattr(node, 'func', None)
            if (isinstance(node, ast.Call) and getattr(func, 'id', None)
                    == 'handle_operation_result'):
                names.add(ast.literal_eval(node.args[1]))
    return names


def test_every_operation_name_has_an_entry():
    used = _operation_names_in_source()
    assert used == set(ASYNC_OPERATIONS) == set(EXPECTED)


@pytest.mark.parametrize('operation, action, asynchronous', CASES)
def test_result_type_matches_what_openstack_does(operation, action, asynchronous):
    result = json.loads(handle_operation_result(
        {'success': True, 'message': 'accepted'}, operation,
        {'Action': action, 'Instance': 'vm'}))

    assert result['operation_type'] == (
        'asynchronous' if asynchronous else 'synchronous')
    assert result['verification_needed'] is asynchronous
    assert ('asynchronous operation' in result['message']) is asynchronous


@pytest.mark.parametrize('override', [True, False])
def test_caller_can_decide_the_result_type(override):
    result = json.loads(handle_operation_result(
        {'success': True, 'message': 'm'}, 'Floating IP Management',
        {'Action': 'set'}, asynchronous=override))
    assert result['verification_needed'] is override


@pytest.mark.asyncio
@pytest.mark.parametrize('arguments, asynchronous', [
    ({'action': 'create', 'floating_network_id': 'ext'}, False),
    ({'action': 'create', 'floating_network_id': 'ext', 'port_id': 'p'}, True),
    ({'action': 'delete', 'floating_ip_address': '1.2.3.4'}, False),
    ({'action': 'associate', 'floating_ip_address': '1.2.3.4', 'port_id': 'p'}, True),
    ({'action': 'disassociate', 'floating_ip_address': '1.2.3.4'}, True),
    ({'action': 'set', 'floating_ip_address': '1.2.3.4', 'description': 'd'}, False),
    ({'action': 'set', 'floating_ip_address': '1.2.3.4', 'port_id': 'p'}, True),
])
async def test_floating_ip_result_type_follows_port_changes(
        monkeypatch, arguments, asynchronous):
    module = importlib.import_module('mcp_openstack_ops.tools.set_floating_ip')
    monkeypatch.setattr(module, '_set_floating_ip',
                        Mock(return_value={'success': True, 'message': 'done'}))
    handler = getattr(module.set_floating_ip, 'fn', module.set_floating_ip)

    result = json.loads(await handler(**arguments))

    assert result['verification_needed'] is asynchronous


@pytest.mark.asyncio
async def test_server_backup_tool_reports_asynchronous_creation(monkeypatch):
    module = importlib.import_module('mcp_openstack_ops.tools.set_server_backup')
    monkeypatch.setattr(module, '_set_server_backup', Mock(return_value={
        'success': True, 'message': 'started', 'backup_id': 'image-1',
        'backup_status': 'queued'}))
    handler = getattr(module.set_server_backup, 'fn', module.set_server_backup)

    result = json.loads(await handler(instance_name='vm', backup_name='b'))

    assert result['operation_type'] == 'asynchronous'
    assert result['backup_id'] == 'image-1'
