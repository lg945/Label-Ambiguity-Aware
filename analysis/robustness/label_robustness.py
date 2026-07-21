# -*- coding: utf-8 -*-
"""Label-robustness sensitivity analysis for P1.

Question: is the "double-subthreshold" gray-zone subgroup sensitive to WHICH
single clinical scale we use as the 'normal' reference? We define three
reference anchors and, for each, flag the top-decile ensemble-risk students
among those negative on that anchor, then measure Jaccard overlap of the
flagged sets. High overlap => the surfaced subgroup is robust to the choice
of reference scale (i.e., the framework is not an artifact of the SDS cutoff).

Anchor A (SDS>=53) is the paper's primary reference. Anchors B (SAS>=50) and
C (composite >=2 of four indicators) are alternatives. The ensemble risk
(soft_oof) is identical across all three, so any difference isolates the
effect of the reference-cutoff choice on who gets flagged.

Outputs: analysis/out/label_robustness.json
"""
import os, json
import numpy as np, pandas as pd
import openpyxl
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

sdsbz = num("SDSbz").values
sasbz = num("SASbz").values
cdrisc = ["CDRISC%d"%i for i in range(1,26)]
epq    = ["EPQ%d"%i for i in range(1,25)]
cd_total = np.column_stack([num(c).fillna(num(c).median()).values for c in cdrisc]).sum(1)
ep_total = np.column_stack([num(c).fillna(num(c).median()).values for c in epq]).sum(1)
q25_cd = np.percentile(cd_total, 25)   # low resilience
q75_ep = np.percentile(ep_total, 75)   # high neuroticism

oof = np.load(os.path.join(OUT, "oof.npz"))
order = np.argsort(oof["idx"])
soft_oof = oof["soft"][order]

anchors = {
    "SDS>=53": sdsbz >= 53,
    "SAS>=50": sasbz >= 50,
    "Composite>=2": (
        (sdsbz >= 53).astype(int) + (sasbz >= 50).astype(int)
        + (cd_total <= q25_cd).astype(int) + (ep_total >= q75_ep).astype(int)
    ) >= 2,
}

def subgroup(anchor):
    neg = ~anchor
    thr = np.quantile(soft_oof[neg], 0.90)
    return neg & (soft_oof >= thr)

base = subgroup(anchors["SDS>=53"])
res = {}
for name, a in anchors.items():
    sg = subgroup(a)
    union = base | sg
    jac = float((base & sg).sum() / union.sum()) if union.sum() else 0.0
    res[name] = {
        "prevalence": int(a.sum()),
        "n_subgroup": int(sg.sum()),
        "jaccard_vs_SDS": jac,
        "auc_ensemble_vs_anchor": float(roc_auc_score(a.astype(int), soft_oof)),
    }
    print("%-14s prev=%4d  subgroup=%3d  Jaccard(vs SDS)=%.3f  AUC(ens vs anchor)=%.4f"
          % (name, a.sum(), sg.sum(), jac, res[name]["auc_ensemble_vs_anchor"]))

with open(os.path.join(OUT, "label_robustness.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print("saved label_robustness.json")
