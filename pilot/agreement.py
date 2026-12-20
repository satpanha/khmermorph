"""Agreement between two annotators on the pilot sheet (Gate G1).

Expected CSV columns: surface, a1_canonical, a1_relation, a2_canonical, a2_relation
Reports exact-match agreement on canonical form and on relation, and Cohen's
kappa on relation (a categorical label). Kappa is not used for canonical strings.
"""

from __future__ import annotations

import csv
import sys
from collections import Counter


def cohens_kappa(a, b):
    n = len(a)
    if n == 0:
        return float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum((ca[label] / n) * (cb[label] / n) for label in set(ca) | set(cb))
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def agreement(rows):
    n = len(rows)
    canon = sum(r["a1_canonical"] == r["a2_canonical"] for r in rows) / n
    rel = sum(r["a1_relation"] == r["a2_relation"] for r in rows) / n
    kappa = cohens_kappa(
        [r["a1_relation"] for r in rows], [r["a2_relation"] for r in rows]
    )
    return {
        "n": n,
        "canonical_exact": canon,
        "relation_exact": rel,
        "relation_kappa": kappa,
    }


def main(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = [
            r
            for r in csv.DictReader(fh)
            if r.get("a1_canonical") is not None and r["a1_relation"]
        ]
    res = agreement(rows)
    print(f"items: {res['n']}")
    print(f"canonical exact-match agreement: {res['canonical_exact']:.2%}")
    print(f"relation exact-match agreement:  {res['relation_exact']:.2%}")
    print(f"relation Cohen's kappa:          {res['relation_kappa']:.3f}")
    print(
        "Decide the Gate G1 threshold with your reviewers after reading these numbers."
    )


if __name__ == "__main__":
    main(sys.argv[1])
