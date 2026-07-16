"""Template rendering for composing the bar glyphs with progress metadata."""

from __future__ import annotations

import re

from progbar.animation import RenderContext
from progbar.format import format_duration, format_number

DEFAULT_TEMPLATE = "{bar}"

_FIELD_PATTERN = re.compile(r"\{(\w+)\}")


def render_template(template: str, bar: str, ctx: RenderContext) -> str:
    """Substitute ``{bar}``, ``{percent}``, ``{elapsed}``, ``{eta}``, ``{rate}``,
    ``{n}``/``{count}``, and ``{total}`` placeholders in ``template``.

    Unknown placeholders are left untouched.
    """
    percent = "" if ctx.progress is None else f"{ctx.progress * 100:5.1f}%"
    rate = "?" if ctx.rate is None else f"{ctx.rate:.2f}"
    count = format_number(ctx.value)
    fields = {
        "bar": bar,
        "percent": percent,
        "elapsed": format_duration(ctx.elapsed),
        "eta": format_duration(ctx.eta),
        "rate": rate,
        "n": count,
        "count": count,
        "total": format_number(ctx.total),
    }
    return _FIELD_PATTERN.sub(lambda m: fields.get(m.group(1), m.group(0)), template)
