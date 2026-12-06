"""Read and analyze Rally task reports kept in RALLY_REPORT_DIR.

The tools never take a path or URL. A report is chosen by a name that
list_reports() returned: the file name without its extension. The name is
checked against the files directly in RALLY_REPORT_DIR; subdirectories,
hidden files and symbolic links are never read.

`rally task report --json` and the HTML of `rally task report` are both read.
When a report exists in both formats, the JSON file is used: it is Rally's
documented export (format_version 1.x) and keeps per-iteration data, workload
UUIDs and context errors that the HTML page does not carry. The HTML page is
read from the data embedded in Rally's report template, which was checked with
Rally 5.2.0 and may change in other Rally versions.

No OpenStack API is called.
"""

from __future__ import annotations

import difflib
import json
import os
import re
import stat
from datetime import UTC, datetime
from typing import Any

from ..settings import rally_report_dir, rally_report_max_bytes

FORMATS = ('json', 'html')
SNIFF_BYTES = 4096
TOP_N = 10
SPREAD_MIN_ITERATIONS = 5
SPREAD_RATIO = 2.0
DOMINANT_SHARE = 0.5
TRACEBACK_MAX_LINES = 60
DETAIL_MAX_ITERATIONS = 200
MAX_OUTPUT_CHARS = 80_000
CANDIDATE_LIMIT = 10

_HTML_SCENARIOS = re.compile(r'\$scope\.scenarios\s*=\s*')
_HTML_GENERATOR = re.compile(
    r'<meta\s+name="generator"\s+content="Rally version ([^"]+)"')
