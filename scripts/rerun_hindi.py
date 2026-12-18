"""Experiment 5: rerun the Hindi questions with dense-only retrieval instead of BM25 + dense fusion.

Prompt, reader, decoding and labels are those of scripts/run_reader.py; only the ranking changes.
The fusion condition is a control, rerun on the same machine as the dense condition.

    python scripts/rerun_hindi.py qwen2.5:7b check     # retrieval only: compare hits with the pilot
    python scripts/rerun_hindi.py qwen2.5:7b dense     # 144 reader calls
    python scripts/rerun_hindi.py qwen2.5:7b fusion    # 144 reader calls
    python scripts/rerun_hindi.py qwen2.5:7b summary   # needs both runs

Answers are cached by manifesto_vaa.reader, so an interrupted run resumes where it stopped.
"""
import json
import sys
import time

import numpy as np

from manifesto_vaa import PARTIES
from manifesto_vaa.gate import cluster_bootstrap
from manifesto_vaa.ingest import ROOT, gold_chunks, load_corpus
from manifesto_vaa.reader import read
from manifesto_vaa.retrieve import Dense, bm25_scores, top_k

model, cond = sys.argv[1], sys.argv[2]
name = model.replace(":", "_")
K, LANG = 5, "hi"
S = json.loads((ROOT / "data/annotations/statements.json").read_text(encoding="utf-8"))["statements"]
FIRM = ("supports", "opposes")


def rrf(*scores):  # as in scripts/run_reader.py
    return sum(1 / (60 + np.argsort(np.argsort(-s, kind="stable"), kind="stable") + 1) for s in scores)


def jobs(which):
    corpus, dense = load_corpus(), Dense()
    for p in PARTIES:
        texts = [c["text"] for c in corpus[p]]
        emb = dense.encode(texts, "passage")
        qs = [s[LANG] for s in S]
        d, b = dense.encode(qs, "query") @ emb.T, bm25_scores(texts, qs)
        for i, s in enumerate(S):
            g = s["gold"][p]
            top = [int(x) for x in top_k(d[i] if which == "dense" else rrf(d[i], b[i]), K)]
            gold = gold_chunks(corpus[p], g["quote"]) if g["quote"] else []
            yield {"id": s["id"], "party": p, "lang": LANG, "gold": g["label"], "top": top,
                   "bm25_all_zero": bool((b[i] == 0).all()),
                   "hit": bool(set(top) & set(gold)) if gold else None}, s[LANG], [texts[j] for j in top]


def load(c):
    return {(r["id"], r["party"]): r for r in json.loads((ROOT / f"results/hindi_{c}_{name}.json").read_text(encoding="utf-8"))}


if cond == "check":
    for w in ("fusion", "dense"):
        rows = [j[0] for j in jobs(w)]
        print(w, sum(r["hit"] is True for r in rows), "/", sum(r["hit"] is not None for r in rows),
              "evidence in top 5; BM25 all zero for", sum(r["bm25_all_zero"] for r in rows), "/", len(rows))
elif cond in ("dense", "fusion"):
    rows, t0 = [], time.time()
    for n, (row, q, ps) in enumerate(jobs(cond), 1):
        row["retrieved"] = read(model, q, ps)
        rows.append(row)
        if n % 12 == 0:
            print(f"{n}/144 {time.time() - t0:.0f}s", flush=True)
    (ROOT / f"results/hindi_{cond}_{name}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
elif cond == "summary":
    D, F = load("dense"), load("fusion")
    saved = json.loads((ROOT / f"results/reader_{name}.json").read_text(encoding="utf-8"))
    pilot = {(r["id"], r["party"]): r for r in saved if r["lang"] == LANG}
    english = {(r["id"], r["party"]): r for r in saved if r["lang"] == "en"}
    keys = sorted(D)
    lab = lambda R, k: R[k]["retrieved"]["label"]
    print("fusion rerun agrees with the pilot's Hindi labels:", sum(lab(F, k) == pilot[k]["retrieved"]["label"] for k in keys), "/", len(keys))
    for title, R in (("fusion", F), ("dense", D)):
        a = [k for k in keys if R[k]["gold"] != "not_addressed"]
        n = [k for k in keys if R[k]["gold"] == "not_addressed"]
        print(f"{title:7s} evidence in top 5 {sum(R[k]['hit'] is True for k in a)}/{len(a)}"
              f"  wrong not_addressed {sum(lab(R, k) == 'not_addressed' for k in a)}/{len(a)}"
              f"  invented {sum(lab(R, k) in FIRM for k in n)}/{len(n)}"
              f"  accuracy {sum(lab(R, k) == R[k]['gold'] for k in keys)}/{len(keys)}")
    for metric, mask, hit in (("false_abstention", lambda k: D[k]["gold"] != "not_addressed", lambda R, k: lab(R, k) == "not_addressed"),
                              ("invented_position", lambda k: D[k]["gold"] == "not_addressed", lambda R, k: lab(R, k) in FIRM)):
        ks = [k for k in keys if mask(k)]
        grp = np.array([k[0] for k in ks])
        d = np.array([hit(D, k) for k in ks], float)
        for other, R in (("fusion", F), ("pilot English", english)):
            o = np.array([hit(R, k) for k in ks], float)
            f = lambda ix=slice(None): d[ix].mean() - o[ix].mean()
            print(f"{metric}: dense minus {other} {f():+.2f} [{', '.join(f'{v:+.2f}' for v in cluster_bootstrap(grp, f))}]")
