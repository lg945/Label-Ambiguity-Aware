# -*- coding: utf-8 -*-
"""Gender-stratified robustness for P1.
Reuses the headline ensemble OOF soft probabilities (analysis/out/oof.npz, key 'soft'),
which reproduce the manuscript five-fold AUC (~0.941). We only stratify by sex (Q3),
introducing NO new model or CV protocol. Outputs analysis/out/gender_robustness.json.
Definitions match the manuscript:
  y = SDSbz >= 53
  double-subthreshold (n=84): SDSbz<53 AND SASbz<50 AND ensemble risk in top 10%
  of that (SDS-neg & SAS-neg) subpopulation (pooled threshold, not per-sex).
"""
import os, json, numpy as np, openpyxl, pandas as pd
from sklearn.metrics import roc_auc_score, brier_score_loss

ROOT = r"C:\Users\abcli\WorkBuddy\sci_cs_paper"
OUT = os.path.join(ROOT, "analysis", "out")
rng = np.random.default_rng(42)

# ---- load OOF headline probabilities ----
d = np.load(os.path.join(OUT, "oof.npz"))
idx = d["idx"]; soft = d["soft"]
order = np.argsort(idx)
idx = idx[order]; soft = soft[order]        # now aligned to dataframe row order 0..N-1

# ---- load raw data for Q3 (gender), SDSbz, SASbz ----
wb = openpyxl.load_workbook(os.path.join(ROOT, "data", "梦美.xlsx"), read_only=True, data_only=True)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
header = [("" if c is None else str(c)) for c in rows[0]]
df = pd.DataFrame(rows[1:], columns=header)
def num(c): return pd.to_numeric(df[c], errors="coerce")
sds = num("SDSbz").values; sas = num("SASbz").values
sex = num("Q3").values                      # 1=male, 2=female
y = (sds >= 53).astype(int)

assert len(y) == len(soft) == 1498, (len(y), len(soft))

def boot_auc(yy, pp, n=2000):
    aucs = []
    ny = len(yy)
    for _ in range(n):
        b = rng.integers(0, ny, ny)
        if yy[b].sum() == 0 or yy[b].sum() == ny:
            continue
        aucs.append(roc_auc_score(yy[b], pp[b]))
    lo, hi = np.percentile(aucs, [2.5, 97.5])
    return float(lo), float(hi)

res = {}
res["overall_auc"] = float(roc_auc_score(y, soft))   # sanity vs 0.941

groups = {"male": sex == 1, "female": sex == 2}
res["by_sex"] = {}
for g, m in groups.items():
    yy = y[m]; pp = soft[m]
    lo, hi = boot_auc(yy, pp)
    res["by_sex"][g] = {
        "n": int(m.sum()),
        "dep_rate": float(yy.mean()),
        "n_dep": int(yy.sum()),
        "auc": float(roc_auc_score(yy, pp)),
        "auc_95ci": [round(lo, 4), round(hi, 4)],
        "brier_calibrated": float(brier_score_loss(yy, pp)),
    }

# ---- double-subthreshold group (pooled top-10% threshold, match manuscript) ----
neg = (sds < 53) & (sas < 50)
thr = np.quantile(soft[neg], 0.90)
flag = neg & (soft >= thr)
res["double_subthreshold"] = {
    "definition": "SDSbz<53 & SASbz<50 & ensemble risk >= 90th pct of that subpop (pooled)",
    "threshold": float(thr),
    "n_total": int(flag.sum()),
    "male": int((flag & (sex == 1)).sum()),
    "female": int((flag & (sex == 2)).sum()),
    # base share of each sex in the eligible (screen-negative) pool, for fairness reference
    "eligible_pool_n": int(neg.sum()),
    "eligible_male": int((neg & (sex == 1)).sum()),
    "eligible_female": int((neg & (sex == 2)).sum()),
    # flag rate within each sex's eligible pool
    "flag_rate_male": float((flag & (sex == 1)).sum() / max(1, (neg & (sex == 1)).sum())),
    "flag_rate_female": float((flag & (sex == 2)).sum() / max(1, (neg & (sex == 2)).sum())),
}

with open(os.path.join(OUT, "gender_robustness.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)

print(json.dumps(res, ensure_ascii=False, indent=2))
