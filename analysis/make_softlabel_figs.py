# -*- coding: utf-8 -*-
"""P1 soft-label theoretical-validation figures (manuscript Fig 9).

Panel A: SDS standard score vs cross-view soft label, showing the smooth
         transition through the SDS=53 cutoff (the hard label is a step there).
Panel B: label-distribution comparison -- the continuous soft label (histogram)
         versus the binary hard label (two Dirac masses at 0 and 1).
"""
import os, warnings
import numpy as np, pandas as pd
import openpyxl
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

warnings.filterwarnings("ignore")
ROOT = r"C:\Users\abcli\WorkBuddy\sci_cs_paper"
DATA = os.path.join(ROOT, "data", "梦美.xlsx")
OUT  = os.path.join(ROOT, "analysis", "out")
FIG  = os.path.join(ROOT, "analysis", "figures")
CUT = 53
BAND_LO, BAND_HI = 48, 55

C = {"blue":"#1f4e79", "red":"#c0392b", "grey":"#7f8c8d", "orange":"#e67e22"}

# ---- load ----
wb = openpyxl.load_workbook(DATA, read_only=True, data_only=True)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
hdr = [("" if c is None else str(c)) for c in rows[0]]
df = pd.DataFrame(rows[1:], columns=hdr)
def num(c): return pd.to_numeric(df[c], errors="coerce").values
sds = num("SDSbz"); sas = num("SASbz")
soft = np.load(os.path.join(OUT, "oof_p_oof.npy"))   # cross-view teacher OOF = soft label
y_hard = (sds >= CUT).astype(int)
assert len(soft) == len(sds) == len(y_hard)

# ---- figure ----
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.8, 4.6))

# Panel A: SDS vs soft, smooth transition through cutoff
order = np.argsort(sds)
xs = sds[order]; ys = soft[order]
a1.scatter(sds, soft, s=10, c=C["grey"], alpha=0.25, edgecolors="none", zorder=1)
# rolling mean with a wide, robust window to show the smooth trend
w = 151
rm = np.zeros_like(ys, dtype=float)
for i in range(len(ys)):
    lo = max(0, i - w//2); hi = min(len(ys), i + w//2 + 1)
    rm[i] = np.median(ys[lo:hi])
a1.plot(xs, rm, color=C["blue"], lw=2.2, zorder=3,
        label="Median trend (window = %d)" % w)
a1.axvspan(BAND_LO, BAND_HI, color=C["red"], alpha=0.08, zorder=0)
a1.axvline(CUT, color=C["red"], ls="--", lw=1.4, zorder=2)
a1.text(CUT+0.4, 0.04, "SDS cutoff = 53", color=C["red"], fontsize=9)
a1.set_xlabel("SDS standard score"); a1.set_ylabel("Cross-view soft label")
a1.set_xlim(sds.min(), sds.max()); a1.set_ylim(-0.02, 1.02)
a1.legend(loc="upper right", fontsize=8.5, framealpha=0.9)
a1.text(0.02, 0.98, "(a)", transform=a1.transAxes, fontsize=11, weight="bold",
        va="top", ha="left", bbox=dict(fc="white", ec="none", alpha=0.75, pad=2))

# Panel B: hard (binary) vs soft (continuous) distributions
counts, edges = np.histogram(soft, bins=30, range=(0, 1), density=True)
centers = 0.5 * (edges[:-1] + edges[1:])
a2.bar(centers, counts, width=1/30, color=C["blue"], alpha=0.55,
       edgecolor="white", linewidth=0.3, zorder=1, label="Soft label (continuous)")
n0 = int((y_hard == 0).sum()); n1 = int((y_hard == 1).sum()); N = n0 + n1
hmax = counts.max()
stem0 = hmax
stem1 = hmax * (n1 / n0)
a2.stem([0.0], [stem0], linefmt="r-", markerfmt="ro", basefmt=" ",
        label="Hard label = 0 (n=%d)" % n0)
a2.stem([1.0], [stem1], linefmt="r-", markerfmt="ro", basefmt=" ",
        label="Hard label = 1 (n=%d)" % n1)
a2.set_xlabel("Label value"); a2.set_ylabel("Density")
a2.set_xlim(-0.08, 1.08); a2.set_ylim(0, hmax * 1.15)
a2.legend(loc="upper center", fontsize=8.5, framealpha=0.9)
a2.text(0.02, 0.98, "(b)", transform=a2.transAxes, fontsize=11, weight="bold",
        va="top", ha="left", bbox=dict(fc="white", ec="none", alpha=0.75, pad=2))

plt.tight_layout()
os.makedirs(FIG, exist_ok=True)
fig.savefig(os.path.join(FIG, "fig9_softlabel.png"), dpi=300, bbox_inches="tight")
fig.savefig(os.path.join(FIG, "fig9_softlabel.pdf"), bbox_inches="tight")
# standalone panels for editorial re-layout
for ax, suf, (w, h) in ((a1, "A", (6.2, 4.6)), (a2, "B", (6.2, 4.6))):
    ax.remove()
    f = plt.figure(figsize=(w, h))
    ax.figure = f
    ax.set_position([0.12, 0.12, 0.82, 0.82])
    f.add_axes(ax)
    f.savefig(os.path.join(FIG, "fig9_softlabel_" + suf + ".png"), dpi=300, bbox_inches="tight")
    f.savefig(os.path.join(FIG, "fig9_softlabel_" + suf + ".pdf"), bbox_inches="tight")
    plt.close(f)
plt.close(fig)
print("fig9_softlabel written; soft range [%.3f,%.3f] mean=%.3f" %
      (soft.min(), soft.max(), soft.mean()))
