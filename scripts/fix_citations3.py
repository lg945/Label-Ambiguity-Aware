# -*- coding: utf-8 -*-
"""Final citation recovery: convert all mangled citations back to R-codes,
then renumber cleanly by first appearance.

Problem history:
- fix_citations.py replaced single [Rxx] with [n (missing closing bracket).
- fix_citations2 renumbered groups like [R19, R20] -> [7, 8] but could not
  restore all broken singles, leaving a mix of old (1-8) and new (1-13)
  numbering plus missing brackets.

This script:
  1. Derives new n->R mapping from the current References section.
  2. Converts all intact numbered citations/groups back to R-codes.
  3. Restores broken [n tokens (old 1-8 scheme) to R-codes using the
     known original first-appearance mapping.
  4. Re-numbers all R-citations by first appearance and rebuilds References.
"""
import re
from pathlib import Path

ROOT = Path(r"C:\Users\abcli\WorkBuddy\sci_cs_paper")
LEDGER = ROOT / "CKWX" / "文献台账.md"
PAPER_EN = ROOT / "paper" / "P1_en.md"
PAPER_ZH = ROOT / "paper" / "P1_zh.md"

# Mapping produced by the first (buggy) fix_citations.py for single citations.
# Recovered from the original 8-entry References it generated.
OLD_N2R = {
    1: "R08", 2: "R27", 3: "R15", 4: "R04",
    5: "R25", 6: "R26", 7: "R23", 8: "R28",
}

RXX_RE = re.compile(r"R\d{2}")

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

ledger_title_to_code = {e["title"].lower().replace(" ", ""): c for c, e in entries.items()}

# ---- derive NEW n->R from current References ----
def parse_refs_for_mapping(text):
    n2r = {}
    for line in text.splitlines():
        m = re.match(r"^\[(\d+)\]\s*(.*)$", line.strip())
        if not m:
            continue
        n, rest = int(m.group(1)), m.group(2)
        fields = [p.strip() for p in rest.split(". ") if p.strip()]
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
new_n2r = parse_refs_for_mapping(text_en)
print("New n->R mapping from current References:", new_n2r)

# ---- process each file ----
def process_file(path):
    txt = path.read_text(encoding="utf-8")
    idx = txt.find("## References")
    body = txt[:idx] if idx != -1 else txt
    refs = txt[idx:] if idx != -1 else ""

    # 1) convert intact numbered citations / groups back to R-codes
    #    [n] or [n, m] where n,m are positive integers
    def num_group_repl(m):
        nums = re.findall(r"\d+", m.group(1))
        codes = []
        for n in nums:
            n = int(n)
            r = new_n2r.get(n) or OLD_N2R.get(n)
            codes.append(r if r else f"R??{n}")
        return "[" + ", ".join(codes) + "]"

    body = re.sub(r"\[(\d+(?:,\s*\d+)*)\]", num_group_repl, body)

    # 2) restore broken [n tokens from old scheme
    #    match [n (1-8) where next char is not ] or digit and the bracket
    #    is not closed on the same line.
    def broken_repl(m):
        n = int(m.group(1))
        r = OLD_N2R.get(n, f"R??{n}")
        return f"[{r}]"

    body = re.sub(
        r"\[(1|2|3|4|5|6|7|8)(?![0-9\]])(?![^\[\]\n]*\])",
        broken_repl,
        body,
    )

    # 3) rebuild first-appearance order from body
    order = []
    for m in re.finditer(r"\[(R\d{2}(?:,\s*R\d{2})*)\]", body):
        for r in RXX_RE.findall(m.group(1)):
            if r not in order:
                order.append(r)

    # 4) renumber
    r2n = {r: i+1 for i, r in enumerate(order)}

    def final_repl(m):
        codes = RXX_RE.findall(m.group(1))
        nums = [str(r2n[c]) for c in codes]
        return "[" + ", ".join(nums) + "]"

    body = re.sub(r"\[(R\d{2}(?:,\s*R\d{2})*)\]", final_repl, body)

    # 5) rebuild References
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

    path.write_text(body.rstrip() + "\n\n" + refs, encoding="utf-8")
    return order

order_en = process_file(PAPER_EN)
order_zh = process_file(PAPER_ZH)
print("Final cited order:", order_en)
print("Count:", len(order_en))

# sanity
for path in (PAPER_EN, PAPER_ZH):
    txt = path.read_text(encoding="utf-8")
    idx = txt.find("## References")
    body = txt[:idx]
    leftover = set(re.findall(r"\[R\d{2}\]", body)) | set(re.findall(r"R\d{2}", body))
    broken = set(re.findall(r"\[\d+[^\]\d]", body))
    print(f"{path.name}: leftover R-codes in body={leftover}, broken brackets={broken}")
