# Multi-Perspective Review — P1 (academic-paper-reviewer v1.4, full mode)

**Manuscript:** *A Label-Ambiguity-Aware Multi-View Ensemble Framework for Subthreshold Depression Screening in College Students* (P1_en.md, 2026-07-19 revision; §4.5 now includes the COVID-era limitation).

**Scope instruction (author-specified, binding for this review):** The IRB approval number is currently `[pending]` and the English text will receive native-speaker copy-editing before submission. **Reviewers are instructed NOT to raise the missing IRB letter or English-language polishing as action items** — both are out of scope and will be handled pre-submission. Reviewers focus on scientific content, methodology, logic, contribution, structure, and clinical/domain validity.

---

## Phase 0 — Field Analysis & Reviewer Configuration

- **Primary discipline:** Medical informatics / machine learning for mental-health screening (psychoinformatics).
- **Secondary discipline:** Clinical psychology / psychiatric epidemiology (depression screening, psychometrics).
- **Methodology type:** Observational secondary analysis + supervised ML (multi-view learning, stacking, calibration, SHAP, DCA).
- **Target journal tier:** CMPB (Computer Methods and Programs in Biomedicine), CAS MED 2 / Elsevier; also compatible with J. affective disorders / BMC Med Inform Decis Mak.
- **Paper maturity:** Near-submission draft; content stage (pre language-polish).

**Reviewer roster (5 personas):**

| # | Persona | Expertise / lens |
|---|---------|------------------|
| EIC | CMPB Associate Editor | Journal fit, originality, significance, clinical relevance |
| R1 Methodology | Biostatistician / ML-methods | Validation rigor, leakage, CV, calibration, statistics, reproducibility |
| R2 Domain | Clinical psychologist / psychiatric epidemiologist | Psychometrics, SDS/SAS, subthreshold construct, clinical meaning |
| R3 Perspective | Digital-mental-health implementation scientist | Deployment, ethics, workload, policy, generalizability |
| DA | Devil's Advocate | Core-argument challenges, circularity, overclaiming, tautology |

---

## Phase 1 — Parallel Multi-Perspective Review

### EIC Review Report (Journal Fit & Significance)

**Strengths.** The manuscript is a strong methodological fit for CMPB: it couples established ML building blocks (stacking, isotonic calibration, SHAP, DCA) into a coherent campus-screening tool, and it addresses a real clinical blind spot (subthreshold risk below cutoff). The deployable 20-item short form and the uncertainty router are genuine translational assets that distinguish this from purely predictive papers. The writing is clear and the structured abstract conforms to the guide.

**Concerns.**
1. *Originality positioning.* The individual components are well established; the novelty rests on (i) the cross-view soft label and (ii) the subthreshold-recovery objective. The current framing sometimes reads as if the whole pipeline is novel. Tighten the "what is genuinely new" statement so reviewers do not suspect overclaiming (see R1/R2/DA).
2. *Significance vs. AUC.* I appreciate that the authors explicitly subordinate AUC to the 84-subgroup recovery. Keep that honest framing front-and-center; it is the paper's best defense against the "incremental ML" critique.
3. *Evidence tier.* Internal cohort N=1,498 plus a preliminary external check. Acceptable for CMPB, but the external result must be clearly labelled preliminary (it is, in §4.3 — good).

**Decision inclination:** Minor-to-Major Revision. The science is publishable; the required changes are about defending the core construct (the 84 subgroup) and reporting robustness, not about invalidating the approach.

---

### Reviewer 1 — Methodology Review Report

**Strengths.** Zero-leakage design is correctly implemented (SDS items excluded from features; soft label uses only the four predictor views; OOF teacher predictions prevent sample-level leakage). Nested CV for short-form selection is the right call and the honesty about the EPQ7 item (selected 0/5 folds) is exemplary. Calibration via isotonic regression + reliability diagram + Brier is appropriate. DCA is reported across the full threshold range.

**Weaknesses (actionable).**
1. **Single random seed (seed = 42) throughout.** Every AUC (0.941, 0.932, single-view 0.763–0.922, baselines) derives from one five-fold partition. With N=1,498 and several near-tied models (RF 0.932 vs SVM 0.932 vs proposed 0.941), seed variance can easily exceed the reported gaps. **Required:** re-run all CV with ≥10 seeds (or a stratified repeated-CV) and report mean ± SD; at minimum show the proposed vs hard-label vs RF/SVM differences survive seed variation. This is the single most important methodological gap.
2. **Soft-label gain significance is fragile.** DeLong p = 0.040 with Δ = 0.0059 (95% CI 0.0003–0.0115) is a borderline, tiny effect; the authors already call it "supporting, not headline" (good), but the borderline p should not be left as the only significance statement when many pairwise comparisons are implicitly made across Table 1. State plainly that no multiplicity correction is applied and that the effect is small.
3. **Calibration metric granularity.** Brier 0.0919 vs 0.0952 is a small absolute improvement; consider also reporting ECE (expected calibration error) and the reliability-diagram binning, so the "better calibrated" claim is quantitative, not just visual.
4. **Class-balance / threshold choice.** 39.3% positive is balanced enough; no issue. The top-decile recovery threshold is acknowledged as pragmatic (§2.5) with a 5–20% sensitivity analysis — adequate.

