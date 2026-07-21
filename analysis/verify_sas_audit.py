# -*- coding: utf-8 -*-
"""Rigorous independent audit of SAS scoring for Table A.2.
Verifies: reverse-scored total == stored SAStotal column; naive sum == erroneous table value;
Cohen's d; standard score (SASbz) == raw * 1.25.
"""
import pyreadstat
import numpy as np
import pandas as pd

SAV = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\data\梦美.sav"
df, meta = pyreadstat.read_sav(SAV)

# ---- SAS items 1..20 ----
items = [f"SAS{i}" for i in range(1, 21)]
# reverse-scored items per codebook (SAS5a/9a/13a/17a/19a)
reverse = {5, 9, 13, 17, 19}

raw = df[items].astype(float)

# naive sum (no reverse)
naive = raw.sum(axis=1)

# reverse-scored total: forward items as-is, reverse items -> 5 - x
rev = raw.copy()
for it in reverse:
    rev[f"SAS{it}"] = 5.0 - raw[f"SAS{it}"]
recomputed = rev.sum(axis=1)

# stored columns
stored_total = df["SAStotal"].astype(float)
stored_std = df["SASbz"].astype(float)

# ---- depression grouping per paper (SDSbz >= 53) ----
sdsbz = df["SDSbz"].astype(float)
grp = (sdsbz >= 53).values
dep = grp
non = ~grp

def cohend(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    na, nb = len(a), len(b)
    sp = np.sqrt(((na-1)*a.var(ddof=1) + (nb-1)*b.var(ddof=1)) / (na+nb-2))
    return (a.mean() - b.mean()) / sp

print("=== N ===")
print(f"depressive (SDSbz>=53): n={dep.sum()}   non-depressive: n={non.sum()}   total={len(df)}")

print("\n=== group means (SD) ===")
print(f"naive sum      : dep={naive[dep].mean():.2f}({naive[dep].std():.2f})  non={naive[non].mean():.2f}({naive[non].std():.2f})")
print(f"recomputed rev : dep={recomputed[dep].mean():.2f}({recomputed[dep].std():.2f})  non={recomputed[non].mean():.2f}({recomputed[non].std():.2f})")
print(f"stored SAStotal: dep={stored_total[dep].mean():.2f}({stored_total[dep].std():.2f})  non={stored_total[non].mean():.2f}({stored_total[non].std():.2f})")

print("\n=== Cohen's d (dep - non) ===")
print(f"naive sum      d = {cohend(naive[dep], naive[non]):.3f}")
print(f"recomputed rev d = {cohend(recomputed[dep], recomputed[non]):.3f}")
print(f"stored SAStotal d = {cohend(stored_total[dep], stored_total[non]):.3f}")

print("\n=== does stored SAStotal == my reverse-scored recomputation? ===")
diff = (stored_total - recomputed).abs()
print(f"max abs diff = {diff.max():.6f}   mean abs diff = {diff.mean():.6f}   exact match = {(diff==0).all()}")

print("\n=== standard score check: SASbz == SAStotal * 1.25 ? ===")
ratio = (stored_std / stored_total)
print(f"SASbz/SAStotal ratio: min={ratio.min():.4f} max={ratio.max():.4f} unique~={np.unique(np.round(ratio,4))[:5]}")
print(f"max abs diff(SASbz - SAStotal*1.25) = {(stored_std - stored_total*1.25).abs().max():.6f}")

print("\n=== what value did the ERRONEOUS table use? ===")
print(f"table reported 41.8 / 34.9 ; naive mean dep={naive[dep].mean():.2f} non={naive[non].mean():.2f}")
print(f"CORRECTED value we wrote: 43.6 / 30.7 ; stored SAStotal mean dep={stored_total[dep].mean():.2f} non={stored_total[non].mean():.2f}")
