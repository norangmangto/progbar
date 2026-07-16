"""Animation protocol, render context, and glyph merging."""

from __future__ import annotations

from dataclasses import dataclass, fields
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class GlyphSet:
    """
    Glyphs for progress visuals. ``None`` means \"inherit from preset\" when merging.
    After merge with a full preset, all active fields are concrete strings.
    """

    fill: str | None = None
    empty: str | None = None
    left: str | None = None
    right: str | None = None
    frames: tuple[str, ...] | None = None
    bounce_fill: str | None = None
    bounce_head: str | None = None
    bounce_left: str | None = None
    bounce_right: str | None = None
    success: str | None = None
    fail: str | None = None


def merge_glyphsets(base: GlyphSet, patch: GlyphSet | None) -> GlyphSet:
    if patch is None:
        return base
    d = {}
    for f in fields(GlyphSet):
        name = f.name
        b = getattr(base, name)
        p = getattr(patch, name)
        d[name] = p if p is not None else b
    return GlyphSet(**d)


@dataclass(frozen=True)
class RenderContext:
    """Immutable snapshot passed to :meth:`Animation.render`."""

    progress: float | None
    """0..1 for determinate; ``None`` for indeterminate."""

    phase: int
    """Monotonic tick counter for indeterminate animations."""

    width: int
    """Usable width hint (e.g. inner bar width)."""

    glyphs: GlyphSet
    """Resolved glyphs (no ``None`` fields needed for the active animation)."""

    elapsed: float | None = None
    """Seconds since the bar/spinner started."""

    rate: float | None = None
    """Progress units per second; ``None`` when it cannot be estimated yet."""

    eta: float | None = None
    """Estimated seconds remaining; ``None`` when it cannot be estimated."""

    value: float | None = None
    """Current progress value (determinate bars only)."""

    total: float | None = None
    """Target total value (determinate bars only)."""


@runtime_checkable
class Animation(Protocol):
    def render(self, ctx: RenderContext) -> str:
        """Return a single line (no trailing newline)."""
        ...


@dataclass
class BlocksAnimation:
    """Determinate ``[###---]`` style bar."""

    def render(self, ctx: RenderContext) -> str:
        g = ctx.glyphs
        fill = g.fill or "#"
        empty = g.empty or "-"
        left = g.left or "["
        right = g.right or "]"
        p = 0.0 if ctx.progress is None else max(0.0, min(1.0, ctx.progress))
        inner = max(0, ctx.width)
        filled = int(round(p * inner)) if inner else 0
        filled = min(filled, inner)
        bar = fill * filled + empty * (inner - filled)
        return f"{left}{bar}{right}"


@dataclass
class SpinnerAnimation:
    """Indeterminate spinner cycling through ``frames``."""

    def render(self, ctx: RenderContext) -> str:
        g = ctx.glyphs
        frames = g.frames or ("|", "/", "-", "\\")
        if not frames:
            return ""
        i = ctx.phase % len(frames)
        return frames[i]


@dataclass
class BounceAnimation:
    """Indeterminate ping-pong marker inside a horizontal track."""

    def render(self, ctx: RenderContext) -> str:
        g = ctx.glyphs
        bf = g.bounce_fill or "-"
        head = g.bounce_head or "o"
        bl = g.bounce_left or "<"
        br = g.bounce_right or ">"
        inner = max(1, ctx.width)
        # Positions 0 .. inner-1 for the head
        span = max(1, inner * 2 - 2)
        pos = ctx.phase % span
        if pos >= inner:
            pos = span - pos
        parts = [bf] * inner
        parts[pos] = head
        core = "".join(parts)
        return f"{bl}{core}{br}"
