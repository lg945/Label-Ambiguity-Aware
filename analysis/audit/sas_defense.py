# -*- coding: utf-8 -*-
"""Empirical rebuttal to the 'SAS dominates, so why ensemble?' objection.

Reproduces the c1_ext pipeline (same data, seed=42) to obtain OOF predictions,
then asks: if we used the SAS single-view model ALONE as the campus screener
at the same top-decile operating point (among SDS-negative), how many of the
91 double-subthreshold students would it recover?

Findings are saved to analysis/out/sas_defense.json.
"""
import os, json
import numpy as np, pandas as pd, openpyxl
from sklearn.preprocessing import StandardScaler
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

sas = ["SAS%d"%i for i in range(1,21)]
apni = ["APNI%d"%i for i in range(1,23)]
cdrisc = ["CDRISC%d"%i for i in range(1,26)]
epq = ["EPQ%d"%i for i in range(1,25)]
def colmat(cols): return np.column_stack([num(c).fillna(num(c).median()).values for c in cols]).astype(float)
Xs = StandardScaler().fit_transform(np.nan_to_num(np.hstack([colmat(c) for c in [cdrisc,apni,epq,sas]])))

oof = np.load(os.path.join(OUT, "oof.npz")); order = np.argsort(oof["idx"])
soft = oof["soft"][order]; sas_oof = oof["psas"][order]

neg = y == 0
sasbz = num("SASbz").values
# true double-subthreshold = SDS-negative AND below the SAS clinical cutoff (50),
# then top 10% by ensemble risk within that population
below_both = neg & (sasbz < 50)
thr = np.quantile(soft[below_both], 0.90)
flagged = below_both & (soft >= thr)
n_flag = int(flagged.sum())

# SAS-only single-view model used at the SAME top-decile operating point
sas_thr = np.quantile(sas_oof[below_both], 0.90)
sas_flagged = below_both & (sas_oof >= sas_thr)
overlap = int((flagged & sas_flagged).sum())
missed = n_flag - overlap
recall = overlap / n_flag

# by construction the double-subthreshold subgroup is below the clinical SAS cutoff (50)
below_sas_clinical = int((flagged & (sasbz < 50)).sum())

mean_sas_in_flag = float(sas_oof[flagged].mean())
mean_sas_in_neg = float(sas_oof[below_both].mean())

res = {
    "n_double_subthreshold": n_flag,
    "all_below_sas_clinical_cutoff": below_sas_clinical == n_flag,
    "n_below_sas_clinical_cutoff": below_sas_clinical,
    "n_below_both_total": int(below_both.sum()),
    "sas_only_topdecile_recovered": overlap,
    "sas_only_topdecile_missed": missed,
    "sas_only_recall": round(recall, 3),
    "mean_sas_model_prob_in_flagged": round(mean_sas_in_flag, 3),
    "mean_sas_model_prob_in_below_both": round(mean_sas_in_neg, 3),
}
with open(os.path.join(OUT, "sas_defense.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False, indent=2))
