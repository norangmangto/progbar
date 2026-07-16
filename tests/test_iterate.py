import io

from progbar import track


class TTY(io.StringIO):
    def isatty(self) -> bool:
        return True


def test_track_yields_all_items_and_renders():
    buf = TTY()
    items = list(track(range(5), file=buf, inner_width=3))
    assert items == [0, 1, 2, 3, 4]
    assert "[" in buf.getvalue()


def test_track_with_explicit_total_on_generator():
    buf = TTY()

    def gen():
        yield from range(3)

    items = list(track(gen(), total=3, file=buf, inner_width=3))
    assert items == [0, 1, 2]


def test_track_empty_iterable_no_crash():
    buf = TTY()
    items = list(track([], file=buf, inner_width=3))
    assert items == []
