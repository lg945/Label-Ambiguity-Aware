# -*- coding: utf-8 -*-
"""Render the view-combination figure (2-panel): AUC + subthreshold recovery.
Reads analysis/out/view_combos.csv. publication-style composite (full width)."""
import os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = r"C:\Users\abcli\WorkBuddy\ci_cs_paper" if False else r"C:\Users\abcli\WorkBuddy\sci_cs_paper"
OUT = os.path.join(ROOT, "analysis", "out")
FIG = os.path.join(ROOT, "analysis", "figures")
df = pd.read_csv(os.path.join(OUT, "view_combos.csv"))
n_ref = int(df["recover_ref84"].max())  # reference subgroup size (= all-4 recovery)

C = {"blue":"#0072B2","orange":"#E69F00","green":"#009E73","red":"#D55E00",
     "purple":"#CC79A7","grey":"#999999"}
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,
    "axes.spines.top":False,"axes.spines.right":False,
    "figure.dpi":300,"savefig.dpi":300})

def is_sas(name): return "SAS" in name.split("+")
def marker_color(name):
    if name == "CDRISC+APNI+EPQ+SAS": return C["blue"]
    if name == "SAS": return C["red"]
    return C["orange"] if is_sas(name) else C["grey"]

d = df.sort_values("auc")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.0, 5.2))
# Panel A: AUC
yv = np.arange(len(d))
for i, (_, row) in enumerate(d.iterrows()):
    a1.barh(i, row["auc"], color=marker_color(row["combo"]), edgecolor="white", linewidth=0.5)
a1.set_yticks(yv); a1.set_yticklabels(d["combo"], fontsize=8)
a1.set_xlim(0.74, 0.96); a1.set_xlabel("Out-of-fold AUC")
a1.set_title("A. Discrimination by view combination", fontsize=11, weight="bold")
a1.axvline(0.9193, color=C["red"], ls=":", lw=1.2)
a1.text(0.9193, len(d)-0.5, " SAS-only", color=C["red"], fontsize=8, va="center")

# Panel B: recovery fraction
d2 = df.sort_values("recover_frac")
yv2 = np.arange(len(d2))
for i, (_, row) in enumerate(d2.iterrows()):
    frac = row["recover_frac"]
    a2.barh(i, frac, color=marker_color(row["combo"]), edgecolor="white", linewidth=0.5)
    a2.text(frac+0.01, i, "%d/%d"%(row["recover_ref84"], n_ref), va="center", fontsize=7, color="#333")
a2.set_yticks(yv2); a2.set_yticklabels(d2["combo"], fontsize=8)
a2.set_xlim(0, 1.12); a2.set_xlabel("Fraction of reference\ndouble-subthreshold cases recovered")
a2.set_title("B. Subthreshold recovery by view combination", fontsize=11, weight="bold")
a2.axvline(0.55, color=C["red"], ls=":", lw=1.2)
a2.text(0.55, len(d2)-0.5, " SAS-only", color=C["red"], fontsize=8, va="center")

# legend
from matplotlib.patches import Patch
leg = [Patch(color=C["blue"],label="All four views (proposed inputs)"),
       Patch(color=C["red"],label="SAS only"),
       Patch(color=C["orange"],label="SAS + other view(s)"),
       Patch(color=C["grey"],label="No SAS (other views only)")]
fig.legend(handles=leg, loc="lower center", ncol=4, fontsize=8.5, framealpha=0.9,
           bbox_to_anchor=(0.5, -0.02))
plt.tight_layout(rect=[0, 0.05, 1, 1])
fig.savefig(os.path.join(FIG, "fig_viewcombos.png"), bbox_inches="tight")
fig.savefig(os.path.join(FIG, "fig_viewcombos.pdf"), bbox_inches="tight")
print("saved fig_viewcombos.png/.pdf")
