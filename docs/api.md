# API Reference

## ProgressBar

```python
ProgressBar(
    total: float,
    *,
    style: str = "blocks",
    glyphs: str | GlyphSet = "ascii",
    animation: Animation | None = None,
    color: str | Sequence[str] | None = None,
    file: TextIO | None = None,
    inner_width: int | Literal["auto"] = 20,
    force_color: bool = False,
    disabled: bool = False,
    template: str = "{bar}",
    min_interval: float = 0.0,
    smoothing: float = 0.3,
)
```

Context manager for determinate progress.

| Parameter | Description |
|-----------|-------------|
| `total` | Total number of steps |
| `style` | Style name (`"blocks"` or any registered style) |
| `glyphs` | Glyph preset name (`"ascii"`, `"unicode"`, `"auto"`) or a `GlyphSet` |
| `animation` | Custom `Animation` instance; overrides `style` |
| `color` | ANSI color name, a sequence of names for a gradient, or `None` to disable color |
| `file` | Output stream; defaults to `sys.stdout` |
| `inner_width` | Inner bar width in characters, or `"auto"` to fit the live terminal width on every redraw |
| `force_color` | Emit color even when the stream isn't a TTY |
| `disabled` | Suppress all rendering |
| `template` | Template string composed from `{bar}`, `{percent}`, `{elapsed}`, `{eta}`, `{rate}`, `{n}`/`{count}`, `{total}` |
| `min_interval` | Minimum seconds between redraws (throttling); `0` disables throttling |
| `smoothing` | EMA factor (`0`-`1`) for `{rate}`/`{eta}`; `0` disables smoothing (plain lifetime average) |

**Properties**

- `n: float` — current progress value

**Methods**

- `update(amount: float = 1.0)` — advance by `amount` and redraw
- `update_to(value: float)` — set the current value (clamped to `[0, total]`) and redraw
- `refresh()` — redraw without changing progress
- `write(text: str)` — print a line above the bar without corrupting it
- `close()` — end the bar (newline on TTY); called automatically by `__exit__`

All public methods are thread-safe (guarded by an internal lock).

## Spinner

```python
Spinner(
    *,
    style: str = "spinner",
    glyphs: str | GlyphSet = "ascii",
    animation: Animation | None = None,
    color: str | Sequence[str] | None = None,
    file: TextIO | None = None,
    width: int | Literal["auto"] = 20,
    force_color: bool = False,
    disabled: bool = False,
    template: str = "{bar}",
    min_interval: float = 0.0,
    auto_refresh: bool = False,
    refresh_interval: float = 0.1,
)
```

Context manager for indeterminate progress. Parameters mirror `ProgressBar`, plus:

| Parameter | Description |
|-----------|-------------|
| `auto_refresh` | Tick the spinner on a background thread |
| `refresh_interval` | Seconds between automatic ticks when `auto_refresh=True` |

**Methods**

- `tick()` — advance one frame and redraw
- `refresh()` — redraw without advancing
- `write(text: str)` — print a line above the spinner without corrupting it
- `start()` — start the auto-refresh background thread (called automatically by `__enter__` when `auto_refresh=True`)
- `stop(*, ok: bool | None = True, text: str | None = None)` — end the spinner with a success (`ok=True`, green), fail (`ok=False`, red), or blank (`ok=None`) marker
- `close()` — end the spinner without a status marker (newline on TTY); called automatically by `__exit__` if `stop()` wasn't

All public methods are thread-safe (guarded by an internal lock).

## track

```python
track(
    iterable: Iterable[T],
    *,
    total: float | None = None,
    **bar_kwargs: Any,
) -> Iterator[T]
```

Wraps `iterable` with a `ProgressBar`, advancing once per yielded item. `total` defaults to `len(iterable)` when available; otherwise the iterable is consumed into a list up front. Remaining keyword arguments are forwarded to `ProgressBar`.

## Manager

```python
Manager(*, file: TextIO | None = None)
```

