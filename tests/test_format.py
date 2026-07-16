from progbar.format import format_duration, format_number


def test_format_duration_none():
    assert format_duration(None) == "--:--"


def test_format_duration_negative():
    assert format_duration(-1) == "--:--"


def test_format_duration_under_hour():
    assert format_duration(65) == "01:05"


def test_format_duration_over_hour():
    assert format_duration(3661) == "1:01:01"


def test_format_number_none():
    assert format_number(None) == "?"


def test_format_number_integer():
    assert format_number(5.0) == "5"


def test_format_number_fraction():
    assert format_number(5.256) == "5.26"
