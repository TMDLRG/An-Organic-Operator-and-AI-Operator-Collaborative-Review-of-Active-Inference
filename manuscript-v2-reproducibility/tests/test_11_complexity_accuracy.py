r"""Test 11: Complexity-Accuracy form (third form of Eqn 2.5).

This test verifies the Complexity-Accuracy decomposition of variational free
energy:

    F[q] = D_KL(q(eta|r) || p(eta|m)) - E_q[ln p(y|eta, m)]
           \________________________/   \________________________/
                Complexity                       Accuracy

Derivation (in Phase_P2_OODA.md Sec P2-OODA-3):
    Apply ln p(y, eta) = ln p(y|eta) + ln p(eta) (prior-likelihood factorization)
    to the integrand of F[q]; split the log into KL(q || prior) and the
    expected log-likelihood.

Numerical verification: on the discrete (Test 1) and Gaussian conjugate
(Test 4) setups, the script's Form 3 must agree with its Form 1
(energy-minus-entropy) and Form 2 (KL+surprisal), and all of them with F
computed from its definition in tests/oracle.py (exact enumeration with
40-digit logarithms for the discrete model; quadrature for the Gaussian
model). Each Form 3 term is also checked on its own.

This is one of the three forms of SOURCE B Eqn 2.5; the others are
covered by Test 1 (Form 1, Form 2). v2 manuscript Chapter 2 patch P-12
boxes Form 3 alongside Forms 1 and 2.
"""

import pytest

import audit_tests_v2 as script

from . import oracle

GAUSSIAN_QS = [(1.2, 0.8, "exact"), (0.0, 1.0, "biased"), (1.5, 0.09, "overconfident")]


@pytest.mark.parametrize("q1", [0.5, 0.913043, 0.95, 0.05, 0.99])
def test_three_forms_agree_discrete(q1):
    """All three forms of F[q] equal F's definition (discrete)."""
    q = (1 - q1, q1)
    f_def = oracle.free_energy(q)
    assert script.F_form1(q) == pytest.approx(f_def, abs=1e-12), "Form 1"
    assert script.F_form2(q) == pytest.approx(f_def, abs=1e-12), "Form 2"
    assert script.F_form3_discrete(q) == pytest.approx(f_def, abs=1e-12), "Form 3"


def test_form3_value_uniform_q_discrete():
    """Form 3 at uniform q on the toy model is 0.9445759076..."""
    assert script.F_form3_discrete((0.5, 0.5)) == pytest.approx(
        oracle.free_energy((0.5, 0.5)), abs=1e-12
    )


def test_form3_value_exact_posterior_discrete():
    """Form 3 at the exact posterior (21/23) reduces to the surprisal."""
    q = tuple(float(p) for p in oracle.posterior())
    assert script.F_form3_discrete(q) == pytest.approx(oracle.surprisal(), abs=1e-12)


def test_complexity_is_KL_to_prior():
    """Complexity = D_KL(q || prior): zero when q = prior, the enumerated KL elsewhere.

    Replaces test_complexity_zero_when_q_equals_prior, which only evaluated KL(p || p).
    """
    assert script.complexity_discrete(script.p_eta) == pytest.approx(0.0, abs=1e-15)
    for q1 in (0.05, 0.5, 0.95):
        q = (1 - q1, q1)
        assert script.complexity_discrete(q) == pytest.approx(
            oracle.kl(q, oracle.PRIOR), abs=1e-12
        ), q1


@pytest.mark.parametrize("m_q,v_q,label", GAUSSIAN_QS)
def test_form3_matches_form2_gaussian(m_q, v_q, label):
    """Form 3 and Form 2 both equal F's definition by quadrature (Gaussian)."""
    f_def = oracle.g_free_energy(m_q, v_q)
    assert script.F_gaussian(m_q, v_q) == pytest.approx(f_def, abs=1e-12), f"{label}: Form 2"
    assert script.F_gaussian_form3(m_q, v_q) == pytest.approx(f_def, abs=1e-12), f"{label}: Form 3"


def test_form3_at_exact_posterior_gaussian_equals_surprisal():
    """Form 3 at q = exact posterior (quadrature moments) reduces to the surprisal."""
    mean, var = oracle.g_posterior_moments()
    assert script.F_gaussian_form3(mean, var) == pytest.approx(oracle.g_surprisal(), abs=1e-12)


def test_form3_components_decompose():
    """At uniform q: complexity = KL(q || prior) > 0 and accuracy = E_q[ln p(y|eta)] < 0."""
    q = (0.5, 0.5)
    complexity = script.complexity_discrete(q)
    accuracy = script.accuracy_discrete(q)
    assert complexity == pytest.approx(oracle.kl(q, oracle.PRIOR), abs=1e-12)
    assert accuracy == pytest.approx(oracle.expected_log_lik(q), abs=1e-12)
    assert complexity > 0
    assert accuracy < 0


def test_form3_terms_match_quadrature_gaussian():
    """Each closed-form Gaussian term of the split equals its quadrature value.

    Replaces test_form3_derivation_via_logarithm_split, which checked
    ln(ab) = ln a + ln b.
    """
    for m_q, v_q, label in GAUSSIAN_QS:
        assert script.complexity_gaussian(m_q, v_q) == pytest.approx(
            oracle.g_kl(m_q, v_q, oracle.G_PRIOR_MEAN, oracle.G_PRIOR_VAR), abs=1e-12
        ), f"{label}: complexity"
        assert script.expected_log_lik_gaussian(m_q, v_q) == pytest.approx(
            oracle.g_expected_log_lik(m_q, v_q), abs=1e-12
        ), f"{label}: accuracy"
