"""Independent reference values for the pytest harness.

The tests import audit_tests_v2.py (the script that prints the published
output) and compare its results with the values computed here. To keep that
comparison meaningful, this module never imports audit_tests_v2.py and never
reuses its formulas:

* Discrete models are restated from the manuscript (Appendix C) with exact
  rational parameters (fractions.Fraction). Evidence, posteriors and joints
  are computed by enumerating states; logarithms are 40-significant-digit
  decimal.Decimal.ln values, not math.log.
* Gaussian quantities are computed by numerical quadrature of densities
  written out from their definitions, not with the closed-form Gaussian
  formulas the script uses.
* Markov-blanket residuals are computed in exact rational arithmetic, so a
  residual that should vanish is exactly zero.

Functions return Python floats unless noted, so tests can compare them with
pytest.approx.
"""

import math
from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import product

PREC = 40   # significant digits for decimal logarithms


def exact(x):
    """Exact rational value. Strings are read as decimals; floats at their binary value."""
    return x if isinstance(x, Fraction) else Fraction(x)


def _dec(x):
    x = exact(x)
    with localcontext(prec=PREC):
        return Decimal(x.numerator) / Decimal(x.denominator)


def ln(x):
    """Natural log of a positive rational as a 40-digit Decimal."""
    with localcontext(prec=PREC):
        return _dec(x).ln()


# -----------------------------------------------------------------------------
# Discrete two-state model (Appendix C.1; Tests 1, 2, 5, 9, 10, 11)
#   p(eta=1) = 0.7, p(y=1 | eta=0) = 0.2, p(y=1 | eta=1) = 0.9, y = 1.
# -----------------------------------------------------------------------------
PRIOR = (Fraction("0.3"), Fraction("0.7"))
LIK_Y1 = (Fraction("0.2"), Fraction("0.9"))
# Test 3 (Appendix C.3): p(y=1 | eta=0) = 0, p(y=1 | eta=1) = 1.
LIK_Y1_T3 = (Fraction(0), Fraction(1))


def joint(prior=PRIOR, lik=LIK_Y1):
    """p(y=1, eta) for each eta (exact)."""
    return tuple(pr * li for pr, li in zip(prior, lik))


def evidence(prior=PRIOR, lik=LIK_Y1):
    """p(y=1) by summing the joint over eta (exact)."""
    return sum(joint(prior, lik), Fraction(0))


def posterior(prior=PRIOR, lik=LIK_Y1):
    """p(eta | y=1) (exact)."""
    z = evidence(prior, lik)
    return tuple(j / z for j in joint(prior, lik))


def surprisal(prior=PRIOR, lik=LIK_Y1):
    """-ln p(y=1)."""
    with localcontext(prec=PREC):
        return float(-ln(evidence(prior, lik)))


def kl(q, p):
    """KL(q || p) = sum_i q_i ln(q_i / p_i); +inf if some q_i > 0 where p_i = 0."""
    with localcontext(prec=PREC):
        total = Decimal(0)
        for qi, pi in zip(q, p):
            qi, pi = exact(qi), exact(pi)
            if qi == 0:
                continue
            if pi == 0:
                return math.inf
            total += _dec(qi) * ln(qi / pi)
        return float(total)


def entropy(q):
    """H[q] = -sum_i q_i ln q_i."""
    with localcontext(prec=PREC):
        return float(-sum((_dec(qi) * ln(qi) for qi in map(exact, q) if qi > 0), Decimal(0)))


def free_energy(q, prior=PRIOR, lik=LIK_Y1):
    """F[q] from its definition: E_q[ln q(eta) - ln p(y=1, eta)]."""
    with localcontext(prec=PREC):
        total = Decimal(0)
        for qi, j in zip(map(exact, q), joint(prior, lik)):
            if qi > 0:
                total += _dec(qi) * (ln(qi) - ln(j))
        return float(total)


def elbo(q, prior=PRIOR, lik=LIK_Y1):
    """Evidence lower bound in Beal's form: ln p(y) - KL(q || p(eta | y))."""
    with localcontext(prec=PREC):
        return float(ln(evidence(prior, lik))) - kl(q, posterior(prior, lik))


def expected_energy(q, prior=PRIOR, lik=LIK_Y1):
    """U[q] = E_q[-ln p(y=1, eta)]."""
    with localcontext(prec=PREC):
        return float(sum((-_dec(qi) * ln(j) for qi, j in zip(map(exact, q), joint(prior, lik))
                          if qi > 0), Decimal(0)))


def expected_log_lik(q, lik=LIK_Y1):
    """E_q[ln p(y=1 | eta)]."""
    with localcontext(prec=PREC):
        return float(sum((_dec(qi) * ln(li) for qi, li in zip(map(exact, q), lik) if qi > 0),
                         Decimal(0)))


