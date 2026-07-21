# -*- coding: utf-8 -*-
"""P1 supplementary: all 2^4-1 = 15 view combinations.
Answers: "anxiety dominates, but do the other views contribute?"
Two metrics per combo:
  (a) OOF AUC (discrimination)
  (b) subthreshold-recovery: of the reference 84 double-subthreshold students
      (top-decile ensemble risk among SDS<53 & SAS<50), how many does THIS
      combo's own top-decile operating point catch?  -> shows where the
      non-anxiety views actually earn their keep.
Outputs: analysis/out/view_combos.csv + view_combos.json
"""
import os, json, itertools
import numpy as np, pandas as pd
import openpyxl
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
import warnings as _w; _w.filterwarnings("ignore")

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
sasbz = num("SASbz").values
below_both = (y == 0) & (sasbz < 50)

cdrisc = ["CDRISC%d"%i for i in range(1,26)]
apni   = ["APNI%d"%i for i in range(1,23)]
epq    = ["EPQ%d"%i for i in range(1,25)]
sas    = ["SAS%d"%i for i in range(1,21)]
views = {"CDRISC":cdrisc, "APNI":apni, "EPQ":epq, "SAS":sas}
def colmat(cols): return np.column_stack([num(c).fillna(num(c).median()).values for c in cols]).astype(float)
# Use the SAME preprocessing as the main c1_ext pipeline (StandardScaler after
# NaN->0) so that single-view AUCs here match Table 1 in the manuscript.
X4_all = np.hstack([colmat(c) for c in views.values()]).astype(float)
Xs_all = StandardScaler().fit_transform(np.nan_to_num(X4_all))
_col_names_all = sum(views.values(), [])
def _colidx(cols): return [_col_names_all.index(c) for c in cols]
Xview = {v: Xs_all[:, _colidx(c)] for v, c in views.items()}

skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
def oof_prob(Xmat):
    prob = np.zeros(N)
    for tr, te in skf.split(Xmat, y):
        rf = RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=-1)
        rf.fit(Xmat[tr], y[tr])
        prob[te] = rf.predict_proba(Xmat[te])[:, 1]
    return prob

# reference subgroup = top-decile of the CANONICAL soft-label ensemble risk
# (soft_oof from the main c1_ext pipeline; identical to make_assets.py Fig.4 / Fig.5A).
# This makes the reference size n = 84, exactly matching the main manuscript
# (the previous all-four hard-label RF gave n = 85 and broke consistency).
oof = np.load(os.path.join(OUT, "oof.npz"))
_oorder = np.argsort(oof["idx"])
soft_oof = oof["soft"][_oorder]
sas_oof = oof["psas"][_oorder]
thr_ref = np.quantile(soft_oof[below_both], 0.90)
ref_flag = below_both & (soft_oof >= thr_ref)
n_ref = int(ref_flag.sum())
print("reference double-subthreshold n =", n_ref)

names = list(views.keys())
results = []
probs = {}
for r in range(1, len(names)+1):
    for combo in itertools.combinations(names, r):
        # For the SAS-only combo, reuse the MAIN pipeline's SAS single-view OOF
        # (psas) so its AUC (0.922) and recovery (47/84) match Table 1 and
        # sas_defense.json exactly, instead of training a second SAS model.
        if combo == ("SAS",):
            p = sas_oof
        else:
            Xc = np.hstack([Xview[v] for v in combo])
            p = oof_prob(Xc)
        auc = roc_auc_score(y, p)
        # this combo's own top-decile within below_both
        thr = np.quantile(p[below_both], 0.90)
        this_flag = below_both & (p >= thr)
        recovered = int((this_flag & ref_flag).sum())
        name = "+".join(combo)
        results.append({"combo": name, "n_views": len(combo),
                        "auc": round(auc,4),
                        "recover_ref84": recovered,
                        "recover_frac": round(recovered/n_ref,3)})
        probs[name] = (auc, recovered)
results.sort(key=lambda t: -t["auc"])

print("\n=== 15 VIEW COMBINATIONS (sorted by AUC) ===")
for row in results:
    print("  %-22s AUC=%.4f  recover=%2d/%-2d (%.2f)" %
          (row["combo"], row["auc"], row["recover_ref84"], n_ref, row["recover_frac"]))

auc_map = {row["combo"]: row["auc"] for row in results}
all4 = auc_map["CDRISC+APNI+EPQ+SAS"]
sas_auc = auc_map["SAS"]
print("\n=== LEAVE-ONE-OUT (drop one view from all-four) ===")
loo = {}
for v in names:
    dropname = "+".join([x for x in names if x != v])
    d = all4 - auc_map[dropname]; loo[v] = round(d,4)
    print("  drop %-7s -> DeltaAUC = %+.4f" % (v, d))

print("\n=== INCREMENTAL over SAS-only (AUC) ===")
inc = {}
for v in ["CDRISC","APNI","EPQ"]:
    pair = "+".join(sorted(["SAS",v]))
    g = auc_map[pair] - sas_auc; inc[v] = round(g,4)
    print("  SAS+%-7s = %.4f  (+%.4f over SAS %.4f)" % (v, auc_map[pair], g, sas_auc))

pd.DataFrame(results).to_csv(os.path.join(OUT,"view_combos.csv"), index=False)
summary = {
 "reference_subgroup_n": n_ref,
 "all15": {row["combo"]: {"auc": row["auc"], "recover": row["recover_ref84"]} for row in results},
 "leave_one_out_delta": loo,
 "all4_auc": round(all4,4), "sas_only_auc": round(sas_auc,4),
 "sas_incremental_auc": inc,
}
with open(os.path.join(OUT,"view_combos.json"),"w",encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
print("\nsaved view_combos.csv / view_combos.json")
