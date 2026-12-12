# -*- coding: utf-8 -*-
"""筛查梦美.sav 中"当年可能被判无效、本次数据集却保留"的 5 条记录。

背景：父文 Wang et al. 2022 报告 1,493 份有效问卷、585 例 SDS 阳性；
本次数据集为 1,498 行、588 例阳性。差 5 人 / 3 例阳性。
本脚本尝试用常规问卷质控规则找出 5 条最像"应当剔除"的记录，
并检验剔除后能否同时对上 1,493 / 585。所有转换一律容错，避免脏字符串中断。

输出：analysis/out/rerun/five_candidates.json
"""
import os, json, re
import numpy as np
import pandas as pd
import pyreadstat

ROOT = r"D:\CC\Claw\sci_cs_paper"
OUT = os.path.join(ROOT, "analysis", "out", "rerun")
os.makedirs(OUT, exist_ok=True)

sav = os.path.join(ROOT, "data", "梦美.sav")
xlsx = os.path.join(ROOT, "data", "梦美.xlsx")

df, meta = pyreadstat.read_sav(sav)
N = len(df)

# ---------- 标签 ----------
sdsbz = pd.to_numeric(df["SDSbz"], errors="coerce").to_numpy()
y = (sdsbz >= 53).astype(int)
print("N=%d  SDSbz>=53 阳性=%d" % (N, int(y.sum())), flush=True)

# ---------- xlsx 是否含额外信息 ----------
xl = pd.read_excel(xlsx)
extra_cols = [c for c in xl.columns if c not in df.columns]
print("xlsx shape=%s  额外列=%s" % (xl.shape, extra_cols), flush=True)
# 逐列比较数值列，看两文件是否只是格式不同
diff_cols = []
for c in ["index", "totalseconds"]:
    if c in xl.columns:
        a = pd.to_numeric(df[c], errors="coerce").to_numpy()
        b = pd.to_numeric(xl[c], errors="coerce").to_numpy()
        diff_cols.append((c, int(np.nansum(a != b))))
print("数值列不一致数:", diff_cols, flush=True)

# ---------- 量表题项 ----------
items = {}
for name, n in [("CDRISC", 25), ("APNI", 22), ("EPQ", 24), ("SAS", 20), ("SDS", 20)]:
    cs = [f"{name}{i}" for i in range(1, n + 1)]
    cs = [c for c in cs if c in df.columns]
    items[name] = cs
all_items = [c for v in items.values() for c in v]
print("题项数:", {k: len(v) for k, v in items.items()}, "合计", len(all_items), flush=True)

M = df[all_items].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)

# ---------- 各质控标记 ----------
flags = {}

sec = pd.to_numeric(df["totalseconds"], errors="coerce").to_numpy(dtype=float)
flags["time_gt3600s"] = sec > 3600          # 挂机 / 中断后补答
flags["time_gt2400s"] = sec > 2400
flags["time_gt1800s"] = sec > 1800
flags["time_lt150s"] = sec < 150            # 91 题不可能 2.5 分钟做完

age_num = pd.to_numeric(df["Q2"], errors="coerce").to_numpy(dtype=float)
age_txt = df["Q2"].astype(str).str.strip()
flags["age_not_numeric"] = ~np.isfinite(age_num)
flags["age_out_of_range"] = np.isfinite(age_num) & ((age_num < 15) | (age_num > 40))

q9 = df["Q9"].astype(str).str.strip()
q9num = pd.to_numeric(q9.str.extract(r"(20\d\d)")[0], errors="coerce")
flags["q9_no_valid_year"] = ~q9num.notna().to_numpy()
flags["q9_year_after2021"] = (q9num > 2021).fillna(False).to_numpy()

# 缺失 / 越界
flags["any_item_missing"] = np.isnan(M).any(axis=1)
# 直线作答：整份问卷标准差为 0，或某一整套量表内全同
row_std = np.nanstd(M, axis=1)
flags["flat_all_items"] = row_std < 1e-9
flat_any_view = np.zeros(N, dtype=bool)
for name, cs in items.items():
    sub = df[cs].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
    flat_any_view |= (np.nanstd(sub, axis=1) < 1e-9)
flags["flat_any_view"] = flat_any_view
# 规律作答：与前一题相同的比例
same_prev = np.zeros(N)
for j in range(1, M.shape[1]):
    same_prev += (M[:, j] == M[:, j - 1]).astype(float)
same_ratio = same_prev / (M.shape[1] - 1)
flags["same_ratio_gt090"] = same_ratio > 0.90
flags["same_ratio_gt080"] = same_ratio > 0.80

# index 是否在末尾补录段
idx = pd.to_numeric(df["index"], errors="coerce").to_numpy(dtype=float)
flags["index_top_decile"] = idx > np.nanpercentile(idx, 90)

