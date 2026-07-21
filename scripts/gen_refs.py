# -*- coding: utf-8 -*-
"""Build a References section from CKWX/文献台账.md (R01-R35) and append to
P1_en.md and P1_zh.md (idempotent: skips if already present). First-draft
bibliography; final submission will renumber to Vancouver [1]..[n]."""
import os, re
ROOT = r"C:\Users\abcli\WorkBuddy\sci_cs_paper"
LEDGER = os.path.join(ROOT, "CKWX", "文献台账.md")

rows = []
with open(LEDGER, "r", encoding="utf-8") as f:
    for line in f:
        if re.match(r"^\|\s*R\d+\s*\|", line):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 8:
                continue
            rid, _file, authors, title, journal, _use, _star, doi = cells[:8]
            ref = "%s. %s. %s. %s." % (rid, authors, title, journal)
            if doi and "10." in doi:
                ref = ref.rstrip(".") + " https://doi.org/%s." % doi
            elif doi and "CITATION NEEDED" in doi:
                ref = ref.rstrip(".") + " [CITATION NEEDED]."
            rows.append(ref)

block = "\n## References\n\n" + "\n".join(rows) + "\n"
for md in ["P1_en.md", "P1_zh.md"]:
    path = os.path.join(ROOT, "paper", md)
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()
    if "## References" in txt:
        print("%s already has References, skipped" % md)
        continue
    with open(path, "a", encoding="utf-8") as f:
        f.write(block)
    print("%s: appended %d references" % (md, len(rows)))
