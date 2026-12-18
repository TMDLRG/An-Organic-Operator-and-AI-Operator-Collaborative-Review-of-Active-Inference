"""Test 2: bad approximate posterior -- F tracks KL exactly.

Setup: same toy model as Test 1.

Acceptance:
    For every q in the published sweep, the script's F[q] - surprisal equals
    its KL(q || posterior), and both equal KL computed independently
    (tests/oracle.py, exact posterior 21/23, 40-digit logarithms).
    KL is monotone in distance from the exact posterior on each side.
"""

import pytest

import audit_tests_v2 as script

from . import oracle

SWEEP = [0.05, 0.20, 0.50, 0.70, 0.913043, 0.99]
EXACT_Q1 = float(oracle.posterior()[1])   # 21/23 = 0.9130434783...


def script_kl(q1):
    return script.kl_discrete((1 - q1, q1), script.post_eta_given_y1)


@pytest.mark.parametrize("q1", SWEEP)
def test_F_minus_surprisal_equals_KL(q1):
    """F[q] - surprisal == KL(q || posterior), checked against an independent KL."""
    q = (1 - q1, q1)
    kl_ref = oracle.kl(q, oracle.posterior())
    assert script.kl_discrete(q, script.post_eta_given_y1) == pytest.approx(kl_ref, abs=1e-12)
    assert script.F_form1(q) - script.surprisal == pytest.approx(kl_ref, abs=1e-12)


def test_KL_monotone_below_exact():
    """KL decreases as q1 rises toward the exact posterior from below."""
    kls = [script_kl(q1) for q1 in SWEEP if q1 < EXACT_Q1]
    assert len(kls) == 5   # 0.913043 is just below 21/23 = 0.9130434783
    assert all(a > b for a, b in zip(kls, kls[1:])), kls


def test_KL_monotone_above_exact():
    """KL increases as q1 moves above the exact posterior."""
    kls = [script_kl(q1) for q1 in (0.92, 0.95, 0.99, 0.999)]
    assert all(a < b for a, b in zip(kls, kls[1:])), kls


def test_KL_zero_at_exact():
    """KL(q || script posterior) vanishes when q is the true posterior 2/23, 21/23."""
    q = tuple(float(p) for p in oracle.posterior())
    assert abs(script.kl_discrete(q, script.post_eta_given_y1)) < 1e-15
