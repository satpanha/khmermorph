import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "eval"))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "pilot"))

import ablation  # noqa: E402
import find_candidates  # noqa: E402
import agreement  # noqa: E402
from samples import RIGHTS_OK, RIGHTS_BAD, PHEASA  # noqa: E402


def test_metrics():
    assert ablation.recall_at_k(["a", "b", "c"], {"a", "c"}, 2) == 0.5
    assert ablation.reciprocal_rank(["x", "a"], {"a"}) == 0.5
    assert ablation.reciprocal_rank(["x"], {"a"}) == 0.0


def test_bm25_returns_only_matching_docs():
    docs = {"d1": ["a", "b"], "d2": ["c"]}
    assert ablation.bm25_rank(docs, ["a"]) == ["d1"]


def test_ablation_toy_shows_canonical_effect():
    out = subprocess.run(
        [sys.executable, str(ROOT / "eval" / "ablation.py")],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    rows = {
        line.split("|")[1].strip(): line.split("|")[2].strip()
        for line in out.splitlines()
        if line.startswith("| ") and "Setup" not in line
    }
    assert float(rows["+ token cleanup"]) < float(rows["+ canonical lexicon"])
    assert "TOY DATA" in out


def test_find_candidates_groups_variants():
    tokens = [RIGHTS_OK] * 3 + [RIGHTS_BAD] * 2 + [PHEASA] * 5
    groups = find_candidates.find_groups(tokens, min_count=2)
    assert len(groups) == 1 and set(groups[0]) == {RIGHTS_OK, RIGHTS_BAD}


def test_agreement_and_kappa():
    rows = [
        {
            "a1_canonical": "x",
            "a1_relation": "same",
            "a2_canonical": "x",
            "a2_relation": "same",
        },
        {
            "a1_canonical": "y",
            "a1_relation": "spelling_variant",
            "a2_canonical": "z",
            "a2_relation": "spelling_variant",
        },
        {
            "a1_canonical": "w",
            "a1_relation": "same",
            "a2_canonical": "w",
            "a2_relation": "encoding_variant",
        },
        {
            "a1_canonical": "v",
            "a1_relation": "encoding_variant",
            "a2_canonical": "v",
            "a2_relation": "encoding_variant",
        },
    ]
    r = agreement.agreement(rows)
    assert r["canonical_exact"] == 0.75 and r["relation_exact"] == 0.75
    assert 0 < r["relation_kappa"] < 1
    assert agreement.cohens_kappa(["a", "b"], ["a", "b"]) == 1.0
