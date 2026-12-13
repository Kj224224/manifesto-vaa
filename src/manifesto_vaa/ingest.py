"""Turn the raw manifestos into page-tagged, overlapping word chunks."""
from __future__ import annotations

import html
import json
import re
import subprocess
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW, PROCESSED = ROOT / "data" / "raw", ROOT / "data" / "processed"


def normalise(text: str) -> str:
    """Lower-case and keep only letters and digits, for matching quotes across line breaks."""
    text = unicodedata.normalize("NFKC", text).lower()
    return " ".join(re.findall(r"\w+", text))


def pdf_pages(path: Path) -> list[str]:
    import pymupdf

    with pymupdf.open(path) as doc:
        return [page.get_text("text") for page in doc]


def poppler_pages(path: Path) -> list[str]:
    """The same PDF read with pdftotext, a common alternative that garbles some BJP pages."""
    out = subprocess.run(["pdftotext", "-enc", "UTF-8", str(path), "-"], check=True, capture_output=True).stdout
    return out.decode("utf-8", errors="replace").split("\f")


def links_article(path: Path) -> list[str]:
    """CPI(ML) text: keep the numbered demands, drop the site's navigation and intro."""
    t = path.read_text(encoding="utf-8")
    t = re.sub(r"(?s)<(script|style).*?</\1>", "", t)
    t = html.unescape(re.sub(r"<[^>]+>", "\n", t))
    start = t.index("1. Democratising elections")
    end = t.index("Communist Party of India (Marxist-Leninist) Liberation", start)
    return [t[start:end]]


def chunk_pages(pages: list[str], size: int = 120, overlap: int = 40) -> list[dict]:
    """Sliding word windows over the whole document, so sentences crossing a page survive."""
    words = [(w, n) for n, page in enumerate(pages, 1) for w in page.split()]
    chunks, step = [], size - overlap
    for start in range(0, max(1, len(words)), step):
        window = words[start:start + size]
        if not window:
            break
        chunks.append({"page": window[0][1], "text": " ".join(w for w, _ in window)})
        if start + size >= len(words):
            break
    return chunks


def build() -> dict[str, list[dict]]:
    """Corpus keys are parties, plus BJP_POPPLER: the same PDF read with another extractor."""
    pages = {
        "BJP": pdf_pages(RAW / "BJP.pdf"),
        "BJP_POPPLER": poppler_pages(RAW / "BJP.pdf"),
        "INC": pdf_pages(RAW / "INC.pdf"),
        "CPIM": pdf_pages(RAW / "CPIM.pdf"),
        "CPIML": links_article(RAW / "CPIML.html"),
    }
    corpus = {k: chunk_pages(v) for k, v in pages.items()}
    PROCESSED.mkdir(parents=True, exist_ok=True)
    (PROCESSED / "corpus.json").write_text(json.dumps(corpus, ensure_ascii=False, indent=1), encoding="utf-8")
    return corpus


def load_corpus() -> dict[str, list[dict]]:
    return json.loads((PROCESSED / "corpus.json").read_text(encoding="utf-8"))


def gold_chunks(chunks: list[dict], quote: str) -> list[int]:
    q = f" {normalise(quote)} "
    return [i for i, c in enumerate(chunks) if q in f" {normalise(c['text'])} "]


if __name__ == "__main__":
    for party, chunks in build().items():
        print(f"{party:14s} {len(chunks):4d} chunks {sum(len(c['text'].split()) for c in chunks):6d} words incl. overlap")
