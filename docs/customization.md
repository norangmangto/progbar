# Customization

## Glyph presets

Two built-in presets are available for each style:

| Preset | Description |
|--------|-------------|
| `"ascii"` | Default. Uses `#`, `-`, `[`, `]`, `\|/-\` etc. |
| `"unicode"` | Uses block characters (█, ░) and Unicode spinner frames |

```python
ProgressBar(100, glyphs="unicode")
Spinner(glyphs="unicode")
```

## Partial glyph override

Pass a `GlyphSet` to override individual fields on top of the ASCII preset:

```python
from progbar import ProgressBar, GlyphSet

bar = ProgressBar(100, glyphs=GlyphSet(fill="=", empty=" ", left="|", right="|"))
```

`None` fields inherit from the ASCII preset for the chosen style.

## Built-in styles

| Style | Type | Description |
|-------|------|-------------|
| `"blocks"` | determinate | `[###---]` fill bar |
| `"spinner"` | indeterminate | cycling character frames |
| `"bounce"` | indeterminate | ping-pong marker `<o--->` |

```python
Spinner(style="bounce")
```

## Custom animation

Implement the `Animation` protocol and pass an instance directly:

```python
from progbar import Spinner, RenderContext

class DotAnimation:
    def render(self, ctx: RenderContext) -> str:
        return "." * ((ctx.phase % 3) + 1)

with Spinner(animation=DotAnimation()) as sp:
    sp.tick()
```

## Registering a named style

Use `register_style` to make a custom animation available by name:

```python
from progbar import register_style, GlyphSet, RenderContext

class DotAnimation:
    def render(self, ctx: RenderContext) -> str:
        return "." * ((ctx.phase % 3) + 1)

register_style(
    "dots",
    lambda **_: DotAnimation(),
    presets={
        "ascii": GlyphSet(),
        "unicode": GlyphSet(),
    },
)

with Spinner(style="dots") as sp:
    sp.tick()
```

After registration, the style name can be used anywhere `style=` is accepted.
