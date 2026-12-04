"""One page of a list tool's results, with the standard page fields.

Every list tool takes ``limit`` (default 50, capped by LIST_MAX_LIMIT),
``marker`` (the previous page's ``next_marker``) and ``include_total_count``,
and reports ``count`` (items in this page), ``limit``, ``has_next`` and
``next_marker``; ``total_count`` only when ``include_total_count`` is true.

A marker is opaque to callers. Two kinds of tools produce it:

- API-paged tools (``Page.fetch``) pass ``limit + 1`` and the marker, the
  last item's ID, to an openstacksdk list call, so a page costs one small API
  request. Whether a collection pages is decided by the SDK call, not by
  per-service rules here: when the server ignores the marker (the marked item
  comes back) or the paged request fails (an HTTP error, or the SDK aborting
  an endless pagination loop when the server ignores limit), that call lists
  everything without paging parameters and pages in memory, which is correct
  but slower. A failure that is not about paging fails that listing too and
  is reported.
- Memory-paged tools (``Page.slice``) list everything, because no single SDK
  list call returns what the tool shows (it filters by substring, sorts or
  merges listings) or the call is not made through the SDK, and use a
  position as the marker.

Client-side filters applied after an API page can leave a page with fewer
than ``limit`` items, even none; ``has_next`` stays correct.
"""

import base64
import json
from collections.abc import Callable, Iterable, Sequence
from itertools import islice
from typing import Any

from .settings import list_max_limit

DEFAULT_PAGE_LIMIT = 50
PAGE_FIELD_NAMES = ('count', 'limit', 'has_next', 'next_marker', 'total_count')


def page_limit(limit: int) -> int:
    """Return ``limit`` clamped to 1..LIST_MAX_LIMIT.

    Raises ValueError naming LIST_MAX_LIMIT when the setting is invalid, so
    tools call it before any handler that hides error details.
    """
    return max(1, min(int(limit), list_max_limit()))


def _resource_id(item: Any) -> Any:
    return item.get('id') if isinstance(item, dict) else getattr(item, 'id', None)


def _encode_marker(after: str, first: str) -> str:
    raw = json.dumps([after, first], separators=(',', ':')).encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip('=')


def _decode_marker(marker: str) -> tuple[str, str]:
    try:
        padded = marker + '=' * (-len(marker) % 4)
        after, first = json.loads(base64.urlsafe_b64decode(padded))
        return str(after), str(first)
    except (ValueError, TypeError) as exc:
        raise ValueError(
            f'Invalid marker {marker!r}: pass next_marker from the previous '
            'page of the same tool') from exc


