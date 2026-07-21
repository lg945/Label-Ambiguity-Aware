# A Label-Ambiguity-Aware Explainable Multi-View Ensemble Learning Framework for Subthreshold Depression Risk Stratification in College Students

## Abstract

**Background and Objectives:** The Self-Rating Depression Scale (SDS) is a validated depression screener, yet its single cutoff collapses a continuum into a binary decision, and self-report labels are inherently ambiguous, causing students scoring just below the cutoff yet exhibiting elevated, multi-domain risk to be missed by screening. We aimed to develop a label-ambiguity-aware multi-view ensemble that flags subthreshold risk that cutoff screening overlooks and yields a deployable, reliable short form.

**Methods:** Using a Chinese college-student cohort (N = 1,498), we represented four psychological constructs as separate views—the Connor–Davidson Resilience Scale (CDRISC), the Attention to Positive and Negative Information Scale (APNI), the Eysenck Personality Questionnaire (EPQ), and the Zung Self-Rating Anxiety Scale (SAS)—while excluding the SDS from features to prevent circularity. A label-ambiguity-aware soft label was derived from cross-view agreement via self-distillation, with no information leakage from the SDS-derived outcome label. A stacking ensemble with isotonic calibration produced a continuous risk probability. We then flagged subthreshold cases (top 10% risk below both cutoffs), distilled a 20-item short form (the Label-Ambiguity-Aware Short Form, LAA-SF20) by nested cross-validation forward selection, triaged ambiguous cases using a base-learner disagreement flag, and evaluated clinical utility with decision-curve analysis (DCA) and SHapley Additive exPlanations (SHAP).

**Results:** The framework flagged 84 double-subthreshold students—a high-risk, actionable subgroup that uniform screening misses. The framework also delivered well-calibrated risk probabilities (Brier 0.0919) and a 20-item short form (LAA-SF20) preserving near-full discrimination (nested-CV AUC 0.932 vs 0.927 for all 91 items), enabling low-burden campus screening. Decision-curve analysis showed net clinical benefit over treat-all and treat-none strategies, and SHAP attributed the largest contribution to the anxiety view. Overall discrimination (AUC 0.941 ± 0.001 across 10 seeds) was competitive, with sensitivity 0.92 and specificity 0.82 at the Youden point; although the gain over the hard-label baseline was modest (DeLong p = 0.040), it provides supporting evidence for the framework's discrimination.

**Conclusions:** The framework flags subthreshold depression risk missed by cutoff-based screening and delivers a calibrated, 20-item, ambiguity-aware screener whose view-level SHAP attributions map risk onto established psychological constructs, suitable for potential campus-based deployment.

## Graphical Abstract

**[Graphical Abstract: A flow diagram of the label-ambiguity-aware multi-view ensemble for subthreshold depression screening.][fig_ga]**

## 1. Introduction

Depression is a leading cause of disability among young people, and early identification in college populations has become a public health priority [1]. In China, large-scale campus screening programs commonly use the SDS and apply a single cutoff to identify students above the screening threshold, while those below the cutoff are typically classified as low risk. This binary rule is simple to deploy but leaves a clinically important blind spot. A substantial group of students scores just below the cutoff while already showing elevated vulnerability across multiple psychological domains, including lower resilience, negative attentional bias, higher neuroticism, and co-occurring anxiety, which may increase their future risk of major depression [2]. These students are neither clearly healthy nor clinically depressed; they occupy a gray zone that conventional cutoff-based screening cannot detect. From a computational perspective, this gray-zone population represents a challenging setting in which binary labels may fail to capture heterogeneous and uncertain risk states.

The challenge lies not only in the cutoff threshold but also in the reliability of the labels themselves. Self-reported depressive symptom labels are inherently noisy: no independent gold standard confirms the "true" state [3], and a single questionnaire score compresses a continuous, heterogeneous psychological construct into a binary outcome. This issue is analogous to, but distinct from, label noise in machine learning, where imperfect supervision can degrade model reliability. Therefore, the central challenge is not merely improving classification algorithms, but learning meaningful representations under ambiguous supervision. Unlike conventional label noise, label ambiguity in mental-health screening reflects genuine uncertainty near clinical boundaries rather than annotation errors.

Machine-learning screening for depression and anxiety in student and young-adult populations has expanded rapidly, motivated by the global burden of depression among 10–24-year-olds and the need for early risk modelling [8], with hybrid ensemble models increasingly applied to student depression detection [4]. Early single-instrument work reports AUCs around 0.87 [5], while multi-view learning now fuses heterogeneous psychological signals [6,7]. Studies predict symptoms from electronic-health-record features in international university students [9,10] and in national surveys such as NHANES [11] and the Korea Community Health Survey [12]; related work models anxiety alongside depression from electronic health records [13] and detects it with wearable or haptic signals [14]. A parallel line targets behavioural and physiological modalities—multimodal features [15], micro-expression [16], and acoustic signals [10]—and social-media text via multi-dimensional [17] or global–local vision [18] fusion.

Two cross-cutting themes run through these lines. First, interpretability and trust have become central: tree ensembles paired with SHAP attribute depression risk [19], interpretable ML characterises psychosis biomarkers [20], and stacking combined with SHAP yields accurate, interpretable prediction in non-psychiatric domains [21]. Second, heterogeneous fusion of multiple features or sources is well established—in depression-tendency recognition [22] and, by analogy, in fraud detection [23].

However, most existing studies still treat questionnaire-derived labels as reliable ground truth, overlooking uncertainty inherent in the labeling process and limiting their ability to identify individuals in clinically ambiguous states.

Across these lines, three limitations persist. When multiple assessment views are available—whether several scales, behavioural signals, or other modalities—they are typically flattened into one feature block rather than treated as distinct psychological views, so the construct-level structure of risk is lost. Models train on hard 0/1 labels that ignore annotation ambiguity and stop at the case/non-case decision without flagging the subthreshold gray zone or offering a deployable short form. Even where models are interpretable, the explanation rarely maps risk onto established psychological constructs. Our framework is built to close precisely these gaps.

Existing depression AI screening assumes reliable binary labels. Yet screening instruments generate uncertain supervision near clinical thresholds, and the students who matter most for prevention—those in the subthreshold gray zone—are precisely the ones a hard cutoff cannot see. We therefore formulate subthreshold depression screening as an ambiguity-aware risk-stratification problem: rather than forcing a brittle case/non-case decision, the task is to recover calibrated, graded risk and surface the high-risk subthreshold group. Building on our 2022 cross-sectional study of Chinese college students' mental health [3], the present work extends that single-outcome, classical-statistics analysis in three ways: it adds SAS—collected in the original survey but not analysed in [3]—as a view, reframes screening as a multi-view learning problem, and introduces a label-ambiguity-aware training strategy. The framework's novelty lies not in any single component—random forests, stacking, and calibration are established—but in how they are assembled and directed toward this reformulated objective: a cross-view-agreement soft label and a subthreshold-recovery term. In doing so we follow two established methodological prescriptions: nested cross-validation for uncertainty reporting [24] and transparent, multi-dimensional modelling [25,26]. Its specific contributions are:

