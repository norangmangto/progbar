"""Indeterminate spinner / bounce animations."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable, Sequence
from dataclasses import replace
from typing import Literal, TextIO

from progbar.animation import Animation, GlyphSet, RenderContext
from progbar.ansi import colorize, colorize_gradient, default_stream, should_use_color
from progbar.render import write_line
from progbar.styles import build_animation, resolve_glyphs
from progbar.template import DEFAULT_TEMPLATE, render_template
from progbar.terminal import supports_unicode, terminal_width
from progbar.width import visible_width


class Spinner:
    """Single-line indeterminate animation (``spinner`` or ``bounce`` style)."""

    def __init__(
        self,
        *,
        style: str = "spinner",
        glyphs: str | GlyphSet = "ascii",
        animation: Animation | None = None,
        color: str | Sequence[str] | None = None,
        file: TextIO | None = None,
        width: int | Literal["auto"] = 20,
        force_color: bool = False,
        disabled: bool = False,
        template: str = DEFAULT_TEMPLATE,
        min_interval: float = 0.0,
        auto_refresh: bool = False,
        refresh_interval: float = 0.1,
    ) -> None:
        self._style = style
        self._file: TextIO = file if file is not None else default_stream()
        if glyphs == "auto":
            glyphs = "unicode" if supports_unicode(self._file) else "ascii"
        self._glyphs: str | GlyphSet = glyphs
        self._animation = animation
        self._color = color
        self._width: int | Literal["auto"] = width if width == "auto" else max(1, int(width))
        self._force_color = force_color
        self._disabled = disabled
        self._template = template
        self._min_interval = max(0.0, min_interval)
        self._auto_refresh = auto_refresh
        self._refresh_interval = max(0.01, refresh_interval)
        self._phase = 0
        self._last_width: list[int] = [0]
        self._closed = False
        self._start_time = time.monotonic()
        self._last_render_time: float | None = None
        self._lock = threading.Lock()
        self._managed_callback: Callable[[str], None] | None = None
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()

    def tick(self) -> None:
        """Advance animation by one frame and redraw."""
        with self._lock:
            self._phase += 1
            self._render()

    def _apply_color(self, text: str, use_color: bool) -> str:
        if isinstance(self._color, str) or self._color is None:
            return colorize(text, self._color, enabled=use_color)
        return colorize_gradient(text, self._color, enabled=use_color)

    def _resolve_width(self, template_ctx: RenderContext) -> int:
        if self._width != "auto":
            return self._width
        chrome = render_template(self._template, "", template_ctx)
        columns = terminal_width(self._file)
        return max(1, columns - visible_width(chrome) - 2)

    def _compose(self) -> tuple[str, bool]:
        g = resolve_glyphs(self._style, self._glyphs)
        anim = self._animation if self._animation is not None else build_animation(self._style)
        elapsed = time.monotonic() - self._start_time
        ctx = RenderContext(
            progress=None,
            phase=self._phase,
            width=self._width if isinstance(self._width, int) else 0,
            glyphs=g,
            elapsed=elapsed,
        )
        if self._width == "auto":
            ctx = replace(ctx, width=self._resolve_width(ctx))
        bar_str = anim.render(ctx)
        use_color = should_use_color(self._file, force=self._force_color)
        bar_str = self._apply_color(bar_str, use_color)
        line = render_template(self._template, bar_str, ctx)
        return line, use_color

    def _should_throttle(self) -> bool:
        if self._min_interval <= 0 or self._last_render_time is None:
            return False
        return (time.monotonic() - self._last_render_time) < self._min_interval

    def _render(self, *, force: bool = False) -> None:
        if self._disabled or self._closed:
            return
        if not force and self._should_throttle():
            return
        self._last_render_time = time.monotonic()
        line, use_color = self._compose()
        if self._managed_callback is not None:
            self._managed_callback(line)
            return
        try:
            tty = self._file.isatty()
        except (AttributeError, OSError):
            tty = False
        styled = bool(self._color) and use_color
        write_line(line, self._file, clear_to_eol=tty and styled, last_width=self._last_width)

    def refresh(self) -> None:
        """Redraw without advancing the animation."""
        with self._lock:
            self._render(force=True)

    def write(self, text: str) -> None:
        """Print ``text`` above the spinner without corrupting the in-progress line."""
        with self._lock:
            if self._managed_callback is not None:
                self._file.write(text + "\n")
                self._file.flush()
                return
            try:
                tty = self._file.isatty()
            except (AttributeError, OSError):
                tty = False
            if tty:
                self._file.write("\r\033[K" + text + "\n")
                self._last_width[0] = 0
            else:
                self._file.write(text + "\n")
            self._file.flush()
            self._render(force=True)

    def _run(self) -> None:
        while not self._stop_event.wait(self._refresh_interval):
            self.tick()

    def start(self) -> None:
        """Start the background auto-refresh thread (no-op unless ``auto_refresh``)."""
        if not self._auto_refresh or self._thread is not None:
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _write_newline_if_tty(self) -> None:
        if self._managed_callback is not None:
            return
        try:
            tty = self._file.isatty()
        except (AttributeError, OSError):
            tty = False
        if tty:
            self._file.write("\n")
            self._file.flush()

    def stop(self, *, ok: bool | None = True, text: str | None = None) -> None:
        """End the spinner with a success/fail marker (or blank, when ``ok`` is ``None``)."""
        self._stop_auto_refresh()
        with self._lock:
            if self._closed:
                return
            g = resolve_glyphs(self._style, self._glyphs)
            if ok is True:
                marker, color = g.success or "+", "green"
            elif ok is False:
                marker, color = g.fail or "x", "red"
            else:
                marker, color = "", self._color
            line = f"{marker} {text}" if marker and text else (text or marker)
            if self._managed_callback is not None:
                use_color = should_use_color(self._file, force=self._force_color)
                self._managed_callback(self._apply_status_color(line, color, use_color))
            elif not self._disabled:
                use_color = should_use_color(self._file, force=self._force_color)
                styled_line = self._apply_status_color(line, color, use_color)
                write_line(
                    styled_line, self._file, clear_to_eol=True, last_width=self._last_width
                )
            self._closed = True
            self._write_newline_if_tty()

    def _apply_status_color(
        self, text: str, color: str | Sequence[str] | None, use_color: bool
    ) -> str:
        if isinstance(color, str) or color is None:
            return colorize(text, color, enabled=use_color)
        return colorize_gradient(text, color, enabled=use_color)

    def _stop_auto_refresh(self) -> None:
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=1.0)
            self._thread = None

    def close(self) -> None:
        self._stop_auto_refresh()
        with self._lock:
            if self._closed:
                return
            self._render(force=True)
            self._closed = True
            self._write_newline_if_tty()

    def __enter__(self) -> Spinner:
        self.refresh()
        self.start()
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()
