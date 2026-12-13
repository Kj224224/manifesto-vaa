"""Deciding from retrieval scores alone whether a manifesto addresses a statement.

The evidence score is the best chunk similarity. A maximum over more chunks is larger by chance, so a
long manifesto looks more relevant than a short one even when neither says anything. The null gate
removes that: it standardises the score against statements known to be off-topic for the same
document and query language. It needs no party-specific tuning and no labels.
"""
from __future__ import annotations

import numpy as np


def null_standardise(score: np.ndarray, null: np.ndarray) -> np.ndarray:
    return (score - null.mean()) / null.std(ddof=1)


def best_threshold(score: np.ndarray, addressed: np.ndarray) -> float:
    """Threshold with the best balanced accuracy; ties go to the middle candidate."""
    s = np.unique(score)
    cuts = np.concatenate([[s[0] - 1e-6], (s[1:] + s[:-1]) / 2, [s[-1] + 1e-6]])
    pos, neg = score[addressed], score[~addressed]
    acc = np.array([((pos >= c).mean() + (neg < c).mean()) / 2 for c in cuts])
    best = np.flatnonzero(acc >= acc.max() - 1e-12)
    return float(cuts[best[len(best) // 2]])


def cross_validated_answers(score: np.ndarray, addressed: np.ndarray, groups: np.ndarray,
                            folds: int = 6, seed: int = 0) -> np.ndarray:
    """True where the gate answers. Whole statements are held out, never single party-language cells."""
    ids = np.unique(groups)
    fold = dict(zip(np.random.default_rng(seed).permutation(ids), np.arange(len(ids)) % folds))
    f = np.array([fold[g] for g in groups])
    out = np.zeros(len(score), bool)
    for k in range(folds):
        out[f == k] = score[f == k] >= best_threshold(score[f != k], addressed[f != k])
    return out


def auroc(score: np.ndarray, positive: np.ndarray) -> float:
    d = score[positive][:, None] - score[~positive][None, :]
    return float((d > 0).mean() + 0.5 * (d == 0).mean())


def cluster_bootstrap(groups: np.ndarray, stat, n: int = 2000, seed: int = 0) -> tuple[float, float]:
    """95% interval for stat(row_indices), resampling whole statements."""
    rng = np.random.default_rng(seed)
    members = [np.flatnonzero(groups == g) for g in np.unique(groups)]
    vals = []
    for _ in range(n):
        idx = np.concatenate([members[i] for i in rng.integers(0, len(members), len(members))])
        vals.append(stat(idx))
    return tuple(np.nanpercentile(vals, [2.5, 97.5]))