**Missing-key-reference check:** None critical. Cutoff provenance now cited ([48]) — corrects a prior gap.

---

### Reviewer 2 — Domain (Clinical Psychology) Review Report

**Strengths.** Using SDS≥53 and SAS≥50 as Chinese-norm cutoffs is now properly referenced ([3,48] / [3,29]); this resolves the earlier unreferenced-cutoff issue. The "double-subthreshold" operationalization is clinically intuitive and the label-robustness check (§4.2, re-anchoring on SAS≥50 and a composite rule, AUC 0.960/0.944) is a thoughtful, genuinely non-circular defense that many screening papers omit.

**Weaknesses.**
1. **"High-risk" is asserted, not demonstrated.** The 84 have mean SDS 47.0 and SAS 44.6 — both subthreshold, and there is no prospective outcome showing they convert to major depression. The paper correctly says "no independent gold standard" and "conversion remains to be confirmed" (§4.5), but the *clinical* weight placed on "recovering 84 overlooked high-risk students" slightly outruns the evidence. Soften the clinical-language in §4.3 ("actionable subgroup" is fine; avoid implying validated caseness).
2. **Self-report ceiling.** All four views + the outcome reference are self-reported; the "insight into psychological structure" (§4.4) is therefore an insight into the *covariance of self-reports*, not pathophysiology. The paper says this (good) — keep it visible, do not let the SHAP narrative drift into biological claim.
3. **Subthreshold construct.** Subthreshold depression is a recognized entity; briefly cite the relevant literature so the construct is grounded, not invented here.
4. **COVID context.** The newly added §4.5 limitation (early-pandemic sample) is appropriate and should stay.

---

### Reviewer 3 — Perspective (Implementation & Ethics) Review Report

**Strengths.** The paper thinks like a deployable system: short form (20 items, −78% burden), uncertainty router (human-in-the-loop), DCA net benefit. This is rare and valuable. The equity analysis (§3.8) showing higher recovery in rural / lower-academic strata is a genuine fairness contribution.

**Weaknesses.**
1. **Workload realism.** The uncertainty router sends the highest base-learner-disagreement tertile (499/1,498 = 33%) to human review, *on top of* the 84 flagged. In a real counselling service this is a large triage load; the paper notes the top-decile is "a pragmatic triage-capacity threshold" but does not quantify total referred volume vs. service capacity. Add a one-line workload estimate.
2. **Ethical stake (content-level, not the IRB letter).** Flagging students as "high-risk" with no gold standard carries stigma and false-positive cost. The human-in-the-loop design mitigates this well; state the false-positive posture explicitly (e.g., what fraction of flagged students are false alarms under the SDS reference).
3. **Generalizability.** Single related cohort + COVID era (now noted) + a preliminary cross-instrument external check. For a deployment paper, state the intended deployment population explicitly and warn against transfer to non-Chinese / post-pandemic settings.
4. **AI-use transparency.** The AI-statement (domestic LLM for language) is good and should remain; ensure it is preserved through copy-editing.

---

### Devil's Advocate Report

**Strongest Counter-Argument (the "tautology of recovery").**
The paper's headline contribution is "recovering 84 double-subthreshold students cutoff screening misses." But those 84 are *defined as the top decile of the ensemble's own risk score* among SDS−/SAS− students. The model is literally trained to rank risk; taking its top 10% and calling them "recovered overlooked risk" is partly tautological. The evidence that they are "real risk" is thin: mean SDS 47 / SAS 44.6 (still subthreshold) and a label-robustness check that merely shows the *model's ranking* transfers across anchors — which it would for any well-calibrated ranker. Nothing independent (prospective onset, clinician rating, ecological outcome) confirms they are high-risk. So the central clinical claim rests on a self-referential definition. The authors' honesty ("conversion to be confirmed," §4.5) does not fully neutralize this, because the *framing* of §4.3 still presents the 84 as a discovered clinical population rather than a model-defined tier.

**Issue List.**
- **CRITICAL — Construct circularity.** The 84 are model-defined, then validated against the model's own signal. Required: either (a) a non-model elevation anchor (e.g., show the 84 exceed SDS−/SAS− peers on an *external* distress measure not used in training, or on a future-onset proxy), or (b) explicitly reframe them as "model-flagged high-risk tier" rather than "recovered overlooked cases," and move the prospective validation from limitation to a stated required next step.
- **MAJOR — "Multi-view" necessity overstated.** SAS alone = AUC 0.922; full ensemble = 0.941 (Δ 0.019). The 84 are *below* the SAS cutoff, yet a SAS-only model recovers 56%. The added 44 come from ensembling weak views (resilience/attention/personality, each AUC 0.76–0.81 alone). Plausibly, a better-tuned single anxiety model or a simple SAS+EPQ composite would recover most of them. The claim "multi-view integration, not a single anxiety scale, is required to recover the subthreshold group" is not established by an ablation that only compares to a vanilla SAS model.
- **MAJOR — Soft-label gain is negligible.** p = 0.040, Δ = 0.0059. Calling even this "supporting" is generous; the honest reading is "indistinguishable from hard-label in practice." The framework's value is the recovery + calibration + short form, not the soft label. Do not let the title/method sell the soft label as the differentiator when the evidence for its edge is borderline.
- **MINOR — "Zero-leakage" rhetorical inflation.** Predictor views are reused as both teacher input and meta-learner features; the authors correctly note this is multi-view learning, not outcome leakage. Fine — but the phrase "zero-leakage design" in §2.3/Abstract overstates a sample-level (not architectural) guarantee. Say "no outcome leakage" instead.
- **MINOR — External "replication" is cross-construct.** The 1,993 recovered externally use PHQ-9/GAD-7 on a different cohort; it corroborates the *procedure*, not the *cohort finding*. Keep the "preliminary corroboration" wording; do not let it read as validation.

