# Third-party material and credits

## Khmer Lexicon Dataset (khopilot/khmer-lexicon)

- **Creator:** khopilot on Hugging Face (the dataset card names "Khmer NLP Community" as author)
- **Title and version:** Khmer Lexicon Dataset, v1.0.0 (card last updated 2025-08-19)
- **Source:** https://huggingface.co/datasets/khopilot/khmer-lexicon
- **License:** CC BY 4.0, as stated on the dataset card: https://creativecommons.org/licenses/by/4.0/
- **How this project uses it:** as a **reference word list only** (checking whether a candidate form is a known headword, and sampling it to estimate its error rate). No entries are copied into this repository's lexicon files, and the data is **not redistributed here**. The dataset is gated: obtain it from Hugging Face and accept its conditions yourself.
- **Changes:** none to the dataset itself. If entries are ever copied or adapted into this project's lexicon, this notice must be updated to say what was changed.
- **Disclaimers:** the dataset is provided by its creator under the license's terms. This project is not endorsed by the creator. The dataset card does not document where its content came from, so treat it as unverified until that is confirmed.

Suggested reference (adapted from the card; its URL contained a placeholder):

```bibtex
@dataset{khmer_lexicon_2025,
  title     = {Khmer Lexicon: A Comprehensive Linguistic Dataset},
  author    = {{Khmer NLP Community} and khopilot},
  year      = {2025},
  publisher = {Hugging Face},
  url       = {https://huggingface.co/datasets/khopilot/khmer-lexicon}
}
```
