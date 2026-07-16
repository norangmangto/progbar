"""Terminal capability detection: dumb terminals, legacy Windows consoles, sizing."""

from __future__ import annotations

import os
import shutil
import sys
from typing import TextIO

_vt_enabled_fds: dict[int, bool] = {}


def is_dumb_terminal() -> bool:
    return os.environ.get("TERM", "").lower() == "dumb"


def is_legacy_windows_console(stream: TextIO | None = None) -> bool:
    """True on Windows consoles that lack native ANSI support.

    Windows Terminal, ConEmu, and modern terminal emulators set an env marker;
    plain ``cmd.exe``/PowerShell hosts predating Windows 10 TH2 do not.
    """
    if sys.platform != "win32":
        return False
    if os.environ.get("WT_SESSION") or os.environ.get("TERM_PROGRAM"):
        return False
    if os.environ.get("ANSICON") or os.environ.get("ConEmuANSI") == "ON":
        return False
    return True


def _try_enable_vt_mode(fd: int) -> bool:
    """Best-effort ``ENABLE_VIRTUAL_TERMINAL_PROCESSING`` flip via stdlib ctypes."""
    try:
        import ctypes

        kernel32 = getattr(ctypes, "windll").kernel32
        std_handle = -11 if fd == 1 else -12  # STD_OUTPUT_HANDLE / STD_ERROR_HANDLE
        handle = kernel32.GetStdHandle(std_handle)
        mode = ctypes.c_uint32()
        if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            return False
        enable_vt = 0x0004  # ENABLE_VIRTUAL_TERMINAL_PROCESSING
        return bool(kernel32.SetConsoleMode(handle, mode.value | enable_vt))
    except (AttributeError, OSError, ValueError):
        return False


def _enable_windows_vt(stream: TextIO | None) -> bool:
    if sys.platform != "win32" or stream is None:
        return False
    try:
        fd = stream.fileno()
    except (AttributeError, OSError, ValueError):
        return False
    if fd not in _vt_enabled_fds:
        _vt_enabled_fds[fd] = _try_enable_vt_mode(fd)
    return _vt_enabled_fds[fd]


def supports_ansi(stream: TextIO | None = None) -> bool:
    """Whether ANSI escape sequences (color, cursor movement) are safe to emit.

    On a legacy Windows console, attempts to flip on virtual terminal processing
    before giving up.
    """
    if is_dumb_terminal():
        return False
    if not is_legacy_windows_console(stream):
        return True
    return _enable_windows_vt(stream)


def supports_unicode(stream: TextIO | None) -> bool:
    """Whether ``stream``'s encoding can represent Unicode glyph presets."""
    encoding = getattr(stream, "encoding", None) or ""
    if not encoding:
        return False
    try:
        "█".encode(encoding)
    except (UnicodeEncodeError, LookupError):
        return False
    return True


def terminal_width(stream: TextIO | None = None) -> int:
    """Best-effort terminal column count for ``stream`` (falls back to 80)."""
    if stream is not None:
        try:
            return os.get_terminal_size(stream.fileno()).columns
        except (AttributeError, OSError, ValueError):
            pass
    return shutil.get_terminal_size(fallback=(80, 24)).columns
