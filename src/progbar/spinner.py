"""Indeterminate spinner / bounce animations."""

from __future__ import annotations

from typing import TextIO

from progbar.animation import Animation, GlyphSet, RenderContext
from progbar.ansi import colorize, default_stream, should_use_color
from progbar.render import write_line
from progbar.styles import build_animation, resolve_glyphs


class Spinner:
    """Single-line indeterminate animation (``spinner`` or ``bounce`` style)."""

    def __init__(
        self,
        *,
        style: str = "spinner",
        glyphs: str | GlyphSet = "ascii",
        animation: Animation | None = None,
        color: str | None = None,
        file: TextIO | None = None,
        width: int = 20,
        force_color: bool = False,
        disabled: bool = False,
    ) -> None:
        self._style = style
        self._glyphs: str | GlyphSet = glyphs
        self._animation = animation
        self._color = color
        self._file: TextIO = file if file is not None else default_stream()
        self._width = max(1, width)
        self._force_color = force_color
        self._disabled = disabled
        self._phase = 0
        self._last_width: list[int] = [0]
        self._closed = False

    def tick(self) -> None:
        """Advance animation by one frame and redraw."""
        self._phase += 1
        self._render()

    def _render(self) -> None:
        if self._disabled or self._closed:
            return
        g = resolve_glyphs(self._style, self._glyphs)
        anim = self._animation if self._animation is not None else build_animation(self._style)
        ctx = RenderContext(
            progress=None,
            phase=self._phase,
            width=self._width,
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
        styled = bool(self._color) and use_color
        write_line(line, self._file, clear_to_eol=tty and styled, last_width=self._last_width)

    def close(self) -> None:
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

    def __enter__(self) -> Spinner:
        self._render()
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()
