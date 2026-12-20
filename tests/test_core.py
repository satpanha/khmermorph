import pytest
from khmermorph import Lexicon, has_khmer, normalize_token
from khmermorph.core import Entry
from samples import PHEASA, RIGHTS_OK, RIGHTS_BAD, HUS_TA, HUS_DA


def E(s, c, rel="spelling_variant", st="unreviewed", reviewer="", source="t"):
    return Entry(
        surface=s,
        canonical=c,
        relation=rel,
        status=st,
        source=source,
        reviewer=reviewer,
        line=1,
    )


@pytest.fixture
def lex():
    return Lexicon(
        [
            E(PHEASA, PHEASA, "same"),
            E(RIGHTS_OK, RIGHTS_OK, "same", "accepted", "r1"),
            E(RIGHTS_BAD, RIGHTS_OK, "encoding_variant", "accepted", "r1"),
            E(HUS_DA, HUS_TA, "spelling_variant", "disputed"),
        ]
    )


def test_found(lex):
    r = lex.lookup(PHEASA)
    assert (
        r["status"] == "found" and r["canonical"] == PHEASA and r["reviewed"] is False
    )


def test_variant(lex):
    r = lex.lookup(RIGHTS_BAD)
    assert (
        r["status"] == "variant"
        and r["canonical"] == RIGHTS_OK
        and r["reviewed"] is True
    )


def test_unknown_never_guesses(lex):
    r = lex.lookup("\u1780\u1780\u1780")
    assert r["status"] == "unknown" and r["canonical"] is None


def test_out_of_scope(lex):
    assert lex.lookup("Facebook")["status"] == "out_of_scope"
    assert lex.lookup("123")["status"] == "out_of_scope"
    assert lex.lookup("")["status"] == "out_of_scope"


def test_disputed_is_ambiguous(lex):
    r = lex.lookup(HUS_DA)
    assert (
        r["status"] == "ambiguous"
        and r["reason"] == "disputed"
        and r["canonical"] is None
    )


def test_reviewed_only_filters(lex):
    assert lex.lookup(PHEASA, reviewed_only=True)["status"] == "unknown"
    assert lex.lookup(RIGHTS_BAD, reviewed_only=True)["status"] == "variant"


def test_edge_cleanup_keeps_interior():
    assert normalize_token("\u200b" + RIGHTS_OK + "\u200b ") == RIGHTS_OK
    inner = RIGHTS_OK[:2] + "\u200b" + RIGHTS_OK[2:]
    assert normalize_token(inner) == inner  # interior characters untouched
    assert has_khmer(RIGHTS_OK) and not has_khmer("abc")


def test_validate_catches_problems():
    bad = Lexicon(
        [
            E(PHEASA, PHEASA, "same", "accepted", ""),  # accepted without reviewer
            E(RIGHTS_BAD, RIGHTS_OK, "encoding_variant"),
            E(RIGHTS_BAD, PHEASA, "encoding_variant"),  # conflicting canonicals
            E(
                RIGHTS_OK, RIGHTS_OK, "spelling_variant"
            ),  # variant with surface == canonical
        ]
    )
    msgs = " ".join(m for _, _, m in bad.validate())
    assert "needs a reviewer" in msgs
    assert "conflicting canonicals" in msgs
    assert "requires surface != canonical" in msgs


def test_seed_lexicon_is_valid():
    from khmermorph import default_lexicon_path

    lex = Lexicon.from_jsonl(default_lexicon_path())
    assert [p for p in lex.validate() if p[0] == "error"] == []
