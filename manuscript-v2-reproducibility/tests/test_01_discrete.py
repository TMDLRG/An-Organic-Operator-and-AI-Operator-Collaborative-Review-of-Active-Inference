"""Test 1: discrete two-state model -- master identity and bound.

Setup (Appendix C.1):
    eta in {0, 1}; p(eta=0) = 0.3, p(eta=1) = 0.7.
    p(y=1 | eta=0) = 0.2, p(y=1 | eta=1) = 0.9.
    Observe y = 1.

These tests exercise the functions in audit_tests_v2.py that print the
published Test 1 table (evidence, posterior, F_form1, F_form2, ELBO) and
compare them with tests/oracle.py, which restates the model with exact
rational parameters and computes each quantity from its definition with
40-digit logarithms.

Acceptance:
    1. Both forms of F[q] equal F's definition E_q[ln q - ln p(y, eta)].
    2. F[q] >= surprisal at every q.
    3. Equality F[q] = surprisal at q = exact posterior.
    4. F[q] = -ELBO[q], with the ELBO taken from its own definition
       ln p(y) - KL(q || posterior) rather than as the negative of F.

This test is fully deterministic; no RNG.
"""

import pytest

import audit_tests_v2 as script

from . import oracle

Q1_SWEEP = [0.5, 0.913043, 0.95, 0.05, 0.99]


def q_of(q1):
    return (1 - q1, q1)


def test_marginal_evidence():
    """p(y=1) = 0.2 * 0.3 + 0.9 * 0.7 = 69/100 (enumerated exactly)."""
    assert script.p_y1 == pytest.approx(float(oracle.evidence()), abs=1e-12)


def test_surprisal_value():
    assert script.surprisal == pytest.approx(oracle.surprisal(), abs=1e-12)


def test_exact_posterior():
    """Posterior is (2/23, 21/23) exactly."""
    expected = [float(p) for p in oracle.posterior()]
    assert list(script.post_eta_given_y1) == pytest.approx(expected, abs=1e-12)


@pytest.mark.parametrize("q1", Q1_SWEEP)
def test_two_forms_agree(q1):
    """Form 1 (energy - entropy) and Form 2 (KL + surprisal) both equal F's definition."""
    q = q_of(q1)
    f_def = oracle.free_energy(q)
    assert script.F_form1(q) == pytest.approx(f_def, abs=1e-12)
    assert script.F_form2(q) == pytest.approx(f_def, abs=1e-12)


@pytest.mark.parametrize("q1", [0.05, 0.20, 0.5, 0.7, 0.913043, 0.95, 0.99])
def test_bound_holds(q1):
    """F[q] >= surprisal at every q, for the script's F and surprisal."""
    q = q_of(q1)
    assert script.F_form1(q) >= script.surprisal - 1e-12


def test_bound_tight_at_exact_posterior():
    """F[q] = surprisal when q is the exact posterior (taken from the oracle)."""
    q = tuple(float(p) for p in oracle.posterior())
    assert script.F_form1(q) == pytest.approx(oracle.surprisal(), abs=1e-12)
    assert script.F_form1(script.post_eta_given_y1) == pytest.approx(script.surprisal, abs=1e-12)


@pytest.mark.parametrize("q1", Q1_SWEEP)
def test_F_equals_minus_ELBO(q1):
    """F[q] = -ELBO[q], with ELBO = ln p(y) - KL(q || posterior) computed independently."""
    q = q_of(q1)
    elbo_ref = oracle.elbo(q)
    assert script.ELBO(q) == pytest.approx(elbo_ref, abs=1e-12)
    assert script.F_form1(q) == pytest.approx(-elbo_ref, abs=1e-12)
    assert script.F_form1(q) + script.ELBO(q) == pytest.approx(0.0, abs=1e-12)
