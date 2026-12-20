"""Use khopilot/khmer-lexicon as a REFERENCE word list (not as a source of entries).

The dataset is gated on Hugging Face. Log in first:   huggingface-cli login
Install the optional dependency:                       pip install -e .[hf]

Subcommands
  annotate      mark which forms of each candidate group are known headwords
  variants      find groups of look-alike forms INSIDE the word list
  audit-sample  draw a seeded random sample for a Khmer reviewer to check
  audit-score   turn the reviewed sample into an error rate with a 95% interval

Word-list membership is evidence for a reviewer, never a decision.
Do not commit the dataset to this repository (gated; see NOTICE.md).
"""

from __future__ import annotations

import argparse
import csv
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from khmermorph.core import has_khmer, normalize_token  # noqa: E402
from find_candidates import fold  # noqa: E402

REPO = "khopilot/khmer-lexicon"


# ---------- loading ----------
def clean_words(raw):
    """Normalize, keep Khmer-containing entries, de-duplicate, keep a stable order."""
    seen, out = set(), []
    for w in raw:
        w = normalize_token(str(w))
        if w and has_khmer(w) and w not in seen:
            seen.add(w)
            out.append(w)
    return out


def read_local(path, column):
    p = Path(path)
    if p.suffix == ".txt":
        return p.read_text(encoding="utf-8").splitlines()
    if p.suffix == ".csv":
        with open(p, encoding="utf-8-sig", newline="") as fh:
            return [r[column] for r in csv.DictReader(fh)]
    if p.suffix == ".parquet":
        import pandas as pd  # optional

        return pd.read_parquet(p)[column].tolist()
    sys.exit(f"unsupported local file type: {p.suffix}")


def load_words(local=None, data_file=None, column="word", repo=REPO):
    if local:
        return clean_words(read_local(local, column))
    try:
        from datasets import load_dataset
    except ImportError:
        sys.exit(
            "Missing optional dependency. Run: pip install datasets  (then: huggingface-cli login)"
        )
    kwargs = {"data_files": data_file} if data_file else {}
    ds = load_dataset(
        repo, **kwargs
    )  # gated: requires login and accepting the dataset conditions
    raw = []
    for split in ds.values():
        if column not in split.column_names:
            sys.exit(
                f"column {column!r} not found; available columns: {split.column_names}. "
                "Try --data-file words.parquet or --column <name>."
            )
        raw += split[column]
    return clean_words(raw)


# ---------- logic ----------
def parse_forms(cell):
    """'form:count | form:count' -> {'form': count}"""
    out = {}
    for part in cell.split(" | "):
        if part.strip():
            form, _, n = part.rpartition(":")
            out[form] = int(n) if n.isdigit() else 0
    return out


def annotate_rows(rows, wordset):
    out = []
    for r in rows:
        forms = parse_forms(r["forms_with_counts"])
        known = [f for f in forms if f in wordset]
        r = dict(r)
        r["known_headwords"] = " | ".join(known)
        r["n_known"] = len(known)
        out.append(r)
    return out


def variant_groups(words):
    groups = {}
    for w in words:
        groups.setdefault(fold(w), []).append(w)
    return sorted(
        (g for g in groups.values() if len(g) >= 2), key=lambda g: (-len(g), g)
    )


def audit_sample(words, n, seed):
    return random.Random(seed).sample(sorted(words), min(n, len(words)))


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (centre - half, centre + half)


def score_audit(rows):
    v = [r["verdict"].strip().lower() for r in rows]
    c, i, u = v.count("correct"), v.count("incorrect"), v.count("unsure")
    n = c + i
    lo, hi = wilson(i, n)
    return {
        "correct": c,
        "incorrect": i,
        "unsure": u,
        "error_rate": i / n if n else float("nan"),
        "ci95": (lo, hi),
    }


# ---------- CLI ----------
def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--local", help="local .txt/.csv/.parquet word list instead of Hugging Face"
    )
    ap.add_argument(
        "--data-file", help="file inside the dataset repo, e.g. words.parquet"
    )
    ap.add_argument("--column", default="word")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("annotate")
    s.add_argument("--candidates", required=True)
    s.add_argument("--output", required=True)
    s = sub.add_parser("variants")
    s.add_argument("--output", required=True)
    s = sub.add_parser("audit-sample")
    s.add_argument("--n", type=int, default=100)
    s.add_argument("--seed", type=int, default=1)
    s.add_argument("--output", required=True)
    s = sub.add_parser("audit-score")
    s.add_argument("file")
    a = ap.parse_args(argv)

    if a.cmd == "audit-score":
        with open(a.file, encoding="utf-8-sig", newline="") as fh:
            res = score_audit(list(csv.DictReader(fh)))
        print(
            f"correct={res['correct']} incorrect={res['incorrect']} unsure={res['unsure']}"
        )
        print(
            f"error rate: {res['error_rate']:.1%}  (95% interval {res['ci95'][0]:.1%} to {res['ci95'][1]:.1%})"
        )
        return 0

    words = load_words(a.local, a.data_file, a.column)
    print(f"{len(words)} unique Khmer headwords loaded", file=sys.stderr)
    wordset = set(words)

    if a.cmd == "annotate":
        with open(a.candidates, encoding="utf-8-sig", newline="") as fh:
            rd = csv.DictReader(fh)
            rows, fields = list(rd), rd.fieldnames
        with open(a.output, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields + ["known_headwords", "n_known"])
            w.writeheader()
            w.writerows(annotate_rows(rows, wordset))
    elif a.cmd == "variants":
        groups = variant_groups(words)
        with open(a.output, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(
                ["group", "forms", "decision_canonical", "decision_relation", "notes"]
            )
            for i, g in enumerate(groups, 1):
                w.writerow([i, " | ".join(g), "", "", ""])
        print(f"{len(groups)} look-alike groups inside the word list", file=sys.stderr)
    elif a.cmd == "audit-sample":
        with open(a.output, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(
                ["word", "verdict", "notes"]
            )  # verdict: correct / incorrect / unsure
            for word in audit_sample(words, a.n, a.seed):
                w.writerow([word, "", ""])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
