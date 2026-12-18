"""Test 5: sign convention -- F + ELBO = 0; wrong-direction wording falsified.

Numerically falsifies the wording in Maren TR-2019-01v6 line 319:
   "the free energy for the model is a lower bound for the free energy of
    the external system"

Under the standard convention (F = -ELBO; F upper-bounds surprisal),
F is a lower bound on -ln p(y) iff F <= -ln p(y) for every q. For uniform q
in the toy model, F = 0.944576 and -ln p(y) = 0.371064, a counterexample.

The tests use the script's F_form1, ELBO and surprisal and compare them with
values computed independently in tests/oracle.py.
"""

import pytest

import audit_tests_v2 as script

from . import oracle

UNIFORM = (0.5, 0.5)


def test_F_plus_ELBO_is_zero():
    """F = -ELBO at uniform q: exactly 0 in the script (it prints 0.00e+00), and
    each term equals its own independent definition."""
    assert script.F_form1(UNIFORM) + script.ELBO(UNIFORM) == 0.0
    assert script.F_form1(UNIFORM) == pytest.approx(oracle.free_energy(UNIFORM), abs=1e-12)
    assert script.ELBO(UNIFORM) == pytest.approx(oracle.elbo(UNIFORM), abs=1e-12)


def test_wrong_direction_wording_is_false():
    """'F is a lower bound on surprisal' needs F <= surprisal at every q; uniform q is a counterexample."""
    f = script.F_form1(UNIFORM)
    assert f == pytest.approx(oracle.free_energy(UNIFORM), abs=1e-12)       # 0.944576
    assert script.surprisal == pytest.approx(oracle.surprisal(), abs=1e-12)  # 0.371064
    assert not (f <= script.surprisal), (
        f"Wrong-direction wording predicts F <= surprisal: {f} <= {script.surprisal}"
    )


def test_correct_direction_wording_is_true():
    """'F is an upper bound on surprisal': F >= surprisal on a 0.001 grid of q,
    with the minimum at the exact posterior 21/23 and equal to the surprisal."""
    grid = [k / 1000 for k in range(1, 1000)]
    values = [script.F_form1((1 - g, g)) for g in grid]
    f_min = min(values)
    assert f_min >= script.surprisal - 1e-12
    assert grid[values.index(f_min)] == pytest.approx(float(oracle.posterior()[1]), abs=1e-3)
    assert f_min == pytest.approx(oracle.surprisal(), abs=1e-6)
