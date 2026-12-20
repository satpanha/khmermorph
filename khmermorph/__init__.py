"""KhmerMorph: reviewed Khmer variant lexicon with abstaining lookup (pre-alpha)."""

from .core import Entry, Lexicon, has_khmer, normalize_token
from .api import lookup, default_lexicon_path

__all__ = [
    "Entry",
    "Lexicon",
    "lookup",
    "has_khmer",
    "normalize_token",
    "default_lexicon_path",
]
__version__ = "0.0.1"
