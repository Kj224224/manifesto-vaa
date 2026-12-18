# When should a voting advice chatbot say "this manifesto doesn't address that"?

A pilot on four 2024 Lok Sabha manifestos (BJP, Congress, CPI(M), CPI(ML) Liberation), asked in
English, Hindi and Hinglish. It measures wrong abstentions and invented positions, by party and by
language, and separates retrieval failures from reading failures.

**Status: pilot. Labels and Hindi/Hinglish wordings in `data/annotations` are drafts and have not been
checked by hand, so results are preliminary.**

## Run
Needs Python 3.11+, [uv](https://docs.astral.sh/uv/) and `pdftotext` on the PATH (Windows:
`scoop install poppler`; Ubuntu: `apt install poppler-utils`). The LLM experiment needs Ollama, or use
the generated Colab notebook.

    uv venv                               # then activate it
    uv pip install -e ".[dev]"
    python scripts/download.py            # needs network; texts are not stored in the repo
    python -m manifesto_vaa.ingest
    python scripts/build_annotations.py
    pytest                                # checks every label's quote against the source
    python scripts/run_retrieval.py       # experiments 1-3, about a minute
    python scripts/make_colab.py          # writes colab/run_reader.ipynb for the LLM experiment
    python scripts/analyse_reader.py qwen2.5_7b
    python scripts/compare_languages.py qwen2.5_7b
    python scripts/rerun_hindi.py qwen2.5:7b dense      # experiment 5, needs Ollama; then "fusion", "summary"

## Retrieval results (draft labels, 36 statements)
| Evidence passage in top 5 | English | Hindi | Hinglish |
|---|---|---|---|
| BM25 | 68/77 | 16/77 | 68/77 |
| Dense (multilingual-e5-small) | 67/77 | 61/77 | 53/77 |

- Similarity scores alone are a weak abstention signal: AUROC 0.71 [0.64, 0.77].
- Standardising scores against off-topic statements did not improve this: 0.71 [0.64, 0.77].
- Within a manifesto, scores for unaddressed statements rise as more text is added, but the gap in wrong
  abstentions between the short manifesto and the long ones is not clear: +0.10 [-0.04, 0.24].

## Reader results (Qwen2.5 7B and 3B, 432 questions each, draft labels)
| 7B, share of questions | English | Hindi | Hinglish |
|---|---|---|---|
| Evidence in top 5 (BM25 + dense fusion) | 92% | 47% | 82% |
| Wrongly "not addressed" | 10% | 32% | 10% |
| Same, evidence supplied | 8% | 8% | 8% |

- Hindi minus English, wrong abstentions: +0.22 [0.11, 0.33] for 7B and +0.22 [0.11, 0.34] for 3B. The
  gap is +0.00 for both once the evidence is supplied, so it arises in retrieval.
- Much of it is caused by the fusion used here: BM25 cannot match Hindi queries to English text and its
  noise displaces good dense results (36/77 fused, 61/77 dense only). For 100 of the 144 Hindi
  questions every BM25 score is zero, so the fused ranking partly follows document order.
- Vague promises reported as firm positions: 25/48 (7B) and 27/48 (3B); with evidence 31/48 and 33/48.
- The short manifesto did not suffer more wrong abstentions: -0.14 [-0.22, -0.04] for 7B, 0.00 for 3B.
- Invented positions where nothing is said: 9% (7B), 19% (3B). Requiring a verbatim quote lowers this to
  7% and 8%, but raises wrong abstentions from 18% to 22% (7B) and from 16% to 57% (3B).

## Hindi rerun with dense-only retrieval (Qwen2.5 7B, 144 questions, draft labels)
`scripts/rerun_hindi.py` repeats the Hindi questions with only the ranking changed. Both conditions were
run on the same machine (local Ollama, GTX 1650). The fused run is a control: it matches the pilot's
Hindi labels on 137 of 144 questions.

| Hindi, 7B | Fused (pilot setup) | Dense only |
|---|---|---|
| Evidence in top 5 | 36/77 | 61/77 |
| Wrongly "not addressed" | 27/77 (35%) | 9/77 (12%) |
| Invented a position | 8/67 (12%) | 15/67 (22%) |
| Correct label | 94/144 | 104/144 |

- Wrong abstentions, dense minus fused: -0.23 [-0.33, -0.14]. Against the pilot's English run: +0.01
  [-0.06, 0.09], so the language gap in wrong abstentions closes.
- Invented positions, dense minus fused: +0.10 [0.00, 0.22]; against English: +0.18 [0.07, 0.29]. Dense
  retrieval always returns passages on a nearby topic, and the reader takes some of them as positions.
- So fixing retrieval moves the Hindi error from wrong abstention towards invented positions. The 3B
  model was not rerun. The English comparison uses the pilot's run, made on a different machine.

## Limits
- "Vague" is the most debatable label, and only 16 party-statement pairs carry it.
- Four parties, three of them left or centre-left; only one short manifesto.
- The CPI(ML) text is the version republished by LINKS and may be condensed. The BJP PDF is a copy
  hosted by IndiaSpend.
- "Not addressed" means not found in these texts; it says nothing about a party's wider position.
- Manifestos are in English only. The Congress Hindi PDF has no extractable text and would need OCR.

## Licence
The code is under the MIT licence. Manifesto texts, and the short quotes from them in `data/annotations`
and `results`, belong to their authors and are included only for research.
