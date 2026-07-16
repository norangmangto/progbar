"""Human-readable formatting for durations and numbers."""

from __future__ import annotations


def format_duration(seconds: float | None) -> str:
    """Format seconds as ``H:MM:SS`` (or ``MM:SS`` under an hour); ``--:--`` if unknown."""
    if seconds is None or seconds < 0:
        return "--:--"
    total = int(seconds)
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f"{hours:d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def format_number(value: float | None) -> str:
    """Format a count as an integer when whole, else two decimals; ``?`` if unknown."""
    if value is None:
        return "?"
    if float(value).is_integer():
        return str(int(value))
    return f"{value:.2f}"
