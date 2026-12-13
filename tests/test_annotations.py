"""Every label must be traceable to the manifesto text it was drawn from."""
import json
from collections import Counter

import pytest

from manifesto_vaa import LABELS, LANGS, PARTIES
from manifesto_vaa.ingest import PROCESSED, ROOT, gold_chunks, load_corpus

DOC = json.loads((ROOT / "data/annotations/statements.json").read_text(encoding="utf-8"))
needs_corpus = pytest.mark.skipif(not (PROCESSED / "corpus.json").exists(), reason="run manifesto_vaa.ingest first")


def test_schema():
    ids = [s["id"] for s in DOC["statements"]]
    assert len(ids) == len(set(ids))
    for s in DOC["statements"]:
        assert all(s[lang].strip() for lang in LANGS)
        assert set(s["gold"]) == set(PARTIES)
        for g in s["gold"].values():
            assert g["label"] in LABELS
            assert bool(g["quote"]) == (g["label"] != "not_addressed")


@needs_corpus
def test_quotes_are_verbatim():
    corpus = load_corpus()
    missing = [(s["id"], p) for s in DOC["statements"] for p, g in s["gold"].items()
               if g["quote"] and not gold_chunks(corpus[p], g["quote"])]
    assert not missing
