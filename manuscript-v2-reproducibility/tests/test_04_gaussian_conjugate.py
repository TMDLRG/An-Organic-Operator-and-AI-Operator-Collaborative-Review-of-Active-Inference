"""Test 4: Gaussian conjugate model -- continuous bound via closed-form KL.

(Formerly test_04_gaussian_mc.py. No Monte Carlo is used anywhere.)

Setup:
    Prior:      eta ~ N(0, 4)  (variance 4)
    Likelihood: y | eta ~ N(eta, 1)
    Observed:   y = 1.5

The script computes the posterior N(1.2, 0.8), the surprisal
0.5 ln(2 pi 5) + 1.5^2 / 10 and F[q] = surprisal + KL(q || posterior) from
closed-form Gaussian formulas. tests/oracle.py computes the same quantities
by numerical quadrature of the densities: the evidence as the integral of
p(y | eta) p(eta), the posterior moments from p(y, eta) / p(y), KL as
E_q[ln q - ln p], and F from its definition E_q[ln q - ln p(y, eta)].
Because the script defines F as surprisal + KL, "F >= surprisal" there only
restates KL >= 0; comparing with F from its definition is what tests the
bound in the continuous case.

Acceptance:
    Script and quadrature agree to 1e-12. Measured gaps F - surprisal:
    0 (exact posterior), 0.913428 (N(0, 1)), 0.704901 (N(1.5, 0.09)).
"""

import pytest

import audit_tests_v2 as script

from . import oracle


def test_posterior_parameters():
    mean, var = oracle.g_posterior_moments()
    assert script.post_mean == pytest.approx(mean, abs=1e-12)
    assert script.post_var == pytest.approx(var, abs=1e-12)
    assert script.post_prec == pytest.approx(1.0 / var, abs=1e-12)


def test_surprisal_value():
    """-ln of the integral of p(y=1.5 | eta) p(eta) d eta."""
    assert script.surprisal_g == pytest.approx(oracle.g_surprisal(), abs=1e-12)


def test_exact_posterior_zero_KL():
    """At q = posterior, F from its definition equals the surprisal (bound is tight)."""
    mean, var = oracle.g_posterior_moments()
    assert oracle.g_free_energy(mean, var) == pytest.approx(script.surprisal_g, abs=1e-12)
    assert script.F_gaussian(mean, var) == pytest.approx(oracle.g_surprisal(), abs=1e-12)


def test_biased_q_KL_positive():
    """q = N(0, 1): F exceeds the surprisal by 0.913428 (the manuscript's Monte Carlo table says 0.908)."""
    f_def = oracle.g_free_energy(0.0, 1.0)
    gap = f_def - oracle.g_surprisal()
    assert script.F_gaussian(0.0, 1.0) == pytest.approx(f_def, abs=1e-12)
    assert script.F_gaussian(0.0, 1.0) - script.surprisal_g == pytest.approx(gap, abs=1e-12)
    assert gap == pytest.approx(0.913428, abs=5e-7)


def test_overconfident_q_KL_positive():
    """q = N(1.5, 0.09): F exceeds the surprisal by 0.704901 (the manuscript's Monte Carlo table says 0.707)."""
    f_def = oracle.g_free_energy(1.5, 0.09)
    gap = f_def - oracle.g_surprisal()
    assert script.F_gaussian(1.5, 0.09) == pytest.approx(f_def, abs=1e-12)
    assert script.F_gaussian(1.5, 0.09) - script.surprisal_g == pytest.approx(gap, abs=1e-12)
    assert gap == pytest.approx(0.704901, abs=5e-7)


@pytest.mark.parametrize("m_q,v_q,m_p,v_p", [
    (1.2, 0.8, 1.2, 0.8),       # identical: 0
    (0.0, 1.0, 1.2, 0.8),       # biased q vs posterior
    (1.2, 0.8, 0.0, 1.0),       # arguments swapped: KL is not symmetric
    (1.5, 0.09, 1.2, 0.8),      # overconfident q vs posterior
    (1.2, 0.8, 1.5, 0.09),
    (-2.0, 3.0, 0.5, 0.25),
])
def test_closed_form_kl_matches_quadrature(m_q, v_q, m_p, v_p):
    """The script's closed-form KL(N(m_q, v_q) || N(m_p, v_p)) equals E_q[ln q - ln p] by quadrature.

    Replaces test_kl_symmetric_setup, which only evaluated KL(N || N) = 0.
    """
    assert script.kl_two_gaussians(m_q, v_q, m_p, v_p) == pytest.approx(
        oracle.g_kl(m_q, v_q, m_p, v_p), abs=1e-12
    )
