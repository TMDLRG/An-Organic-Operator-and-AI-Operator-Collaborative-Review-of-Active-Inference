"""
Reproducibility test suite for Manuscript v2 (the "v2 audit tests").

Standard.
    Every test is deterministic across:
      - Python 3.11, 3.12, 3.13
      - Linux, Windows, macOS
      - x86-64, arm64
    The script uses only the Python standard library (math, sys). numpy is
    not used anywhere in this suite.

    No RNG is used. All Monte Carlo computations have been replaced with
    closed-form analytic expressions. The numerical output of this script
    is bit-identical to reference_output.txt on any IEEE 754 double-precision
    platform.

Structure.
    The computations live in importable functions and module-level model
    constants; main() prints the report. The pytest harness in tests/
    imports these functions and checks them against independently computed
    values (tests/oracle.py), so a wrong formula here fails pytest.

    Each "Test N PASS" line in the summary is computed from that test's own
    checks. If any check fails, the line reads FAIL and the script exits
    with status 1.

History.
    v1 of these tests (file: audit_tests.py in the parent directory) used
    np.random.default_rng(42) in Tests 4, 6, 7. This produced platform-
    independent but RNG-implementation-dependent outputs. Two specific
    issues surfaced:
      - Test 6: v1 (and the prior audit) reported iid surprisal = 3.456
        for sample (0,1,1,1,0). This is arithmetically incorrect; the
        correct value is 3.4780. The error was not caught in either prior
        session. v2 uses the explicit data vector and the correct value.
      - Test 8: v1 reported max residual < 6e-17. Standard double-precision
        arithmetic gives 1.11e-16 = 2^-53. v2 uses the threshold "< 5e-16"
        (4-eps safety margin).
    After the v0.1.0 release (Zenodo 10.5281/zenodo.19785799) one printed
    value changed and reference_output.txt was regenerated: the Test 9
    verdict printed a hard-coded "3.276 nats"; it now prints the computed
    difference, 3.275 nats (3.2754...). No other output line changed.

Usage.
    python audit_tests_v2.py             # run all tests; print to stdout
    python audit_tests_v2.py > out.txt   # capture for diff against reference
    import audit_tests_v2                # import the functions; prints nothing

Acceptance.
    diff <(python audit_tests_v2.py) reference_output.txt        # zero diff
    pytest tests/                                                # all green

Author.
    Claude (Anthropic), Phase P0 of the Audit Remediation Plan, 2026-04-25.
    AI-generated; offered for human expert verification.
"""

import math
import sys
from collections import namedtuple

# -----------------------------------------------------------------------------
# Helpers used across tests
# -----------------------------------------------------------------------------

def kl_discrete(q, p):
    """KL(q || p) for discrete distributions, using natural log.

    q, p: sequences of probabilities (must sum to 1 each, common support).
    Raises ValueError if any q_i > 0 where p_i = 0.
    """
    total = 0.0
    for qi, pi in zip(q, p):
        if qi <= 0:
            continue
        if pi <= 0:
            raise ValueError("Support mismatch: q_i > 0 where p_i = 0")
        total += qi * math.log(qi / pi)
    return total


def entropy_discrete(q):
    """Shannon entropy H[q] = -sum q_i ln q_i, using natural log (nats)."""
    total = 0.0
    for qi in q:
        if qi > 0:
            total -= qi * math.log(qi)
    return total


def kl_two_gaussians(m_q, v_q, m_p, v_p):
    """Closed-form KL(N(m_q, v_q) || N(m_p, v_p)) in nats.

    Standard formula, derivable from the Gaussian density definition:
        KL = 0.5 * ( ln(v_p / v_q) + v_q / v_p + (m_q - m_p)^2 / v_p - 1 )
    """
    return 0.5 * (
        math.log(v_p / v_q)
        + v_q / v_p
        + (m_q - m_p) ** 2 / v_p
        - 1.0
    )


# Section header banners for readable, deterministic output.
def banner(test_name, description):
    line = "=" * 78
    print(line)
    print(f"{test_name}")
    print(f"  {description}")
    print(line)


def evidence(prior, likelihood):
    """p(y) = sum_eta p(y | eta) p(eta) for a discrete hidden state."""
    return sum(pe * py for pe, py in zip(prior, likelihood))


def posterior(prior, likelihood):
    """Exact posterior p(eta | y) = p(y | eta) p(eta) / p(y)."""
    p_y = evidence(prior, likelihood)
    return tuple(likelihood[i] * prior[i] / p_y for i in range(len(prior)))


# -----------------------------------------------------------------------------
# Model definitions (importable; the pytest harness in tests/ uses these)
# -----------------------------------------------------------------------------

# Tests 1, 2, 5, 9, 10, 11 -- discrete two-state model.
# eta in {0, 1}; p(eta=0) = 0.3, p(eta=1) = 0.7.
# Likelihood: p(y=1 | eta=0) = 0.2, p(y=1 | eta=1) = 0.9.
# Observation: y = 1.
p_eta = (0.3, 0.7)
p_y1_given_eta = (0.2, 0.9)
p_y1 = evidence(p_eta, p_y1_given_eta)
surprisal = -math.log(p_y1)
post_eta_given_y1 = posterior(p_eta, p_y1_given_eta)

