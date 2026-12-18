"""Test 10: Bethe / Kikuchi cluster expansion vs. F[q] -- structural similarity.

This is a *demonstration* (not a proof): a generic 2-site Bethe cluster
expansion free energy and the active-inference F[q] take different values
at analogous "configurations". Both have the energy-minus-entropy form,
but they are different functionals on different objects.

A full CVM-vs-F[q] comparison would require implementing Maren's specific
configuration-variable apparatus (x_i, y_i, w_i, z_i with degeneracy
weights beta_i, gamma_i) from SOURCE A Appendix C; that is out of scope
for this audit.

Setup:
    h = exp(2 * epsilon_1) = 1.2  (from Maren Sec 8 example)
    Equiprobable single-site marginals: p(A) = p(B) = 0.5
    Equiprobable pair marginals: p(AA) = p(AB) = p(BA) = p(BB) = 0.25

Bethe free energy (script's bethe_terms):
    F_bethe = energy - (H_pair - H_site)
    where energy   = -ln(h) * (p_AA + p_BB - p_AB - p_BA)

Independent checks (tests/oracle.py): the correlation and energy by
enumerating the four pair states with spins A = +1, B = -1 and pair weight
h**(s s'); entropies as exact logarithms; and the whole functional against
the zero-field 1-D chain. For a chain (a tree) the Bethe free energy is
exact, so minimising the script's F over pair marginals must give the
per-site free energy -ln(Z_{n+1} / Z_n) from brute-force enumeration,
-ln(h + 1/h) = -0.709676.
"""

import math
from fractions import Fraction

import pytest

import audit_tests_v2 as script

from . import oracle

PUBLISHED_SITE = (script.p_A, script.p_B)
PUBLISHED_PAIR = (script.p_AA, script.p_AB, script.p_BA, script.p_BB)
CORRELATED_PAIR = (0.4, 0.1, 0.1, 0.4)
PAIRS = {"published_uniform": PUBLISHED_PAIR, "correlated": CORRELATED_PAIR}
UNIFORM_Q = (0.5, 0.5)


def published():
    return script.bethe_terms(script.h, PUBLISHED_SITE, PUBLISHED_PAIR)


def site_of(pair):
    return (pair[0] + pair[1], pair[2] + pair[3])


def golden_section_min(f, lo, hi, iterations=200):
    inv_phi = (math.sqrt(5) - 1) / 2
    a, b = lo, hi
    c, d = b - inv_phi * (b - a), a + inv_phi * (b - a)
    for _ in range(iterations):
        if f(c) < f(d):
            b = d
        else:
            a = c
        c, d = b - inv_phi * (b - a), a + inv_phi * (b - a)
    return (a + b) / 2


@pytest.mark.parametrize("name", list(PAIRS))
def test_correlation_matches_spin_expectation(name):
    """correlation = E[s s'] over pair states: 0 at the published uniform marginals.

    Replaces test_correlation_zero_under_uniform, which checked 0.25+0.25-0.25-0.25 == 0.
    """
    pair = PAIRS[name]
    t = script.bethe_terms(script.h, site_of(pair), pair)
    assert t.correlation == pytest.approx(oracle.spin_correlation(pair), abs=1e-12)


@pytest.mark.parametrize("name", list(PAIRS))
def test_energy_matches_pair_enumeration(name):
    """energy = E_p[-ln weight] with weight h (aligned) or 1/h (anti-aligned): 0 at the published point.

    Replaces test_energy_zero_at_zero_correlation, which checked -ln(1.2) * 0 == 0.
    """
    pair = PAIRS[name]
    t = script.bethe_terms(script.h, site_of(pair), pair)
    assert t.energy == pytest.approx(oracle.pair_energy(Fraction("1.2"), pair), abs=1e-12)


def test_pair_entropy_value():
    """H_pair = ln(4) for 4 equiprobable states."""
    assert published().H_pair == pytest.approx(float(oracle.ln(4)), abs=1e-12)


def test_site_entropy_value():
    """H_site = ln(2) for 2 equiprobable states."""
    assert published().H_site == pytest.approx(float(oracle.ln(2)), abs=1e-12)


def test_bethe_F_value():
    """F_bethe = 0 - (ln 4 - ln 2) = -ln 2."""
    assert published().F == pytest.approx(-float(oracle.ln(2)), abs=1e-12)


def test_active_inference_F_value():
    """F[q] for the toy with uniform q is 0.945 (F's definition, Test 1 model)."""
    assert script.F_form1(UNIFORM_Q) == pytest.approx(oracle.free_energy(UNIFORM_Q), abs=1e-12)


def test_two_functionals_take_different_values():
    """F_bethe != F[q] at analogous 'uniform' configurations: they differ by 1.637723 nats."""
    gap = abs(published().F - script.F_form1(UNIFORM_Q))
    assert gap == pytest.approx(oracle.free_energy(UNIFORM_Q) + float(oracle.ln(2)), abs=1e-12)
    assert gap > 1.0


def test_bethe_functional_minimum_is_exact_chain_free_energy():
    """Minimising the script's F_bethe over symmetric pair marginals gives the exact
    per-site free energy of the zero-field 1-D chain (brute-force enumeration).

    Replaces test_both_have_energy_minus_entropy_structure, which compared an
    expression with itself. A wrong energy convention or entropy correction moves
    this minimum.
    """
    def F_of(c):
        pair = ((1 + c) / 4, (1 - c) / 4, (1 - c) / 4, (1 + c) / 4)
        return script.bethe_terms(script.h, (0.5, 0.5), pair).F

    c_min = golden_section_min(F_of, -0.99, 0.99)
    exact = oracle.chain_free_energy_per_site(Fraction("1.2"))   # -ln(1.2 + 1/1.2)
    assert F_of(c_min) == pytest.approx(exact, abs=1e-10)
