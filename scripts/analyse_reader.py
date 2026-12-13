"""Summarise a reader run: who gets wrong answers or wrong abstentions, and at which stage."""
import json
import sys
from collections import Counter

import numpy as np

from manifesto_vaa import LABELS, LANGS, PARTIES
from manifesto_vaa.gate import cluster_bootstrap
from manifesto_vaa.ingest import ROOT

name = sys.argv[1]
R = json.loads((ROOT / f"results/reader_{name}.json").read_text(encoding="utf-8"))
grp = np.array([r["id"] for r in R])
gold = np.array([r["gold"] for r in R])
party, lang = np.array([r["party"] for r in R]), np.array([r["lang"] for r in R])
every = np.ones(len(R), bool)
groups = [("all", every)] + [(x, party == x) for x in PARTIES] + [(x, lang == x) for x in LANGS]
addressed, clear = gold != "not_addressed", np.isin(gold, ["supports", "opposes"])


def preds(ctx, verify):
    """verify: abstain unless the model's quote really occurs in the passages it was given."""
    return np.array([r[ctx]["label"] if not verify or r[ctx]["quote_found"] else "not_addressed" for r in R])


def ratio(num, den):
    """[rate, 95% low, 95% high, n], resampling whole statements."""
    f = lambda ix=slice(None): num[ix][den[ix]].mean() if den[ix].any() else np.nan
    return [float(f()), *map(float, cluster_bootstrap(grp, f)), int(den.sum())]


out = {}
for ctx, verify in (("retrieved", False), ("retrieved", True), ("oracle", False), ("oracle", True)):
    p = preds(ctx, verify)
    firm = np.isin(p, ["supports", "opposes"])
    res = {"confusion": {g: dict(Counter(p[gold == g].tolist())) for g in LABELS}}
    for label, m in groups:
        res[label] = {"accuracy": ratio(p == gold, m),
                      "false_abstention": ratio(p == "not_addressed", m & addressed),
                      "invented_position": ratio(firm, m & ~addressed),
                      "reversed_position": ratio(firm & (p != gold), m & clear),
                      "vague_made_firm": ratio(firm, m & (gold == "vague"))}
    out[ctx + ("+quote_check" if verify else "")] = res
hit = np.array([r["hit"] is True for r in R])
out["retrieval_hit"] = {k: ratio(hit, m & addressed) for k, m in groups}
(ROOT / f"results/summary_{name}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

print("always-abstain accuracy %.2f" % (~addressed).mean())
print("evidence retrieved", {k: round(v[0], 2) for k, v in out["retrieval_hit"].items()})
for cond, res in out.items():
    if cond == "retrieval_hit":
        continue
    print(f"\n{cond}\n  confusion (gold -> predicted): {json.dumps(res['confusion'])}")
    for g, ms in res.items():
        if g != "confusion":
            print(f"  {g:9s}", "  ".join(f"{k} {v[0]:.2f} [{v[1]:.2f},{v[2]:.2f}]" for k, v in ms.items()))
