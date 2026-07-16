# Customization

## Glyph presets

Two built-in presets are available for each style, plus auto-detection:

| Preset | Description |
|--------|-------------|
| `"ascii"` | Default. Uses `#`, `-`, `[`, `]`, `\|/-\` etc. |
| `"unicode"` | Uses block characters (█, ░) and Unicode spinner frames |
| `"auto"` | `"unicode"` if the output stream's encoding can represent it, else `"ascii"` |

```python
ProgressBar(100, glyphs="unicode")
Spinner(glyphs="unicode")
ProgressBar(100, glyphs="auto")
```

## Partial glyph override

Pass a `GlyphSet` to override individual fields on top of the ASCII preset:

```python
from progbar import ProgressBar, GlyphSet

bar = ProgressBar(100, glyphs=GlyphSet(fill="=", empty=" ", left="|", right="|"))
```

`None` fields inherit from the ASCII preset for the chosen style.

`GlyphSet` also carries `success`/`fail` markers (`+`/`x` in ASCII, `✔`/`✘` in Unicode), used by `Spinner.stop()`.

## Templates

The rendered bar/spinner is composed into a template string. The default template is `"{bar}"` — just the glyphs, no metadata:

```python
from progbar import ProgressBar

with ProgressBar(100, template="{bar} {percent} {n}/{total} elapsed={elapsed} eta={eta} rate={rate}/s") as bar:
    for _ in range(100):
        bar.update()
```

| Field | Description |
|-------|-------------|
| `{bar}` | The rendered glyphs (determinate bar or spinner frame) |
| `{percent}` | `" 50.0%"`; blank for indeterminate spinners |
| `{elapsed}` | Time since start, `MM:SS` or `H:MM:SS` |
| `{eta}` | Estimated time remaining, or `--:--` if unknown |
| `{rate}` | Progress units per second, or `?` if unknown |
| `{n}` / `{count}` | Current value |
| `{total}` | Target total |

Unknown `{...}` placeholders are left untouched. `Spinner` templates leave `{percent}`, `{eta}`, `{rate}`, `{n}`, and `{total}` at their "unknown" defaults since spinners are indeterminate.

### Smoothed rate and ETA

`{rate}`/`{eta}` are computed from an exponential moving average of recent progress, not the lifetime average — so they track a speed change (a download that slows down, say) within a few updates instead of drifting slowly:

```python
ProgressBar(100, template="{bar} {rate}/s ETA {eta}", smoothing=0.3)  # default
ProgressBar(100, template="{bar} {rate}/s ETA {eta}", smoothing=0.0)  # plain lifetime average
```

Higher `smoothing` (closer to `1`) reacts faster to recent speed changes; `smoothing=0` disables the EMA entirely, falling back to `value / elapsed`.

### Auto-fit width

`inner_width="auto"` (or `width="auto"` on `Spinner`) sizes the bar/spinner to fit the terminal's current column count, re-measured on every redraw so it reacts to resizes:

```python
with ProgressBar(100, inner_width="auto", template="{bar} {percent} {n}/{total}") as bar:
    for _ in range(100):
        bar.update()
```

The rest of the template (percent, counts, ETA, ...) is measured first, and the bar is sized to fill whatever columns remain.

## Status transitions

`Spinner.stop()` ends the spinner with a colored success/fail marker instead of a bare newline:

```python
from progbar import Spinner

with Spinner() as sp:
    while working():
        sp.tick()
    sp.stop(ok=True, text="done")   # green "+ done" (ASCII) / "✔ done" (Unicode)
```

```python
sp.stop(ok=False, text="failed")    # red "x failed" / "✘ failed"
sp.stop(ok=None)                    # ends with no marker
```

## Color

Pass a single color name for a solid color, or a sequence of color names for a gradient across the rendered bar:

```python
ProgressBar(100, color="green")
ProgressBar(100, color=["red", "yellow", "green"])
```

Color (solid or gradient) is suppressed automatically when the stream isn't a TTY, `NO_COLOR` is set, or the terminal can't handle ANSI (`TERM=dumb`) — pass `force_color=True` to override.

On a legacy Windows console (pre-Windows 10 TH2, or a plain `cmd.exe`/PowerShell host without Windows Terminal/ConEmu), progbar first tries to enable native ANSI support (`SetConsoleMode` + `ENABLE_VIRTUAL_TERMINAL_PROCESSING`) before falling back to plain, colorless output. This happens automatically and is cached per file descriptor — no configuration needed.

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

## `track()`

Wrap any iterable with a `ProgressBar`:

```python
from progbar import track

for item in track(items, color="green"):
    process(item)
```

`total` defaults to `len(items)`; if the iterable doesn't support `len()`, it's consumed into a list up front so a total can still be shown. Pass `total=` explicitly to avoid that for one-shot generators. All other keyword arguments are forwarded to `ProgressBar`.

## `Manager` — concurrent bars

`Manager` renders multiple `ProgressBar`/`Spinner` instances as a stable multi-line block:

```python
from progbar import Manager

with Manager() as mgr:
    a = mgr.add_bar(100, template="{bar} {percent} file A")
    b = mgr.add_bar(100, template="{bar} {percent} file B")
    a.update(10)
    b.update(20)
    mgr.write("both jobs started")  # prints above the block, doesn't disturb it
```

On a TTY that supports ANSI, each update redraws the whole block in place using cursor movement. Elsewhere (piped output, dumb terminals), each update is appended as a plain line — safe for log files.

## Throttled rendering

`min_interval` caps how often a bar/spinner actually redraws, useful for tight loops with thousands of updates per second:

```python
with ProgressBar(1_000_000, min_interval=0.05) as bar:  # at most 20 redraws/sec
    for _ in range(1_000_000):
        bar.update()
```

The final frame — on `close()` or `stop()` — always renders, even if the last `update()`/`tick()` was throttled away.

## Auto-refresh spinners

A spinner can tick itself on a background thread so it animates during blocking work:

```python
with Spinner(auto_refresh=True, refresh_interval=0.1) as sp:
    blocking_io_call()
```

## Print interop

`write()` prints a line above a live bar/spinner (or above a `Manager` block) without corrupting the in-progress redraw:

```python
with ProgressBar(100) as bar:
    bar.update(10)
    bar.write("checkpoint reached")
    bar.update(10)
```

All public methods (`update`, `tick`, `write`, `stop`, `close`, ...) are guarded by an internal lock, so bars/spinners can be driven safely from multiple threads.
