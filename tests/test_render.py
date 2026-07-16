import io

from progbar.render import write_line


def test_write_line_non_tty_newline():
    buf = io.StringIO()
    last = [0]
    write_line("hello", buf, clear_to_eol=True, last_width=last)
    assert buf.getvalue() == "hello\n"
    assert last[0] == 5


def test_tty_stringio_r_and_clear():
    class TTY(io.StringIO):
        def isatty(self) -> bool:
            return True

    buf = TTY()
    last = [0]
    write_line("ab", buf, clear_to_eol=True, last_width=last)
    out = buf.getvalue()
    assert "\r" in out
    assert "ab" in out
    assert "\033[K" in out


def test_write_line_padding_uses_visible_width_not_byte_length():
    class TTY(io.StringIO):
        def isatty(self) -> bool:
            return True

    buf = TTY()
    last = [0]
    write_line("\033[32mlong\033[0m", buf, clear_to_eol=False, last_width=last)
    assert last[0] == 4
    write_line("\033[32mhi\033[0m", buf, clear_to_eol=False, last_width=last)
    out = buf.getvalue()
    assert out.endswith("  ")
    assert last[0] == 2