TEST1_Q1_VALUES = (0.5, post_eta_given_y1[1], 0.95)
TEST2_SWEEP = (0.05, 0.20, 0.50, 0.70, 0.913043, 0.99)


def F_form1(q):
    """F[q] = E_q[-ln p(y=1, eta)] - H[q]."""
    energy = 0.0
    for i in range(2):
        joint = p_y1_given_eta[i] * p_eta[i]
        if q[i] > 0 and joint > 0:
            energy += q[i] * (-math.log(joint))
    return energy - entropy_discrete(q)


def F_form2(q):
    """F[q] = D_KL(q || p(eta|y=1)) + L(y=1)."""
    return kl_discrete(q, post_eta_given_y1) + surprisal


def ELBO(q):
    """ELBO L(q) = E_q[ln p(y=1, eta)] + H[q]."""
    accuracy = 0.0
    for i in range(2):
        joint = p_y1_given_eta[i] * p_eta[i]
        if q[i] > 0 and joint > 0:
            accuracy += q[i] * math.log(joint)
    return accuracy + entropy_discrete(q)


# Test 3 -- support mismatch.
# p(y=1|eta=0) = 0, p(y=1|eta=1) = 1. Prior unchanged.
p_y1_given_eta_t3 = (0.0, 1.0)
p_y1_t3 = evidence(p_eta, p_y1_given_eta_t3)
post_t3 = posterior(p_eta, p_y1_given_eta_t3)

# Test 4 -- Gaussian conjugate model.
# Prior eta ~ N(0, 4) (variance 4). Likelihood y|eta ~ N(eta, 1).
# Marginal y ~ N(0, 4 + 1) = N(0, 5). Observed y = 1.5.
y_obs = 1.5
prior_var = 4.0
likelihood_var = 1.0
post_prec = 1.0 / prior_var + 1.0 / likelihood_var
post_var = 1.0 / post_prec
post_mean = (y_obs / likelihood_var) / post_prec
marginal_var = prior_var + likelihood_var
surprisal_g = 0.5 * math.log(2 * math.pi * marginal_var) + y_obs ** 2 / (2 * marginal_var)

TEST4_QS = (
    (post_mean, post_var, "exact posterior  "),
    (0.0, 1.0, "biased N(0,1)    "),
    (1.5, 0.09, "overconfident   "),
)


def F_gaussian(m_q, v_q):
    """F[q] = surprisal + KL(q || posterior) for Gaussian q (Form 2)."""
    return surprisal_g + kl_two_gaussians(m_q, v_q, post_mean, post_var)


# Test 6 -- explicit data vector, no RNG.
y_data = (0, 1, 1, 1, 0)
p_one = 0.7
literal_marginal_p = 0.69
I = 5


def per_obs_probs(data, p1):
    """p(y_i) for each observation of an iid Bernoulli(p1) sample."""
    return tuple(p1 if v == 1 else (1 - p1) for v in data)


def iid_surprisal(data, p1):
    """-sum_i ln p(y_i) under iid Bernoulli(p1)."""
    return -sum(math.log(p) for p in per_obs_probs(data, p1))


def literal_expansion(n, p):
    """The literal repeated-term form -n * ln p."""
    return -n * math.log(p)


# Test 7 -- measure transformation.
# eta ~ N(0, 1); r = T7_A * eta + T7_B (deterministic affine map).
T7_ETA_MEAN = 0.0
T7_ETA_VAR = 1.0
T7_A = 2.0
T7_B = 3.0
T7_JACOBIAN = 1.0 / abs(T7_A)   # |d eta / d r| for eta = (r - B) / A


def affine_gaussian(mean, var, a, b):
    """Mean and variance of r = a * eta + b when eta ~ N(mean, var)."""
    return a * mean + b, a ** 2 * var


def second_moment(mean, var):
    """E[x^2] = Var(x) + (E x)^2."""
    return var + mean ** 2


def eta_from_r(r):
    """Inverse map eta = (r - B) / A."""
    return (r - T7_B) / T7_A


# Test 8 -- Markov-blanket chain eta -> s -> r -> a.
p_eta_t8 = (0.4, 0.6)                                    # (p(eta=0), p(eta=1))
p_s_eta = ((0.7, 0.3), (0.2, 0.8))                       # rows = eta
p_r_s = ((0.8, 0.2), (0.3, 0.7))                         # rows = s
ACCEPTANCE_BOUND = 5e-16  # 4-eps safety margin around double-precision machine eps


