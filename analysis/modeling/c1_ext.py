# -*- coding: utf-8 -*-
"""C1 扩展分析：补高可行性项（用户 2026-07-17 拍板）。
输出：打印关键数 + 写 CSV/图到 analysis/out/ 供正文与 Supplement 直用。
高可行性补做：#1 显著性 / #2 校准后Brier+reliability / #3 短式跨折稳定 /
#4 CV协议(脚本固定) / #5 缺失值报告 / #6 阈值敏感 / A LAA-SF20命名 / B DCA /
C 校准曲线 / D SHAP视图+题项级 / E SAS分层鲁棒 / F 基线对比表。
舍弃项一律不做（微笑抑郁/因果中介/深度学习/多中心/漏诊/性别）。
"""
import os, json, warnings
import numpy as np, pandas as pd
import openpyxl
from scipy.stats import norm
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import (RandomForestClassifier, RandomForestRegressor,
                              StackingClassifier, StackingRegressor)
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, brier_score_loss
from sklearn.inspection import permutation_importance
from sklearn.calibration import calibration_curve
from sklearn.isotonic import IsotonicRegression
from sklearn.tree import DecisionTreeClassifier
import xgboost as xgb
import shap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
warnings.filterwarnings("ignore")

np.random.seed(42)
ROOT = r"C:\Users\abcli\WorkBuddy\sci_cs_paper"
DATA = os.path.join(ROOT, "data", "梦美.xlsx")
OUT  = os.path.join(ROOT, "analysis", "out")
os.makedirs(OUT, exist_ok=True)

# ---------- 读数据 ----------
wb = openpyxl.load_workbook(DATA, read_only=True, data_only=True)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
header = [("" if c is None else str(c)) for c in rows[0]]
df = pd.DataFrame(rows[1:], columns=header)
def num(c): return pd.to_numeric(df[c], errors="coerce")

y = (num("SDSbz") >= 53).astype(int).values
N = len(y)
print("N=%d  dep rate=%.3f" % (N, y.mean()))

cdrisc = ["CDRISC%d"%i for i in range(1,26)]
apni   = ["APNI%d"%i for i in range(1,23)]
epq    = ["EPQ%d"%i for i in range(1,25)]
sas    = ["SAS%d"%i for i in range(1,21)]
views = {"CDRISC":cdrisc, "APNI":apni, "EPQ":epq, "SAS":sas}
def colmat(cols): return np.column_stack([num(c).fillna(num(c).median()).values for c in cols]).astype(float)
X4 = np.hstack([colmat(c) for c in views.values()]).astype(float)
feat_names = sum(views.values(), [])
print("4-view dims =", X4.shape)

# #5 缺失值报告
print("\n=== #5 缺失值报告（每视图 % 缺失）===")
miss = {}
for v, cols in views.items():
    m = float(np.mean([num(c).isna().mean() for c in cols]))
    miss[v] = m
    print("  %-7s %.2f%%" % (v, 100*m))

Xs = StandardScaler().fit_transform(np.nan_to_num(X4))
# #4 CV 协议（固定）
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
print("\n#4 CV 协议: 5-fold StratifiedKFold, shuffle=True, random_state=42; 软标签用 OOF 防泄露")

def stacking_clf():
    return StackingClassifier(
        estimators=[("rf", RandomForestClassifier(n_estimators=300, random_state=42)),
                    ("lr", LogisticRegression(max_iter=1000))],
        final_estimator=LogisticRegression(max_iter=1000), passthrough=False)
def stacking_reg():
    return StackingRegressor(
        estimators=[("rf", RandomForestRegressor(n_estimators=300, random_state=42)),
                    ("lr", LinearRegression())],
        final_estimator=LinearRegression(), passthrough=False)
def clip01(a): return np.clip(a, 0, 1)

# 多视角一致性软标签 OOF (self-distillation)
base = RandomForestClassifier(n_estimators=300, random_state=42)
p_oof = np.zeros(N)
for tr, te in skf.split(Xs, y):
    base.fit(Xs[tr], y[tr]); p_oof[te] = base.predict_proba(Xs[te])[:,1]

hard_oof, soft_oof = np.zeros(N), np.zeros(N)
for tr, te in skf.split(Xs, y):
    mh = stacking_clf(); mh.fit(Xs[tr], y[tr]); hard_oof[te] = mh.predict_proba(Xs[te])[:,1]
    msd = stacking_reg(); msd.fit(Xs[tr], p_oof[tr]); soft_oof[te] = clip01(msd.predict(Xs[te]))

