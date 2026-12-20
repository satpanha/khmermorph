"""Command line interface."""

from __future__ import annotations

import argparse
import json
import sys

from .api import default_lexicon_path
from .core import Lexicon
from .exports import write_csv, write_synonyms


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="khmermorph", description="Khmer variant lexicon (pre-alpha)"
    )
    p.add_argument(
        "--lexicon",
        help="path to lexicon JSONL (default: repo lexicon/lexicon_v0.1.jsonl)",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("lookup", help="look up one word")
    s.add_argument("word")
    s.add_argument("--reviewed-only", action="store_true")

    s = sub.add_parser(
        "process",
        help="look up every whitespace-separated token in a text file (text must be pre-segmented)",
    )
    s.add_argument("input")
    s.add_argument("--output", help="JSONL output path (default: stdout)")
    s.add_argument("--reviewed-only", action="store_true")

    sub.add_parser("validate", help="check lexicon rules")

    s = sub.add_parser("export", help="write a search-engine or CSV export")
    s.add_argument("--format", choices=["es-synonyms", "csv"], required=True)
    s.add_argument("--output", required=True)
    s.add_argument("--include-unreviewed", action="store_true")

    a = p.parse_args(argv)
    lex = Lexicon.from_jsonl(a.lexicon or default_lexicon_path())

    if a.cmd == "lookup":
        print(json.dumps(lex.lookup(a.word, a.reviewed_only), ensure_ascii=False))
        return 0

    if a.cmd == "process":
        out = open(a.output, "w", encoding="utf-8") if a.output else sys.stdout
        with open(a.input, encoding="utf-8") as fh:
            for ln, line in enumerate(fh, 1):
                for pos, tok in enumerate(line.split()):
                    rec = lex.lookup(tok, a.reviewed_only)
                    rec.update({"line": ln, "position": pos})
                    out.write(json.dumps(rec, ensure_ascii=False) + "\n")
        if a.output:
            out.close()
        return 0

    if a.cmd == "validate":
        problems = lex.validate()
        for level, line, msg in problems:
            print(f"{level.upper()} line {line}: {msg}")
        errors = sum(1 for lv, _, _ in problems if lv == "error")
        print(f"{len(lex)} entries, {errors} errors, {len(problems) - errors} warnings")
        return 1 if errors else 0

    if a.cmd == "export":
        if a.format == "es-synonyms":
            n = write_synonyms(lex, a.output, a.include_unreviewed)
        else:
            n = write_csv(lex, a.output)
        print(f"wrote {n} rows to {a.output}")
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
