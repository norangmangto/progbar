from progbar.animation import GlyphSet, RenderContext
from progbar.template import DEFAULT_TEMPLATE, render_template


def _ctx(**overrides):
    base = dict(
        progress=0.5,
        phase=0,
        width=10,
        glyphs=GlyphSet(),
        elapsed=61.0,
        rate=2.0,
        eta=30.0,
        value=5.0,
        total=10.0,
    )
    base.update(overrides)
    return RenderContext(**base)


def test_default_template_is_bar_only():
    assert DEFAULT_TEMPLATE == "{bar}"
    assert render_template(DEFAULT_TEMPLATE, "[###]", _ctx()) == "[###]"


def test_template_percent_and_counts():
    out = render_template("{percent} {n}/{total}", "X", _ctx())
    assert "50.0%" in out
    assert "5/10" in out


def test_template_elapsed_and_eta():
    out = render_template("{elapsed} {eta}", "X", _ctx())
    assert "01:01" in out
    assert "00:30" in out


def test_template_rate():
    out = render_template("{rate}/s", "X", _ctx())
    assert "2.00/s" == out


def test_template_unknown_field_untouched():
    assert render_template("{nope}", "X", _ctx()) == "{nope}"


def test_template_indeterminate_percent_blank():
    ctx = _ctx(progress=None, eta=None, rate=None, value=None, total=None)
    out = render_template("[{percent}] {rate} {eta}", "X", ctx)
    assert out == "[] ? --:--"
