# Annotation guide (DRAFT v0)

This guide defines how entries are decided. It is a draft: the **policy questions below are open** and must be settled with Khmer reviewers during the pilot (Gate G1). Do not treat any example in this repository as a decided spelling.

## 1. Terms
- **surface**: the written form as found in text (after minimal cleanup).
- **canonical**: the single written form this project treats as the standard for that word.
- **relation**: how `surface` relates to `canonical`.

| relation | meaning |
|---|---|
| `same` | surface is already the canonical form |
| `spelling_variant` | a different accepted or common spelling of the same word |
| `encoding_variant` | the same word typed with characters in a non-standard order or with an encoding mistake |

More relations (derivation, compound, reduplication) are **out of scope for v0.1**.

## 2. Status
- `accepted`: checked by a Khmer-fluent reviewer (reviewer name required).
- `unreviewed`: proposed, not yet checked. Never exported by default.
- `disputed`: reviewers disagree. Kept in the lexicon, never exported; lookup returns `ambiguous`.

## 3. Rules
1. Every entry has a `source`, listed in `lexicon/SOURCES.md`.
2. Do not strip prefixes, infixes or other affixes unless their linguistic function has been validated.
3. When unsure, mark the entry `disputed` or leave it out. A missing entry costs coverage; a wrong entry costs trust.
4. Do not copy entries from non-commercial datasets.
5. Membership in an external word list (for example `khopilot/khmer-lexicon`) is evidence for the reviewer, not a decision. Such lists can contain errors; sample and measure before relying on them.

## 4. Open policy questions (decide in the pilot)
1. Which authority decides the canonical form (a published dictionary, the Royal Academy's guidance, or reviewer consensus)? Check each source's rights.
2. Look-alike subscript letters (for example TA vs DA after a subscript marker): which form is canonical, and is the other a variant or an error?
3. Zero-width characters (ZWSP, ZWNJ, ZWJ): when are they meaningful and when are they noise?
4. Loanword spellings and transliterated names.
5. Colloquial vs formal spellings: variants, or out of scope?

## 5. Pilot protocol (Gate G1)
1. Generate candidates from real text with `tools/find_candidates.py`, or pick 200 words by hand.
2. Copy `pilot/pilot_sheet_template.csv` and fill `surface` for each word.
3. Two annotators fill their own `canonical` and `relation` columns **independently**.
4. Run `python pilot/agreement.py your_sheet.csv`.
5. Discuss disagreements, update this guide, and repeat if agreement is poor.