- We formulate subthreshold depression screening as an ambiguity-aware risk-stratification problem, replacing brittle binary supervision with a calibrated, graded risk objective that explicitly targets the subthreshold gray zone.
- A label-ambiguity-aware multi-view ensemble that learns from uncertain supervision—a no-outcome-leakage soft label from cross-view agreement—rather than relying on binary labels alone, and yields calibrated, trustworthy risk probabilities instead of brittle binary decisions.
- A subthreshold-recovery procedure that flags 84 double-subthreshold students—below both cutoffs yet in the top decile of ensemble risk.
- A deployable 20-item short form (LAA-SF20) with a base-learner disagreement router; decision-curve analysis [39] confirms its clinical net benefit.
- View-level SHAP interpretability that maps risk onto established psychological constructs and explains why multi-view integration, not a single anxiety scale, is required to flag the subthreshold group.

The remainder of this paper describes the data and methods (Section 2), results (Section 3), discussion and limitations (Section 4), and conclusions (Section 5).

## 2. Materials and Methods

### 2.1 Data source and ethical provenance

This study analyses a cross-sectional survey of Chinese university students collected during the mid-stage of the COVID-19 pandemic, drawn from the same sampling frame as our earlier cross-sectional study of depression [3]. The dataset comprises N = 1,498 complete records with no missing values across 91 psychological items taken from four established self-report instruments—CDRISC (25 items) [27], APNI (22 items) [3], the EPQ neuroticism-related subscale (24 items) [28], and SAS (20 items) [29]—plus SDS (20 items) [30] as the outcome reference. We note that the present sample is a related, superset cohort of [3] rather than an identical re-enumeration. Ethical approval and informed consent were granted by the Ethics Committee of Tianjin Anding Hospital (approval No. (2022) Ethics Review Section (2022-02)); details are provided in the Ethical statement at the end of this article. Following standard clinical practice in Chinese campus screening, a participant was assigned the depressive label when the SDS standard score reached the established Chinese clinical cutoff of 53 or above [3,48]. To prevent circularity, the 20 SDS items were excluded from all predictors; every model therefore learns only from the four non-outcome scales. This observational cohort study is reported in accordance with the STROBE (Strengthening the Reporting of Observational Studies in Epidemiology) guidelines; the participant flow is summarised in Fig. 4.

### 2.2 Construction of multi-view representations

Following the multi-view learning literature [7], we treat each of the four non-outcome scales as an independent *view*. Each view encodes a psychologically distinct construct—resilience, attentional bias, personality (neuroticism), and anxiety—and the views collectively carry complementary information that a single instrument cannot [7]. Rather than concatenating all items into one flat feature vector, we keep the views separate until the integration stage, so that view-specific models can first capture each construct on its own terms. This design directly addresses the blind spot of single-instrument screening: a model built on one view alone is vulnerable to construct-specific gaps, whereas multi-view integration exploits the consensus and complementary principles that make the views informative together [7].

We verify this complementarity directly in the data: Fig. 1 plots the pairwise correlations among the four scale totals.

**[Figure 1: Inter-view correlations of the four scale totals.]**
### 2.3 Label-ambiguity-aware soft labels via cross-view consistency

#### 2.3.1 Problem formulation: from binary classification to ambiguity-aware risk stratification

The hard 0/1 label induced by the SDS cutoff is a discontinuous, noisy supervision signal: it ignores the graded, partly ambiguous nature of self-reported mental health [3] and discards students who sit in the subthreshold gray zone [2]. Formally, this is a label-uncertainty problem: the observed cutoff label is an imperfect proxy for an underlying latent depressive state, and the uncertainty is heteroscedastic—largest near the cutoff and smaller at the extremes. Rather than estimating an explicit noise-transition matrix, which would require assumptions about the unobserved true label that we cannot verify with a single self-report assessment, we derive a continuous *soft label* for each student from a cross-view teacher model. The teacher acts as a self-distillation denoiser: it averages out view-specific noise and produces a sample-specific target that is closer to the conditional expectation of the latent status than the hard cutoff is. Concretely, a random forest is trained on all four predictor views jointly; its out-of-fold predicted probability serves as the soft target. Because the teacher sees all four views, the soft target encodes cross-view consensus rather than the hard 0/1 cutoff; because it is produced out-of-fold, it is a self-distillation signal [31,32] that is richer than the original hard label and differs from global label smoothing [33,34], which injects a fixed uniform prior and ignores view agreement. Critically, the soft label is constructed using only the four predictor views and never the SDS view, so no information from the depression outcome leaks into the target. The final meta-learner is supervised by these soft labels, encouraging it to place appropriate uncertainty near the decision boundary instead of forcing a brittle binary. An ablation confirms the value of this target choice: training on the soft label (AUC 0.941) outperforms the simpler alternative of feeding the teacher probability in merely as an additional feature under a hard label (AUC 0.935); see Supplementary Table A.4.

#### 2.3.2 Cross-view soft-label construction

Formally, let $y_i \in \{0,1\}$ be the SDS-cutoff label for student i, and let $\hat p_i$ be the cross-view teacher's out-of-fold prediction for that student (i is held out of the fold that produces $\hat p_i$, so the target is a genuine self-distillation signal with no leakage from i itself). The soft label is then defined as

$$
\hat{y}_i = \hat{p}_i \quad (1)
$$

**Proposition 1 (cross-view consensus reduces supervision noise).** Let $y^*_i$ denote the student's true (latent) depression status, $y_{hard,i}=1\{SDS_i\geq 53\}$ the binary cutoff label, and $y_{soft,i}=\hat p_i=f_{RF}(z_{i1},\ldots,z_{i4})$ the cross-view teacher's posterior estimate. If each predictor view carries incremental information about the true status—formally $I(z_v;\,y^*\mid z_{-v})>0$ for every view $v$—then pooling the four views cannot increase the expected squared error, and in the boundary region the continuous soft label is a less noisy proxy for $y^*$ than the step-function hard label:

$$
E[(y_{\mathrm{soft},i} - y^*_i)^2] \leq E[(y_{\mathrm{hard},i} - y^*_i)^2] \quad (2)
$$

The hard label is a single noisy realization of $y^*$ passed through a discontinuous threshold; it discards all graded risk information on either side of 53. The soft label, by contrast, is the conditional expectation of $y^*$ given the four views, so it averages out view-specific noise and preserves the continuous risk gradient that the cutoff flattens. Near the boundary (SDS 48–55), the soft label varies smoothly and therefore separates the gray-zone risk that $y_{hard}$ collapses to a single value (Fig. 2a). Figure 2b shows the resulting label distribution: the hard label is two point masses at 0 and 1, whereas the soft label is a continuous distribution that retains the boundary information.

This follows from the same variance-of-expectation argument used in self-distillation: conditional on the views, $E[(y_i - \hat p_i)^2] = \hat p_i(1 - \hat p_i)$ is the irreducible variance of a single hard realization, while $E[(\hat p_i - \hat p_i)^2] = 0$, so the soft target removes the 0/1 quantization noise.

This differs fundamentally from global label smoothing, where the target is replaced by

$$
\tilde{y}_i = (1 - \varepsilon) y_i + \frac{\varepsilon}{2} \quad (3)
$$

for a fixed ε, pulling every sample toward 0.5 regardless of view agreement. In contrast, our soft label is sample-specific: it tends toward 0 or 1 when the four views concur and only toward 0.5 when they diverge, so it preserves the graded, view-dependent ambiguity rather than flattening it. The four predictor views are deliberately reused both as teacher inputs and as meta-learner features; this is inherent to multi-view learning, and their sample-level independence is preserved by the out-of-fold construction.

**[Figure 2: Theoretical validation of the soft label. (a) SDS vs. soft label; (b) hard vs. soft distribution.]**

