# Contributing

KhmerMorph is pre-alpha. Contributions to the code, documentation, and annotation process are welcome. The committed lexicon entries are seed fixtures, not reviewed linguistic recommendations.

## Propose a lexicon entry

Add one JSON object per line to `lexicon/lexicon_v0.1.jsonl`:

```json
{"surface":"...","canonical":"...","relation":"spelling_variant","status":"unreviewed","source":"your-source-id","reviewer":"","notes":""}
```

- Use `unreviewed` for proposed entries. Only mark an entry `accepted` after a Khmer-fluent reviewer checks it and the reviewer field is recorded.
- Use one of the implemented relations: `same`, `spelling_variant`, or `encoding_variant`.
- Add the source ID and its available provenance and license information to `lexicon/SOURCES.md`. Do not assume public availability grants redistribution rights. If the source terms or origin are unclear, mark them `UNKNOWN` or `NEEDS REVIEW` and do not copy its data until resolved.
- Read `docs/annotation_guide.md`; its policy questions remain open and examples are not final spelling decisions.

## Before opening a pull request

From the repository root, install development dependencies and run the checks:

```console
python -m pip install -e ".[dev]"
python -m pytest
khmermorph validate
```

Validation checks the data's structure and internal consistency. It does not establish linguistic correctness, provenance, or redistribution rights. Keep changes to code, documentation, and data provenance clearly identified in the pull request description.
