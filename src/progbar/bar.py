"""Determinate progress bar."""

from __future__ import annotations

from typing import TextIO

from progbar.animation import Animation, GlyphSet, RenderContext
from progbar.ansi import colorize, default_stream, should_use_color
from progbar.render import write_line
from progbar.styles import build_animation, resolve_glyphs


class ProgressBar:
    """Single-line determinate progress bar (``blocks`` style by default)."""

    def __init__(
        self,
        total: float,
        *,
        style: str = "blocks",
        glyphs: str | GlyphSet = "ascii",
        animation: Animation | None = None,
        color: str | None = None,
        file: TextIO | None = None,
        inner_width: int = 20,
        force_color: bool = False,
        disabled: bool = False,
    ) -> None:
        if total <= 0:
            raise ValueError("total must be positive")
        self.total = float(total)
        self._current = 0.0
        self._style = style
        self._glyphs: str | GlyphSet = glyphs
        self._animation = animation
        self._color = color
        self._file: TextIO = file if file is not None else default_stream()
        self._inner_width = max(1, inner_width)
        self._force_color = force_color
        self._disabled = disabled
        self._last_width: list[int] = [0]
        self._closed = False

    @property
    def n(self) -> float:
        """Current progress value (same semantics as increment)."""
        return self._current

    def update(self, amount: float = 1.0) -> None:
        """Increase the current value by ``amount`` and redraw."""
        self._current = min(self.total, self._current + amount)
        self._render()

    def update_to(self, value: float) -> None:
        """Set current value to ``value`` (clamped) and redraw."""
        self._current = max(0.0, min(self.total, float(value)))
        self._render()

    def _render(self) -> None:
        if self._disabled or self._closed:
            return
        g = resolve_glyphs(self._style, self._glyphs)
        anim = self._animation if self._animation is not None else build_animation(self._style)
        progress = self._current / self.total
        ctx = RenderContext(
            progress=progress,
            phase=0,
            width=self._inner_width,
            glyphs=g,
            elapsed=None,
        )
        line = anim.render(ctx)
        use_color = should_use_color(self._file, force=self._force_color)
        line = colorize(line, self._color, enabled=use_color)
        try:
            tty = self._file.isatty()
        except (AttributeError, OSError):
            tty = False
        # Avoid CSI clear (\033[K) when no styling — use padding instead (ASCII-only friendly).
        styled = bool(self._color) and use_color
        write_line(line, self._file, clear_to_eol=tty and styled, last_width=self._last_width)

    def refresh(self) -> None:
        """Redraw without changing progress."""
        self._render()

    def close(self) -> None:
        """End the bar (print newline on TTY)."""
        if self._closed:
            return
        self._closed = True
        try:
            tty = self._file.isatty()
        except (AttributeError, OSError):
            tty = False
        if tty:
            self._file.write("\n")
            self._file.flush()

    def __enter__(self) -> ProgressBar:
        self.refresh()
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()
