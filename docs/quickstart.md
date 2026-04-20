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
[##########----------]  50%
```

## Spinner

```python
from progbar import Spinner

with Spinner() as sp:
    while working():
        sp.tick()
```

## Unicode glyphs

```python
with ProgressBar(100, glyphs="unicode") as bar:
    ...

with Spinner(style="spinner", glyphs="unicode") as sp:
    ...
```

## ANSI color

```python
with ProgressBar(100, color="green") as bar:
    ...
```

Color is automatically suppressed when:
- output is not a TTY
- the `NO_COLOR` environment variable is set
- `color` is not passed

## Bounce spinner

```python
with Spinner(style="bounce") as sp:
    ...
```

Output: `<o------->`