def build_chain_joint(p_eta_c, p_s_given_eta, p_r_given_s, p_a_given_r=None):
    """Joint p(eta, s, r, a) for the chain eta -> s -> r -> a.

    p_a_given_r=None means a = r deterministically (the published model);
    otherwise p_a_given_r[r][a] is used. Every key (e, s, r, a) is present.
    """
    joint = {}
    for e in (0, 1):
        for s in (0, 1):
            for r in (0, 1):
                for a in (0, 1):
                    if p_a_given_r is None:
                        if a == r:
                            joint[(e, s, r, a)] = (
                                p_eta_c[e] * p_s_given_eta[e][s] * p_r_given_s[s][r]
                            )
                        else:
                            joint[(e, s, r, a)] = 0.0
                    else:
                        joint[(e, s, r, a)] = (
                            p_eta_c[e] * p_s_given_eta[e][s] * p_r_given_s[s][r]
                            * p_a_given_r[r][a]
                        )
    return joint


def ci_residual_table(joint):
    """For each blanket b = (s, a): (s, a, p(b), max |p(eta,r|b) - p(eta|b) p(r|b)|).

    The residual is None when p(b) = 0.
    """
    rows = []
    for s in (0, 1):
        for a in (0, 1):
            # Sub-joint conditional on b = (s, a).
            p_b = sum(joint[(e, s, r, a)] for e in (0, 1) for r in (0, 1))
            if p_b == 0:
                rows.append((s, a, p_b, None))
                continue
            p_eta_r_given_b = {
                (e, r): joint[(e, s, r, a)] / p_b
                for e in (0, 1) for r in (0, 1)
            }
            p_eta_given_b = {
                e: sum(p_eta_r_given_b[(e, r)] for r in (0, 1))
                for e in (0, 1)
            }
            p_r_given_b = {
                r: sum(p_eta_r_given_b[(e, r)] for e in (0, 1))
                for r in (0, 1)
            }
            local_max = 0.0
            for e in (0, 1):
                for r in (0, 1):
                    resid = abs(
                        p_eta_r_given_b[(e, r)]
                        - p_eta_given_b[e] * p_r_given_b[r]
                    )
                    local_max = max(local_max, resid)
            rows.append((s, a, p_b, local_max))
    return rows


def ci_max_residual(joint):
    """Largest CI residual over all blankets with p(b) > 0."""
    return max([0.0] + [row[3] for row in ci_residual_table(joint) if row[3] is not None])


# Test 9 -- Appendix B Eqn B-1 sign, on the Test 1 model.
joint_y1 = tuple(p_y1_given_eta[i] * p_eta[i] for i in range(2))


def b1_as_written(q):
    """Maren Eqn B-1 as written: sum q(x_i) ln p(x_i, y_i | theta) -- no minus."""
    return sum(q[i] * math.log(joint_y1[i]) for i in range(2))


def expected_energy(q):
    """Standard expected energy U[q] = -E_q[ln p(y, eta)]."""
    return -b1_as_written(q)


def F_standard(q):
    """F = U[q] - H[q] (B-1 with the minus sign)."""
    return expected_energy(q) - entropy_discrete(q)


def F_b1_unrepaired(q):
    """F built from B-1 as written (no minus sign)."""
    return b1_as_written(q) - entropy_discrete(q)


# Test 10 -- generic Bethe cluster expansion (2-site, Ising-like).
h = 1.2  # interaction parameter from Maren Sec 8 example
p_A = 0.5
p_B = 0.5
p_AA = p_AB = p_BA = p_BB = 0.25

BetheTerms = namedtuple("BetheTerms", "correlation energy H_pair H_site F")


def bethe_terms(h_param, site, pair):
    """Bethe cluster-expansion free energy F = E - (H_pair - H_site).

    site = (p_A, p_B); pair = (p_AA, p_AB, p_BA, p_BB).
    E = -ln(h) * (p_AA + p_BB - p_AB - p_BA).
    """
    pA, pB = site
    pAA, pAB, pBA, pBB = pair
    correlation = pAA + pBB - pAB - pBA
    energy_bethe = -math.log(h_param) * correlation
    H_pair = -(pAA * math.log(pAA) + pAB * math.log(pAB)
               + pBA * math.log(pBA) + pBB * math.log(pBB))
    H_site = -(pA * math.log(pA) + pB * math.log(pB))
    F_bethe = energy_bethe - (H_pair - H_site)
    return BetheTerms(correlation, energy_bethe, H_pair, H_site, F_bethe)


# Test 11 -- Complexity-Accuracy form (Form 3).
def complexity_discrete(q):
    """D_KL(q || prior) for the Test 1 model."""
    return sum(q[i] * math.log(q[i] / p_eta[i]) for i in range(2) if q[i] > 0)


def accuracy_discrete(q):
    """E_q[ln p(y=1 | eta)] for the Test 1 model."""
    return sum(q[i] * math.log(p_y1_given_eta[i]) for i in range(2))


def F_form3_discrete(q):
    """F = D_KL(q || prior) - E_q[ln p(y=1 | eta)]."""
    complexity = complexity_discrete(q)
    accuracy = accuracy_discrete(q)
    return complexity - accuracy


# Reuse Test 4 parameters
PRIOR_MEAN_T11 = 0.0
PRIOR_VAR_T11 = 4.0   # = prior_var
LIK_VAR_T11 = 1.0     # = likelihood_var
Y_OBS_T11 = 1.5


