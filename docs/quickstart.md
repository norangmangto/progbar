# Quickstart

## Installation

```bash
pip install progbar
```

For development:

```bash
uv sync
```

## Progress bar

```python
from progbar import ProgressBar

with ProgressBar(100) as bar:
    for _ in range(100):
        do_work()
        bar.update()
```

Default output (ASCII):

```
[##########----------]
```

## Rich templates (percent, ETA, rate, counts)

```python
with ProgressBar(100, template="{bar} {percent} {n}/{total} {rate}/s ETA {eta}") as bar:
    for _ in range(100):
        do_work()
        bar.update()
```

```
[##########----------]  50.0% 50/100 12.30/s ETA 00:04
```

Available fields: `{bar}`, `{percent}`, `{elapsed}`, `{eta}`, `{rate}`, `{n}`/`{count}`, `{total}`.

## Iterating with `track`

```python
from progbar import track

for item in track(items):
    do_work(item)
```

`total` defaults to `len(items)` when available; pass `total=` explicitly for generators.

## Spinner

```python
from progbar import Spinner

with Spinner() as sp:
    while working():
        sp.tick()
    sp.stop(ok=True, text="done")
```

`stop(ok=False, text="failed")` renders a red failure marker instead; `stop(ok=None)` ends the spinner with no marker.

## Unicode glyphs

```python
with ProgressBar(100, glyphs="unicode") as bar:
    ...

with Spinner(style="spinner", glyphs="unicode") as sp:
    ...
```

Use `glyphs="auto"` to pick Unicode only when the output stream's encoding supports it, falling back to ASCII otherwise.

## ANSI color

```python
with ProgressBar(100, color="green") as bar:
    ...
```

Gradient color across the bar:

```python
with ProgressBar(100, color=["red", "yellow", "green"]) as bar:
    ...
```

Color is automatically suppressed when:
- output is not a TTY
- the `NO_COLOR` environment variable is set
- the terminal is `TERM=dumb` or a legacy Windows console
- `color` is not passed

## Bounce spinner

```python
with Spinner(style="bounce") as sp:
    ...
```

Output: `<o------->`

## Concurrent bars with Manager

```python
from progbar import Manager

with Manager() as mgr:
    downloads = mgr.add_bar(100, template="{bar} {percent} downloading")
    uploads = mgr.add_bar(50, template="{bar} {percent} uploading")
    downloads.update(10)
    uploads.update(5)
    mgr.write("starting extra job")  # prints above the block
```

Each bar/spinner added via `add_bar`/`add_spinner` renders on its own stable line; `write()` prints a log line above the block without corrupting it.

## Print interop

```python
with ProgressBar(100) as bar:
    bar.update(10)
    bar.write("checkpoint reached")
    bar.update(10)
```

`write()` (also available on `Spinner`) prints a line above the live bar without corrupting the in-progress redraw — `Manager.write()` does the same for a whole block.

## Throttling and auto-refresh

```python
with ProgressBar(100_000, min_interval=0.05) as bar:
    for _ in range(100_000):
        bar.update()  # redraws at most 20 times/sec; the final frame always renders
```

```python
with Spinner(auto_refresh=True, refresh_interval=0.1) as sp:
    blocking_call()  # spinner animates on a background thread while this runs
```
