# -*- coding: utf-8 -*-
"""P1 external validation (cross-instrument) on the open Xinxiang Medical University
cohort (Zhao et al. 2024, Nature Scientific Data, doi:10.1038/s41597-024-03888-8).
Faithfully reuses the P1 framework: leak-free teacher RF300 5-fold OOF -> continuous
soft label -> hard-label StackingClassifier vs soft-label StackingRegressor.
Label = PHQ-9 >= 10 (moderate+ depressive caseness). Four views:
  V1 Anxiety  = GAD-7 (7 items)            [analog of SAS]
  V2 Stress   = PSS-10 (10 items)          [neuroticism / negative-affect proxy, analog of EPQ]
  V3 Sleep    = ISI (7 items)              [additional self-report view]
  V4 ReactionTime = per-scale mean RT (4)  [objective behavioural view, novel vs main cohort]
Double-subthreshold (gray zone) = PHQ-9<10 AND GAD-7<5 but top-decile ensemble risk.
"""
import os, json, warnings, numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import (RandomForestClassifier, RandomForestRegressor,
                              StackingClassifier, StackingRegressor)
from sklearn.model_selection import StratifiedKFold
from sklearn.calibration import calibration_curve, CalibratedClassifierCV
from sklearn.metrics import roc_auc_score, brier_score_loss
warnings.filterwarnings("ignore")
np.random.seed(42)

ROOT = r"C:\Users\abcli\WorkBuddy\sci_cs_paper"
EXT  = os.path.join(ROOT, "data", "external")
OUT  = os.path.join(ROOT, "analysis", "out", "external")
FIG  = os.path.join(ROOT, "analysis", "figures")
os.makedirs(OUT, exist_ok=True)
os.makedirs(FIG, exist_ok=True)

# ---------- load merged ----------
df = pd.read_csv(os.path.join(EXT, "xinxiang_merged.csv"))
# per-scale mean response time (objective view)
rt_feats = {}
for name, nq in [("phq",9),("gad",7),("isi",7),("pss",14)]:
    tcols = ["%s_time%d"%(name,i) for i in range(1,nq+1)]
    rt_feats[name] = df[tcols].mean(axis=1).values
rt = np.column_stack([rt_feats[k] for k in ["phq","gad","isi","pss"]])

# ---------- views ----------
V = {
    "Anxiety(GAD-7)":   df[["gad_question%d"%i for i in range(1,8)]].values.astype(float),
    "Stress(PSS-10)":   df[["pss_question%d"%i for i in range(1,15)]].values.astype(float),
    "Sleep(ISI)":       df[["isi_question%d"%i for i in range(1,8)]].values.astype(float),
    "ReactionTime":     rt,
}
view_names = list(V.keys())
X4 = np.hstack([StandardScaler().fit_transform(np.nan_to_num(V[k])) for k in view_names]).astype(float)

# ---------- label ----------
phq = df["phq_score"].values; gad = df["gad_score"].values
y = (phq >= 10).astype(int)                       # primary: moderate+ depressive caseness
y_mild = (phq >= 5).astype(int)                  # sensitivity: any depression
N = len(y)
prev = y.mean()
print("N=%d  PHQ-9>=10 prevalence=%.4f (n=%d)"%(N, prev, y.sum()))

# ---------- Step 1: teacher OOF (RF300, 5-fold) -> continuous soft target ----------
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
p_oof = np.zeros(N)
for tr, te in skf.split(X4, y):
    p_oof[te] = RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=1).fit(X4[tr], y[tr]).predict_proba(X4[te])[:,1]
print("teacher p_oof done", flush=True)

# ---------- Step 2: per-fold hard vs soft ensemble OOF ----------
hard_oof = np.zeros(N); soft_oof = np.zeros(N)
single_oof = {k: np.zeros(N) for k in view_names}
for fi, (tr, te) in enumerate(skf.split(X4, y)):
  try:
    Xtr, Xte = X4[tr], X4[te]
    # hard-label stacking
    mh = StackingClassifier(estimators=[("rf",RandomForestClassifier(n_estimators=300,random_state=42,n_jobs=1)),
                                        ("lr",LogisticRegression(max_iter=1000))],
                            final_estimator=LogisticRegression(max_iter=1000), passthrough=False).fit(Xtr, y[tr])
    hard_oof[te] = mh.predict_proba(Xte)[:,1]
    # soft-label stacking (regress on teacher p_oof)
    msd = StackingRegressor(estimators=[("rf",RandomForestRegressor(n_estimators=300,random_state=42,n_jobs=1)),
                                         ("lr",LinearRegression())],
                            final_estimator=LinearRegression(), passthrough=False).fit(Xtr, p_oof[tr])
    soft_oof[te] = np.clip(msd.predict(Xte), 0, 1)
    # single-view AUCs
    for k in view_names:
        Xk = StandardScaler().fit_transform(np.nan_to_num(V[k]))
        single_oof[k][te] = LogisticRegression(max_iter=1000).fit(Xk[tr], y[tr]).predict_proba(Xk[te])[:,1]
    print("fold %d done"%fi, flush=True)
  except Exception as e:
    import traceback; traceback.print_exc(); raise

