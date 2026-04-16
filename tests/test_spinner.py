import io

from progbar import Spinner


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
