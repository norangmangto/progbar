"""Visible display width: strips ANSI SGR codes, accounts for wide (CJK) characters."""

from __future__ import annotations

import re
import unicodedata

_ANSI_SGR_RE = re.compile(r"\033\[[0-9;]*m")


def strip_ansi(text: str) -> str:
    return _ANSI_SGR_RE.sub("", text)


def visible_width(text: str) -> int:
    """Terminal column width of ``text``: ANSI codes are zero-width, wide glyphs count as 2."""
    width = 0
    for ch in strip_ansi(text):
        width += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return width
