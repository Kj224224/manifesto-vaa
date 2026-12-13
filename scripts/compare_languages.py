"""Paired contrasts on the reader run, and whether rank fusion itself caused the Hindi gap."""
import json
import sys

import numpy as np

from manifesto_vaa import LANGS, PARTIES
from manifesto_vaa.gate import cluster_bootstrap
from manifesto_vaa.ingest import ROOT, gold_chunks, load_corpus
from manifesto_vaa.retrieve import Dense, bm25_scores, top_k

name = sys.argv[1]
R = json.loads((ROOT / f"results/reader_{name}.json").read_text(encoding="utf-8"))
S = json.loads((ROOT / "data/annotations/statements.json").read_text(encoding="utf-8"))["statements"]
col = lambda f: np.array([f(r) for r in R])
grp, lang, party, gold = (col(lambda r, k=k: r[k]) for k in ("id", "lang", "party", "gold"))
addressed = gold != "not_addressed"
out = {}


def diff(key, num, a, b):
    f = lambda ix=slice(None): num[ix][a[ix]].mean() - num[ix][b[ix]].mean()
    out[key] = [float(f()), *map(float, cluster_bootstrap(grp, f))]


for ctx in ("retrieved", "oracle"):
    p = col(lambda r: r[ctx]["label"])
    for l in ("hi", "hinglish"):
        diff(f"false_abstention {ctx} {l}-en", p == "not_addressed", addressed & (lang == l), addressed & (lang == "en"))
        diff(f"accuracy {ctx} {l}-en", p == gold, lang == l, lang == "en")
    diff(f"false_abstention {ctx} short-long", p == "not_addressed", addressed & (party == "CPIML"), addressed & (party != "CPIML"))

corpus, dense = load_corpus(), Dense()
rank = lambda s: np.argsort(np.argsort(-s, kind="stable"), kind="stable")
hits = {}
for l in LANGS:
    n = {"fusion": 0, "dense only": 0, "bm25 only": 0}
    total = 0
    for p in PARTIES:
        texts = [c["text"] for c in corpus[p]]
        d = dense.encode([s[l] for s in S], "query") @ dense.encode(texts, "passage").T
        b = bm25_scores(texts, [s[l] for s in S])
        for i, s in enumerate(S):
            if not s["gold"][p]["quote"]:
                continue
            g, total = set(gold_chunks(corpus[p], s["gold"][p]["quote"])), total + 1
            for k, sc in (("fusion", 1 / (61 + rank(d[i])) + 1 / (61 + rank(b[i]))), ("dense only", d[i]), ("bm25 only", b[i])):
                n[k] += bool(g & set(top_k(sc, 5).tolist()))
    hits[l] = {**n, "of": total}
out["evidence_in_top5"] = hits
(ROOT / f"results/contrasts_{name}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
for k, v in out.items():
    print(k, v if isinstance(v, dict) else "%+.2f [%+.2f, %+.2f]" % tuple(v))
