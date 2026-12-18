# Manuscript corrections — draft for the author's decision

**Status.** Proposals only. `Manuscript_Draft_v2.md` has **not** been edited; it is unchanged since release v0.1.0, which is archived on Zenodo as [10.5281/zenodo.19785799](https://doi.org/10.5281/zenodo.19785799) and cannot change. Anything accepted here belongs in a future version.

**Source of the measured values.** `manuscript-v2-reproducibility/` on branch `fix/tests-that-can-fail`: `audit_tests_v2.py` (prints the published numbers) and the pytest harness, which checks it against independently computed values (`tests/oracle.py`: exact enumeration with 40-digit logarithms, quadrature, exact rational arithmetic). Run on Python 3.12.10, Windows. The test that pins each value is named in its entry.

**Conventions.** Line numbers refer to `Manuscript_Draft_v2.md` as of v0.1.0 (1,157 lines). "Current text" quotes only a short phrase. In proposed text, $\mathcal{N}(m, v)$ has variance $v$, as in the rest of the manuscript.

---

## A. Statements the test suite contradicts

### A1. §9.4 Test 4 — "Monte-Carlo evaluation" (line 612)

- **Current text:** "Monte-Carlo evaluation of $F[q]$ at three candidate $q$'s".
- **Measured:** no sampling is used. `audit_tests_v2.py` evaluates $F[q] = -\ln p(y) + D_\mathrm{KL}(q\|p(\eta\mid y))$ in closed form; quadrature of $F$'s definition agrees to $10^{-12}$. Gaps $F - $ surprisal: 0, 0.913428, 0.704901 (`test_04_gaussian_conjugate.py`).
- **Proposed:** "**Result.** Closed-form evaluation of $F[q]$ at three candidate $q$'s, cross-checked by numerical quadrature of $F$'s definition, confirms the bound and equality at $q$ = exact posterior: $F[q] - (-\ln p(y)) = 0$, 0.913 and 0.705 nats. (Class A.)"

### A2. Appendix C.4 Test 4 — Monte Carlo heading and table (lines 913–919)

- **Current text:** heading "Monte-Carlo $F[q]$ ($N = 2 \times 10^5$ samples)"; rows $\mathcal{N}(1.2, 0.894)$ (1.949, 0.000), $\mathcal{N}(0, 1)$ (2.857, 0.908), $\mathcal{N}(1.5, 0.3)$ (2.656, 0.707).
- **Measured:** closed form, no RNG (contradicting the table, and consistent with C.0's "no RNG"). The values are:

  | $q$ (mean, variance) | $F[q]$ | $F -$ surprisal |
  |---|---|---|
  | $\mathcal{N}(1.2, 0.8)$ exact posterior | 1.948657 | 0.000000 |
  | $\mathcal{N}(0, 1)$ biased | 2.862086 | 0.913428 |
  | $\mathcal{N}(1.5, 0.09)$ overconfident | 2.653559 | 0.704901 |

  The table's second arguments 0.894 and 0.3 are standard deviations ($\sqrt{0.8}$, $\sqrt{0.09}$), while the setup line above it, $\mathcal{N}(1.2, 0.8)$, uses variances.
- **Proposed:** replace the heading with "**Closed-form $F[q] = -\ln p(y) + D_\mathrm{KL}(q \| p(\eta \mid y))$** (companion script Test 4; no sampling)" and the table with the one above, rounded to three decimals (1.949 / 0.000; 2.862 / 0.913; 2.654 / 0.705). Add: "The second argument of $\mathcal{N}$ is the variance."

### A3. Appendix C.7 Test 7 — Monte Carlo values (line 939)

- **Current text:** "Sample $N = 2 \times 10^5$. … $\approx 0.996$. … $\approx 13.024$."
- **Measured:** exactly 1 and 13 (Var + mean²; quadrature agrees to $10^{-12}$). No sampling (`test_07_measure_transformation.py`).
- **Proposed:** see A4, which replaces this sentence and the Jacobian sentence after it.

### A4. §9.7 and C.7 Test 7 — what the Jacobian changes (lines 624, 939)

- **Current text:** §9.7 "without applying a Jacobian: the values differ ($\approx 1.0$ vs. $\approx 13.0$)"; C.7 "without applying the Jacobian, renaming the integration variable changes the value".
- **Measured:** the 1 vs. 13 comparison is between $\mathbb{E}_\eta[\eta^2]$ and $\mathbb{E}_r[r^2]$, two different integrands, each under its own correct density. Omitting only the Jacobian has a different effect: substituting $\eta = (r-3)/2$ into $\int \eta^2 p_\eta(\eta)\, d\eta$ gives 1 with the factor $d\eta = dr/2$ and **2.0** without it, a factor $|dr/d\eta| = 2$, not an order of magnitude (`test_dropping_jacobian_doubles_the_integral`).
- **Proposed (§9.7):** "$\eta \sim \mathcal{N}(0, 1)$, $r = 2\eta + 3$, so $r \sim \mathcal{N}(3, 4)$. Analytically, $\mathbb{E}_\eta[\eta^2] = 1$ but $\mathbb{E}_r[r^2] = 13$: writing the same integrand in a renamed variable, without the map, gives a different integral. Supplying the map but omitting the Jacobian $d\eta = dr/2$ also fails: the substituted integral is 2 instead of 1. **Conclusion.** Renaming the integration variable from $\eta$ to $r$ is valid only with the map and its Jacobian. (Class A.)"
- **Proposed (C.7):** "$\eta \sim \mathcal{N}(0, 1)$, $r = 2\eta + 3$, so $r \sim \mathcal{N}(3, 4)$. Closed form: $\mathbb{E}_\eta[\eta^2] = 1$, $\mathbb{E}_r[r^2] = \mathrm{Var}(r) + (\mathbb{E}r)^2 = 4 + 9 = 13$. Correct change of variable: $\eta = (r - 3)/2$, $d\eta = dr/2$, giving $\int \big(\tfrac{r-3}{2}\big)^2 p_\eta\big(\tfrac{r-3}{2}\big)\tfrac{1}{2}\,dr = 1$; without the factor $\tfrac12$ the same integral is 2. (Class A; analytic, cross-checked by quadrature.)"

### A5. §6.4, §9.8 and C.8 Test 8 — what the CI check can show (lines 497, 628, 941–949)

- **Current text:** §6.4 "confirming the conditional independence factorization"; §9.8 "the formal Markov-blanket statement is verified numerically on a concrete model".
- **Measured:** because $a$ is a deterministic copy of $r$, conditioning on $a$ fixes $r$, so $p(\eta, r \mid s, a)$ factorizes for **any** joint in which $a = r$. A model in which $r$ depends on $\eta$ directly (bypassing $s$, so the blanket structure is broken) also gives residual 0 with $a = r$ (`test_copy_of_r_cannot_detect_a_direct_edge`). With a noisy copy ($a = r$ with probability 0.9), the chain $\eta \to s \to r \to a$ still factorizes (exact residual 0; double precision $< 5 \times 10^{-16}$), and the direct-edge model does not: maximum residual $189/2888 = 0.0654$ (`test_ci_check_detects_a_direct_eta_to_r_edge`).
- **Proposed (§9.8, replacing the "Result" sentence):** "**Result.** The factorization holds to floating-point precision. Because $a$ copies $r$ here, this construction would factorize for any joint in which $a = r$, so it does not by itself test the chain structure. With a noisy copy ($a = r$ with probability 0.9) the chain still factorizes (residual $< 5 \times 10^{-16}$), while a model in which $r$ depends on $\eta$ directly does not (maximum residual 0.065). (Class A.)"
- **Proposed (§6.4):** replace "confirming the conditional independence factorization to floating-point precision" with "confirming the factorization to floating-point precision. Because $a$ is a copy of $r$, the check passes for any joint with $a = r$; the companion suite adds a noisy-copy version, in which the chain still factorizes and a model with a direct $\eta \to r$ edge does not (Appendix C.8)."
- **Proposed (C.8, new final paragraph):** "With $a = r$ deterministic, conditioning on $a$ fixes $r$, so the factorization holds for any joint satisfying $a = r$, including models that violate the blanket structure. The companion suite therefore repeats the check with $p(a = r \mid r) = 0.9$: for the chain $\eta \to s \to r \to a$ the residual is exactly 0 in rational arithmetic and below $5 \times 10^{-16}$ in double precision, whereas for $p(\eta)\,p(s\mid\eta)\,p(r\mid\eta)\,p(a\mid r)$ (same numbers, $r$ conditioned on $\eta$) the maximum residual is $189/2888 \approx 0.065$."

### A6. §9.6 and C.6 Test 6 — "coincide only when all $y_i$ are equal" (lines 620, 933)

- **Current text:** §9.6 "coincides only when all $y_i$ are equal"; C.6 "The two coincide only when all $y_i$ are equal."
- **Measured:** the iid surprisal scores the data with $p(y=1) = 0.7$; the literal form uses $p(y=1) = 0.69$, the marginal of the Test 1 model. With all $y_i = 1$ the iid surprisal is $-5\ln 0.7 = 1.7834$, not 1.8553, so the two numbers do not coincide even for all-equal data. With the same $p$ they do (`test_homogeneous_data_makes_them_coincide`, `test_literal_form_uses_p_0_69_not_0_7`).
- **Proposed (choose one):**
  - *(a) Same $p$ throughout (requires changing the companion script's Test 6 too):* "the literal $-I \cdot \ln p(y=1) = -5\ln 0.7 = 1.7834$ nats coincides with the iid surprisal (3.4780 nats) only when all $y_i = 1$." The printed difference would become 1.6946 nats.
  - *(b) Keep 1.8553 and say where it comes from:* "the literal $-I \cdot \ln p(y)$ evaluated at the Test 1 marginal $p(y=1) = 0.69$ is $-5\ln 0.69 = 1.8553$ nats. (With the data's own $p = 0.7$, the literal form, $-5\ln 0.7 = 1.7834$, equals the iid surprisal only when all $y_i = 1$.)"

### A7. Appendix C.3 Test 3 — "divide-by-zero exception" (line 905)

- **Current text:** "Numerically: a divide-by-zero exception."
- **Measured:** the companion script's `kl_discrete` checks the support before dividing and raises `ValueError("Support mismatch: q_i > 0 where p_i = 0")`; the report prints KL $= +\infty$. A plain Python implementation without that check would raise `ZeroDivisionError`; numpy would return `inf` with a warning (`test_uniform_q_raises_support_mismatch`).
- **Proposed:** "Numerically: the companion script detects the support violation before dividing and reports $D_\mathrm{KL} = +\infty$ (a naive implementation would divide by zero)."

### A8. Appendix C.3 / Test 3 — near-degenerate $q$ (no current manuscript text; for completeness)

- **Measured:** any $q(\eta = 0) > 0$, however small (tested at $10^{-10}$), gives $D_\mathrm{KL} = +\infty$ here. The v0.1.0 test named `test_almost_degenerate_q_finite_KL` asserted the opposite of its name; it is now `test_almost_degenerate_q_still_raises`.
- **Proposed (optional addition to C.3):** "This holds for any $q(\eta=0) > 0$, however small: closeness to the posterior does not make the divergence finite."

### A9. §8.4 and §9.10 Test 10 — "grid" (lines 584, 636)

- **Current text:** §8.4 "on a small Ising-like grid"; §9.10 "on an Ising-like grid".
- **Measured:** Test 10 evaluates a two-state, nearest-neighbour (one-dimensional) Bethe expression $F = E - (H_\text{pair} - H_\text{site})$ at uniform marginals; there is no grid. Minimised over pair marginals, this expression equals $-\ln(h + 1/h) = -0.7097$, the exact per-site free energy of the zero-field 1-D chain (`test_bethe_functional_minimum_is_exact_chain_free_energy`). C.10 already says "2-site".
- **Proposed:** replace "on a small Ising-like grid" / "on an Ising-like grid" with "for a two-state nearest-neighbour (1-D) Ising-like model".

---

## B. Statements that are out of date

### B1. Test 11 has no entry in Chapter 9 or Appendix C

- **Current state:** the companion script has 11 tests; Chapter 9 runs 9.1–9.10 and Appendix C runs C.1–C.10. E.2 (line 1055) says "The ten numerical tests in Appendix C". E.3 (line 1061) does not list the Complexity–Accuracy form among the numerically tested results.
- **Measured (`test_11_complexity_accuracy.py`):** on the Test 1 model, Forms 1, 2 and 3 agree to $< 10^{-12}$: $F = 0.9445759076$, $0.3710636814$, $0.3810889791$ at $q(\eta=1) = 0.5$, $0.913043$, $0.95$. On the Test 4 model: $1.9486574894$, $2.8620857138$, $2.6535585181$ for the exact posterior, $\mathcal{N}(0,1)$ and $\mathcal{N}(1.5, 0.09)$.
- **Proposed:** add §9.11 (renumber the current §9.11 to §9.12):
  > ### 9.11 Test 11 — Complexity–Accuracy form
  > On the Test 1 and Test 4 models we evaluate $F[q] = D_\mathrm{KL}(q \| p(\eta \mid m)) - \mathbb{E}_q[\ln p(y \mid \eta, m)]$ (Form 3, Chapter 2). **Result.** Form 3 agrees with Forms 1 and 2 to within $10^{-12}$ at every $q$ tested, in both the discrete and the Gaussian model (e.g. 0.9446 nats at uniform $q$; 2.8621 nats for $q = \mathcal{N}(0, 1)$). (Class A.)

  Add the matching Appendix C entry (as C.11, renumbering "Reproducibility note" to C.12) with the six values above; change "ten" to "eleven" in E.2; add "the Complexity–Accuracy form (Test 11)" to the E.3 list of numerically tested results.

### B2. Appendix C.11 — "not bundled executable code" (line 965)

- **Current text:** "We have not bundled executable code with this draft".
- **Measured:** the companion repository `manuscript-v2-reproducibility/` (which C.0 describes) bundles `audit_tests_v2.py`, `reference_output.txt` and the pytest harness.
- **Proposed:** "The tests above are implemented in the companion repository `manuscript-v2-reproducibility/` (Appendix C.0): `audit_tests_v2.py` prints every number in this appendix, and its pytest harness checks those numbers against independently computed values. Each test can also be reconstructed by hand from the specifications above in 10–30 lines of Python using only the standard library."

### B3. "Suggested next steps", item 5 (line 1154)

- **Current text:** "Provide a public reproducibility repository for the Appendix C tests."
- **Measured:** the repository exists, is public and is archived with v0.1.0.
- **Proposed:** "5. Have the companion reproducibility repository (Appendix C.0) re-run by an independent party on a different platform."

### B4. Appendix C.0 — harness description (line 856)

- **Current text:** "87 individual assertions across 11 tests".
- **Measured:** 107 pytest cases (they are test cases, not single assertions): 105 across the 11 tests and 2 that check the published output.
- **Proposed:** "`tests/` — pytest harness: 107 cases that import `audit_tests_v2.py` and compare its results with independently computed values (exact enumeration, 40-digit logarithms, quadrature), including a byte-for-byte check of the published output."

### B5. Appendix C.0 — requirements (line 857) and the numpy mentions (lines 849, 949, 965)

- **Current text:** line 857 "pinned dependencies (numpy ≥ 1.26 and pytest ≥ 7.0 …)"; line 849 and line 965 "with `math` and `numpy`"; line 949 "under standard numpy double-precision".
- **Measured:** nothing in the suite imports numpy, and "≥" bounds are not pins. `requirements.txt` now pins pytest 8.3.3 and its dependencies exactly and lists no numpy. Test 8's residual, $2^{-53}$ exactly, is computed with Python floats.
- **Proposed:** line 857: "`requirements.txt` — exact pins for the pytest harness (pytest 8.3.3 and its dependencies); numpy is not used." Lines 849 and 965: "(the Python standard library is sufficient)". Line 949: "under IEEE 754 double precision (Python floats) is $1.11 \times 10^{-16} = 2^{-53}$".

### B6. Chapter 9 introduction (line 596)

- **Current text:** "Full setups and code are in Appendix C."
- **Measured:** Appendix C contains setups but no code; the code is in the companion repository.
- **Proposed:** "Full setups are in Appendix C; the code is in the companion repository described in Appendix C.0."

---

## C. Related text in the companion script's output (not changed on this branch)

The printed report (`reference_output.txt`) carries two sentences that the measurements above also bear on. They were left unchanged so that the reference output changes only where a printed value was wrong (Test 9's "3.276", now "3.275"). If A4 or A6 is accepted, these should change with them:

- **Test 7 verdict:** "Without applying this Jacobian, simply renaming the integration variable changes the value of the integral by an order of magnitude." Measured: omitting the Jacobian changes the integral by a factor of 2; the factor 13 is $\mathbb{E}[r^2]/\mathbb{E}[\eta^2]$.
- **Test 6 verdict:** "iid surprisal != literal repeated-term form unless all y_i are equal", printed beside a literal form evaluated at $p = 0.69$ while the data use $p = 0.7$ (see A6).

The UI was not updated on this branch: `ui/lib/math-tests.ts` (a TypeScript port of the script) and `ui/repo-snapshot/` (a build-time copy of these files) reflect v0.1.0, and `ui/components/math-runner/test-runner.tsx` still says "3.276 nats".
