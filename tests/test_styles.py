from progbar.animation import GlyphSet, RenderContext
from progbar.presets import BLOCKS_ASCII
from progbar.styles import (
    build_animation,
    register_style,
    render_for_style,
    resolve_glyphs,
)


def test_resolve_blocks_ascii():
    g = resolve_glyphs("blocks", "ascii")
    assert g.fill == "#"


def test_resolve_blocks_unicode():
    g = resolve_glyphs("blocks", "unicode")
    assert "\u2588" in (g.fill or "")


def test_merge_glyph_partial():
    g = resolve_glyphs("blocks", GlyphSet(fill="*"))
    assert g.fill == "*"
    assert g.empty == "-"


def test_render_for_style_blocks():
    s = render_for_style(
        "blocks",
        "ascii",
        progress=0.5,
        phase=0,
        width=10,
    )
    assert s.startswith("[")
    assert s.endswith("]")
    assert len(s) == 12  # [ + 10 + ]


def test_register_custom_style():
    class Mine:
        def render(self, ctx: RenderContext) -> str:
            return "CUSTOM"

    register_style(
        "mine",
        lambda **_: Mine(),
        presets={"ascii": BLOCKS_ASCII, "unicode": BLOCKS_ASCII},
    )
    anim = build_animation("mine")
    ctx = RenderContext(
        progress=0.0,
        phase=0,
        width=5,
        glyphs=resolve_glyphs("mine", "ascii"),
    )
    assert anim.render(ctx) == "CUSTOM"
