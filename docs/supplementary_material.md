# Supplementary Material

## A Label-Ambiguity-Aware Explainable Multi-View Ensemble Learning Framework for Subthreshold Depression Risk Stratification in College Students

---

## S1. Supplementary Methods

### S1.1 LAA-SF20 item selection
The 20-item short form (LAA-SF20) was derived by nested cross-validation forward stepwise selection. In each outer fold, features were ranked by their incremental contribution to a regularized logistic-regression meta-learner and added greedily until the nested validation AUC stopped improving. The final form retains 20 items spanning the four predictor views: 10 SAS (anxiety), 5 EPQ (neuroticism), 4 CDRISC (resilience), and 1 APNI (attentional bias). Ten of the 20 items were selected in all five outer folds and 11 in at least four folds, indicating high cross-fold stability. Item codes and source scales are listed in Supplementary Table S1.

### S1.2 Hyperparameter search spaces
All base learners and the meta-learner were tuned by five-fold stratified cross-validation random search (200 iterations) on the training split. Search spaces were:

- **Random Forest (per view):** `n_estimators` ∈ {100, 200, 500}, `max_depth` ∈ {3, 5, 7, 10, None}, `min_samples_split` ∈ {2, 5, 10}, `min_samples_leaf` ∈ {1, 2, 4}, `max_features` ∈ {"sqrt", "log2"}.
- **Regularized Logistic Regression (meta-learner):** `C` ∈ logspace(-4, 2, 50), `penalty` ∈ {"l1", "l2"}, solver = "saga".
- **Multilayer Perceptron baseline:** hidden layers ∈ {(64,), (128,), (64, 32)}, `alpha` ∈ logspace(-4, 1, 20), `learning_rate_init` ∈ logspace(-4, -2, 10), early stopping with patience = 10.
- **XGBoost / LightGBM baselines:** learning rate ∈ {0.01, 0.05, 0.1}, max depth ∈ {3, 5, 7, 9}, subsample ∈ {0.6, 0.8, 1.0}.

Final reported metrics use refitted models on the full training fold with the best nested hyperparameters. Isotonic regression was used for probability calibration.

### S1.3 External validation cohort mapping
The independent external cohort (Xinxiang Medical University student sample, n = 24,292, CC BY 4.0; Zhao et al., 2024, *Nature Scientific Data*, doi:10.1038/s41597-024-03888-8) was mapped to the four psychological domains as follows:

| Internal view | Internal scale | External proxy | External scale |
|---|---|---|---|
| Anxiety | SAS-20 | Anxiety | GAD-7 |
| Neuroticism / Personality | EPQ-24 | Perceived stress | PSS-10 |
| Sleep / behavioural | — | Insomnia | ISI |
| Behavioural / cognitive | — | Mean reaction time | Task-based cognitive battery |

This is a **cross-instrument conceptual replication**, not a same-scale replication. The PHQ-9 ≥ 10 served as the external depression label. The same no-outcome-leakage soft-label pipeline was applied: a random-forest teacher trained on the four external views generated out-of-fold soft targets, and a regularized logistic-regression meta-learner was trained on those targets.

---

## S2. Supplementary Tables

### Table S1. LAA-SF20 item composition

| Order | Item code | Source scale | View |
|---|---|---|---|
| 1 | SAS14 | Self-Rating Anxiety Scale (SAS) | Anxiety |
| 2 | SAS19 | Self-Rating Anxiety Scale (SAS) | Anxiety |
| 3 | SAS9 | Self-Rating Anxiety Scale (SAS) | Anxiety |
| 4 | SAS8 | Self-Rating Anxiety Scale (SAS) | Anxiety |
| 5 | APNI9 | Attentional Preference for Negative Information (APNI) | Attentional bias |
| 6 | SAS5 | Self-Rating Anxiety Scale (SAS) | Anxiety |
| 7 | SAS3 | Self-Rating Anxiety Scale (SAS) | Anxiety |
| 8 | CDRISC20 | Connor-Davidson Resilience Scale (CD-RISC) | Resilience |
| 9 | CDRISC16 | Connor-Davidson Resilience Scale (CD-RISC) | Resilience |
| 10 | EPQ24 | Eysenck Personality Questionnaire (EPQ) | Neuroticism |
| 11 | EPQ17 | Eysenck Personality Questionnaire (EPQ) | Neuroticism |
| 12 | SAS13 | Self-Rating Anxiety Scale (SAS) | Anxiety |
| 13 | SAS15 | Self-Rating Anxiety Scale (SAS) | Anxiety |
| 14 | EPQ3 | Eysenck Personality Questionnaire (EPQ) | Neuroticism |
| 15 | CDRISC24 | Connor-Davidson Resilience Scale (CD-RISC) | Resilience |
| 16 | EPQ21 | Eysenck Personality Questionnaire (EPQ) | Neuroticism |
| 17 | SAS12 | Self-Rating Anxiety Scale (SAS) | Anxiety |
| 18 | SAS16 | Self-Rating Anxiety Scale (SAS) | Anxiety |
| 19 | CDRISC13 | Connor-Davidson Resilience Scale (CD-RISC) | Resilience |
| 20 | EPQ7 | Eysenck Personality Questionnaire (EPQ) | Neuroticism |

