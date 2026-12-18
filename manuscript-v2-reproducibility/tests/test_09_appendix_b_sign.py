"""Test 9: Appendix B Eqn B-1 sign -- one missing minus inverts F.

Setup:
    Same toy model as Test 1.
    Maren's Eqn B-1 (as written in the SOURCE A text extraction) is:
        H = sum_i integral q(x_i) ln p(x_i, y_i | theta)    -- NO minus sign
    Standard expected energy: U[q] = -E_q[ln p].

Acceptance (script functions vs. tests/oracle.py):
    B-1 as written = -1.637723 and U = +1.637723 at uniform q.
    F = U - H[q] = 0.944576 equals F's definition and the script's Form 2.
    F from B-1 as written = -2.330870, below the surprisal (bound broken).
    The gap is 2 U = 3.2754 nats, printed as 3.275 (v0.1.0 printed 3.276).
    Negating the B-1 term gives F's definition at any q.

Layer-2 caveat:
    The PDF text extraction may have lost a minus sign present in the
    original PDF/LaTeX. Settling this requires direct inspection of the
    original Maren PDF or LaTeX source.
"""

import pytest

import audit_tests_v2 as script

from . import oracle

UNIFORM = (0.5, 0.5)


def test_maren_as_written_negative():
    h = script.b1_as_written(UNIFORM)
    assert h == pytest.approx(-oracle.expected_energy(UNIFORM), abs=1e-12)   # -1.6377230882
    assert h < 0


def test_standard_form_positive():
    u = script.expected_energy(UNIFORM)
    assert u == pytest.approx(oracle.expected_energy(UNIFORM), abs=1e-12)    # +1.6377230882
    assert u > 0


def test_F_with_minus_matches_test1():
    """F with the minus sign equals F's definition and the script's Form 2 (KL + surprisal)."""
    f_correct = script.F_standard(UNIFORM)
    assert f_correct == pytest.approx(oracle.free_energy(UNIFORM), abs=1e-12)
    assert f_correct == pytest.approx(script.F_form2(UNIFORM), abs=1e-12)


def test_F_without_minus_is_wrong():
    """F using Maren-as-written: -U - H = -2.330870, below the surprisal 0.371064."""
    f_wrong = script.F_b1_unrepaired(UNIFORM)
    expected = -oracle.expected_energy(UNIFORM) - oracle.entropy(UNIFORM)
    assert f_wrong == pytest.approx(expected, abs=1e-12)
    assert f_wrong < oracle.surprisal()


def test_difference_is_2x_expected_energy():
    """The two F values differ by 2 * E_q[-ln p(y, eta)] = 3.2754 nats (prints as 3.275)."""
    gap = script.F_standard(UNIFORM) - script.F_b1_unrepaired(UNIFORM)
    assert gap == pytest.approx(2 * oracle.expected_energy(UNIFORM), abs=1e-12)
    assert f"{gap:.3f}" == "3.275"


@pytest.mark.parametrize("q1", [0.05, 0.5, 0.95])
def test_one_minus_sign_repairs(q1):
    """Inserting one minus sign in B-1 gives F's definition at any q, not only at uniform q."""
    q = (1 - q1, q1)
    repaired = -script.b1_as_written(q) - script.entropy_discrete(q)
    assert repaired == pytest.approx(oracle.free_energy(q), abs=1e-12)
