"""Large-scale listings: every read tool returns one bounded page.

No live cloud. A fake connection answers each SDK list call made without a
parent with N resources and each call scoped to a parent (positional argument
or a filter such as network_id=) with a few children, and counts calls per
method. The tests check, for every read tool:

- it is classified below, so a new read tool cannot skip these checks;
- a list tool returns at most LIST_MAX_LIMIT items with the standard page
  fields, and offset reads the rest without gaps or repeats;
- its API calls per method do not grow with N (no per-item lookups).
"""

import asyncio
import importlib
import inspect
import json
import logging
import pkgutil
import sys
from collections import Counter
from types import SimpleNamespace
from typing import Any

import pytest

import mcp_openstack_ops.tools as tools_pkg

PROJECT = 'project-a'
SMALL, LARGE = 30, 1200
CHILDREN = 3
PAGE_FIELDS = {'count', 'total_count', 'limit', 'offset', 'has_next', 'next_offset'}
# Filters that scope a list call to one parent resource.
PARENT_FILTERS = {
    'network_id', 'device_id', 'load_balancer_id', 'loadbalancer_id',
    'security_group_id', 'pool_id', 'listener_id', 'server_id', 'image_id',
    'stack_id', 'router_id', 'floating_ip_id', 'l7policy_id', 'subnet_id',
}
SINGLE_PREFIXES = ('get_', 'find_', 'fetch_')