Coordinates multiple `ProgressBar`/`Spinner` instances as a stable multi-line block.

**Methods**

- `add_bar(total: float, **kwargs) -> ProgressBar` — create a bar managed as one line of the block
- `add_spinner(**kwargs) -> Spinner` — create a spinner managed as one line of the block
- `write(text: str)` — print a message above the managed block
- `close()` — detach all children (further updates from them render directly again); called automatically by `__exit__`

On a TTY with ANSI support, the block redraws in place via cursor movement; otherwise each update is appended as a plain line.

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
    success: str | None = None      # Spinner.stop(ok=True) marker
    fail: str | None = None         # Spinner.stop(ok=False) marker
```

Pass a `GlyphSet` with only the fields you want to override; `None` fields inherit from the ASCII preset.

## RenderContext

```python
@dataclass(frozen=True)
class RenderContext:
    progress: float | None  # 0..1 for determinate; None for indeterminate
    phase: int               # monotonic tick counter
    width: int                # usable inner width
    glyphs: GlyphSet           # fully resolved (no None fields needed)
    elapsed: float | None = None  # seconds since start
    rate: float | None = None     # progress units per second
    eta: float | None = None      # estimated seconds remaining
    value: float | None = None    # current progress value
    total: float | None = None    # target total value
```

## Animation protocol

```python
class Animation(Protocol):
    def render(self, ctx: RenderContext) -> str: ...
```

Any object with a `render` method matching this signature is a valid animation.

## render_template

```python
render_template(template: str, bar: str, ctx: RenderContext) -> str
```

Substitutes `{bar}`, `{percent}`, `{elapsed}`, `{eta}`, `{rate}`, `{n}`/`{count}`, and `{total}` in `template`. Unknown placeholders are left untouched. Used internally by `ProgressBar`/`Spinner`; exposed for custom rendering pipelines.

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
    rate: float | None = None,
    eta: float | None = None,
    value: float | None = None,
    total: float | None = None,
    animation: Animation | None = None,
) -> str
```

Low-level render function. Returns the rendered string for one frame without any I/O.

## merge_glyphsets

```python
merge_glyphsets(base: GlyphSet, patch: GlyphSet | None) -> GlyphSet
```

Overlay `patch` on top of `base`; `None` fields in `patch` keep the `base` value.

## Terminal detection

```python
from progbar.terminal import (
    is_dumb_terminal,
    is_legacy_windows_console,
    supports_ansi,
    supports_unicode,
    terminal_width,
)
```

| Function | Description |
|----------|-------------|
| `is_dumb_terminal() -> bool` | `True` when `TERM=dumb` |
| `is_legacy_windows_console(stream) -> bool` | `True` on a pre-ANSI Windows console (before attempting to enable VT mode) |
| `supports_ansi(stream) -> bool` | Whether ANSI escape sequences are safe to emit; on a legacy Windows console, first tries to enable `ENABLE_VIRTUAL_TERMINAL_PROCESSING` via `ctypes` and caches the result per file descriptor |
| `supports_unicode(stream) -> bool` | Whether `stream`'s encoding can represent Unicode glyphs |
| `terminal_width(stream) -> int` | Best-effort terminal column count for `stream` (via its file descriptor, falling back to `COLUMNS`/a default of 80) |

`should_use_color()` and `glyphs="auto"` build on these automatically; call them directly only for custom rendering pipelines. `inner_width="auto"`/`width="auto"` use `terminal_width()` on every redraw.

## Visible width

```python
from progbar.width import strip_ansi, visible_width
```

| Function | Description |
|----------|-------------|
| `strip_ansi(text) -> str` | Removes ANSI SGR color codes from `text` |
| `visible_width(text) -> int` | Terminal column width of `text`: ANSI codes are zero-width, wide (CJK) characters count as 2 |

Used internally by `write_line()` (for accurate in-place padding) and by `inner_width="auto"`/`width="auto"` (to measure template "chrome" before sizing the bar).