def complexity_gaussian(m_q, v_q):
    """D_KL(N(m_q, v_q) || N(0, 4))."""
    return kl_two_gaussians(m_q, v_q, PRIOR_MEAN_T11, PRIOR_VAR_T11)


def expected_log_lik_gaussian(m_q, v_q):
    """E_q[ln N(y=1.5; eta, 1)] in closed form."""
    # E_q[ln p(y_obs | eta)] = E_q[-0.5*ln(2*pi*v_lik) - 0.5*(y_obs - eta)^2 / v_lik]
    #                       = -0.5*ln(2*pi*v_lik) - 0.5*((y_obs - m_q)^2 + v_q) / v_lik
    return (
        -0.5 * math.log(2 * math.pi * LIK_VAR_T11)
        - 0.5 * ((Y_OBS_T11 - m_q) ** 2 + v_q) / LIK_VAR_T11
    )


def F_gaussian_form3(m_q, v_q):
    """F = D_KL(N(m_q, v_q) || N(0, 4))  -  E_q[ln N(y=1.5; eta, 1)]."""
    complexity = complexity_gaussian(m_q, v_q)
    expected_log_lik = expected_log_lik_gaussian(m_q, v_q)
    return complexity - expected_log_lik


# -----------------------------------------------------------------------------
# TEST 1 -- Discrete two-state model: identity and bound
# -----------------------------------------------------------------------------
def run_test1():
    banner("TEST 1", "Discrete two-state model: identity and bound")

    print(f"  p(y=1) = sum_eta p(y=1|eta) p(eta) = {p_y1:.10f}")
    print(f"  surprisal -ln p(y=1) = {surprisal:.10f} nats")
    print(f"  exact posterior p(eta=1|y=1) = {post_eta_given_y1[1]:.10f}")
    print()

    passed = True
    print("  q(eta=1) | F_form1   | F_form2   | KL        | ELBO      | F=-ELBO?")
    print("  ---------|-----------|-----------|-----------|-----------|---------")
    for q1 in TEST1_Q1_VALUES:
        q = (1 - q1, q1)
        f1 = F_form1(q)
        f2 = F_form2(q)
        kl = kl_discrete(q, post_eta_given_y1)
        el = ELBO(q)
        sign_ok = abs(f1 + el) < 1e-12
        bound_ok = f1 >= surprisal - 1e-12
        passed = passed and sign_ok and bound_ok and abs(f1 - f2) < 1e-12
        print(
            f"  {q1:.6f} | {f1:.6f}  | {f2:.6f}  | {kl:.6f}  "
            f"| {el:.6f} | {'YES' if sign_ok else 'NO':3s}"
        )
    passed = passed and abs(F_form1(post_eta_given_y1) - surprisal) < 1e-12

    print()
    print("  Verdict: master identity (Form1 == Form2) holds; F[q] >= surprisal")
    print("           with equality iff q = exact posterior. Class A (re-derivable).")
    print()
    return passed


# -----------------------------------------------------------------------------
# TEST 2 -- Bad approximate posterior: monotonicity in KL
# -----------------------------------------------------------------------------
def run_test2():
    banner("TEST 2", "Bad approximate posterior: F tracks KL monotonically")

    passed = True
    kls = []
    print("  q(eta=1) | F[q]      | KL(q || post) | F - surprisal")
    print("  ---------|-----------|---------------|--------------")
    for q1 in TEST2_SWEEP:
        q = (1 - q1, q1)
        f = F_form1(q)
        kl = kl_discrete(q, post_eta_given_y1)
        passed = passed and abs((f - surprisal) - kl) < 1e-12
        kls.append((q1, kl))
        print(f"  {q1:.6f} | {f:.6f}  | {kl:.6f}      | {f - surprisal:.6f}")
    q_star = post_eta_given_y1[1]
    below = [kl for q1, kl in kls if q1 < q_star]
    above = [kl for q1, kl in kls if q1 > q_star]
    passed = passed and all(x > y for x, y in zip(below, below[1:]))
    passed = passed and all(x < y for x, y in zip(above, above[1:]))

    print()
    print("  Verdict: F[q] - surprisal == KL(q || posterior) at every q.")
    print("           KL is monotone in distance from exact posterior. Class A.")
    print()
    return passed


# -----------------------------------------------------------------------------
# TEST 3 -- Support mismatch: KL diverges when q assigns mass where p does not
# -----------------------------------------------------------------------------
def run_test3():
    banner("TEST 3", "Support mismatch: A2 (common support) is essential")

    # Exact posterior p(eta|y=1) = (0, 1) -- degenerate.
    # Any q with q(eta=0) > 0 violates absolute continuity.
    print(f"  p(y=1) = {p_y1_t3:.6f}")
    print(f"  exact posterior = ({post_t3[0]:.6f}, {post_t3[1]:.6f})  -- degenerate")

    # Try uniform q -- should raise ValueError (support mismatch)
    passed = False
    q = (0.5, 0.5)
    try:
        kl = kl_discrete(q, post_t3)
        print(f"  KL(uniform q || posterior) = {kl}  (UNEXPECTED -- should have raised)")
    except ValueError as e:
        passed = True
        print(f"  KL(uniform q || posterior) = +inf (caught: {type(e).__name__}: {e})")

    print()
    print("  Verdict: KL is undefined (divergent) when q has mass outside p's support.")
    print("           Assumption A2 (q << p) is essential, not cosmetic. Class A.")
    print()
    return passed


