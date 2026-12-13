from manifesto_vaa.ingest import chunk_pages, gold_chunks, normalise


def test_chunks_cover_all_words_and_keep_sentences_across_pages():
    pages = [" ".join(f"a{i}" for i in range(150)), " ".join(f"b{i}" for i in range(50))]
    chunks = chunk_pages(pages, size=60, overlap=20)
    assert {w for c in chunks for w in c["text"].split()} == set(" ".join(pages).split())
    assert gold_chunks(chunks, "a149 b0")


def test_quote_match_ignores_punctuation_and_case_but_not_partial_words():
    assert normalise("We  REJECT the ‘one nation’") == "we reject the one nation"
    assert gold_chunks([{"text": "Scrap Agnipath."}], "scrap agnipath") == [0]
    assert gold_chunks([{"text": "scraps"}], "scrap") == []
