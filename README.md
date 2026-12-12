# Repository for the analysis code

This repository accompanies the paper *Label-ambiguity-aware machine learning for depression screening in college students: a methodological comparison of supervision targets for questionnaire-based risk stratification*.

It contains the analysis scripts and numerical results used to produce the figures and tables in the paper. Raw data and manuscript files are not included.

---

## Repository structure

```
analysis/
├── modeling/         Core ensemble modeling and integrated prediction
├── audit/            Scale scoring checks, audits, and reference verification
├── robustness/       Robustness, subgroup, and cross-instrument replication
├── shortform/        Short-form scale (LAA-SF20) design
├── interpretability/ SHAP interpretability
└── out/              Result tables (all numbers reported in the paper)
```

---

## Scripts

### `analysis/modeling/` — core ensemble modeling

- `run_oof.py` — Main pipeline: computes teacher out-of-fold (OOF) predictions with a 5-fold RF300 protocol and drives `oof_worker.py` over 5 outer folds to produce the ensemble OOF, combined into `oof.npz`.
- `oof_worker.py` — Worker for a single outer fold, using the leakage-free split prepared by `run_oof.py`.
- `add_baselines.py` — Adds flat baselines (RF / SVM / MLP / XGBoost / LightGBM) OOF AUC for comparison; the manuscript reports the scikit-learn boosting variants produced by `rerun_tables.py`.
- `view_combos.py` — Enumerates all 2⁴−1 = 15 view combinations, reporting AUC and the overlap with the model-identified screen-negative subgroup per combination.
- `c1_minimal.py` — Minimal implementation of the label-ambiguity-aware multi-view screening framework.
- `c1_ext.py` — Extended analysis including high-feasibility item variants.
- `threshold_sweep.py` — Sensitivity sweep of the top-decile flagging threshold used to define the model-identified subgroup.

#### Strictly nested protocol (revision round)

- `rerun_nested.py` — Strictly nested five-fold protocol. The hard-label, soft-label and continuous-SDS comparators share the *identical* learner, folds and 91 predictors; only the target differs. Feature scaling, teacher out-of-fold generation, stack fitting, isotonic calibration and threshold selection are all confined to the outer training fold. Per-fold outer test indices are written to `analysis/out/rerun/main_nested.json` under `visibility`, so the data each step could access is auditable.
- `rerun_tables.py` — Rebuilds the model-comparison, calibration and ablation tables from the nested outputs.
- `rerun_external_oof.py` / `rerun_external_final.py` — Cross-instrument replication on the open Xinxiang Medical University cohort, including the PHQ-9 response-time leakage check and held-out calibration.
- `verify_delta.py` — Paired-bootstrap verification of the soft-minus-hard AUC difference.

### `analysis/audit/` — scale scoring checks, audits, and reference verification

