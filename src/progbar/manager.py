"""Coordinate multiple concurrent bars/spinners on their own terminal lines."""

from __future__ import annotations

import threading
from typing import Any, TextIO

from progbar.ansi import default_stream
from progbar.bar import ProgressBar
from progbar.spinner import Spinner
from progbar.terminal import supports_ansi


class Manager:
    """Render multiple bars/spinners as a stable multi-line block.

    Children created via :meth:`add_bar` / :meth:`add_spinner` render into their own
    line within the block instead of writing to the stream directly.
    """

    def __init__(self, *, file: TextIO | None = None) -> None:
        self._file: TextIO = file if file is not None else default_stream()
        self._children: list[Any] = []
        self._slots: list[str] = []
        self._rendered = 0
        self._closed = False
        self._lock = threading.Lock()

    def _use_block_redraw(self) -> bool:
        try:
            tty = self._file.isatty()
        except (AttributeError, OSError):
            tty = False
        return tty and supports_ansi(self._file)

    def add_bar(self, total: float, **kwargs: Any) -> ProgressBar:
        """Create a :class:`ProgressBar` managed as one line of the block."""
        bar = ProgressBar(total, file=self._file, **kwargs)
        self._attach(bar)
        return bar

    def add_spinner(self, **kwargs: Any) -> Spinner:
        """Create a :class:`Spinner` managed as one line of the block."""
        sp = Spinner(file=self._file, **kwargs)
        self._attach(sp)
        return sp

    def _attach(self, child: Any) -> None:
        with self._lock:
            index = len(self._children)
            self._children.append(child)
            self._slots.append("")
        child._managed_callback = lambda line, i=index: self._update(i, line)

    def _update(self, index: int, line: str) -> None:
        with self._lock:
            self._slots[index] = line
            if self._use_block_redraw():
                self._redraw_block()
            else:
                self._file.write(line + "\n")
                self._file.flush()

    def _redraw_block(self) -> None:
        if self._rendered:
            self._file.write(f"\033[{self._rendered}A")
        for line in self._slots:
            self._file.write("\r\033[K" + line + "\n")
        self._rendered = len(self._slots)
        self._file.flush()

    def write(self, text: str) -> None:
        """Print a message above the managed block (safe alongside active bars)."""
        with self._lock:
            if self._use_block_redraw():
                if self._rendered:
                    self._file.write(f"\033[{self._rendered}A\033[J")
                self._file.write(text + "\n")
                self._rendered = 0
                self._redraw_block()
            else:
                self._file.write(text + "\n")
                self._file.flush()

    def close(self) -> None:
        """Detach all children; further updates from them render directly again."""
        with self._lock:
            if self._closed:
                return
            self._closed = True
            children = list(self._children)
        for child in children:
            child._managed_callback = None
            child._closed = True

    def __enter__(self) -> Manager:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()
