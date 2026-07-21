# -*- coding: utf-8 -*-
"""Recover from fix_citations.py bug and correctly renumber all citations.

The first run replaced single [Rxx] with [n (missing closing bracket) and did not
touch multi-citation groups like [R19, R20]. This script:
  1. Rebuilds the n->R mapping from the current References section.
  2. Restores broken [n. tokens in the body back to [Rxx].
  3. Finds all R-code citations (single and groups) and renumbers by first appearance.
  4. Rebuilds the References section with every cited source in Vancouver-ish format.
"""
import re
from pathlib import Path

ROOT = Path(r"C:\Users\abcli\WorkBuddy\sci_cs_paper")
LEDGER = ROOT / "CKWX" / "文献台账.md"
PAPER_EN = ROOT / "paper" / "P1_en.md"
PAPER_ZH = ROOT / "paper" / "P1_zh.md"

RXX_RE = re.compile(r"R\d{2}")
GROUP_RE = re.compile(r"\[(R\d{2}(?:,\s*R\d{2})*)\]")
BROKEN_RE = re.compile(r"\[(\d+)\.(?!\d)")   # [3. but not [3.14]

# ---- parse ledger ----
entries = {}
with LEDGER.open("r", encoding="utf-8") as f:
    for line in f:
        if not line.strip().startswith("|"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 9:
            continue
        code = parts[1]
        if not re.match(r"R\d{2}$", code):
            continue
        author_yr = parts[3]
        title = parts[4]
        journal = parts[5]
        doi_field = parts[8]

        m = re.match(r"^(.*?)\s*\((\d{4})\)\s*$", author_yr)
        if m:
            author, year = m.group(1).strip(), m.group(2)
        else:
            author, year = "", author_yr.strip("()") if re.match(r"^\(\d{4}\)$", author_yr) else ""
        if author in ("", "—", "-"):
            author = ""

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
            if not doi.startswith("http"):
                doi = doi + " [CITATION NEEDED]"

        entries[code] = {"author": author, "year": year, "title": title,
                         "journal": journal, "doi": doi}

# title -> R code (ledger title)
ledger_title_to_code = {}
for code, e in entries.items():
    ledger_title_to_code[e["title"].lower().replace(" ", "")] = code

# ---- derive n->R mapping from current References section ----
def parse_refs_for_mapping(text):
    n2r = {}
    for line in text.splitlines():
        m = re.match(r"^\[(\d+)\]\s*(.*)$", line.strip())
        if not m:
            continue
        n, rest = int(m.group(1)), m.group(2)
        fields = [p.strip() for p in rest.split(". ") if p.strip()]
        # first field may be author (contains (YYYY) or & or et al.)
        title = ""
        if fields:
            if re.search(r"\(\d{4}\)|&|et al\.|,", fields[0]) and len(fields) > 1:
                title = fields[1]
            else:
                title = fields[0]
        key = title.lower().replace(" ", "")
        if key in ledger_title_to_code:
            n2r[n] = ledger_title_to_code[key]
    return n2r

text_en = PAPER_EN.read_text(encoding="utf-8")
n2r_en = parse_refs_for_mapping(text_en)
print("Recovered EN n->R mapping:", n2r_en)

# ---- restore broken [n. in body ----
def restore_body(path, n2r):
    txt = path.read_text(encoding="utf-8")
    # split at References; only fix body
    idx = txt.find("## References")
    body, refs = (txt[:idx], txt[idx:]) if idx != -1 else (txt, "")

    def fix_broken(m):
        n = int(m.group(1))
        r = n2r.get(n)
        if r:
            return f"[{r}]"
        return m.group(0)  # leave unchanged if no mapping

    body = BROKEN_RE.sub(fix_broken, body)
    path.write_text(body + refs, encoding="utf-8")
    return body + refs

text_en = restore_body(PAPER_EN, n2r_en)
text_zh = restore_body(PAPER_ZH, n2r_en)  # same numbering
print("Restored broken single citations.")

# ---- build first-appearance order from EN body ----
def extract_citations(text):
    # only before References
    idx = text.find("## References")
    body = text[:idx] if idx != -1 else text
    order = []
    for m in GROUP_RE.finditer(body):
        for r in RXX_RE.findall(m.group(1)):
            if r not in order:
                order.append(r)
    return order

order = extract_citations(text_en)
print("Cited R-codes in first-appearance order:", order)
r2n = {r: i+1 for i, r in enumerate(order)}

# ---- replace citations in both files ----
def renumber_file(path):
    txt = path.read_text(encoding="utf-8")
    idx = txt.find("## References")
    body, refs = (txt[:idx], txt[idx:]) if idx != -1 else (txt, "")

    def repl_group(m):
        codes = RXX_RE.findall(m.group(1))
        nums = [str(r2n[c]) for c in codes]
        return "[" + ", ".join(nums) + "]"

    body = GROUP_RE.sub(repl_group, body)

    # rebuild References
    ref_lines = ["## References", ""]
    for r in order:
        e = entries.get(r, {"author":"","year":"","title":"","journal":"","doi":"[CITATION NEEDED]"})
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
        ref_lines.append(f"[{r2n[r]}] {line}")
    ref_lines.append("")
    refs = "\n".join(ref_lines)

    txt2 = body.rstrip() + "\n\n" + refs
    path.write_text(txt2, encoding="utf-8")

renumber_file(PAPER_EN)
renumber_file(PAPER_ZH)
print("Renumbered citations and rebuilt References.")

# sanity checks
for path in (PAPER_EN, PAPER_ZH):
    txt = path.read_text(encoding="utf-8")
    leftover = set(re.findall(r"\[R\d{2}\]", txt)) | set(re.findall(r"\[R\d{2},\s*R\d{2}\]", txt))
    if leftover:
        print(f"WARN {path.name}: leftover R-codes {leftover}")
    else:
        print(f"OK {path.name}: no leftover R-codes")
    broken = set(re.findall(r"\[\d+\.(?!\d)", txt))
    # exclude References section
    idx = txt.find("## References")
    body = txt[:idx]
    broken_body = set(re.findall(r"\[\d+\.(?!\d)", body))
    if broken_body:
        print(f"WARN {path.name}: broken brackets {broken_body}")
    else:
        print(f"OK {path.name}: no broken brackets in body")