# Read tools that return one page of a list: tool -> (arguments, list path).
PAGED = {
    'get_alarms': ({}, 'alarms'),
    'get_compute_agents': ({}, None),  # see PAGED_MULTI
    'get_domains': ({}, 'domains'),
    'get_flavors': ({}, 'flavors'),
    'get_floating_ip_pools': ({}, 'pools'),
    'get_floating_ips': ({}, 'floating_ips'),
    'get_gnocchi_metrics': ({}, 'metrics'),
    'get_heat_stack_details': ({'stack_name': 'stack-000000'}, 'resources'),
    'get_heat_stacks': ({}, 'stacks'),
    'get_hypervisor_details': ({}, 'result.hypervisors'),
    'get_identity_groups': ({}, 'groups'),
    'get_image_detail_list': ({}, 'images'),
    'get_image_members': ({'image_name': 'image-000000'}, 'members'),
    'get_instance': ({'all_instances': True}, 'instances'),
    'get_instance_details': ({'all_instances': True}, 'instance_details'),
    'get_instances_by_status': ({'status': 'ACTIVE'}, 'instances'),
    'get_keypair_list': ({}, 'keypairs'),
    'get_load_balancer_amphorae': ({}, 'result.amphorae'),
    'get_load_balancer_availability_zones': ({}, 'result.availability_zones'),
    'get_load_balancer_flavors': ({}, 'result.flavors'),
    'get_load_balancer_health_monitors': ({}, 'result.health_monitors'),
    'get_load_balancer_l7_policies': ({}, 'result.l7_policies'),
    'get_load_balancer_l7_rules': ({'policy_name_or_id': 'l7policy-000000'},
                                   'result.l7_rules'),
    'get_load_balancer_list': ({}, 'result.load_balancers'),
    'get_load_balancer_listeners': ({'lb_name_or_id': 'load_balancer-000000'},
                                    'result.listeners'),
    'get_load_balancer_pool_members': ({'pool_name_or_id': 'pool-000000'},
                                       'result.members'),
    'get_load_balancer_pools': ({}, 'result.pools'),
    'get_load_balancer_providers': ({}, 'result.providers'),
    'get_load_balancer_quotas': ({}, 'result.quotas'),
    'get_network_agents': ({}, 'agents'),
    'get_network_details': ({}, 'network_details'),
    'get_network_ports': ({}, 'ports'),
    'get_network_qos_policies': ({}, 'policies'),
    'get_role_assignments': ({}, 'role_assignments'),
    'get_roles': ({}, 'roles'),
    'get_routers': ({}, 'routers'),
    'get_secret_containers': ({}, 'containers'),
    'get_secret_orders': ({}, 'orders'),
    'get_secret_stores': ({}, 'secret_stores'),
    'get_secrets': ({}, 'secrets'),
    'get_security_groups': ({}, 'security_groups'),
    'get_server_groups': ({}, 'result.server_groups'),
    'get_server_migrations': ({'instance_name': 'server-000000'}, 'migrations'),
    'get_service_status': ({}, 'service_status'),
    'get_services': ({}, 'services'),
    'get_subnets': ({}, 'subnets'),
    'get_user_list': ({}, 'users'),
    'get_volume_backups': ({}, 'backups'),
    'get_volume_groups': ({}, 'groups'),
    'get_volume_list': ({}, 'volumes'),
    'get_volume_qos': ({}, 'qos_policies'),
    'get_volume_snapshots': ({}, 'snapshots'),
    'get_volume_transfers': ({}, 'transfers'),
    'get_volume_types': ({}, 'volume_types'),
    'search_instances': ({'search_term': 'server'}, 'matching_instances'),
}
# Tools whose result holds several lists, each paged with the same
# limit/offset and described under pagination.<list>.
PAGED_MULTI = {
    'get_compute_agents': ({}, '', ('compute_services', 'hypervisors')),
    'get_availability_zones': ({}, 'result.availability_zones',
                               ('compute', 'network', 'volume')),
}
# Lists read with the service's own marker, not offset.
MARKER_PAGED = {'get_gnocchi_resources'}
# Read tools that do not return a list of resources.
NOT_LISTS = {
    'get_floating_ip_port_forwardings': 'port forwardings of one floating IP',
    'get_gnocchi_aggregates': 'time series rows; limit caps rows per series',
    'get_gnocchi_measures': 'time series rows; limit caps rows',
    'get_gnocchi_service_info': 'service configuration',
    'get_instance_by_name': 'one instance',
    'get_key_manager_quotas': 'quota values of one project',
    'get_load_balancer_details': 'one load balancer',
    'get_load_balancer_status': 'status tree of one load balancer',
    'get_project_details': 'one project with counts',
    'get_quota': 'quota limits and usage counts',
    'get_resource_monitoring': 'aggregated usage',
    'get_secret_acl': 'ACL of one secret or container',
    'get_server_events': 'events of one instance; limit caps them',
    'get_server_volumes': 'volumes attached to one instance',
    'get_usage_statistics': 'aggregated usage',
}
# Tools backed by REST calls the SDK fake does not model; the page contract
# is checked with their REST listing replaced (see _install_rest_sources).
REST_BACKED = {'get_alarms', 'get_gnocchi_metrics', 'get_secret_containers',
               'get_secret_orders', 'get_secrets', 'get_volume_qos'}
# Tools whose list holds the children of the one parent they are given; the
# fake gives every parent N children for them.
PARENT_LISTS = {'get_heat_stack_details', 'get_image_members',
                'get_load_balancer_listeners', 'get_load_balancer_pool_members',
                'get_server_migrations'}
del PAGED['get_compute_agents']


class State(str):
    """'up' for services and agents; {'available': True} for zones."""

    def get(self, key: str, default: Any = None) -> Any:
        return True if key == 'available' else default


