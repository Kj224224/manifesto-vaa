"""Fetch the manifesto PDFs. The texts belong to the parties, so they are not stored in the repo."""
from pathlib import Path
import requests

SOURCES = {
    # No bjp.org copy was found; this one is hosted by IndiaSpend.
    "BJP": "https://www.indiaspend.com/h-library/bjp-2024.pdf",
    "INC": "https://manifesto.inc.in/assets/Congress-Manifesto-English-2024-Dyoxp_4E.pdf",
    "CPIM": "https://cpim.org/wp-content/uploads/old/documents/election_manifesto_english_april_2024.pdf",
}
# The official CPI(ML) PDF link (cpiml.net) returned an HTML page in December 2026, so the text
# republished by LINKS is used. It may be condensed relative to the PDF.
CPIML_URL = "https://links.org.au/node/6734"

if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "data" / "raw"
    out.mkdir(parents=True, exist_ok=True)
    for party, url in SOURCES.items():
        path = out / f"{party}.pdf"
        if path.exists():
            print(party, "already present")
            continue
        r = requests.get(url, timeout=180)
        r.raise_for_status()
        if not r.content.startswith(b"%PDF"):
            raise SystemExit(f"{party}: not a PDF: {url}")
        path.write_bytes(r.content)
        print(party, len(r.content))

    path = out / "CPIML.html"
    if not path.exists():
        r = requests.get(CPIML_URL, timeout=60)
        r.raise_for_status()
        path.write_bytes(r.content)
    print("CPIML", path.stat().st_size)
