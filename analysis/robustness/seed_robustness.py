# -*- coding: utf-8 -*-
"""种子稳健性（R2 收口实验）。

仅复刻 c1_ext.py 中"本文模型"的软标签 stacking 构造：
  p_oof  : RF(300) 的 OOF 概率（教师软标签）
  hard_oof: stacking_clf(RF+LR->LR) 的 OOF 概率
  soft_oof: stacking_reg(RF+LR->LR) 在 p_oof 上训练的 OOF 概率  <- Table 1 的 0.941

把原脚本里写死的 random_state=42 换成 10 个种子循环，
报 roc_auc_score(y, soft_oof) 的 mean / SD / min / max / 逐种子值。
不重算 c1_ext.py 的其它分析（校准/SHAP/DCA 等），保持最小改动。
"""
import os, json
import numpy as np, pandas as pd
import openpyxl
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import (RandomForestClassifier, RandomForestRegressor,
                              StackingClassifier, StackingRegressor)
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score

ROOT = r"C:\Users\abcli\WorkBuddy\sci_cs_paper"
DATA = os.path.join(ROOT, "data", "梦美.xlsx")
OUT  = os.path.join(ROOT, "analysis", "out")
os.makedirs(OUT, exist_ok=True)

# ---------- 读数据（与 c1_ext 完全一致） ----------
wb = openpyxl.load_workbook(DATA, read_only=True, data_only=True)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
header = [("" if c is None else str(c)) for c in rows[0]]
df = pd.DataFrame(rows[1:], columns=header)
def num(c): return pd.to_numeric(df[c], errors="coerce")

y = (num("SDSbz") >= 53).astype(int).values
N = len(y)

cdrisc = ["CDRISC%d"%i for i in range(1,26)]
apni   = ["APNI%d"%i for i in range(1,23)]
epq    = ["EPQ%d"%i for i in range(1,25)]
sas    = ["SAS%d"%i for i in range(1,21)]
views = {"CDRISC":cdrisc, "APNI":apni, "EPQ":epq, "SAS":sas}
def colmat(cols): return np.column_stack([num(c).fillna(num(c).median()).values for c in cols]).astype(float)
X4 = np.hstack([colmat(c) for c in views.values()]).astype(float)
Xs = StandardScaler().fit_transform(np.nan_to_num(X4))
print("N=%d dep_rate=%.3f  X4=%s" % (N, y.mean(), X4.shape))

def clip01(a): return np.clip(a, 0, 1)

def build_soft_oof(seed):
    np.random.seed(seed)
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    # p_oof: RF(300) OOF
    base = RandomForestClassifier(n_estimators=300, random_state=seed)
    p_oof = np.zeros(N)
    for tr, te in skf.split(Xs, y):
        base.fit(Xs[tr], y[tr]); p_oof[te] = base.predict_proba(Xs[te])[:,1]
    # hard_oof + soft_oof
    hard_oof, soft_oof = np.zeros(N), np.zeros(N)
    for tr, te in skf.split(Xs, y):
        mh = StackingClassifier(
                estimators=[("rf", RandomForestClassifier(n_estimators=300, random_state=seed)),
                            ("lr", LogisticRegression(max_iter=1000))],
                final_estimator=LogisticRegression(max_iter=1000), passthrough=False)
        mh.fit(Xs[tr], y[tr]); hard_oof[te] = mh.predict_proba(Xs[te])[:,1]
        msd = StackingRegressor(
                estimators=[("rf", RandomForestRegressor(n_estimators=300, random_state=seed)),
                            ("lr", LinearRegression())],
                final_estimator=LinearRegression(), passthrough=False)
        msd.fit(Xs[tr], p_oof[tr]); soft_oof[te] = clip01(msd.predict(Xs[te]))
    return p_oof, hard_oof, soft_oof

SEEDS = [42, 0, 1, 2, 3, 4, 5, 6, 7, 8]   # 10 个种子
import gc
PARTIAL = os.path.join(OUT, "seed_robustness_partial.json")

# ---------- 可续跑：读取已完成的种子 ----------
done = {}
if os.path.exists(PARTIAL):
    try:
        done = {int(k): v for k, v in json.load(open(PARTIAL, encoding="utf-8")).items()}
    except Exception:
        done = {}

print("\n=== 种子稳健性：本文软标签模型 AUC ===")
print("已完成种子: %s" % sorted(done.keys()))
for s in SEEDS:
    if s in done:
        print("  seed=%-3d  (skip, done) soft=%.4f" % (s, done[s]["auc_soft"]))
        continue
    _, hard, soft = build_soft_oof(s)
    auc_s = float(roc_auc_score(y, soft))
    auc_h = float(roc_auc_score(y, hard))
    done[s] = {"auc_soft": auc_s, "auc_hard": auc_h}
    print("  seed=%-3d  soft_oof AUC=%.4f  hard_oof AUC=%.4f" % (s, auc_s, auc_h))
    # 每种子后立即落盘 + 释放内存
    json.dump({str(k): v for k, v in done.items()}, open(PARTIAL, "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    del hard, soft; gc.collect()

# 若尚未凑齐 10 个种子，退出（下次续跑）
if not all(s in done for s in SEEDS):
    print("\n[部分完成] 已存 %d/%d 种子到 %s，请重跑续算。" % (len(done), len(SEEDS), PARTIAL))
    raise SystemExit(0)

res = [{"seed": s, "auc_soft": done[s]["auc_soft"], "auc_hard": done[s]["auc_hard"]} for s in SEEDS]
aucs = np.array([r["auc_soft"] for r in res])
out = {
    "seeds": SEEDS,
    "auc_soft_per_seed": {str(r["seed"]): r["auc_soft"] for r in res},
    "mean": float(aucs.mean()),
    "sd": float(aucs.std(ddof=1)),
    "min": float(aucs.min()),
    "max": float(aucs.max()),
    "range": [float(aucs.min()), float(aucs.max())],
    "seed42_auc": float(aucs[0]),
}
print("\nMEAN=%.4f  SD=%.4f  MIN=%.4f  MAX=%.4f  RANGE=[%.4f, %.4f]" % (
    out["mean"], out["sd"], out["min"], out["max"], out["min"], out["max"]))
print("seed=42 AUC=%.4f (应复现 Table 1 的 0.941)" % out["seed42_auc"])
with open(os.path.join(OUT, "seed_robustness.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("saved analysis/out/seed_robustness.json")
