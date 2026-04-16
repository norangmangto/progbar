"""Terminal progress bars and spinners — ASCII-first, Unicode-capable, customizable."""

from progbar.animation import (
    Animation,
    BlocksAnimation,
    BounceAnimation,
    GlyphSet,
    RenderContext,
    SpinnerAnimation,
    merge_glyphsets,
)
from progbar.bar import ProgressBar
from progbar.spinner import Spinner
from progbar.styles import get_style, register_style, render_for_style

__all__ = [
    "Animation",
    "BlocksAnimation",
    "BounceAnimation",
    "GlyphSet",
    "RenderContext",
    "SpinnerAnimation",
    "merge_glyphsets",
    "ProgressBar",
    "Spinner",
    "get_style",
    "register_style",
    "render_for_style",
]
__version__ = "0.1.0"
