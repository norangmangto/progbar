"""ANSI color helpers with NO_COLOR and TTY awareness."""

from __future__ import annotations

import os
import sys
from collections.abc import Sequence
from typing import TextIO

from progbar.terminal import supports_ansi

# Foreground SGR codes (standard + bright)
_FG: dict[str, int] = {
    "black": 30,
    "red": 31,
    "green": 32,
    "yellow": 33,
    "blue": 34,
    "magenta": 35,
    "cyan": 36,
    "white": 37,
    "bright_black": 90,
    "gray": 90,
    "bright_red": 91,
    "bright_green": 92,
    "bright_yellow": 93,
    "bright_blue": 94,
    "bright_magenta": 95,
    "bright_cyan": 96,
    "bright_white": 97,
}


def no_color_requested() -> bool:
    return bool(os.environ.get("NO_COLOR"))


def should_use_color(stream: TextIO | None, *, force: bool = False) -> bool:
    if force:
        return True
    if no_color_requested():
        return False
    if stream is None:
        return False
    try:
        if not stream.isatty():
            return False
    except (AttributeError, OSError):
        return False
    return supports_ansi(stream)


def colorize(text: str, color: str | None, *, enabled: bool) -> str:
    if not enabled or not color:
        return text
    code = _FG.get(color.lower())
    if code is None:
        return text
    return f"\033[{code}m{text}\033[0m"


def colorize_gradient(text: str, colors: Sequence[str], *, enabled: bool) -> str:
    """Color each character of ``text`` by interpolating across ``colors``."""
    if not enabled or not colors:
        return text
    if len(colors) == 1:
        return colorize(text, colors[0], enabled=enabled)
    n = len(text)
    if n == 0:
        return text
    span = len(colors) - 1
    out = []
    for i, ch in enumerate(text):
        idx = (i * span) // (n - 1) if n > 1 else 0
        out.append(colorize(ch, colors[idx], enabled=enabled))
    return "".join(out)


def default_stream() -> TextIO:
    return sys.stdout
