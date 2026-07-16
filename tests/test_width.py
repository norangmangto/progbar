from progbar.width import strip_ansi, visible_width


def test_strip_ansi_removes_sgr_codes():
    assert strip_ansi("\033[32mhi\033[0m") == "hi"


def test_strip_ansi_no_codes():
    assert strip_ansi("plain") == "plain"


def test_visible_width_plain_ascii():
    assert visible_width("hello") == 5


def test_visible_width_ignores_ansi_codes():
    assert visible_width("\033[32mhi\033[0m") == 2


def test_visible_width_wide_characters_count_double():
    assert visible_width("中文") == 4


def test_visible_width_mixed():
    assert visible_width("a中b") == 4
