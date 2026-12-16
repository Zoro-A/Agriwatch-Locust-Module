import numpy as np

from calibration import brier_skill, ece


def _grid(p, y):
    P = np.asarray(p, float).reshape(1, 1, -1)
    Y = np.asarray(y, float).reshape(1, 1, -1)
    return P, Y, np.ones_like(Y)


def test_ece_is_zero_when_risk_matches_observed_rate():
    # 8 cells at risk 0.25 with 2 positive (25%), 20 cells at risk 0.95 with 19 positive (95%)
    P, Y, M = _grid([0.25] * 8 + [0.95] * 20, [1, 1] + [0] * 6 + [1] * 19 + [0])
    assert ece(P, Y, M) < 1e-9


def test_ece_counts_overconfidence():
    P, Y, M = _grid([0.95] * 10, [1] * 5 + [0] * 5)          # says 95%, observed 50%
    assert abs(ece(P, Y, M) - 0.45) < 1e-9


def test_brier_skill_zero_for_constant_prevalence_and_one_for_perfect():
    y = [1] * 3 + [0] * 7
    P, Y, M = _grid([0.3] * 10, y)
    assert abs(brier_skill(P, Y, M)) < 1e-9
    P, Y, M = _grid(y, y)
    assert abs(brier_skill(P, Y, M) - 1) < 1e-9


def test_unknown_cells_are_ignored():
    P = np.array([0.9, 0.1, 0.9]).reshape(1, 1, 3)
    Y = np.array([1, 0, 0], float).reshape(1, 1, 3)
    M = np.array([1, 1, 0], float).reshape(1, 1, 3)          # the overconfident third cell is unknown
    assert abs(brier_skill(P, Y, M) - (1 - 0.01 / 0.25)) < 1e-9