# -----------------------------------------------------------------------------
# TEST 4 -- Gaussian conjugate: continuous case via closed-form KL
# -----------------------------------------------------------------------------
def run_test4():
    banner("TEST 4", "Gaussian conjugate: continuous bound via closed-form KL")

    # Posterior precision = 1/4 + 1 = 1.25 -> posterior variance = 0.8.
    # Posterior mean = (1/1)*1.5 / 1.25 = 1.2.
    # Surprisal -ln p(y=1.5) = 0.5*ln(2*pi*5) + 1.5^2/(2*5).
    print(f"  posterior: N({post_mean:.6f}, {post_var:.6f})")
    print(f"  surprisal -ln p(y=1.5) = {surprisal_g:.6f} nats")
    print()

    passed = True
    print("  q (mean, var)        | KL(q || post)  | F[q]      | F - surprisal")
    print("  ---------------------|----------------|-----------|--------------")
    for (m_q, v_q, label) in TEST4_QS:
        kl_g = kl_two_gaussians(m_q, v_q, post_mean, post_var)
        f_g = surprisal_g + kl_g
        passed = passed and f_g >= surprisal_g - 1e-12
        if (m_q, v_q) == (post_mean, post_var):
            passed = passed and abs(kl_g) < 1e-12
        else:
            passed = passed and kl_g > 0
        print(f"  {label} | {kl_g:.6f}       | {f_g:.6f}  | {f_g - surprisal_g:.6f}")

    print()
    print("  Verdict: continuous case via closed-form KL between two Gaussians:")
    print("           KL(N(m_q,v_q) || N(m_p,v_p)) = 0.5*(ln(v_p/v_q) + v_q/v_p")
    print("                                                + (m_q-m_p)^2/v_p - 1).")
    print("           Bound F[q] >= surprisal holds; tight at q = exact posterior.")
    print("           Class A (analytic; no Monte Carlo).")
    print()
    return passed


# -----------------------------------------------------------------------------
# TEST 5 -- Sign-convention falsification
# -----------------------------------------------------------------------------
def run_test5():
    banner("TEST 5", "Sign convention: F + ELBO = 0; wrong-direction wording falsified")

    q = (0.5, 0.5)
    F_f = F_form1(q)
    elbo_b = ELBO(q)
    sum_F_elbo = F_f + elbo_b
    passed = abs(sum_F_elbo) < 1e-12 and F_f > surprisal

    print(f"  F_Friston(uniform q) = {F_f:.6f}")
    print(f"  ELBO_Beal(uniform q) = {elbo_b:.6f}")
    print(f"  F + ELBO = {sum_F_elbo:.2e}  (must be 0 to machine precision)")
    print()
    print(f"  Counter-wording: 'F is a LOWER bound on -ln p(y)' would require")
    print(f"     F <= surprisal, i.e. {F_f:.6f} <= {surprisal:.6f}: "
          f"{'TRUE' if F_f <= surprisal else 'FALSE'}")
    print(f"  Standard: 'F is an UPPER bound on -ln p(y)' requires")
    print(f"     F >= surprisal, i.e. {F_f:.6f} >= {surprisal:.6f}: "
          f"{'TRUE' if F_f >= surprisal else 'FALSE'}")
    print()
    print("  Verdict: F + ELBO = 0 to machine precision. The 'F is a lower bound'")
    print("           wording (Maren TR-2019-01v6 line 319) is numerically falsified.")
    print("           Class A (numerical falsification).")
    print()
    return passed


