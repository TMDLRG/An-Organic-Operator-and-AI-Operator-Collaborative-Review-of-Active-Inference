"""Test 7: measure transformation -- analytic, no Monte Carlo.

Setup:
    eta ~ N(0, 1)         (so Var(eta) = 1, E[eta^2] = 1)
    r = 2 * eta + 3       (deterministic affine transform)
    Then r ~ N(3, 4)      (mean 3, variance 4 = 2^2 * 1)

The script computes E[eta^2] = 1 and E[r^2] = 13 from Var + mean^2. The tests
recompute them by quadrature (tests/oracle.py): E[r^2] as the integral of
(2 eta + 3)^2 against the N(0, 1) density, which does not use r's
distribution at all.

Change of variables, checked by quadrature over r with the script's inverse
map eta = (r - 3) / 2 and Jacobian |d eta / d r| = 1/2:
    with the Jacobian:     integral = 1 = E[eta^2]
    without the Jacobian:  integral = 2 (measured)
Dropping the Jacobian changes the integral by the factor |dr / d eta| = 2.
The 13 in the report is E[r^2], a different integrand, not the effect of a
missing Jacobian.
"""

import pytest

import audit_tests_v2 as script

from . import oracle

R_RANGE = (3.0 - 28.0, 3.0 + 28.0)   # 14 standard deviations of r ~ N(3, 4)


def script_moments():
    e_eta_sq = script.second_moment(script.T7_ETA_MEAN, script.T7_ETA_VAR)
    r_mean, r_var = script.affine_gaussian(script.T7_ETA_MEAN, script.T7_ETA_VAR,
                                           script.T7_A, script.T7_B)
    return e_eta_sq, r_mean, r_var, script.second_moment(r_mean, r_var)


def substituted_integral(with_jacobian):
    """Integral over r of eta(r)^2 N(eta(r); 0, 1) [* |d eta / d r|]."""
    def integrand(r):
        eta = script.eta_from_r(r)
        value = eta ** 2 * oracle.normal_pdf(eta, 0.0, 1.0)
        return value * script.T7_JACOBIAN if with_jacobian else value
    return oracle.integrate(integrand, *R_RANGE)


def test_eta_second_moment():
    """eta ~ N(0, 1) -> E[eta^2] = 1, by quadrature."""
    e_eta_sq, _, _, _ = script_moments()
    assert e_eta_sq == pytest.approx(oracle.expect(lambda x: x * x, 0.0, 1.0), abs=1e-12)


def test_r_second_moment():
    """r = 2 eta + 3 -> E[r^2] = 13, by quadrature over eta (law of the unconscious statistician)."""
    _, r_mean, r_var, e_r_sq = script_moments()
    assert r_mean == pytest.approx(oracle.expect(lambda e: 2.0 * e + 3.0, 0.0, 1.0), abs=1e-12)
    assert r_var == pytest.approx(oracle.expect(lambda e: (2.0 * e) ** 2, 0.0, 1.0), abs=1e-12)
    assert e_r_sq == pytest.approx(oracle.expect(lambda e: (2.0 * e + 3.0) ** 2, 0.0, 1.0), abs=1e-12)


def test_two_moments_differ_substantially():
    """E[r^2] is 13x E[eta^2]; the printed difference is 12."""
    e_eta_sq, _, _, e_r_sq = script_moments()
    ratio = (oracle.expect(lambda e: (2.0 * e + 3.0) ** 2, 0.0, 1.0)
             / oracle.expect(lambda x: x * x, 0.0, 1.0))
    assert e_r_sq / e_eta_sq == pytest.approx(ratio, abs=1e-12)
    assert e_r_sq - e_eta_sq == pytest.approx(12.0, abs=1e-12)


def test_jacobian_correction():
    """Integral over r with Jacobian d_eta = dr/2 recovers the integral over eta.

    The substituted integral of a function of eta does not depend on a shift in
    the inverse map, so the test also checks that the induced density
    p_eta(eta(r)) * |d eta / d r| has the script's E[r] = 3 and E[r^2] = 13.
    """
    e_eta_sq, r_mean, _, e_r_sq = script_moments()
    assert substituted_integral(with_jacobian=True) == pytest.approx(e_eta_sq, abs=1e-12)

    def induced_moment(power):
        return oracle.integrate(
            lambda r: r ** power * oracle.normal_pdf(script.eta_from_r(r), 0.0, 1.0)
            * script.T7_JACOBIAN,
            *R_RANGE,
        )
    assert induced_moment(0) == pytest.approx(1.0, abs=1e-12)
    assert induced_moment(1) == pytest.approx(r_mean, abs=1e-12)
    assert induced_moment(2) == pytest.approx(e_r_sq, abs=1e-12)


def test_dropping_jacobian_doubles_the_integral():
    """Without the Jacobian the substitution gives 2.0 (measured), not 13 and not an
    order of magnitude: the factor is |dr / d eta| = 1 / Jacobian."""
    without = substituted_integral(with_jacobian=False)
    assert without == pytest.approx(2.0, abs=1e-12)
    assert without * script.T7_JACOBIAN == pytest.approx(script_moments()[0], abs=1e-12)