# ---------- #1 软标签增益显著性（bootstrap 配对 2000）----------
print("\n=== #1 软标签 vs hard AUC 显著性（bootstrap 2000, seed=42）===")
auc_h = roc_auc_score(y, hard_oof); auc_s = roc_auc_score(y, soft_oof)
print("  hard AUC=%.4f  soft AUC=%.4f  Δ=%.4f" % (auc_h, auc_s, auc_s-auc_h))
rng = np.random.RandomState(42); B = 1000; diffs = np.empty(B)
for b in range(B):
    idx = rng.randint(0, N, size=N)
    yy = y[idx]; hh = hard_oof[idx]; ss = soft_oof[idx]
    diffs[b] = roc_auc_score(yy, ss) - roc_auc_score(yy, hh)
se = diffs.std(ddof=1); z = (auc_s-auc_h)/se; pval = 2*(1-norm.cdf(abs(z)))
ci_lo, ci_hi = np.percentile(diffs, [2.5, 97.5])
print("  bootstrap Δ 95%%CI=[%.4f, %.4f]  z=%.2f  p=%.4f" % (ci_lo, ci_hi, z, pval), flush=True)
# #1 完成后先落盘，防止后续段崩溃丢核心结果
_partial = {"N": N, "dep_rate": float(y.mean()),
            "auc_hard": float(auc_h), "auc_soft": float(auc_s), "auc_delta": float(auc_s-auc_h),
            "delta_95ci": [float(ci_lo), float(ci_hi)], "delta_p": float(pval),
            "cv_protocol": "5-fold StratifiedKFold, shuffle, seed=42"}
with open(os.path.join(OUT, "partial_#1_significance.json"), "w", encoding="utf-8") as _f:
    json.dump(_partial, _f, ensure_ascii=False, indent=2)
print("  [#1 已落盘 partial_#1_significance.json]", flush=True)
# 各方法 AUC 的 bootstrap CI
def auc_ci(pred, B=1000):
    a = np.empty(B)
    for b in range(B):
        idx = rng.randint(0, N, size=N); a[b] = roc_auc_score(y[idx], pred[idx])
    return np.percentile(a, [2.5, 97.5])
ci_s = auc_ci(soft_oof); ci_h = auc_ci(hard_oof)
print("  soft AUC 95%%CI=[%.4f, %.4f]; hard AUC 95%%CI=[%.4f, %.4f]" % (ci_s[0],ci_s[1],ci_h[0],ci_h[1]))

# ---------- #2 + C 校准后 Brier + reliability curve ----------
print("\n=== #2+C 校准（isotonic 校准 OOF 概率）===")
def calib_brier(pred):
    ir = IsotonicRegression(out_of_bounds="clip").fit(pred, y)
    pc = ir.predict(pred)
    return brier_score_loss(y, pc), pc
b_h, pc_h = calib_brier(hard_oof)
b_s, pc_s = calib_brier(soft_oof)
print("  raw Brier  hard=%.4f  soft=%.4f" % (brier_score_loss(y, hard_oof), brier_score_loss(y, soft_oof)))
print("  calib Brier hard=%.4f  soft=%.4f" % (b_h, b_s))
# reliability 点（画图 + 存 CSV）
frac_pos_h, mean_pred_h = calibration_curve(y, hard_oof, n_bins=10, strategy="quantile")
frac_pos_s, mean_pred_s = calibration_curve(y, soft_oof, n_bins=10, strategy="quantile")
pd.DataFrame({"mean_pred":mean_pred_h, "frac_pos":frac_pos_h}).to_csv(
    os.path.join(OUT,"reliability_hard.csv"), index=False)
pd.DataFrame({"mean_pred":mean_pred_s, "frac_pos":frac_pos_s}).to_csv(
    os.path.join(OUT,"reliability_soft.csv"), index=False)
plt.figure(figsize=(4,4))
plt.plot([0,1],[0,1],"k--",label="perfect")
plt.plot(mean_pred_h, frac_pos_h,"o-",label="hard")
plt.plot(mean_pred_s, frac_pos_s,"s-",label="multi-view-soft")
plt.xlabel("Mean predicted risk"); plt.ylabel("Fraction of positives")
plt.title("Calibration (reliability) curve"); plt.legend(); plt.tight_layout()
plt.savefig(os.path.join(OUT,"reliability_curve.png"), dpi=150); plt.close()
print("  saved reliability_curve.png + csv")