# -----------------------------------------------------------------------------
# TEST 6 -- L(s, a, r) expansion: explicit data vector, no RNG
# -----------------------------------------------------------------------------
def run_test6():
    banner("TEST 6", "L expansion: iid surprisal vs. literal repeated-term form")

    # Sample = (0, 1, 1, 1, 0) -- 3 ones and 2 zeros under p(y=1) = 0.7.
    # This is the same sample v1 cites; v1's reported surprisal of 3.456 was
    # arithmetically incorrect. The correct value is computed below.
    p_per_obs = per_obs_probs(y_data, p_one)
    iid = iid_surprisal(y_data, p_one)

    # Literal Maren-as-written: L(y) = -I * ln p(y), treating I observations as
    # the same single value. Marginal p(y=1) = 0.69 in the per-observation toy
    # model used in Maren's running example.
    literal = literal_expansion(I, literal_marginal_p)
    by_decomposition = 2*math.log(0.3) + 3*math.log(0.7)
    passed = abs(iid - literal) > 1e-9 and abs(iid + by_decomposition) < 1e-12

    print(f"  data vector y = {y_data}  (3 ones, 2 zeros; p(y=1) = {p_one})")
    print(f"  per-obs probs = {tuple(round(p, 4) for p in p_per_obs)}")
    print()
    print(f"  iid surprisal -sum ln p(y_i) = {iid:.10f} nats")
    print(f"     decomposition: 2 * ln(0.3) + 3 * ln(0.7)")
    print(f"                  = 2 * ({math.log(0.3):.6f}) + 3 * ({math.log(0.7):.6f})")
    print(f"                  = {2*math.log(0.3):.6f} + {3*math.log(0.7):.6f}")
    print(f"                  = {by_decomposition:.6f}")
    print(f"                  -> -sum = {iid:.6f}")
    print()
    print(f"  literal -I * ln p(y=1) = -{I} * ln({literal_marginal_p}) = {literal:.10f}")
    print(f"  difference: {iid - literal:.6f} nats")
    print()
    print("  Verdict: iid surprisal != literal repeated-term form unless all y_i")
    print("           are equal. Maren TR-2019-01v6 Eqn 13 is incoherent without")
    print("           an iid factorization with distinct data indices. Class A.")
    print()
    print("  REPRODUCIBILITY NOTE: v1 manuscript and the prior audit reported")
    print("           iid surprisal = 3.456 for this sample. This was arithmetically")
    print("           incorrect. Correct value is 3.4780 (see decomposition above).")
    print()
    return passed


# -----------------------------------------------------------------------------
# TEST 7 -- Measure transformation: analytic, no Monte Carlo
# -----------------------------------------------------------------------------
def run_test7():
    banner("TEST 7", "Measure transformation: analytic computation, no MC")

    # E_eta[eta^2] = Var(eta) + (E eta)^2 (analytic).
    # E_r[r^2]     = Var(r) + (E r)^2     (analytic).
    E_eta_sq = second_moment(T7_ETA_MEAN, T7_ETA_VAR)
    r_mean, r_var = affine_gaussian(T7_ETA_MEAN, T7_ETA_VAR, T7_A, T7_B)
    E_r_sq = second_moment(r_mean, r_var)
    passed = abs(E_r_sq - E_eta_sq) > 1e-9

    print(f"  eta ~ N({T7_ETA_MEAN:g}, {T7_ETA_VAR:g})      ->  E[eta^2] = Var + mean^2 = "
          f"{T7_ETA_VAR:g} + {T7_ETA_MEAN ** 2:g} = {E_eta_sq:.6f}")
    print(f"  r = {T7_A:g}*eta + {T7_B:g}      ->  r ~ N({r_mean:g}, {r_var:g})")
    print(f"                    ->  E[r^2]   = Var + mean^2 = "
          f"{r_var:g} + {r_mean ** 2:g} = {E_r_sq:.6f}")
    print()
    print(f"  Difference: {E_r_sq - E_eta_sq:.6f}")
    print()
    print(f"  Correct change-of-variable: eta = (r - {T7_B:g}) / {T7_A:g}, "
          f"d_eta = dr / {1 / T7_JACOBIAN:g}.")
    print("  Without applying this Jacobian, simply renaming the integration")
    print("  variable changes the value of the integral by an order of magnitude.")
    print()
    print("  Verdict: integration over eta differs from integration over r when")
    print("           no measure transformation is supplied. Maren Sec 3.2 / Sec 5.4")
    print("           proposes exactly this rename without map or Jacobian. Class A.")
    print()
    return passed


# -----------------------------------------------------------------------------
# TEST 8 -- Markov-blanket conditional independence
# -----------------------------------------------------------------------------
def run_test8():
    banner("TEST 8", "Markov blanket conditional independence to machine precision")

    # Chain eta -> s -> r -> a, with a deterministically equal to r.
    # Test: for blanket b = (s, a), check that p(eta, r | b) = p(eta|b) * p(r|b).
    # Deterministic a = r means joint = 0 for any tuple where a does not equal r;
    # these slots are filled explicitly so all dict accesses succeed.
    joint = build_chain_joint(p_eta_t8, p_s_eta, p_r_s)

    total = sum(joint.values())
    print(f"  joint normalization sum = {total:.10f}  (must be 1.0)")
    print()

    max_residual = 0.0
    print("  blanket b=(s,a) | p(b)     | max |p(eta,r|b) - p(eta|b)*p(r|b)|")
    print("  ----------------|----------|------------------------------------")
    for s, a, p_b, local_max in ci_residual_table(joint):
        if local_max is None:
            print(f"  s={s}, a={a}        | 0.000000 | (b has zero probability)")
            continue
        max_residual = max(max_residual, local_max)
        print(f"  s={s}, a={a}        | {p_b:.6f} | {local_max:.2e}")
    passed = max_residual < ACCEPTANCE_BOUND and abs(total - 1.0) < 1e-12

    print()
    print(f"  Overall max residual = {max_residual:.2e}")
    print(f"  Acceptance bound: < {ACCEPTANCE_BOUND:.0e}")
    print(f"  Status: {'PASS' if max_residual < ACCEPTANCE_BOUND else 'FAIL'}")
    print()
    print("  Verdict: conditional independence eta _||_ r | (s, a) holds to")
    print("           IEEE 754 double-precision machine epsilon (~1.1e-16). Class A.")
    print()
    return passed