### 2.4 Ensemble integration and probability calibration

Each view-specific base learner was a random forest trained independently on its respective view. Their out-of-fold predictions were combined by *stacked generalization* [35]—a two-level scheme that trains a meta-learner on the base learners' out-of-fold predictions, and which can be seen as a more sophisticated alternative to winner-takes-all voting [35]. The meta-learner was regularized logistic regression. Random forest and logistic regression also provide the two base predictions used to approximate model disagreement (Section 2.5). Because modern learners are frequently miscalibrated [36], we applied isotonic regression as post-processing calibration [37] and assessed calibration with reliability diagrams (Fig. 6b) and the Brier score, so that the reported probabilities are calibrated rather than merely rank-ordered. Throughout, all out-of-fold predictions were used to avoid leakage, and model selection was performed under repeated stratified cross-validation.

*Model-family choice.* We use classical, interpretable learners—random forests for the view-specific base models and regularized logistic regression as the meta-learner—rather than deep learning. This is deliberate. With N = 1,498 the cohort is too small to train and validate deep networks without overfitting, and on low-dimensional tabular psychometric data shallow tree ensembles and generalized linear models consistently outperform multilayer perceptrons [40]. The clinical deployment context also demands transparency: tree ensembles admit SHAP attributions and the meta-learner yields calibrated probabilities, both important for clinician trust and the human-in-the-loop router, whereas deep learning would add parameters and opacity without a performance rationale at this scale. Empirically, our own benchmark (Section 3.2) includes a multilayer perceptron that attained the lowest AUC (0.916) of all compared models, confirming that deep learning offers no advantage here.

### 2.5 Subthreshold recovery, deployable short form, and model-disagreement routing

Three downstream procedures extend the calibrated ensemble toward practical campus screening.

*Subthreshold recovery.* Among students who are negative on both the SDS (53) [3,48] and SAS (50) [3,29] clinical cutoffs, we flag those in the top decile of ensemble risk as a *double-subthreshold* subgroup. They are elevated across multiple psychological domains [2] yet invisible to both cutoff rules. Stratifying a screened population by predicted risk and prioritising the highest-risk tier for intensified assessment is an established convention in risk-based screening [9]; we adopt the top decile (the 90th percentile of ensemble risk) as this high-risk tier. In our setting it also serves as a pragmatic triage-capacity threshold rather than a data-derived optimum—it approximates the enhanced-follow-up load a campus counselling service can realistically absorb.

*Deployable short form (LAA-SF20).* Guided by the computerized adaptive testing principle of controlling measurement precision while reducing respondent burden [41], we distill a parsimonious item set via nested cross-validation forward stepwise selection that best preserves the ensemble's risk ranking, targeting roughly 20 items (LAA-SF20). The nested-CV selection protocol is given in Supplementary Material S2; the final 20 items are then fixed on the full data, and their cross-fold selection stability is reported.

*Model-disagreement routing.* Because we do not have repeated measures, we approximate an ambiguity flag by the disagreement between two complementary base predictions—out-of-fold random forest versus logistic regression [42,43]. High-disagreement students are routed to human review (human-in-the-loop), while low-disagreement cases receive automated screening. This shields the automated step from overconfidence on internally inconsistent inputs; it is an ambiguity flag rather than a calibrated predictive variance estimate.

Fig. 3 summarises the complete pipeline, from the four views through soft-label training and stacked calibration to the three downstream branches.

**[Figure 3: Pipeline of the label-ambiguity-aware multi-view ensemble.]**

## 3. Results

### 3.1 Cohort and label characteristics
Of the 1,498 students, 588 (39.3%) met the SDS standard-score cutoff of 53 or above and were classified as SDS screen-positive; the remaining 910 were SDS-negative, in line with the complete-case design of the source survey.

**[Figure 4: Cohort flow from complete records to the double-subthreshold recovery group.]**

### 3.2 Main performance and ablation
Table 1 reports discriminative performance under five-fold stratified cross-validation (seed = 42); the subthreshold-recovery benefit is discussed in Section 3.3. The proposed soft-label ensemble achieved an AUC of 0.941 (95% confidence interval [CI] 0.931–0.951); receiver operating characteristic (ROC) curves appear in Fig. 6a. A direct ablation of the soft-label target—keeping the same multi-view stacking architecture but training on the hard SDS cutoff label—reached AUC 0.935 (Δ = 0.0059, 95% CI 0.0003–0.0115, DeLong p = 0.040 [44]), so the AUC gain from soft supervision is modest. The gain is more visible in the gray-zone behaviour: the hard-label stacking recovers only 55 of the 84 double-subthreshold students (65%), and the variant that adds the teacher probability as a feature ("Hard + teacher") recovers only 59 (70%), whereas the soft-label stacking recovers all 84. In other words, the soft target is not merely a convenient way to feed the teacher information into the stacking; it is the mechanism that directs the model toward the graded boundary risk. After isotonic calibration the soft-label model also attains a lower Brier score than the hard-label stacking (0.0919 vs. 0.0952; Section 3.5), so the soft label improves probability fidelity rather than only rank discrimination. To confirm this result is not an artifact of a single random seed, we repeated the full pipeline across 10 seeds (42, 0–8); the soft-label ensemble AUC was 0.941 ± 0.001 (mean ± SD; range 0.9396–0.9418), confirming stability across random seeds.

To locate the source of the gain, we compared single-view models. The anxiety view (SAS) alone reached AUC 0.922, already close to the full multi-view model, whereas resilience (CDRISC, 0.763), attentional bias (APNI, 0.806), and personality (EPQ, 0.814) contributed far less individually. Multi-view integration therefore lifts performance mainly by combining the anxiety signal with weaker complementary views, not by a large jump over SAS alone; the view-combination breakdown is shown in Fig. 5. Panel (d) confirms that removing SAS from the all-four ensemble collapses discrimination, whereas removing any other view leaves performance essentially unchanged.

**[Figure 5: View-combination analysis: AUC, recovery, SAS+non-anxiety views, leave-one-out drop (a–d).]**

**Table 1.** Discriminative performance (five-fold stratified cross-validation, seed = 42).

| Model | AUC |
|---|---|
| Flat baseline — Logistic regression (all 91 items) | 0.927 |
| Flat baseline — Random forest (all 91 items) | 0.932 |
| Flat baseline — SVM, RBF kernel (all 91 items) | 0.932 |
| Flat baseline — Multi-layer perceptron (all 91 items) | 0.916 |
| Flat baseline — XGBoost (all 91 items) | 0.928 |
| Flat baseline — LightGBM (all 91 items) | 0.926 |
| Single view — CDRISC (resilience) | 0.763 |
| Single view — APNI (attentional bias) | 0.806 |
| Single view — EPQ (neuroticism) | 0.814 |
| Single view — SAS (anxiety) | 0.922 |
| Stacking + hard labels (baseline) | 0.935 |
| Stacking + soft labels (proposed) | 0.941 (0.931–0.951) |

**[Figure 6: Model utility: ROC, calibration, and decision curve (a–c).]**

