# Verification Review Report — P1 (academic-paper-reviewer v1.4, re-review mode)

**Manuscript:** *A Label-Ambiguity-Aware Multi-View Ensemble Framework for Subthreshold Depression Screening in College Students* (P1_en.md / P1_zh.md, post A/B/C revision; 2026-07-19).
**Mode:** re-review (verification of the 2026-07-19 revision roadmap + A/B/C content round).
**Scope (binding):** IRB number `[pending]` and English copy-editing are out of scope (handled pre-submission). Review covers scientific content, methodology, logic, construct validity.

**Input:** Original Revision Roadmap (`revision_roadmap.md`) + DA items from `multi_reviewer_report.md` + current EN/ZH manuscripts.

---

## Decision

**Major Revision** — but narrowed. The DA-CRITICAL circularity (R1) and both DA-MAJOR items (R3 multi-view necessity, R4 soft-label framing) are now **CLOSED**. Two Priority-1 items remain open: **R2 (single seed)** and **F1 (citation [46] integrity)**. Per skill rules, all Priority-1 items must be FULLY_ADDRESSED for Accept; therefore the decision cannot be Accept yet, but the revision scope has shrunk from "4 open P1 items" to "seed robustness + 1 citation check."

---

## Revision Response Checklist

### Priority 1 — Required Revisions

| # | Original Review Comment | Status | Revision Location | Quality Assessment |
|---|------------------------|--------|-------------------|-------------------|
| R1 | Subgroup circularity / tautology of the 84 (DA-CRITICAL) | **FULLY_ADDRESSED** | §4.3 (L162), §4.6 (L173) | Reframed as model-flagged high-risk tier, not recovered cases: *"not 'missed cases' in the diagnostic sense… a high-risk, actionable subgroup"* (L162). Prospective follow-up made the explicit required next step: *"The most important next step is prospective follow-up of the 84… to confirm conversion"* (L173). **Plus** an empirical non-model anchor added: the 84 match the cohort's SDS≥53 group on every scale (mean SAS 44.6 vs 36.2 vs 54.6; CDRISC 85.9 vs 95.8 vs 85.5; all p<0.05), closing the self-referential definition with a cohort-internal clinical reference. |
| R2 | Single random seed; no robustness (R1) | **NOT_ADDRESSED** | §3.2 (L103), §2.4 (L242–249) | Manuscript still fixes global `seed = 42` (numpy, CV, all models). No ≥10-seed or repeated-CV mean±SD. This is the single most important remaining methodological gap and blocks Accept. |
| R3 | "Multi-view necessity" under-established (DA-MAJOR) | **FULLY_ADDRESSED** | Fig 4 Panel C, §3.3 (L123) | Added SAS-centric ablation: SAS alone recovers 47/84 (56%); SAS+CDRISC reaches 60/84 (71%); 4-view sits at 56/84 because the meta-learner weights the high-AUC anxiety signal. Claim qualified to *"the non-anxiety views earn their keep in subthreshold recovery rather than headline AUC"* (§4.5 L170, §3.3). The ablation the reviewer asked for is now present. |
| R4 | Soft-label edge overstated / "zero-leakage" inflation (DA-MAJOR, R1) | **FULLY_ADDRESSED** | §1 (L34, fixed this round), §2.3, §3.2, §4.3, §4.5, §5 | "zero leakage" → "no outcome leakage" (last spaced variant caught and fixed at L34 during this re-review); "supporting not headline" consistent across Abstract/§2.3/§3.2/§4.5; external result kept as "preliminary cross-instrument corroboration" (§4.3 L164). |

### Priority 2 — Suggested Revisions

| # | Original Review Comment | Status | Notes |
|---|------------------------|--------|-------|
| S1 | ECE not reported (R1) | NOT_ADDRESSED | Brier only; ECE still absent from §3.5. |
| S2 | Rival explanation: subthreshold anxiety vs depression (DA) | **FULLY_ADDRESSED** | §4.5 limitation #3 (L170): *"we cannot fully separate subthreshold depression from subthreshold anxiety… a companion anxiety-focused study is planned"*; §4.6 names the companion anxiety analysis. |
| S3 | Workload realism (R3) | NOT_ADDRESSED | No line quantifying total referred volume (84 + 499 tertile) vs counselling capacity. |
| S4 | Subthreshold construct grounding — cite literature (R2) | NOT_ADDRESSED | Construct used throughout; no dedicated subthreshold-depression citation added in §1/§4.3. |
| S5 | External "replication" expectation management (DA) | **FULLY_ADDRESSED** | §4.3 L164 "preliminary cross-instrument corroboration"; §4.5 L170 frames the dedicated replication as "in preparation." |

