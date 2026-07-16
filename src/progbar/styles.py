"""Style registry and glyph resolution."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from progbar.animation import (
    Animation,
    BlocksAnimation,
    BounceAnimation,
    GlyphSet,
    SpinnerAnimation,
    merge_glyphsets,
)
from progbar.presets import (
    BLOCKS_ASCII,
    BLOCKS_UNICODE,
    BOUNCE_ASCII,
    BOUNCE_UNICODE,
    SPINNER_ASCII,
    SPINNER_UNICODE,
)

_STYLE_PRESETS: dict[str, dict[str, GlyphSet]] = {
    "blocks": {"ascii": BLOCKS_ASCII, "unicode": BLOCKS_UNICODE},
    "spinner": {"ascii": SPINNER_ASCII, "unicode": SPINNER_UNICODE},
    "bounce": {"ascii": BOUNCE_ASCII, "unicode": BOUNCE_UNICODE},
}

_FACTORIES: dict[str, Callable[..., Animation]] = {
    "blocks": lambda **_: BlocksAnimation(),
    "spinner": lambda **_: SpinnerAnimation(),
    "bounce": lambda **_: BounceAnimation(),
}


def resolve_glyphs(style: str, glyphs: str | GlyphSet) -> GlyphSet:
    if style not in _STYLE_PRESETS:
        raise KeyError(f"Unknown style {style!r}; register it with register_style()")
    table = _STYLE_PRESETS[style]
    if isinstance(glyphs, str):
        if glyphs not in table:
            raise ValueError(f"Unknown glyph preset {glyphs!r} for style {style!r}")
        return table[glyphs]
    return merge_glyphsets(table["ascii"], glyphs)


def build_animation(style: str, **kwargs: Any) -> Animation:
    if style not in _FACTORIES:
        raise KeyError(f"Unknown style {style!r}; register it with register_style()")
    return _FACTORIES[style](**kwargs)


def render_for_style(
    style: str,
    glyphs: str | GlyphSet,
    *,
    progress: float | None,
    phase: int,
    width: int,
    elapsed: float | None = None,
    rate: float | None = None,
    eta: float | None = None,
    value: float | None = None,
    total: float | None = None,
    animation: Animation | None = None,
) -> str:
    """Render one frame using the registered animation (or a provided instance)."""
    g = resolve_glyphs(style, glyphs)
    anim = animation if animation is not None else build_animation(style)
    from progbar.animation import RenderContext

    ctx = RenderContext(
        progress=progress,
        phase=phase,
        width=width,
        glyphs=g,
        elapsed=elapsed,
        rate=rate,
        eta=eta,
        value=value,
        total=total,
    )
    return anim.render(ctx)


def register_style(
    name: str,
    factory: Callable[..., Animation],
    *,
    presets: dict[str, GlyphSet] | None = None,
) -> None:
    """
    Register a named style. If ``presets`` is omitted, glyph resolution falls back to
    ``blocks`` presets (override with ``glyphs=GlyphSet(...)`` for full control).
    """
    _FACTORIES[name] = factory
    if presets is not None:
        _STYLE_PRESETS[name] = dict(presets)
    elif name not in _STYLE_PRESETS:
        _STYLE_PRESETS[name] = {
            "ascii": BLOCKS_ASCII,
            "unicode": BLOCKS_UNICODE,
        }


def get_style(name: str) -> Callable[..., Animation]:
    """Return the factory callable for a registered style name."""
    if name not in _FACTORIES:
        raise KeyError(f"Unknown style {name!r}")
    return _FACTORIES[name]
