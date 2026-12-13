from manifesto_vaa.reader import MAX_QUOTE, quote_supported


def test_quote_must_be_verbatim_and_long_enough():
    passages = ["Congress will scrap the Agnipath Scheme and return to normal recruitment."]
    assert quote_supported("congress will scrap the agnipath scheme", passages)
    assert not quote_supported("Congress will expand the Agnipath Scheme", passages)
    assert not quote_supported("Congress will", passages)
    assert not quote_supported("", passages)


def test_quote_cut_by_the_length_cap_still_matches():
    passage = "alpha beta gamma delta " * 30
    assert quote_supported(passage[:MAX_QUOTE - 2] + "zz", [passage])
