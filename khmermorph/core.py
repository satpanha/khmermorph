"""Core logic: lexicon loading, validation and abstaining lookup."""

from __future__ import annotations

import json
import unicodedata
from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple

KHMER_RANGES = ((0x1780, 0x17FF), (0x19E0, 0x19FF))  # Khmer + Khmer Symbols blocks
EDGE_INVISIBLE = "\u200b\ufeff"  # zero-width space, BOM
RELATIONS = ("same", "spelling_variant", "encoding_variant")
STATUSES = ("accepted", "disputed", "unreviewed")
REQUIRED = ("surface", "canonical", "relation", "status", "source")
FIELDS = REQUIRED + ("reviewer", "notes")


def has_khmer(text: str) -> bool:
    return any(lo <= ord(ch) <= hi for ch in text for lo, hi in KHMER_RANGES)


def normalize_token(text: str) -> str:
    """Minimal, conservative cleanup: NFC, trim whitespace and edge ZWSP/BOM.

    Deliberately does NOT reorder characters or strip interior invisible
    characters. Fuller normalization and word segmentation are delegated to
    existing tools (see README, "Related work").
    """
    return unicodedata.normalize("NFC", text).strip().strip(EDGE_INVISIBLE).strip()


@dataclass
class Entry:
    surface: str
    canonical: str
    relation: str
    status: str
    source: str
    reviewer: str = ""
    notes: str = ""
    line: int = 0


class Lexicon:
    def __init__(self, entries: Iterable[Entry]):
        self.entries: List[Entry] = list(entries)
        self._index: Dict[str, List[Entry]] = {}
        for e in self.entries:
            self._index.setdefault(e.surface, []).append(e)

    @classmethod
    def from_jsonl(cls, path) -> "Lexicon":
        entries = []
        with open(path, encoding="utf-8") as fh:
            for n, raw in enumerate(fh, 1):
                raw = raw.strip()
                if not raw:
                    continue
                d = json.loads(raw)
                entries.append(Entry(line=n, **{k: d.get(k, "") for k in FIELDS}))
        return cls(entries)

    def __len__(self) -> int:
        return len(self.entries)

    def lookup(self, word: str, reviewed_only: bool = False) -> dict:
        """Return a status record. Never guesses: unknown stays unknown."""
        surface = normalize_token(word)
        if not surface or not has_khmer(surface):
            return {"surface": surface, "canonical": None, "status": "out_of_scope"}
        entries = self._index.get(surface, [])
        if reviewed_only:
            entries = [e for e in entries if e.status == "accepted"]
        if not entries:
            return {"surface": surface, "canonical": None, "status": "unknown"}
        candidates = sorted({e.canonical for e in entries})
        disputed = any(e.status == "disputed" for e in entries)
        if disputed or len(candidates) > 1:
            return {
                "surface": surface,
                "canonical": None,
                "status": "ambiguous",
                "candidates": candidates,
                "reason": "disputed" if disputed else "multiple_candidates",
            }
        e = entries[0]
        return {
            "surface": surface,
            "canonical": e.canonical,
            "status": "found" if e.canonical == surface else "variant",
            "relation": e.relation,
            "reviewed": all(x.status == "accepted" for x in entries),
            "source": e.source,
        }

    def validate(self) -> List[Tuple[str, int, str]]:
        """Return (level, line, message) tuples. level is 'error' or 'warning'."""
        problems: List[Tuple[str, int, str]] = []

        def add(level: str, e: Entry, msg: str) -> None:
            problems.append((level, e.line, msg))

        seen = set()
        for e in self.entries:
            for f in REQUIRED:
                if not getattr(e, f):
                    add("error", e, f"missing field: {f}")
            if e.relation and e.relation not in RELATIONS:
                add("error", e, f"unknown relation: {e.relation!r}")
            if e.status and e.status not in STATUSES:
                add("error", e, f"unknown status: {e.status!r}")
            if e.surface and e.surface != normalize_token(e.surface):
                add("error", e, "surface is not in normalized form")
            if e.canonical and e.canonical != normalize_token(e.canonical):
                add("error", e, "canonical is not in normalized form")
            if e.relation == "same" and e.surface != e.canonical:
                add("error", e, "relation 'same' requires surface == canonical")
            if (
                e.relation in ("spelling_variant", "encoding_variant")
                and e.surface == e.canonical
            ):
                add(
                    "error", e, f"relation {e.relation!r} requires surface != canonical"
                )
            if e.status == "accepted" and not e.reviewer:
                add("error", e, "accepted entry needs a reviewer")
            key = (e.surface, e.canonical)
            if key in seen:
                add("error", e, "duplicate entry")
            seen.add(key)

        for surface, es in self._index.items():
            live = {e.canonical for e in es if e.status != "disputed"}
            if len(live) > 1:
                add(
                    "error",
                    es[0],
                    f"conflicting canonicals for {surface!r}: mark as disputed or resolve",
                )

        same_forms = {e.surface for e in self.entries if e.relation == "same"}
        for e in self.entries:
            if e.status != "disputed" and e.canonical and e.canonical not in same_forms:
                add("warning", e, f"canonical {e.canonical!r} has no 'same' entry")
        return problems