**Ignored Alternative Explanations / Paths.**
- A simpler two-scale (SAS + EPQ) model might match recovery at far lower complexity — never tested.
- The 84 could largely be students with high trait anxiety but no depression (the anxiety view dominates); "subthreshold depression" may actually be "subthreshold anxiety." The paper's own data (anxiety-dominant SHAP) supports this rival explanation, which is under-discussed.

**Missing Stakeholder Perspectives.**
- The *counselling-service operator*: who acts on the 84 + 499 routed cases, and at what cost? (See R3.)
- The *flagged student*: stigma / false-positive harm from a no-gold-standard "high-risk" label. (Content-level ethics, not the IRB letter.)

**Observations (Non-Defects).** The honesty about AUC being "supporting not headline," the nested-CV short-form discipline, and the equity subgroup analysis are genuinely strong and should be preserved.

---

## Phase 2 — Editorial Decision & Revision Roadmap

**Decision: Major Revision.** (Per skill rules, the Devil's Advocate CRITICAL on subgroup circularity prevents an Accept; the approach is sound and the paper is salvageable, so not a Reject.)

### Revision Roadmap

#### Priority 1 — Required (must address)
| # | Issue | Source | Suggested action |
|---|-------|--------|------------------|
| R1 | Subgroup circularity / tautology of the 84 | DA-CRITICAL, R2 | Reframe §4.3: present the 84 as a *model-flagged high-risk tier* (not "recovered overlooked cases"); add a non-model elevation anchor if any external distress measure exists, else move prospective validation to an explicit required next step. Keep "no independent gold standard" prominent. |
| R2 | Single random seed; no robustness | R1 | Re-run all CV with ≥10 seeds (or repeated stratified CV); report mean ± SD for the proposed, hard-label, and RF/SVM AUCs. Confirm the proposed > hard-label > baselines gap survives. |
| R3 | "Multi-view necessity" under-established | DA-MAJOR | Add an ablation: a tuned SAS+EPQ (2-view) model and/or a better single-anxiety model; show whether recovery drops materially vs the 4-view ensemble. Adjust the "required, not a single anxiety scale" claim to match. |
| R4 | Soft-label edge overstated | DA-MAJOR, R1 | Consistently frame the soft-label gain as negligible/borderline (already partly done); ensure Abstract/§2.3/§3.2/§4.5 agree; change "zero-leakage design" → "no outcome leakage." |

#### Priority 2 — Suggested
| # | Issue | Source | Suggested action |
|---|-------|--------|------------------|
| S1 | ECE not reported | R1 | Add ECE alongside Brier in §3.5. |
| S2 | Rival explanation: subthreshold anxiety vs depression | DA | Discuss in §4.4 that anxiety-dominant SHAP is consistent with the 84 being high-trait-anxiety; frame recovery as "multi-domain distress" not strictly "depression." |
| S3 | Workload realism | R3 | One line quantifying total referred volume (84 + 499 tertile) vs counselling capacity. |
| S4 | Subthreshold construct grounding | R2 | Cite subthreshold-depression literature in §1/§4.3. |
| S5 | External "replication" expectation mgmt | DA | Keep "preliminary corroboration" wording; do not let §4.3 read as validation. |

#### Priority 3 — Nice to fix
| # | Issue | Source |
|---|-------|--------|
| N1 | Inline figure/table cross-references already added — verify all present | R1(prev) |
| N2 | Preserve AI-use statement through copy-editing | R3 |
| N3 | Keep equity §3.8 visible in Discussion | R3 |

**Consensus vs disagreement.** Consensus (EIC, R1, R2, R3, DA): the pipeline is sound, the translational extras (short form, router, DCA) are strong, and the paper must (a) defend the 84 subgroup against circularity and (b) add seed robustness. Disagreement: DA would downgrade the soft-label's role more aggressively than the authors; the other reviewers accept the authors' "supporting, not headline" framing as adequate *if* R4 is applied consistently.

**Note (binding scope):** No reviewer raises the pending IRB number or English copy-editing as action items, per the author's instruction; both are handled pre-submission.

---

*This review is a content-stage simulation. The author intends to re-run it after native-language editing and after acting on the meaningful suggestions above.*
