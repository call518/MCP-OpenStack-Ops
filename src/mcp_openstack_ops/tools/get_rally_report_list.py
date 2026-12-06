"""Tool implementation for get_rally_report_list."""

import json

from anyio import to_thread

from ..mcp_main import logger, rally_report_tool
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key
from ..services.rally_reports import RallyReportError, list_reports


@rally_report_tool
async def get_rally_report_list(limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                            include_total_count: bool = False) -> str:
    """
    List the Rally task reports the server can analyze, newest first.

    Exists only when the server sets RALLY_REPORT_DIR. Reads the files
    directly in that directory, written by `rally task report` as HTML and by
    `rally task report --json` as JSON. The two files of one report share a
    name and are listed once; formats shows which exist and analyzed_format
    which one get_rally_report_analysis reads (JSON when present, else HTML).
    Subdirectories, hidden files, symbolic links and files that are not Rally
    reports are skipped and counted.

    Pass a returned name as report to get_rally_report_analysis; it accepts no paths
    or URLs.

    Args:
        limit: Most reports to return (default 50, at most the server's
            LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            reports

    Returns:
        JSON with reports (name, formats with file, bytes, modified_at and
        rally_version, analyzed_format, modified_at), skipped counts and the
        page fields count, limit, has_next and next_marker, or success=false
        with error and message.
    """
    page = Page(limit, marker, include_total_count)
    try:
        result = paginate_key(await to_thread.run_sync(list_reports), 'reports',
                              page)
    except RallyReportError as exc:
        result = exc.as_dict()
    except Exception as exc:
        logger.error(f"get_rally_report_list failed: {exc}")
        result = {'success': False, 'error': 'RALLY_REPORT_LIST_FAILED',
                  'message': f'Listing Rally reports failed: {exc}'}
    return json.dumps(result, indent=2, ensure_ascii=False)
