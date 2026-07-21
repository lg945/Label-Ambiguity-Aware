# Cover Letter — P1 (CMPB)

> 投稿时填写方括号项：日期、通讯作者姓名/单位/邮箱、稿件编号（投稿后补）。
> 本稿为**双盲投稿**：本函与标题页（Title Page）对审稿人隐藏；盲稿（Blinded Manuscript）须删除全部身份信息（医院名、城市、伦理批号、作者名、"our 2022 cohort"等自我指称）。

---

**[Date]**

Editor-in-Chief
*Computer Methods and Programs in Biomedicine*

Dear Editor,

Please find enclosed our manuscript entitled **"A Label-Ambiguity-Aware Explainable Multi-View Ensemble Learning Framework for Subthreshold Depression Risk Stratification in College Students"** for consideration as an original article in *Computer Methods and Programs in Biomedicine*.

**What the study contributes.**
Campus depression screening almost universally applies a single cutoff on the Self-Rating Depression Scale (SDS ≥ 53), which discards the graded risk carried by students just below the line. We formulate subthreshold depression screening as an ambiguity-aware risk-stratification problem and propose a label-ambiguity-aware multi-view ensemble that (i) derives a zero-leakage soft label from cross-view agreement, (ii) yields calibrated, interpretable risk probabilities, and (iii) recovers a *double-subthreshold* subgroup—84 students below both the SDS (53) and SAS (50) cutoffs yet in the top 10% of ensemble risk—whom no cutoff rule can see. We regard this clinical recovery, together with calibration, a 20-item deployable short form (LAA-SF20), and SHAP/decision-curve interpretability, as the study's central contribution; the modest AUC gain over baselines (soft- vs hard-label stacking Δ = 0.0059, 95% CI 0.0003–0.0115, DeLong p = 0.040; overall AUC 0.941, 95% CI 0.931–0.951) is reported as supporting, not headline, evidence.

**External validation status — already started, not feared.**
We wish to be transparent that this manuscript builds directly on our 2022 cohort study [3] rather than analysing a single cohort in isolation. We have **already completed a preliminary external validation** on an independent, openly licensed cohort—the Xinxiang Medical University student cohort (n = 24,292; CC BY 4.0), roughly 16× the present sample size [47]. Using the same no-outcome-leakage framework with a four-view set (GAD-7, PSS-10, ISI, mean response time) and the PHQ-9 ≥ 10 label, out-of-fold discrimination remained high (AUC 0.966) and the double-subthreshold procedure flagged 1,993 students below both PHQ-9 and GAD-7 cutoffs whose subthreshold risk sat markedly above the remaining screen-negatives—reproducing the core subthreshold-recovery finding (detailed in Section 4.1). We are not reticent about external validation; a full same-instrument, large-scale replication is already underway—we have acquired the necessary data and are actively conducting the harmonized analysis. Should the reviewers request it, we are fully prepared to expand this validation into the main text or full supplementary material during revision. The accompanying external-validation diagnostics (discrimination, calibration, decision-curve, and gray-zone scatter) are prepared and can be supplied on request.

**Methodological note for reviewers.**
Given the sample size (N = 1,498) and low-dimensional tabular psychometric inputs, we deliberately use interpretable classical learners (random forests + regularized logistic-regression stacking) rather than deep learning; we also include a multilayer-perceptron baseline that attains the lowest AUC of all compared models, confirming that deep learning offers no advantage at this scale and regime. The framework's value is in how established components are assembled and directed at the reformulated objective (a cross-view-agreement soft label and a subthreshold-recovery term), following established prescriptions for nested cross-validation [24] and transparent, multi-dimensional modelling [25,26].

**Fit with the journal.**
The work sits squarely at the intersection of machine learning and biomedical decision support that the journal serves: a deployable, interpretable screening tool whose clinical utility is quantified by decision-curve analysis and whose risk stratification is grounded in established psychological instruments. We believe it will interest the journal's readership of clinically oriented methodologists.

**Ethics, originality, and double-blind compliance.**
The study was approved by the Medical Ethics Committee of Tianjin Anding Hospital (approval No. (2022) Ethics Review Section (2022-02), dated 10 February 2022) and conducted per the Declaration of Helsinki; written informed consent was obtained from all participants. The manuscript is original, not under consideration elsewhere, and complies with the journal's double-blind policy: all identifying information is withheld from the blinded manuscript and provided only in the separate Title Page. A domestic large language model assisted with language polishing only; all analyses, computations, results, and conclusions were produced by the authors from the original dataset.

**Suggested reviewers.**
We suggest the following researchers, whose work aligns with the manuscript's methods or application and who we believe can give a fair, constructive assessment:

1. *Md. Monirul Islam* — Begum Rokeya University, Bangladesh. Human-in-the-loop machine learning for depression risk screening (2025). Aligns with our model-disagreement→human-review triage flag; questionnaire-based, no diagnostic-interview demands.
2. *Ashly Jo* — Indian Institute of Information Technology Kottayam, India. Predicting depression risk in university students using ML (2026). Exact target population; applied ML-screening perspective.
3. *Abid Malik* — Health Services Academy, Islamabad, Pakistan. Explainable ML models as a screening tool for anxiety (2026). Matches our anxiety-dominant, explainable screener framing.
4. *Mowafa Househ* — King Saud bin Abdulaziz University for Health Sciences, Saudi Arabia. Machine-learning models to detect anxiety and depression (CMPB, 2022). In-journal author; knows the applied bar; method-aligned.
5. *Ao Li* — ML-derived questionnaire for screening (BASH-GN, 2022). Directly parallels our LAA-SF20 short-form contribution.
6. *Zilu Liang* — Kyoto University of Advanced Science, Japan. Decision-threshold optimization in ML models for mental-health screening (2026). Aligns with our cutoff/label-ambiguity theme.

(We would prefer to avoid reviewers whose recent work is exclusively deep-learning architectures, as they may under-weight the clinical-utility and interpretability contributions that are central to this paper; we also ask that reviewers with a direct prior collaboration with the authors be excluded.)

We thank you for your consideration and look forward to your decision.

Sincerely,
[Corresponding author name]
[Affiliation]
[Email]
