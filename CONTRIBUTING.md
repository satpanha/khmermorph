# Contributing

Native Khmer speakers, linguists and students are welcome.

## Propose an entry
Add one JSON object per line to `lexicon/lexicon_v0.1.jsonl`:

```json
{"surface": "...", "canonical": "...", "relation": "spelling_variant", "status": "unreviewed", "source": "your-source-id", "reviewer": "", "notes": ""}
```

Rules:
- Set `status` to `unreviewed`. Only a reviewer changes it to `accepted` and fills `reviewer`.
- Add your `source` to `lexicon/SOURCES.md` with its license.
- Read `docs/annotation_guide.md` first.

## Before opening a pull request
```bash
pip install -e .[dev]
pytest
khmermorph validate
```
A reviewer will accept, request changes or reject the entry, with a reason.
