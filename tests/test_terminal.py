import io

import progbar.terminal as terminal_module
from progbar.terminal import (
    is_dumb_terminal,
    is_legacy_windows_console,
    supports_ansi,
    supports_unicode,
    terminal_width,
)


class FdTTY(io.StringIO):
    def isatty(self) -> bool:
        return True

    def fileno(self) -> int:
        return 1


def test_dumb_terminal(monkeypatch):
    monkeypatch.setenv("TERM", "dumb")
    assert is_dumb_terminal() is True
    assert supports_ansi(None) is False


def test_not_dumb_terminal(monkeypatch):
    monkeypatch.setenv("TERM", "xterm-256color")
    assert is_dumb_terminal() is False


def test_legacy_windows_console_non_windows(monkeypatch):
    monkeypatch.setattr("sys.platform", "linux")
    assert is_legacy_windows_console(None) is False


def test_legacy_windows_console_true(monkeypatch):
    monkeypatch.setattr("sys.platform", "win32")
    monkeypatch.delenv("WT_SESSION", raising=False)
    monkeypatch.delenv("TERM_PROGRAM", raising=False)
    monkeypatch.delenv("ANSICON", raising=False)
    monkeypatch.delenv("ConEmuANSI", raising=False)
    assert is_legacy_windows_console(None) is True


def test_legacy_windows_console_false_with_windows_terminal(monkeypatch):
    monkeypatch.setattr("sys.platform", "win32")
    monkeypatch.setenv("WT_SESSION", "1")
    assert is_legacy_windows_console(None) is False


def test_supports_unicode_no_encoding():
    class NoEncoding:
        pass

    assert supports_unicode(NoEncoding()) is False


def test_supports_unicode_utf8():
    buf = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
    assert supports_unicode(buf) is True


def test_supports_unicode_ascii():
    buf = io.TextIOWrapper(io.BytesIO(), encoding="ascii")
    assert supports_unicode(buf) is False


def test_terminal_width_stringio_falls_back(monkeypatch):
    monkeypatch.delenv("COLUMNS", raising=False)
    assert terminal_width(io.StringIO()) > 0


def test_terminal_width_respects_columns_env(monkeypatch):
    monkeypatch.setenv("COLUMNS", "42")
    assert terminal_width(io.StringIO()) == 42


def test_windows_vt_enable_success_makes_ansi_supported(monkeypatch):
    monkeypatch.setattr("sys.platform", "win32")
    monkeypatch.delenv("WT_SESSION", raising=False)
    monkeypatch.delenv("TERM_PROGRAM", raising=False)
    monkeypatch.delenv("ANSICON", raising=False)
    monkeypatch.delenv("ConEmuANSI", raising=False)
    terminal_module._vt_enabled_fds.clear()
    monkeypatch.setattr(terminal_module, "_try_enable_vt_mode", lambda fd: True)
    assert supports_ansi(FdTTY()) is True


def test_windows_vt_enable_failure_keeps_ansi_unsupported(monkeypatch):
    monkeypatch.setattr("sys.platform", "win32")
    monkeypatch.delenv("WT_SESSION", raising=False)
    monkeypatch.delenv("TERM_PROGRAM", raising=False)
    monkeypatch.delenv("ANSICON", raising=False)
    monkeypatch.delenv("ConEmuANSI", raising=False)
    terminal_module._vt_enabled_fds.clear()
    monkeypatch.setattr(terminal_module, "_try_enable_vt_mode", lambda fd: False)
    assert supports_ansi(FdTTY()) is False


def test_windows_vt_enable_result_is_cached(monkeypatch):
    monkeypatch.setattr("sys.platform", "win32")
    monkeypatch.delenv("WT_SESSION", raising=False)
    monkeypatch.delenv("TERM_PROGRAM", raising=False)
    monkeypatch.delenv("ANSICON", raising=False)
    monkeypatch.delenv("ConEmuANSI", raising=False)
    terminal_module._vt_enabled_fds.clear()
    calls = []
    monkeypatch.setattr(
        terminal_module, "_try_enable_vt_mode", lambda fd: calls.append(fd) or True
    )
    stream = FdTTY()
    assert supports_ansi(stream) is True
    assert supports_ansi(stream) is True
    assert len(calls) == 1


def test_windows_vt_enable_no_fileno_returns_false(monkeypatch):
    monkeypatch.setattr("sys.platform", "win32")
    monkeypatch.delenv("WT_SESSION", raising=False)
    monkeypatch.delenv("TERM_PROGRAM", raising=False)
    monkeypatch.delenv("ANSICON", raising=False)
    monkeypatch.delenv("ConEmuANSI", raising=False)
    terminal_module._vt_enabled_fds.clear()

    class NoFilenoTTY(io.StringIO):
        def isatty(self) -> bool:
            return True

    assert supports_ansi(NoFilenoTTY()) is False
