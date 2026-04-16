# progbar

Terminal progress bars and spinners for Python: **ASCII-first** defaults for maximum portability, optional **Unicode** glyph presets, optional **ANSI** colors, and a small **customization** API (`GlyphSet`, `Animation` protocol, `register_style`).

## Requirements

- Python 3.10+
- Runtime: standard library only

## Install

```bash
uv sync
```

Or from PyPI (after publish):

```bash
pip install progbar
```

## Quickstart

```python
from progbar import ProgressBar, Spinner

with ProgressBar(100, glyphs="unicode", color="green") as bar:
    for _ in range(100):
        bar.update()

with Spinner(style="spinner", glyphs="ascii") as sp:
    for _ in range(8):
        sp.tick()
```

## Customization

- **Glyph presets**: `glyphs="ascii"` (default) or `glyphs="unicode"`, or pass a **`GlyphSet`** to override fields (merged on top of the ASCII preset for that style).
- **Styles**: `style="blocks"` (determinate), `style="spinner"` or `style="bounce"` (indeterminate). Register your own with **`register_style("name", factory, presets={"ascii": ..., "unicode": ...})`**.
- **Animations**: Implement the **`Animation`** protocol (`render(ctx: RenderContext) -> str`) and pass **`animation=MyAnimation()`** to `ProgressBar` or `Spinner`, or register a factory and use **`style="name"`**.
- **Color**: optional `color="green"` (and friends); disabled when output is not a TTY, **`NO_COLOR`** is set, or you omit `color`. Without color, the bar avoids CSI clear sequences and pads with spaces instead.

## Development

```bash
uv sync
uv run pytest
uv run ruff check src tests
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## License

MIT — see [LICENSE](LICENSE).