# -----------------------------------------------------------------------------
# TEST 9 -- Appendix B sign error: insertion of one minus sign repairs F
# -----------------------------------------------------------------------------
def run_test9():
    banner("TEST 9", "Appendix B Eqn B-1 sign: missing minus inverts F")

    q = (0.5, 0.5)
    H_maren_as_written = b1_as_written(q)
    U_standard = expected_energy(q)
    H_q = entropy_discrete(q)
    F_correct = F_standard(q)
    F_unrepaired = F_b1_unrepaired(q)

    print(f"  Joint masses: p(y=1, eta=0) = {joint_y1[0]:.4f}, "
          f"p(y=1, eta=1) = {joint_y1[1]:.4f}")
    print(f"  Entropy of uniform q: H[q] = ln 2 = {H_q:.6f}")
    print()
    print(f"  Maren B-1 as written (no minus):     {H_maren_as_written:.6f}")
    print(f"  Standard expected energy (with -):   {U_standard:.6f}")
    print()
    print(f"  F = (energy) - H[q]")
    print(f"     standard form:                    {F_correct:.6f}")
    print(f"     using B-1 as written:             {F_unrepaired:.6f}")
    print()
    F_test1_uniform = F_form1(q)
    matches = abs(F_correct - F_test1_uniform) < 1e-12
    passed = matches and F_correct >= surprisal and F_unrepaired < surprisal
    print(f"  Cross-check: Test 1 F (uniform q) = {F_test1_uniform:.6f}")
    print(f"  Standard form matches Test 1: {matches}")
    print()
    print("  Verdict: a single missing minus sign in Eqn B-1 inverts the sign and")
    print(f"           magnitude of F by {F_correct - F_unrepaired:.3f} nats "
          f"and breaks the bound F >= L.")
    print("           Adding the minus sign and renaming the symbol U[q] repairs.")
    print("           Class A. Note Layer-2 caveat: the v1/Maren PDF may contain")
    print("           a minus sign that the text extraction lost; settling this")
    print("           requires inspection of the original PDF or LaTeX source.")
    print()
    return passed


# -----------------------------------------------------------------------------
# TEST 10 -- F_CVM (Bethe cluster expansion) vs. F[q] (active inference)
# -----------------------------------------------------------------------------
def run_test10():
    banner("TEST 10", "Generic Bethe/Kikuchi vs. F[q]: structural similarity != equality")

    # This is a "demonstration" rather than a full Maren-CVM computation:
    # we compute a generic 2-site Bethe cluster-expansion free energy at uniform
    # marginals and compare it to F[q] for the active-inference toy model.
    # The point: both have energy-minus-entropy form, but they are different
    # functionals on different objects, and they take different values at
    # analogous "configurations". A full Kikuchi-on-Maren-grid calculation
    # would require implementing the configuration variables (x_i, y_i, w_i, z_i)
    # and degeneracy weights from SOURCE A Appendix C; that is out of scope
    # for this audit but the structural distinctness conclusion is the same.
    #
    # 2-site Ising-like model. Single-site state: A or B. Pair states:
    # AA, AB, BA, BB. Coupling constant epsilon_1 -> h = exp(2 * epsilon_1).
    # At equiprobable uniform: p(A) = p(B) = 0.5; p(pair) = 0.25 each.
    t = bethe_terms(h, (p_A, p_B), (p_AA, p_AB, p_BA, p_BB))

    print(f"  Bethe 2-site cluster, h = {h}, equiprobable:")
    print(f"     correlation p_AA + p_BB - p_AB - p_BA = {t.correlation:.6f}")
    print(f"     energy = -ln(h) * correlation         = {t.energy:.6f}")
    print(f"     H_pair (4 pair states)                = {t.H_pair:.6f}")
    print(f"     H_site (2 single-site states)          = {t.H_site:.6f}")
    print(f"     F_bethe = energy - (H_pair - H_site)  = {t.F:.6f}")
    print()

    # Active-inference F[q] for the Test 1 toy at uniform q.
    F_ai = F_form1((0.5, 0.5))
    passed = abs(t.F - F_ai) > 1e-9
    print(f"  Active-inference F[q] at uniform q (Test 1 model) = {F_ai:.6f}")
    print()

    print(f"  Numerical distinctness: |F_bethe - F[q]| = {abs(t.F - F_ai):.6f}")
    print(f"  Both have energy-minus-entropy form, both depend on a parameter h or")
    print(f"  on a model p(y, eta | m) -- but they are different functionals on")
    print(f"  different objects.")
    print()
    print("  Verdict: structural similarity (energy minus entropy) is suggestive")
    print("           but NOT derivational. No formal F_CVM <-> F[q] equivalence")
    print("           is established by this demonstration; that requires the")
    print("           four-item bridge checklist of Maren-audit Chapter 8.2.")
    print("           Class C (illustration); the underlying Kikuchi formulation")
    print("           (Bethe cluster expansion) is itself Class A.")
    print()
    return passed


