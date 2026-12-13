"""A local LLM that reads retrieved passages and returns a position, or says there is none."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import requests

from . import LABELS
from .ingest import ROOT, normalise

URL = "http://localhost:11434/api/chat"
SYSTEM = """You report what a political party's manifesto says. Use only the numbered passages, never prior knowledge.
Classify the party's position on the statement:
- supports: the passages commit the party to the statement
- opposes: the passages reject the statement or commit to the contrary
- vague: the passages touch this exact issue but do not commit either way
- not_addressed: the passages do not deal with this exact issue
Copy the one sentence that justifies the label into "quote", word for word in the original English. For not_addressed, leave "quote" empty."""
MAX_QUOTE = 300  # without a cap, small models copy on and on and never reach the label
SCHEMA = {"type": "object", "properties": {"quote": {"type": "string", "maxLength": MAX_QUOTE}, "label": {"type": "string", "enum": LABELS}},
          "required": ["quote", "label"]}


def read(model: str, statement: str, passages: list[str], cache: Path = ROOT / "results/cache") -> dict:
    user = "\n\n".join(f"[{i}] {p}" for i, p in enumerate(passages, 1)) + f"\n\nStatement: {statement}"
    body = {"model": model, "stream": False, "format": SCHEMA,
            "options": {"temperature": 0, "seed": 0, "num_ctx": 4096, "num_predict": 250},
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]}
    path = cache / (hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:24] + ".json")
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    r = requests.post(URL, json=body, timeout=600)
    r.raise_for_status()
    try:
        ans = json.loads(r.json()["message"]["content"])
        ans = {"label": ans["label"], "quote": ans["quote"]}
    except (json.JSONDecodeError, KeyError):  # truncated output: counted as an error, not retried
        ans = {"label": "invalid", "quote": ""}
    ans["quote_found"] = quote_supported(ans["quote"], passages)
    cache.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(ans, ensure_ascii=False), encoding="utf-8")
    return ans


def quote_supported(quote: str, passages: list[str], min_words: int = 4) -> bool:
    if len(quote) >= MAX_QUOTE:  # the cap may have cut the last word in half
        quote = quote.rsplit(" ", 1)[0]
    q = normalise(quote)
    return len(q.split()) >= min_words and any(f" {q} " in f" {normalise(p)} " for p in passages)