### 3.3 Subthreshold recovery
Applying the calibrated ensemble to students who are negative on both the SDS (53) and SAS (50) cutoffs, the top-decile risk group (n = 84) formed a *double-subthreshold* subgroup: mean SDS standard score 47.0 (below 53) and mean SAS standard score 44.6 (below 50), yet their ensemble risk ranked in the highest 10% of that population. They are invisible to both cutoff rules but carry multi-domain elevation. This would not be possible with a single anxiety scale: all 84 fall below the standard SAS clinical cutoff, and a SAS-only model applied at the same top-decile operating point flags only 47 of them (56%); the remaining 37 are identified through the multi-view consensus across resilience, attentional bias, and neuroticism. Even a naive percentile rule on the raw SAS total—flagging the top 10% of SAS scores among the double-negative students—flags only 44 of the 84 (52%), close to the SAS-only model's 47; thus neither a single-scale model nor a raw-score threshold captures the full subgroup, and multi-view integration is what enables identification of all 84. Decomposing that consensus, we assessed how much of the canonical 84-student double-subthreshold set—defined by the soft-label ensemble's top-decile risk (Section 3.2)—is independently re-flagged by each hard-label view combination at its own top-decile operating point (Fig. 5c). This is a hard-label recovery check rather than the soft-label stacking result, which by construction recovers all 84. The anxiety-only model recovers 47/84 (56%); adding the resilience view raises recovery to 60/84 (71%), the largest single increment, whereas adding neuroticism (SAS+EPQ) recovers 50/84 (60%) and adding attentional bias (SAS+APNI) recovers 58/84 (69%). A standalone hard-label random forest on all four views—distinct from the hard-label stacking baseline in Section 3.2—recovers 56/84 (67%), below SAS+CDRISC and comparable to the other pairs, confirming that the resilience signal most consistently reconstructs the subgroup and that the soft-label ensemble is required to reach all 84.

A sensitivity analysis across the 5-20% range confirms that the flagged subgroup stays markedly elevated relative to the other screen-negative students (mean SDS standard score 46-47 versus about 41) and that a single anxiety scale fails to recover it fully at any threshold, so these double-subthreshold conclusions do not hinge on the specific 10% value.

**[Figure 7: SDS vs. SAS scatter with double-subthreshold flagging (a) and disagreement tertiles (b).]**

### 3.4 Deployable short form (LAA-SF20)
Nested cross-validation forward stepwise selection distilled a 20-item short form (LAA-SF20). Evaluated using nested cross-validation, LAA-SF20 achieved an AUC of 0.932, compared with 0.927 for the full 91-item set under the same protocol—a negligible difference and, if anything, marginally higher—confirming the short form is essentially as discriminative as the complete battery while cutting the item count by 78%. Note that the 0.941 AUC reported in Table 1 and Section 3.2 is the proposed model's estimate under standard five-fold cross-validation (seed 42); the 0.927 and 0.932 figures above are nested-cross-validation estimates produced for an apples-to-apples short-form comparison, and the two evaluation protocols are not directly interchangeable. The short form spans all four views: 10 SAS (anxiety) items, 5 EPQ (neuroticism) items, 4 CDRISC (resilience) items, and 1 APNI (attentional bias) item. Cross-fold stability is high: 10 of the 20 items were selected in all five outer folds and 11 in at least four. The single item chosen only on the full data (EPQ7, selected in 0 of 5 outer folds) illustrates the residual selection optimism that nested cross-validation is designed to expose. The short form is therefore an anxiety-dominant yet genuinely multi-view screener (selection frequency across the five outer folds: Fig. 8c, presented in Section 3.6), a point we return to in the Discussion.

### 3.5 Probability calibration
After isotonic calibration [37], the soft-label model's Brier score was 0.0919, lower (better) than the hard-label model's 0.0952. Reliability diagrams (Fig. 6b) showed both models reasonably calibrated, with the soft-label model tracking the diagonal more closely at mid-to-high probabilities. Because the output is a calibrated probability rather than only a ranking, it can be thresholded directly in a campus workflow.

### 3.6 Interpretability via SHapley Additive exPlanations (SHAP)
View-level SHAP attributions (mean |SHAP|) [38] ranked the anxiety view highest (0.377), followed by resilience (0.178), attentional bias (0.167), and personality (0.154). At item level, the strongest contributors were SAS items (SAS19, SAS15, SAS14, SAS5) and EPQ24 (neuroticism). The same SHAP pattern explains *why* the multi-view design is needed: it is the residual SHAP mass on the non-anxiety views that identifies the 84 double-subthreshold students who fall below the SAS cutoff, rather than the anxiety view alone (Section 3.3). Interpretability thus does more than audit the model—it surfaces the structure by which the gray zone is identified, and this structure is inherited by the short form (Section 3.4).

The population-level ordering, however, masks individual heterogeneity. Net SHAP attributions for the 84 double-subthreshold students show that only 38% are driven primarily by the anxiety view, whereas 30% are driven by resilience, 21% by attentional bias, and 11% by neuroticism. Figure 9 illustrates three representative cases below both clinical cutoffs: (a) is pushed by the anxiety view alone (SAS net SHAP positive, other views net negative); (b) by neuroticism (EPQ net positive, other views net negative); and (c) by low resilience (CDRISC net positive, other views net negative). Each case would be missed by a single-scale cutoff and may warrant different follow-up considerations.

Figure 8d places the short form in an efficiency-performance context. A nested-CV forward-selection curve shows that AUC rises rapidly with the first 14 items, reaching the full-91-item level (AUC 0.929 vs 0.927), and then flattens; LAA-SF20 at k = 20 sits on this plateau (AUC 0.931). The curve demonstrates that the 20-item form is near the information-efficiency optimum, not simply an arbitrary truncation.

**[Figure 8: Interpretability and short form: view/item SHAP, selection frequency, trade-off (a–d).]**

**[Figure 9: Individual SHAP for three double-subthreshold cases: (a) anxiety-, (b) neuroticism-, and (c) low-resilience-driven.]**

### 3.7 Model-disagreement routing and clinical utility
The ensemble's base-learner disagreement identified ambiguous cases: high-disagreement students concentrated depressive outcomes and were routed to human review (human-in-the-loop; Fig. 7b), while low-disagreement students received automated screening. Concretely, the 499 students in the highest base-learner-disagreement tertile carried a depression rate of 46.3%, compared with 34.6% in the 500 lowest-disagreement students (χ² = 16.1, p < 0.001), confirming that base-learner disagreement concentrates outcome-dense, ambiguous cases. Decision-curve analysis (Fig. 6c) showed the calibrated soft-label model yielded positive net benefit across all thresholds (0.05–0.50), exceeding the treat-none strategy and the hard-label model throughout (e.g., net benefit 0.366 vs 0.361 vs 0.0 at threshold 0.05). This indicates that using the model's risk probability may provide greater net benefit than the treat-none strategy across the evaluated threshold range.

### 3.8 Subgroup robustness
Sex, residence, age, academic performance, and ethnicity are established demographic correlates of depression and central fairness concerns for deployable screening; we examined discrimination and subthreshold recovery across these strata (Table 2). Out-of-fold AUC stayed high in every stratum (0.918–0.970) and all 95% confidence intervals overlapped the overall estimate of 0.941. Recovery also transferred across groups, but was elevated in rural, lower-academic-performance, and older (≥21 years) students (13.0%, 12.7%, 21.9%), reflecting higher observed symptom burden in these strata (SDS ≥ 53 prevalence 42.2%, 49.7%, 50.0%) rather than model instability—discrimination remained stable there. We did not stratify by city or school because of sparse per-site cells; site-level generalisation is addressed in Section 4.4. (Fig. 10).

