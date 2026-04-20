# AGENTS.md

## Project overview

`progbar` is a Python library for terminal progress bars and spinners. It is ASCII-first by default for maximum portability, with optional Unicode glyph presets and optional ANSI colors.

## Repository layout

```
src/progbar/       # library source
  __init__.py      # public API surface
  animation.py     # GlyphSet, RenderContext, Animation protocol, built-in animations
  ansi.py          # ANSI color helpers
  bar.py           # ProgressBar context manager
  spinner.py       # Spinner context manager
  styles.py        # style registry (register_style, get_style, render_for_style)
  presets/         # built-in GlyphSet constants (ascii.py, unicode.py)
tests/             # pytest test suite (mirrors src structure)
docs/              # reference documentation
```

## Environment setup

```bash
uv sync          # install dev dependencies
uv run pytest    # run tests
uv run ruff check src tests   # lint
```

Python 3.10+ required. No runtime dependencies beyond the standard library.

## Coding conventions

- All public API must be re-exported from `src/progbar/__init__.py` and listed in `__all__`.
- `GlyphSet` is a frozen dataclass; `None` fields mean "inherit from preset" during merge.
- `Animation` is a `runtime_checkable` Protocol; any class with `render(ctx: RenderContext) -> str` qualifies.
- Style names are registered via `register_style()`; built-in names are `"blocks"`, `"spinner"`, `"bounce"`.
- No runtime dependencies — keep it stdlib-only.
- Line length: 100. Linter: ruff with `E`, `F`, `I`, `UP` rules.

## Testing

- Tests live in `tests/` and are discovered by pytest automatically.
- Run the full suite before submitting changes: `uv run pytest`.
- New public behavior must have corresponding tests.

## Documentation

User-facing docs live in `docs/`. Keep them in sync when the public API changes.
