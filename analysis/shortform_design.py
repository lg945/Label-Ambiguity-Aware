# -*- coding: utf-8 -*-
"""短集设计权衡：LAA-SF20(自然贪心) vs 均衡变体 vs 全集SAS。
目的：给作者真实 AUC/视图构成，决定短集是否改名/放大。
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

def cv_auc(cols):
    idx = [feat_names.index(c) for c in cols]
    X = StandardScaler().fit_transform(np.nan_to_num(X4[:, idx]))
    p = np.zeros(N)
    for tr, te in skf.split(X, y):
        lr = LogisticRegression(max_iter=1000).fit(X[tr], y[tr])
        p[te] = lr.predict_proba(X[te])[:, 1]
    return roc_auc_score(y, p)

def comp(cols):
    return {v: sum(1 for i in cols if i.startswith(v)) for v in views}

rf = RandomForestClassifier(n_estimators=400, random_state=42)\
        .fit(StandardScaler().fit_transform(np.nan_to_num(X4)), y)
imp = rf.feature_importances_

print("Full 91 items:            AUC=%.4f  views=%s" % (cv_auc(feat_names), comp(feat_names)))
print("All SAS (20, =single view): AUC=%.4f  views=%s" % (cv_auc(views['SAS']), comp(views['SAS'])))

sf = pd.read_csv(os.path.join(OUT, "shortform_item_freq.csv")).sort_values("freq", ascending=False)
cons20 = list(sf['item'])[:20]
print("LAA-SF20 (greedy consensus): AUC=%.4f  views=%s" % (cv_auc(cons20), comp(cons20)))
cons24 = list(sf['item'])[:24]
print("Top-24 union (all 4 views): AUC=%.4f  views=%s" % (cv_auc(cons24), comp(cons24)))

# 均衡变体：每视图取 RF 重要性 top-k
def balanced(k):
    out = []
    for v, cols in views.items():
        idx = [feat_names.index(c) for c in cols]
        out += [feat_names[i] for i in sorted(idx, key=lambda i:-imp[i])[:k]]
    return out
b5 = balanced(5)
print("Balanced 5/view (20):     AUC=%.4f  views=%s" % (cv_auc(b5), comp(b5)))
b6 = balanced(6)
print("Balanced 6/view (24):     AUC=%.4f  views=%s" % (cv_auc(b6), comp(b6)))

# 8 SAS + 4 each other (20)
sas_idx = sorted([feat_names.index(c) for c in views['SAS']], key=lambda i:-imp[i])[:8]
other = []
for v in ['CDRISC','APNI','EPQ']:
    idx = [feat_names.index(c) for c in views[v]]
    other += [feat_names[i] for i in sorted(idx, key=lambda i:-imp[i])[:4]]
b8 = [feat_names[i] for i in sas_idx] + other
print("8 SAS + 4 each (20):      AUC=%.4f  views=%s" % (cv_auc(b8), comp(b8)))
