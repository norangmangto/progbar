# AGENTS.md

## Project overview

`progbar` is a Python library for terminal progress bars and spinners. It is ASCII-first by default for maximum portability, with optional Unicode glyph presets (or `glyphs="auto"` detection), optional ANSI colors (solid or gradient), rich templates (percent/EMA-smoothed rate/ETA), success/fail status transitions, thread-safe throttled updates, terminal-width-aware auto-sizing, and a `Manager` for concurrent multi-bar rendering. Legacy Windows consoles get a live attempt at enabling ANSI (`ENABLE_VIRTUAL_TERMINAL_PROCESSING`) rather than just being detected and degraded.

## Repository layout

```
src/progbar/       # library source
  __init__.py      # public API surface
  animation.py     # GlyphSet, RenderContext, Animation protocol, built-in animations
  ansi.py          # ANSI color helpers (solid + gradient), NO_COLOR/ANSI-capability aware
  bar.py           # ProgressBar context manager
  spinner.py       # Spinner context manager (stop(), auto_refresh thread)
  manager.py       # Manager: multi-line concurrent bar/spinner rendering
  iterate.py       # track(): wrap an iterable with a ProgressBar
  format.py        # duration/number formatting for template fields
  template.py      # {bar}/{percent}/{eta}/{rate}/... template rendering
  terminal.py      # dumb-terminal / legacy-Windows-console / Unicode / column-width detection
  width.py         # ANSI-aware visible-width measurement (strip_ansi, visible_width)
  render.py        # single-line terminal write helper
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
- `ProgressBar`/`Spinner`/`Manager` each hold their own `threading.Lock` guarding all public mutating methods (`update`, `tick`, `write`, `stop`, `close`, ...); `_render()`/`_compose()` assume the caller already holds the instance's lock. `Manager.close()` releases its own lock before touching child attributes, to avoid a lock-ordering inversion with a child's callback (child-lock → manager-lock) — don't acquire a child's lock while holding the manager's.
- `_managed_callback` (set by `Manager`) redirects a composed line away from direct terminal writes; check it before writing in any new bar/spinner method.
- Templates (`template.py`) only see the fields on `RenderContext` (`bar`, `percent`, `elapsed`, `eta`, `rate`, `n`/`count`, `total`); unknown `{...}` placeholders pass through unchanged.
- `inner_width`/`width` accept `"auto"` (`Literal["auto"]`, not bare `str`, so `ty` can narrow it): `_resolve_width()` renders the template once with an empty `{bar}` to measure the non-bar "chrome" via `visible_width()`, then fits the bar into the remaining `terminal_width()` columns.
- `ProgressBar`'s `{rate}`/`{eta}` use an EMA (`_rate_ema`, updated in `_sample_rate()` on every `update()`/`update_to()`) rather than a lifetime average; `smoothing=0` disables it.
- No runtime dependencies — keep it stdlib-only.
- Line length: 100. Linter: ruff with `E`, `F`, `I`, `UP` rules.

## Testing

- Tests live in `tests/` and are discovered by pytest automatically.
- Run the full suite before submitting changes: `uv run pytest`.
- New public behavior must have corresponding tests.

## Documentation

User-facing docs live in `docs/`. Keep them in sync when the public API changes.
