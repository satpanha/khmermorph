"""Frequency-driven candidate finder.

Reads a text file (tokens separated by whitespace; segment first with a real
segmenter) and lists groups of different written forms that contain the same
characters. This is a CANDIDATE GENERATOR ONLY: reviewers decide whether a
group is a real variant set and which form is canonical.

Folding rules used for grouping (heuristics, not linguistic claims):
  1. NFC + edge cleanup
  2. coeng+DA is folded to coeng+TA (look-alike subscripts)
  3. characters are sorted, so character-order variants group together
     (false positives are expected; reviewers filter them)
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from khmermorph.core import has_khmer, normalize_token  # noqa: E402


def fold(token: str) -> str:
    t = normalize_token(token).replace("\u17d2\u178a", "\u17d2\u178f")
    return "".join(sorted(t))


def find_groups(tokens, min_count=2):
    counts = Counter(
        t for t in (normalize_token(x) for x in tokens) if t and has_khmer(t)
    )
    groups = defaultdict(Counter)
    for tok, n in counts.items():
        groups[fold(tok)][tok] = n
    rows = []
    for forms in groups.values():
        if len(forms) >= 2 and sum(forms.values()) >= min_count:
            rows.append(forms)
    rows.sort(key=lambda f: -sum(f.values()))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("corpus")
    ap.add_argument("--min-count", type=int, default=2)
    ap.add_argument("--output")
    a = ap.parse_args(argv)
    tokens = Path(a.corpus).read_text(encoding="utf-8").split()
    rows = find_groups(tokens, a.min_count)
    out = (
        open(a.output, "w", encoding="utf-8-sig", newline="")
        if a.output
        else sys.stdout
    )
    w = csv.writer(out)
    w.writerow(
        [
            "group",
            "total_count",
            "forms_with_counts",
            "decision_canonical",
            "decision_relation",
            "notes",
        ]
    )
    for i, forms in enumerate(rows, 1):
        desc = " | ".join(f"{f}:{n}" for f, n in forms.most_common())
        w.writerow([i, sum(forms.values()), desc, "", "", ""])
    if a.output:
        out.close()
    print(f"{len(rows)} candidate groups", file=sys.stderr)


if __name__ == "__main__":
    main()
