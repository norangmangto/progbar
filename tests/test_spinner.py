import io
import time

from progbar import Spinner
from progbar.width import visible_width


class TTY(io.StringIO):
    def isatty(self) -> bool:
        return True


def test_spinner_ticks():
    buf = TTY()
    with Spinner(file=buf, style="spinner", width=1) as sp:
        sp.tick()
        sp.tick()
    out = buf.getvalue()
    assert "|" in out or "/" in out


def test_bounce_style():
    buf = TTY()
    with Spinner(file=buf, style="bounce", width=5) as sp:
        sp.tick()
    out = buf.getvalue()
    assert "<" in out and ">" in out


def test_spinner_stop_success():
    buf = TTY()
    sp = Spinner(file=buf, width=3)
    sp.tick()
    sp.stop(ok=True, text="done")
    out = buf.getvalue()
    assert "+ done" in out
    assert "\033[32m" in out
    assert sp._closed is True


def test_spinner_stop_fail():
    buf = TTY()
    sp = Spinner(file=buf, width=3)
    sp.tick()
    sp.stop(ok=False, text="boom")
    out = buf.getvalue()
    assert "x boom" in out
    assert "\033[31m" in out


def test_spinner_stop_blank_when_ok_none():
    buf = TTY()
    sp = Spinner(file=buf, width=3)
    sp.tick()
    sp.stop(ok=None)
    out = buf.getvalue()
    assert "+" not in out.splitlines()[-1]
    assert "x" not in out.splitlines()[-1]


def test_spinner_stop_is_idempotent():
    buf = TTY()
    sp = Spinner(file=buf, width=3)
    sp.stop(ok=True)
    before = buf.getvalue()
    sp.stop(ok=True)
    assert buf.getvalue() == before


def test_spinner_template_elapsed_field():
    buf = TTY()
    with Spinner(file=buf, width=3, template="{bar} {elapsed}") as sp:
        sp.tick()
    out = buf.getvalue()
    assert ":" in out


def test_spinner_min_interval_throttles_ticks():
    buf = TTY()
    with Spinner(file=buf, width=3, min_interval=60.0) as sp:
        sp.tick()
        sp.tick()
        sp.tick()
    out = buf.getvalue()
    assert out.count("\r") == 2


def test_spinner_gradient_color():
    buf = TTY()
    with Spinner(file=buf, width=5, color=["red", "green"], force_color=True) as sp:
        sp.tick()
    out = buf.getvalue()
    assert "\033[3" in out


def test_spinner_write_interop():
    buf = TTY()
    with Spinner(file=buf, width=3) as sp:
        sp.tick()
        sp.write("log message")
    out = buf.getvalue()
    assert "log message" in out


def test_spinner_auto_refresh_ticks_in_background():
    buf = TTY()
    with Spinner(file=buf, width=3, auto_refresh=True, refresh_interval=0.02) as sp:
        time.sleep(0.15)
    assert sp._phase > 0
    assert sp._thread is None


def test_spinner_auto_glyphs_ascii_fallback():
    buf = TTY()
    with Spinner(file=buf, glyphs="auto", width=1) as sp:
        sp.tick()
    out = buf.getvalue()
    assert any(ch in out for ch in "|/-\\")


def test_spinner_auto_width_fits_terminal_columns(monkeypatch):
    monkeypatch.setenv("COLUMNS", "30")
    buf = TTY()
    with Spinner(file=buf, style="bounce", width="auto", template="{bar} spinning") as sp:
        sp.tick()
    out = buf.getvalue()
    lines = [line for line in out.replace("\r", "\n").split("\n") if line]
    assert all(visible_width(line) <= 30 for line in lines)


def test_spinner_thread_safe_concurrent_ticks():
    import threading

    buf = TTY()
    sp = Spinner(file=buf, width=3)

    def worker():
        for _ in range(100):
            sp.tick()

    threads = [threading.Thread(target=worker) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    sp.close()
    assert sp._phase == 500