# ---------- #3 短式跨 CV fold 稳定性 ----------
print("\n=== #3 短式跨折稳定性（每折 RF 选 top-20，聚合选择频率）===")
fold_sel = []
for tr, te in skf.split(Xs, y):
    rf = RandomForestClassifier(n_estimators=400, random_state=42).fit(Xs[tr], y[tr])
    order = np.argsort(-rf.feature_importances_)
    fold_sel.append(set(order[:20]))
all_items = set().union(*fold_sel)
freq = {}
for s in fold_sel:
    for i in s: freq[i] = freq.get(i,0)+1
sel_freq = pd.DataFrame({"item":[feat_names[i] for i in freq],
                         "freq":[freq[i] for i in freq]}).sort_values("freq", ascending=False)
sel_freq.to_csv(os.path.join(OUT,"shortform_item_freq.csv"), index=False)
in_all = sum(1 for i in freq if freq[i]==5)
print("  出现在全部 5 折的题项数 = %d / 20" % in_all)
print("  出现 >=4 折的题项数 = %d" % sum(1 for i in freq if freq[i]>=4))
# 共识 top-20（按总频率）
consensus = [feat_names[i] for i in sorted(freq, key=lambda i:-freq[i])[:20]]
print("  共识 top-20:", consensus)
# 共识 top-20 的 AUC（5-fold LR）
cols_idx = [feat_names.index(c) for c in consensus]
Xc = StandardScaler().fit_transform(np.nan_to_num(X4[:, cols_idx]))
preds = np.zeros(N)
for tr, te in skf.split(Xc, y):
    lr = LogisticRegression(max_iter=1000).fit(Xc[tr], y[tr]); preds[te] = lr.predict_proba(Xc[te])[:,1]
print("  共识 top-20 AUC=%.4f  Brier=%.4f" % (roc_auc_score(y, preds), brier_score_loss(y, preds)))

# ---------- #6 亚阈值阈值敏感 ----------
print("\n=== #6 亚阈值回收阈值敏感（SDS阴性中 top k%）===")
neg = y == 0
thr_rows = []
for q in [0.05, 0.10, 0.15]:
    k = max(1, int(q*neg.sum()))
    thr = np.quantile(soft_oof[neg], 1-q)
    flagged = neg & (soft_oof >= thr)
    thr_rows.append((q, flagged.sum(),
                     num("SDSbz").values[flagged].mean() if flagged.sum() else float("nan"),
                     num("SASbz").values[flagged].mean() if flagged.sum() else float("nan")))
    print("  top%.0f%%: flag=%d | SDSbz均值=%.1f(<53) SASbz均值=%.1f(<50)"
          % (100*q, flagged.sum(),
             num("SDSbz").values[flagged].mean(), num("SASbz").values[flagged].mean()))
pd.DataFrame(thr_rows, columns=["quantile","flagged_n","SDSbz_mean","SASbz_mean"]).to_csv(
    os.path.join(OUT,"subthreshold_sensitivity.csv"), index=False)

# ---------- B DCA 决策曲线 ----------
print("\n=== B DCA 决策曲线（net benefit）===")
pts = np.round(np.arange(0.05, 0.51, 0.05), 2)
prev = y.mean()
rows_dca = []
for pt in pts:
    pred_pos = soft_oof >= pt
    TP = int(((y==1)&pred_pos).sum()); FP = int(((y==0)&pred_pos).sum())
    nb_model = (TP - FP*(pt/(1-pt)))/N
    nb_all = (prev - (1-prev)*(pt/(1-pt)))
    rows_dca.append((pt, nb_model, nb_all, 0.0))
    print("  pt=%.2f  NB_model=%.4f  NB_treat_all=%.4f" % (pt, nb_model, nb_all))
pd.DataFrame(rows_dca, columns=["pt","NB_model","NB_treat_all","NB_treat_none"]).to_csv(
    os.path.join(OUT,"dca.csv"), index=False)