**Table 2.** Subgroup robustness: out-of-fold AUC and double-subthreshold recovery (95% CI from stratified bootstrap).

| Subgroup | Stratum | n | AUC (95% CI) | Double-subthreshold recovery (%) |
| --- | --- | --- | --- | --- |
| Sex | Male | 570 | 0.952 (0.935–0.968) | 9.2 |
| Sex | Female | 928 | 0.932 (0.916–0.947) | 10.5 |
| Residence | Urban | 704 | 0.951 (0.936–0.966) | 7.1 |
| Residence | Rural | 794 | 0.931 (0.913–0.947) | 13.0 |
| Age | ≤18 | 537 | 0.941 (0.921–0.959) | 9.2 |
| Age | 19–20 | 883 | 0.943 (0.929–0.956) | 9.7 |
| Age | ≥21 | 78 | 0.918 (0.856–0.966) | 21.9 |
| Academic | High | 1343 | 0.937 (0.924–0.949) | 9.8 |
| Academic | Low | 155 | 0.970 (0.946–0.988) | 12.7 |
| Ethnicity | Han | 1181 | 0.941 (0.929–0.953) | 9.5 |
| Ethnicity | Other | 317 | 0.940 (0.915–0.962) | 12.0 |

**[Figure 10: Subgroup robustness: AUC and double-subthreshold recovery rate (a–b).]**

## 4. Discussion

### 4.1 Positioning and clinical significance

The main contribution of this work is not an incremental discrimination improvement but a reformulation of screening under uncertain labels. It reaches an AUC of 0.941 (95% CI 0.931–0.951), markedly above the ~0.87 typically reported for single-instrument or flattened-feature ML screening of student depression [5], and it surpasses every flat ML baseline we tested on the same 91-item input (best 0.932) with a transparent, interpretable architecture. The gain over the strongest flat baseline is modest in raw magnitude (≈0.009); however, the lift attributable to our central soft-supervision mechanism is statistically significant—soft- versus hard-label stacking yields Δ = 0.0059 (95% CI 0.0003–0.0115, DeLong p = 0.040 [44])—and it is a clear, seed-stable improvement (0.941 ± 0.001 across 10 seeds) rather than an artefact of a single random partition. We stress, nevertheless, that discrimination is a supporting metric rather than the headline: the framework's distinctive value lies in the combination of calibrated probabilities, a deployable short form, interpretability, and above all the recovery of a high-risk subgroup that cutoff rules discard.

The SDS remains our reference standard: a well-validated, practical self-report instrument with an established Chinese college-student cutoff [3,48]; its limitations, however, are structural. Its dichotomous cutoff discards the graded risk carried by students just below the cutoff—the subthreshold blind spot this paper targets—and as a single self-report scale it has no internal cross-check against response style. The 84 double-subthreshold students are where these two weaknesses coincide: below both the SDS and SAS cutoffs yet in the top 10% of ensemble risk. They are not "missed cases" in the diagnostic sense—SDS remains our reference standard and no independent gold standard exists—but they are a high-risk, actionable subgroup that uniform cutoff rules discard, and flagging them is the most direct clinical benefit of the framework.

Supporting this reading, the 84 show a similar multi-domain profile to the cohort's SDS screen-positive students—elevated anxiety and depressive symptoms, lower resilience, higher neuroticism, and lower positive attention—sitting directionally between healthy screen-negatives and diagnosed cases on every scale (mean SAS standard score 44.6 vs 36.2 vs 54.6; CDRISC 85.9 vs 95.8 vs 85.5; all p < 0.05 versus other screen-negatives). That the subgroup is phenotype-consistent rather than random noise strengthens the subthreshold-depression interpretation. This recovery is not concentrated in one demographic subgroup: the model identifies high-risk students across sexes, residence areas, age bands, academic-performance levels, and ethnic groups (Section 3.8), with higher recovery rates in rural and lower-academic-performance strata reflecting higher observed symptom burden rather than model bias, suggesting that deployment can be oriented toward fairness according to this observed burden.

We retain the all-four ensemble in the deployed system not because it maximises raw recovery—a SAS+CDRISC two-view ensemble alone already identifies 60/84 (71%) of the same 84 double-subthreshold students (Section 3.3)—but because the full view set yields better probability calibration and remains robust if any single view's anchor is lost, which matters more for a deployable screener than a one-point gain in gray-zone recall (Section 3.5). The subthreshold-recovery finding was examined beyond the present cohort in a preliminary cross-instrument check on an independent open dataset (Xinxiang Medical University student sample, n = 24,292; [47]; CC BY 4.0). Using the same no-outcome-leakage framework with a four-view set (GAD-7, PSS-10, ISI, mean response time) and the PHQ-9 ≥ 10 label, out-of-fold discrimination remained high (AUC 0.966) and the double-subthreshold procedure flagged 1,993 students below both PHQ-9 and GAD-7 cutoffs whose subthreshold risk sat markedly above the remaining screen-negatives, reproducing the internal gray-zone pattern on a different instrument set. This preliminary cross-instrument validation has been completed (results in Section 4.1); a full-scale dedicated replication is now underway and will be detailed in follow-up work.

### 4.2 Why the multi-view gain is modest
The anxiety view alone (AUC 0.922) nearly matches the full multi-view ensemble (0.941): its single view already carries most of the discriminative signal, while resilience, attentional bias, and personality add comparatively little on their own. The multi-view design's payoff is therefore a trustworthy, deployable system rather than a raw AUC gain—fusing weaker views reduces reliance on one scale, the soft label and calibration make the output suitable for threshold-based decision making, and the downstream procedures make the model practical to deploy.

The double-subthreshold analysis gives the strongest empirical retort to the "why not just use SAS?" question: all 84 fall below the standard SAS clinical cutoff, so conventional anxiety-based screening misses them entirely, and a SAS-only model recovers only a minority even at the same operating point (Section 3.3). The multi-view ensemble is therefore not merely a small AUC improvement over a strong single view; it is the means by which the 84 are identified at all.

A label-robustness check confirms this is not merely an SDS artifact. We re-derived the top-decile gray-zone subgroup under three alternative reference anchors — SDS≥53 (the primary anchor), SAS≥50, and a composite rule (≥2 of four indicators: SDS≥53, SAS≥50, low resilience, high neuroticism) — and measured how the ensemble's risk ranking transfers across them. The ensemble discriminates SAS-anchored (AUC 0.960) and composite-anchored (AUC 0.944) depression about as well as SDS-anchored cases (AUC 0.941), showing the learned risk signal is not unique to the SDS cutoff. As expected for any screening-defined subgroup, the exact membership of the flagged top-decile set shifts with the chosen reference cutoff (Jaccard overlap with the SDS-anchored subgroup: 0.16 versus SAS, 0.62 versus the composite); this is a definitional property of threshold-based screening, not evidence of scale dependence.

A second, deeper limitation of single-scale screening is that SDS — like every view in our framework — is self-reported, so responses are vulnerable to distortion: distress may be under-reported through denial, stigma, or social desirability, or over-reported, and one instrument cannot tell which [45]. Multi-view integration does not make the data objective, but it reduces this exposure in two concrete ways. First, the decision no longer rests on one scale's cutoff; cross-view agreement is harder to satisfy by a consistent response bias on a single form. Second, the model-disagreement router surfaces the distortion directly: as shown in Section 3.7 and Fig. 7b, students whose self-reports generate high base-learner disagreement are exactly the group routed to human review. True objectivity would require clinician-administered or behavioural/physiological measurement, which our cohort lacks.

