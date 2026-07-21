# -*- coding: utf-8 -*-
"""Refresh the top-decile sensitivity for the double-subthreshold subgroup
under the CURRENT canonical definition (soft_oof from oof.npz, n=84 at 0.10).
Sweeps the risk-percentile threshold across 5/10/15/20% and checks whether the
'elevated across domains' property and the multi-view recovery advantage are
robust to the (pragmatic) choice of 10%.
Output: analysis/out/subthreshold_sensitivity.csv (refreshed, n=84 basis).
"""
import os, numpy as np, pandas as pd, openpyxl
ROOT = r"C:\Users\abcli\WorkBuddy\sci_cs_paper"
DATA = os.path.join(ROOT, "data", "梦美.xlsx")
OUT  = os.path.join(ROOT, "analysis", "out")

# raw scale scores
wb = openpyxl.load_workbook(DATA, read_only=True, data_only=True)
ws = wb.worksheets[0]; rows = list(ws.iter_rows(values_only=True))
header = [("" if c is None else str(c)) for c in rows[0]]
df = pd.DataFrame(rows[1:], columns=header)
def num(c): return pd.to_numeric(df[c], errors="coerce")
sds = num("SDSbz").values; sas = num("SASbz").values
cdrisc_tot = num("CDRISCzf").values if "CDRISCzf" in header else None
y = (sds >= 53).astype(int)
below_both = (y == 0) & (sas < 50)

# canonical soft label + SAS oof from main pipeline
oof = np.load(os.path.join(OUT, "oof.npz"))
order = np.argsort(oof["idx"])
soft = oof["soft"][order]
psas = oof["psas"][order]

recs = []
for q in [0.05, 0.10, 0.15, 0.20]:
    thr = np.quantile(soft[below_both], 1 - q)
    flag = below_both & (soft >= thr)
    n = int(flag.sum())
    # SAS-only recovery at the same operating point (its own top-q among below_both)
    thr_sas = np.quantile(psas[below_both], 1 - q)
    sas_flag = below_both & (psas >= thr_sas)
    both = int((flag & sas_flag).sum())
    recs.append(dict(
        quantile=q, flagged_n=n,
        SDSbz_mean=round(float(sds[flag].mean()), 2),
        SASbz_mean=round(float(sas[flag].mean()), 2),
        SDSbz_mean_other_negatives=round(float(sds[(y==0) & ~flag].mean()), 2),
        SAS_only_recovered=both,
        SAS_only_recovery_frac=round(both / n, 3),
    ))
out = pd.DataFrame(recs)
out.to_csv(os.path.join(OUT, "subthreshold_sensitivity.csv"), index=False)
print(out.to_string(index=False))
print("\nbelow_both total:", int(below_both.sum()))
