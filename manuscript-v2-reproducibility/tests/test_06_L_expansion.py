"""Test 6: L(s, a, r) expansion -- iid surprisal vs. literal repeated form.

This test deliberately uses an EXPLICIT data vector (not RNG-derived) to
eliminate the RNG-version dependency that caused the audit to surface a
discrepancy in v1.

The data vector (0, 1, 1, 1, 0) has 3 ones and 2 zeros.
With p(y=1) = 0.7 (so p(y=0) = 0.3), the iid surprisal is:

    -sum_i ln p(y_i) = 2 * (-ln 0.3) + 3 * (-ln 0.7)
                     = 2 * 1.20397 + 3 * 0.35667
                     = 3.47797

Critical reproducibility note:
    v1 manuscript and prior audit Test Notes both reported 3.456 for this
    sample. That number is arithmetically incorrect. The correct value is
    3.4780.

Known inconsistency (documented, not fixed): the report's literal form
-I ln p(y=1) uses p(y=1) = 0.69, the Test 1 marginal, while the data are
scored with p = 0.7. With the same p the two coincide for all-equal data;
with 0.69 they do not (1.7834 vs 1.8553 nats). See
test_literal_form_uses_p_0_69_not_0_7.

The tests use the script's iid_surprisal, per_obs_probs and
literal_expansion and compare them with 40-digit values from tests/oracle.py.
"""

import itertools
from fractions import Fraction

import pytest

import audit_tests_v2 as script

from . import oracle

P_ONE = Fraction("0.7")


def test_data_vector_and_per_obs_probs():
    """The script scores the manuscript's vector: ones get p = 0.7, zeros get 1 - p = 0.3."""
    assert script.y_data == (0, 1, 1, 1, 0)
    probs = script.per_obs_probs(script.y_data, script.p_one)
    assert list(probs) == pytest.approx([0.3, 0.7, 0.7, 0.7, 0.3], abs=1e-15)


def test_iid_surprisal_correct_value():
    """The iid surprisal is 3.4780 nats, not 3.456 (v1's number)."""
    value = script.iid_surprisal(script.y_data, script.p_one)
    assert value == pytest.approx(oracle.iid_surprisal((0, 1, 1, 1, 0), P_ONE), abs=1e-12)
    assert abs(value - 3.456) > 0.02


def test_literal_expansion_value():
    """Literal '-I * ln p(y=1)' with the report's p(y=1) = 0.69."""
    value = script.literal_expansion(script.I, script.literal_marginal_p)
    assert value == pytest.approx(oracle.literal(5, Fraction("0.69")), abs=1e-12)


def test_iid_surprisal_differs_from_literal():
    """The report's two numbers differ by 1.622652 nats."""
    diff = (script.iid_surprisal(script.y_data, script.p_one)
            - script.literal_expansion(script.I, script.literal_marginal_p))
    expected = oracle.iid_surprisal((0, 1, 1, 1, 0), P_ONE) - oracle.literal(5, Fraction("0.69"))
    assert diff == pytest.approx(expected, abs=1e-12)
    assert abs(diff) > 1.0


def test_decomposition_components():
    """iid surprisal depends on the data only through the counts:
    -(n0 ln 0.3 + n1 ln 0.7), checked for all 32 binary vectors of length 5."""
    for data in itertools.product((0, 1), repeat=5):
        n1 = sum(data)
        assert script.iid_surprisal(data, script.p_one) == pytest.approx(
            oracle.count_form(5 - n1, n1, P_ONE), abs=1e-12
        ), data


def test_homogeneous_data_makes_them_coincide():
    """If all y_i = 1 and the SAME p is used, iid surprisal == literal -I * ln p."""
    homo = (1, 1, 1, 1, 1)
    iid = script.iid_surprisal(homo, script.p_one)
    assert iid == pytest.approx(script.literal_expansion(5, script.p_one), abs=1e-12)
    assert iid == pytest.approx(oracle.literal(5, P_ONE), abs=1e-12)   # 1.7833747


def test_literal_form_uses_p_0_69_not_0_7():
    """Documents a mismatch: the report's literal form uses p = 0.69 while the data use 0.7,
    so even all-equal data do not reproduce the printed 1.8553 (measured: 1.7834).
    Update this test if the author changes literal_marginal_p."""
    assert script.literal_marginal_p == 0.69 and script.p_one == 0.7
    homo_iid = script.iid_surprisal((1, 1, 1, 1, 1), script.p_one)
    printed_literal = script.literal_expansion(script.I, script.literal_marginal_p)
    assert printed_literal - homo_iid == pytest.approx(
        oracle.literal(5, Fraction("0.69")) - oracle.literal(5, P_ONE), abs=1e-12
    )
    assert printed_literal - homo_iid == pytest.approx(0.0719437, abs=1e-7)
