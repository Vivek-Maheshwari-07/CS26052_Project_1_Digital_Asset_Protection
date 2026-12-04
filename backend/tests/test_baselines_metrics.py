"""The metric helpers behind eval/baselines_eval.py: small, exact cases with known answers."""
import numpy as np
import pytest

from eval import baselines_eval as B


def test_threshold_never_allows_more_false_positives_than_requested():
    neg = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
    for fpr in (0.0, 0.1, 0.2, 0.5):
        t = B.thr_for_fpr(neg, fpr)
        assert (neg > t).mean() <= fpr + 1e-12
    assert B.thr_for_fpr(neg, 0.2) == pytest.approx(0.8)   # two scores (0.9, 1.0) stay above it


def test_threshold_with_ties_errs_on_the_safe_side():
    neg = np.array([0.5, 0.5, 0.5, 0.5, 0.2])
    t = B.thr_for_fpr(neg, 0.4)
    assert (neg > t).mean() <= 0.4      # ties at 0.5 cannot be split, so fewer positives pass, never more


def test_micro_ap_perfect_and_with_a_wrong_top1():
    scores = np.array([0.9, 0.8, 0.7, 0.2])
    assert B.micro_ap(scores, [True, True, True, False], 3) == pytest.approx(1.0)
    # the second-ranked query has the wrong top-1 match: precision at the TPs is 1/1 and 2/3
    assert B.micro_ap(scores, [True, False, True, False], 2) == pytest.approx((1 + 2 / 3) / 2)
    assert B.micro_ap(scores, [False] * 4, 3) == 0.0


def test_auc_counts_ties_as_half():
    assert B.auc_score_only(np.array([0.9, 0.8]), np.array([0.1, 0.2])) == pytest.approx(1.0)
    assert B.auc_score_only(np.array([0.5]), np.array([0.5])) == pytest.approx(0.5)
    assert B.auc_score_only(np.array([0.1]), np.array([0.9])) == pytest.approx(0.0)


def test_correct_detection_needs_the_right_match_and_a_score_above_threshold():
    score = np.array([0.9, 0.9, 0.3])
    ok = np.array([True, False, True])
    assert B.tpr_correct(score, ok, 0.5) == pytest.approx(1 / 3)    # only the first: high score AND right match


def test_hash_similarity_is_one_minus_normalised_hamming_distance():
    q = np.zeros((1, 3, 64), np.uint8)
    g = np.zeros((2, 64), np.uint8)
    g[1, :16] = 1                                                    # 16 of 64 bits differ
    s = B.similarity("phash", q, g)
    assert s.shape == (1, 3, 2)
    assert s[0, 0, 0] == pytest.approx(1.0) and s[0, 0, 1] == pytest.approx(0.75)


def test_orient3_takes_the_best_view_plain_takes_the_first():
    s = np.array([[[0.2, 0.1], [0.9, 0.1], [0.3, 0.1]]])             # (1 query, 3 views, 2 gallery items)
    assert B.view_reduce(s, "plain")[0, 0] == pytest.approx(0.2)
    assert B.view_reduce(s, "orient3")[0, 0] == pytest.approx(0.9)


def test_roc_curve_is_monotone_and_ends_at_the_full_positive_rate():
    pos = np.array([0.9, 0.8, 0.4])
    ok = np.array([True, True, True])
    neg = np.array([0.7, 0.3, 0.2])
    fpr, tpr = B.roc_curve(pos, ok, neg)
    assert np.all(np.diff(fpr) >= 0) and np.all(np.diff(tpr) >= 0)
    assert tpr[-1] == pytest.approx(1.0) and fpr[-1] == pytest.approx(1.0)
