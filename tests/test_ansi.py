
from progbar.ansi import colorize, no_color_requested, should_use_color


def test_no_color_env(monkeypatch):
    monkeypatch.setenv("NO_COLOR", "1")
    assert no_color_requested() is True
    assert should_use_color(None, force=False) is False


def test_force_color():
    assert should_use_color(None, force=True) is True


def test_colorize_disabled():
    assert colorize("hi", "green", enabled=False) == "hi"


def test_colorize_green():
    s = colorize("x", "green", enabled=True)
    assert s.startswith("\033[")
    assert s.endswith("m")
    assert "x" in s


def test_colorize_unknown_name():
    assert colorize("x", "notacolor", enabled=True) == "x"