# -----------------------------------------------------------------------------
# Test 6: iid Bernoulli surprisal (Appendix C.6)
# -----------------------------------------------------------------------------
def iid_surprisal(data, p1):
    """-sum_i ln p(y_i), one term per observation."""
    p1 = exact(p1)
    with localcontext(prec=PREC):
        return float(-sum((ln(p1 if y == 1 else 1 - p1) for y in data), Decimal(0)))


def count_form(n_zeros, n_ones, p1):
    """-(n0 ln(1 - p) + n1 ln p): the same quantity written with counts."""
    p1 = exact(p1)
    with localcontext(prec=PREC):
        return float(-(n_zeros * ln(1 - p1) + n_ones * ln(p1)))


def literal(n, p):
    """The repeated-term form -n ln p."""
    with localcontext(prec=PREC):
        return float(-n * ln(p))


# -----------------------------------------------------------------------------
# Quadrature (Tests 4, 7, 11)
# -----------------------------------------------------------------------------
def log_normal_pdf(x, mean, var):
    """ln N(x; mean, var), written out from the density."""
    return -0.5 * math.log(2.0 * math.pi * var) - (x - mean) ** 2 / (2.0 * var)


def normal_pdf(x, mean, var):
    return math.exp(log_normal_pdf(x, mean, var))


def integrate(f, lo, hi, n=4000):
    """Composite trapezoid rule on [lo, hi].

    For smooth integrands that are negligible at both ends (Gaussian tails at
    14 standard deviations are below 1e-42) the trapezoid rule converges
    geometrically in the step size, so n = 4000 is far below 1e-12 error.
    """
    step = (hi - lo) / n
    inner = math.fsum(f(lo + k * step) for k in range(1, n))
    return step * (inner + 0.5 * (f(lo) + f(hi)))


WIDTH = 14.0   # integration half-width in standard deviations


def expect(f, mean, var):
    """E[f(x)] for x ~ N(mean, var), by quadrature."""
    sd = math.sqrt(var)
    return integrate(lambda x: f(x) * normal_pdf(x, mean, var),
                     mean - WIDTH * sd, mean + WIDTH * sd)


# Gaussian conjugate model (Appendix C.4): eta ~ N(0, 4), y | eta ~ N(eta, 1), y = 1.5.
G_PRIOR_MEAN = 0.0
G_PRIOR_VAR = 4.0
G_LIK_VAR = 1.0
G_Y = 1.5
G_RANGE = (-40.0, 40.0)   # 20 prior standard deviations each side


def g_log_joint(eta):
    """ln p(y=1.5, eta) = ln N(1.5; eta, 1) + ln N(eta; 0, 4)."""
    return log_normal_pdf(G_Y, eta, G_LIK_VAR) + log_normal_pdf(eta, G_PRIOR_MEAN, G_PRIOR_VAR)


def g_evidence():
    """p(y=1.5) = integral of p(y=1.5, eta) d eta."""
    return integrate(lambda e: math.exp(g_log_joint(e)), *G_RANGE)


def g_surprisal():
    return -math.log(g_evidence())


def g_posterior_moments():
    """Posterior mean and variance by quadrature of p(y, eta) / p(y)."""
    z = g_evidence()
    mean = integrate(lambda e: e * math.exp(g_log_joint(e)), *G_RANGE) / z
    var = integrate(lambda e: (e - mean) ** 2 * math.exp(g_log_joint(e)), *G_RANGE) / z
    return mean, var


def g_kl(m_q, v_q, m_p, v_p):
    """KL(N(m_q, v_q) || N(m_p, v_p)) = E_q[ln q - ln p], by quadrature."""
    return expect(lambda x: log_normal_pdf(x, m_q, v_q) - log_normal_pdf(x, m_p, v_p), m_q, v_q)


def g_free_energy(m_q, v_q):
    """F[q] from its definition, E_q[ln q(eta) - ln p(y=1.5, eta)], by quadrature."""
    return expect(lambda x: log_normal_pdf(x, m_q, v_q) - g_log_joint(x), m_q, v_q)


def g_expected_log_lik(m_q, v_q):
    """E_q[ln N(y=1.5; eta, 1)], by quadrature."""
    return expect(lambda x: log_normal_pdf(G_Y, x, G_LIK_VAR), m_q, v_q)


