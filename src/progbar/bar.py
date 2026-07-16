"""Determinate progress bar."""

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


class ProgressBar:
    """Single-line determinate progress bar (``blocks`` style by default)."""

    def __init__(
        self,
        total: float,
        *,
        style: str = "blocks",
        glyphs: str | GlyphSet = "ascii",
        animation: Animation | None = None,
        color: str | Sequence[str] | None = None,
        file: TextIO | None = None,
        inner_width: int | Literal["auto"] = 20,
        force_color: bool = False,
        disabled: bool = False,
        template: str = DEFAULT_TEMPLATE,
        min_interval: float = 0.0,
        smoothing: float = 0.3,
    ) -> None:
        if total <= 0:
            raise ValueError("total must be positive")
        self.total = float(total)
        self._current = 0.0
        self._style = style
        self._file: TextIO = file if file is not None else default_stream()
        if glyphs == "auto":
            glyphs = "unicode" if supports_unicode(self._file) else "ascii"
        self._glyphs: str | GlyphSet = glyphs
        self._animation = animation
        self._color = color
        self._inner_width: int | Literal["auto"] = (
            inner_width if inner_width == "auto" else max(1, int(inner_width))
        )
        self._force_color = force_color
        self._disabled = disabled
        self._template = template
        self._min_interval = max(0.0, min_interval)
        self._smoothing = max(0.0, min(1.0, smoothing))
        self._last_width: list[int] = [0]
        self._closed = False
        self._start_time = time.monotonic()
        self._last_render_time: float | None = None
        self._rate_ema: float | None = None
        self._rate_sample_time: float = self._start_time
        self._rate_sample_value: float = 0.0
        self._lock = threading.Lock()
        self._managed_callback: Callable[[str], None] | None = None

    @property
    def n(self) -> float:
        """Current progress value (same semantics as increment)."""
        return self._current

    def update(self, amount: float = 1.0) -> None:
        """Increase the current value by ``amount`` and redraw."""
        with self._lock:
            self._current = min(self.total, self._current + amount)
            self._sample_rate()
            self._render()

    def update_to(self, value: float) -> None:
        """Set current value to ``value`` (clamped) and redraw."""
        with self._lock:
            self._current = max(0.0, min(self.total, float(value)))
            self._sample_rate()
            self._render()

    def _sample_rate(self) -> None:
        """Update the exponential moving average of progress per second."""
        if self._smoothing <= 0:
            return
        now = time.monotonic()
        dt = now - self._rate_sample_time
        if dt <= 0:
            return
        instant = (self._current - self._rate_sample_value) / dt
        self._rate_ema = (
            instant
            if self._rate_ema is None
            else self._smoothing * instant + (1 - self._smoothing) * self._rate_ema
        )
        self._rate_sample_time = now
        self._rate_sample_value = self._current

    def _current_rate(self, elapsed: float) -> float | None:
        if self._smoothing > 0 and self._rate_ema is not None:
            return self._rate_ema
        return self._current / elapsed if elapsed > 0 else None

    def _apply_color(self, text: str, use_color: bool) -> str:
        if isinstance(self._color, str) or self._color is None:
            return colorize(text, self._color, enabled=use_color)
        return colorize_gradient(text, self._color, enabled=use_color)

    def _resolve_width(self, template_ctx: RenderContext) -> int:
        if self._inner_width != "auto":
            return self._inner_width
        chrome = render_template(self._template, "", template_ctx)
        columns = terminal_width(self._file)
        return max(1, columns - visible_width(chrome) - 2)

    def _compose(self) -> tuple[str, bool]:
        g = resolve_glyphs(self._style, self._glyphs)
        anim = self._animation if self._animation is not None else build_animation(self._style)
        progress = self._current / self.total
        elapsed = time.monotonic() - self._start_time
        rate = self._current_rate(elapsed)
        remaining = self.total - self._current
        eta = remaining / rate if rate and rate > 0 else None
        ctx = RenderContext(
            progress=progress,
            phase=0,
            width=self._inner_width if isinstance(self._inner_width, int) else 0,
            glyphs=g,
            elapsed=elapsed,
            rate=rate,
            eta=eta,
            value=self._current,
            total=self.total,
        )
        if self._inner_width == "auto":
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
        """Redraw without changing progress."""
        with self._lock:
            self._render(force=True)

    def write(self, text: str) -> None:
        """Print ``text`` above the bar without corrupting the in-progress line."""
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

    def close(self) -> None:
        """End the bar (print newline on TTY)."""
        with self._lock:
            if self._closed:
                return
            self._render(force=True)
            self._closed = True
            self._write_newline_if_tty()

    def __enter__(self) -> ProgressBar:
        self.refresh()
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()
