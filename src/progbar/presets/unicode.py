"""Unicode glyph presets."""

from progbar.animation import GlyphSet

# ASCII brackets for consistent width with block characters
BLOCKS_UNICODE = GlyphSet(
    fill="\u2588",
    empty="\u2591",
    left="[",
    right="]",
    frames=(
        "\u28ff",
        "\u287f",
        "\u283f",
        "\u281f",
        "\u280f",
        "\u2807",
        "\u280b",
        "\u281b",
        "\u283b",
        "\u287b",
        "\u28fb",
        "\u28f7",
    ),
    bounce_fill="\u2500",  # ─
    bounce_head="\u25cf",  # ●
    bounce_left="\u276e",  # ❮
    bounce_right="\u276f",  # ❮
    success="\u2714",
    fail="\u2718",
)

SPINNER_UNICODE = GlyphSet(
    fill="\u2588",
    empty="\u2591",
    left="[",
    right="]",
    frames=(
        "\u28ff",
        "\u287f",
        "\u283f",
        "\u281f",
        "\u280f",
        "\u2807",
        "\u280b",
        "\u281b",
        "\u283b",
        "\u287b",
        "\u28fb",
        "\u28f7",
    ),
    bounce_fill="\u2500",
    bounce_head="\u25cf",
    bounce_left="<",
    bounce_right=">",
    success="\u2714",
    fail="\u2718",
)

BOUNCE_UNICODE = GlyphSet(
    fill="\u2588",
    empty="\u2591",
    left="[",
    right="]",
    frames=("|", "/", "-", "\\"),
    bounce_fill="\u2500",
    bounce_head="\u25cf",
    bounce_left="<",
    bounce_right=">",
    success="\u2714",
    fail="\u2718",
)
