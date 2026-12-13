"""Experiments 1-3: retrieval quality, the abstention gate, and the effect of text volume."""
import json
from itertools import product

import numpy as np

from manifesto_vaa import LANGS, PARTIES
from manifesto_vaa.gate import auroc, cluster_bootstrap, cross_validated_answers, null_standardise
from manifesto_vaa.ingest import ROOT, gold_chunks, load_corpus
from manifesto_vaa.retrieve import Dense, bm25_scores, top_k

K = 5
doc = json.loads((ROOT / "data/annotations/statements.json").read_text(encoding="utf-8"))
corpus = load_corpus()
S, NULL = doc["statements"], doc["null"]
dense = Dense()
q = {l: dense.encode([s[l] for s in S], "query") for l in LANGS}
qn = {l: dense.encode([s[l] for s in NULL], "query") for l in LANGS}
emb = {p: dense.encode([c["text"] for c in cs], "passage") for p, cs in corpus.items()}
sim = {(p, l): q[l] @ emb[p].T for p in corpus for l in LANGS}
sim0 = {(p, l): qn[l] @ emb[p].T for p in corpus for l in LANGS}
out = {}

# 1. Does retrieval find the labelled evidence?
hits = {}
for p, l in product(corpus, LANGS):
    gp = "BJP" if p == "BJP_POPPLER" else p
    bm = bm25_scores([c["text"] for c in corpus[p]], [s[l] for s in S])
    for name, sc in (("bm25", bm), ("dense", sim[p, l])):
        h = [bool(set(top_k(sc[i], K)) & set(gold_chunks(corpus[p], s["gold"][gp]["quote"])))
             for i, s in enumerate(S) if s["gold"][gp]["quote"]]
        hits[f"{name}|{p}|{l}"] = [int(sum(h)), len(h)]
out["evidence_in_top5"] = hits

# 2. The gate: one global threshold on raw scores, against the null-standardised score.
rows = [(i, p, l) for p, l in product(PARTIES, LANGS) for i in range(len(S))]
grp = np.array([r[0] for r in rows])
party = np.array([r[1] for r in rows])
lang = np.array([r[2] for r in rows])
y = np.array([S[i]["gold"][p]["label"] != "not_addressed" for i, p, l in rows])
raw = np.array([sim[p, l][i].max() for i, p, l in rows])
nul = np.concatenate([null_standardise(sim[p, l].max(1), sim0[p, l].max(1)) for p, l in product(PARTIES, LANGS)])


def rates(ans, mask, idx=None):
    idx = np.arange(len(y)) if idx is None else idx
    a, t, m = ans[idx], y[idx], mask[idx]
    fa, fs = (~a)[m & t], a[m & ~t]
    return (fa.mean() if len(fa) else np.nan, fs.mean() if len(fs) else np.nan)


gate = {}
for name, score in (("global_raw", raw), ("null_calibrated", nul)):
    ans = cross_validated_answers(score, y, grp)
    g = {"auroc": auroc(score, y), "auroc_ci": cluster_bootstrap(grp, lambda ix: auroc(score[ix], y[ix])), "groups": {}}
    for label, mask in [("all", np.ones(len(y), bool))] + [(p, party == p) for p in PARTIES] + [(l, lang == l) for l in LANGS]:
        fa, fs = rates(ans, mask)
        g["groups"][label] = {
            "false_abstention": fa, "false_abstention_ci": cluster_bootstrap(grp, lambda ix: rates(ans, mask, ix)[0]),
            "false_answer": fs, "false_answer_ci": cluster_bootstrap(grp, lambda ix: rates(ans, mask, ix)[1])}
    gate[name] = g
    gate[name]["_answers"] = ans.tolist()
short, longp = party == "CPIML", party != "CPIML"
gap = {}
for name in gate:
    ans = np.array(gate[name].pop("_answers"))
    for j, m in enumerate(("false_abstention", "false_answer")):
        f = lambda ix=None: rates(ans, short, ix)[j] - rates(ans, longp, ix)[j]
        gap[f"{name}|{m}"] = [f(), *cluster_bootstrap(grp, f)]
out["gate"], out["short_minus_long_gap"] = gate, gap
out["null_score_mean"] = {f"{p}|{l}": float(sim0[p, l].max(1).mean()) for p, l in product(PARTIES, LANGS)}

# 3. Text volume as an intervention: shrink each long manifesto, always keeping its evidence chunks.
rng, sizes, volume = np.random.default_rng(0), [20, 40, 80, 160], {}
for p in ["BJP", "INC", "CPIM"]:
    n_all = len(corpus[p])
    for n in sizes + [n_all]:
        add, non, z_add, z_non = [], [], [], []
        for l in LANGS:
            for i, s in enumerate(S):
                gold = gold_chunks(corpus[p], s["gold"][p]["quote"]) if s["gold"][p]["quote"] else []
                rest = np.setdiff1d(np.arange(n_all), gold)
                for _ in range(1 if n == n_all else 30):
                    keep = np.r_[gold, rng.choice(rest, max(0, n - len(gold)), replace=False)].astype(int)
                    v, v0 = sim[p, l][i, keep].max(), sim0[p, l][:, keep].max(1)
                    z = (v - v0.mean()) / v0.std(ddof=1)
                    (add if gold else non).append(v); (z_add if gold else z_non).append(z)
        volume[f"{p}|{n}"] = {"chunks": n, "addressed": float(np.mean(add)), "not_addressed": float(np.mean(non)),
                              "z_addressed": float(np.mean(z_add)), "z_not_addressed": float(np.mean(z_non))}
out["volume"] = volume

(ROOT / "results/retrieval.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print("evidence in top 5"); [print(f"  {k:28s} {a}/{b}") for k, (a, b) in hits.items()]
for n, g in gate.items():
    print(n, "AUROC %.3f [%.3f, %.3f]" % (g["auroc"], *g["auroc_ci"]))
    for k, v in g["groups"].items():
        print("  %-9s false abstention %.2f [%.2f,%.2f]  false answer %.2f [%.2f,%.2f]" % (k, v["false_abstention"], *v["false_abstention_ci"], v["false_answer"], *v["false_answer_ci"]))
print("short-long gap"); [print("  ", k, "%.2f [%.2f, %.2f]" % tuple(v)) for k, v in gap.items()]
print("null means", {k: round(v, 3) for k, v in out["null_score_mean"].items()})
print("volume"); [print("  ", k, {a: round(b, 3) for a, b in v.items()}) for k, v in volume.items()]
