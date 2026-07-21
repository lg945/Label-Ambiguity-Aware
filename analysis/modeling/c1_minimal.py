# -*- coding: utf-8 -*-
"""C1 最小实现：标签歧义感知的多视角筛查框架。
核心论点 = 临床截断(SDS>=53)不是绝对真理；用"多视角一致性软标签"训练，
输出校准后的连续风险 + 每样本不确定性，回收被截断掩盖的亚阈值高危者，
并自动导出保校准短式。
"""
import openpyxl, numpy as np, pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, StackingClassifier, StackingRegressor
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, brier_score_loss
from sklearn.inspection import permutation_importance
import sys

np.random.seed(42)
path = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\data\梦美.xlsx"
wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
header = [("" if c is None else str(c)) for c in rows[0]]
df = pd.DataFrame(rows[1:], columns=header)
def num(c): return pd.to_numeric(df[c], errors="coerce")

y = (num("SDSbz") >= 53).astype(int).values
N = len(y)
print("N=%d  dep rate=%.3f" % (N, y.mean()))

# 4 视图(排除 SDS 题项，非循环)
cdrisc = ["CDRISC%d"%i for i in range(1,26)]
apni   = ["APNI%d"%i for i in range(1,23)]
epq    = ["EPQ%d"%i for i in range(1,25)]
sas    = ["SAS%d"%i for i in range(1,21)]
def colmat(cols): return np.column_stack([num(c).fillna(num(c).median()).values for c in cols]).astype(float)
X4 = np.hstack([colmat(cdrisc), colmat(apni), colmat(epq), colmat(sas)]).astype(float)
feat_names = cdrisc+apni+epq+sas
print("4-view dims =", X4.shape)

Xs = StandardScaler().fit_transform(np.nan_to_num(X4))
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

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

# 多视角一致性软标签(self-distillation)：先用基模型得 OOF 概率作软目标
base = RandomForestClassifier(n_estimators=300, random_state=42)
p_oof = np.zeros(N)
for tr, te in skf.split(Xs, y):
    base.fit(Xs[tr], y[tr]); p_oof[te] = base.predict_proba(Xs[te])[:,1]

# ---------- 1) 三种训练目标：hard / 全局标签平滑 / 多视角一致性软标签 ----------
hard_oof, smooth_oof, soft_oof = np.zeros(N), np.zeros(N), np.zeros(N)
for tr, te in skf.split(Xs, y):
    mh = stacking_clf(); mh.fit(Xs[tr], y[tr]); hard_oof[te] = mh.predict_proba(Xs[te])[:,1]
    ysm = 0.05 + 0.90*y[tr]                      # 全局标签平滑(Inception-v3 式)
    ms = stacking_reg(); ms.fit(Xs[tr], ysm); smooth_oof[te] = clip01(ms.predict(Xs[te]))
    msd = stacking_reg(); msd.fit(Xs[tr], p_oof[tr]); soft_oof[te] = clip01(msd.predict(Xs[te]))

print("\n=== 1) 训练目标对比 (AUC / Brier) ===")
for name, p in [("hard", hard_oof), ("label-smooth", smooth_oof), ("multi-view-soft", soft_oof)]:
    print("  %-16s AUC=%.4f  Brier=%.4f" % (name, roc_auc_score(y, p), brier_score_loss(y, p)))

# ---------- 2) 亚阈值回收：SDS 阴性(y=0)中 top-10% 风险 = 亚阈值多域高危 ----------
neg = y == 0
print("\n=== 2) 亚阈值回收 (SDS阴性 n=%d) ===" % neg.sum())
for name, p in [("hard", hard_oof), ("multi-view-soft", soft_oof)]:
    risk = p[neg]
    k = max(1, int(0.10*neg.sum()))
    thr = np.quantile(risk, 0.90)
    flagged = neg & (p >= thr)
    sub_sds = num("SDSbz").values[flagged]
    sub_sas = num("SASbz").values[flagged]
    print("  %-16s flag=%d (%.1f%%) | SDSbz均值=%.1f(<53) SASbz均值=%.1f(<50) 风险均值=%.3f"
          % (name, flagged.sum(), 100*flagged.sum()/neg.sum(),
             sub_sds.mean(), sub_sas.mean(), p[flagged].mean()))

# ---------- 3) 自动短式生成：RF 重要性贪心选择，报告 AUC/Brier ----------
rf = RandomForestClassifier(n_estimators=400, random_state=42).fit(Xs, y)
imp = rf.feature_importances_
order = np.argsort(-imp)
print("\n=== 3) 自动短式生成 (贪心 top-k, 5-fold LR) ===")
for k in [10, 15, 20, 30, 91]:
    cols = order[:k]
    Xk = StandardScaler().fit_transform(np.nan_to_num(X4[:, cols]))
    preds = np.zeros(N)
    for tr, te in skf.split(Xk, y):
        LogisticRegression(max_iter=1000).fit(Xk[tr], y[tr]); preds[te] = LogisticRegression(max_iter=1000).fit(Xk[tr], y[tr]).predict_proba(Xk[te])[:,1]
    print("  top-%2d  AUC=%.4f  Brier=%.4f" % (k, roc_auc_score(y, preds), brier_score_loss(y, preds)))
print("  top-15 题项示例:", [feat_names[i] for i in order[:15]])

# ---------- 4) 不确定性分流：RF 每树预测方差 -> 高不确定转人工复核 ----------
per_tree = np.stack([t.predict_proba(Xs)[:,1] for t in rf.estimators_], axis=1)
unc = per_tree.std(axis=1)
hi = unc >= np.quantile(unc, 0.75)
print("\n=== 4) 不确定性分流 (高不确定 top-25%%) ===")
print("  高不确定 n=%d | 其中抑郁率=%.3f" % (hi.sum(), y[hi].mean()))
print("  低不确定 n=%d | 其中抑郁率=%.3f" % ((~hi).sum(), y[~hi].mean()))
# 在 SDS 阴性里：高风险且高不确定 = 最该人工复核
thr = np.quantile(hard_oof, 0.90)
review = neg & (hard_oof >= thr) & hi
print("  SDS阴性中'高风险&高不确定'待复核 n=%d | 其抑郁率=%.3f (对比全阴性的%.3f)"
      % (review.sum(), y[review].mean() if review.sum() else 0, y[neg].mean()))
print("\nDONE")