class Page:
    """The page a list tool call asks for, and the page it produced."""

    def __init__(self, limit: int = DEFAULT_PAGE_LIMIT, marker: str | None = None,
                 include_total_count: bool = False) -> None:
        self.limit = page_limit(limit)
        self.marker = str(marker) if marker not in (None, '') else None
        self.include_total_count = bool(include_total_count)
        self.has_next = False
        self.next_marker: str | None = None
        self.total_count: int | None = None
        self.marker_ignored = False
        self.fetched = False

    def position(self) -> int:
        """The position a memory or offset-paged marker stands for."""
        if self.marker is None:
            return 0
        if not self.marker.isdigit():
            raise ValueError(
                f'Invalid marker {self.marker!r}: pass next_marker from the '
                'previous page of the same tool')
        return int(self.marker)

    def record_window(self, start: int, returned: int, total: int) -> None:
        """Record a page read at ``start`` from an API that pages by offset."""
        self.has_next = start + returned < total
        self.next_marker = str(start + returned) if self.has_next else None
        if self.include_total_count:
            self.total_count = total

    def slice(self, items: Sequence[Any]) -> list[Any]:
        """Return this page of a fully listed result (memory paging)."""
        start = self.position()
        page = list(items[start:start + self.limit])
        self.record_window(start, len(page), len(items))
        return page

    def fetch(self, list_call: Callable[..., Iterable[Any]],
              key: Callable[[Any], Any] = _resource_id,
              keep: Callable[[Any], bool] | None = None) -> list[Any]:
        """Return this page from an API that pages with limit and marker.

        ``list_call(**kwargs)`` must accept ``limit`` and ``marker`` and pass
        them to the API, for example ``lambda **kw: conn.volume.volumes(**kw)``.
        Only ``limit + 1`` items are read; the extra one shows whether another
        page exists. A full listing is read only for ``include_total_count``,
        or when the server ignores the marker or rejects the paging
        parameters.

        next_marker encodes the last item's ID, sent to the API as marker,
        and the ID of the collection's first item. A server that ignores the
        marker answers from the start of the collection, so a response that
        starts with that first item (or holds the marked item) shows the
        marker was ignored, on any page.

        ``keep`` is the filter the caller applies to the returned items; with
        it, total_count counts only the items the tool shows.
        """
        from openstack import exceptions as sdk_exceptions

        self.fetched = True
        after = first = None
        if self.marker is not None:
            after, first = _decode_marker(self.marker)
        query: dict[str, Any] = {'limit': self.limit + 1}
        if after is not None:
            query['marker'] = after
        items: list[Any] | None
        try:
            items = list(islice(list_call(**query), self.limit + 1))
        except sdk_exceptions.SDKException:
            # The server rejected limit or marker (HTTP 400, or 500 on some
            # Octavia lists), the SDK aborted an endless loop because the
            # server ignored limit, or the marker item is gone. The listing
            # without paging parameters below decides: an error unrelated
            # to paging fails it again and propagates.
            items = None
        full: list[Any] | None = None
        ignored = after is not None and items is not None and items and (
            str(key(items[0])) == first
            or any(str(key(item)) == after for item in items))
        if items is None or ignored:
            # The server rejected the paging parameters, or returned the
            # marked item again and so ignored the marker: page in memory.
            self.marker_ignored = True
            full = list(list_call())
            start = 0
            if after is not None:
                ids = [str(key(item)) for item in full]
                if after not in ids:
                    raise ValueError(
                        f'marker item {after!r} not found; it may have been '
                        'deleted. Read again without marker')
                start = ids.index(after) + 1
            items = full[start:start + self.limit + 1]
        self.has_next = len(items) > self.limit
        items = items[:self.limit]
        if self.has_next and items:
            collection_first = first if first is not None else str(key(items[0]))
            self.next_marker = _encode_marker(str(key(items[-1])), collection_first)
        else:
            self.next_marker = None
        if self.include_total_count:
            everything = full if full is not None else list_call()
            self.total_count = sum(1 for item in everything if keep is None or keep(item))
        return items

    def fields(self, count: int) -> dict[str, Any]:
        """Standard page fields for a page that returned ``count`` items."""
        result: dict[str, Any] = {
            'count': count, 'limit': self.limit,
            'has_next': self.has_next, 'next_marker': self.next_marker,
        }
        if self.include_total_count:
            result['total_count'] = self.total_count
        return result


def list_page(page: 'Page | None', list_call: Callable[..., Iterable[Any]],
              keep: Callable[[Any], bool] | None = None) -> list[Any]:
    """One API page when ``page`` is given, else the whole listing.

    Services call it for their main listing, so internal callers that pass
    no page keep reading everything. ``keep`` is the service's own filter,
    so that total_count counts what the tool shows.
    """
    return page.fetch(list_call, keep=keep) if page is not None else list(list_call())


def page_fields_of(result: dict[str, Any]) -> dict[str, Any]:
    """The page fields a service result carries (total_count only on request)."""
    return {name: result[name] for name in PAGE_FIELD_NAMES if name in result}


def paginate_key(container: dict[str, Any], key: str, page: Page,
                 drop: Sequence[str] = ()) -> dict[str, Any]:
    """Page ``container[key]`` and add the page fields.

    A list the service already read as one API page (``page.fetch``) is kept
    as it is; any other list is paged in memory. ``drop`` names the tool's
    former count fields, which the standard fields replace. A container
    without a list at ``key`` (a failed or single-item query) is returned
    unchanged.
    """
    items = container.get(key)
    if not isinstance(items, list):
        return container
    for name in drop:
        container.pop(name, None)
    if not page.fetched:
        container[key] = page.slice(items)
    container.update(page.fields(len(container[key])))
    return container


def paginate_keys(container: dict[str, Any], keys: Sequence[str], page: Page,
                  drop: Sequence[str] = ()) -> dict[str, Any]:
    """Page several lists of one result with the same limit and marker.

    Each list's page fields go under ``container['pagination'][key]``.
    """
    for name in drop:
        container.pop(name, None)
    pages = {}
    for key in keys:
        items = container.get(key)
        if isinstance(items, list):
            own = Page(page.limit, page.marker, page.include_total_count)
            container[key] = own.slice(items)
            pages[key] = own.fields(len(container[key]))
    if pages:
        container['pagination'] = pages
    return container
