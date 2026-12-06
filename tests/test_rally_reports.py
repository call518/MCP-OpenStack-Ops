"""Rally report tools: file selection, parsing, analysis, masking, output."""

import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from mcp_openstack_ops.services import rally_reports as rr


def _stats(values, count=1):
    return {'iteration_count': len(values), 'min': min(values),
            'median': sorted(values)[len(values) // 2], '90%ile': max(values),
            '95%ile': max(values), 'max': max(values),
            'avg': sum(values) / len(values), 'success': '100.0%'}


def _workload(uuid, scenario, description, durations, errors=(), args=None,
              concurrency=1, context_error=None, start=1000.0):
    data = []
    for index, duration in enumerate(durations):
        stamp = start + index * duration / max(concurrency, 1)
        error = errors[index] if index < len(errors) else []
        data.append({
            'duration': duration, 'timestamp': stamp, 'idle_duration': 0.0,
            'error': error, 'output': {'additive': [], 'complete': []},
            'atomic_actions': [
                {'name': 'svc.create', 'children': [], 'started_at': stamp,
                 'finished_at': stamp + duration * 0.8},
                {'name': 'svc.delete', 'children': [],
                 'started_at': stamp + duration * 0.8,
                 'finished_at': stamp + duration},
            ],
        })
    failed = sum(1 for d in data if d['error'])
    return {
        'uuid': uuid, 'description': description,
        'runner': {'constant': {'times': len(durations),
                                'concurrency': concurrency}},
        'hooks': [], 'scenario': {scenario: args or {}},
        'start_time': start, 'load_duration': sum(durations),
        'full_duration': sum(durations) + 1,
        'statistics': {'durations': {
            'total': {'data': _stats(durations), 'count_per_iteration': 1,
                      'name': 'total', 'display_name': 'total', 'children': []},
            'atomics': [
                {'data': _stats([d * 0.8 for d in durations]),
                 'count_per_iteration': 1, 'name': 'svc.create',
                 'display_name': 'svc.create', 'children': []},
                {'data': _stats([d * 0.2 for d in durations]),
                 'count_per_iteration': 1, 'name': 'svc.delete',
                 'display_name': 'svc.delete', 'children': []},
            ]}},
        'data': data,
        'failed_iteration_count': failed,
        'total_iteration_count': len(durations),
        'contexts': {'network': {}},
        'contexts_results': [{
            'plugin_name': 'network@openstack', 'plugin_cfg': {},
            'setup': {'started_at': 1.0, 'finished_at': 2.0,
                      'atomic_actions': [], 'error': None},
            'cleanup': {'started_at': 3.0, 'finished_at': 4.5,
                        'atomic_actions': [], 'error': context_error},
        }],
        'position': 0, 'pass_sla': failed == 0,
        'sla_results': {'sla': [{'criterion': 'failure_rate',
                                 'success': failed == 0,
                                 'detail': 'Failure rate criteria'}]},
        'sla': {'failure_rate': {'max': 0}},
    }


CONFLICT = ['Conflict', ('Multiple possible networks found. (HTTP 409) '
            '(Request-ID: req-{n}0000000-0000-0000-0000-000000000000)'),
            'Traceback (most recent call last):\n  File "x.py"\nConflict']


def _conflict(n):
    return [CONFLICT[0], CONFLICT[1].format(n=n), CONFLICT[2]]


def _report(workloads, task_uuid='11111111-2222-3333-4444-555555555555'):
    return {
        'info': {'rally_version': '5.2.0', 'generated_at': '2026-12-06T00:00:00',
                 'format_version': '1.2'},
        'tasks': [{
            'uuid': task_uuid, 'title': 'demo', 'description': '',
            'status': 'finished', 'tags': [], 'env_uuid': 'e', 'env_name': 'lab',
            'created_at': '2026-12-06T00:00:00',
            'updated_at': '2026-12-06T01:00:00',
            'pass_sla': all(w['pass_sla'] for w in workloads),
            'subtasks': [{'uuid': 's', 'title': 'Svc', 'description': '',
                          'status': 'finished', 'created_at': '',
                          'updated_at': '', 'sla': {}, 'workloads': workloads}],
        }],
    }


def _current_workloads():
    return [
        _workload('aaaaaaaa-0000-0000-0000-000000000001', 'Svc.create_and_delete',
                  '[P] first', [1.0, 1.1, 1.2, 1.0, 5.0], concurrency=2),
        _workload('aaaaaaaa-0000-0000-0000-000000000002', 'Svc.create_and_delete',
                  '[P] second', [2.0, 2.0]),
        _workload('bbbbbbbb-0000-0000-0000-000000000003', 'Svc.boot_many',
                  '[P] many', [0.5, 0.5, 0.5],
                  errors=[_conflict(1), _conflict(2), _conflict(3)],
                  context_error=['Conflict', 'cleanup failed']),
        _workload('cccccccc-0000-0000-0000-000000000004', 'Other.update',
                  '[F] update', [0.3],
                  errors=[['InternalServerError',
                           ('boom (HTTP 500) https://admin:s3cr3t@keystone/v3 '
                           'X-Auth-Token: abcdef password=hunter2'),
                           'Traceback\nInternalServerError']],
                  args={'admin_password': 'topsecret', 'size': 1}),
    ]


def _html(workloads):
    scenarios = []
    for w in workloads:
        scenario = next(iter(w['scenario']))
        cls, met = scenario.split('.', 1)
        stats = w['statistics']['durations']
        rows = [[a['display_name'], *[a['data'][k] for k in (
            'min', 'median', '90%ile', '95%ile', 'max', 'avg', 'success',
            'iteration_count')]] for a in stats['atomics']]
        rows.append(['total', *[stats['total']['data'][k] for k in (
            'min', 'median', '90%ile', '95%ile', 'max', 'avg', 'success',
            'iteration_count')]])
        rows.append([' -> duration', 0, 0, 0, 0, 0, 0, '100.0%', 1])
        errors = [{'iteration': i + 1, 'timestamp': 't', 'type': d['error'][0],
                   'message': d['error'][1], 'traceback': d['error'][2]}
                  for i, d in enumerate(w['data']) if d['error']]
        config = {'subtasks': [{'title': 'Svc', 'description': w['description'],
                                'scenario': w['scenario'], 'runner': w['runner'],
                                'contexts': w['contexts']}],
                  'description': f"Auto-generated task (uuid={w['uuid']})"}
        scenarios.append({
            'cls': cls, 'met': met, 'pos': '0', 'name': met,
            'runner': 'constant', 'config': json.dumps(config),
            'description': w['description'], 'table': {'rows': rows},
            'errors': errors, 'load_duration': w['load_duration'],
            'full_duration': w['full_duration'], 'created_at': '2026-12-06T00:00:01',
            'sla': w['sla_results']['sla'], 'sla_success': w['pass_sla'],
            'iterations_count': w['total_iteration_count'],
        })
    return ('<!doctype html>\n<html><head>\n'
            '<meta name="generator" content="Rally version 5.2.0">\n'
            '<title>Rally | Rally Task Report</title></head><body><script>\n'
            f'$scope.scenarios = {json.dumps(scenarios)};\n'
            '$scope.location = {};\n</script></body></html>\n')


@pytest.fixture
def report_dir(tmp_path, monkeypatch):
    current = _current_workloads()
    baseline = [_workload(w['uuid'], next(iter(w['scenario'])), w['description'],
                          [0.5] * w['total_iteration_count'])
                for w in current]
    (tmp_path / 'run-2.json').write_text(json.dumps(_report(current)))
    (tmp_path / 'run-2.html').write_text(_html(current))
    (tmp_path / 'run-1.json').write_text(json.dumps(_report(baseline)))
    (tmp_path / 'html-only.html').write_text(_html(current))
    (tmp_path / 'other.json').write_text('{"a": 1}')
    (tmp_path / '.hidden.json').write_text(json.dumps(_report(current)))
    (tmp_path / 'sub').mkdir()
    (tmp_path / 'sub' / 'nested.json').write_text(json.dumps(_report(current)))
    outside = tmp_path.parent / f'{tmp_path.name}-outside.json'
    outside.write_text(json.dumps(_report(current)))
    (tmp_path / 'linked.json').symlink_to(outside)
    (tmp_path / 'index.html').symlink_to(tmp_path / 'run-2.html')
    os.utime(tmp_path / 'run-1.json', (1, 1))
    monkeypatch.setenv('RALLY_REPORT_DIR', str(tmp_path))
    monkeypatch.delenv('RALLY_REPORT_MAX_BYTES', raising=False)
    return tmp_path


def test_list_groups_formats_and_skips_other_files(report_dir):
    result = rr.list_reports()
    names = [r['name'] for r in result['reports']]
    assert set(names) == {'run-2', 'run-1', 'html-only'}
    assert names[-1] == 'run-1'  # oldest last
    run2 = next(r for r in result['reports'] if r['name'] == 'run-2')
    assert set(run2['formats']) == {'json', 'html'}
    assert run2['analyzed_format'] == 'json'
    assert run2['formats']['json']['rally_version'] == '5.2.0'
    html_only = next(r for r in result['reports'] if r['name'] == 'html-only')
    assert html_only['analyzed_format'] == 'html'
    assert result['skipped'] == {'not_rally_reports': 1, 'symbolic_links': 2}


def _list_tool():
    from mcp_openstack_ops.tools import get_rally_report_list as list_module
    return getattr(list_module.get_rally_report_list, 'fn', list_module.get_rally_report_list)


def test_list_tool_pages_like_other_list_tools(report_dir, monkeypatch):
    get_rally_report_list = _list_tool()
    every = [r['name'] for r in rr.list_reports()['reports']]
    seen, marker = [], ''
    while True:
        page = json.loads(asyncio.run(get_rally_report_list(limit=1, marker=marker)))
        assert page['count'] == len(page['reports']) == 1 and page['limit'] == 1
        assert 'total_count' not in page
        seen += [r['name'] for r in page['reports']]
        if not page['has_next']:
            assert page['next_marker'] is None
            break
        marker = page['next_marker']
    assert seen == every
    counted = json.loads(asyncio.run(get_rally_report_list(include_total_count=True)))
    assert counted['total_count'] == 3 and counted['has_next'] is False
    monkeypatch.setenv('LIST_MAX_LIMIT', '2')
    capped = json.loads(asyncio.run(get_rally_report_list(limit=50)))
    assert capped['limit'] == 2 and capped['count'] == 2 and capped['has_next']
    bad = json.loads(asyncio.run(get_rally_report_list(marker='x')))
    assert bad['success'] is False and 'Invalid marker' in bad['message']


@pytest.mark.parametrize('name', [
    '', '..', '.hidden', '../run-2', 'sub/nested', 'a\\b', '/etc/passwd',
    'file:///etc/passwd', 'https://example.com/run-2.json', 'run\x00-2',
])
def test_paths_and_urls_are_refused(report_dir, name):
    with pytest.raises(rr.RallyReportError) as exc:
        rr.analyze_report(name)
    assert exc.value.code == 'INVALID_REPORT_NAME'


@pytest.mark.parametrize('name', ['linked', 'index', 'nested', 'missing'])
def test_links_subdirectories_and_unknown_names_are_not_found(report_dir, name):
    with pytest.raises(rr.RallyReportError) as exc:
        rr.analyze_report(name)
    assert exc.value.code == 'REPORT_NOT_FOUND'


def test_not_found_lists_candidates(report_dir):
    with pytest.raises(rr.RallyReportError) as exc:
        rr.analyze_report('run')
    assert {'run-1', 'run-2'} <= set(exc.value.details['candidates'])


def test_non_rally_file_is_refused_without_content(report_dir):
    with pytest.raises(rr.RallyReportError) as exc:
        rr.analyze_report('other')
    assert exc.value.code == 'REPORT_FORMAT_UNRECOGNIZED'
    assert '"a"' not in exc.value.message


def test_size_limit(report_dir, monkeypatch):
    monkeypatch.setenv('RALLY_REPORT_MAX_BYTES', '100')
    with pytest.raises(rr.RallyReportError) as exc:
        rr.analyze_report('run-2')
    assert exc.value.code == 'REPORT_TOO_LARGE'


@pytest.mark.parametrize('value, code', [
    (None, 'RALLY_REPORT_DIR_NOT_SET'), ('/nonexistent/rally', 'RALLY_REPORT_DIR_UNAVAILABLE'),
])
def test_directory_setting_errors(monkeypatch, value, code):
    if value is None:
        monkeypatch.delenv('RALLY_REPORT_DIR', raising=False)
    else:
        monkeypatch.setenv('RALLY_REPORT_DIR', value)
    with pytest.raises(rr.RallyReportError) as exc:
        rr.list_reports()
    assert exc.value.code == code


@pytest.mark.parametrize('name, fmt', [
    ('run-2', 'json'), ('run-2.json', 'json'), ('run-2.html', 'html'),
    ('html-only', 'html'),
])
def test_json_is_preferred_and_extension_forces_format(report_dir, name, fmt):
    result = rr.analyze_report(name)
    assert result['source']['format'] == fmt
    summary = result['summary']
    assert summary['workloads'] == 4
    assert summary['failed_sla'] == 2
    assert summary['failed_iterations'] == 4
    assert summary['by_service']['Svc']['failed_workloads'] == 1


def test_html_lacks_json_only_data(report_dir):
    result = rr.analyze_report('run-2.html')
    assert result['context_errors'] is None
    assert any('HTML report' in item for item in result['limits'])
    # The workload UUID is taken from the task config of the HTML page.
    keys = {f['key']: f['uuid'] for f in result['failures']}
    assert keys['Svc.boot_many#1'] == 'bbbbbbbb-0000-0000-0000-000000000003'


def test_html_without_rally_data_is_refused(report_dir):
    (report_dir / 'broken.html').write_text(
        '<meta name="generator" content="Rally version 9.9.9">')
    with pytest.raises(rr.RallyReportError) as exc:
        rr.analyze_report('broken')
    assert exc.value.code == 'REPORT_FORMAT_UNRECOGNIZED'
    assert 'rally task report --json' in exc.value.message


def test_duplicate_scenarios_get_numbered_keys(report_dir):
    result = rr.analyze_report('run-2')
    keys = [row['key'] for row in result['workloads']]
    assert keys[:2] == ['Svc.create_and_delete#1', 'Svc.create_and_delete#2']


@pytest.mark.parametrize('wanted, key', [
    ('Svc.create_and_delete#2', 'Svc.create_and_delete#2'),
    ('aaaaaaaa-0000-0000-0000-000000000002', 'Svc.create_and_delete#2'),
    ('bbbbbbbb', 'Svc.boot_many#1'),
    ('Svc.boot_many', 'Svc.boot_many#1'),
])
def test_workload_lookup(report_dir, wanted, key):
    result = rr.analyze_report('run-2', workload=wanted)
    assert result['kind'] == 'workload'
    assert result['workload']['key'] == key


@pytest.mark.parametrize('wanted, code', [
    ('Svc.create_and_delete', 'WORKLOAD_AMBIGUOUS'),
    ('aaaaaaaa', 'WORKLOAD_AMBIGUOUS'),
    ('create_and', 'WORKLOAD_NOT_FOUND'),
])
def test_workload_lookup_errors_list_candidates(report_dir, wanted, code):
    with pytest.raises(rr.RallyReportError) as exc:
        rr.analyze_report('run-2', workload=wanted)
    assert exc.value.code == code
    keys = {c['key'] for c in exc.value.details['candidates']}
    assert keys == {'Svc.create_and_delete#1', 'Svc.create_and_delete#2'}


def test_errors_are_grouped_and_classified(report_dir):
    result = rr.analyze_report('run-2')
    failures = {f['key']: f for f in result['failures']}
    groups = failures['Svc.boot_many#1']['error_groups']
    assert len(groups) == 1
    assert groups[0]['count'] == 3 and groups[0]['iterations'] == [1, 2, 3]
    assert groups[0]['classification']['side'] == 'task_or_client'
    assert 'Traceback' in groups[0]['traceback']
    server_error = failures['Other.update#1']['error_groups'][0]
    assert server_error['classification']['side'] == 'cloud'


@pytest.mark.parametrize('error_type, message, side', [
    ('BadRequest', 'Invalid input (HTTP 400)', 'task_or_client'),
    ('Conflict', 'ambiguous (HTTP 409)', 'task_or_client'),
    ('TypeError', 'unexpected keyword argument', 'task_or_client'),
    ('AttributeError', "'NoneType' object has no attribute 'pop'", 'task_or_client'),
    ('ServiceUnavailable', 'down (HTTP 503)', 'cloud'),
    ('TimeoutException', 'Rally tired waiting', 'cloud'),
    ('GetResourceErrorStatus', 'Resource has ERROR status', 'cloud'),
    ('NotFound', 'Not found (HTTP 404)', 'unknown'),
    ('SomethingElse', 'no code', 'unknown'),
])
def test_classification(error_type, message, side):
    assert rr._classify(error_type, message)['side'] == side


def test_traceback_can_be_left_out(report_dir):
    result = rr.analyze_report('run-2', include_traceback=False)
    groups = [g for f in result['failures'] for g in f['error_groups']]
    assert groups and all('traceback' not in g for g in groups)


def test_context_errors_and_performance(report_dir):
    result = rr.analyze_report('run-2')
    assert result['context_errors'] == [{
        'workload': 'Svc.boot_many#1', 'context': 'network@openstack',
        'phase': 'cleanup', 'duration': 1.5, 'error': 'Conflict: cleanup failed'}]
    perf = result['performance']
    assert perf['high_spread'][0]['workload'] == 'Svc.create_and_delete#1'
    assert all(p['action'] == 'svc.create' for p in perf['dominant_action'])
    assert perf['slowest_actions_by_p95'][0]['action'] == 'svc.create'


def test_filters_keep_the_whole_summary(report_dir):
    result = rr.analyze_report('run-2', service='other', status='failed')
    assert [row['key'] for row in result['workloads']] == ['Other.update#1']
    assert [f['key'] for f in result['failures']] == ['Other.update#1']
    assert result['summary']['workloads'] == 4


def test_invalid_status(report_dir):
    with pytest.raises(rr.RallyReportError) as exc:
        rr.analyze_report('run-2', status='broken')
    assert exc.value.code == 'INVALID_STATUS'


def test_baseline_comparison(report_dir):
    diff = rr.analyze_report('run-2', baseline='run-1')['baseline_diff']
    assert diff['matched_workloads'] == 4
    assert diff['newly_failed'] == ['Svc.boot_many#1', 'Other.update#1']
    assert diff['timing_not_compared'] == ['Svc.boot_many#1', 'Other.update#1']
    assert [c['workload'] for c in diff['slower_by_p95']] == [
        'Svc.create_and_delete#1', 'Svc.create_and_delete#2']


def test_baseline_name_is_checked_like_report(report_dir):
    with pytest.raises(rr.RallyReportError) as exc:
        rr.analyze_report('run-2', baseline='../run-1')
    assert exc.value.code == 'INVALID_REPORT_NAME'


def test_masking(report_dir):
    result, count = rr.mask_secrets(rr.analyze_report('run-2'))
    text = json.dumps(result)
    for secret in ('s3cr3t', 'abcdef', 'hunter2', 'topsecret'):
        assert secret not in text
    assert 'keystone/v3' in text and 'req-1' in text
    assert count == 4


def test_markdown_report_sections(report_dir):
    result, masked = rr.mask_secrets(rr.analyze_report('run-2', baseline='run-1'))
    result['masked'] = masked
    text = rr.fit(result, rr.render_markdown)
    for heading in ('# Rally task report analysis', '## Summary', '## Failures',
                    '## Context setup and cleanup errors', '## Workloads',
                    '## Performance', '## Comparison with the baseline',
                    '## Limits'):
        assert heading in text
    assert '4 credential-like values' in text
    detail = rr.render_markdown(rr.analyze_report('run-2', workload='Svc.boot_many'))
    assert '## Iterations' in detail and '## Context setup and cleanup' in detail


def test_output_is_shortened_and_marked(report_dir, monkeypatch):
    monkeypatch.setattr(rr, 'MAX_OUTPUT_CHARS', 2500)
    result = rr.analyze_report('run-2')
    text = rr.fit(result, rr.render_markdown)
    sections = {item['section'] for item in result['truncated']}
    assert {'workloads', 'tracebacks'} <= sections
    # The list of cuts sits at the top, so the final cut cannot remove it.
    assert text.index('Output shortened') < text.index('## Summary')
    assert '- workloads: 2 of 4 shown' in text
    assert text.endswith('Narrow it with service, status or workload.]\n')


def test_tool_returns_json_errors_and_markdown(report_dir):
    from mcp_openstack_ops.tools import get_rally_report_analysis as report_module
    from mcp_openstack_ops.tools import get_rally_report_list as list_module

    # Registered tools wrap the function; unregistered ones are plain.
    get_rally_report_analysis = getattr(report_module.get_rally_report_analysis, 'fn',
                               report_module.get_rally_report_analysis)
    get_rally_report_list = getattr(list_module.get_rally_report_list, 'fn',
                                list_module.get_rally_report_list)

    listed = json.loads(asyncio.run(get_rally_report_list()))
    assert listed['success'] is True and listed['count'] == 3
    text = asyncio.run(get_rally_report_analysis(report='run-2'))
    assert text.startswith('# Rally task report analysis')
    as_json = json.loads(asyncio.run(get_rally_report_analysis(report='run-2',
                                                      format='json')))
    assert as_json['success'] is True and as_json['masked'] == 4
    error = json.loads(asyncio.run(get_rally_report_analysis(report='/etc/passwd')))
    assert error == {'success': False, 'error': 'INVALID_REPORT_NAME',
                     'message': error['message']}
    bad_format = json.loads(asyncio.run(get_rally_report_analysis(report='run-2',
                                                         format='xml')))
    assert bad_format['error'] == 'INVALID_FORMAT'


@pytest.mark.parametrize('directory, registered', [('', False), ('/tmp', True)])
def test_registration_follows_rally_report_dir(directory, registered):
    script = '''
import asyncio
from mcp_openstack_ops.mcp_main import mcp

async def main():
    tools = {t.name: t for t in await mcp.list_tools()}
    names = {'get_rally_report_list', 'get_rally_report_analysis'}
    print(sorted(names & tools.keys()))
    for name in names & tools.keys():
        hint = tools[name].annotations.model_dump(by_alias=True)['readOnlyHint']
        assert hint is True, name

asyncio.run(main())
'''
    result = subprocess.run(
        [sys.executable, '-c', script], check=False,
        cwd=Path(__file__).resolve().parents[1],
        env={**os.environ, 'RALLY_REPORT_DIR': directory},
        capture_output=True, text=True, timeout=60,
    )
    assert result.returncode == 0, result.stderr
    expected = "['get_rally_report_analysis', 'get_rally_report_list']" if registered else '[]'
    assert result.stdout.strip().splitlines()[-1] == expected