### 4.3 Interpretability as a psychological insight
Beyond accuracy and recovery, the framework's view-level SHAP analysis provides additional psychological insight, not merely a post-hoc audit. By attributing risk to four established psychological constructs rather than to isolated items, it shows how depression risk is distributed across resilience, attentional bias, neuroticism, and anxiety in this population. The dominance of the anxiety view is not a modelling artefact but a psychologically expected pattern—anxiety is a proximal symptom of depression—whereas the smaller, construct-specific contributions of the other three views are exactly what differentiate the subthreshold gray zone from straightforward anxiety. The case-level decomposition in Section 3.6 sharpens this conclusion: the same 84 double-subthreshold students are not uniform; some are driven by anxiety, others by neuroticism or low resilience, and a multi-view instrument is required to distinguish these pathways. This is a different kind of value from the screening literature's usual feature-ranking: prior interpretable screening studies report which variables matter most (sleep, stress, experiential avoidance [5]; psychometric composites [46]) but rarely map the explanation onto distinct psychological domains or use it to explain *why* a particular design is necessary. Our interpretability therefore doubles as a psychoinformatics finding: the model's behaviour is consistent with, and helps articulate, the psychological structure of subthreshold risk in Chinese college students.

### 4.4 Limitations
Several limitations constrain interpretation. First, the present cohort is a related sample drawn from the same sampling frame as our 2022 study [3]; the present analysis therefore builds directly on that earlier work rather than standing alone. A full external-replication study on an independent open cohort (Xinxiang Medical University, n = 24,292 [47]) is in preparation; a preliminary cross-instrument check on that cohort has already been completed and reproduced the subthreshold-recovery finding (Section 4.1), and a dedicated full-scale replication under different instrumentation and timing is now underway, following precedents such as NHANES-derived validation [11]. Second, labels derive from the SDS cutoff, so the ambiguity-aware signal remains anchored to that reference; the soft label mitigates but does not eliminate cutoff-induced noise. More fundamentally, all four views are self-reported, so residual subjectivity remains despite multi-view triangulation, and clinician- or behaviourally anchored validation is still required. Third, anxiety dominates the model, which is clinically plausible but means the ensemble behaves largely as an anxiety-weighted screener; the deployable short form (LAA-SF20) still includes resilience, attentional-bias, and personality items (10 SAS, 5 EPQ, 4 CDRISC, 1 APNI; Section 3.4), so it is anxiety-dominant yet not a pure anxiety scale, and the non-anxiety views earn their place in subthreshold recovery rather than in headline AUC (Section 4.2). Because the signal is anxiety-weighted and no diagnostic interview was performed, we cannot fully separate subthreshold depression from subthreshold anxiety within the flagged subgroup; the two overlap conceptually at the subthreshold level, and a companion anxiety-focused study is planned to disentangle them (Section 4.5). Fourth, the study is cross-sectional, so causation or prospective onset cannot be inferred. In particular, the 84 double-subthreshold students are identified cross-sectionally as a high-risk, actionable subgroup; their conversion to clinical depression remains to be confirmed by prospective follow-up. Fifth, the data were collected during the mid-stage of the COVID-19 pandemic, when psychological distress among university students was unusually elevated; the cohort's prevalence and symptom structure may therefore reflect pandemic-specific stress rather than a stable baseline, which limits generalizability to non-pandemic settings.

### 4.5 Outlook
Several natural extensions follow from this work. The most important next step is prospective follow-up of the 84 double-subthreshold students to confirm conversion to clinical depression and to validate the soft-label risk score as a triage signal. Companion analyses are planned: one on the same cohort targeting the anxiety label (SAS) to separate subthreshold depression from subthreshold anxiety, and one on an independent external cohort to confirm generalisability under different instrumentation and timing.

## 5. Conclusions

We proposed a label-ambiguity-aware multi-view ensemble for subthreshold depression screening in college students. Trained on no-outcome-leakage soft labels from cross-view agreement, its central clinical contribution is flagging 84 double-subthreshold students missed by cutoff screening; it additionally achieves competitive discrimination (AUC 0.941, exceeding all flat ML baselines tested; significantly above the hard-label stacking baseline, DeLong p = 0.040, Section 3.2), distills a 20-item deployable short form, and routes ambiguous cases to human review via a model-disagreement flag, with calibrated, SHAP-interpretable probabilities whose view-level attributions reveal a psychologically coherent risk structure—anxiety-dominant, with resilience, attentional bias, and neuroticism supplying the marginal signal that flags the subthreshold group. The framework provides an interpretable approach for improving risk stratification in campus mental-health screening.

## Highlights
- Ensemble flags subthreshold depression risk missed by SDS cutoff screening.
- Flags 84 double-subthreshold students missed by SDS and SAS cutoff screening.
- LAA-SF20: 20-item short form preserving near-full performance for campus screening.
- Calibrated probabilities with SHAP; decision-curve analysis confirms net benefit.


## AI use statement
A domestic large language model was used to assist with manuscript language polishing and drafting. All data analyses, statistical computations, results, and conclusions were produced by the authors from the original dataset; no language model was used to analyse data or to draw scientific conclusions.

## Ethical statement
This study was approved by the Medical Ethics Committee of Tianjin Anding Hospital (Tianjin Mental Health Center) (approval No. (2022) Ethics Review Section (2022-02), dated 10 February 2022) and was conducted in accordance with the principles of the Declaration of Helsinki. Written informed consent was obtained from all participants before their participation.

## Data and code availability
The dataset contains sensitive mental-health information collected under the ethical approval above and is not publicly deposited. The data are available from the corresponding author upon reasonable request, subject to approval by the Ethics Committee of Tianjin Anding Hospital. The analysis code and the LAA-SF20 item configuration will be released in a public, version-controlled repository upon acceptance of the article; a citable snapshot will be archived alongside the published version.

## 6. Supplementary Material
The following are provided as supplementary files: (S1) full hyperparameter tables for the base learners and the meta-learner; (S2) the complete 91-item feature list and the LAA-SF20 item set (nested-CV forward stepwise selection: inner loop performs selection, outer loop provides held-out evaluation) with per-outer-fold selection frequencies; (S3) the full item-level SHAP attribution table; (S4) the complete ablation table (single-view, hard-label, and soft-label targets, plus the 'hard label + teacher probability as feature' ablation; see Supplementary Table A.4); (S5) reliability-diagram data; (S6) decision-curve analysis data; (S7) data-availability statement.

## Appendix A. Supplementary tables

**Table A.1.** LAA-SF20 items.

| # | Item | Scale | Outer folds selected (of 5) |
|---|---|---|---|
| 1 | SAS14 | SAS | 5 |
| 2 | SAS19 | SAS | 5 |
| 3 | SAS9 | SAS | 5 |
| 4 | SAS8 | SAS | 5 |
| 5 | APNI9 | APNI | 5 |
| 6 | SAS5 | SAS | 5 |
| 7 | SAS3 | SAS | 4 |
| 8 | CDRISC20 | CDRISC | 5 |
| 9 | CDRISC16 | CDRISC | 1 |
| 10 | EPQ24 | EPQ | 5 |
| 11 | EPQ17 | EPQ | 3 |
| 12 | SAS13 | SAS | 5 |
| 13 | SAS15 | SAS | 5 |
| 14 | EPQ3 | EPQ | 3 |
| 15 | CDRISC24 | CDRISC | 2 |
| 16 | EPQ21 | EPQ | 3 |
| 17 | SAS12 | SAS | 3 |
| 18 | SAS16 | SAS | 1 |
| 19 | CDRISC13 | CDRISC | 3 |
| 20 | EPQ7 | EPQ | 0 |

