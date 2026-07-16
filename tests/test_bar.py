import io
import time

from progbar import ProgressBar
from progbar.animation import GlyphSet
from progbar.width import visible_width


class TTY(io.StringIO):
    def isatty(self) -> bool:
        return True


def test_progress_bar_updates():
    buf = TTY()
    with ProgressBar(10, file=buf, inner_width=5) as bar:
        bar.update_to(5)
    out = buf.getvalue()
    assert "[" in out
    assert "]" in out


def test_progress_bar_unicode_glyphs():
    buf = TTY()
    with ProgressBar(4, file=buf, glyphs="unicode", inner_width=4) as bar:
        bar.update_to(2)
    out = buf.getvalue()
    assert "\u2588" in out or "[" in out


def test_progress_bar_glyph_override():
    buf = TTY()
    with ProgressBar(10, file=buf, glyphs=GlyphSet(fill="*"), inner_width=3) as bar:
        bar.update_to(10)
    out = buf.getvalue()
    assert "*" in out


def test_progress_bar_no_ansi_without_color():
    buf = TTY()
    with ProgressBar(2, file=buf, inner_width=2) as bar:
        bar.update_to(1)
    assert "\033[" not in buf.getvalue()


def test_progress_bar_template_fields():
    buf = TTY()
    with ProgressBar(
        10, file=buf, inner_width=3, template="{bar} {percent} {n}/{total}"
    ) as bar:
        bar.update_to(5)
    out = buf.getvalue()
    assert "50.0%" in out
    assert "5/10" in out


def test_progress_bar_default_template_is_bar_only():
    buf = TTY()
    with ProgressBar(10, file=buf, inner_width=3) as bar:
        bar.update_to(5)
    assert "%" not in buf.getvalue()


def test_progress_bar_min_interval_throttles_updates():
    buf = TTY()
    with ProgressBar(100, file=buf, inner_width=3, min_interval=60.0) as bar:
        bar.update_to(1)
        bar.update_to(2)
        bar.update_to(3)
    out = buf.getvalue()
    # Only the forced initial refresh() and the forced final render on close land.
    assert out.count("\r") == 2


def test_progress_bar_gradient_color():
    buf = TTY()
    with ProgressBar(
        10, file=buf, inner_width=5, color=["red", "green"], force_color=True
    ) as bar:
        bar.update_to(10)
    out = buf.getvalue()
    assert out.count("\033[3") >= 2


def test_progress_bar_write_interop():
    buf = TTY()
    with ProgressBar(10, file=buf, inner_width=3) as bar:
        bar.update_to(3)
        bar.write("log message")
    out = buf.getvalue()
    assert "log message" in out
    assert "\033[K" in out


def test_progress_bar_auto_glyphs_ascii_fallback():
    buf = TTY()
    with ProgressBar(4, file=buf, glyphs="auto", inner_width=4) as bar:
        bar.update_to(2)
    out = buf.getvalue()
    assert "#" in out or "-" in out


def test_progress_bar_rate_ema_smoothing_default():
    buf = TTY()
    with ProgressBar(100, file=buf, inner_width=3) as bar:
        bar.update(10)
        time.sleep(0.01)
        bar.update(10)
        time.sleep(0.01)
        bar.update(10)
    assert bar._rate_ema is not None


def test_progress_bar_smoothing_zero_disables_ema():
    buf = TTY()
    with ProgressBar(100, file=buf, inner_width=3, smoothing=0.0) as bar:
        bar.update(10)
    assert bar._rate_ema is None


def test_progress_bar_rate_template_field_uses_ema():
    buf = TTY()
    with ProgressBar(100, file=buf, inner_width=3, template="{rate}") as bar:
        bar.update(10)
        time.sleep(0.01)
        bar.update(10)
    out = buf.getvalue()
    assert out.strip("\r").strip() != "?"


def test_progress_bar_auto_width_fits_terminal_columns(monkeypatch):
    monkeypatch.setenv("COLUMNS", "40")
    buf = TTY()
    with ProgressBar(10, file=buf, inner_width="auto", template="{bar} {percent}") as bar:
        bar.update_to(5)
    out = buf.getvalue()
    lines = [line for line in out.replace("\r", "\n").split("\n") if line]
    assert all(visible_width(line) <= 40 for line in lines)


def test_progress_bar_auto_width_reacts_to_column_changes(monkeypatch):
    monkeypatch.setenv("COLUMNS", "60")
    buf = TTY()
    bar = ProgressBar(10, file=buf, inner_width="auto")
    bar.refresh()
    wide_line = buf.getvalue()
    monkeypatch.setenv("COLUMNS", "20")
    buf2 = TTY()
    bar2 = ProgressBar(10, file=buf2, inner_width="auto")
    bar2.refresh()
    narrow_line = buf2.getvalue()
    assert visible_width(narrow_line) < visible_width(wide_line)


def test_progress_bar_thread_safe_concurrent_updates():
    import threading

    buf = TTY()
    bar = ProgressBar(1000, file=buf, inner_width=5, min_interval=0.0)

    def worker():
        for _ in range(100):
            bar.update(1)

    threads = [threading.Thread(target=worker) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    bar.close()
    assert bar.n == 500
