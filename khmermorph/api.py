"""Convenience API: lazily loads the default lexicon."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from .core import Lexicon

_cache: Optional[Lexicon] = None


def default_lexicon_path() -> Path:
    env = os.environ.get("KHMERMORPH_LEXICON")
    if env:
        return Path(env)
    # Development layout: <repo>/lexicon/lexicon_v0.1.jsonl
    # (bundling the lexicon inside the wheel is a later packaging step)
    return Path(__file__).resolve().parent.parent / "lexicon" / "lexicon_v0.1.jsonl"


def lookup(
    word: str, reviewed_only: bool = False, lexicon: Optional[Lexicon] = None
) -> dict:
    global _cache
    if lexicon is None:
        if _cache is None:
            _cache = Lexicon.from_jsonl(default_lexicon_path())
        lexicon = _cache
    return lexicon.lookup(word, reviewed_only=reviewed_only)
