# KhmerMorph

**A reviewed Khmer spelling-variant lexicon, with search-ready exports and an honest measurement of whether it helps.**

> **Status: planning / pre-alpha.** Nothing in this repository is released yet. Sections marked *(planned)* describe the target for v0.1. Numbers marked **TBD** will come from experiments, not from this document.

---

## What works today (scaffold)

```bash
pip install -e .[dev]
pytest                                   # unit tests
khmermorph validate                      # lexicon rules
khmermorph lookup <word>                 # abstaining lookup
khmermorph export --format es-synonyms --output exports/synonyms_es.txt
python eval/ablation.py                  # harness, runs on synthetic toy data only
python tools/find_candidates.py corpus.txt --output candidates.csv
python pilot/agreement.py pilot/your_sheet.csv
```

The lexicon currently holds four **unreviewed seed entries** that only exercise the pipeline. They are not linguistic data. All real work (reviewers, sources, 2,000 entries, real test set) is still to do.

## What is this?

The same Khmer word can be written in more than one way: characters typed in a different order, an encoding mistake, or look-alike subscript letters. To a computer these are different words, so a search for one spelling misses documents that use the other.

KhmerMorph is a small, open, human-reviewed word list that maps those written forms to one **canonical form**, together with:

- a lookup function (Python and command line),
- files you can load into a search engine (Elasticsearch / OpenSearch synonym file, CSV),
- a written policy that defines what "canonical form" means for Khmer,
- a test set and a report that measure whether the idea actually improves search.

## What it is **not**

- Not a spell checker. It does not guess what you meant to type. A word that is not in the lexicon returns `unknown`.
- Not a tokenizer or word segmenter. Pair it with an existing one.
- Not a general-purpose stemmer or lemmatizer. Khmer has little productive inflection, and this project does not assume a lemmatizer is needed; v0.1 tests that question.
- Not a machine-learning model. v0.1 is a reviewed table plus a small program.

## How it works

```
Khmer text
   │
Unicode normalization + word segmentation   (reused from existing tools)
   │
for each word → look it up in the reviewed lexicon
   │
   ├─ found      → returns the word, marked "found"
   ├─ variant    → returns the canonical form, marked "variant"
   ├─ ambiguous  → more than one reviewed candidate; no guess is made
   ├─ out_of_scope → not Khmer (e.g. Latin text, numbers)
   └─ unknown    → not in the lexicon; no guess is made
```

## Quick start *(planned)*

```bash
pip install khmermorph      # not yet published
```

```python
from khmermorph import lookup

lookup("សិទិ្ធ")
# {"surface": "សិទិ្ធ", "canonical": "សិទ្ធិ", "status": "variant",
#  "relation": "encoding_variant", "reviewed": True}

lookup("blorptag")
# {"surface": "blorptag", "canonical": None, "status": "out_of_scope"}
```

*The Khmer example above is illustrative. Which spelling is canonical in each case is decided by the annotation guide and reviewers, not by this README.*

Command line:

```bash
khmermorph process input.txt --output result.jsonl
```

## Outputs

| Output | Path | For whom |
|---|---|---|
| Reviewed lexicon (source of truth) | `lexicon/lexicon_v0.1.jsonl` | everyone |
| Elasticsearch / OpenSearch synonym file | `exports/synonyms_es.txt` | search developers |
| CSV export | `exports/lexicon.csv` | spreadsheets, other tools |
| Python lookup + CLI | `khmermorph/` | Python developers |
| Annotation guide | `docs/annotation_guide.md` | contributors, linguists |
| Gold test set | `eval/gold_v0.1.jsonl` | researchers |
| Ablation report | `report/results.md` | everyone choosing a Khmer search setup |

### Lexicon entry format

```json
{
  "surface": "...",
  "canonical": "...",
  "relation": "spelling_variant",
  "status": "accepted",
  "source": "corpus-sample",
  "reviewer": "reviewer-1",
  "notes": ""
}
```

| Field | Meaning |
|---|---|
| `surface` | The written form as found in text |
| `canonical` | The standard form it maps to |
| `relation` | `same`, `spelling_variant`, `encoding_variant`, ... (full list in the annotation guide) |
| `status` | `accepted`, `disputed`, or `unreviewed` |
| `source` | Where the entry came from (every entry must have one) |
| `reviewer` | Who checked it |

### Using the search-engine export *(planned)*

