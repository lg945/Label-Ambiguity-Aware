import openpyxl

path = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\CKWX\data\梦美.xlsx"
out = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\CKWX\analysis\codebook_dump.txt"
wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
lines = []

ws = wb.worksheets[0]
cols = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1))]
lines.append("=== DATA SHEET COLUMNS (%d) ===" % len(cols))
for i, c in enumerate(cols):
    lines.append("%d  %r" % (i, c))

lines.append("\n=== FULL CODEBOOK (变量定义) ===")
ws2 = wb.worksheets[1]
for i, r in enumerate(ws2.iter_rows(values_only=True)):
    cells = [("" if v is None else str(v)) for v in r]
    line = " | ".join(cells).strip()
    if line:
        lines.append("%d  %s" % (i, line))

with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("wrote", len(lines), "lines")