### Priority 3 — Nice to fix

| # | Original | Status |
|---|---------|--------|
| N1 | Inline figure/table cross-references present | **FULLY_ADDRESSED** |
| N2 | Preserve AI-use statement through copy-editing | **FULLY_ADDRESSED** (L187) |
| N3 | Keep equity §3.8 visible in Discussion | **FULLY_ADDRESSED** (§4.3 L162 references §3.8) |

### Prior roadmap integrity item (from `revision_roadmap.md`)

| # | Original | Status |
|---|---------|--------|
| F1 | Citation [46] likely fabricated/hallucinated — verify or replace (P1 blocker) | **NOT_ADDRESSED** (pre-submission integrity task; still pending verification per `paper-audit`) |

---

## New Issues (discovered during revision)

| # | Type | Location | Description |
|---|------|----------|-------------|
| NEW-1 | Wording strength | §4.3 (L162) | The SDS≥53 reference group is called *"clinically depressed (SDS ≥ 53) students"*. SDS≥53 is a screening cutoff, not a diagnosis; this slightly outruns the paper's own "no independent gold standard" caveat (R2-domain concern #1). Suggest "screen-positive (SDS≥53)" to stay internally consistent. **Minor.** |
| NEW-2 | Potential reviewer follow-up | Fig 4 Panel C / §3.3 | SAS+CDRISC (71%) recovers *more* of the 84 than the 4-view ensemble (67%). A reviewer may ask "why use all four views?" The manuscript explains this via meta-learner weighting + calibration/AUC, but one added sentence noting the full ensemble is selected for **calibration and cross-anchor stability, not maximal raw recovery** would pre-empt the question. **Minor.** |
| NEW-3 | Resolved during re-review | §1 (L34) | Leftover spaced variant "zero leakage from the depression outcome" caught and fixed → "no outcome leakage." (ZH already correct at L35; lockstep maintained.) |

---

## Decision Rationale

Per skill rule, the Editorial Decision cannot be Accept while any Priority-1 item is NOT_ADDRESSED. R1, R3, R4 are closed (the three DA-driven scientific items). R2 (single seed) remains open and is the only DA-driven scientific blocker; F1 (citation [46]) is an integrity pre-submission task carried over from the roadmap. The paper has moved from *Major Revision with 4 open P1 items* to *Major Revision with 1 scientific + 1 integrity P1 item* — a substantial de-risking. The translational assets (20-item short form, uncertainty router, DCA, equity analysis) and the now-defended 84 subgroup make the science publishable; only seed robustness stands between this and a Minor/Accept decision.

## Residual Issues (handle pre-submission or as Acknowledged Limitations)

- **R2 (must fix):** re-run all CV with ≥10 seeds (or repeated stratified CV) and report mean ± SD for proposed / hard-label / RF / SVM AUCs; confirm the proposed > hard-label > baselines ordering survives seed variance. Highest-impact remaining change.
- **F1 (must fix pre-submission):** verify or replace citation [46] (per `paper-audit` integrity workflow).
- **S1 / S3 / S4 (cheap adds, non-blocking):** ECE alongside Brier; one workload line; one subthreshold-depression construct citation.

## Recommended next action

Execute the ≥10-seed robustness re-computation (R2). This is the one experiment that would move the decision toward Minor/Accept. The `view_combos.py` / `c1_ext.py` family already pins `random_state=42`; wrapping them in a seed loop (e.g., seeds 0–9 or 42±[0..9]) and patching Table 1 + §3.2 with mean±SD is a contained, high-value edit. Offer to run it on confirmation.

---

*Re-review is a content-stage simulation. Native-language copy-editing and the IRB letter remain out of scope, per author instruction.*
