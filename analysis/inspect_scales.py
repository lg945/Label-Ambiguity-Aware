import pyreadstat, pandas as pd, numpy as np

path = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\CKWX\data\梦美.sav"
df, meta = pyreadstat.read_sav(path)
print("SHAPE", df.shape)
cols = list(df.columns)

keys = ["CDRISC", "APNI", "EPQ", "SAS", "SDS"]
for k in keys:
    matches = [c for c in cols if k.lower() in c.lower()]
    print(f"\n== {k} : {len(matches)} cols ==")
    for c in matches:
        nn = int(df[c].notna().sum())
        samp = df[c].dropna().head(4).tolist()
        print(f"   {c!r:40s} nonnull={nn:5d} sample={samp}")

# label candidates: SDS columns with summary
print("\n== SDS candidate label columns (summary) ==")
for c in cols:
    if "sds" in c.lower():
        s = df[c].dropna()
        print(f"   {c!r:40s} min={s.min():.1f} max={s.max():.1f} mean={s.mean():.1f} n={len(s)}")

# Try to find total/standard score columns for SDS
print("\n== columns containing 'total' or '标准' or 'score' or '分' ==")
for c in cols:
    cl = c.lower()
    if any(t in cl for t in ["total", "标准", "score", "总分", "标准分"]):
        print("   ", repr(c))
