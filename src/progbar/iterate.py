"""Progress-tracking iterator wrapper."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Sized
from typing import Any, TypeVar

from progbar.bar import ProgressBar

T = TypeVar("T")


def track(iterable: Iterable[T], *, total: float | None = None, **bar_kwargs: Any) -> Iterator[T]:
    """Wrap ``iterable`` with a :class:`ProgressBar`, advancing once per item.

    ``total`` defaults to ``len(iterable)`` when available; otherwise the iterable
    is consumed into a list up front so a total can still be shown.
    """
    items = iterable
    if total is None:
        if isinstance(items, Sized):
            total = len(items)
        else:
            items = list(items)
            total = len(items)
    if total <= 0:
        yield from items
        return
    with ProgressBar(total, **bar_kwargs) as bar:
        for item in items:
            yield item
            bar.update(1)
