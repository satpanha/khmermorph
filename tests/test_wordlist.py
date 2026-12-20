import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check_wordlist as cw  # noqa: E402
from samples import RIGHTS_OK, RIGHTS_BAD, PHEASA, AND  # noqa: E402


def test_clean_words_filters_and_dedupes():
    out = cw.clean_words([PHEASA, " " + PHEASA + "\u200b", "hello", "", RIGHTS_OK])
    assert out == [PHEASA, RIGHTS_OK]


def test_annotate_marks_known_forms():
    rows = [
        {
            "group": "1",
            "total_count": "6",
            "forms_with_counts": f"{RIGHTS_OK}:4 | {RIGHTS_BAD}:2",
            "decision_canonical": "",
            "decision_relation": "",
            "notes": "",
        }
    ]
    out = cw.annotate_rows(rows, {RIGHTS_OK})
    assert out[0]["known_headwords"] == RIGHTS_OK and out[0]["n_known"] == 1


def test_variants_inside_wordlist():
    groups = cw.variant_groups([RIGHTS_OK, RIGHTS_BAD, PHEASA, AND])
    assert len(groups) == 1 and set(groups[0]) == {RIGHTS_OK, RIGHTS_BAD}


def test_audit_sample_is_seeded():
    words = [str(i) for i in range(50)]
    assert cw.audit_sample(words, 10, 1) == cw.audit_sample(words, 10, 1)
    assert cw.audit_sample(words, 10, 1) != cw.audit_sample(words, 10, 2)
    assert len(cw.audit_sample(words[:5], 10, 1)) == 5


def test_wilson_and_score(tmp_path):
    lo, hi = cw.wilson(0, 100)
    assert lo == 0 or lo < 1e-9
    assert 0.03 < hi < 0.05
    rows = (
        [{"verdict": "correct"}] * 8
        + [{"verdict": "incorrect"}] * 2
        + [{"verdict": "unsure"}]
    )
    r = cw.score_audit(rows)
    assert (
        r["error_rate"] == 0.2
        and r["unsure"] == 1
        and r["ci95"][0] < 0.2 < r["ci95"][1]
    )


def test_cli_with_local_file(tmp_path):
    wl = tmp_path / "w.txt"
    wl.write_text("\n".join([PHEASA, RIGHTS_OK, RIGHTS_BAD]), encoding="utf-8")
    out = tmp_path / "v.csv"
    assert cw.main(["--local", str(wl), "variants", "--output", str(out)]) == 0
    rows = list(csv.reader(open(out, encoding="utf-8")))
    assert len(rows) == 2
