import openpyxl, numpy as np, pandas as pd

path = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\CKWX\data\梦美.xlsx"
wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
header = [("" if c is None else str(c)) for c in rows[0]]
data = pd.DataFrame(rows[1:], columns=header)

def desc(col):
    s = pd.to_numeric(data[col], errors="coerce")
    return "n=%d mean=%.2f min=%.1f max=%.1f uniq=%s" % (s.notna().sum(), s.mean(), s.min(), s.max(), sorted(s.dropna().unique())[:12])

print("=== DEMOGRAPHICS ===")
for c in ["Q3","Q4","Q5","Q10","Q11","Q2"]:
    print(c, desc(c))

print("\n=== LABELS ===")
print("SDSbz", desc("SDSbz"), "-> dep rate(>=53):", (pd.to_numeric(data['SDSbz'],errors='coerce')>=53).mean())
print("SASbz", desc("SASbz"), "-> anx rate(>=50):", (pd.to_numeric(data['SASbz'],errors='coerce')>=50).mean())

print("\n=== CDRISC precomputed ===")
for c in ["CDRISCtotal","CDRISCTtenacity","CDRISCTpower","CDRISCToptimistic","CDRISCFtenacity","CDRISCFpower","CDRISCFoptimistic","CDRISCFcontrol","CDRISCFreligion"]:
    print(c, desc(c))

print("\n=== APNI precomputed ===")
for c in ["API","ANI"]:
    print(c, desc(c))

print("\n=== EPQ raw item coding sample (EPQ1,EPQ9,EPQ16) ===")
for c in ["EPQ1","EPQ9","EPQ16","EPQ2","EPQ8","EPQ11"]:
    print(c, "vals:", sorted(pd.to_numeric(data[c],errors='coerce').dropna().unique()))

print("\n=== EPQ 'a' (keyed) item coding sample ===")
for c in ["EPQ1a","EPQ9a","EPQ16a","EPQ2a","EPQ8a","EPQ11a","EPQatotal"]:
    print(c, desc(c))

print("\n=== EPQ summary cols ===")
for c in ["EPQatotal","EPQT","EPQS"]:
    s = pd.to_numeric(data[c],errors='coerce')
    vc = s.value_counts().sort_index()
    print(c, "uniq vals & counts:", dict(vc.head(20)))
