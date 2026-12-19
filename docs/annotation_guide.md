# Annotation guide (DRAFT v0)

This guide defines the current proposal process. It is a draft: the policy questions below remain open and must be settled with Khmer reviewers during the pilot (Gate G1). Do not treat any example in this repository as a decided spelling.

## 1. Terms

- **surface**: the written form as found in text (after minimal cleanup).
- **canonical**: the single written form this project treats as the standard for that word.
- **relation**: how `surface` relates to `canonical`.

| relation | meaning |
|---|---|
| `same` | surface is already the canonical form |
| `spelling_variant` | a different accepted or common spelling of the same word |
| `encoding_variant` | the same word typed with characters in a non-standard order or with an encoding mistake |

Other relations (derivation, compound, reduplication) are out of scope for v0.1.

## 2. Status

- `accepted`: checked by a Khmer-fluent reviewer; the `reviewer` field is required.
- `unreviewed`: proposed, not yet checked. The default synonym export excludes it.
- `disputed`: reviewers disagree. Lookup returns `ambiguous`; synonym export excludes it.

## 3. Rules

1. Every entry has a `source` ID listed in `lexicon/SOURCES.md`.
2. Do not strip prefixes, infixes, or other affixes unless their linguistic function has been validated.
3. When unsure, mark the entry `disputed` or leave it out. A missing entry costs coverage; a wrong entry costs trust.
4. Do not copy entries from sources whose terms prohibit the intended use. Check rights before using any dictionary or word list; unclear rights are `UNKNOWN` / `NEEDS REVIEW`.
5. Membership in an external word list (for example `khopilot/khmer-lexicon`) is evidence for a reviewer, not a decision. Such lists can contain errors; sample and measure before relying on them.

## 4. Open policy questions (decide in the pilot)

1. Which authority decides the canonical form (a published dictionary, the Royal Academy's guidance, or reviewer consensus)? Check each source's rights.
2. Look-alike subscript letters (for example TA vs DA after a subscript marker): which form is canonical, and is the other a variant or an error?
3. Zero-width characters (ZWSP, ZWNJ, ZWJ): when are they meaningful and when are they noise?
4. Loanword spellings and transliterated names.
5. Colloquial vs formal spellings: variants, or out of scope?

## 5. Pilot protocol (Gate G1)

1. Generate candidate groups from a tokenized text file with `python tools/find_candidates.py corpus.txt --output candidates.csv`, or select words by hand. The grouping is heuristic and requires review.
2. Copy `pilot/pilot_sheet_template.csv` to a new file and fill its `surface` column.
3. Two annotators independently fill `a1_canonical`, `a1_relation`, `a2_canonical`, and `a2_relation` for the same rows. The agreement script expects these exact column names and a `surface` column.
4. Run `python pilot/agreement.py path/to/your_sheet.csv` to report exact-match agreement and relation Cohen's kappa.
5. Discuss disagreements, update this guide, and repeat if agreement is poor. Set any acceptance threshold with reviewers; the script does not impose one.

The template and agreement utility are pilot materials, not evidence that a pilot has been completed or that any entries have been accepted.
