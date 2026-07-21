# -*- coding: utf-8 -*-
"""Re-audit Cohen's d for SAS Table A.2.
Goal: confirm corrected d=1.87 is robust, and explain why original table's 0.69 is wrong.
"""
import pyreadstat
import numpy as np

SAV = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\data\梦美.sav"
df, _ = pyreadstat.read_sav(SAV)

items = [f"SAS{i}" for i in range(1, 21)]
reverse = {5, 9, 13, 17, 19}
raw = df[items].astype(float)
rev = raw.copy()
for it in reverse:
    rev[f"SAS{it}"] = 5.0 - raw[f"SAS{it}"]

naive = raw.sum(axis=1).values
correct = rev.sum(axis=1).values
sdsbz = df["SDSbz"].astype(float).values
dep = sdsbz >= 53
non = ~dep
n1, n2 = dep.sum(), non.sum()

def cohend(a, b, ddof=1):
    a, b = np.asarray(a, float), np.asarray(b, float)
    na, nb = len(a), len(b)
    sp = np.sqrt(((na-1)*a.var(ddof=ddof) + (nb-1)*b.var(ddof=ddof)) / (na+nb-2))
    return (a.mean() - b.mean()) / sp

def hedges_g(a, b):
    d = cohend(a, b)
    na, nb = len(a), len(b)
    J = 1 - 3.0/(4*(na+nb)-9)
    return d * J

print(f"n_dep={n1} n_non={n2}")
print("\n=== CORRECT (reverse-scored SAStotal) ===")
print(f"  means: dep={correct[dep].mean():.2f} non={correct[non].mean():.2f}  diff={correct[dep].mean()-correct[non].mean():.2f}")
print(f"  Cohen d (sample SD)  = {cohend(correct[dep],correct[non]):.3f}")
print(f"  Cohen d (popul. SD)  = {cohend(correct[dep],correct[non],ddof=0):.3f}")
print(f"  Hedges g             = {hedges_g(correct[dep],correct[non]):.3f}")

print("\n=== NAIVE (no reverse; what the erroneous table used for means) ===")
print(f"  means: dep={naive[dep].mean():.2f} non={naive[non].mean():.2f}  diff={naive[dep].mean()-naive[non].mean():.2f}")
print(f"  Cohen d (sample SD)  = {cohend(naive[dep],naive[non]):.3f}")
print(f"  Cohen d (popul. SD)  = {cohend(naive[dep],naive[non],ddof=0):.3f}")
print(f"  Hedges g             = {hedges_g(naive[dep],naive[non]):.3f}")

print("\n=== What d does the ORIGINAL TABLE'S reported numbers (41.8/12.9 vs 34.9/5.9) imply? ===")
m1, s1, m2, s2 = 41.8, 12.9, 34.9, 5.9
pooled = np.sqrt(((n1-1)*s1**2 + (n2-1)*s2**2)/(n1+n2-2))
print(f"  from table's own 41.8(12.9)/34.9(5.9): d = { (m1-m2)/pooled :.3f}")
print(f"  -> even using the table's OWN (wrong, naive) means/SDs, d should be ~0.74, NOT 0.69.")
print(f"  -> original table's 0.69 is internally inconsistent (a miscalculation/typo), independent of the reverse-scoring issue.")

print("\n=== Reverse-check: what pooled SD would be needed to get d=0.69 from CORRECT means? ===")
need_sp = (correct[dep].mean()-correct[non].mean())/0.69
print(f"  required pooled SD for d=0.69 with correct means = {need_sp:.2f} (actual within-group pooled SD = {cohend(correct[dep],correct[non]) and np.sqrt(((n1-1)*correct[dep].var(ddof=1)+(n2-1)*correct[non].var(ddof=1))/(n1+n2-2)):.2f})")
