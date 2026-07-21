#!/usr/bin/env python3
"""Minimal markdown-to-docx converter for submission auxiliary files
(Title Page, Cover Letter, Highlights). Handles headings, paragraphs,
bullet lists, blockquotes, horizontal rules, and **bold** spans.
Usage: python gen_simple_docx.py <input.md> <output.docx>
"""
import re
import os
import sys
from docx import Document
from docx.shared import Pt

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def add_runs(p, text):
    parts = re.split(r"(\*\*.*?\*\*)", text)
    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2])
            r.bold = True
        else:
            p.add_run(part)


def md_to_docx(md_path, docx_path):
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11)
    style.paragraph_format.line_spacing = 1.5
    style.paragraph_format.space_after = Pt(6)
    for level, size in [(1, 16), (2, 14), (3, 13)]:
        hs = doc.styles[f"Heading {level}"]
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
        elif s.startswith("> "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Pt(20)
            run = p.add_run(s[2:])
            run.italic = True
        elif s.startswith("- ") or s.startswith("* "):
            p = doc.add_paragraph(style="List Bullet")
            add_runs(p, s[2:])
        elif s == "---":
            doc.add_paragraph("-" * 30)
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
