"""Optional tool parameters accept null as well as an omitted value."""

import importlib
from unittest.mock import Mock

import pytest
from fastmcp.tools import FunctionTool

import mcp_openstack_ops.mcp_main  # noqa: F401  Register tools first.


def _tool(name):
    module = importlib.import_module(f'mcp_openstack_ops.tools.{name}')
    function = getattr(module, name)
    return module, FunctionTool.from_function(getattr(function, 'fn', function))


QUOTA_FIELDS = (
    'cores', 'instances', 'ram', 'volumes', 'snapshots', 'gigabytes', 'networks',
    'ports', 'routers', 'floating_ips', 'security_groups', 'security_group_rules',
)


@pytest.mark.parametrize('name, params', [
    ('set_quota', QUOTA_FIELDS),
    ('set_project', ('enable', 'disable')),
    ('set_server_backup', ('metadata',)),
    ('set_server_properties', ('metadata', 'properties')),
])
def test_optional_parameters_allow_null(name, params):
    _, tool = _tool(name)
    for param in params:
        schema = tool.parameters['properties'][param]
        assert schema['default'] is None
        assert {'type': 'null'} in schema['anyOf']


@pytest.mark.asyncio
async def test_quota_null_limits_are_skipped(monkeypatch):
    monkeypatch.setenv('ALLOW_MODIFY_OPERATIONS', 'true')
    module, tool = _tool('set_quota')
    service = Mock(return_value={'success': True})
    monkeypatch.setattr(module, '_set_quota', service)

    await tool.run({'project_name': 'p', 'action': 'set', 'cores': 4,
                    'ram': None, 'volumes': None})

    service.assert_called_once_with(project_name='p', service='compute',
                                    action='set', cores=4)


@pytest.mark.asyncio
async def test_project_null_enable_leaves_state_unchanged(monkeypatch):
    module, tool = _tool('set_project')
    service = Mock(return_value={'success': True})
    monkeypatch.setattr(module, '_set_project', service)

    await tool.run({'project_name': 'p', 'action': 'update', 'description': 'd',
                    'enable': None, 'disable': None})

    assert service.call_args.kwargs == {'project_name': 'p', 'action': 'update',
                                        'description': 'd'}


@pytest.mark.asyncio
@pytest.mark.parametrize('arguments', [{}, {'metadata': None, 'properties': None}])
async def test_server_properties_without_metadata(monkeypatch, arguments):
    module, tool = _tool('set_server_properties')
    service = Mock(return_value={'success': True})
    monkeypatch.setattr(module, '_set_server_properties', service)

    await tool.run({'instance_name': 'vm', 'action': 'set', 'name': 'new', **arguments})

    service.assert_called_once_with('vm', 'set', name='new')


@pytest.mark.asyncio
@pytest.mark.parametrize('arguments', [{}, {'metadata': None}])
async def test_server_backup_without_metadata(monkeypatch, arguments):
    module, tool = _tool('set_server_backup')
    service = Mock(return_value={'success': True})
    monkeypatch.setattr(module, '_set_server_backup', service)

    await tool.run({'instance_name': 'vm', 'backup_name': 'b', **arguments})

    assert service.call_args.kwargs['metadata'] == {}


def test_omitted_defaults_are_not_shared_between_calls():
    for name in ('set_server_backup', 'set_server_properties'):
        module, _ = _tool(name)
        function = getattr(module, name)
        defaults = getattr(function, 'fn', function).__defaults__
        assert not any(isinstance(value, (dict, list)) for value in defaults)