`exports/synonyms_es.txt` contains one mapping per line:

```
<variant> => <canonical>
```

Load it with a synonym filter in Elasticsearch or OpenSearch, or alongside an existing Khmer analyzer. The exact setup instructions will be in `docs/search_engines.md`.

## Does it help? *(planned: results TBD)*

The v0.1 report compares these setups on a small Khmer retrieval test set, using BM25:

| Setup | Recall@5 | MRR |
|---|---|---|
| ICU syllable tokens | TBD | TBD |
| Word segmentation | TBD | TBD |
| + character-order correction | TBD | TBD |
| + KhmerMorph canonical lexicon | TBD | TBD |
| + stop words | TBD | TBD |

If the lexicon adds little, the report will say so. A negative result is still a result.

Reproduce every number in the report:

```bash
python eval/ablation.py
```

## Repository layout *(planned)*

```
khmermorph/
├── README.md
├── LICENSE                     # code license
├── LICENSE-DATA                # data license
├── CITATION.cff
├── CONTRIBUTING.md
├── lexicon/
│   ├── lexicon_v0.1.jsonl
│   └── SOURCES.md              # source and license of every entry
├── exports/
├── khmermorph/                 # lookup + adapters to existing tools
├── eval/
│   ├── gold_v0.1.jsonl
│   └── ablation.py
├── docs/
│   └── annotation_guide.md
├── report/
│   └── results.md
└── tests/
```

## How the lexicon is built

- Entries are chosen by how often a variant actually appears in real Khmer text, so a small lexicon covers as much real usage as possible.
- Every entry records its source and reviewer.
- Each entry is validated by someone fluent in Khmer. Disputed cases are kept and marked `disputed`, not hidden.
- Khmer prefixes and infixes are **not** stripped automatically. A relation is only added when its linguistic function has been validated.
- Cases that need a policy decision (for example, look-alike subscript letters) are documented in the annotation guide.

## Limitations

- **Partial coverage.** With about 2,000 entries, many words in real text will return `unknown`. Coverage is reported alongside accuracy.
- **Most words map to themselves.** Khmer has little inflection, so the value is in variants and the honest `unknown`.
- **Depends on other tools.** Results depend on the segmenter and normalizer you pair it with.
- **Formal vs. colloquial text.** The first release will be tested on a limited range of text; the report states which.

## Related work and what is reused

KhmerMorph is meant to complement existing Khmer tools, not replace them. Planned reuse is subject to checking each tool's license.

- Existing Khmer tokenizers and normalizers (for example khmer-nltk, khmer-tokenizer, khmercut).
- The Khmer analysis plugin for Elasticsearch (khmerlang), which provides a tokenizer, character-order correction, number, stop-word and synonym filters.
- Published Khmer NLP work, including the Khmer tokenization and POS corpus by Kaing et al. (2021), the khPOS corpus, the KSW stop-word dictionary, and Khmer word-search and normalization work by Buoy et al.

What KhmerMorph adds: a **reviewed, sourced variant lexicon**, a **written canonical-form policy**, and a **measured ablation** of which preprocessing steps help Khmer retrieval.

## Licensing *(to be confirmed after the source audit)*

- Code: Apache-2.0 or MIT (proposed).
- Lexicon and gold set: CC BY 4.0 (proposed).
- Data from non-commercial sources (for example, some existing Khmer corpora) will **not** be copied into the lexicon. Every source and its license is listed in `lexicon/SOURCES.md`.

## Roadmap

| Version | Focus |
|---|---|
| v0.1 | Lexicon, canonical-form policy, lookup, search-engine export, gold set, ablation report |
| v0.2 | Word families and compounds, guided by v0.1 errors |
| v0.3 | Contextual model experiment, only if the data justifies it |
| Later | REST API, larger annotated corpus, stemmer experiments approved by linguists |

## Contributing

Native Khmer speakers, linguists and students are welcome. See `CONTRIBUTING.md` for the entry template and the review process. Start with entries marked `unreviewed`, or propose a new one with a source.

## Citation

A `CITATION.cff` file will be added with the first release. Until then, please link to this repository.

## Acknowledgements

*To be filled in: reviewers, institutions, and funders.*
- The [Khmer Lexicon Dataset](https://huggingface.co/datasets/khopilot/khmer-lexicon) by khopilot (CC BY 4.0), used as a reference word list. See `NOTICE.md`.