# -----------------------------------------------------------------------------
# Test 8: Markov-blanket conditional independence (Appendix C.8), exact
#   p(eta=1) = 0.6; p(s=1 | eta) = (0.3, 0.8); p(r=1 | s) = (0.2, 0.7); a = r.
# Matrices are row-stochastic: M[row][column].
# -----------------------------------------------------------------------------
T8_P_ETA = (Fraction("0.4"), Fraction("0.6"))
T8_P_S_ETA = ((Fraction("0.7"), Fraction("0.3")), (Fraction("0.2"), Fraction("0.8")))
T8_P_R_S = ((Fraction("0.8"), Fraction("0.2")), (Fraction("0.3"), Fraction("0.7")))
COPY = ((Fraction(1), Fraction(0)), (Fraction(0), Fraction(1)))                    # a = r
NOISY_COPY = ((Fraction("0.9"), Fraction("0.1")), (Fraction("0.1"), Fraction("0.9")))  # a = r w.p. 0.9


def chain_joint(p_eta, p_s_eta, p_r_s, p_a_r):
    """p(eta, s, r, a) = p(eta) p(s | eta) p(r | s) p(a | r): the blanket structure."""
    return {(e, s, r, a): p_eta[e] * p_s_eta[e][s] * p_r_s[s][r] * p_a_r[r][a]
            for e, s, r, a in product((0, 1), repeat=4)}


def direct_edge_joint(p_eta, p_s_eta, p_r_eta, p_a_r):
    """p(eta, s, r, a) = p(eta) p(s | eta) p(r | eta) p(a | r): r depends on eta
    directly, bypassing s, so eta and r are not independent given (s, a) unless
    a pins r down."""
    return {(e, s, r, a): p_eta[e] * p_s_eta[e][s] * p_r_eta[e][r] * p_a_r[r][a]
            for e, s, r, a in product((0, 1), repeat=4)}


def ci_residuals(joint_exact):
    """{(s, a): (p(b), max |p(eta, r | b) - p(eta | b) p(r | b)|)} in exact arithmetic."""
    out = {}
    for s, a in product((0, 1), repeat=2):
        p_b = sum(joint_exact[(e, s, r, a)] for e, r in product((0, 1), repeat=2))
        if p_b == 0:
            out[(s, a)] = (p_b, None)
            continue
        cond = {(e, r): joint_exact[(e, s, r, a)] / p_b for e, r in product((0, 1), repeat=2)}
        p_e = {e: cond[(e, 0)] + cond[(e, 1)] for e in (0, 1)}
        p_r = {r: cond[(0, r)] + cond[(1, r)] for r in (0, 1)}
        out[(s, a)] = (p_b, max(abs(cond[(e, r)] - p_e[e] * p_r[r])
                                for e, r in product((0, 1), repeat=2)))
    return out


# -----------------------------------------------------------------------------
# Test 10: two-state (A/B) pair statistics and the 1-D chain
#   Pair order (AA, AB, BA, BB); spin A = +1, B = -1. Pair weight is h for an
#   aligned pair and 1/h for an anti-aligned pair, i.e. weight = h**(s s'),
#   energy = -ln(weight).
# -----------------------------------------------------------------------------
_SPIN = {"A": 1, "B": -1}
_PAIRS = ("AA", "AB", "BA", "BB")


def spin_correlation(pair):
    """E[s s'] over the four pair states."""
    pair = dict(zip(_PAIRS, map(exact, pair)))
    return float(sum((pair[x + y] * _SPIN[x] * _SPIN[y] for x, y in product("AB", repeat=2)),
                     Fraction(0)))


def pair_energy(h_param, pair):
    """E_p[-ln weight(x, x')] by enumerating the four pair states."""
    pair = dict(zip(_PAIRS, map(exact, pair)))
    with localcontext(prec=PREC):
        return float(sum((_dec(pair[x + y]) * -(_SPIN[x] * _SPIN[y]) * ln(h_param)
                          for x, y in product("AB", repeat=2)), Decimal(0)))


def open_chain_partition(n_sites, h_param):
    """Z = sum over all 2**n spin configurations of prod over bonds h**(s_i s_i+1) (exact)."""
    h_param = exact(h_param)
    z = Fraction(0)
    for spins in product((1, -1), repeat=n_sites):
        w = Fraction(1)
        for s1, s2 in zip(spins, spins[1:]):
            w *= h_param if s1 == s2 else 1 / h_param
        z += w
    return z


def chain_free_energy_per_site(h_param, n_sites=10):
    """-ln(Z_{n+1} / Z_n): free energy added by one more site of the zero-field chain.

    Computed by brute-force enumeration; for an open chain this ratio is exact
    (it equals the largest transfer-matrix eigenvalue h + 1/h)."""
    with localcontext(prec=PREC):
        return float(-ln(open_chain_partition(n_sites + 1, h_param)
                         / open_chain_partition(n_sites, h_param)))
