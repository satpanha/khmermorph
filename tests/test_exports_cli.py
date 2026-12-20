import json
from khmermorph import Lexicon
from khmermorph.core import Entry
from khmermorph.exports import synonym_rules, write_synonyms, write_csv
from khmermorph.cli import main
from samples import PHEASA, RIGHTS_OK, RIGHTS_BAD, HUS_TA, HUS_DA


def E(s, c, rel, st, reviewer=""):
    return Entry(
        surface=s,
        canonical=c,
        relation=rel,
        status=st,
        source="t",
        reviewer=reviewer,
        line=1,
    )


def make():
    return Lexicon(
        [
            E(PHEASA, PHEASA, "same", "accepted", "r"),
            E(RIGHTS_BAD, RIGHTS_OK, "encoding_variant", "accepted", "r"),
            E(HUS_DA, HUS_TA, "spelling_variant", "disputed"),
            E("\u1780\u17b6", "\u1780\u17b6\u17c6", "spelling_variant", "unreviewed"),
        ]
    )


def test_default_exports_only_accepted():
    assert synonym_rules(make()) == [f"{RIGHTS_BAD} => {RIGHTS_OK}"]


def test_unreviewed_opt_in_but_never_disputed():
    rules = synonym_rules(make(), include_unreviewed=True)
    assert len(rules) == 2 and not any(HUS_DA in r for r in rules)


def test_write_files(tmp_path):
    lex = make()
    n = write_synonyms(lex, tmp_path / "s.txt")
    text = (tmp_path / "s.txt").read_text(encoding="utf-8")
    assert n == 1 and text.startswith("#") and "=>" in text
    assert write_csv(lex, tmp_path / "l.csv") == 4


def test_cli_lookup_and_process(tmp_path, capsys):
    lexf = tmp_path / "lex.jsonl"
    lexf.write_text(
        json.dumps(
            {
                "surface": RIGHTS_BAD,
                "canonical": RIGHTS_OK,
                "relation": "encoding_variant",
                "status": "accepted",
                "source": "t",
                "reviewer": "r",
                "notes": "",
            },
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    assert main(["--lexicon", str(lexf), "lookup", RIGHTS_BAD]) == 0
    assert json.loads(capsys.readouterr().out)["canonical"] == RIGHTS_OK
    inp = tmp_path / "in.txt"
    inp.write_text(f"{RIGHTS_BAD} hello\n", encoding="utf-8")
    assert main(["--lexicon", str(lexf), "process", str(inp)]) == 0
    recs = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [r["status"] for r in recs] == ["variant", "out_of_scope"]
    assert main(["--lexicon", str(lexf), "validate"]) == 0