_UUID = re.compile(
    r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', re.IGNORECASE)
_REQUEST_ID = re.compile(r'req-[0-9a-f-]{36}', re.IGNORECASE)
_WORKLOAD_UUID_IN_CONFIG = re.compile(r'uuid=([0-9a-f-]{36})', re.IGNORECASE)
_REPEAT_SUFFIX = re.compile(r'\s*\(x(\d+)\)$')
_HTTP_CODE = re.compile(r'\(HTTP (\d{3})\)')

# Values that look like credentials are replaced; hosts, paths, UUIDs and
# request IDs stay, because they are what a failure is diagnosed with.
_SECRET_KEY = re.compile(
    r'pass(word|wd)?$|secret|token$|api[_-]?key|credential|authorization', re.IGNORECASE)
_SECRET_PATTERNS = (
    re.compile(r'(\b[a-z][a-z0-9+.-]*://[^/\s:@]+:)([^@\s/]+)(@)', re.IGNORECASE),
    re.compile(r'(\bX-(?:Auth|Subject)-Token["\']?\s*[:=]\s*["\']?)'
               r'([^\s"\',}]+)()', re.IGNORECASE),
    re.compile(r'(\bAuthorization["\']?\s*[:=]\s*["\']?(?:Bearer\s+|Basic\s+)?)'
               r'([^\s"\',}]+)()', re.IGNORECASE),
    re.compile(r'(\b(?:password|passwd|secret|api[_-]?key|auth[_-]?token|'
               r'client[_-]?secret)["\']?\s*[:=]\s*["\']?)([^\s"\',}&]+)()',
               re.IGNORECASE),
)
MASK = '***'

# Exception types and HTTP codes behind the failure classification. The
# classification is a heuristic and is labeled as one in the output.
_CLIENT_SIDE_TYPES = {
    'TypeError', 'AttributeError', 'KeyError', 'ValueError', 'NameError',
    'IndexError', 'InvalidTaskException', 'InvalidArgumentsException',
    'ValidationError', 'InvalidConfigException', 'NotFoundException',
}
_CLOUD_SIDE_TYPES = {
    'TimeoutException', 'GetResourceErrorStatus', 'GetResourceFailure',
    'GetResourceNotFound', 'ServiceUnavailable', 'InternalServerError',
    'ConnectFailure', 'ConnectionError', 'ConnectTimeout', 'GatewayTimeout',
    'SSHTimeout', 'SSHError',
}


class RallyReportError(Exception):
    """A report could not be selected or read; code names the reason."""

    def __init__(self, code: str, message: str, **details: Any) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details

    def as_dict(self) -> dict[str, Any]:
        """Return the error as the tools' failure result."""
        return {'success': False, 'error': self.code, 'message': self.message,
                **self.details}


# ---------------------------------------------------------------------------
# Selecting files
# ---------------------------------------------------------------------------

def _directory() -> str:
    directory = rally_report_dir()
    if not directory:
        raise RallyReportError(
            'RALLY_REPORT_DIR_NOT_SET',
            'RALLY_REPORT_DIR is not set; the server reads no Rally reports.')
    if not os.path.isdir(directory):
        raise RallyReportError(
            'RALLY_REPORT_DIR_UNAVAILABLE',
            'RALLY_REPORT_DIR is not a readable directory on the server.')
    return directory


Group = dict[str, tuple[str, os.stat_result]]


def _scan(directory: str) -> tuple[dict[str, Group], int]:
    """Map report name -> {format: (file name, stat)} for regular files.

    Only files directly in directory count. Returns the map and the number of
    symbolic links skipped.
    """
    groups: dict[str, Group] = {}
    links = 0
    with os.scandir(directory) as entries:
        for entry in entries:
            if entry.name.startswith('.'):
                continue
            if entry.is_symlink():
                links += 1
                continue
            if not entry.is_file(follow_symlinks=False):
                continue
            stem, dot, ext = entry.name.rpartition('.')
            if not dot or not stem or ext.lower() not in FORMATS:
                continue
            groups.setdefault(stem, {})[ext.lower()] = (
                entry.name, entry.stat(follow_symlinks=False))
    return groups, links


def _read(directory: str, file_name: str) -> bytes:
    """Read a regular file without following a symbolic link."""
    path = os.path.join(directory, file_name)
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
    except OSError as exc:
        raise RallyReportError('REPORT_UNREADABLE',
                               f'Cannot open "{file_name}": {exc.strerror}.'
                               ) from exc
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise RallyReportError('REPORT_UNREADABLE',
                                   f'"{file_name}" is not a regular file.')
        limit = rally_report_max_bytes()
        if info.st_size > limit:
            raise RallyReportError(
                'REPORT_TOO_LARGE',
                f'"{file_name}" has {info.st_size} bytes; '
                f'RALLY_REPORT_MAX_BYTES allows {limit}.')
        with os.fdopen(fd, 'rb') as handle:
            fd = -1
            return handle.read(limit + 1)
    finally:
        if fd >= 0:
            os.close(fd)


def _sniff(directory: str, file_name: str, fmt: str) -> dict[str, Any]:
    """Tell from the start of a file whether it is a Rally report."""
    path = os.path.join(directory, file_name)
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
        with os.fdopen(fd, 'rb') as handle:
            head = handle.read(SNIFF_BYTES).decode('utf-8', 'replace')
    except OSError:
        return {'rally': False}
    if fmt == 'json':
        rally = head.lstrip().startswith('{') and '"tasks"' in head
        version = re.search(r'"rally_version"\s*:\s*"([^"]+)"', head)
        return {'rally': rally or bool(version),
                'rally_version': version.group(1) if version else None}
    version = _HTML_GENERATOR.search(head)
    return {'rally': bool(version),
            'rally_version': version.group(1) if version else None}


def _check_name(name: str, label: str = 'report') -> str:
    name = (name or '').strip()
    if (not name or name in ('.', '..') or name.startswith('.')
            or any(ch in name for ch in '/\\\x00')):
        raise RallyReportError(
            'INVALID_REPORT_NAME',
            f'{label} must be a report name returned by get_rally_report_list, '
            'not a path or URL.')
    return name


def _select(name: str, label: str = 'report') -> tuple[str, str, str, str]:
    """Return (directory, report name, format, file name) for a report name.

    A name without extension uses the JSON file when there is one, else the
    HTML file. A name ending in .json or .html uses that file.
    """
    name = _check_name(name, label)
    directory = _directory()
    groups, _ = _scan(directory)
    forced = None
    stem = name
    if stem not in groups:
        prefix, dot, ext = name.rpartition('.')
        if dot and ext.lower() in FORMATS and ext.lower() in groups.get(prefix, {}):
            stem, forced = prefix, ext.lower()
        else:
            lowered = name.lower()
            close = difflib.get_close_matches(
                name, list(groups), n=CANDIDATE_LIMIT, cutoff=0.4)
            candidates = sorted(
                {*close, *(g for g in groups if lowered in g.lower())},
                reverse=True)[:CANDIDATE_LIMIT]
            raise RallyReportError(
                'REPORT_NOT_FOUND',
                f'No report named "{name}" in RALLY_REPORT_DIR. '
                'Call get_rally_report_list for the names.',
                candidates=candidates)
    fmt = forced or ('json' if 'json' in groups[stem] else 'html')
    return directory, stem, fmt, groups[stem][fmt][0]


# ---------------------------------------------------------------------------
# Listing
# ---------------------------------------------------------------------------

def _iso(timestamp: float | None) -> str | None:
    if timestamp is None:
        return None
    return datetime.fromtimestamp(timestamp, UTC).isoformat(timespec='seconds')


def list_reports() -> dict[str, Any]:
    """List every Rally report in RALLY_REPORT_DIR, newest first.

    Reports modified at the same second are ordered by name, so that pages
    read by position stay stable.
    """
    directory = _directory()
    groups, links = _scan(directory)
    reports = []
    unrecognized = 0
    for stem, formats in groups.items():
        entry: dict[str, Any] = {'name': stem, 'formats': {}}
        for fmt in FORMATS:
            if fmt not in formats:
                continue
            file_name, info = formats[fmt]
            sniff = _sniff(directory, file_name, fmt)
            if not sniff['rally']:
                continue
            entry['formats'][fmt] = {
                'file': file_name, 'bytes': info.st_size,
                'modified_at': _iso(info.st_mtime),
                'rally_version': sniff.get('rally_version'),
            }
        if not entry['formats']:
            unrecognized += 1
            continue
        entry['analyzed_format'] = 'json' if 'json' in entry['formats'] else 'html'
        entry['modified_at'] = max(
            f['modified_at'] for f in entry['formats'].values())
        reports.append(entry)
    reports.sort(key=lambda r: (r['modified_at'], r['name']), reverse=True)
    return {
        'success': True,
        'reports': reports,
        'skipped': {'not_rally_reports': unrecognized, 'symbolic_links': links},
    }


# ---------------------------------------------------------------------------
# Parsing into one model
# ---------------------------------------------------------------------------

def _num(value: Any) -> float | None:
    try:
        return None if value is None else float(value)
    except (TypeError, ValueError):
        return None


def _stat_row(name: str, data: dict[str, Any], count: int = 1) -> dict[str, Any]:
    return {
        'name': name,
        'count_per_iteration': count,
        'min': _num(data.get('min')),
        'median': _num(data.get('median')),
        'p90': _num(data.get('90%ile')),
        'p95': _num(data.get('95%ile')),
        'max': _num(data.get('max')),
        'avg': _num(data.get('avg')),
        'success': data.get('success'),
        'iterations': data.get('iteration_count'),
    }


def _runner(runner: Any) -> dict[str, Any]:
    if isinstance(runner, dict) and len(runner) == 1:
        kind, cfg = next(iter(runner.items()))
        cfg = cfg if isinstance(cfg, dict) else {}
        return {'type': kind, 'times': cfg.get('times'),
                'concurrency': cfg.get('concurrency'), 'config': cfg}
    return {'type': str(runner) if runner else None, 'times': None,
            'concurrency': None, 'config': runner}


def _error_text(error: Any) -> str | None:
    if not error:
        return None
    if isinstance(error, (list, tuple)):
        return ': '.join(str(part) for part in error[:2] if part)
    return str(error)


def _max_parallel(iterations: list[dict[str, Any]]) -> int | None:
    events = []
    for item in iterations:
        start, duration = item.get('timestamp'), item.get('duration')
        if start is None or duration is None:
            continue
        events.append((start, 1))
        events.append((start + duration, -1))
    if not events:
        return None
    running = peak = 0
    for _, step in sorted(events, key=lambda e: (e[0], e[1])):
        running += step
        peak = max(peak, running)
    return peak


def _json_workload(raw: dict[str, Any], subtask: str) -> dict[str, Any]:
    scenario_cfg = raw.get('scenario') or {}
    scenario = next(iter(scenario_cfg), 'unknown')
    durations = (raw.get('statistics') or {}).get('durations') or {}
    total = durations.get('total') or {}
    atomics = [
        _stat_row(item.get('display_name') or item.get('name', ''),
                  item.get('data') or {}, item.get('count_per_iteration') or 1)
        for item in durations.get('atomics') or []
    ]
    data = sorted(raw.get('data') or [], key=lambda d: d.get('timestamp') or 0)
    iterations = []
    errors = []
    for index, item in enumerate(data, 1):
        error = item.get('error') or []
        atomic_times: dict[str, float] = {}
        for action in item.get('atomic_actions') or []:
            started, finished = action.get('started_at'), action.get('finished_at')
            if started is not None and finished is not None:
                key = action.get('name', '')
                atomic_times[key] = round(
                    atomic_times.get(key, 0.0) + finished - started, 3)
        iterations.append({
            'iteration': index,
            'started_at': _iso(item.get('timestamp')),
            'timestamp': item.get('timestamp'),
            'duration': _num(item.get('duration')),
            'idle_duration': _num(item.get('idle_duration')),
            'error': _error_text(error),
            'atomics': atomic_times,
        })
        if error:
            parts = list(error) + ['', '', '']
            errors.append({'iteration': index,
                           'timestamp': _iso(item.get('timestamp')),
                           'type': str(parts[0]), 'message': str(parts[1]),
                           'traceback': str(parts[2])})
    context_results = []
    for ctx in raw.get('contexts_results') or []:
        for phase in ('setup', 'cleanup'):
            info = ctx.get(phase) or {}
            started, finished = info.get('started_at'), info.get('finished_at')
            context_results.append({
                'context': ctx.get('plugin_name'), 'phase': phase,
                'duration': (round(finished - started, 3)
                             if started is not None and finished is not None
                             else None),
                'error': _error_text(info.get('error')),
            })
    return {
        'scenario': scenario,
        'uuid': raw.get('uuid'),
        'subtask': subtask,
        'description': raw.get('description') or '',
        'args': scenario_cfg.get(scenario, {}),
        'runner': _runner(raw.get('runner')),
        'contexts': raw.get('contexts') or {},
        'sla': (raw.get('sla_results') or {}).get('sla') or [],
        'pass_sla': bool(raw.get('pass_sla')),
        'iterations_total': raw.get('total_iteration_count'),
        'iterations_failed': raw.get('failed_iteration_count'),
        'load_duration': _num(raw.get('load_duration')),
        'full_duration': _num(raw.get('full_duration')),
        'started_at': _iso(raw.get('start_time')),
        'total': _stat_row('total', total.get('data') or {}),
        'atomics': atomics,
        'errors': errors,
        'context_results': context_results,
        'iteration_data': iterations,
        'max_parallel': _max_parallel(data),
    }


def _parse_json(content: bytes) -> dict[str, Any]:
    try:
        doc = json.loads(content)
    except (ValueError, UnicodeDecodeError) as exc:
        raise RallyReportError('REPORT_FORMAT_UNRECOGNIZED',
                               'The JSON file could not be parsed.') from exc
    if not isinstance(doc, dict) or not isinstance(doc.get('tasks'), list):
        raise RallyReportError(
            'REPORT_FORMAT_UNRECOGNIZED',
            'The JSON file is not a Rally task report '
            '(rally task report --json).')
    info = doc.get('info') or {}
    tasks = []
    for task in doc['tasks']:
        workloads = [
            _json_workload(workload, subtask.get('title') or '')
            for subtask in task.get('subtasks') or []
            for workload in subtask.get('workloads') or []
        ]
        tasks.append({
            'uuid': task.get('uuid'),
            'title': task.get('title') or '',
            'env_name': task.get('env_name'),
            'status': task.get('status'),
            'created_at': task.get('created_at'),
            'updated_at': task.get('updated_at'),
            'pass_sla': task.get('pass_sla'),
            'workloads': workloads,
        })
    return {'rally_version': info.get('rally_version'),
            'format_version': info.get('format_version'),
            'generated_at': info.get('generated_at'),
            'tasks': tasks}


def _html_table(table: Any) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    total: dict[str, Any] = _stat_row('total', {})
    atomics = []
    rows = table.get('rows') if isinstance(table, dict) else None
    for row in rows or []:
        if not row:
            continue
        raw_name = str(row[0])
        if raw_name.startswith(' '):
            continue  # children of an atomic action or of the total
        values = dict(zip(
            ('min', 'median', '90%ile', '95%ile', 'max', 'avg', 'success',
             'iteration_count'), row[1:], strict=False))
        name = raw_name.strip()
        if name == 'total':
            total = _stat_row('total', values)
            continue
        repeat = _REPEAT_SUFFIX.search(name)
        atomics.append(_stat_row(name, values,
                                 int(repeat.group(1)) if repeat else 1))
    return total, atomics


def _html_workload(raw: dict[str, Any]) -> dict[str, Any]:
    try:
        config = json.loads(raw.get('config') or '{}')
    except ValueError:
        config = {}
    subtask = (config.get('subtasks') or [{}])[0] if isinstance(config, dict) else {}
    scenario_cfg = subtask.get('scenario') or {}
    scenario = f"{raw.get('cls', '')}.{raw.get('met', '')}"
    uuid = _WORKLOAD_UUID_IN_CONFIG.search(str(config.get('description', ''))
                                          if isinstance(config, dict) else '')
    total, atomics = _html_table(raw.get('table'))
    errors = [{
        'iteration': error.get('iteration'),
        'timestamp': str(error.get('timestamp', '')).replace('\n', ' '),
        'type': str(error.get('type', '')),
        'message': str(error.get('message', '')),
        'traceback': str(error.get('traceback', '')),
    } for error in raw.get('errors') or []]
    return {
        'scenario': scenario,
        'uuid': uuid.group(1) if uuid else None,
        'subtask': subtask.get('title') or '',
        'description': raw.get('description') or subtask.get('description') or '',
        'args': scenario_cfg.get(scenario, {}),
        'runner': _runner(subtask.get('runner') or raw.get('runner')),
        'contexts': subtask.get('contexts') or {},
        'sla': raw.get('sla') or [],
        'pass_sla': bool(raw.get('sla_success')),
        'iterations_total': raw.get('iterations_count'),
        'iterations_failed': len(errors),
        'load_duration': _num(raw.get('load_duration')),
        'full_duration': _num(raw.get('full_duration')),
        'started_at': raw.get('created_at'),
        'total': total,
        'atomics': atomics,
        'errors': errors,
        'context_results': None,
        'iteration_data': None,
        'max_parallel': None,
    }


def _parse_html(content: bytes) -> dict[str, Any]:
    text = content.decode('utf-8', 'replace')
    match = _HTML_SCENARIOS.search(text)
    if not match:
        raise RallyReportError(
            'REPORT_FORMAT_UNRECOGNIZED',
            'The HTML file has no Rally report data. Use the JSON report '
            '(rally task report --json) instead.')
    try:
        scenarios, _ = json.JSONDecoder().raw_decode(text, match.end())
    except ValueError as exc:
        raise RallyReportError(
            'REPORT_FORMAT_UNRECOGNIZED',
            'The Rally data in the HTML file could not be parsed; this Rally '
            'version may use another report template. Use the JSON report '
            '(rally task report --json) instead.') from exc
    if not isinstance(scenarios, list):
        raise RallyReportError('REPORT_FORMAT_UNRECOGNIZED',
                               'The HTML file has no Rally report data.')
    version = _HTML_GENERATOR.search(text)
    workloads = [_html_workload(item) for item in scenarios
                 if isinstance(item, dict)]
    started = [w['started_at'] for w in workloads if w['started_at']]
    return {
        'rally_version': version.group(1) if version else None,
        'format_version': None,
        'generated_at': None,
        'tasks': [{
            'uuid': None, 'title': '', 'env_name': None, 'status': None,
            'created_at': min(started) if started else None,
            'updated_at': None,
            'pass_sla': all(w['pass_sla'] for w in workloads),
            'workloads': workloads,
        }],
    }


def _assign_keys(workloads: list[dict[str, Any]]) -> None:
    """Give each workload the key <scenario>#<n>, n counting equal names."""
    seen: dict[str, int] = {}
    for workload in workloads:
        seen[workload['scenario']] = seen.get(workload['scenario'], 0) + 1
        workload['key'] = f"{workload['scenario']}#{seen[workload['scenario']]}"


def _load(name: str, task: str, label: str = 'report') -> tuple[dict, dict]:
    """Return (source description, task model) for a report name."""
    directory, stem, fmt, file_name = _select(name, label)
    content = _read(directory, file_name)
    parsed = _parse_json(content) if fmt == 'json' else _parse_html(content)
    tasks = parsed['tasks']
    if not tasks:
        raise RallyReportError('REPORT_EMPTY', f'"{file_name}" has no task.')
    if task:
        chosen = [t for t in tasks if (t['uuid'] or '').startswith(task.strip())]
        if len(chosen) != 1:
            raise RallyReportError(
                'TASK_NOT_FOUND' if not chosen else 'TASK_AMBIGUOUS',
                f'task "{task}" matches {len(chosen)} tasks in "{file_name}".',
                tasks=[t['uuid'] for t in tasks])
        selected = chosen[0]
    elif len(tasks) > 1:
        hint = ('pass task with one UUID' if label == 'report'
                else f'use a single-task report as {label}')
        raise RallyReportError(
            'TASK_REQUIRED', f'"{file_name}" has {len(tasks)} tasks; {hint}.',
            tasks=[t['uuid'] for t in tasks])
    else:
        selected = tasks[0]
    _assign_keys(selected['workloads'])
    source = {
        'report': stem, 'file': file_name, 'format': fmt,
        'rally_version': parsed['rally_version'],
        'format_version': parsed['format_version'],
        'generated_at': parsed['generated_at'],
    }
    return source, selected


# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------

def _service(scenario: str) -> str:
    return scenario.split('.', 1)[0]


def _normalize_message(message: str) -> str:
    message = _REQUEST_ID.sub('req-<id>', message)
    return _UUID.sub('<uuid>', message)


def _classify(error_type: str, message: str) -> dict[str, str]:
    """Heuristic: does a failure come from the cloud or from the test side?"""
    code = _HTTP_CODE.search(message)
    status = int(code.group(1)) if code else None
    lowered = message.lower()
    if status is not None and status >= 500:
        return {'side': 'cloud', 'basis': f'HTTP {status}'}
    if error_type in _CLOUD_SIDE_TYPES or 'status error' in lowered \
            or 'timed out' in lowered or 'timeout' in error_type.lower():
        return {'side': 'cloud', 'basis': f'{error_type}: error state or timeout'}
    if error_type in _CLIENT_SIDE_TYPES:
        return {'side': 'task_or_client',
                'basis': f'{error_type} raised in the client or scenario code'}
    if status in (400, 409):
        return {'side': 'task_or_client',
                'basis': f'HTTP {status}: request rejected as invalid or '
                         'ambiguous (task arguments or API microversion)'}
    return {'side': 'unknown',
            'basis': f'{error_type}' + (f', HTTP {status}' if status else '')}


def _trim_traceback(traceback: str, notes: set[str]) -> str:
    lines = traceback.rstrip().splitlines()
    if len(lines) <= TRACEBACK_MAX_LINES:
        return '\n'.join(lines)
    notes.add(f'Tracebacks longer than {TRACEBACK_MAX_LINES} lines keep '
              'their last lines.')
    dropped = len(lines) - TRACEBACK_MAX_LINES
    return '\n'.join([f'... {dropped} earlier lines omitted ...',
                      *lines[-TRACEBACK_MAX_LINES:]])


def _error_groups(workload: dict[str, Any], include_traceback: bool,
                  notes: set[str]) -> list[dict[str, Any]]:
    groups: dict[tuple[str, str], dict[str, Any]] = {}
    for error in workload['errors']:
        key = (error['type'], _normalize_message(error['message']))
        group = groups.get(key)
        if group is None:
            group = {
                'type': error['type'],
                'message': error['message'],
                'count': 0,
                'iterations': [],
                'first_at': error.get('timestamp'),
                'classification': _classify(error['type'], error['message']),
            }
            if include_traceback:
                group['traceback'] = _trim_traceback(error['traceback'], notes)
            groups[key] = group
        group['count'] += 1
        group['iterations'].append(error['iteration'])
    return list(groups.values())


def _row(workload: dict[str, Any]) -> dict[str, Any]:
    runner = workload['runner']
    total = workload['total']
    return {
        'key': workload['key'],
        'description': workload['description'],
        'times': runner.get('times'),
        'concurrency': runner.get('concurrency'),
        'iterations': workload['iterations_total'],
        'failed': workload['iterations_failed'],
        'load_duration': workload['load_duration'],
        'full_duration': workload['full_duration'],
        'median': total['median'],
        'p95': total['p95'],
        'max': total['max'],
        'pass_sla': workload['pass_sla'],
    }


def _performance(workloads: list[dict[str, Any]]) -> dict[str, Any]:
    slowest = sorted(
        ({'workload': w['key'], 'action': a['name'], 'p95': a['p95'],
          'median': a['median'], 'max': a['max'], 'iterations': a['iterations'],
          'count_per_iteration': a['count_per_iteration']}
         for w in workloads for a in w['atomics'] if a['p95'] is not None),
        key=lambda item: item['p95'], reverse=True)
    spread = []
    dominant = []
    concurrency = []
    for w in workloads:
        total = w['total']
        iterations = w['iterations_total'] or 0
        if (iterations >= SPREAD_MIN_ITERATIONS and total['median']
                and total['max'] is not None
                and total['max'] / total['median'] >= SPREAD_RATIO):
            spread.append({'workload': w['key'], 'iterations': iterations,
                           'median': total['median'], 'max': total['max'],
                           'ratio': round(total['max'] / total['median'], 2)})
        timed = [a for a in w['atomics'] if a['avg'] is not None]
        if len(timed) >= 2 and total['avg']:
            top = max(timed, key=lambda a: a['avg'])
            share = top['avg'] / total['avg']
            if share >= DOMINANT_SHARE:
                dominant.append({'workload': w['key'], 'action': top['name'],
                                 'share': round(share, 2),
                                 'action_avg': top['avg'],
                                 'total_avg': total['avg']})
        wanted = w['runner'].get('concurrency')
        if (isinstance(wanted, int) and wanted > 1
                and w['max_parallel'] is not None
                and w['max_parallel'] < min(wanted, iterations or wanted)):
            concurrency.append({'workload': w['key'], 'requested': wanted,
                                'reached': w['max_parallel']})
    spread.sort(key=lambda item: item['ratio'], reverse=True)
    dominant.sort(key=lambda item: item['total_avg'], reverse=True)
    return {
        'slowest_actions_by_p95': slowest,
        'high_spread': spread,
        'dominant_action': dominant,
        'concurrency_not_reached': concurrency,
        'thresholds': {
            'high_spread': f'max/median >= {SPREAD_RATIO} with at least '
                           f'{SPREAD_MIN_ITERATIONS} iterations',
            'dominant_action': f'one atomic action >= {DOMINANT_SHARE:.0%} of '
                               'the average iteration',
            'concurrency_not_reached': 'peak parallel iterations below the '
                                       'runner concurrency (JSON reports only)',
        },
    }


def _pct(new: float | None, old: float | None) -> float | None:
    if new is None or not old:
        return None
    return round((new - old) / old * 100, 1)


def _baseline_diff(current: list[dict[str, Any]], baseline_source: dict,
                   baseline: list[dict[str, Any]]) -> dict[str, Any]:
    old = {w['key']: w for w in baseline}
    new = {w['key']: w for w in current}
    newly_failed, newly_passed, changes, not_compared = [], [], [], []
    for key, w in new.items():
        b = old.get(key)
        if b is None:
            continue
        if b['pass_sla'] and not w['pass_sla']:
            newly_failed.append(key)
        if not b['pass_sla'] and w['pass_sla']:
            newly_passed.append(key)
        if w['iterations_failed'] or b['iterations_failed']:
            # Failed iterations end early, so their durations say nothing
            # about speed.
            not_compared.append(key)
            continue
        change = _pct(w['total']['p95'], b['total']['p95'])
        if change is not None:
            changes.append({'workload': key,
                            'baseline_p95': b['total']['p95'],
                            'current_p95': w['total']['p95'],
                            'p95_change_pct': change,
                            'median_change_pct': _pct(w['total']['median'],
                                                      b['total']['median'])})
    slower = sorted((c for c in changes if c['p95_change_pct'] > 0),
                    key=lambda c: c['p95_change_pct'], reverse=True)
    faster = sorted((c for c in changes if c['p95_change_pct'] < 0),
                    key=lambda c: c['p95_change_pct'])
    return {
        'baseline': baseline_source,
        'matched_workloads': len(set(new) & set(old)),
        'newly_failed': newly_failed,
        'newly_passed': newly_passed,
        'slower_by_p95': slower,
        'faster_by_p95': faster,
        'timing_not_compared': not_compared,
        'only_in_current': sorted(set(new) - set(old)),
        'only_in_baseline': sorted(set(old) - set(new)),
    }


def _summary(task: dict[str, Any]) -> dict[str, Any]:
    workloads = task['workloads']
    services: dict[str, dict[str, int]] = {}
    for w in workloads:
        entry = services.setdefault(_service(w['scenario']), {
            'workloads': 0, 'failed_workloads': 0, 'iterations': 0,
            'failed_iterations': 0})
        entry['workloads'] += 1
        entry['failed_workloads'] += 0 if w['pass_sla'] else 1
        entry['iterations'] += w['iterations_total'] or 0
        entry['failed_iterations'] += w['iterations_failed'] or 0
    return {
        'workloads': len(workloads),
        'passed_sla': sum(1 for w in workloads if w['pass_sla']),
        'failed_sla': sum(1 for w in workloads if not w['pass_sla']),
        'iterations': sum(w['iterations_total'] or 0 for w in workloads),
        'failed_iterations': sum(w['iterations_failed'] or 0 for w in workloads),
        'load_duration_sum': round(sum(w['load_duration'] or 0
                                       for w in workloads), 1),
        'full_duration_sum': round(sum(w['full_duration'] or 0
                                       for w in workloads), 1),
        'by_service': dict(sorted(services.items())),
    }


def _task_info(task: dict[str, Any]) -> dict[str, Any]:
    return {key: task.get(key) for key in (
        'uuid', 'title', 'env_name', 'status', 'created_at', 'updated_at',
        'pass_sla')}


def _filter(workloads: list[dict[str, Any]], service: str,
            status: str) -> list[dict[str, Any]]:
    service = service.strip().lower()
    result = []
    for w in workloads:
        if service and not w['scenario'].lower().startswith(service):
            continue
        if status == 'failed' and w['pass_sla'] and not w['iterations_failed']:
            continue
        if status == 'passed' and (not w['pass_sla'] or w['iterations_failed']):
            continue
        result.append(w)
    return result


def _find_workload(workloads: list[dict[str, Any]],
                   wanted: str) -> dict[str, Any]:
    wanted = wanted.strip()
    exact = [w for w in workloads if w['key'] == wanted]
    if not exact:
        lowered = wanted.lower()
        exact = [w for w in workloads
                 if (w['uuid'] and len(wanted) >= 8
                     and w['uuid'].lower().startswith(lowered))
                 or w['scenario'] == wanted]
    if len(exact) == 1:
        return exact[0]
    if exact:
        pool = exact
        code, text = 'WORKLOAD_AMBIGUOUS', f'"{wanted}" matches several workloads.'
    else:
        names = [w['key'] for w in workloads]
        close = set(difflib.get_close_matches(wanted, names, n=CANDIDATE_LIMIT,
                                              cutoff=0.5))
        pool = [w for w in workloads
                if w['key'] in close or wanted.lower() in w['key'].lower()]
        code, text = 'WORKLOAD_NOT_FOUND', f'No workload "{wanted}" in the report.'
    raise RallyReportError(
        code, text + ' Pass one key from candidates.',
        candidates=[{'key': w['key'], 'uuid': w['uuid'],
                     'description': w['description']}
                    for w in pool[:CANDIDATE_LIMIT]])


def _failures(workloads: list[dict[str, Any]], include_traceback: bool,
              notes: set[str]) -> list[dict[str, Any]]:
    result = []
    for w in workloads:
        if w['pass_sla'] and not w['iterations_failed']:
            continue
        result.append({
            'key': w['key'],
            'uuid': w['uuid'],
            'description': w['description'],
            'sla_failed': not w['pass_sla'],
            'sla': w['sla'],
            'iterations': w['iterations_total'],
            'failed_iterations': w['iterations_failed'],
            'args': w['args'],
            'runner': {k: v for k, v in w['runner'].items() if k != 'config'},
            'contexts': w['contexts'],
            'error_groups': _error_groups(w, include_traceback, notes),
        })
    return result


def _context_errors(workloads: list[dict[str, Any]]) -> list[dict[str, Any]] | None:
    if any(w['context_results'] is None for w in workloads):
        return None
    return [{'workload': w['key'], **ctx}
            for w in workloads for ctx in w['context_results'] if ctx['error']]


def analyze_report(report: str, task: str = '', workload: str = '',
                   service: str = '', status: str = 'all', baseline: str = '',
                   include_traceback: bool = True) -> dict[str, Any]:
    """Analyze one Rally task report; see the get_rally_report_analysis tool."""
    status = (status or 'all').strip().lower()
    if status not in ('all', 'failed', 'passed'):
        raise RallyReportError('INVALID_STATUS',
                               'status must be all, failed or passed.')
    source, selected = _load(report, task)
    notes: set[str] = set()
    workloads = selected['workloads']
    if workload:
        return _detail(source, selected, _find_workload(workloads, workload),
                       include_traceback, notes)
    shown = _filter(workloads, service, status)
    result: dict[str, Any] = {
        'success': True,
        'kind': 'report',
        'source': source,
        'task': _task_info(selected),
        'summary': _summary(selected),
        'filters': {'service': service or None, 'status': status},
        'failures': _failures(shown, include_traceback, notes),
        'context_errors': _context_errors(shown),
        'workloads': [_row(w) for w in shown],
        'performance': _performance(shown),
        'limits': [
            ('A report cannot show resources a run left behind: Rally logs '
            'cleanup failures as warnings that do not reach the report.'),
            ('The cloud / task_or_client / unknown side of a failure is a '
            'heuristic from the exception type and HTTP code, not a '
            'diagnosis.'),
        ],
    }
    if source['format'] == 'html':
        result['limits'].append(
            'Read from the HTML report: workload UUIDs (unless in the task '
            'config), context errors, per-iteration data and reached '
            'concurrency are not available.')
    if baseline:
        base_source, base_task = _load(baseline, '', 'baseline')
        result['baseline_diff'] = _baseline_diff(workloads, base_source,
                                                 base_task['workloads'])
    result['notes'] = sorted(notes)
    return result


def _detail(source: dict[str, Any], task: dict[str, Any], w: dict[str, Any],
            include_traceback: bool, notes: set[str]) -> dict[str, Any]:
    iterations = w['iteration_data']
    truncated = None
    if iterations is not None:
        iterations = [{k: v for k, v in item.items() if k != 'timestamp'}
                      for item in iterations]
        if len(iterations) > DETAIL_MAX_ITERATIONS:
            truncated = {'section': 'iterations', 'total': len(iterations),
                         'shown': DETAIL_MAX_ITERATIONS,
                         'how': 'only the first iterations are listed'}
            iterations = iterations[:DETAIL_MAX_ITERATIONS]
    errors = [{k: v for k, v in e.items() if k != 'traceback'}
              for e in w['errors']]
    result = {
        'success': True,
        'kind': 'workload',
        'source': source,
        'task': _task_info(task),
        'workload': {
            'key': w['key'], 'uuid': w['uuid'], 'scenario': w['scenario'],
            'subtask': w['subtask'], 'description': w['description'],
            'args': w['args'], 'runner': w['runner'], 'contexts': w['contexts'],
            'sla': w['sla'], 'pass_sla': w['pass_sla'],
            'iterations': w['iterations_total'],
            'failed_iterations': w['iterations_failed'],
            'load_duration': w['load_duration'],
            'full_duration': w['full_duration'],
            'started_at': w['started_at'],
            'max_parallel': w['max_parallel'],
        },
        'durations': {'total': w['total'], 'atomics': w['atomics']},
        'error_groups': _error_groups(w, include_traceback, notes),
        'errors': errors,
        'context_results': w['context_results'],
        'iteration_data': iterations,
        'truncated': [truncated] if truncated else [],
    }
    if source['format'] == 'html':
        result['limits'] = [
            ('Read from the HTML report: context results and per-iteration '
            'data are not available.')]
    result['notes'] = sorted(notes)
    return result


# ---------------------------------------------------------------------------
# Masking
# ---------------------------------------------------------------------------

def mask_secrets(value: Any) -> tuple[Any, int]:
    """Replace credential-like values in strings and secret-named keys.

    Returns the masked copy and the number of values replaced.
    """
    count = 0

    def walk(item: Any, key: str = '') -> Any:
        nonlocal count
        if isinstance(item, dict):
            return {k: walk(v, str(k)) for k, v in item.items()}
        if isinstance(item, list):
            return [walk(v) for v in item]
        if isinstance(item, str):
            if key and _SECRET_KEY.search(key) and item and item != MASK:
                count += 1
                return MASK
            def replace(match: re.Match) -> str:
                nonlocal count
                if match.group(2) == MASK:  # masked by an earlier pattern
                    return match.group(0)
                count += 1
                return f'{match.group(1)}{MASK}{match.group(3)}'

            text = item
            for pattern in _SECRET_PATTERNS:
                text = pattern.sub(replace, text)
            return text
        return item

    return walk(value), count


# ---------------------------------------------------------------------------
# Output size
# ---------------------------------------------------------------------------

def fit(result: dict[str, Any], render) -> str:
    """Render result, shrinking it step by step to MAX_OUTPUT_CHARS.

    Each step is recorded in result['truncated'] so that a shortened output
    never reads as complete.
    """
    truncated = result.setdefault('truncated', [])
    text = render(result)
    if len(text) <= MAX_OUTPUT_CHARS:
        return text
    if result.get('kind') == 'report':
        rows = result['workloads']
        kept = [r for r in rows if not r['pass_sla'] or r['failed']]
        if len(kept) < len(rows):
            truncated.append({
                'section': 'workloads', 'total': len(rows), 'shown': len(kept),
                'how': 'only failed workloads are listed; filter with service '
                       'or status, or open one with workload'})
            result['workloads'] = kept
            text = render(result)
        perf = result['performance']
        for name in ('slowest_actions_by_p95', 'high_spread', 'dominant_action'):
            if len(text) > MAX_OUTPUT_CHARS and len(perf[name]) > TOP_N // 2:
                truncated.append({'section': f'performance.{name}',
                                  'total': len(perf[name]), 'shown': TOP_N // 2})
                perf[name] = perf[name][:TOP_N // 2]
                text = render(result)
    if len(text) > MAX_OUTPUT_CHARS:
        groups = [g for f in result.get('failures', []) for g in f['error_groups']]
        groups += result.get('error_groups', [])
        dropped = 0
        for group in groups:
            if 'traceback' in group and len(text) > MAX_OUTPUT_CHARS:
                group['traceback'] = '(omitted to fit the output limit)'
                dropped += 1
                text = render(result)
        if dropped:
            truncated.append({
                'section': 'tracebacks', 'total': len(groups), 'shown':
                len(groups) - dropped,
                'how': 'open a workload with workload= for its tracebacks'})
            text = render(result)
    if len(text) > MAX_OUTPUT_CHARS:
        text = text[:MAX_OUTPUT_CHARS] + (
            f'\n\n[Output cut at {MAX_OUTPUT_CHARS} characters. Narrow it with '
            'service, status or workload.]\n')
    return text


# ---------------------------------------------------------------------------
# Markdown
# ---------------------------------------------------------------------------

def _fmt(value: Any, digits: int = 3) -> str:
    if value is None:
        return 'n/a'
    if isinstance(value, bool):
        return 'yes' if value else 'no'
    if isinstance(value, float):
        return f'{value:.{digits}f}'.rstrip('0').rstrip('.') or '0'
    return str(value)


def _cell(value: Any) -> str:
    return _fmt(value).replace('|', '\\|').replace('\n', ' ')


def _table(headers: list[str], rows: list[list[Any]]) -> list[str]:
    lines = ['| ' + ' | '.join(headers) + ' |',
             '|' + '|'.join('---' for _ in headers) + '|']
    lines += ['| ' + ' | '.join(_cell(v) for v in row) + ' |' for row in rows]
    return lines


def _code(text: str) -> list[str]:
    fence = '````' if '```' in text else '```'
    return [fence, text, fence]


def _source_lines(result: dict[str, Any]) -> list[str]:
    source, task = result['source'], result['task']
    lines = [
        (f"- Report: `{source['report']}` (read from `{source['file']}`, "
        f"{source['format'].upper()})"),
        f"- Rally version: {_fmt(source['rally_version'])}"
        + (f", report format {source['format_version']}"
           if source['format_version'] else ''),
    ]
    if task['uuid']:
        lines.append(f"- Task: `{task['uuid']}`"
                     + (f" ({task['title']})" if task['title'] else ''))
    if task['env_name']:
        lines.append(f"- Environment: {task['env_name']}")
    if task['created_at']:
        lines.append(f"- Started: {task['created_at']}"
                     + (f", finished: {task['updated_at']}"
                        if task['updated_at'] else ''))
    return lines


def _error_group_lines(groups: list[dict[str, Any]]) -> list[str]:
    lines: list[str] = []
    for group in groups:
        cls = group['classification']
        iterations = ', '.join(str(i) for i in group['iterations'][:20])
        if len(group['iterations']) > 20:
            iterations += ', ...'
        lines += [
            (f"- **{group['type']}** x{group['count']} "
            f"(iterations {iterations})"),
            f"  - Message: {group['message']}",
            f"  - Likely side (heuristic): `{cls['side']}`, {cls['basis']}",
        ]
        if group.get('traceback'):
            lines += ['', '  Traceback:', '']
            lines += ['  ' + line for line in _code(group['traceback'])]
        lines.append('')
    return lines


def _shortened_lines(result: dict[str, Any]) -> list[str]:
    """List what was left out, at the top so that a final cut keeps it."""
    items = result.get('truncated') or []
    if not items:
        return []
    lines = ['', '**Output shortened; not everything is shown:**', '']
    for item in items:
        lines.append(f"- {item['section']}: {item.get('shown')} of "
                     f"{item.get('total')} shown"
                     + (f"; {item['how']}" if item.get('how') else ''))
    return lines


def render_markdown(result: dict[str, Any]) -> str:
    """Render an analysis result as a Markdown report."""
    if result.get('kind') == 'workload':
        return _render_workload(result)
    s = result['summary']
    lines = ['# Rally task report analysis', '']
    lines += _source_lines(result)
    lines += _shortened_lines(result)
    filters = result['filters']
    if filters['service'] or filters['status'] != 'all':
        lines.append(f"- Filters: service={_fmt(filters['service'])}, "
                     f"status={filters['status']} (summary covers the whole "
                     'task)')
    lines += ['', '## Summary', '',
              (f"- Workloads: {s['workloads']} ({s['passed_sla']} passed SLA, "
              f"{s['failed_sla']} failed)"),
              (f"- Iterations: {s['iterations']} ({s['failed_iterations']} "
              'failed)'),
              (f"- Sum of load durations: {s['load_duration_sum']} s; sum of "
              f"full durations: {s['full_duration_sum']} s"), '']
    lines += _table(
        ['Service', 'Workloads', 'Failed workloads', 'Iterations',
         'Failed iterations'],
        [[name, v['workloads'], v['failed_workloads'], v['iterations'],
          v['failed_iterations']] for name, v in s['by_service'].items()])

    lines += ['', '## Failures', '']
    if not result['failures']:
        lines.append('No failed iterations in the shown workloads.')
    for failure in result['failures']:
        state = 'SLA failed' if failure['sla_failed'] else 'SLA passed'
        lines += [f"### `{failure['key']}`", '',
                  f"- {failure['description'] or '(no description)'}",
                  (f"- {state}; {failure['failed_iterations']} of "
                  f"{failure['iterations']} iterations failed"),
                  f"- Workload UUID: {_fmt(failure['uuid'])}",
                  f"- Runner: {json.dumps(failure['runner'], ensure_ascii=False)}",
                  f"- Arguments: `{json.dumps(failure['args'], ensure_ascii=False)}`",
                  f"- Contexts: `{json.dumps(failure['contexts'], ensure_ascii=False)}`"]
        for sla in failure['sla']:
            lines.append(f"- SLA {sla.get('criterion')}: {sla.get('detail')}")
        lines.append('')
        lines += _error_group_lines(failure['error_groups'])

    lines += ['## Context setup and cleanup errors', '']
    ctx = result['context_errors']
    if ctx is None:
        lines.append('Not available in an HTML report.')
    elif not ctx:
        lines.append('None recorded.')
    else:
        lines += _table(['Workload', 'Context', 'Phase', 'Error'],
                        [[c['workload'], c['context'], c['phase'], c['error']]
                         for c in ctx])

    lines += ['', '## Workloads', '',
              ('Durations in seconds; Median, 95%ile and Max are of the whole '
              'iteration.'), '']
    lines += _table(
        ['Workload', 'Description', 'Times x conc.', 'Failed', 'Load', 'Full',
         'Median', '95%ile', 'Max', 'SLA'],
        [[r['key'], r['description'], (f"{_fmt(r['times'])} x "
          f"{_fmt(r['concurrency'])}"), r['failed'], r['load_duration'],
          r['full_duration'], r['median'], r['p95'], r['max'],
          'pass' if r['pass_sla'] else 'FAIL'] for r in result['workloads']])

    perf = result['performance']
    lines += ['', '## Performance', '',
              f"### Slowest atomic actions by 95%ile (top {TOP_N})", '']
    lines += _table(['Workload', 'Action', 'Median', '95%ile', 'Max',
                     'Iterations'],
                    [[p['workload'], p['action'], p['median'], p['p95'],
                      p['max'], p['iterations']]
                     for p in perf['slowest_actions_by_p95'][:TOP_N]])
    sections = (
        ('high_spread', 'High spread', ['Workload', 'Iterations', 'Median',
                                        'Max', 'Max/median'],
         lambda p: [p['workload'], p['iterations'], p['median'], p['max'],
                    p['ratio']]),
        ('dominant_action', 'One action dominates the iteration',
         ['Workload', 'Action', 'Share', 'Action avg', 'Iteration avg'],
         lambda p: [p['workload'], p['action'], f"{p['share']:.0%}",
                    p['action_avg'], p['total_avg']]),
        ('concurrency_not_reached', 'Requested concurrency not reached',
         ['Workload', 'Requested', 'Reached'],
         lambda p: [p['workload'], p['requested'], p['reached']]),
    )
    for name, title, headers, row in sections:
        items = perf[name]
        lines += ['', f'### {title}', '',
                  f"Rule: {perf['thresholds'][name]}.", '']
        if items:
            lines += _table(headers, [row(p) for p in items[:TOP_N]])
            if len(items) > TOP_N:
                lines.append(f'\n{len(items) - TOP_N} more not listed.')
        elif name == 'concurrency_not_reached' and result['source']['format'] == 'html':
            lines.append('Not available in an HTML report.')
        else:
            lines.append('None.')

    diff = result.get('baseline_diff')
    if diff:
        b = diff['baseline']
        lines += ['', '## Comparison with the baseline', '',
                  f"- Baseline: `{b['report']}` (`{b['file']}`)",
                  f"- Matched workloads: {diff['matched_workloads']}",
                  f"- Newly failed: {', '.join(diff['newly_failed']) or 'none'}",
                  f"- Newly passed: {', '.join(diff['newly_passed']) or 'none'}",
                  ('- Durations not compared (failed iterations on either side): '
                  f"{', '.join(diff['timing_not_compared']) or 'none'}"),
                  (f"- Only in this report: "
                  f"{', '.join(diff['only_in_current']) or 'none'}"),
                  (f"- Only in the baseline: "
                  f"{', '.join(diff['only_in_baseline']) or 'none'}")]
        for key, title in (('slower_by_p95', 'Slower'), ('faster_by_p95', 'Faster')):
            lines += ['', f'### {title} by 95%ile (top {TOP_N})', '']
            items = diff[key][:TOP_N]
            lines += (_table(['Workload', 'Baseline 95%ile', '95%ile',
                              '95%ile change', 'Median change'],
                             [[c['workload'], c['baseline_p95'], c['current_p95'],
                               f"{c['p95_change_pct']:+}%",
                               (f"{c['median_change_pct']:+}%"
                                if c['median_change_pct'] is not None
                                else 'n/a')]
                              for c in items]) if items else ['None.'])

    lines += ['', '## Limits', '']
    lines += [f'- {item}' for item in result['limits'] + result['notes']]
    if result.get('masked'):
        lines.append(f"- {result['masked']} credential-like values were "
                     f"replaced with `{MASK}`.")
    return '\n'.join(lines) + '\n'


def _render_workload(result: dict[str, Any]) -> str:
    w = result['workload']
    lines = [f"# Rally workload `{w['key']}`", '']
    lines += _source_lines(result)
    lines += _shortened_lines(result)
    lines += ['', '## Workload', '',
              f"- Scenario: `{w['scenario']}`",
              f"- Description: {w['description'] or '(none)'}",
              f"- Subtask: {w['subtask'] or '(none)'}",
              f"- Workload UUID: {_fmt(w['uuid'])}",
              f"- Started: {_fmt(w['started_at'])}",
              (f"- Iterations: {w['iterations']} ({w['failed_iterations']} "
              'failed)'),
              (f"- Load duration: {_fmt(w['load_duration'])} s; full duration: "
              f"{_fmt(w['full_duration'])} s"),
              (f"- Runner: `{json.dumps(w['runner']['config'], ensure_ascii=False)}`"
              f" ({w['runner']['type']}); peak parallel iterations: "
              f"{_fmt(w['max_parallel'])}"),
              f"- SLA passed: {_fmt(w['pass_sla'])}"]
    for sla in w['sla']:
        lines.append(f"  - {sla.get('criterion')}: {sla.get('detail')}")
    lines += ['', '### Arguments', '']
    lines += _code(json.dumps(w['args'], indent=2, ensure_ascii=False))
    lines += ['', '### Contexts', '']
    lines += _code(json.dumps(w['contexts'], indent=2, ensure_ascii=False))
    d = result['durations']
    lines += ['', '## Durations', '', ('Seconds; an action marked (xN) runs N '
              'times per iteration and its values are per-iteration sums.'), '']
    lines += _table(['Action', 'Min', 'Median', '90%ile', '95%ile', 'Max', 'Avg',
                     'Success', 'Count'],
                    [[a['name'], a['min'], a['median'], a['p90'], a['p95'],
                      a['max'], a['avg'], a['success'], a['iterations']]
                     for a in [*d['atomics'], d['total']]])
    lines += ['', '## Errors', '']
    if result['error_groups']:
        lines += _error_group_lines(result['error_groups'])
        lines += _table(['Iteration', 'Time', 'Type', 'Message'],
                        [[e['iteration'], e['timestamp'], e['type'], e['message']]
                         for e in result['errors']])
    else:
        lines.append('No failed iterations.')
    lines += ['', '## Context setup and cleanup', '']
    if result['context_results'] is None:
        lines.append('Not available in an HTML report.')
    else:
        lines += _table(['Context', 'Phase', 'Duration', 'Error'],
                        [[c['context'], c['phase'], c['duration'],
                          c['error'] or ''] for c in result['context_results']])
    lines += ['', '## Iterations', '']
    if result['iteration_data'] is None:
        lines.append('Not available in an HTML report.')
    else:
        names = sorted({n for i in result['iteration_data'] for n in i['atomics']})
        lines += _table(['#', 'Started', 'Duration', 'Idle', 'Error', *names],
                        [[i['iteration'], i['started_at'], i['duration'],
                          i['idle_duration'], i['error'] or '',
                          *[i['atomics'].get(n) for n in names]]
                         for i in result['iteration_data']])
    extra = result.get('limits', []) + result['notes']
    if result.get('masked'):
        extra.append(f"{result['masked']} credential-like values were replaced "
                     f"with `{MASK}`.")
    if extra:
        lines += ['', '## Limits', '']
        lines += [line if line.startswith('- ') else f'- {line}' for line in extra]
    return '\n'.join(lines) + '\n'
