# -*- coding: utf-8 -*-
"""
纯 Python（zipfile + ElementTree + numpy）读 xlsx，计算五套量表的 Cronbach's α 与题数。
用途：按同题文献 [50] 的做法，在 Methods 里报告量表信度。
"""
import os, re, zipfile
import xml.etree.ElementTree as ET
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = os.path.join(ROOT, "data", "梦美.xlsx")
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RNS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def col_idx(ref):
    m = re.match(r"([A-Z]+)", ref)
    n = 0
    for ch in m.group(1):
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def read_xlsx(path):
    z = zipfile.ZipFile(path)
    # shared strings
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        r = ET.fromstring(z.read("xl/sharedStrings.xml"))
        for si in r.findall(NS + "si"):
            shared.append("".join(t.text or "" for t in si.iter(NS + "t")))
    # first sheet
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    rel_map = {r.get("Id"): r.get("Target") for r in rels}
    sid = wb.find(NS + "sheets").find(NS + "sheet").get(RNS + "id")
    target = rel_map[sid]
    if not target.startswith("xl/"):
        target = "xl/" + target.lstrip("/")
    sh = ET.fromstring(z.read(target))
    rows = []
    for row in sh.iter(NS + "row"):
        cells = {}
        for c in row.findall(NS + "c"):
            ref = c.get("r")
            t = c.get("t")
            v = c.find(NS + "v")
            if v is None:
                continue
            if t == "s":
                val = shared[int(v.text)]
            elif t == "str":
                val = v.text
            else:
                try:
                    val = float(v.text)
                except (TypeError, ValueError):
                    val = v.text
            cells[col_idx(ref)] = val
        rows.append(cells)
    z.close()
    return rows


rows = read_xlsx(XLSX)
header = {v: k for k, v in rows[0].items() if isinstance(v, str)}
print("列数:", len(header), "| 数据行:", len(rows) - 1)

SCALES = {"CDRISC": None, "APNI": None, "EPQ": None, "SAS": None, "SDS": None}
groups = {}
for name in SCALES:
    # 只要纯题项列 PREFIX<n>；排除反向计分变体(<n>a)、总分(total/bz/fd)与分维度(F/T/S)
    pairs = sorted((int(re.match(r"^%s(\d+)$" % name, str(k)).group(1)), i)
                   for k, i in header.items() if re.match(r"^%s\d+$" % name, str(k)))
    groups[name] = [i for _, i in pairs]

print()
for name, idxs in groups.items():
    if not idxs:
        print("%-8s 未找到题项列" % name)
        continue
    M = np.full((len(rows) - 1, len(idxs)), np.nan)
    for r, row in enumerate(rows[1:]):
        for c, i in enumerate(idxs):
            v = row.get(i)
            try:
                M[r, c] = float(v)
            except (TypeError, ValueError):
                M[r, c] = np.nan
    ok = ~np.isnan(M).any(axis=1)
    X = M[ok]
    k = X.shape[1]
    var_i = X.var(axis=0, ddof=1)
    var_t = X.sum(axis=1).var(ddof=1)
    alpha = (k / (k - 1.0)) * (1.0 - var_i.sum() / var_t)
    print("%-8s k=%3d  N=%5d  α=%.3f" % (name, k, X.shape[0], alpha))
