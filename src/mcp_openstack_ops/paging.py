"""One page of a list tool's results, with the standard page fields.

Every list tool returns at most ``limit`` items, capped by the LIST_MAX_LIMIT
setting, and reports the page with the same fields: ``count`` (items in this
page), ``total_count`` (items that matched), ``limit`` (effective page size),
``offset``, ``has_next`` and ``next_offset`` (null on the last page).
"""

from collections.abc import Sequence
from typing import Any

from .settings import list_max_limit

DEFAULT_PAGE_LIMIT = 50
PAGE_FIELD_NAMES = ('count', 'total_count', 'limit', 'offset', 'has_next', 'next_offset')


def page_bounds(limit: int, offset: int) -> tuple[int, int]:
    """Return (limit, offset) clamped to 1..LIST_MAX_LIMIT and >= 0.

    Raises ValueError naming LIST_MAX_LIMIT when the setting is invalid, so
    tools call it before any handler that hides error details.
    """
    return max(1, min(int(limit), list_max_limit())), max(0, int(offset))


def page_fields(total: int, limit: int, offset: int) -> dict[str, Any]:
    """Standard page fields for ``total`` items read from ``offset``."""
    has_next = offset + limit < total
    return {
        'count': max(0, min(limit, total - offset)),
        'total_count': total,
        'limit': limit,
        'offset': offset,
        'has_next': has_next,
        'next_offset': offset + limit if has_next else None,
    }


def paginate(items: Sequence[Any], limit: int, offset: int) -> tuple[list[Any], dict[str, Any]]:
    """Return one page of ``items`` and its page fields."""
    limit, offset = page_bounds(limit, offset)
    return list(items[offset:offset + limit]), page_fields(len(items), limit, offset)


def paginate_key(container: dict[str, Any], key: str, limit: int, offset: int,
                 drop: Sequence[str] = ()) -> dict[str, Any]:
    """Replace ``container[key]`` with one page and add the page fields.

    ``drop`` names the tool's former count fields, which the standard fields
    replace. A container without a list at ``key`` (a failed or single-item
    query) is returned unchanged.
    """
    items = container.get(key)
    if not isinstance(items, list):
        return container
    for name in drop:
        container.pop(name, None)
    container[key], fields = paginate(items, limit, offset)
    container.update(fields)
    return container


def paginate_keys(container: dict[str, Any], keys: Sequence[str], limit: int,
                  offset: int, drop: Sequence[str] = ()) -> dict[str, Any]:
    """Page several lists of one result with the same limit and offset.

    Each list's page fields go under ``container['pagination'][key]``.
    """
    for name in drop:
        container.pop(name, None)
    pages = {}
    for key in keys:
        items = container.get(key)
        if isinstance(items, list):
            container[key], pages[key] = paginate(items, limit, offset)
    if pages:
        container['pagination'] = pages
    return container