auc_hard = roc_auc_score(y, hard_oof)
auc_soft = roc_auc_score(y, soft_oof)
single_auc = {k: roc_auc_score(y, single_oof[k]) for k in view_names}
print("AUC hard=%.4f soft=%.4f  single=%s"%(auc_hard, auc_soft, {k:round(v,4) for k,v in single_auc.items()}))

# ---------- calibration (Brier raw + isotonic for soft) ----------
brier_soft_raw = brier_score_loss(y, soft_oof)
# isotonic recalibration via 5-fold CV
ccv = CalibratedClassifierCV(method="isotonic", cv=5)
soft_cal = ccv.fit(X4, y).predict_proba(X4)[:,1]
brier_soft_cal = brier_score_loss(y, soft_cal)
brier_hard = brier_score_loss(y, hard_oof)
print("Brier hard=%.4f soft_raw=%.4f soft_cal=%.4f"%(brier_hard, brier_soft_raw, brier_soft_cal))

# ---------- DCA (net benefit) ----------
def net_benefit(ytrue, p, thr):
    pred = (p >= thr).astype(int)
    tp = ((pred==1)&(ytrue==1)).sum(); fp = ((pred==1)&(ytrue==0)).sum()
    n = len(ytrue)
    return tp/n - (fp/n)*(thr/(1-thr))
thr_grid = np.round(np.arange(0.01, 0.51, 0.01), 2)
nb_soft = [net_benefit(y, soft_oof, t) for t in thr_grid]
nb_all  = [net_benefit(y, np.ones(N), t) for t in thr_grid]
nb_none = [0.0]*len(thr_grid)
# net benefit at max(soft) reference model
print("DCA: net benefit soft @0.10=%.4f @0.20=%.4f @0.30=%.4f"%(net_benefit(y,soft_oof,0.10),net_benefit(y,soft_oof,0.20),net_benefit(y,soft_oof,0.30)))

# ---------- double-subthreshold (gray zone) ----------
below_both = (phq < 10) & (gad < 5)
thr_ref = np.quantile(soft_oof[below_both], 0.90)
ref_flag = below_both & (soft_oof >= thr_ref)
n_below = int(below_both.sum()); n_ref = int(ref_flag.sum())
print("below_both(PHQ<10 & GAD<5)=%d; top-decile ensemble risk within it = %d (recovered gray-zone)"%(n_below, n_ref))
print("  recovered group PHQ-9 mean=%.2f (vs below_both %.2f), GAD-7 mean=%.2f (vs %.2f)"%(
    phq[ref_flag].mean(), phq[below_both].mean(), gad[ref_flag].mean(), gad[below_both].mean()))

# ---------- view-level importance (RF grouped) ----------
rf = RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=1).fit(X4, y)
imp = rf.feature_importances_
group_imp = {}
start = 0
for k in view_names:
    d = V[k].shape[1]
    group_imp[k] = float(imp[start:start+d].sum()); start += d
group_imp = {k: group_imp[k] for k in sorted(group_imp, key=lambda x:-group_imp[x])}
print("view importance:", {k:round(v,4) for k,v in group_imp.items()})

# ---------- save metrics ----------
res = dict(
    dataset="Xinxiang Medical University (Nature Sci Data 2024, doi:10.1038/s41597-024-03888-8)",
    N=N, label="PHQ-9>=10", prevalence=float(prev), n_cases=int(y.sum()),
    auc_hard=float(auc_hard), auc_soft=float(auc_soft), auc_delta=float(auc_soft-auc_hard),
    auc_hard_mild=float(roc_auc_score(y_mild, hard_oof)),
    auc_soft_mild=float(roc_auc_score(y_mild, soft_oof)),
    single_view_auc={k: float(v) for k,v in single_auc.items()},
    brier_hard=float(brier_hard), brier_soft_raw=float(brier_soft_raw), brier_soft_cal=float(brier_soft_cal),
    dca_thresholds=[float(t) for t in thr_grid],
    dca_net_benefit_soft=[float(x) for x in nb_soft],
    dca_net_benefit_all=[float(x) for x in nb_all],
    double_subthreshold=dict(n_below_both=n_below, n_recovered=n_ref,
        recovered_phq_mean=float(phq[ref_flag].mean()), below_phq_mean=float(phq[below_both].mean()),
        recovered_gad_mean=float(gad[ref_flag].mean()), below_gad_mean=float(gad[below_both].mean())),
    view_importance={k: float(v) for k,v in group_imp.items()},
)
json.dump(res, open(os.path.join(OUT,"external_metrics.json"),"w"), indent=2)
np.savez(os.path.join(OUT,"external_oof.npz"), y=y, hard=hard_oof, soft=soft_oof,
         phq=phq, gad=gad, below_both=below_both, ref_flag=ref_flag)
