# -*- coding: utf-8 -*-
"""Convert Rxx ledger citations to CMPB Vancouver-style sequential numbering.

Reads P1_en.md to determine first-appearance order of [Rxx] citations, maps
Rxx -> [1..N], replaces all in-text citations in both EN and ZH markdown,
and regenerates the References section in order of appearance.
"""
import re, os
from pathlib import Path

ROOT = Path(r"C:\Users\abcli\WorkBuddy\sci_cs_paper")
LEDGER = ROOT / "CKWX" / "文献台账.md"
PAPER_EN = ROOT / "paper" / "P1_en.md"
PAPER_ZH = ROOT / "paper" / "P1_zh.md"

RXX_RE = re.compile(r"\[R(\d{2})\]")

# ---- 1. first-appearance order from EN text ----
text_en = PAPER_EN.read_text(encoding="utf-8")
seen = []
for m in RXX_RE.finditer(text_en):
    code = f"R{m.group(1)}"
    if code not in seen:
        seen.append(code)
N = len(seen)
print(f"Unique R-codes in EN text: {N}")
r2n = {code: i+1 for i, code in enumerate(seen)}

# ---- 2. replace in-text citations in both files ----
def renumber(path):
    txt = path.read_text(encoding="utf-8")
    def repl(m):
        return f"[{r2n[f'R{m.group(1)}']}"
    # handle adjacent citations like [R08,R15] or [R01, R04] too
    txt2 = RXX_RE.sub(repl, txt)
    path.write_text(txt2, encoding="utf-8")
    return txt2

text_en = renumber(PAPER_EN)
text_zh = renumber(PAPER_ZH)
print("In-text citations renumbered.")

# ---- 3. parse ledger ----
entries = {}
with LEDGER.open("r", encoding="utf-8") as f:
    for line in f:
        if not line.strip().startswith("|"):
            continue
        parts = [p.strip() for p in line.split("|")]
        # expect >= 9 fields: | Rxx | file | author(yr) | title | journal | type | use | doi | status |
        if len(parts) < 9:
            continue
        code = parts[1]
        if not re.match(r"R\d{2}$", code):
            continue
        author_yr = parts[3]
        title = parts[4]
        journal = parts[5]
        doi_field = parts[8]

        # parse author/year
        m = re.match(r"^(.*?)\s*\((\d{4})\)\s*$", author_yr)
        if m:
            author, year = m.group(1).strip(), m.group(2)
        else:
            author, year = "", author_yr.strip("()") if re.match(r"^\(\d{4}\)$", author_yr) else ""
        if author in ("", "—", "-"):
            author = ""

        # doi cleanup
        doi = doi_field.strip()
        doi = re.sub(r"\s*\[CITATION NEEDED\]\s*", "", doi)
        doi = re.sub(r"^DOI\s*待核验\s*", "", doi)
        doi = re.sub(r"^arXiv\s*", "", doi)
        doi = doi.strip()
        if doi == "" or doi in ("arXiv",):
            doi = "[CITATION NEEDED]"
        elif re.match(r"10\.\S+", doi):
            doi = "https://doi.org/" + doi
        elif re.match(r"arXiv:\S+", doi):
            doi = "https://arxiv.org/abs/" + doi.replace("arXiv:", "")
        elif doi.startswith("PMC"):
            doi = "https://www.ncbi.nlm.nih.gov/pmc/articles/" + doi
        elif doi.startswith("PMID"):
            doi = "https://pubmed.ncbi.nlm.nih.gov/" + doi.replace("PMID ", "")
        else:
            # keep as-is but flag citation needed if it doesn't look like a URL
            if not doi.startswith("http"):
                doi = doi + " [CITATION NEEDED]"

        entries[code] = {"author": author, "year": year, "title": title,
                         "journal": journal, "doi": doi}

print(f"Parsed {len(entries)} ledger entries.")

# ---- 4. build References section ----
def fmt_ref(n, code):
    e = entries.get(code, {"author":"","year":"","title":"","journal":"","doi":"[CITATION NEEDED]"})
    parts = []
    if e["author"]:
        parts.append(f"{e['author']} ({e['year']})" if e["year"] else e["author"])
    parts.append(e["title"])
    parts.append(e["journal"])
    if e["year"]:
        parts.append(e["year"])
    line = ". ".join([p for p in parts if p]) + "."
    line = re.sub(r"\.{2,}", ".", line)
    line = line.rstrip(".") + ". " + e["doi"]
    return f"[{n}] {line}"

refs = ["## References", ""]
for code in seen:
    refs.append(fmt_ref(r2n[code], code))
refs.append("")
ref_block = "\n".join(refs)

# ---- 5. replace References section from ## References to EOF ----
def replace_refs(path):
    txt = path.read_text(encoding="utf-8")
    idx = txt.find("## References")
    if idx == -1:
        print(f"WARN: no ## References in {path}")
        return
    txt = txt[:idx].rstrip() + "\n\n" + ref_block
    path.write_text(txt, encoding="utf-8")

replace_refs(PAPER_EN)
replace_refs(PAPER_ZH)
print("References regenerated.")

# ---- sanity check ----
for path in (PAPER_EN, PAPER_ZH):
    txt = path.read_text(encoding="utf-8")
    leftover = set(re.findall(r"\[R\d{2}\]", txt))
    if leftover:
        print(f"WARN {path.name}: leftover R-codes {leftover}")
    else:
        print(f"OK {path.name}: no leftover R-codes")
