"""BM25 and multilingual dense scores for every statement against every party's chunks."""
from __future__ import annotations

import re

import numpy as np

DENSE_MODEL = "intfloat/multilingual-e5-small"


def tokens(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def bm25_scores(chunks: list[str], queries: list[str]) -> np.ndarray:
    from rank_bm25 import BM25Okapi

    index = BM25Okapi([tokens(c) for c in chunks])
    return np.stack([index.get_scores(tokens(q)) for q in queries])


class Dense:
    def __init__(self, name: str = DENSE_MODEL):
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(name)

    def encode(self, texts: list[str], kind: str) -> np.ndarray:
        return self.model.encode([f"{kind}: {t}" for t in texts], normalize_embeddings=True,
                                 batch_size=32, show_progress_bar=False)


def top_k(scores: np.ndarray, k: int) -> np.ndarray:
    return np.argsort(-scores, kind="stable")[:k]