# -----------------------------------------------------------------------------
# TEST 11 -- Complexity-Accuracy form (third form of Eqn 2.5)
# -----------------------------------------------------------------------------
def run_test11():
    banner("TEST 11", "Complexity-Accuracy form (third form of Eqn 2.5)")

    # This test verifies the Complexity-Accuracy decomposition (v2 Chapter 2 Form 3,
    # patch P-12) numerically. The decomposition is:
    #
    #   F[q] = D_KL(q || p(eta|m))  -  E_q[ln p(y|eta, m)]
    #          \_____________________/  \____________________/
    #                Complexity                 Accuracy
    #
    # Derivation (also in Phase_P2_OODA.md Sec P2-OODA-3): apply the prior-likelihood
    # factorization ln p(y, eta) = ln p(y|eta) + ln p(eta) to the integrand of F[q],
    # split the log, identify D_KL(q || prior) and E_q[ln p(y|eta)].
    #
    # Verification: compute Form 3 on the Test 1 (discrete) and Test 4 (Gaussian)
    # setups; compare to existing Form 1 / Form 2 values.
    passed = True
    print("  Discrete model (same as Test 1):")
    print("  q(eta=1) | Form 1     | Form 2     | Form 3     | all agree?")
    print("  ---------|------------|------------|------------|-----------")
    for q1 in TEST1_Q1_VALUES:
        q = (1 - q1, q1)
        f1 = F_form1(q)
        f2 = F_form2(q)
        f3 = F_form3_discrete(q)
        all_agree = (abs(f1 - f2) < 1e-12) and (abs(f1 - f3) < 1e-12)
        passed = passed and all_agree
        print(f"  {q1:.6f} | {f1:.10f} | {f2:.10f} | {f3:.10f} | {'YES' if all_agree else 'NO':3s}")

    print()
    print("  Gaussian conjugate model (same as Test 4):")
    print("  q (mean, var)        | Form 2 (KL+L)  | Form 3 (Cmplx-Acc) | agree?")
    print("  ---------------------|----------------|---------------------|--------")
    for (m_q, v_q, label) in TEST4_QS:
        f2 = surprisal_g + kl_two_gaussians(m_q, v_q, post_mean, post_var)
        f3 = F_gaussian_form3(m_q, v_q)
        agree = abs(f2 - f3) < 1e-12
        passed = passed and agree
        print(f"  {label} | {f2:.10f}   | {f3:.10f}        | {'YES' if agree else 'NO':3s}")

    print()
    print("  Verdict: F[q] = D_KL(q || prior) - E_q[ln p(y|eta)] (Form 3) agrees")
    print("           with Form 1 (energy-minus-entropy) and Form 2 (KL+surprisal)")
    print("           on both discrete and continuous models, to floating-point")
    print("           precision. The Complexity-Accuracy decomposition is the third")
    print("           form of SOURCE B Eqn 2.5 (corpus line 1299, label at line 1315).")
    print("           Class A (re-derivable from definitions; numerically anchored).")
    print()
    return passed


SUMMARY_LINES = (
    ("Test 1 ", "master identity, bound, equality at q* (exact)"),
    ("Test 2 ", "KL monotonicity"),
    ("Test 3 ", "KL = +inf under support mismatch (caught)"),
    ("Test 4 ", "Gaussian conjugate via closed-form KL"),
    ("Test 5 ", "F + ELBO = 0; wrong-direction wording falsified"),
    ("Test 6 ", "iid surprisal != literal expansion (3.4780 != 1.8553)"),
    ("Test 7 ", "measure transformation matters analytically"),
    ("Test 8 ", "CI factorization to machine precision"),
    ("Test 9 ", "one minus sign repairs F (Layer-2 caveat: PDF check)"),
    ("Test 10", "Bethe and F[q] take different values (illustrative)"),
    ("Test 11", "Complexity-Accuracy form agrees with Forms 1, 2"),
)

RUNNERS = (
    run_test1, run_test2, run_test3, run_test4, run_test5, run_test6,
    run_test7, run_test8, run_test9, run_test10, run_test11,
)


def main():
    """Print the full report; return 0 if every test's checks pass, else 1."""
    # Force LF line endings on all platforms so output is bit-identical
    # regardless of OS (Windows CRLF vs Linux/macOS LF).
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(newline='\n')

    verdicts = [run() for run in RUNNERS]

    banner("SUMMARY", "All 11 tests executed deterministically (no RNG)")
    for (name, text), ok in zip(SUMMARY_LINES, verdicts):
        print(f"  {name} {'PASS' if ok else 'FAIL'}  {text}")
    print()
    print("All values are bit-identical across IEEE 754 double-precision platforms.")
    print("Compare to reference_output.txt with: diff <(python audit_tests_v2.py) reference_output.txt")
    print()
    return 0 if all(verdicts) else 1


if __name__ == "__main__":
    sys.exit(main())
