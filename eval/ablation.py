"""Ablation harness: how much does each preprocessing step change BM25 retrieval?

Usage:  python eval/ablation.py [--data eval/toy] [--reviewed-only] [--k 5]

Implemented steps use only this package. Steps that need external tools
(ICU syllables, word segmentation, character-order fix) are listed in ADAPTERS
as planned hooks.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from khmermorph import Lexicon, default_lexicon_path, normalize_token  # noqa: E402

ADAPTERS = [
    "ICU syllable tokens (planned)",
    "word segmentation (planned)",
    "character-order correction (planned)",
]


def read_jsonl(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def bm25_rank(docs, query, k1=1.2, b=0.75):
    """Rank only documents that match at least one query term (lexical retrieval)."""
    n = len(docs)
    avgdl = sum(len(d) for d in docs.values()) / n
    df = Counter()
    for d in docs.values():
        df.update(set(d))
    scores = {}
    for pid, d in docs.items():
        tf = Counter(d)
        s = 0.0
        for t in set(query):
            if t in tf:
                idf = math.log(1 + (n - df[t] + 0.5) / (df[t] + 0.5))
                s += (
                    idf * tf[t] * (k1 + 1) / (tf[t] + k1 * (1 - b + b * len(d) / avgdl))
                )
        if s > 0:
            scores[pid] = s
    return sorted(scores, key=lambda p: (-scores[p], p))


def recall_at_k(ranked, relevant, k):
    return len(set(ranked[:k]) & relevant) / len(relevant) if relevant else 0.0


def reciprocal_rank(ranked, relevant):
    for i, p in enumerate(ranked, 1):
        if p in relevant:
            return 1.0 / i
    return 0.0


def build_analyzers(lex, stopwords, reviewed_only):
    def raw(text):
        return text.split()

    def cleaned(text):
        return [t for t in (normalize_token(x) for x in text.split()) if t]

    def canonical(text):
        out = []
        for t in cleaned(text):
            r = lex.lookup(t, reviewed_only=reviewed_only)
            out.append(r["canonical"] if r["status"] in ("found", "variant") else t)
        return out

    def stop(text):
        return [t for t in canonical(text) if t not in stopwords]

    return [
        ("raw whitespace tokens", raw),
        ("+ token cleanup", cleaned),
        ("+ canonical lexicon", canonical),
        ("+ stop words", stop),
    ]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "eval" / "toy"))
    ap.add_argument("--lexicon", default=str(default_lexicon_path()))
    ap.add_argument("--reviewed-only", action="store_true")
    ap.add_argument("--k", type=int, default=5)
    a = ap.parse_args(argv)

    data = Path(a.data)
    passages = read_jsonl(data / "passages.jsonl")
    queries = read_jsonl(data / "queries.jsonl")
    rel = defaultdict(set)
    for j in read_jsonl(data / "judgments.jsonl"):
        if j.get("relevance", 1) > 0:
            rel[j["query_id"]].add(j["passage_id"])
    sw_path = data / "stopwords.txt"
    stopwords = (
        set(sw_path.read_text(encoding="utf-8").split()) if sw_path.exists() else set()
    )
    lex = Lexicon.from_jsonl(a.lexicon)

    print(f"| Setup | Recall@{a.k} | MRR |\n|---|---|---|")
    for name, fn in build_analyzers(lex, stopwords, a.reviewed_only):
        docs = {p["id"]: fn(p["text"]) for p in passages}
        recs, rrs = [], []
        for q in queries:
            ranked = bm25_rank(docs, fn(q["text"]))
            recs.append(recall_at_k(ranked, rel[q["id"]], a.k))
            rrs.append(reciprocal_rank(ranked, rel[q["id"]]))
        print(f"| {name} | {sum(recs) / len(recs):.2f} | {sum(rrs) / len(rrs):.2f} |")
    for name in ADAPTERS:
        print(f"| {name} | TBD | TBD |")
    if "toy" in str(data):
        print("\nTOY DATA: this only checks that the harness runs. It is not a result.")


if __name__ == "__main__":
    main()