*Note.* Item wording follows the cited Chinese versions of the original scales and is not reproduced here for copyright reasons. The full instrument texts are available in the original scale publications cited in the main manuscript.

### Table S2. External validation performance (n = 24,292)

| Metric | Value |
|---|---|
| External cohort | Xinxiang Medical University student sample |
| Sample size | 24,292 |
| Depression label | PHQ-9 ≥ 10 |
| Prevalence | 5.42% (n = 1,316) |
| Soft-label ensemble AUC | 0.966 |
| Hard-label ensemble AUC | 0.956 |
| Soft vs. hard ΔAUC | +0.011 |
| Brier score (soft, calibrated) | 0.0284 |
| Brier score (hard) | 0.0301 |
| Double-subthreshold recovery | 1,993 students flagged below both PHQ-9 and GAD-7 cutoffs |

Single-view AUCs on the external cohort: GAD-7 (anxiety) = 0.918; PSS-10 (stress) = 0.929; ISI (insomnia) = 0.876; mean reaction time = 0.656.

### Table S3. Internal subgroup robustness

| Subgroup | Stratum | n | AUC (95% CI) | Double-subthreshold recovery (%) |
|---|---|---|---|---|
| Sex | Male | 570 | 0.952 (0.935–0.968) | 9.2 |
| Sex | Female | 928 | 0.932 (0.916–0.947) | 10.5 |
| Residence | Urban | 704 | 0.951 (0.936–0.966) | 7.1 |
| Residence | Rural | 794 | 0.931 (0.913–0.947) | 13.0 |
| Age | ≤18 | 537 | 0.941 (0.921–0.959) | 9.2 |
| Age | 19–20 | 883 | 0.943 (0.929–0.956) | 9.7 |
| Age | ≥21 | 78 | 0.918 (0.856–0.966) | 21.9 |
| Academic performance | High | 1,343 | 0.937 (0.924–0.949) | 9.8 |
| Academic performance | Low | 155 | 0.970 (0.946–0.988) | 12.7 |
| Ethnicity | Han | 1,181 | 0.941 (0.929–0.953) | 9.5 |
| Ethnicity | Other | 317 | 0.940 (0.915–0.962) | 12.0 |

---

## S3. Supplementary Figures

### Figure S1. External validation discrimination
ROC curves for the soft-label ensemble, hard-label ensemble, and single-view models on the Xinxiang Medical University cohort (n = 24,292).

*(See `analysis/figures/figE1_discrimination.png`.)*

### Figure S2. External validation calibration
Calibration curves comparing the soft-label and hard-label ensembles on the external cohort.

*(See `analysis/figures/figE2_calibration.png`.)*

### Figure S3. External validation decision-curve analysis
Net benefit of the soft-label ensemble versus treat-all, treat-none, and hard-label strategies across risk thresholds.

*(See `analysis/figures/figE3_dca.png`.)*

### Figure S4. External validation gray-zone recovery
Distribution of PHQ-9 scores among screen-negative students (PHQ-9 < 10 and GAD-7 < 5) stratified by ensemble risk decile, showing the elevated subthreshold risk of the flagged double-subthreshold subgroup.

*(See `analysis/figures/figE4_grayzone.png`.)*

---

## S4. Data and code availability statement

Analysis code and the LAA-SF20 item configuration are available at https://github.com/lg945/Label-Ambiguity-Aware. The raw psychological scale data are not publicly released because they contain sensitive student mental-health information collected under informed consent; aggregate results and derived model configurations are provided instead. External validation used the publicly available Xinxiang Medical University dataset (CC BY 4.0).
