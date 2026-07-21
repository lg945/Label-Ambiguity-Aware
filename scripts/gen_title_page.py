"""Regenerate paper/EAIT_title_page.docx from the EN source.

The title page is the identity file hidden from reviewers under double-blind
review. It contains the title, authors, ORCID, affiliations, corresponding
author, first-author email, and the funding statement. All fields are parsed
from EAIT_FULL_DRAFT_v3_final.md so the source stays the single source of truth.
"""
import os
import re
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Parses the "## Title Page" block from P1_en.md (authors/ORCID/affiliation/corresponding/funding).
MD_FILE = os.path.join(BASE_DIR, "paper", "P1_en.md")
OUTPUT_FILE = os.path.join(BASE_DIR, "paper", "P1_title_page.docx")


def read_blocks(md):
    with open(MD_FILE, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    # Title Page block: from "## Title Page" to the next "---"
    tp = {}
    in_tp = False
    for ln in lines:
        if ln.strip() == "## Title Page":
            in_tp = True
            continue
        if in_tp:
            if ln.strip() == "---":
                break
            m = re.match(r"^\*\*(.+?):\*\*\s*(.*)$", ln)
            if m:
                tp[m.group(1).strip()] = m.group(2).strip()
            elif ln.strip().startswith(("¹", "²", "³")):
                tp.setdefault("Affiliations_lines", []).append(ln.strip())
    # Funding line anywhere in back matter
    funding = ""
    for ln in lines:
        m = re.match(r"^\*\*Funding\.\*\*\s*(.*)$", ln)
        if m:
            funding = m.group(1).strip()
            break
    return tp, funding


def strip_star(s):
    return s.replace("**", "").strip()


def main():
    tp, funding = read_blocks(MD_FILE)
    doc = Document()

    # Base style
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11)

    # Document title (the paper title, repeated as heading)
    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = title_para.add_run(strip_star(tp.get("Title", "")))
    run.bold = True
    run.font.size = Pt(14)

    # "Title Page" heading
    h = doc.add_paragraph()
    hr = h.add_run("Title Page")
    hr.bold = True
    hr.font.size = Pt(12)

    # Title field
    p = doc.add_paragraph()
    r = p.add_run("Title: ")
    r.bold = True
    p.add_run(strip_star(tp.get("Title", "")))

    # Authors
    p = doc.add_paragraph()
    r = p.add_run("Authors: ")
    r.bold = True
    p.add_run(tp.get("Authors", ""))

    # ORCID
    p = doc.add_paragraph()
    r = p.add_run("ORCID: ")
    r.bold = True
    p.add_run(tp.get("ORCID", ""))

    # Affiliations
    p = doc.add_paragraph()
    r = p.add_run("Affiliations:")
    r.bold = True
    for aff in tp.get("Affiliations_lines", []):
        pa = doc.add_paragraph(aff)

    # Corresponding author
    p = doc.add_paragraph()
    r = p.add_run("Corresponding author: ")
    r.bold = True
    p.add_run(tp.get("Corresponding author", ""))

    # First author email
    p = doc.add_paragraph()
    r = p.add_run("First author email: ")
    r.bold = True
    p.add_run(tp.get("First author email", ""))

    # All author emails (double-blind safe: title page hidden from reviewers)
    if tp.get("Author emails"):
        p = doc.add_paragraph()
        r = p.add_run("Author emails: ")
        r.bold = True
        p.add_run(tp.get("Author emails", ""))

    # Funding
    p = doc.add_paragraph()
    r = p.add_run("Funding. ")
    r.bold = True
    p.add_run(funding)

    doc.save(OUTPUT_FILE)
    print(f"Saved {OUTPUT_FILE}")
    print(f"Title: {strip_star(tp.get('Title',''))}")
    print(f"Funding: {funding}")


if __name__ == "__main__":
    main()
