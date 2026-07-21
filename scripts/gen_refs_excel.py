# -*- coding: utf-8 -*-
"""Emit an Excel sheet of all 45 in-paper references for manual web verification.

Reuses the structured REFS list from build_refs.py by *evaluating only the
REFS literal* (the module's top-level code re-maps citations, which we must
NOT re-run on an already-mapped file).
"""
import re, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "analysis", "out", "refs_P1.xlsx")

# --- safely extract the REFS literal from build_refs.py (no side effects) ---
src = open(os.path.join(HERE, "build_refs.py"), encoding="utf-8").read()
start = src.index("REFS = [")
depth = 0
end = None
for j in range(start, len(src)):
    if src[j] == "[":
        depth += 1
    elif src[j] == "]":
        depth -= 1
        if depth == 0:
            end = j
            break
block = src[start : end + 1]
REFS = eval(block.split("=", 1)[1])  # list of (num, aus, yr, title, jour, vp, doi, note)

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
except ImportError:
    import subprocess, sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "openpyxl"])
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill

wb = Workbook()
ws = wb.active
ws.title = "P1 参考文献核验"

headers = ["序号", "文中引用格式", "作者", "年份", "标题", "期刊",
           "卷(期)/页码", "DOI", "备注(自动)", "用户网上核验"]
ws.append(headers)

hdr_font = Font(bold=True, color="FFFFFF")
hdr_fill = PatternFill("solid", fgColor="305496")
for c in range(1, len(headers) + 1):
    cell = ws.cell(row=1, column=c)
    cell.font = hdr_font
    cell.fill = hdr_fill
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

for num, aus, yr, title, jour, vp, doi, note in REFS:
    ws.append([
        num,
        f"[{num}]",
        aus,
        yr,
        title,
        jour,
        vp,
        doi,
        note,
        "",  # blank: user fills after web verification
    ])

# column widths
widths = [6, 14, 30, 8, 60, 28, 22, 34, 22, 22]
from openpyxl.utils import get_column_letter
for i, w in enumerate(widths, start=1):
    ws.column_dimensions[get_column_letter(i)].width = w

# wrap text for long columns
for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=len(headers)):
    for cell in row:
        cell.alignment = Alignment(vertical="top", wrap_text=True)

ws.freeze_panes = "A2"
wb.save(OUT)
print("wrote", OUT, "| rows:", len(REFS))
