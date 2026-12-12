# -*- coding: utf-8 -*-
"""R1 修订：用严格嵌套 OOF 概率重算 §3.8 / Table 2 / Table S3 亚组稳健性。

与旧脚本 subgroup_robustness.py 的**定义完全一致**，唯一差别是 OOF 概率来源：
  旧：analysis/out/oof.npz（全样本标准化 + 全样本预计算 teacher OOF，leaky）
  新：analysis/out/rerun/main_nested_oof.npz（严格嵌套，300 树）

定义（与已发表稿一致）：
  y        = SDSbz >= 53
  pool     = SDSbz < 53 AND SASbz < 50（双阴性 838 人）
  thr      = 90th percentile of soft[pool]（合并阈值，不分层）
  flags    = pool AND soft >= thr（84 人）
  亚组 AUC = roc_auc_score(y[m], soft[m])，分层 bootstrap 2000 次给 95% CI
  flag_rate= flags[m].sum() / pool[m].sum() * 100

输出：analysis/out/rerun/subgroup_rev2.json
"""
import json
import os
import numpy as np
import pandas as pd
import pyreadstat
from sklearn.metrics import roc_auc_score

ROOT = r"D:\CC\Claw\sci_cs_paper"
OUT = os.path.join(ROOT, "analysis", "out", "rerun")
rng = np.random.default_rng(42)

d = np.load(os.path.join(OUT, "main_nested_oof.npz"))
y, soft = d["y"], d["soft"]

df, meta = pyreadstat.read_sav(os.path.join(ROOT, "data", "梦美.sav"))
sds = pd.to_numeric(df["SDSbz"], errors="coerce").to_numpy(float)
sas = pd.to_numeric(df["SASbz"], errors="coerce").to_numpy(float)
assert len(sds) == len(y) == 1498, (len(sds), len(y))
y_chk = (sds >= 53).astype(int)
print("y alignment:", int((y_chk == y).sum()), "/", len(y),
      "| overall AUC:", round(float(roc_auc_score(y, soft)), 4))

pool = (sds < 53) & (sas < 50)
thr = float(np.quantile(soft[pool], 0.90))
flags = pool & (soft >= thr)
print("pool n =", int(pool.sum()), "| flags n =", int(flags.sum()), "| thr =", round(thr, 4))


def auc_ci(yy, ss, nb=2000):
    if len(np.unique(yy)) < 2:
        return (float("nan"),) * 3
    a = float(roc_auc_score(yy, ss))
    bs = []
    n = len(yy)
    for _ in range(nb):
        b = rng.integers(0, n, n)
        if yy[b].sum() == 0 or yy[b].sum() == n:
            continue
        bs.append(roc_auc_score(yy[b], ss[b]))
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return a, float(lo), float(hi)


age = pd.to_numeric(df["Q2"], errors="coerce").to_numpy(float)
ageb = np.where(age <= 18, "<=18", np.where(age <= 20, "19-20", ">=21"))


def sub_table(col, mapping, name, raw=None):
    v = df[col].to_numpy() if raw is None else raw
    out = []
    for lab, vals in mapping.items():
        m = np.isin(v, vals)
        if m.sum() == 0:
            continue
        a, lo, hi = auc_ci(y[m], soft[m])
        pn = int(pool[m].sum())
        fn = int((flags & m).sum())
        fr = fn / pn * 100 if pn else float("nan")
        out.append(dict(subgroup=name, level=lab, n=int(m.sum()),
                        dep_rate=round(float(y[m].mean() * 100), 1),
                        auc=round(a, 3), auc_lo=round(lo, 3), auc_hi=round(hi, 3),
                        pool_n=pn, flag_n=fn, flag_rate=round(fr, 1)))
    return out


results = []
results += sub_table("Q3", {"Male": [1], "Female": [2]}, "Sex")
results += sub_table("Q4", {"Urban": [1], "Rural": [2]}, "Residence")
results += sub_table("Q2", {"<=18": ["<=18"], "19-20": ["19-20"], ">=21": [">=21"]},
                     "Age", raw=ageb)
results += sub_table("Q11", {"High": [1, 2], "Low": [3, 4]}, "Academic")
results += sub_table("Q5", {"Han": [1], "Other": [2]}, "Ethnicity")

# 旧值（正文 Table 2 / 补充材料 Table S3），用于对比
old = {
    ("Sex", "Male"): (0.952, "0.935–0.968", 9.2),
    ("Sex", "Female"): (0.932, "0.916–0.947", 10.5),
    ("Residence", "Urban"): (0.951, "0.936–0.966", 7.1),
    ("Residence", "Rural"): (0.931, "0.913–0.947", 13.0),
    ("Age", "<=18"): (0.941, "0.921–0.959", 9.2),
    ("Age", "19-20"): (0.943, "0.929–0.956", 9.7),
    ("Age", ">=21"): (0.918, "0.856–0.966", 21.9),
    ("Academic", "High"): (0.937, "0.924–0.949", 9.8),
    ("Academic", "Low"): (0.970, "0.946–0.988", 12.7),
    ("Ethnicity", "Han"): (0.941, "0.929–0.953", 9.5),
    ("Ethnicity", "Other"): (0.940, "0.915–0.962", 12.0),
}

print("\n%-12s %-8s %5s | %-24s %-24s | %s" %
      ("Subgroup", "Level", "n", "OLD auc (CI) / flag%", "NEW auc (CI) / flag%", "delta"))
for r in results:
    o = old.get((r["subgroup"], r["level"]))
    ns = "%.3f (%.3f-%.3f) / %.1f" % (r["auc"], r["auc_lo"], r["auc_hi"], r["flag_rate"])
    os_ = "%.3f (%s) / %.1f" % (o[0], o[1], o[2]) if o else "-"
    dd = "%+.3f / %+.1f" % (r["auc"] - o[0], r["flag_rate"] - o[2]) if o else "-"
    print("%-12s %-8s %5d | %-24s %-24s | %s" %
          (r["subgroup"], r["level"], r["n"], os_, ns, dd))
    if o:
        r["old_auc"], r["old_ci"], r["old_flag_rate"] = o[0], o[1], o[2]

payload = {
    "source": "analysis/out/rerun/main_nested_oof.npz (strictly nested, 300 trees)",
    "definition": "pool = SDSbz<53 & SASbz<50; thr = 90th pct of soft[pool]; flags = pool & soft>=thr",
    "overall_auc": round(float(roc_auc_score(y, soft)), 4),
    "pool_n": int(pool.sum()), "flags_n": int(flags.sum()),
    "threshold": thr,
    "rows": results,
}
with open(os.path.join(OUT, "subgroup_rev2.json"), "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)
print("\nsaved -> analysis/out/rerun/subgroup_rev2.json")
