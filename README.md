# An Organic Operator and AI Operator Collaborative Review of Active Inference Free Energy Minimization

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.19785799.svg)](https://doi.org/10.5281/zenodo.19785799)

**Live UI:** https://active-inference-collaborative-review.vercel.app — interactive document viewer, audit register, math runner (all 11 tests), and active inference agents.
**Zenodo record:** https://zenodo.org/records/19785799 (v0.1.0, archived 2026-04-26, MIT)
**Walkthrough video** (unlisted): https://www.youtube.com/watch?v=sC7ED88Y0Ak (~12 min)
**Manuscript:** [`Manuscript_Draft_v2.md`](Manuscript_Draft_v2.md) (1,157 lines)
**Status:** v2 draft. Layer 1 (AI-executable) of the [Audit Remediation Plan](Audit_Remediation_Plan.md) is complete. Layer 2 (human expert review) gates remain pending.
**Authors:** Michael Polzin (organic operator) with AI co-contributors:
- **Anthropic Claude (Opus 4.7)** — primary drafting, audit, and P0–P4 remediation across four documented sessions; see `Manuscript_Draft_v2.md` Appendix E.2.
- **OpenAI GPT**, accessed via two Custom GPTs both built on the **ORCHESTRATE Method** ([book / Amazon](https://www.amazon.com/ORCHESTRATE-Prompting-Professional-AI-Outputs/dp/B0G2BJKDM6)):
  - **Ai Onna** — produced the prior independent peer review captured as SOURCE C, which catalyzed the audit chain.
  - **Jules** — Custom GPT collaborator on the ORCHESTRATE workflow.
**License:** MIT (this repo); source materials referenced are NOT redistributed (see "Source materials" below).

---

## What this is

This repository contains a collaborative review of variational free energy as it is used in active inference, organized as an audit-grade re-presentation of the central variational identity together with a transparent provenance trail. The contribution is the *audit method and discipline*, not new mathematics; the underlying identities are standard since Beal (2003) and Friston's subsequent work, and are restated here from definitions with reproducible numerical verification.

The manuscript treats Maren's *Themesis Technical Report TR-2019-01v6* ("Derivation of the Variational Bayes Equations") as a *test case* — not a target — for the audit method. Several of the audit's findings build directly on Maren's exposition; four specific pedagogical contributions are credited explicitly in the Preface.

This is AI-augmented work. Provenance is documented at four levels of granularity:

1. **Session-level** — the four AI sessions and their contributions (Manuscript_Draft_v2.md Appendix E.2).
2. **Phase-level** — five phases of remediation (P0 reproducibility, P1 provenance, P2 math refinements, P3 framing, P4 v2 production; OODA worksheets for P1–P4), plus P5, the first Layer 2 inspection (original Maren PDF; `Phase_P5_OODA.md`).
3. **Patch-level** — 27 documented patches v1 → v2 in `v2_patches.md`.
4. **Sentence-level** — `Provenance_Map.csv` (145 rows) tracing each substantive claim to its evidence class, source anchor, and verification method.

The reproducibility repository ([`manuscript-v2-reproducibility/`](manuscript-v2-reproducibility/)) provides 107 deterministic pytest cases across 11 numerical demonstrations plus a check of the published output, with bit-identical reference output, a `Dockerfile`, and a CI matrix (3 OS × 3 Python versions = 9 cells). The pytest cases import the script that prints the published numbers and compare it with independently computed values (exact enumeration, 40-digit logarithms, quadrature), so a wrong formula in the script fails them.

Statements in `Manuscript_Draft_v2.md` that the suite now contradicts, or that are out of date, are listed with proposed replacement text in [`MANUSCRIPT_CORRECTIONS_DRAFT.md`](MANUSCRIPT_CORRECTIONS_DRAFT.md). The manuscript itself is unchanged since v0.1.0.

---

## Repository structure

```
.
├── README.md                            (this file)
├── LICENSE                              (MIT)
├── CITATION.cff                         (citation metadata; DOI of the v0.1.0 archive)
├── .zenodo.json                         (Zenodo deposit metadata)
├── .gitignore
├── .gitmodules                          (declares the jido submodule)
├── .github/workflows/
│   ├── ci.yml                           (top-level CI; runs reproducibility suite)
│   └── ui-build.yml                     (UI typecheck + production build)
│
├── Manuscript_Draft_v2.md               ← THE MANUSCRIPT (start here)
├── MANUSCRIPT_CORRECTIONS_DRAFT.md      (proposed corrections for a future version; not applied)
├── Manuscript_Draft_v1.md               (historical first draft, preserved)
├── Manuscript_Draft_v1_Audit.md         (audit-of-audit performed on v1)
├── Revision Research and Test Notes.txt (prior audit-session deliverable)
│
├── Audit_Remediation_Plan.md            (remediation plan: P0–P4 and Layer 2)
├── Phase_P1_OODA.md                     (provenance phase OODA worksheet)
├── Phase_P2_OODA.md                     (math refinements OODA worksheet)
├── Phase_P3_OODA.md                     (title and framing OODA worksheet)
├── Phase_P4_OODA.md                     (v2 production OODA worksheet)
├── Phase_P5_OODA.md                     (Layer 2 §6 settlement: original Maren PDF)
│
├── v2_patches.md                        (27 documented v1 → v2 patches)
├── Provenance_Map.csv                   (145-row sentence-level claim trace)
│
├── Layer2_Inspection_Specs.md           (8 primary-source inspection specs for human reviewers)
├── Pre_Publication_Checklist.md         (venue-by-venue compliance gates)
├── FILE_RENAMING_LOG.md                 (source-file rename audit trail)
│
├── Codex_Verification_and_UI_Prompt.md  (delegation brief for verification + UI work)
├── Codex_Phase1_Verification_Report.md  (Phase 1 verification results)
├── Codex_Phase2_UI_Report.md            (Phase 2 UI construction report)
├── UAT_QA_Report.md                     (UI acceptance / QA pass)
├── verify_e1_e15.py                     (Phase 1 check of E1–E15 against the Maren text; needs the
│                                         non-redistributed source text)
├── verify_phase15_consistency.py        (Phase 1.5 cross-source consistency checks)
├── verify_provenance_sample.py          (Phase 1.4 seeded 20-row sample of Provenance_Map.csv)
├── audit_tests.py                       (legacy v1 test script; superseded by v2 suite)
│
├── AGENTS.md                            (agent-framework policy: Jido is mandatory)
├── jido/                                (git submodule: agentjido/jido; run
│                                         `git submodule update --init` to fetch it)
├── knowledgebase/                       (curated Jido reference notes; see knowledgebase/ReadmeAI.MD)
├── ui/                                  (Next.js UI: document viewer, audit register, math runner,
│                                         agents; see ui/README.md)
│
└── manuscript-v2-reproducibility/       (the deterministic reproducibility repo)
    ├── README.md                        (run instructions + acceptance criteria)
    ├── LICENSE                          (MIT)
    ├── Dockerfile                       (pinned Python 3.12.10)
    ├── requirements.txt                 (exact pytest pin; no numpy)
    ├── audit_tests_v2.py                (main test script; no RNG; deterministic; importable)
    ├── reference_output.txt             (bit-identical expected output)
    ├── .gitattributes                   (forces LF line endings)
    ├── .github/workflows/ci.yml         (CI within the subdir, mirrored at repo root)
    └── tests/
        ├── oracle.py                    (independent reference values; not a test file)
        ├── test_00_published_output.py  (script output == reference; all verdicts PASS)
        ├── test_01_discrete.py
        ├── test_02_bad_posterior.py
        ├── test_03_support_mismatch.py
        ├── test_04_gaussian_conjugate.py  (was test_04_gaussian_mc.py; no Monte Carlo)
        ├── test_05_sign_falsification.py
        ├── test_06_L_expansion.py
        ├── test_07_measure_transformation.py
        ├── test_08_markov_blanket_ci.py
        ├── test_09_appendix_b_sign.py
        ├── test_10_cvm_kikuchi.py
        └── test_11_complexity_accuracy.py
```

---

## Source materials (NOT redistributed in this repo)

The audit references and analyzes the following primary materials. **None is redistributed in this repository.** Readers should obtain them from their respective publishers.

- **SOURCE A** — Maren, A. J. (2024). *Derivation of the Variational Bayes Equations.* Themesis Technical Report TR-2019-01v6. Available from Themesis or by contacting the author. Copyright Alianna J. Maren / Themesis Inc.
- **SOURCE B** — Parr, T., Pezzulo, G., & Friston, K. J. (2022). *Active Inference: The Free Energy Principle in Mind, Brain, and Behavior.* MIT Press. ISBN 9780262045353. Available open access from MIT Press under CC BY-NC-ND. Copyright Massachusetts Institute of Technology.
- **SOURCE C** — A prior peer review produced by a GPT-class large language model (filename `Ai Onna GPT5.4 Pro.docx`); the specific model variant is taken on the operator's report. Not redistributed. Substantive findings are summarized in the audit; full text is not reproduced for third-party-content reasons.
- **Beal, M. J. (2003)**, **Friston (2013, 2015)**, **Sengupta, Stemmler & Friston (2013)**, **Kikuchi & Brush (1967)**, **Blei, Kucukelbir & McAuliffe (2017)** — primary references not directly inspected by the AI audit chain. Specifications for human Layer 2 inspection of each are in [`Layer2_Inspection_Specs.md`](Layer2_Inspection_Specs.md).

The audit's findings (E1–E10 in `Manuscript_Draft_v2.md` Appendix D) cite specific lines of SOURCE A and SOURCE B by line number. A reader obtaining the source materials independently can verify each citation by direct reading.

---

## Quick-start: verify reproducibility

```bash
git clone https://github.com/TMDLRG/An-Organic-Operator-and-AI-Operator-Collaborative-Review-of-Active-Inference.git
cd An-Organic-Operator-and-AI-Operator-Collaborative-Review-of-Active-Inference/manuscript-v2-reproducibility

# Install dependencies (pytest only, exact pin; the main script needs only the standard library)
pip install -r requirements.txt

# Run the deterministic test suite
python audit_tests_v2.py

# Verify bit-identical output to the reference
python audit_tests_v2.py > out.txt && diff out.txt reference_output.txt
echo "Exit code: $?"   # should be 0

# Run the pytest harness (107 cases: 11 tests plus a check of the published output)
pytest tests/ -v
```

For full cross-platform reproducibility (from the same `manuscript-v2-reproducibility/` folder):

```bash
docker build -t aoaiop-tests .
docker run --rm aoaiop-tests
```

CI (top-level `.github/workflows/ci.yml`) verifies this on every push across Linux / Windows / macOS × Python 3.11 / 3.12 / 3.13.

---

## Reading order for new readers

| Time available | What to read | Why |
|---|---|---|
| 5 minutes | This README + `Manuscript_Draft_v2.md` Abstract | Get the gist |
| 1 hour | Above + `Manuscript_Draft_v2.md` Chapter 4.5 (q/p discipline) + Appendix D (Error Register) | The load-bearing audit findings + conciliatory framing |
| 4 hours | Full `Manuscript_Draft_v2.md` + run reproducibility tests | Substantive engagement |
| 8 hours | Above + `Manuscript_Draft_v1_Audit.md` + relevant `Phase_P*_OODA.md` | The audit chain in full |
| Collaborative | Engage with one or more error register items in writing; or execute one of the Layer 2 inspections per `Layer2_Inspection_Specs.md` | Convert AI audit to peer-reviewed work |

---

## What this work cannot deliver alone

Per the explicit honesty framing in `Audit_Remediation_Plan.md` §0.1 and §9, AI-augmented work has structural limits:

- **Cannot certify mathematical truth.** A correct derivation is not the same as truth in the academic sense; that requires community use, citation, and time.
- **Cannot replace human peer review.** Eight Layer 2 gates are listed in `Layer2_Inspection_Specs.md` and require human reviewers with access to primary sources.
- **Cannot verify primary sources** that were not in the working directory at audit time (Beal 2003, Friston 2013/2015, Sengupta et al. 2013, Kikuchi & Brush 1967, Blei et al. 2017, original Maren PDF for E8 settlement).
- **Cannot prevent post-publication errata.** A corrigenda channel is specified in `Pre_Publication_Checklist.md` §7.

This repository is the **AI-layer asymptote** of what is achievable without expert human review. Layer 2 is the path forward.

---

## Citation

Please cite the archived release (preprint, v0.1.0, Zenodo):

> Polzin, M., with Anthropic Claude (Opus 4.7), OpenAI GPT — accessed via the *Ai Onna* and *Jules* Custom GPTs, both built on the **ORCHESTRATE Method** — and TMDLRG (2026). *An Organic Operator and AI Operator Collaborative Review of Active Inference Free Energy Minimization: Reviewable Foundations, Reproducible Tests, and Open Tensions* (v0.1.0) [Preprint]. Zenodo. https://doi.org/10.5281/zenodo.19785799
>
> ORCHESTRATE Method reference: *ORCHESTRATE — Prompting for Professional AI Outputs.* Amazon: https://www.amazon.com/ORCHESTRATE-Prompting-Professional-AI-Outputs/dp/B0G2BJKDM6

The v0.1.0 Zenodo record is archived and does not change. Work committed after it (for example the strengthened test harness and `MANUSCRIPT_CORRECTIONS_DRAFT.md`) is not part of that record; to cite it before a new release is archived, add the repository URL and commit hash. Machine-readable metadata is in [`CITATION.cff`](CITATION.cff).

## Reporting issues

Please open a GitHub issue. Substantive critique of the audit is welcome — see `Manuscript_Draft_v2.md` Appendix F (Invitation for Expert Review) for suggested review questions. Layer 2 inspection submissions can be opened as pull requests adding to `Layer2_Inspection_Specs.md`.

## Acknowledgments

See `Manuscript_Draft_v2.md` Dedication for full acknowledgments. None of the people or institutions named has reviewed or approved this draft.

— Last updated: 2026-12-18