print("\n--- 各规则命中数（其中阳性数） ---", flush=True)
flag_summary = {}
for k, v in flags.items():
    v = np.asarray(v, dtype=bool)
    flag_summary[k] = {"n": int(v.sum()), "n_positive": int(y[v].sum())}
    print("%-24s n=%4d  阳性=%3d" % (k, v.sum(), y[v].sum()), flush=True)

# ---------- 异常总分 ----------
core = ["time_gt3600s", "time_lt150s", "age_not_numeric", "age_out_of_range",
        "q9_no_valid_year", "any_item_missing", "flat_all_items",
        "flat_any_view", "same_ratio_gt090"]
score = np.zeros(N, dtype=int)
for k in core:
    score += np.asarray(flags[k], dtype=int)

print("\n--- 异常总分分布 ---", flush=True)
for s in range(score.max(), -1, -1):
    m = score == s
    if m.sum():
        print("score=%d  n=%4d  阳性=%3d" % (s, m.sum(), y[m].sum()), flush=True)

# ---------- 逐条列出高度异常记录 ----------
def row_detail(i):
    d = {"row": int(i), "index": None if np.isnan(idx[i]) else int(idx[i]),
         "totalseconds": None if np.isnan(sec[i]) else int(sec[i]),
         "Q2_age": str(age_txt.iloc[i])[:20], "Q9": str(q9.iloc[i])[:24],
         "SDSbz": None if np.isnan(sdsbz[i]) else round(float(sdsbz[i]), 2),
         "label": int(y[i]), "same_ratio": round(float(same_ratio[i]), 3),
         "row_std": round(float(row_std[i]), 3), "score": int(score[i]),
         "flags": [k for k, v in flags.items() if bool(np.asarray(v)[i])]}
    return d

cand = np.argsort(-score)[:20]
details = [row_detail(int(i)) for i in cand]

print("\n--- 异常分最高的 20 条 ---", flush=True)
for d in details:
    print(d, flush=True)

# ---------- 关键检验：能否凑出 5 条且剔除后正好 1493 / 585 ----------
print("\n--- 剔除后能否对上父文 1493 / 585 ---", flush=True)
checks = {}
# 1) 只用时长规则，逐个阈值找"恰好 5 条"
for thr in [3600, 3000, 2700, 2400, 2100, 1800, 1500, 1200]:
    m = sec > thr
    checks["time_gt%ds" % thr] = {
        "n_removed": int(m.sum()), "n_positive_removed": int(y[m].sum()),
        "n_after": int(N - m.sum()), "cases_after": int(y.sum() - y[m].sum())}

# 2) 最慢 k 人
order = np.argsort(-np.nan_to_num(sec, nan=-1))
for k in [3, 5, 8, 10]:
    m = np.zeros(N, dtype=bool); m[order[:k]] = True
    checks["slowest_%d" % k] = {
        "n_removed": int(k), "n_positive_removed": int(y[m].sum()),
        "n_after": N - k, "cases_after": int(y.sum() - y[m].sum())}

# 3) 按异常总分取 top-k
for k in [3, 5, 8, 10]:
    m = np.zeros(N, dtype=bool); m[np.argsort(-score)[:k]] = True
    checks["topscore_%d" % k] = {
        "n_removed": int(k), "n_positive_removed": int(y[m].sum()),
        "n_after": N - k, "cases_after": int(y.sum() - y[m].sum())}

# 4) 搜索：是否存在某组"单一规则"恰好 5 条且 3 阳 2 阴
exact = []
for k, v in flags.items():
    v = np.asarray(v, dtype=bool)
    if v.sum() == 5:
        exact.append({"rule": k, "n_positive_removed": int(y[v].sum())})
for k in [3600, 3000, 2700, 2400, 2100, 1800, 1500, 1200]:
    v = sec > k
    if v.sum() == 5:
        exact.append({"rule": "time_gt%ds" % k, "n_positive_removed": int(y[v].sum())})

print(json.dumps(checks, indent=2, ensure_ascii=False), flush=True)
print("恰好 5 条的单规则:", exact, flush=True)

res = {
    "n_total": N, "n_positive": int(y.sum()),
    "father_paper": {"n": 1493, "n_positive": 585},
    "target_if_remove5": {"n_after": 1493, "cases_after": 585,
                          "requires_positive_removed": 3, "requires_negative_removed": 2},
    "xlsx_extra_columns": extra_cols,
    "xlsx_numeric_mismatch": diff_cols,
    "flag_summary": flag_summary,
    "score_distribution": {str(s): int((score == s).sum()) for s in range(int(score.max()) + 1)},
    "top20_abnormal": details,
    "removal_checks": checks,
    "single_rules_exactly5": exact,
    "time_percentiles": {str(p): float(np.nanpercentile(sec, p))
                         for p in [0, 1, 5, 25, 50, 75, 90, 95, 99, 100]},
}
json.dump(res, open(os.path.join(OUT, "five_candidates.json"), "w", encoding="utf-8"),
          indent=2, ensure_ascii=False)
print("DONE -> five_candidates.json", flush=True)
