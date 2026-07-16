"""Single-line terminal updates."""

from __future__ import annotations

from typing import TextIO

from progbar.width import visible_width


def write_line(
    text: str,
    stream: TextIO,
    *,
    clear_to_eol: bool = True,
    last_width: list[int] | None = None,
) -> None:
    """
    Write `text` on one line. On a TTY, use \\r and optionally clear to end of line.
    When clear_to_eol is False, pad with spaces to erase a longer previous line.
    `last_width` is a one-element list mutated to track display length for padding.
    Width is measured in terminal columns (ANSI codes zero-width, wide glyphs count as 2).
    """
    if last_width is None:
        last_width = [0]

    try:
        is_tty = stream.isatty()
    except (AttributeError, OSError):
        is_tty = False

    if not is_tty:
        stream.write(text + "\n")
        stream.flush()
        last_width[0] = visible_width(text)
        return

    stream.write("\r")
    stream.write(text)
    n = visible_width(text)
    if clear_to_eol:
        stream.write("\033[K")
    else:
        if n < last_width[0]:
            stream.write(" " * (last_width[0] - n))
    last_width[0] = n
    stream.flush()