class FakeResource:
    """An SDK resource whose unknown attributes read as None."""

    def __init__(self, kind: str, index: int, **fields: Any) -> None:
        name = f'{kind}-{index:06d}'
        self.__dict__.update(
            id=name, name=name, project_id=PROJECT, tenant_id=PROJECT,
            owner=PROJECT, status='ACTIVE', state=State('up'), visibility='private',
            is_public=False, is_router_external=True, is_shared=False,
            created_at='2026-01-01T00:00:00Z', updated_at='2026-01-01T00:00:00Z',
            description='', binary=f'nova-{kind}', host=f'host-{index}',
            image={'id': 'image-000001'}, flavor={'original_name': 'm1.small',
                                                  'vcpus': 1, 'ram': 512, 'disk': 1},
            addresses={}, attached_volumes=[], security_groups=[],
            security_group_rules=[], attachments=[], fixed_ips=[], metadata={},
            tags=[], members=[], listeners=[], pools=[], properties={},
            scope={'project': {'id': PROJECT}}, user={'id': f'user-{index:06d}'},
            role={'id': f'role-{index:06d}'}, size=1, availability_zone='nova',
            zone_name='nova', zone_state={'available': True}, hosts=None,
            microversion='2.96', **fields)

    def __getattr__(self, name: str) -> Any:
        if name.startswith('__'):
            raise AttributeError(name)
        return None

    def to_dict(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        return dict(self.__dict__)

    def get(self, key: str, default: Any = None) -> Any:
        return self.__dict__.get(key, default)

    def __getitem__(self, key: str) -> Any:
        return self.__dict__[key]

    def keys(self):
        return self.__dict__.keys()


class FakeProxy:
    def __init__(self, service: str, cloud: 'FakeCloud') -> None:
        self._service, self._cloud = service, cloud

    def __getattr__(self, method: str):
        if method.startswith('__'):
            raise AttributeError(method)

        def call(*args: Any, **kwargs: Any) -> Any:
            self._cloud.calls[f'{self._service}.{method}'] += 1
            if method == 'get' and self._service in self._cloud.rest_get:
                return self._cloud.rest_get[self._service](*args, **kwargs)
            kind = method.removesuffix('s')
            if method.startswith(SINGLE_PREFIXES):
                return FakeResource(kind, 0)
            scoped = args or PARENT_FILTERS & kwargs.keys()
            count = self._cloud.children if scoped else self._cloud.size
            return [FakeResource(kind, i) for i in range(count)]
        return call


class FakeCloud:
    """Connection double: N resources per unscoped list call."""

    def __init__(self, size: int, children: int = CHILDREN) -> None:
        self.size, self.children = size, children
        self.calls: Counter[str] = Counter()
        self.current_project_id = PROJECT
        self.auth = {'project_id': PROJECT}
        self.rest_get: dict[str, Any] = {}

    def __getattr__(self, service: str) -> FakeProxy:
        if service.startswith('__'):
            raise AttributeError(service)
        return FakeProxy(service, self)


def _rest_rows(kind: str, size: int) -> list[dict[str, Any]]:
    return [{'id': f'{kind}-{i:06d}', 'alarm_id': f'{kind}-{i:06d}',
             'name': f'{kind}-{i:06d}', 'project_id': PROJECT, 'specs': {}}
            for i in range(size)]


def _install_rest_sources(monkeypatch, cloud: FakeCloud) -> None:
    """Serve the REST listings of REST_BACKED tools from ``cloud.size`` rows."""
    from mcp_openstack_ops.services import alarms, gnocchi, key_manager

    def barbican_api(conn, method, path, **kwargs):
        collection = path.strip('/')
        cloud.calls[f'key_manager.{collection}'] += 1
        params = kwargs.get('params', {})
        start, count = params.get('offset', 0), params.get('limit', 10)
        rows = _rest_rows(collection, cloud.size)
        return {collection: rows[start:start + count], 'total': cloud.size}

    monkeypatch.setattr(key_manager, '_api', barbican_api)

    class AodhAdapter:
        def __init__(self, *args, **kwargs):
            pass

        def get(self, path, params=None):
            cloud.calls['alarming.alarms'] += 1
            rows = _rest_rows('alarm', cloud.size)
            marker = (params or {}).get('marker')
            start = next((i + 1 for i, row in enumerate(rows)
                          if row['alarm_id'] == marker), 0)
            page = rows[start:start + params['limit']]
            return SimpleNamespace(json=lambda: page, raise_for_status=lambda: None)

    monkeypatch.setattr(alarms, 'Adapter', AodhAdapter)

    class GnocchiResources:
        def search(self, resource_type, query, details, limit, marker=None):
            cloud.calls['metric.resource_search'] += 1
            rows = [dict(row, type='generic', metrics={'cpu': f'metric-{i}'})
                    for i, row in enumerate(_rest_rows('resource', cloud.size))]
            start = next((i + 1 for i, row in enumerate(rows)
                          if row['id'] == marker), 0)
            return rows[start:start + limit]

    monkeypatch.setattr(gnocchi, '_context', lambda: (
        SimpleNamespace(resource=GnocchiResources()), PROJECT))

    cloud.rest_get = {
        'block_storage': lambda path, **kwargs: SimpleNamespace(
            json=lambda: {'qos_specs': _rest_rows('qos', cloud.size)},
            raise_for_status=lambda: None, status_code=200),
    }


def _read_tools() -> dict[str, Any]:
    found = {}
    for info in pkgutil.iter_modules(tools_pkg.__path__):
        if info.name.startswith(('get_', 'search_')):
            module = importlib.import_module(f'{tools_pkg.__name__}.{info.name}')
            fn = getattr(module, info.name)
            found[info.name] = getattr(fn, 'fn', fn)
    return found


TOOLS = _read_tools()


@pytest.fixture
def cloud_factory(monkeypatch):
    logging.disable(logging.CRITICAL)
    monkeypatch.setenv('ALLOW_CROSS_PROJECT_READ', 'false')
    monkeypatch.delenv('LIST_MAX_LIMIT', raising=False)

    def make(size: int, tool: str = '') -> FakeCloud:
        cloud = FakeCloud(size, size if tool in PARENT_LISTS else CHILDREN)
        for name, module in list(sys.modules.items()):
            if name.startswith('mcp_openstack_ops') and module is not None:
                if hasattr(module, 'get_openstack_connection'):
                    monkeypatch.setattr(module, 'get_openstack_connection',
                                        lambda c=cloud: c)
                if hasattr(module, 'get_current_project_id'):
                    monkeypatch.setattr(module, 'get_current_project_id',
                                        lambda: PROJECT)
        _install_rest_sources(monkeypatch, cloud)
        return cloud

    yield make
    logging.disable(logging.NOTSET)


def _call(tool: str, **kwargs: Any) -> dict[str, Any]:
    out = asyncio.run(TOOLS[tool](**kwargs))
    try:
        return json.loads(out)
    except (TypeError, ValueError):
        raise AssertionError(f'{tool} returned no JSON: {str(out)[:300]}') from None


def _at(data: dict[str, Any], path: str) -> dict[str, Any]:
    for part in filter(None, path.split('.')):
        data = data[part]
    return data


def _page(tool: str, path: str, **kwargs: Any) -> tuple[dict[str, Any], list[Any]]:
    """Return (container of the list, items) of one tool call."""
    data = _call(tool, **kwargs)
    *parents, key = path.split('.')
    container = _at(data, '.'.join(parents))
    assert isinstance(container.get(key), list), (
        f'{tool}: no list at {path}: {json.dumps(data)[:400]}')
    return container, container[key]


def test_every_read_tool_is_classified():
    classified = (set(PAGED) | set(PAGED_MULTI) | MARKER_PAGED | set(NOT_LISTS))
    assert set(TOOLS) - classified == set(), 'classify new read tools here'
    assert classified - set(TOOLS) == set(), 'remove deleted tools here'


@pytest.mark.parametrize('tool', sorted(PAGED))
def test_list_tool_returns_one_page(cloud_factory, tool):
    kwargs, path = PAGED[tool]
    cloud_factory(LARGE, tool)

    container, items = _page(tool, path, limit=500, **kwargs)

    assert PAGE_FIELDS <= container.keys(), f'{tool}: page fields missing'
    assert container['limit'] == 100  # LIST_MAX_LIMIT default
    assert len(items) == container['count'] == 100
    assert container['total_count'] > 100
    assert container['has_next'] is True
    assert container['next_offset'] == 100


@pytest.mark.parametrize('tool', sorted(PAGED))
def test_offset_reads_every_item_once(cloud_factory, tool, monkeypatch):
    kwargs, path = PAGED[tool]
    monkeypatch.setenv('LIST_MAX_LIMIT', '400')
    cloud_factory(LARGE, tool)

    seen, offset, total = [], 0, None
    while offset is not None:
        container, items = _page(tool, path, limit=400, offset=offset, **kwargs)
        total = container['total_count']
        seen += [item.get('id') if isinstance(item, dict) else item
                 for item in items]
        offset = container['next_offset']

    assert len(seen) == total
    ids = [item for item in seen if item is not None]
    assert len(set(ids)) == len(ids), f'{tool}: an item was repeated'


@pytest.mark.parametrize('tool', sorted(PAGED_MULTI))
def test_multi_list_tool_pages_each_list(cloud_factory, tool):
    kwargs, path, keys = PAGED_MULTI[tool]
    cloud_factory(LARGE)

    container = _at(_call(tool, limit=500, **kwargs), path)

    for key in keys:
        assert len(container[key]) == 100, f'{tool}.{key}'
        fields = container['pagination'][key]
        assert PAGE_FIELDS <= fields.keys()
        assert fields['has_next'] is True


@pytest.mark.parametrize('tool', sorted(set(PAGED) - REST_BACKED))
def test_list_tool_calls_do_not_grow_with_size(cloud_factory, tool):
    kwargs, path = PAGED[tool]
    small = cloud_factory(SMALL, tool)
    _page(tool, path, limit=20, **kwargs)
    large = cloud_factory(LARGE, tool)
    _page(tool, path, limit=20, **kwargs)

    grown = {method: (small.calls[method], count)
             for method, count in large.calls.items()
             if count > small.calls[method]}
    assert grown == {}, f'{tool}: calls grow with the number of resources'


def test_invalid_list_max_limit_names_the_variable(cloud_factory, monkeypatch):
    monkeypatch.setenv('LIST_MAX_LIMIT', 'abc')
    cloud_factory(SMALL)

    with pytest.raises(ValueError, match='LIST_MAX_LIMIT'):
        asyncio.run(TOOLS['get_volume_list']())


def test_paged_tools_document_limit_and_offset():
    for tool in set(PAGED) | set(PAGED_MULTI):
        params = inspect.signature(TOOLS[tool]).parameters
        assert {'limit', 'offset'} <= params.keys(), tool
        assert 'include_all' not in params, tool


@pytest.mark.parametrize('tool', ['get_instance', 'get_instance_details'])
@pytest.mark.parametrize('limit,expected', [(None, 100), (20, 20)])
def test_all_instances_page_defaults_to_list_max_limit(cloud_factory, tool, limit,
                                                       expected):
    cloud_factory(LARGE)
    kwargs = {} if limit is None else {'limit': limit}
    path = PAGED[tool][1]

    container, items = _page(tool, path, all_instances=True, **kwargs)

    assert len(items) == container['limit'] == expected


@pytest.mark.parametrize('total,limit,offset,expected', [
    (0, 50, 0, {'count': 0, 'has_next': False, 'next_offset': None}),
    (120, 50, 100, {'count': 20, 'has_next': False, 'next_offset': None}),
    (120, 50, 50, {'count': 50, 'has_next': True, 'next_offset': 100}),
    (120, 50, 500, {'count': 0, 'has_next': False, 'next_offset': None}),
])
def test_page_fields_edges(total, limit, offset, expected):
    from mcp_openstack_ops.paging import page_fields
    fields = page_fields(total, limit, offset)
    assert {key: fields[key] for key in expected} == expected
    assert fields['total_count'] == total


@pytest.mark.parametrize('limit,offset,expected', [
    (0, -5, (1, 0)), (500, 3, (100, 3)), (7, 0, (7, 0)),
])
def test_page_bounds_clamp(monkeypatch, limit, offset, expected):
    from mcp_openstack_ops.paging import page_bounds
    monkeypatch.delenv('LIST_MAX_LIMIT', raising=False)
    assert page_bounds(limit, offset) == expected
