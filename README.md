# KhmerMorph

[![CI](https://github.com/TODO(GITHUB_OWNER)/khmermorph/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TODO(GITHUB_OWNER)/khmermorph/actions/workflows/ci.yml)

**Project health:** [Contributing](CONTRIBUTING.md) · [Code of Conduct](CODE_OF_CONDUCT.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md)

KhmerMorph is a small Python package for looking up Khmer written forms in a local lexicon. It normalizes a token conservatively, then returns a known form, a mapped variant, an ambiguous result, or an abstaining result when it cannot decide.

The repository is pre-alpha. Its committed lexicon contains four seed examples for exercising the software; they are marked unreviewed or disputed and are not a reviewed Khmer resource. The project has no published package release, real-world evaluation set, or demonstrated linguistic accuracy.

## Scope

KhmerMorph currently provides:

- A JSONL lexicon loader, structural validation, and exact surface-form lookup.
- Conservative NFC normalization and removal of whitespace and zero-width space/BOM characters at token edges.
- Python and command-line lookup, plus processing of whitespace-separated tokens supplied by the caller.
- CSV and Elasticsearch/OpenSearch-style synonym-rule exports.
- Candidate grouping and a small synthetic retrieval harness for development.

KhmerMorph does not tokenize or segment Khmer text, correct arbitrary spelling, reorder characters, infer unknown forms, or provide a complete spell checker, stemmer, lemmatizer, or general NLP framework. Candidate groups are heuristics for human review, not linguistic decisions. The annotation policy in `docs/annotation_guide.md` is still a draft.

## Requirements and installation

Python 3.9 or later is required. From a repository checkout, install the package in editable mode:

```console
python -m pip install -e .
```

To install the development dependency used by the tests:

```console
python -m pip install -e ".[dev]"
```

The default lexicon path points to `lexicon/lexicon_v0.1.jsonl` in the repository layout. The lexicon is not bundled into the built wheel, so use a checkout for the default data or provide an explicit lexicon path. `KHMERMORPH_LEXICON` can also point the Python convenience API to a JSONL file.

## Python API

The convenience function loads the default repository lexicon on first use:

```python
from khmermorph import lookup

result = lookup("Facebook")
print(result)
# {'surface': 'Facebook', 'canonical': None, 'status': 'out_of_scope'}
```

For explicit data and a self-contained example, construct a `Lexicon` directly. This example illustrates the API only; it does not add or endorse a real Khmer spelling decision:

```python
from khmermorph import Lexicon
from khmermorph.core import Entry

lexicon = Lexicon([
    Entry(
        surface="FORM_VARIANT",
        canonical="CANONICAL_FORM",
        relation="spelling_variant",
        status="accepted",
        source="example-source",
        reviewer="reviewer-id",
    )
])

print(lexicon.lookup("FORM_VARIANT"))
# status: 'variant', canonical: 'CANONICAL_FORM'
```

`lookup` returns a dictionary. Statuses are:

| Status | Meaning |
|---|---|
| `found` | A lexicon entry maps the surface to itself. |
| `variant` | One unambiguous entry maps the surface to a canonical form. |
| `ambiguous` | The entry is disputed or has multiple candidate canonical forms; no canonical form is returned. |
| `unknown` | The Khmer-containing surface is not in the applicable lexicon entries. |
| `out_of_scope` | The normalized value is empty or contains no character in the Khmer Unicode ranges handled by this package. |

By default, lookup considers all statuses, including unreviewed entries. Pass `reviewed_only=True` to `lookup` or `Lexicon.lookup` to consider only `accepted` entries. `reviewed` is true only when all matching entries are accepted. In all cases the lookup is exact after the limited normalization described above; it does not search for approximate matches.

## Lexicon format

The source lexicon is newline-delimited JSON at `lexicon/lexicon_v0.1.jsonl`, with one object per entry:

```json
{"surface":"...","canonical":"...","relation":"spelling_variant","status":"unreviewed","source":"source-id","reviewer":"","notes":""}
```

Required fields are `surface`, `canonical`, `relation`, `status`, and `source`. `reviewer` and `notes` are optional in the loader but are included in project records. Supported relations are `same`, `spelling_variant`, and `encoding_variant`. Supported statuses are `accepted`, `unreviewed`, and `disputed`. Accepted entries require a reviewer. See `docs/annotation_guide.md` for the draft annotation policy and `lexicon/SOURCES.md` for recorded source IDs.

Validation checks required values, field values, normalization, relation consistency, duplicate pairs, conflicting canonicals, and whether a canonical form has a `same` entry. The last condition is a warning; validation does not verify linguistic correctness, source permissions, or authorship.

## Command-line use

After installation from a checkout, the `khmermorph` command is available. The global `--lexicon` option can select another JSONL file:

```console
khmermorph --lexicon lexicon/lexicon_v0.1.jsonl lookup "ážŸáž·áž‘áŸ’áž’áž·"
khmermorph --lexicon lexicon/lexicon_v0.1.jsonl lookup --reviewed-only "ážŸáž·áž‘áŸ’áž’áž·"
khmermorph --lexicon lexicon/lexicon_v0.1.jsonl validate
```

The example word is present as an unreviewed seed entry, so it is a software demonstration, not a recommendation about spelling. `--reviewed-only` excludes it.

`process` reads UTF-8 text and splits each line on whitespace. Input must already be tokenized or segmented; output is one JSON object per token, with line and token position:

```console
khmermorph process input.txt --output results.jsonl
```

To use a non-default lexicon, place `--lexicon path/to/lexicon.jsonl` before the subcommand. `validate` exits nonzero if it finds errors; warnings alone do not make it fail.

## Validation and exports

Validate the checked-in lexicon with:

```console
khmermorph validate
```

Create exports with:

```console
khmermorph export --format csv --output lexicon-export.csv
khmermorph export --format es-synonyms --output synonyms-export.txt
```

CSV includes all lexicon entries. The synonym export omits `same` and `disputed` entries and includes only `accepted` entries by default. `--include-unreviewed` also includes unreviewed entries and marks the output as not for production; disputed entries remain excluded. These are text exports, not a tested search-engine integration or a complete Khmer analyzer configuration.

## Tests and evaluation

Run the test suite from the repository root:

```console
python -m pytest
```

Run the ablation harness:

```console
python eval/ablation.py
```

The harness uses only the committed files in `eval/toy/`. Its synthetic passages, queries, and judgments exercise program behavior; they are not representative real-world data, a benchmark, or evidence of retrieval quality. The planned external adapters print `TBD`. No real-world evaluation results are currently available.

Additional utilities include `python tools/find_candidates.py --help` for heuristic candidate grouping and `python pilot/agreement.py path/to/your_sheet.csv` to score a completed sheet using the documented column schema. Candidate grouping is not a substitute for Khmer review. The Hugging Face word-list workflow in `tools/check_wordlist.py` has a separate optional dependency and gated external data requirements; see its module help and `NOTICE.md` before use. The external dataset is not part of this repository.

## Project status and roadmap

The package is version `0.0.1` in `pyproject.toml` and is not yet published on PyPI. The current code supports lookup, validation, basic exports, and experimental utilities described above. There are no accepted entries in the committed lexicon, no agreed final canonical-form policy, and no real-world evaluation results. Items such as broader annotation, a reviewed lexicon, external analyzer integrations, or model experiments are future work and should not be treated as implemented features.

## Data and software licensing

The repository includes an existing MIT `LICENSE`; its intended code scope remains to be confirmed. `LICENSE-DATA` records the project’s intended CC BY 4.0 terms for lexicon/ and eval/ while noting that source-specific provenance and permissions still require review. Read it alongside [the data provenance audit](docs/data_provenance_audit.md): the audit records unresolved authorship and redistribution questions for the lexicon examples, `audit.csv`, and toy evaluation data. Do not assume that the MIT file establishes redistribution rights for those datasets. `NOTICE.md` reports the terms of a gated third-party reference lexicon; the referenced dataset is not included here, and its underlying content provenance remains unverified. Confirm applicable terms and attribution before using that source.

No separate license for project data or documentation is currently declared. The upstream license statement and claims about reference-only use are repository documentation, not independent verification. Project owners should clarify the intended scope of the MIT license and confirm provenance and data terms before redistribution.

## Contributing

Read `CONTRIBUTING.md` and the draft `docs/annotation_guide.md` before proposing changes. New lexicon records need a source ID recorded in `lexicon/SOURCES.md`; source visibility alone does not establish permission to redistribute its contents. The current seed entries are pipeline fixtures, not reviewed spelling recommendations.


