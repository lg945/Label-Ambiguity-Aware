# -*- coding: utf-8 -*-
"""效率-性能权衡曲线（单协议、诚实版）。

目的：把"约15-20题短式≈全91题"这个工程贡献做成一张可发表的
performance-vs-cost 曲线，且**所有点都在同一嵌套CV协议下**，杜绝混协议。

产出 analysis/out/efficiency_curve.json + efficiency_curve.csv：
  - curve_k / curve_auc : 前向贪心选择的嵌套CV AUC 随题数 k=1..KMAX 的曲线
                           （内层选题、外层held-out评；每外层折内固定选择顺序，
                            对前缀 k 只重拟合LR、不重选，保证曲线同源）
  - full91_nested       : 全91题 LR 嵌套CV AUC（选择自由=0，等价5折OOF）
  - sas20_oof           : 预设"仅SAS 20题" LR 5折OOF AUC（固定题集，无选择偏倚）
  - laa_sf20_nested     : 部署短式(前向top20) 嵌套CV AUC（= shortform_final 复算核对）
  - plateau_k           : 曲线首次达到 full91_nested 的最小 k（工程"够用点"）

协议固定：outer=inner=StratifiedKFold(5, shuffle, seed=42)，与 shortform_final.py 一致。
"""
import os, json, numpy as np, pandas as pd, openpyxl
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score

ROOT = r"C:\Users\abcli\WorkBuddy\sci_cs_paper"
DATA = os.path.join(ROOT, "data", "梦美.xlsx")
OUT  = os.path.join(ROOT, "analysis", "out")
os.makedirs(OUT, exist_ok=True)
KMAX = 30

wb = openpyxl.load_workbook(DATA, read_only=True, data_only=True)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
header = [("" if c is None else str(c)) for c in rows[0]]
df = pd.DataFrame(rows[1:], columns=header)
def num(c): return pd.to_numeric(df[c], errors="coerce")
y = (num("SDSbz") >= 53).astype(int).values
N = len(y)
views = {"CDRISC":["CDRISC%d"%i for i in range(1,26)],
         "APNI":["APNI%d"%i for i in range(1,23)],
         "EPQ":["EPQ%d"%i for i in range(1,25)],
         "SAS":["SAS%d"%i for i in range(1,21)]}
def colmat(cols): return np.column_stack([num(c).fillna(num(c).median()).values for c in cols]).astype(float)
X4 = np.hstack([colmat(c) for c in views.values()]).astype(float)
feat_names = sum(views.values(), [])
sas_idx = [feat_names.index(c) for c in views["SAS"]]

outer = StratifiedKFold(5, shuffle=True, random_state=42)
inner = StratifiedKFold(5, shuffle=True, random_state=42)

def inner_auc(Xtr, ytr, cols):
    """内层5折 OOF-AUC（在训练集内评估某题项子集）。"""
    Xs = StandardScaler().fit_transform(np.nan_to_num(Xtr[:, cols]))
    p = np.zeros(len(ytr))
    for tr, te in inner.split(Xs, ytr):
        lr = LogisticRegression(max_iter=1000).fit(Xs[tr], ytr[tr])
        p[te] = lr.predict_proba(Xs[te])[:, 1]
    return roc_auc_score(ytr, p)

def fwd_order(Xtr, ytr, kmax):
    """前向贪心，返回长度=kmax 的题项索引顺序。"""
    cand = list(range(Xtr.shape[1])); sel = []
    for _ in range(kmax):
        best, ba = None, -1
        for c in cand:
            a = inner_auc(Xtr, ytr, sel + [c])
            if a > ba: ba, best = a, c
        sel.append(best); cand.remove(best)
        print("    picked %2d/%d -> %-8s innerAUC=%.4f" % (len(sel), kmax, feat_names[best], ba), flush=True)
    return sel

# ---- 前向选择嵌套CV：曲线 AUC(k) ----
print("=== 前向选择嵌套CV 学习曲线（k=1..%d）===" % KMAX, flush=True)
oof_pred = np.zeros((KMAX, N))   # 每个 k 一行外层OOF预测
for fi, (tr, te) in enumerate(outer.split(X4, y)):
    print("  outer fold %d/5" % (fi+1), flush=True)
    Xtr, Xte, ytr = X4[tr], X4[te], y[tr]
    sel = fwd_order(Xtr, ytr, KMAX)
    for k in range(1, KMAX+1):
        cols = sel[:k]
        sc = StandardScaler().fit(np.nan_to_num(Xtr[:, cols]))
        lr = LogisticRegression(max_iter=1000).fit(sc.transform(np.nan_to_num(Xtr[:, cols])), ytr)
        oof_pred[k-1, te] = lr.predict_proba(sc.transform(np.nan_to_num(Xte[:, cols])))[:, 1]
curve_auc = [float(roc_auc_score(y, oof_pred[k-1])) for k in range(1, KMAX+1)]
curve_k = list(range(1, KMAX+1))
for k, a in zip(curve_k, curve_auc):
    print("  k=%2d  nestedAUC=%.4f" % (k, a))

# ---- 参考点1：全91题 LR 嵌套CV（无选择=5折OOF）----
def fixed_oof_auc(cols):
    p = np.zeros(N)
    for tr, te in outer.split(X4, y):
        sc = StandardScaler().fit(np.nan_to_num(X4[tr][:, cols]))
        lr = LogisticRegression(max_iter=1000).fit(sc.transform(np.nan_to_num(X4[tr][:, cols])), y[tr])
        p[te] = lr.predict_proba(sc.transform(np.nan_to_num(X4[te][:, cols])))[:, 1]
    return float(roc_auc_score(y, p))

full91 = fixed_oof_auc(list(range(X4.shape[1])))
sas20  = fixed_oof_auc(sas_idx)
print("\n  full-91 LR (selection-free OOF) AUC = %.4f" % full91)
print("  SAS-20 fixed set  LR OOF     AUC = %.4f" % sas20)

# ---- plateau：曲线首次≥full91 的最小 k ----
plateau_k = next((k for k, a in zip(curve_k, curve_auc) if a >= full91), None)
laa_sf20 = curve_auc[curve_k.index(20)]
print("  plateau_k (first k with AUC>=full91) = %s" % plateau_k)
print("  LAA-SF20 (k=20 on curve) AUC = %.4f" % laa_sf20)

pd.DataFrame({"k": curve_k, "nested_auc": curve_auc}).to_csv(
    os.path.join(OUT, "efficiency_curve.csv"), index=False)
out = {"curve_k": curve_k, "curve_auc": curve_auc,
       "full91_nested": full91, "sas20_oof": sas20,
       "laa_sf20_nested": laa_sf20, "plateau_k": plateau_k,
       "protocol": "outer=inner StratifiedKFold(5, shuffle, seed=42); forward-greedy inner selection"}
with open(os.path.join(OUT, "efficiency_curve.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("\n  saved efficiency_curve.json + .csv")
