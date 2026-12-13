import numpy as np

from manifesto_vaa.gate import auroc, best_threshold, cross_validated_answers, null_standardise


def test_threshold_separates_clean_classes():
    s, y = np.array([.1, .2, .8, .9]), np.array([0, 0, 1, 1], bool)
    assert .2 < best_threshold(s, y) < .8


def test_auroc_counts_ties_as_half():
    assert auroc(np.array([1., 1.]), np.array([True, False])) == 0.5
    assert auroc(np.array([0., 1.]), np.array([False, True])) == 1.0


def test_null_standardise_removes_shift_between_documents():
    null = np.random.default_rng(0).normal(size=50)
    np.testing.assert_allclose(null_standardise(null + 5, null + 5), null_standardise(null, null))


def test_cross_validation_never_trains_on_the_held_out_statement():
    # Statement 0 alone has reversed scores. If it leaked into training, the threshold would move.
    score = np.r_[np.tile([0., 1.], 6)]
    y = np.tile([False, True], 6)
    groups = np.repeat(np.arange(6), 2)
    score[:2] = [10., -10.]
    out = cross_validated_answers(score, y, groups, folds=6)
    assert out[0] and not out[1]
    assert (out[2:] == y[2:]).mean() > 0.5
