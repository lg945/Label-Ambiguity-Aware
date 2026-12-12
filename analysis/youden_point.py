"""Recompute the Youden-point sensitivity/specificity claimed in the abstract.

The abstract states "sensitivity 0.92 and specificity 0.82 at the Youden point"
but no script in analysis/ ever computed it. This script recomputes it from:
  - gold label  y = 1{SDSbz >= 53}   (data/梦美.xlsx)
  - out-of-fold probabilities       (analysis/out/oof.npz / oof_p_oof.npy)

It first identifies which stored vector is the proposed (soft-label stacking)
model by checking its AUC against 0.941, then reports the Youden operating point.
"""
import os
import re
import zipfile
import xml.etree.ElementTree as ET

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = os.path.join(ROOT, "data", "梦美.xlsx")

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def _col_letters(ref):
    return re.match(r"([A-Z]+)", ref).group(1)


def read_xlsx_cols(path):
    """Minimal xlsx reader -> (header_index, rows_of_values). No pandas needed."""
    z = zipfile.ZipFile(path)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        sroot = ET.fromstring(z.read("xl/sharedStrings.xml"))
        for si in sroot.iter(NS + "si"):
            shared.append("".join(t.text or "" for t in si.iter(NS + "t")))
    sroot = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in sroot.iter(NS + "row"):
        cells = {}
        for c in row.iter(NS + "c"):
            ref = c.get("r")
            t = c.get("t")
            v = c.find(NS + "v")
            isel = c.find(NS + "is")
            if t == "s" and v is not None:
                val = shared[int(v.text)]
            elif t == "inlineStr" and isel is not None:
                val = "".join(x.text or "" for x in isel.iter(NS + "t"))
            elif v is not None:
                val = v.text
            else:
                val = None
            cells[_col_letters(ref)] = val
        rows.append(cells)
    return rows


def to_num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return np.nan


def auc(y, s):
    order = np.argsort(s, kind="mergesort")
    y = np.asarray(y)[order]
    s = np.asarray(s)[order]
    n1 = float(y.sum())
    n0 = float(len(y) - n1)
    ranks = np.empty(len(s), dtype=float)
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and s[j + 1] == s[i]:
            j += 1
        ranks[i:j + 1] = (i + j) / 2.0 + 1.0
        i = j + 1
    return (ranks[y == 1].sum() - n1 * (n1 + 1) / 2.0) / (n0 * n1)


def main():
    rows = read_xlsx_cols(XLSX)
    header = rows[0]
    # locate SDS total-score column
    target = None
    for col, name in header.items():
        if name and str(name).strip().upper() == "SDSBZ":
            target = col
    if target is None:
        cands = [c for c, n in header.items() if n and "SDS" in str(n).upper()]
        print("SDSBZ not found; SDS-like columns:", cands)
        raise SystemExit(1)

    vals = [to_num(r.get(target)) for r in rows[1:]]
    vals = [v for v in vals if not np.isnan(v)]
    y = (np.asarray(vals) >= 53).astype(int)
    n = len(y)
    print("column %s = %s ; N = %d ; positive = %d (%.1f%%)"
          % (target, header[target], n, y.sum(), 100.0 * y.mean()))

    # candidate probability vectors
    cands = {}
    z = np.load(os.path.join(ROOT, "analysis", "out", "oof.npz"))
    for k in z.files:
        cands["oof.npz:" + k] = z[k]
    p = np.load(os.path.join(ROOT, "analysis", "out", "oof_p_oof.npy"))
    cands["oof_p_oof.npy"] = p

    print("\n%-24s %8s" % ("vector", "AUC"))
    for k, v in cands.items():
        if len(v) != n:
            print("%-24s len=%d (skip)" % (k, len(v)))
            continue
        print("%-24s %8.4f" % (k, auc(y, v)))

    # pick the vector whose AUC is closest to the reported 0.941
    best, bestd = None, 9
    for k, v in cands.items():
        if len(v) != n:
            continue
        d = abs(auc(y, v) - 0.941)
        if d < bestd:
            best, bestd = k, d
    print("\nchosen as proposed model: %s (|AUC-0.941| = %.4f)" % (best, bestd))
    s = cands[best]

    # Youden operating point
    order = np.argsort(-s)
    ys = y[order]
    ss = s[order]
    tp = np.cumsum(ys)
    fp = np.cumsum(1 - ys)
    n1, n0 = ys.sum(), (1 - ys).sum()
    tpr = tp / n1
    fpr = fp / n0
    j = tpr - fpr
    kbest = int(np.argmax(j))
    thr = ss[kbest]
    print("\n--- Youden point ---")
    print("threshold (score >=) : %.6f" % thr)
    print("sensitivity          : %.4f" % tpr[kbest])
    print("specificity          : %.4f" % (1 - fpr[kbest]))
    print("Youden J             : %.4f" % j[kbest])
    print("abstract claims      : sens 0.92 / spec 0.82")


if __name__ == "__main__":
    main()