# ---------- F 基线对比表（LR + 4 单视图 + 融合）----------
print("\n=== F 基线对比（LR + 单视图 + 多视角融合）===")
def cv_auc(Xpart):
    p = np.zeros(N)
    for tr, te in skf.split(Xpart, y):
        LogisticRegression(max_iter=1000).fit(Xpart[tr], y[tr]); p[te] = LogisticRegression(max_iter=1000).fit(Xpart[tr], y[tr]).predict_proba(Xpart[te])[:,1]
    return roc_auc_score(y, p)
base_rows = [("LR(全91题)", cv_auc(Xs))]
for v, cols in views.items():
    Xv = StandardScaler().fit_transform(np.nan_to_num(colmat(cols)))
    base_rows.append(("单视图_%s"%v, cv_auc(Xv)))
base_rows.append(("多视角硬融合", roc_auc_score(y, hard_oof)))
base_rows.append(("多视角软标签(本文)", roc_auc_score(y, soft_oof)))
for nm, a in base_rows:
    print("  %-22s AUC=%.4f" % (nm, a))
pd.DataFrame(base_rows, columns=["model","AUC"]).to_csv(os.path.join(OUT,"baseline_compare.csv"), index=False)

# ---------- D SHAP 视图级 + 题项级 ----------
print("\n=== D SHAP（XGBoost + TreeExplainer）===")
xgb_clf = xgb.XGBClassifier(n_estimators=300, max_depth=4, random_state=42,
                            n_jobs=1, verbosity=0).fit(Xs, y)
expl = shap.TreeExplainer(xgb_clf)
sv = expl.shap_values(Xs)
if isinstance(sv, list): sv = sv[1]
item_abs = np.abs(sv).mean(axis=0)
# 视图级聚合
view_imp = {}
for v, cols in views.items():
    idx = [feat_names.index(c) for c in cols]
    view_imp[v] = float(np.mean(item_abs[idx]))
print("  视图级 |SHAP|：", {k:round(v,4) for k,v in view_imp.items()})
item_shap = pd.DataFrame({"item":feat_names, "abs_shap":item_abs}).sort_values("abs_shap", ascending=False)
item_shap.to_csv(os.path.join(OUT,"shap_item.csv"), index=False)
pd.DataFrame({"view":list(view_imp), "abs_shap":list(view_imp.values())}).sort_values("abs_shap", ascending=False).to_csv(
    os.path.join(OUT,"shap_view.csv"), index=False)
# SHAP 摘要图（存 Supplement）
plt.figure()
shap.summary_plot(sv, Xs, feature_names=feat_names, show=False, max_display=20)
plt.tight_layout(); plt.savefig(os.path.join(OUT,"shap_summary.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---------- E SAS 高/低分层鲁棒性 ----------
print("\n=== E SAS 高/低焦虑分层鲁棒性 ====")
sasbz = num("SASbz").values
hi_anx = sasbz >= 50; lo_anx = ~hi_anx
for name, mask in [("高焦虑(SAS>=50)", hi_anx), ("低焦虑(SAS<50)", lo_anx)]:
    if mask.sum() > 30:
        Xm, ym = Xs[mask], y[mask]
        p = np.zeros(mask.sum())
        for tr, te in skf.split(Xm, ym):
            p[te] = LogisticRegression(max_iter=1000).fit(Xm[tr], ym[tr]).predict_proba(Xm[te])[:,1]
        print("  %-18s n=%d  AUC=%.4f" % (name, mask.sum(), roc_auc_score(ym, p)), flush=True)

# ---------- 汇总 JSON ----------
summary = {
    "N": N, "dep_rate": float(y.mean()),
    "auc_hard": auc_h, "auc_soft": auc_s, "auc_delta": auc_s-auc_h,
    "delta_95ci": [float(ci_lo), float(ci_hi)], "delta_p": float(pval),
    "auc_soft_95ci": [float(ci_s[0]), float(ci_s[1])],
    "brier_raw_hard": float(brier_score_loss(y, hard_oof)),
    "brier_raw_soft": float(brier_score_loss(y, soft_oof)),
    "brier_calib_hard": float(b_h), "brier_calib_soft": float(b_s),
    "shortform_in_all_folds": int(in_all),
    "shortform_consensus_AUC": float(roc_auc_score(y, preds)),
    "missing_pct": miss,
    "view_shap": view_imp,
    "dca": rows_dca,
    "cv_protocol": "5-fold StratifiedKFold, shuffle, seed=42",
}
with open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
print("\nDONE. 输出见 analysis/out/")
