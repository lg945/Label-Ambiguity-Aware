# -*- coding: utf-8 -*-
"""短集组合系统搜索：找 AUC 上界 + 最小视图覆盖约束变体。
回答用户：有没有比 top-24(0.9316) 更高的组合？均衡短集是否"人为"？
"""
import os, numpy as np, pandas as pd
import openpyxl
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score

ROOT = r"C:\Users\abcli\WorkBuddy\sci_cs_paper"
DATA = os.path.join(ROOT, "data", "梦美.xlsx")
OUT  = os.path.join(ROOT, "analysis", "out")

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
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

def cv_auc_cols(cols):
    idx = [feat_names.index(c) for c in cols]
    X = StandardScaler().fit_transform(np.nan_to_num(X4[:, idx]))
    p = np.zeros(N)
    for tr, te in skf.split(X, y):
        lr = LogisticRegression(max_iter=1000).fit(X[tr], y[tr])
        p[te] = lr.predict_proba(X[te])[:, 1]
    return roc_auc_score(y, p)
def comp(cols): return {v: sum(1 for i in cols if i.startswith(v)) for v in views}

rf = RandomForestClassifier(n_estimators=400, random_state=42)\
        .fit(StandardScaler().fit_transform(np.nan_to_num(X4)), y)
imp = rf.feature_importances_

# 1) 真·前向 AUC 贪心（每步加使 CV-AUC 最大的题）
print("=== 1) 前向 AUC 贪心 top-20（真最优贪心）===")
selected = []
remaining = list(feat_names)
for step in range(20):
    best, best_auc = None, -1
    for c in remaining:
        a = cv_auc_cols(selected + [c])
        if a > best_auc:
            best_auc, best = a, c
    selected.append(best); remaining.remove(best)
print("  AUC=%.4f  views=%s" % (cv_auc_cols(selected), comp(selected)))

# 2) 最小视图覆盖约束贪心（先保证每视图≥m，再按重要性补足到20）
def min_view_greedy(m, total=20):
    sel = set()
    for v, cols in views.items():
        idx = [feat_names.index(c) for c in cols]
        sel.update(sorted(idx, key=lambda i:-imp[i])[:m])
    rem = sorted([feat_names.index(c) for c in feat_names if c not in sel], key=lambda i:-imp[i])
    while len(sel) < total and rem:
        sel.add(rem.pop(0))
    if len(sel) > total:
        sel = set(sorted(sel, key=lambda i: imp[i])[len(sel)-total:])
    return [feat_names[i] for i in sel]
print("\n=== 2) 最小视图覆盖约束（total=20）===")
for m in [1, 2, 3, 4]:
    g = min_view_greedy(m)
    print("  m=%d  n=%d  AUC=%.4f  views=%s" % (m, len(g), cv_auc_cols(g), comp(g)))

# 3) 配额扫描
print("\n=== 3) 配额扫描 (SAS=k, 每其他视图=j) ===")
for k in [6, 8, 10, 12]:
    for j in [3, 4, 5]:
        cols = [feat_names[i] for i in sorted([feat_names.index(c) for c in views['SAS']], key=lambda i:-imp[i])[:k]]
        for v in ['CDRISC', 'APNI', 'EPQ']:
            idx = [feat_names.index(c) for c in views[v]]
            cols += [feat_names[i] for i in sorted(idx, key=lambda i:-imp[i])[:j]]
        if len(cols) <= 24:
            print("  SAS%d+each%d  n=%d  AUC=%.4f  views=%s" % (k, j, len(cols), cv_auc_cols(cols), comp(cols)))

# 4) 全91 与 纯SAS 基线
print("\n  Full 91=%.4f   All-SAS(20)=%.4f" % (cv_auc_cols(feat_names), cv_auc_cols(views['SAS'])))