Ten items were selected in all five outer folds and eleven in at least four; EPQ7 was selected only on the full data (0 of 5 outer folds), illustrating the residual selection optimism that nested cross-validation is designed to expose.

**Table A.2.** Scale totals by depressive label.

| Scale | Depressive (n = 588), mean (SD) | Non-depressive (n = 910), mean (SD) | Cohen's d |
|---|---|---|---|
| CDRISC | 85.5 (19.0) | 94.5 (14.1) | −0.53 |
| APNI | 78.4 (14.5) | 81.8 (10.2) | −0.27 |
| EPQ | 37.0 (6.2) | 38.1 (3.6) | −0.22 |
| SAS | 43.6 (8.3) | 30.7 (5.9) | 1.87 |

*Note.* SAS is reported as the raw total (range 20–80); the standard score used in the text equals raw × 1.25 (e.g., 43.6 → 54.6 for the depressive group). The other three scales are shown as raw totals without standard-score conversion.

As expected, depressive students scored lower on resilience (CDRISC) and higher on anxiety (SAS); the anxiety view therefore carries the strongest discriminative signal.

**Table A.3.** Hyperparameters and training protocol.

| Component | Setting |
|---|---|
| Per-view base learner | Random forest, n_estimators = 300, random_state = 42 |
| Cross-view teacher (soft label) | Random forest, n_estimators = 300, random_state = 42; out-of-fold predictions |
| Stacking meta-learner | Logistic regression, max_iter = 1000; StackingClassifier (random forest + logistic regression) |
| Calibration | Isotonic regression (post-hoc) |
| Short-form selection | Nested-CV forward stepwise selection targeting ≈ 20 items |
| Cross-validation | 5-fold StratifiedKFold, shuffle = True, random_state = 42 |
| Outcome label | SDS standard score ≥ 53 |
| Reproducibility | Global seed 42 (numpy, CV, models) |

**Table A.4.** Out-of-fold AUC ablation: soft-label target versus hard-label and alternative architectures.

| Configuration | Training target / features | Out-of-fold AUC |
|---|---|---|
| Single SAS view (baseline) | hard label, SAS items only | 0.9221 |
| Logistic regression (4 views) | hard label, concatenated 4 views | 0.9267 |
| Random forest (4 views) | hard label, concatenated 4 views | 0.9322 |
| Hard-label stacking | hard label, 4 views | 0.9349 |
| Hard label + teacher probability as feature (ablation) | hard label, 4 views + teacher-probability feature | 0.9347 |
| Soft-label stacking (proposed) | soft-label target, 4 views | 0.9408 |

All values are out-of-fold predictions aggregated over the full cohort (N = 1,498). Training on the soft-label target (0.9408) outperforms the hard-label architecture that merely adds the teacher probability as an extra feature (0.9347), showing the gain comes from the soft-label target itself rather than from injecting the teacher probability as information.

