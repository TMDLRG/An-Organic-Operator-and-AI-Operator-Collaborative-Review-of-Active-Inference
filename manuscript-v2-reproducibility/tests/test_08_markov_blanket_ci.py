"""Test 8: Markov blanket conditional independence -- machine-precision.

Setup:
    Chain eta -> s -> r -> a, with a deterministically equal to r.
    p(eta=1) = 0.6
    p(s=1 | eta) = (0.3, 0.8)   (rows = eta)
    p(r=1 | s)   = (0.2, 0.7)   (rows = s)
    p(a | r) = delta(a == r)

Claim:
    eta _||_ r | (s, a)         (the active-inference Markov blanket factorization)

What the published construction can and cannot show:
    With a = r, conditioning on a fixes r, so p(eta, r | s, a) factorizes for
    ANY joint in which a copies r, including models that violate the blanket
    structure. test_copy_of_r_cannot_detect_a_direct_edge records this
    (measured residual 0 for a model with a direct eta -> r edge).
    The tests therefore also run the script's residual on:
      * the same chain with a NOISY copy (a = r with probability 0.9), where
        the factorization holds because of the chain structure, and
      * a model where r depends on eta directly, where it must fail
        (measured max residual 189/2888 = 0.06544).
    Reference residuals are computed in exact rational arithmetic
    (tests/oracle.py), where the chain's residual is exactly 0.

Bound:
    max | p(eta, r | b) - p(eta | b) * p(r | b) | < 5e-16 (4 * machine eps).
    v1 cited < 6e-17; the measured residual is 2^-53 = 1.11e-16.
"""

from fractions import Fraction

import pytest

import audit_tests_v2 as script

from . import oracle

BLANKETS = [(0, 0), (0, 1), (1, 0), (1, 1)]
NOISY_FLOAT = ((0.9, 0.1), (0.1, 0.9))
# r depends on eta directly, with the same numbers as p(r | s).
P_R_ETA = oracle.T8_P_R_S


def published_joint():
    return script.build_chain_joint(script.p_eta_t8, script.p_s_eta, script.p_r_s)


def as_floats(joint_exact):
    return {k: float(v) for k, v in joint_exact.items()}


MODELS = {
    "a_copies_r": (None, oracle.COPY),
    "a_noisy_copy_of_r": (NOISY_FLOAT, oracle.NOISY_COPY),
}


def test_joint_normalized():
    """The script's joint equals the exact chain joint entry by entry and sums to 1."""
    joint = published_joint()
    exact = oracle.chain_joint(oracle.T8_P_ETA, oracle.T8_P_S_ETA, oracle.T8_P_R_S, oracle.COPY)
    assert set(joint) == set(exact)
    for key, value in exact.items():
        assert joint[key] == pytest.approx(float(value), abs=1e-15), key
    assert sum(joint.values()) == pytest.approx(1.0, abs=1e-12)


@pytest.mark.parametrize("model", list(MODELS))
@pytest.mark.parametrize("s,a", BLANKETS)
def test_ci_factorization(s, a, model):
    """For blanket b = (s, a), p(eta, r | b) = p(eta | b) * p(r | b) in the chain."""
    p_a_r_float, p_a_r_exact = MODELS[model]
    joint = script.build_chain_joint(script.p_eta_t8, script.p_s_eta, script.p_r_s, p_a_r_float)
    rows = {(row[0], row[1]): row for row in script.ci_residual_table(joint)}
    exact = oracle.ci_residuals(
        oracle.chain_joint(oracle.T8_P_ETA, oracle.T8_P_S_ETA, oracle.T8_P_R_S, p_a_r_exact)
    )
    p_b_exact, residual_exact = exact[(s, a)]
    assert residual_exact == 0
    _, _, p_b, residual = rows[(s, a)]
    assert p_b == pytest.approx(float(p_b_exact), abs=1e-15)
    assert residual < script.ACCEPTANCE_BOUND, (
        f"CI residual {residual:.2e} exceeds {script.ACCEPTANCE_BOUND:.0e}"
    )


def test_overall_max_residual_at_machine_epsilon():
    """Aggregate max residual of the published model: measured 2^-53 = 1.11e-16 (as printed)."""
    overall = script.ci_max_residual(published_joint())
    assert overall == 2.0 ** -53
    assert overall < script.ACCEPTANCE_BOUND


def test_v1_too_tight_bound_documented():
    """v1 claimed max residual < 6e-17; the measured residual of the same construction exceeds it."""
    V1_BOUND = 6e-17
    assert script.ci_max_residual(published_joint()) > V1_BOUND


def test_ci_check_detects_a_direct_eta_to_r_edge():
    """Negative control: r depends on eta directly and a is a noisy copy of r. eta and r are
    then dependent given (s, a); the script's residual must find it (exact 189/2888)."""
    exact_joint = oracle.direct_edge_joint(oracle.T8_P_ETA, oracle.T8_P_S_ETA, P_R_ETA,
                                           oracle.NOISY_COPY)
    exact_max = max(res for _, res in oracle.ci_residuals(exact_joint).values())
    assert exact_max == Fraction(189, 2888)
    measured = script.ci_max_residual(as_floats(exact_joint))
    assert measured == pytest.approx(float(exact_max), abs=1e-15)
    assert measured > 1e6 * script.ACCEPTANCE_BOUND


def test_copy_of_r_cannot_detect_a_direct_edge():
    """Documents the limit of the published construction: with a = r the same broken model
    passes the check (measured residual 0), because conditioning on a fixes r."""
    exact_joint = oracle.direct_edge_joint(oracle.T8_P_ETA, oracle.T8_P_S_ETA, P_R_ETA, oracle.COPY)
    assert all(res == 0 for _, res in oracle.ci_residuals(exact_joint).values())
    assert script.ci_max_residual(as_floats(exact_joint)) < script.ACCEPTANCE_BOUND
