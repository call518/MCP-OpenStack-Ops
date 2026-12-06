"""Large-scale listings: every read tool returns one bounded page.

No live cloud. A fake connection answers each SDK list call made without a
parent with N resources and each call scoped to a parent (positional argument
or a filter such as network_id=) with a few children. List calls honor
``marker`` like the OpenStack APIs (or ignore it, to model a server that does
not page), and the fake counts calls per method and the items each unscoped
list call yields. The tests check, for every read tool:

- it is classified below, so a new read tool cannot skip these checks;
- a list tool returns at most LIST_MAX_LIMIT items with the standard page
  fields, and following next_marker returns every item once;
- API-paged tools read at most limit + 1 items of their collection per page,
  and still page correctly when the server ignores the marker;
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
from openstack import exceptions as sdk_exceptions

import mcp_openstack_ops.tools as tools_pkg
from mcp_openstack_ops.paging import Page

PROJECT = 'project-a'
SMALL, LARGE = 30, 1200
CHILDREN = 3
PAGE_FIELDS = {'count', 'limit', 'has_next', 'next_marker'}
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
    'get_domains': ({}, 'domains'),
    'get_flavors': ({}, 'flavors'),
    'get_floating_ip_pools': ({}, 'pools'),
    'get_floating_ips': ({}, 'floating_ips'),
    'get_gnocchi_metrics': ({}, 'metrics'),
    'get_gnocchi_resources': ({}, 'resources'),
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
# Tools whose result holds several lists, each paged with the same limit and
# marker and described under pagination.<list>.
PAGED_MULTI = {
    'get_compute_agents': ({}, '', ('compute_services', 'hypervisors')),
    'get_availability_zones': ({}, 'result.availability_zones',
                               ('compute', 'network', 'volume')),
}
# Tools that ask the OpenStack API for one page (limit + 1 items after the
# marker) through their openstacksdk list call, or through Aodh, Barbican or
# Gnocchi paging. The other paged tools list everything and page in memory,
# because no single list call returns what they show: they match substrings,
# sort, merge several listings, aggregate (hypervisor totals), or use a REST
# call without paging.
API_PAGED = {
    'get_alarms', 'get_domains', 'get_floating_ips', 'get_gnocchi_resources',
    'get_heat_stacks', 'get_identity_groups', 'get_image_detail_list',
    'get_image_members', 'get_instance', 'get_instance_details',
    'get_instances_by_status', 'get_keypair_list',
    'get_load_balancer_amphorae', 'get_load_balancer_availability_zones',
    'get_load_balancer_flavors', 'get_load_balancer_health_monitors',
    'get_load_balancer_l7_policies', 'get_load_balancer_l7_rules',
    'get_load_balancer_list', 'get_load_balancer_listeners',
    'get_load_balancer_pool_members', 'get_load_balancer_pools',
    'get_load_balancer_providers', 'get_load_balancer_quotas',
    'get_network_agents', 'get_network_details', 'get_network_ports',
    'get_roles', 'get_routers', 'get_secret_containers', 'get_secret_orders',
    'get_secrets', 'get_security_groups', 'get_server_groups',
    'get_services', 'get_subnets',
    'get_volume_backups', 'get_volume_groups', 'get_volume_list',
    'get_volume_snapshots', 'get_volume_transfers', 'get_volume_types',
}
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
    'get_rally_report_analysis': 'analysis of one Rally report file',
    'get_resource_monitoring': 'aggregated usage',
    'get_secret_acl': 'ACL of one secret or container',
    'get_server_events': 'events of one instance; limit caps them',
    'get_server_volumes': 'volumes attached to one instance',
    'get_usage_statistics': 'aggregated usage',
}
# List tools over local files, not OpenStack; they page in memory with Page
# and are tested in their own test module.
LOCAL_PAGED = {'get_rally_report_list': 'tests/test_rally_reports.py'}
# Tools backed by REST calls the SDK fake does not model; their REST listing
# is replaced (see _install_rest_sources) and the SDK call checks skip them.
REST_BACKED = {'get_alarms', 'get_gnocchi_metrics', 'get_gnocchi_resources',
               'get_secret_containers', 'get_secret_orders', 'get_secrets',
               'get_volume_qos'}
# Tools whose list holds the children of the one parent they are given; the
# fake gives every parent N children for them.
PARENT_LISTS = {'get_heat_stack_details', 'get_image_members',
                'get_load_balancer_listeners', 'get_load_balancer_pool_members',
                'get_server_migrations'}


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
            member_id=name, microversion='2.96', **fields)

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
            cloud = self._cloud
            cloud.calls[f'{self._service}.{method}'] += 1
            if method == 'get' and self._service in cloud.rest_get:
                return cloud.rest_get[self._service](*args, **kwargs)
            kind = method.removesuffix('s')
            if method.startswith(SINGLE_PREFIXES):
                return FakeResource(kind, 0)
            scoped = bool(args or PARENT_FILTERS & kwargs.keys())
            if cloud.reject_paging and {'limit', 'marker'} & kwargs.keys():
                raise sdk_exceptions.SDKException(
                    'Endless pagination loop detected, aborting')
            return cloud.listing(kind, cloud.children if scoped else cloud.size,
                                 kwargs.get('marker'), scoped)
        return call


class FakeCloud:
    """Connection double: N resources per unscoped list call.

    Like the SDK, a list call is a generator that pages on its own: it yields
    every item after ``marker`` until the caller stops reading. ``max_read``
    is the most items one unscoped list call yielded.
    """

    def __init__(self, size: int, children: int = CHILDREN,
                 ignore_marker: bool = False, reject_paging: bool = False) -> None:
        self.size, self.children = size, children
        self.ignore_marker = ignore_marker
        # Like a server that ignores limit (the SDK then aborts an endless
        # pagination loop) or fails on marker (Octavia quotas: HTTP 500).
        self.reject_paging = reject_paging
        self.calls: Counter[str] = Counter()
        self.max_read = 0
        self.current_project_id = PROJECT
        self.auth = {'project_id': PROJECT}
        self.rest_get: dict[str, Any] = {}

    def listing(self, kind: str, count: int, marker: Any, scoped: bool):
        items = [FakeResource(kind, i) for i in range(count)]
        start = 0
        if marker is not None and not self.ignore_marker:
            start = [item.id for item in items].index(marker) + 1
        for read, item in enumerate(items[start:], 1):
            if not scoped:
                self.max_read = max(self.max_read, read)
            yield item

    def __getattr__(self, service: str) -> FakeProxy:
        if service.startswith('__'):
            raise AttributeError(service)
        return FakeProxy(service, self)


def _rest_rows(kind: str, size: int) -> list[dict[str, Any]]:
    return [{'id': f'{kind}-{i:06d}', 'alarm_id': f'{kind}-{i:06d}',
             'name': f'{kind}-{i:06d}', 'project_id': PROJECT, 'specs': {}}
            for i in range(size)]


def _after(rows: list[dict[str, Any]], marker: Any, key: str = 'id') -> int:
    return next((i + 1 for i, row in enumerate(rows) if row[key] == marker), 0)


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
            start = _after(rows, (params or {}).get('marker'), 'alarm_id')
            page = rows[start:start + params['limit']]
            return SimpleNamespace(json=lambda: page, raise_for_status=lambda: None)

    monkeypatch.setattr(alarms, 'Adapter', AodhAdapter)

    class GnocchiResources:
        def search(self, resource_type, query, details, limit, marker=None,
                   sorts=None):
            # Gnocchi's marker paging is stable only with a unique sort key.
            assert sorts == ['id:asc']
            cloud.calls['metric.resource_search'] += 1
            rows = [dict(row, type='generic', metrics={'cpu': f'metric-{i}'})
                    for i, row in enumerate(_rest_rows('resource', cloud.size))]
            start = _after(rows, marker)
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

    def make(size: int, tool: str = '', server: str = 'honors') -> FakeCloud:
        cloud = FakeCloud(size, size if tool in PARENT_LISTS else CHILDREN,
                          ignore_marker=server == 'ignores-marker',
                          reject_paging=server == 'rejects-paging')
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


def _item_id(item: Any) -> Any:
    return item.get('id') if isinstance(item, dict) else item


def test_every_read_tool_is_classified():
    classified = set(PAGED) | set(PAGED_MULTI) | set(NOT_LISTS) | set(LOCAL_PAGED)
    assert set(TOOLS) - classified == set(), 'classify new read tools here'
    assert classified - set(TOOLS) == set(), 'remove deleted tools here'
    assert API_PAGED <= set(PAGED)


@pytest.mark.parametrize('tool', sorted(PAGED))
def test_list_tool_returns_one_page(cloud_factory, tool):
    kwargs, path = PAGED[tool]
    cloud_factory(LARGE, tool)

    container, items = _page(tool, path, limit=500, **kwargs)

    assert PAGE_FIELDS <= container.keys(), f'{tool}: page fields missing'
    assert 'total_count' not in container, 'total_count only on request'
    assert container['limit'] == 100  # LIST_MAX_LIMIT default
    assert len(items) == container['count'] == 100
    assert container['has_next'] is True
    assert container['next_marker']


@pytest.mark.parametrize('tool', sorted(PAGED))
def test_total_count_on_request(cloud_factory, tool):
    kwargs, path = PAGED[tool]
    cloud_factory(LARGE, tool)

    container, _ = _page(tool, path, limit=10, include_total_count=True, **kwargs)

    assert container['total_count'] > 100


# Every paged tool against a server that honors markers; the SDK API-paged
# tools also against one that ignores the marker and one whose paged
# requests fail.
WALKS = ([(tool, 'honors') for tool in sorted(PAGED)]
         + [(tool, server) for tool in sorted(API_PAGED - REST_BACKED)
            for server in ('ignores-marker', 'rejects-paging')])


@pytest.mark.parametrize('tool,server', WALKS,
                         ids=[f'{tool}-{server}' for tool, server in WALKS])
def test_next_marker_reads_every_item_once(cloud_factory, monkeypatch, tool,
                                           server):
    kwargs, path = PAGED[tool]
    monkeypatch.setenv('LIST_MAX_LIMIT', '400')
    cloud_factory(LARGE, tool, server)

    container, items = _page(tool, path, limit=400, include_total_count=True,
                             **kwargs)
    total = container['total_count']
    seen = [_item_id(item) for item in items]
    while container['has_next']:
        container, items = _page(tool, path, limit=400,
                                 marker=container['next_marker'], **kwargs)
        seen += [_item_id(item) for item in items]

    assert len(seen) == total
    ids = [item for item in seen if item is not None]
    assert len(set(ids)) == len(ids), f'{tool}: an item was repeated'


@pytest.mark.parametrize('tool', sorted(API_PAGED - REST_BACKED))
def test_api_paged_tool_reads_one_page_from_the_api(cloud_factory, tool):
    kwargs, path = PAGED[tool]
    cloud = cloud_factory(LARGE, tool)

    first, _ = _page(tool, path, limit=20, **kwargs)
    _page(tool, path, limit=20, marker=first['next_marker'], **kwargs)

    assert cloud.max_read <= 21, f'{tool} read {cloud.max_read} items for a page'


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


# The openstacksdk proxy list methods that API-paged tools call with
# limit and marker. A fake accepts any argument, so check the real SDK.
SDK_PAGED_CALLS = {
    'compute': ('servers', 'server_groups', 'keypairs'),
    'network': ('networks', 'subnets', 'ports', 'ips', 'routers',
                'security_groups', 'agents'),
    'block_storage': ('volumes', 'snapshots', 'types', 'backups', 'groups',
                      'transfers'),
    'image': ('images', 'members'),
    'orchestration': ('stacks',),
    'identity': ('domains', 'groups', 'roles', 'services'),
    'load_balancer': ('load_balancers', 'listeners', 'pools', 'members',
                      'health_monitors', 'l7_policies', 'l7_rules', 'amphorae',
                      'availability_zones', 'flavors', 'providers', 'quotas'),
}
PROXY_MODULES = {
    'compute': 'openstack.compute.v2._proxy',
    'network': 'openstack.network.v2._proxy',
    'block_storage': 'openstack.block_storage.v3._proxy',
    'image': 'openstack.image.v2._proxy',
    'orchestration': 'openstack.orchestration.v1._proxy',
    'identity': 'openstack.identity.v3._proxy',
    'load_balancer': 'openstack.load_balancer.v2._proxy',
}


@pytest.mark.parametrize('service,method', [
    (service, method) for service, methods in SDK_PAGED_CALLS.items()
    for method in methods])
def test_sdk_list_calls_take_paging_parameters(service, method):
    proxy = importlib.import_module(PROXY_MODULES[service]).Proxy
    parameters = inspect.signature(getattr(proxy, method)).parameters.values()
    assert any(p.kind is p.VAR_KEYWORD for p in parameters), (
        f'{service}.{method} takes no query parameters; page it in memory')


def test_invalid_list_max_limit_names_the_variable(cloud_factory, monkeypatch):
    monkeypatch.setenv('LIST_MAX_LIMIT', 'abc')
    cloud_factory(SMALL)

    with pytest.raises(ValueError, match='LIST_MAX_LIMIT'):
        asyncio.run(TOOLS['get_volume_list']())


def test_foreign_marker_is_rejected_by_memory_paging(cloud_factory):
    cloud_factory(SMALL)

    out = asyncio.run(TOOLS['get_flavors'](marker='flavor-000003'))

    assert 'Invalid marker' in out and 'next_marker' in out


def test_paged_tools_take_the_page_parameters():
    for tool in set(PAGED) | set(PAGED_MULTI) | set(LOCAL_PAGED):
        params = inspect.signature(TOOLS[tool]).parameters
        assert {'limit', 'marker', 'include_total_count'} <= params.keys(), tool
        assert not {'offset', 'include_all'} & params.keys(), tool


@pytest.mark.parametrize('tool', ['get_instance', 'get_instance_details'])
@pytest.mark.parametrize('limit,expected', [(None, 100), (20, 20)])
def test_all_instances_page_defaults_to_list_max_limit(cloud_factory, tool, limit,
                                                       expected):
    cloud_factory(LARGE)
    kwargs = {} if limit is None else {'limit': limit}
    path = PAGED[tool][1]

    container, items = _page(tool, path, all_instances=True, **kwargs)

    assert len(items) == container['limit'] == expected


# --- Page itself --------------------------------------------------------------

def _rows(count: int) -> list[dict[str, str]]:
    return [{'id': f'r{i}'} for i in range(count)]


@pytest.mark.parametrize('limit,marker,expected', [
    (0, None, (1, ['r0'], True, '1')),
    (500, None, (100, [f'r{i}' for i in range(100)], True, '100')),
    (50, '100', (50, [f'r{i}' for i in range(100, 120)], False, None)),
    (50, '500', (50, [], False, None)),
])
def test_page_slice(monkeypatch, limit, marker, expected):
    monkeypatch.delenv('LIST_MAX_LIMIT', raising=False)
    page = Page(limit, marker)
    items = page.slice(_rows(120))
    assert (page.limit, [row['id'] for row in items], page.has_next,
            page.next_marker) == expected


@pytest.mark.parametrize('ignore_marker', [False, True])
def test_page_fetch_walks_every_page(ignore_marker):
    rows = _rows(95)
    reads = []

    def list_call(limit=None, marker=None):
        start = 0 if marker is None or ignore_marker else _after(rows, marker)
        for read, row in enumerate(rows[start:], 1):
            yield row
            if limit is not None:
                reads.append(read)

    seen, marker = [], None
    while True:
        page = Page(10, marker)
        seen += [row['id'] for row in page.fetch(list_call)]
        if not page.has_next:
            break
        marker = page.next_marker
        assert page.marker_ignored is (ignore_marker and len(seen) > 10)

    # Past page 2 too: a server that ignores the marker must not repeat pages.
    assert seen == [row['id'] for row in rows]
    if not ignore_marker:
        assert max(reads) <= 11


def test_page_fetch_total_counts_only_kept_items():
    rows = _rows(10)
    page = Page(3, include_total_count=True)

    page.fetch(lambda **kw: iter(rows), keep=lambda row: row['id'] != 'r4')

    assert page.total_count == 9


def test_page_fetch_falls_back_when_paging_fails():
    rows = _rows(12)

    def list_call(**query):
        if query:
            raise sdk_exceptions.SDKException('Endless pagination loop detected')
        return iter(rows)

    page = Page(5)
    assert [row['id'] for row in page.fetch(list_call)] == ['r0', 'r1', 'r2', 'r3', 'r4']
    assert page.marker_ignored and page.has_next


def test_page_fetch_reports_errors_not_about_paging():
    def list_call(**query):
        raise sdk_exceptions.ForbiddenException('policy does not allow')

    with pytest.raises(sdk_exceptions.ForbiddenException):
        Page(5).fetch(list_call)


def test_page_fetch_reports_a_deleted_marker_item():
    rows = _rows(30)
    page = Page(10)
    page.fetch(lambda **kw: iter(rows))
    marker = page.next_marker
    remaining = [row for row in rows if row['id'] != 'r9']

    with pytest.raises(ValueError, match='may have been deleted'):
        Page(10, marker).fetch(lambda **kw: iter(remaining))


def test_page_fields_carry_total_only_on_request():
    assert 'total_count' not in Page(5).fields(5)
    page = Page(5, include_total_count=True)
    page.slice(_rows(7))
    assert page.fields(5)['total_count'] == 7
