import io

from progbar import ProgressBar
from progbar.animation import GlyphSet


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
