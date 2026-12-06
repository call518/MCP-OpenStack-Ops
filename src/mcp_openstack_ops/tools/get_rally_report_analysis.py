"""Tool implementation for get_rally_report_analysis."""

import json
from functools import partial

from anyio import to_thread

from ..mcp_main import logger, rally_report_tool
from ..services.rally_reports import (
    RallyReportError,
    analyze_report,
    fit,
    mask_secrets,
    render_markdown,
)


def _analyze(report: str, task: str, workload: str, service: str, status: str,
             baseline: str, include_traceback: bool, output: str) -> str:
    result = analyze_report(report, task=task, workload=workload,
                            service=service, status=status, baseline=baseline,
                            include_traceback=include_traceback)
    result, masked = mask_secrets(result)
    result['masked'] = masked
    if output == 'json':
        return fit(result, lambda r: json.dumps(r, indent=2, ensure_ascii=False))
    return fit(result, render_markdown)


@rally_report_tool
async def get_rally_report_analysis(
    report: str,
    workload: str = "",
    service: str = "",
    status: str = "all",
    baseline: str = "",
    task: str = "",
    include_traceback: bool = True,
    format: str = "markdown",
) -> str:
    """
    Analyze one Rally task report from the server's report directory.

    Exists only when the server sets RALLY_REPORT_DIR. Reads files only; it
    calls no OpenStack API and does not run Rally. Reads the report's JSON
    file (`rally task report --json`) when there is one, else its HTML file
    (`rally task report`); the HTML page lacks workload UUIDs, context errors
    and per-iteration data.

    Without workload it returns the whole analysis: source and task, totals
    per service, every failed workload with its arguments, SLA and errors
    grouped by type and message (with a heuristic cloud or task/client side
    and one traceback per group), context setup and cleanup errors, one row
    per workload with its key, slowest atomic actions, high spread, a
    dominant atomic action and unreached concurrency. With workload it
    returns that workload in full: configuration, every atomic action,
    errors, context results and up to 200 iterations.

    Credential-like values (URL passwords, tokens, password= values) are
    replaced with *** and counted; hosts, paths and IDs are kept. Output over
    80,000 characters is shortened step by step and every cut is listed.

    Args:
        report: Report name from get_rally_report_list. A name ending in .json or
            .html reads that file. Paths and URLs are refused.
        workload: Workload key from a previous analysis, such as
            NovaServers.boot_and_delete_server#1 (the number tells apart
            workloads of the same scenario), or the start of a workload UUID
            (JSON reports). Empty returns the whole analysis.
        service: Only workloads whose scenario starts with this, such as
            NovaServers or Cinder. The summary still covers the whole task.
        status: all, failed (SLA failed or any iteration failed) or passed.
        baseline: Another report name from get_rally_report_list to compare with:
            newly failed and passed workloads and 95%ile changes, matched by
            workload key. Ignored with workload.
        task: Task UUID or its start, needed only when the report file holds
            several tasks.
        include_traceback: Include one traceback per error group.
        format: markdown (default) for a readable report, or json.

    Returns:
        The analysis as Markdown or JSON, or a JSON object with success=false,
        error and message (and candidates when a name or key does not match).
    """
    output = (format or 'markdown').strip().lower()
    try:
        if output not in ('markdown', 'json'):
            raise RallyReportError('INVALID_FORMAT',
                                   'format must be markdown or json.')
        return await to_thread.run_sync(partial(
            _analyze, report, task, workload, service, status, baseline,
            include_traceback, output))
    except RallyReportError as exc:
        return json.dumps(exc.as_dict(), indent=2, ensure_ascii=False)
    except Exception as exc:
        logger.error(f"get_rally_report_analysis failed: {exc}")
        return json.dumps({
            'success': False, 'error': 'RALLY_REPORT_ANALYSIS_FAILED',
            'message': f'Analyzing the Rally report failed: {exc}'},
            indent=2, ensure_ascii=False)