## References
[1] GBD 2019 Mental Disorders Collaborators. Global, regional, and national burden of 12 mental disorders in 204 countries and territories, 1990-2019: a systematic analysis for the Global Burden of Disease Study 2019. Lancet Psychiatry. 2022;9(2):137-150. doi:10.1016/S2215-0366(21)00395-3
[2] Cuijpers P, Smit F. Subthreshold depression as a risk indicator for major depressive disorder: a systematic review of prospective studies. Acta Psychiatr Scand. 2004;109(5):325-331. doi:10.1111/j.1600-0447.2004.00301.x
[3] Wang M, Li J, Yan G, Lei T, Rong W, Sun L. The relationship between psychological resilience, neuroticism, attentional bias, and depressive symptoms in college Chinese students. Front Psychol. 2022;13:884016. doi:10.3389/fpsyg.2022.884016
[4] Mumenin N, Abu Yousuf M, Alassafi MO, Mostafa Monowar M, Abdul Hamid M. DDNet: a robust and reliable hybrid machine learning model for effective detection of depression among university students. IEEE Access. 2025;13:49334-49353. doi:10.1109/ACCESS.2025.3552041
[5] Yu C, Kong X, Yu W, Ni X, Chen J, Liao X. Machine learning models for predicting the risk of depressive symptoms in Chinese college students. Front Psychiatry. 2025;16:1648585. doi:10.3389/fpsyt.2025.1648585
[6] Agarwal N, Dias G, Dollfus S. Multi-view graph-based interview representation to improve depression level estimation. Brain Inform. 2024;11(1):14. doi:10.1186/s40708-024-00227-w
[7] Xu C, Tao D, Xu C. A survey on multi-view learning. arXiv:1304.5634. 2013. doi:10.48550/arXiv.1304.5634
[8] Guo Y, Lu H, Chen A, Guo J, Lai Y, Lu Z. The burden of depressive disorder among the global 10-24 age group and the construction of an early risk factors model. Front Psychiatry. 2025;16:1594074. doi:10.3389/fpsyt.2025.1594074
[9] Ebert DD, Buntrock C, Mortier P, Auerbach RP, et al. Prediction of major depressive disorder onset in college students. Depress Anxiety. 2019;36:294-304. doi:10.1002/da.22867
[10] Wei Y, Qin S, Liu F, Liu R, Zhou Y, Chen Y, Xiong X, Zheng W, Ji G, Meng Y, Wang F, Zhang R. Acoustic-based machine learning approaches for depression detection in Chinese university students. Front Public Health. 2025;13:1561332. doi:10.3389/fpubh.2025.1561332
[11] Vu T, Dawadi R, Yamamoto M, Tay JT, Watanabe N, Kuriya Y. Prediction of depressive disorder using machine learning approaches: findings from the NHANES. BMC Med Inform Decis Mak. 2025;25. doi:10.1186/s12911-025-02903-1
[12] Kim GM, Cha S, Jung M, Kim S. Machine learning prediction of depression in culturally diverse families: findings from the Korea Community Health Survey. Front Public Health. 2025;13:1666084. doi:10.3389/fpubh.2025.1666084
[13] Nemesure MD, Heinz MV, Huang R, Jacobson NC. Predictive modeling of depression and anxiety using electronic health records and a novel machine learning approach with artificial intelligence. Sci Rep. 2021;11:1980. doi:10.1038/s41598-021-81368-4
[14] Mishra S, et al.. An emotionally intelligent haptic system - anxiety detection. Comput Methods Programs Biomed. 2025;260:108590. doi:10.1016/j.cmpb.2025.108590
[15] Zhang H, Wang H, Han S, Li W, Zhuang L. Detecting depression tendency with multimodal features. Comput Methods Programs Biomed. 2023;240:107702. doi:10.1016/j.cmpb.2023.107702
[16] Li X, Yi X, Ye J, Zheng Y, Wang Q. SFTNet: a microexpression-based method for depression detection. Comput Methods Programs Biomed. 2024;243:107923. doi:10.1016/j.cmpb.2023.107923
[17] Li S, Diao Y, Zhang H, Yang L, Lin H, Fan X. Hierarchical data augmentation based multi-dimensional feature fusion for social media depression recognition (基于层次数据增强的多维度特征融合社交媒体抑郁症识别). Comput Eng Appl (计算机工程与应用). 2025;61(19). doi:10.3778/j.issn.1002-8331.2406-0368
[18] Zhang S, Qiu J, Zhao X, Xiao K, Chen X, Mao K. Edge-vision depression screening via global-local feature fusion (全局-局部特征融合驱动的抑郁症筛查方法研究). J Electron Inf Technol (电子与信息学报). 2026;48(1):321-334. doi:10.11999/JEIT250035
[19] Li R, Wang X, Luo L, Yuan Y. Identifying the most crucial factors associated with depression based on interpretable machine learning: a case study from CHARLS. Front Psychol. 2024;15:1392240. doi:10.3389/fpsyg.2024.1392240
[20] Franco P, Montalba C, Caulier-Cisterna R, Milovic C, Gonzalez A, Ramirez-Mahaluf JP, Undurraga J, Salas R, Crossley N, Tejos C, Uribe S. Interpretable machine learning model for characterizing magnetic susceptibility-based biomarkers in first episode psychosis. Comput Methods Programs Biomed. 2025;272:109067. doi:10.1016/j.cmpb.2025.109067
[21] Huang X, Ye J, Liu C, Zeng Q, Guo W, Guo Z. A Stacking-SHAP ensemble method for landslide susceptibility prediction with high accuracy and interpretability (一种兼具精度与可解释性的Stacking-SHAP滑坡易发性预测集成方法). Acta Geod Cartogr Sin (测绘学报). 2025;54(10):1826-1840. doi:10.11947/j.AGCS.2025.20250139
[22] Zhou Y, Wang H, Ren Y, Hu X. Multi-feature fusion method for depression tendency recognition (多特征融合的抑郁倾向识别方法). J Comput Appl (计算机应用). 2019;39(1):168-175. doi:10.11772/j.issn.1001-9081.2018051180
[23] Lu J, Liao B, Liu Y, Chen H. Interpretable ICO fraud prediction model by fusing multi-source heterogeneous data (融合多源异构数据的ICO欺诈预测与可解释分析模型). J Appl Res Comput (计算机应用研究). 2025;42(2). doi:10.19734/j.issn.1001-3695.2024.05.0220
[24] Calle P, Bates A, Reynolds JC, Liu Y, Cui H, Ly S, Wang C, Zhang Q, de Armendi AJ, Shettar SS, Fu K-M, Tang Q, Pan C. Integration of nested cross-validation, automated hyperparameter optimization, and high-performance computing to reduce and quantify the variance of test performance estimation of deep learning models. Comput Methods Programs Biomed. 2025. doi:10.1016/j.cmpb.2025.109063
[25] Liu C, Yu S. Students' stress prediction and explainable analysis based on improved decision trees. Front Psychol. 2026;16:1684529. doi:10.3389/fpsyg.2025.1684529
[26] Wanjari S, Thakre M, Asole AJ, Raut S, Adu-Duodu K, Li Y, Wilson S. PsyBridge: a hybrid intelligent framework for multi-dimensional mental health assessment and decision support. arXiv:2606.23673. 2026.
[27] Connor KM, Davidson JRT. Development of a new resilience scale: the Connor-Davidson Resilience Scale (CD-RISC). Depress Anxiety. 2003;18(2):76-82. doi:10.1002/da.10113
[28] Eysenck HJ, Eysenck SBG. Manual of the Eysenck Personality Questionnaire. London: Hodder & Stoughton. 1975.
[29] Zung WWK. A rating instrument for anxiety disorders. Psychosomatics. 1971;12(6):371-379. doi:10.1016/S0033-3182(71)71479-0
[30] Zung WWK. A Self-Rating Depression Scale. Arch Gen Psychiatry. 1965;12(1):63-70. doi:10.1001/archpsyc.1965.01720310065008
[31] Furlanello T, Lipton ZC, Tschannen M, Itti L, Ansuini A. Born again neural networks. Proc 35th Int Conf Mach Learn (ICML). 2018. doi:arXiv:1805.04770
[32] Hinton G, Vinyals O, Dean J. Distilling the knowledge in a neural network. arXiv:1503.02531. 2015.
[33] Szegedy C, Vanhoucke V, Ioffe S, Shlens J, Wojna Z. Rethinking the Inception architecture for computer vision. Proc IEEE Conf Comput Vis Pattern Recognit (CVPR). 2016. doi:arXiv:1512.00567
[34] Muller R, Kornblith S, Hinton GE. When does label smoothing help?. arXiv:1906.02629. 2019.
[35] Wolpert DH. Stacked generalization. Neural Netw. 1992;5(2):241-259. doi:10.1016/S0893-6080(05)80023-1
[36] Guo C, Pleiss G, Sun Y, Weinberger KQ. On calibration of modern neural networks. Proc 34th Int Conf Mach Learn (ICML). 2017. doi:arXiv:1706.04599
[37] Niculescu-Mizil A, Caruana R. Predicting good probabilities with supervised learning. Proc 22nd Int Conf Mach Learn (ICML). 2005;863-870. doi:10.1145/1102351.1102430
[38] Lundberg SM, Lee SI. A unified approach to interpreting model predictions. Adv Neural Inf Process Syst. 2017;30:4765-4774. doi:arXiv:1705.07874
[39] Vickers AJ, Elkin EB. Decision curve analysis: a novel method for evaluating prediction models. Med Decis Making. 2006;26(6):565-574. doi:10.1177/0272989x06295361
[40] Grinsztajn L, Oyallon E, Varoquaux G. Why do tree-based models still outperform deep learning on typical tabular data?. Adv Neural Inf Process Syst. 2022;35. doi:arXiv:2207.08815
[41] Gibbons RD, Weiss DJ, Kupfer DJ, et al. Development of a computerized adaptive test for depression: the CAT-DI. Arch Gen Psychiatry. 2012;69(11):1104-1112. doi:10.1001/archgenpsychiatry.2012.14
[42] Gal Y, Ghahramani Z. Dropout as a Bayesian approximation: representing model uncertainty in deep learning. arXiv:1506.02142. 2016.
[43] Lakshminarayanan B, Pritzel A, Blundell C. Simple and scalable predictive uncertainty estimation using deep ensembles. arXiv:1612.01474. 2017.
[44] DeLong ER, DeLong DM, Clarke-Pearson DL. Comparing the areas under two or more correlated receiver operating characteristic curves: a nonparametric approach. Biometrics. 1988;44(3):837-845. doi:10.2307/2531595
[45] Krumpal I. Determinants of social desirability bias in sensitive surveys: a literature review. Qual Quant. 2013;47(4):2025-2047. doi:10.1007/s11135-011-9640-9
[46] Rasel MB, Rafi MAH, Johora MF, Bhowmik P. Model-Agnostic Interpretability for Student Depression Screening: Integrating XAI and Multi-Criteria Model Selection. Cureus Journal of Computer Science. 2026;3(1). doi:10.7759/s44389-026-00098-8
[47] Zhao S, Liu R, Wei Y, Zhang R, Xu X, Wang Y, Zhu Y, Wang L, Liang L, Wang F, Zhang X. Temporal dynamics in psychological assessments: a novel dataset with scales and response times. Sci Data. 2024;11(1):1046. doi:10.1038/s41597-024-03888-8
[48] Wang CF, Cai ZH, Xu Q. Evaluation analysis of self-rating disorder scale in 1,340 people. Chin J Nervous Mental Dis. 2009;12:267-268.