- `sas_defense.py` — Empirical analysis addressing why an ensemble is used when SAS alone is strong.
- `epq_l_check.py` — Confirms the EPQ-L item coding relation (1/2 reversed).
- `epq_l_correction.py` — Applies the EPQ-L (0–6) coding correction.
- `epq_l_group_analysis.py` — Group analysis of EPQ-L by depression label.
- `epq_l_verify2.py` — Verifies EPQ-L scoring against the depression label (SDS≥53).
- `verify_sas_audit.py` — Independent audit of SAS scoring.
- `verify_sas_d.py` — Recomputes the SAS effect size (Cohen's *d*).
- `verify_refs_crossref.py` — Verifies reference entries via Crossref.
- `dump_codebook.py` — Exports the dataset item codebook.
- `read_excel_codebook.py` — Reads the Excel codebook.
- `cronbach_alpha.py` — Internal consistency (Cronbach's α) of the five instruments in the present sample.
- `find_five_audit.py` — Locates and characterises the five records that differ between the exported file and the earlier published wave from the same sampling frame.
- `youden_point.py` — Youden-optimal operating point with its sensitivity and specificity.

### `analysis/robustness/` — robustness, subgroups, and cross-instrument replication

- `gender_robustness.py` — Gender-stratified robustness check.
- `subgroup_robustness.py` — Robustness across external subgroups (residence, academic performance, etc.).
- `seed_robustness.py` — Random-seed robustness / R² closure experiment.
- `label_robustness.py` — Label robustness sensitivity analysis.
- `external_validation.py` — Cross-instrument conceptual replication on the open Xinxiang Medical University cohort (n≈24,292); outputs are not presented as external validation.
- `disagreement_rule_rev2.py` — Base-learner disagreement routing rule recomputed under the nested protocol; the disagreement is |p_random forest − p_linear regression| on the 91 items.
- `subgroup_robustness_rev2.py` — Per-stratum nested AUC and flag rates (sex, residence, age band, academic performance, ethnicity).

### `analysis/shortform/` — short-form scale (LAA-SF20) design

- `shortform_explore.py` — Systematic search over short item sets (AUC upper bound + minimal-view-coverage variants).
- `shortform_design.py` — Design trade-offs: LAA-SF20 (greedy) vs balanced vs full SAS.
- `shortform_nested.py` — Nested CV to lock optimistic bias and confirm the full-set ceiling.
- `shortform_final.py` — Final LAA-SF20: nested-CV forward-greedy short form (20 items).
- `efficiency_curve.py` — Item-count versus nested-CV AUC curve (exploratory; no deployable short instrument is claimed).

### `analysis/interpretability/` — SHAP interpretability

- `shap_cases.py` — Case-level Shapley explanation for model-identified screen-negative students.
- `shap_rerun.py` — Permutation-sampling Shapley values for the **final stacked ensemble** (random forest + linear regression base learners, unregularized linear-regression meta-learner), aggregated to the view level by summing item-level values within each view.

---

## Result tables (`analysis/out/`)

**Model comparison and baselines**
- `baseline_ml.csv` — OOF AUC of flat ML baselines (RF / SVM / MLP / XGB / LightGBM).
- `baseline_compare.csv` — This framework vs literature ML baselines.
- `view_combos.csv` / `view_combos.json` — All 15 view-combination AUCs + overlap with the model-identified subgroup.

**Calibration and decision value**
- `dca.csv` — Decision curve analysis net benefit.
- `reliability_hard.csv` / `reliability_soft.csv` — Calibration curves under hard / soft labels.
- `efficiency_curve.csv` / `efficiency_curve.json` — Item-count versus nested-CV AUC curve (exploratory).

**Robustness outputs**
- `gender_robustness.json` — Gender-stratified AUC / overlap counts.
- `subgroup_robustness.json` — Subgroup (rural/urban, academic, etc.) robustness.
- `seed_robustness.json` / `seed_robustness_partial.json` — Seed robustness R² closure.
- `label_robustness.json` — Label robustness sensitivity.
- `subthreshold_sensitivity.csv` — Top-decile flagging sensitivity of the model-identified subgroup.

**Short form (LAA-SF20)**
- `shortform_final_summary.json` — Final LAA-SF20 20-item configuration.
- `shortform_forward_freq.csv` — Forward-selection frequency per outer fold.
- `shortform_item_freq.csv` — Item selection frequency.

**Interpretability and diagnostics**
- `shap_view.csv` / `shap_item.csv` — View-level / item-level SHAP attributions.
- `shap_cases.json` — Case-level Shapley values for model-identified screen-negative students.
- `sas_defense.json` — Numbers behind the "why ensemble" analysis.
- `uncertainty_routing.json` — Grey-zone / uncertainty routing statistics.
- `partial_#1_significance.json` — Test of Proposition 1 (multi-view pooling reduces supervision noise).

**Strictly nested protocol outputs (`analysis/out/rerun/`)**
- `main_nested.json` — Per-fold outer test indices, development/calibration split sizes and every comparator metric. This is the file that documents which students each modelling step could access.
- `tables.json`, `subgroup_rev2.json`, `disagreement_rev2.json`, `external_*.json`, `verify_delta.json` — Rebuilt tables, subgroup robustness, disagreement routing, external replication and paired-bootstrap verification.
- `shap_rev2.json`, `shap_view.csv`, `shap_item.csv`, `fig8_cases_rev2.json` — Shapley attributions for the final stacked ensemble.

**Overview**
- `summary.json` — Master table of core numbers (AUC, calibration / Brier, overlap counts, etc.).

---

## Reproduction

Environment: Python 3.11+, with `pandas / numpy / scikit-learn / statsmodels / matplotlib / pyreadstat / openpyxl`. The Shapley values are computed with the repository's own permutation-sampling implementation, so no external interpretability package is required.

```bash
# 1) Core OOF ensemble prediction (invokes modeling/oof_worker.py automatically)
python analysis/modeling/run_oof.py

# 2) Regenerate the LAA-SF20 short-form configuration
python analysis/shortform/shortform_final.py

# 3) Cross-instrument external validation
python analysis/robustness/external_validation.py

# 4) Strictly nested protocol: per-fold indices and all comparator metrics
python analysis/modeling/rerun_nested.py --part main
python analysis/modeling/rerun_tables.py

# 5) Shapley attributions for the final stacked ensemble
python analysis/interpretability/shap_rerun.py 40
```

Per-fold outer test indices and the size of each development/calibration split are
written to `analysis/out/rerun/main_nested.json` (`visibility`). The nested protocol
reproduces every discrimination, calibration and ablation value reported in the paper.

All numbers reported in the paper are produced by these scripts and written to `analysis/out/`.

---

## Data availability

The raw dataset is not publicly available due to ethical restrictions. The analysis scripts read the local `data/` directory through an absolute path; to reproduce the results, place the dataset at the corresponding path or request access from the corresponding author.
