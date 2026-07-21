# -*- coding: utf-8 -*-
"""LAA-SF20 终案：嵌套CV前向贪心短集（用户 2026-07-18 拍板"采用前向贪心短集"）。
产出：
  - 嵌套CV(内层选、外层held-out评) 诚实AUC：全集91题LR；前向贪心top20
  - 同折OOF(乐观)对照，量化选择偏倚
  - 每外层折的前向贪心选择频率 -> shortform_forward_freq.csv (供 Fig6C)
  - 全量数据上选出的终案20题(部署集) 构成 4/1/5/10 + 逐题清单 (供 Table A.1)
所有随机与CV协议固定：outer=inner=StratifiedKFold(5, shuffle, seed=42)。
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
os.makedirs(OUT, exist_ok=True)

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
    """内层前向贪心：每步用内层5折LR的OOF-AUC挑选当前最优题项，直到k个。"""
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

def nested_with_freq(sel_fn, k=20):
    """嵌套CV：内层选特征，外层held-out评估；同时记录每外层折的选择，供频率图。"""
    preds = np.zeros(N); outer_sels = []
    for tr, te in outer.split(X4, y):
        Xtr, Xte = X4[tr], X4[te]
        sel = sel_fn(Xtr, y[tr], k)
        outer_sels.append(sel)
        Xs = StandardScaler().fit_transform(np.nan_to_num(Xtr[:, sel]))
        lr = LogisticRegression(max_iter=1000).fit(Xs, y[tr])
        Xte_s = StandardScaler().fit_transform(np.nan_to_num(Xte[:, sel]))
        preds[te] = lr.predict_proba(Xte_s)[:, 1]
    return roc_auc_score(y, preds), outer_sels

print("=== 嵌套CV（内层选、外层held-out，杜绝同折乐观）===")
auc_full, _ = nested_with_freq(lambda X, yy, k: list(range(X.shape[1])))
print("  全集91题 LR 嵌套CV AUC = %.4f" % auc_full)
auc_fwd, outer_sels = nested_with_freq(fwd_greedy_idx, 20)
print("  前向贪心top20 嵌套CV AUC = %.4f" % auc_fwd)

# 每外层折选择频率（题项视角）
from collections import Counter
cnt = Counter()
for sel in outer_sels:
    for i in sel: cnt[i] += 1
freq_rows = [{"item": feat_names[i], "view": next(v for v in views if feat_names[i].startswith(v)),
              "outer_freq": cnt[i]} for i in cnt]
freq_df = pd.DataFrame(freq_rows).sort_values("outer_freq", ascending=False).reset_index(drop=True)
in_all5 = int((freq_df["outer_freq"] == 5).sum())
print("  外层折中出现于全部5折的题项数 = %d" % in_all5)
print("  出现>=4折的题项数 = %d" % int((freq_df["outer_freq"] >= 4).sum()))

# 全量数据选终案20题（部署集）
sel_full = fwd_greedy_idx(X4, y, 20)
final_items = [feat_names[i] for i in sel_full]
comp = {v: sum(1 for it in final_items if it.startswith(v)) for v in views}
print("\n  终案20题(全量选) 构成=%s" % comp)
print("  题项:", final_items)
# 标记部署集题项
freq_df["in_final"] = freq_df["item"].isin(final_items).astype(int)
freq_df.to_csv(os.path.join(OUT, "shortform_forward_freq.csv"), index=False)
print("  saved shortform_forward_freq.csv (n_items_with_freq=%d)" % len(freq_df))

# 同折OOF(乐观)对照
p = np.zeros(N)
for tr, te in outer.split(X4, y):
    Xs = StandardScaler().fit_transform(np.nan_to_num(X4[tr][:, sel_full]))
    lr = LogisticRegression(max_iter=1000).fit(Xs, y[tr])
    Xte = StandardScaler().fit_transform(np.nan_to_num(X4[te][:, sel_full]))
    p[te] = lr.predict_proba(Xte)[:, 1]
print("\n  （对照）同折OOF AUC(乐观, 量化选择偏倚) = %.4f" % roc_auc_score(y, p))
print("  乐观偏倚 = %.4f" % (roc_auc_score(y, p) - auc_fwd))

# 终端打印 Table A.1 所需清单（终案20题 + 各题外层频率）
print("\n=== Table A.1 终案20题清单 ===")
for it in final_items:
    v = next(vv for vv in views if it.startswith(vv))
    print("  %-7s %-7s outer_freq=%d" % (it, v, cnt[feat_names.index(it)]))

# 落盘关键数
summary = {"auc_full_nested": float(auc_full), "auc_fwd_nested": float(auc_fwd),
           "auc_samefold_optimistic": float(roc_auc_score(y, p)),
           "optimism_bias": float(roc_auc_score(y, p) - auc_fwd),
           "composition": comp, "final_items": final_items,
           "in_all5_outer_folds": in_all5,
           "ge4_outer_folds": int((freq_df["outer_freq"] >= 4).sum())}
with open(os.path.join(OUT, "shortform_final_summary.json"), "w", encoding="utf-8") as f:
    import json
    json.dump(summary, f, ensure_ascii=False, indent=2)
print("\n  saved shortform_final_summary.json")
