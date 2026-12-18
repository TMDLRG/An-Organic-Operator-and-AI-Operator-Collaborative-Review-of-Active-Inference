"""Test 3: support mismatch -- KL diverges; A2 is essential.

Setup:
    p(eta=0)=0.3, p(eta=1)=0.7.
    p(y=1|eta=0) = 0.0 (likelihood is zero on eta=0 for y=1).
    p(y=1|eta=1) = 1.0.
    Observe y=1.
    Then exact posterior = (0, 1) (degenerate).

Acceptance:
    For q with q(eta=0) > 0, KL(q || posterior) = +inf (oracle). The script's
    kl_discrete must detect this and raise ValueError("Support mismatch ...")
    rather than return a finite number or fail with a different error. (Plain
    Python division would raise ZeroDivisionError; the script checks the
    support first.)
"""

import math

import pytest

import audit_tests_v2 as script

from . import oracle

EXACT_POST_T3 = oracle.posterior(oracle.PRIOR, oracle.LIK_Y1_T3)


def test_exact_posterior_is_degenerate():
    assert script.post_t3 == tuple(float(p) for p in EXACT_POST_T3)
    assert script.post_t3 == (0.0, 1.0)


def test_uniform_q_raises_support_mismatch():
    """Uniform q has q(eta=0) = 0.5 > 0 but posterior(eta=0) = 0."""
    q = (0.5, 0.5)
    assert oracle.kl(q, EXACT_POST_T3) == math.inf
    with pytest.raises(ValueError, match="Support mismatch"):
        script.kl_discrete(q, script.post_t3)


def test_q_at_posterior_is_zero():
    """q equal to the degenerate posterior has KL = 0: the q_i = 0 term must be skipped (0 ln 0 = 0)."""
    q = (0.0, 1.0)
    assert script.kl_discrete(q, script.post_t3) == 0.0
    # The same zero-mass convention off the posterior: KL((0, 1) || prior) = ln(1 / 0.7).
    assert script.kl_discrete(q, script.p_eta) == pytest.approx(oracle.kl(q, oracle.PRIOR), abs=1e-12)


def test_almost_degenerate_q_still_raises():
    """Any q(eta=0) > 0, however small, gives KL = +inf here; the script must still raise.

    Renamed from test_almost_degenerate_q_finite_KL, whose name claimed a finite
    KL while its assertion expected an error. The measured behaviour is +inf.
    """
    q = (1e-10, 1 - 1e-10)
    assert oracle.kl(q, EXACT_POST_T3) == math.inf
    with pytest.raises(ValueError, match="Support mismatch"):
        script.kl_discrete(q, script.post_t3)
