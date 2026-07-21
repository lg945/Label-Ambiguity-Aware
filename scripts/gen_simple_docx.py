#!/usr/bin/env python3
"""Markdown-to-docx converter for submission auxiliary files
(Title Page, Cover Letter, Highlights, Supplementary Material).

Supports:
  - headings (# / ## / ###)
  - paragraphs, **bold**, *italic*
  - bullet lists (- item / * item, excluding *Note.* style notes)
  - blockquotes (> ...)
  - horizontal rules (---)
  - markdown tables  -> rendered as a centered Word table with a shaded header
  - figure embeds referenced as `analysis/figures/<name>.png`
    (the image is embedded directly instead of left as text)

Usage: python gen_simple_docx.py <input.md> <output.docx>
"""
import re
import os
import sys
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def add_runs(p, text):
    parts = re.split(r"(\*\*.*?\*\*)", text)
    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2])
            r.bold = True
        else:
            p.add_run(part)


def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def is_sep(line):
    s = line.strip()
    if not s.startswith("|"):
        return False
    body = s.strip("|").strip()
    return bool(re.match(r"^[\s:\-]+$", body)) and "-" in body


def shade_cell(cell, fill="D9E2F3"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def add_table(doc, rows):
    n_col = max(len(r) for r in rows)
    t = doc.add_table(rows=0, cols=n_col)
    try:
        t.style = "Table Grid"
    except Exception:
        pass
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for ci in range(n_col):
            val = row[ci] if ci < len(row) else ""
            cells[ci].text = ""
            p = cells[ci].paragraphs[0]
            run = p.add_run(val)
            run.font.size = Pt(9.5)
            if ri == 0:
                run.bold = True
                shade_cell(cells[ci])
    doc.add_paragraph()


def add_image(doc, path):
    candidates = [path, os.path.join(BASE_DIR, path)]
    real = next((c for c in candidates if os.path.exists(c)), None)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if real:
        try:
            p.add_run().add_picture(real, width=Inches(6.0))
        except Exception as e:
            p.add_run("[image could not be loaded: %s (%s)]" % (path, e))
    else:
        p.add_run("[image not found: %s]" % path)


def md_to_docx(md_path, docx_path):
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11)
    style.paragraph_format.line_spacing = 1.5
    style.paragraph_format.space_after = Pt(6)
    for level, size in [(1, 16), (2, 14), (3, 13)]:
        hs = doc.styles["Heading %d" % level]
        hs.font.name = "Times New Roman"
        hs.font.size = Pt(size)
        hs.font.bold = True

    with open(md_path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    n = len(lines)
    i = 0
    while i < n:
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue
        if s.startswith("# "):
            doc.add_heading(s[2:], level=1)
        elif s.startswith("## "):
            doc.add_heading(s[3:], level=2)
        elif s.startswith("### "):
            doc.add_heading(s[4:], level=3)
        elif re.search(r"analysis/figures/[\w./\-]+\.png", s):
            m = re.search(r"analysis/figures/[\w./\-]+\.png", s)
            add_image(doc, m.group(0))
        elif s.startswith("> "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Pt(20)
            run = p.add_run(s[2:])
            run.italic = True
        elif s.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            add_runs(p, s[2:])
        elif s.startswith("* ") and not re.match(r"^\* [A-Z][a-z]*\.", s):
            p = doc.add_paragraph(style="List Bullet")
            add_runs(p, s[2:])
        elif re.match(r"^\*(.+?)\*?$", s):
            p = doc.add_paragraph()
            r = p.add_run(s[1:].rstrip("*"))
            r.italic = True
        elif s == "---":
            doc.add_paragraph("-" * 30)
        elif s.startswith("|") and i + 1 < n and is_sep(lines[i + 1].strip()):
            header = split_row(s)
            i += 2  # skip the separator row
            data = []
            while i < n and lines[i].strip().startswith("|"):
                data.append(split_row(lines[i].strip()))
                i += 1
            add_table(doc, [header] + data)
            continue
        else:
            p = doc.add_paragraph()
            add_runs(p, s)
        i += 1
    doc.save(docx_path)
    print("written", docx_path)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python gen_simple_docx.py <input.md> <output.docx>")
    md_to_docx(sys.argv[1], sys.argv[2])