print("saved external_metrics.json + external_oof.npz")

# ===================== FIGURES =====================
plt.rcParams.update({"font.size":11, "font.family":"DejaVu Sans"})

# Fig E1: discrimination (single-view + hard + soft)
order = sorted(view_names, key=lambda k: single_auc[k])
vals = [single_auc[k] for k in order] + [auc_hard, auc_soft]
labs = [k for k in order] + ["Hard-label\nensemble", "Soft-label\nensemble (Ours)"]
cols = ["#7f7f7f"]*len(order) + ["#1f77b4", "#d62728"]
fig, ax = plt.subplots(figsize=(6.2,3.6))
ax.barh(range(len(vals)), vals, color=cols)
ax.set_yticks(range(len(vals))); ax.set_yticklabels(labs, fontsize=9)
for i,v in enumerate(vals): ax.text(v-0.02, i, "%.3f"%v, va="center", ha="right", color="white", fontsize=9)
ax.set_xlim(0.5,1.0); ax.set_xlabel("Out-of-fold AUC (PHQ-9>=10)")
ax.set_title("External cohort: discrimination by view and ensemble")
plt.tight_layout(); plt.savefig(os.path.join(FIG,"figE1_discrimination.png"), dpi=150); plt.close()

# Fig E2: calibration curve (soft, raw vs isotonic)
fig, ax = plt.subplots(figsize=(4.2,3.6))
frac_pos, mean_pred = calibration_curve(y, soft_oof, n_bins=10, strategy="quantile")
ax.plot(mean_pred, frac_pos, "o-", color="#d62728", label="Soft-label (raw OOF)")
frac_pos2, mean_pred2 = calibration_curve(y, soft_cal, n_bins=10, strategy="quantile")
ax.plot(mean_pred2, frac_pos2, "s-", color="#2ca02c", label="Soft-label (isotonic)")
ax.plot([0,1],[0,1],"k--",label="perfect")
ax.set_xlabel("Predicted risk"); ax.set_ylabel("Observed PHQ-9>=10 freq")
ax.set_title("External cohort: calibration"); ax.legend(fontsize=8)
plt.tight_layout(); plt.savefig(os.path.join(FIG,"figE2_calibration.png"), dpi=150); plt.close()

# Fig E3: DCA
fig, ax = plt.subplots(figsize=(4.6,3.6))
ax.plot(thr_grid, nb_soft, "o-", color="#d62728", label="Soft-label ensemble")
ax.plot(thr_grid, nb_all, ":", color="#1f77b4", label="Treat-all")
ax.plot(thr_grid, nb_none, "-", color="gray", label="Treat-none")
ax.set_xlabel("Threshold probability"); ax.set_ylabel("Net benefit")
ax.set_title("External cohort: decision-curve analysis"); ax.legend(fontsize=8)
plt.tight_layout(); plt.savefig(os.path.join(FIG,"figE3_dca.png"), dpi=150); plt.close()

# Fig E4: gray-zone scatter (PHQ-9 vs GAD-7) with double-subthreshold flagged
fig, ax = plt.subplots(figsize=(4.8,3.8))
risk = soft_oof
sc = ax.scatter(phq, gad, c=risk, cmap="autumn_r", s=4, alpha=0.25)
ax.scatter(phq[ref_flag], gad[ref_flag], facecolors="none", edgecolors="black", s=26, label="Recovered gray-zone (n=%d)"%n_ref)
ax.axvline(10, color="navy", ls="--", lw=1); ax.axhline(5, color="navy", ls="--", lw=1)
ax.set_xlabel("PHQ-9 total score"); ax.set_ylabel("GAD-7 total score")
ax.set_title("External cohort: double-subthreshold recovery")
ax.legend(fontsize=8, loc="upper right")
plt.colorbar(sc, ax=ax, label="Ensemble risk")
plt.tight_layout(); plt.savefig(os.path.join(FIG,"figE4_grayzone.png"), dpi=150); plt.close()
print("figures E1-E4 saved")
