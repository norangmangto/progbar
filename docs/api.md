# API Reference

## ProgressBar

```python
ProgressBar(
    total: int,
    *,
    style: str = "blocks",
    glyphs: str | GlyphSet = "ascii",
    color: str | None = None,
    width: int = 20,
    animation: Animation | None = None,
)
```

Context manager for determinate progress.

| Parameter | Description |
|-----------|-------------|
| `total` | Total number of steps |
| `style` | Style name (`"blocks"` or any registered style) |
| `glyphs` | Glyph preset name (`"ascii"`, `"unicode"`) or a `GlyphSet` |
| `color` | ANSI color name (e.g. `"green"`, `"red"`). `None` disables color |
| `width` | Inner bar width in characters |
| `animation` | Custom `Animation` instance; overrides `style` |

**Methods**

- `update(n: int = 1)` — advance by `n` steps and redraw

## Spinner

```python
Spinner(
    *,
    style: str = "spinner",
    glyphs: str | GlyphSet = "ascii",
    color: str | None = None,
    animation: Animation | None = None,
)
```

Context manager for indeterminate progress.

**Methods**

- `tick()` — advance one frame and redraw

## GlyphSet

```python
@dataclass(frozen=True)
class GlyphSet:
    fill: str | None = None         # fill char for blocks bar
    empty: str | None = None        # empty char for blocks bar
    left: str | None = None         # left bracket
    right: str | None = None        # right bracket
    frames: tuple[str, ...] | None = None   # spinner frames
    bounce_fill: str | None = None  # bounce track fill
    bounce_head: str | None = None  # bounce marker
    bounce_left: str | None = None  # bounce left cap
    bounce_right: str | None = None # bounce right cap
```

Pass a `GlyphSet` with only the fields you want to override; `None` fields inherit from the ASCII preset.

## RenderContext

```python
@dataclass(frozen=True)
class RenderContext:
    progress: float | None  # 0..1 for determinate; None for indeterminate
    phase: int              # monotonic tick counter
    width: int              # usable inner width
    glyphs: GlyphSet        # fully resolved (no None fields needed)
    elapsed: float | None   # seconds since start
```

## Animation protocol

```python
class Animation(Protocol):
    def render(self, ctx: RenderContext) -> str: ...
```

Any object with a `render` method matching this signature is a valid animation.

## register_style

```python
register_style(
    name: str,
    factory: Callable[..., Animation],
    *,
    presets: dict[str, GlyphSet] | None = None,
) -> None
```

Register a named style. `presets` should map `"ascii"` and/or `"unicode"` to `GlyphSet` instances.

## get_style

```python
get_style(name: str) -> Callable[..., Animation]
```

Return the factory for a registered style name.

## render_for_style

```python
render_for_style(
    style: str,
    glyphs: str | GlyphSet,
    *,
    progress: float | None,
    phase: int,
    width: int,
    elapsed: float | None = None,
    animation: Animation | None = None,
) -> str
```

Low-level render function. Returns the rendered string for one frame without any I/O.

## merge_glyphsets

```python
merge_glyphsets(base: GlyphSet, patch: GlyphSet | None) -> GlyphSet
```

Overlay `patch` on top of `base`; `None` fields in `patch` keep the `base` value.
