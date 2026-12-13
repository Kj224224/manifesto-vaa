"""Experiment 4: separate retrieval errors from reading errors.

retrieved: top 5 chunks by BM25 + dense rank fusion, as a deployed bot would see them.
oracle:    the labelled evidence chunk swapped in for the last retrieved one when it was missed.
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from manifesto_vaa import LANGS, PARTIES
from manifesto_vaa.ingest import ROOT, gold_chunks, load_corpus
from manifesto_vaa.reader import read
from manifesto_vaa.retrieve import Dense, bm25_scores, top_k

model, limit = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else None
K = 5
S = json.loads((ROOT / "data/annotations/statements.json").read_text(encoding="utf-8"))["statements"]
corpus, dense, rows, t0 = load_corpus(), Dense(), [], time.time()


def rrf(*scores):
    return sum(1 / (60 + np.argsort(np.argsort(-s, kind="stable"), kind="stable") + 1) for s in scores)


def answer(job):
    row, statement, retrieved, oracle = job
    row["retrieved"] = read(model, statement, retrieved)
    row["oracle"] = read(model, statement, oracle) if oracle else row["retrieved"]
    return row


jobs = []
for p in PARTIES:
    texts = [c["text"] for c in corpus[p]]
    emb = dense.encode(texts, "passage")
    for l in LANGS:
        qs = [s[l] for s in S]
        d, b = dense.encode(qs, "query") @ emb.T, bm25_scores(texts, qs)
        for i, s in enumerate(S[:limit]):
            g = s["gold"][p]
            top = [int(x) for x in top_k(rrf(d[i], b[i]), K)]
            gold = gold_chunks(corpus[p], g["quote"]) if g["quote"] else []
            hit = bool(set(top) & set(gold)) if gold else None
            row = {"id": s["id"], "party": p, "lang": l, "gold": g["label"], "hit": hit}
            oracle = [texts[j] for j in [gold[0]] + top[:-1]] if hit is False else None
            jobs.append((row, s[l], [texts[j] for j in top], oracle))
with ThreadPoolExecutor(int(os.environ.get("WORKERS", "1"))) as pool:
    for n, row in enumerate(pool.map(answer, jobs), 1):
        rows.append(row)
        if n % 20 == 0 or n == len(jobs):
            print(f"{n}/{len(jobs)}  {time.time() - t0:.0f}s", flush=True)
name = model.replace(":", "_")
if limit is None:
    (ROOT / f"results/reader_{name}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
