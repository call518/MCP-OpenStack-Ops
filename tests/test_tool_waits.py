"""Tools wait for OpenStack without blocking the event loop."""

import ast
import importlib
import pkgutil
from pathlib import Path
from unittest.mock import Mock

import anyio
import pytest

import mcp_openstack_ops.mcp_main  # noqa: F401  Register tools first.
from mcp_openstack_ops import tools


def _blocking_sleeps(path):
    """Return the lines where an async function calls time.sleep."""
    tree = ast.parse(path.read_text())
    lines = []
    for func in ast.walk(tree):
        if not isinstance(func, ast.AsyncFunctionDef):
            continue
        for node in ast.walk(func):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == 'sleep'
                    and isinstance(node.func.value, ast.Name)
                    and node.func.value.id == 'time'):
                lines.append(node.lineno)
    return lines


def test_no_tool_blocks_the_event_loop_with_time_sleep():
    found = {}
    for info in pkgutil.iter_modules(tools.__path__):
        path = Path(tools.__path__[0]) / f'{info.name}.py'
        lines = _blocking_sleeps(path)
        if lines:
            found[info.name] = lines
    assert found == {}


@pytest.mark.asyncio
async def test_keypair_wait_lets_other_requests_run(monkeypatch):
    module = importlib.import_module('mcp_openstack_ops.tools.set_keypair')
    monkeypatch.setattr(module, '_set_keypair', Mock(return_value={'success': True}))
    monkeypatch.setattr(module, '_get_resource_status_by_name',
                        Mock(return_value='Available'))
    monkeypatch.setattr('time.sleep', Mock(side_effect=AssertionError('blocking')))
    real_sleep = anyio.sleep
    waits = []

    async def short_wait(seconds):
        waits.append(seconds)
        await real_sleep(0.05)

    monkeypatch.setattr(module.anyio, 'sleep', short_wait)
    ticks = []

    async def other_request():
        while True:
            ticks.append(1)
            await real_sleep(0.005)

    handler = getattr(module.set_keypair, 'fn', module.set_keypair)
    async with anyio.create_task_group() as group:
        group.start_soon(other_request)
        await handler(action='create', keypair_names='key')
        group.cancel_scope.cancel()

    assert waits == [2]
    assert len(ticks) > 1
