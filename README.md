# progbar

Terminal progress bars and spinners for Python: **ASCII-first** defaults for maximum portability, optional **Unicode** glyph presets (with **auto-detection**), optional **ANSI** colors (including **gradients**), rich **templates** (percent/smoothed rate/ETA/elapsed), **success/fail** status transitions, **concurrent multi-bar** rendering, **terminal-width-aware** sizing, and a small **customization** API (`GlyphSet`, `Animation` protocol, `register_style`). Also detects dumb terminals and upgrades legacy Windows consoles to ANSI on the fly.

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
from progbar import ProgressBar, Spinner, track

with ProgressBar(100, glyphs="unicode", color="green") as bar:
    for _ in range(100):
        bar.update()

with Spinner(style="spinner", glyphs="ascii") as sp:
    for _ in range(8):
        sp.tick()
    sp.stop(ok=True, text="done")

for item in track(range(100)):
    do_work(item)
```

## Customization

- **Glyph presets**: `glyphs="ascii"` (default), `glyphs="unicode"`, or `glyphs="auto"` to pick Unicode only when the stream's encoding supports it. Pass a **`GlyphSet`** to override individual fields (merged on top of the ASCII preset for that style).
- **Styles**: `style="blocks"` (determinate), `style="spinner"` or `style="bounce"` (indeterminate). Register your own with **`register_style("name", factory, presets={"ascii": ..., "unicode": ...})`**.
- **Animations**: Implement the **`Animation`** protocol (`render(ctx: RenderContext) -> str`) and pass **`animation=MyAnimation()`** to `ProgressBar` or `Spinner`, or register a factory and use **`style="name"`**.
- **Templates**: `template="{bar} {percent} {n}/{total} {rate}/s ETA {eta}"` composes the rendered bar/spinner with percent, elapsed time, ETA, rate, and counts. Defaults to `"{bar}"`.
- **Color**: `color="green"` for a solid color, or `color=["red", "yellow", "green"]` for a gradient across the bar. Disabled when output is not a TTY, **`NO_COLOR`** is set, the terminal is `TERM=dumb`, or a legacy Windows console is detected — or you can omit `color` entirely. Without color, the bar avoids CSI clear sequences and pads with spaces instead.
- **Status transitions**: `Spinner.stop(ok=True, text="done")` (or `ok=False` for failure) replaces the spinner with a success/fail glyph, colored green/red.
- **Iteration helper**: `progbar.track(iterable, total=None, **kwargs)` wraps any iterable with a `ProgressBar`, auto-detecting `len()` when possible.
- **Concurrent bars**: `progbar.Manager` renders multiple `ProgressBar`/`Spinner` instances as a stable multi-line block (thread-safe), and provides `write()` to print log lines above the block without corrupting it.
- **Throttling**: `min_interval=0.05` caps redraw frequency; the final frame on `close()`/`stop()` is always shown regardless of throttling.
- **Auto-refresh**: `Spinner(auto_refresh=True, refresh_interval=0.1)` ticks itself on a background thread so it animates during blocking work.
- **Print interop**: `bar.write("message")` / `sp.write("message")` prints a line above the live bar without corrupting it.
- **Smoothed rate/ETA**: `{rate}`/`{eta}` use an exponential moving average (`smoothing=0.3` by default) so estimates track recent speed instead of the lifetime average; `smoothing=0` reverts to a plain lifetime average.
- **Terminal-width-aware sizing**: `inner_width="auto"` (or `width="auto"` on `Spinner`) fits the bar to the live terminal column count on every redraw, reacting to resizes.
- **Robust terminal detection**: color/ANSI is disabled on dumb terminals and suppressed by `NO_COLOR`; on legacy Windows consoles, progbar first tries to enable native ANSI support (`ENABLE_VIRTUAL_TERMINAL_PROCESSING`) before falling back to plain output.

## Development

```bash
uv sync
uv run pytest
uv run ruff check src tests
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## License

MIT — see [LICENSE](LICENSE).
