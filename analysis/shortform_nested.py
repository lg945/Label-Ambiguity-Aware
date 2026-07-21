# -*- coding: utf-8 -*-
"""嵌套CV钉死短集乐观偏差 + 确认全集天花板。
- 前向AUC贪心top-20 用 嵌套CV(内层选、外层评) 报真实泛化AUC
- 同法报 全集91题LR 的嵌套CV AUC 作公平对比
- 全量数据上前向贪心选出最终短集题项(供部署/构成报告)
"""
import os, numpy as np, pandas as pd
import openpyxl
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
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
outer = StratifiedKFold(5, shuffle=True, random_state=42)
inner = StratifiedKFold(5, shuffle=True, random_state=42)

def fwd_greedy_idx(X, yy, k=20):
    cand = list(range(X.shape[1])); sel = []
    for _ in range(k):
        best, ba = None, -1
        for c in cand:
            cols = sel + [c]
            Xs = StandardScaler().fit_transform(np.nan_to_num(X[:, cols]))
            p = np.zeros(len(yy))
            for tr, te in inner.split(Xs, yy):
                lr = LogisticRegression(max_iter=1000).fit(Xs[tr], yy[tr])
                p[te] = lr.predict_proba(Xs[te])[:, 1]
            a = roc_auc_score(yy, p)
            if a > ba: ba, best = a, c
        sel.append(best); cand.remove(best)
    return sel

def nested_auc(sel_fn, cols=None):
    preds = np.zeros(N)
    for tr, te in outer.split(X4, y):
        Xtr = X4[tr]; Xte = X4[te]
        if cols is not None:
            Xtr = Xtr[:, cols]; Xte = Xte[:, cols]
        sel = sel_fn(Xtr, y[tr])
        Xs = StandardScaler().fit_transform(np.nan_to_num(Xtr[:, sel]))
        lr = LogisticRegression(max_iter=1000).fit(Xs, y[tr])
        Xte_s = StandardScaler().fit_transform(np.nan_to_num(Xte[:, sel]))
        preds[te] = lr.predict_proba(Xte_s)[:, 1]
    return roc_auc_score(y, preds)

print("=== 嵌套CV（内层选特征、外层held-out评估，杜绝同折乐观）===")
# 1) 全集91题 LR（公平基线）
auc_full = nested_auc(lambda X, yy: list(range(X.shape[1])))
print("  全集91题 LR 嵌套CV AUC = %.4f" % auc_full)
# 2) 前向AUC贪心 top-20
auc_fwd = nested_auc(lambda X, yy: fwd_greedy_idx(X, yy, 20))
print("  前向AUC贪心 top-20 嵌套CV AUC = %.4f" % auc_fwd)

# 3) 全量数据上选最终短集（供部署/构成报告）
sel_full = fwd_greedy_idx(X4, y, 20)
items = [feat_names[i] for i in sel_full]
comp = {v: sum(1 for it in items if it.startswith(v)) for v in views}
print("\n  最终短集(全量选) 题项数=%d 构成=%s" % (len(items), comp))
print("  题项:", items)
# 同折OOF(乐观)对照：在全集上用OOF选+评（复现之前0.9412的偏倚）
p = np.zeros(N)
for tr, te in outer.split(X4, y):
    Xs = StandardScaler().fit_transform(np.nan_to_num(X4[tr][:, sel_full]))
    lr = LogisticRegression(max_iter=1000).fit(Xs, y[tr])
    Xte = StandardScaler().fit_transform(np.nan_to_num(X4[te][:, sel_full]))
    p[te] = lr.predict_proba(Xte)[:, 1]
print("  （对照）同折OOF AUC(乐观, 复现0.9412偏倚) = %.4f" % roc_auc_score(y, p))
