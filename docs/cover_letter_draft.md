# Cover Letter — P1 (CMPB)

> 投稿时填写方括号项：日期、通讯作者姓名/单位/邮箱、稿件编号（投稿后补）。
> 说明：本函为**单/双盲可切换**——若选双盲，盲稿不含身份信息、作者信息只在独立 Title Page；本函与 Title Page 对审稿人隐藏。

---

**[Date]**

Editor-in-Chief
*Computer Methods and Programs in Biomedicine*

Dear Editor,

We would like to submit our original research manuscript entitled "A Label-Ambiguity-Aware Explainable Multi-View Ensemble Learning Framework for Subthreshold Depression Risk Stratification in College Students" for consideration for publication in *Computer Methods and Programs in Biomedicine*.

Subthreshold depressive symptoms are common among college students and represent an important mental health concern, yet conventional screening based on a single cutoff score may overlook students with clinically relevant but borderline symptom profiles. In this study, we propose a label-ambiguity-aware explainable multi-view ensemble framework that reformulates subthreshold depression screening as an uncertain-supervision problem rather than a strict binary classification task.

The main contribution of this work is not the introduction of a new individual machine learning algorithm, but the integration of several methodological components into a coherent framework designed for psychological screening. Specifically, we derive a no-outcome-leakage soft label from cross-view agreement to represent the uncertainty inherent in cutoff-based labels, construct multi-view psychological representations from complementary domains (resilience, attentional bias, personality, and anxiety), and integrate these views through a calibrated stacking ensemble. The framework further incorporates disagreement-based routing and SHAP-based interpretation to support transparent, clinically actionable use. A key practical output is a 20-item deployable short form—the Label-Ambiguity-Aware Short Form (LAA-SF20)—distilled by nested cross-validation, together with decision-curve analysis quantifying its net clinical benefit.

Our results show that the proposed framework achieves strong discriminative performance (AUC 0.941, 95% CI 0.931–0.951) while recovering a subgroup of 84 students who fall below both the depression (SDS 53) and anxiety (SAS 50) cutoffs yet rank in the top 10% of ensemble risk—a high-burden, actionable group that no cutoff rule can identify. Beyond discrimination, the framework delivers well-calibrated risk probabilities (Brier 0.0919) and interpretable, view-level associations between psychological domains and predictions, supporting its potential as an auxiliary tool for campus mental-health risk identification.

We have also completed a preliminary external validation on an independent, openly licensed cohort (the Xinxiang Medical University student cohort, n = 24,292; CC BY 4.0), approximately 16× the size of the present sample. Using the same no-leakage framework with a four-view set (GAD-7, PSS-10, ISI, response time) and a PHQ-9 ≥ 10 label, out-of-fold discrimination remained high (AUC 0.966) and the double-subthreshold procedure flagged 1,993 students below both PHQ-9 and GAD-7 cutoffs whose subthreshold risk clearly exceeded the remaining screen-negatives—reproducing the core finding. A full same-instrument replication is underway; we have acquired the data and are conducting the harmonized analysis, and we are prepared to expand this validation in revision should reviewers request it.

We believe this manuscript aligns well with the aims and scope of *Computer Methods and Programs in Biomedicine*, particularly its interest in innovative computational methods, machine learning, and clinically relevant biomedical applications. Compared with studies that focus mainly on prediction accuracy, our work addresses the methodological challenge of ambiguous labels in real-world psychological screening and provides an interpretable framework bridging computational modeling and mental-health assessment. Given the sample size (N = 1,498) and low-dimensional tabular inputs, we deliberately use interpretable classical learners (random forests with regularized logistic-regression stacking) rather than deep learning; a multilayer-perceptron baseline attained the lowest AUC of all compared models, confirming that depth offers no advantage at this scale.

We acknowledge the limitation that this study is based on a cross-sectional cohort and that further prospective validation will be important to establish generalizability and clinical translation. Establishing and evaluating the ambiguity-aware stratification framework is the present work's focus, providing a foundation for such follow-up.

The study was approved by the Medical Ethics Committee of Tianjin Anding Hospital (approval No. (2022) Ethics Review Section (2022-02), 10 February 2022) and conducted in accordance with the Declaration of Helsinki; written informed consent was obtained from all participants. This manuscript is original, has not been published, and is not under consideration elsewhere. All authors have approved the manuscript and agree with its submission. A domestic large language model assisted with language polishing only; all analyses, computations, results, and conclusions were produced by the authors from the original dataset. In accordance with the journal's double-blind option, all identifying information is withheld from the manuscript and provided only in the separate Title Page. The authors declare no conflicts of interest.

We suggest the following reviewers, whose work aligns with the manuscript's methods or application and who we believe can give a fair, constructive assessment:

1. *Md. Monirul Islam* — Begum Rokeya University, Bangladesh. Human-in-the-loop machine learning for depression risk screening (2025). Aligns with our model-disagreement→human-review triage flag.
2. *Ashly Jo* — Indian Institute of Information Technology Kottayam, India. Predicting depression risk in university students using ML (2026). Exact target population.
3. *Abid Malik* — Health Services Academy, Islamabad, Pakistan. Explainable ML models as a screening tool for anxiety (2026). Matches our anxiety-dominant, explainable screener framing.
4. *Mowafa Househ* — King Saud bin Abdulaziz University for Health Sciences, Saudi Arabia. ML models to detect anxiety and depression (*CMPB*, 2022). In-journal author; method-aligned.
5. *Ao Li* — ML-derived questionnaire for screening (BASH-GN, 2022). Directly parallels our LAA-SF20 short-form contribution.
6. *Zilu Liang* — Kyoto University of Advanced Science, Japan. Decision-threshold optimization in ML for mental-health screening (2026). Aligns with our cutoff/label-ambiguity theme.

(We would prefer to avoid reviewers whose recent work is exclusively deep-learning architectures, as they may under-weight the clinical-utility and interpretability contributions central to this paper.)

Thank you for your consideration of our manuscript. We appreciate the opportunity to have our work evaluated by the editorial team and reviewers.

Sincerely,

[Corresponding Author Name]
[Affiliation]
[Email]

On behalf of all authors
