#!/usr/bin/env python3
"""Generate a formatted Word document from the EAIT paper markdown.
Embeds tables and figures at their appropriate positions."""
import re
import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from latex_to_omml import add_equation, add_inline_math

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# P1 (CMPB) English submission docx. Keep P1_en.md and P1_zh.md in lock-step (bilingual convention).
MD_FILE = os.path.join(BASE_DIR, "paper", "P1_en.md")
ARTIFACTS_DIR = os.path.join(BASE_DIR, "analysis", "figures")
OUTPUT_FILE = os.path.join(BASE_DIR, "paper", "P1_en.docx")

# Figure number -> (fig_id, description, insert_after_section)
FIGURE_INFO = {
    "1": ("fig1_viewcorr", "Inter-view correlations of the four scale totals (Pearson r).", "2.2"),
    "2": ("fig9_softlabel", "Theoretical validation of the soft label. Panel A — SDS standard score versus the cross-view soft label; Panel B — hard-label point masses versus the continuous soft-label distribution.", "2.3"),
    "3": ("fig2_framework", "Pipeline of the label-ambiguity-aware multi-view ensemble.", "2.5"),
    "4": ("fig4_cohort", "Cohort flow from complete records to the double-subthreshold group.", "3.1"),
    "5": ("fig3_viewcombos", "View-combination analysis. Panel A — out-of-fold AUC; Panel B — subthreshold recovery; Panel C — SAS plus each non-anxiety view; Panel D — leave-one-out AUC drop.", "3.2"),
    "6": ("fig7_utility", "Model utility. Panel A — ROC; Panel B — calibration; Panel C — decision-curve analysis.", "3.2"),
    "7": ("fig5_groups", "SDS versus SAS standard scores with double-subthreshold flagging (A), and depression rate by base-learner disagreement tertile (B).", "3.3"),
    "8": ("fig6_interp", "Interpretability and short form. Panel A — view-level SHAP; Panel B — item-level SHAP; Panel C — LAA-SF20 selection frequency; Panel D — efficiency-performance trade-off curve.", "3.6"),
    "9": ("fig8_cases", "Individual-level SHAP explanations for three double-subthreshold students (Case A: anxiety-driven; Case B: neuroticism-driven; Case C: low-resilience-driven).", "3.6"),
    "10": ("fig8_subgroup", "Subgroup robustness. Panel A — out-of-fold AUC; Panel B — double-subthreshold recovery rate.", "3.8"),
}

def read_markdown():
    with open(MD_FILE, "r", encoding="utf-8") as f:
        return f.read()

def setup_document(doc):
    """Set up document styles."""
    style = doc.styles["Normal"]
    font = style.font
    font.name = "Times New Roman"
    font.size = Pt(12)
    style.paragraph_format.line_spacing = 1.5
    style.paragraph_format.space_after = Pt(6)

    for level, size in [(1, 16), (2, 14), (3, 13), (4, 12)]:
        heading_style = doc.styles[f"Heading {level}"]
        heading_style.font.name = "Times New Roman"
        heading_style.font.size = Pt(size)
        heading_style.font.bold = True
        heading_style.font.color.rgb = RGBColor(0, 0, 0)
        heading_style.paragraph_format.space_before = Pt(12)
        heading_style.paragraph_format.space_after = Pt(6)

def add_formatted_text(paragraph, text):
    """Add text with inline formatting (bold, italic, $...$ math) to a paragraph."""
    # First split out inline math spans ($...$); render each as a small image.
    for seg in re.split(r"(\$[^$]+\$)", text):
        if not seg:
            continue
        if seg.startswith("$") and seg.endswith("$"):
            add_inline_math(paragraph, seg[1:-1])
        else:
            _add_formatted_bi(paragraph, seg)


def _add_formatted_bi(paragraph, text):
    parts = re.split(r"(\*\*\*.*?\*\*\*|\*\*.*?\*\*|\*.*?\*)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("***") and part.endswith("***"):
            run = paragraph.add_run(part[3:-3])
            run.bold = True
            run.italic = True
        elif part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        else:
            paragraph.add_run(part)

def set_three_line_table(table):
    """Apply Springer-style three-line table borders: no vertical lines,
    top (1.5 pt) and bottom (1.5 pt) rules, plus a 1 pt column rule under
    the header row. The header rule is applied at the CELL level
    (tcBorders) because a row-level trBorders bottom is suppressed by the
    table-level insideH='none' in Word's rendering. Also tightens cell
    margins for a compact layout."""
    tbl = table._tbl
    tblPr = tbl.tblPr

    # CRITICAL: Remove TableGrid style — it forces grid borders overriding our settings
    style_elem = tblPr.find(qn('w:tblStyle'))
    if style_elem is not None:
        tblPr.remove(style_elem)

    # --- table-level borders: top/bottom 1.5 pt, everything else none ---
    existing = tblPr.find(qn('w:tblBorders'))
    if existing is not None:
        tblPr.remove(existing)
    borders = OxmlElement('w:tblBorders')
    edges = {
        'top': 'single', 'left': 'none', 'bottom': 'single',
        'right': 'none', 'insideH': 'none', 'insideV': 'none',
    }
    for edge, val in edges.items():
        e = OxmlElement(f'w:{edge}')
        e.set(qn('w:val'), val)
        e.set(qn('w:sz'), '12')      # 1.5 pt
        e.set(qn('w:space'), '0')
        e.set(qn('w:color'), 'auto')
        borders.append(e)
    tblPr.append(borders)

    # --- tight cell margins (compact layout): top/bottom 20 tw, left/right 60 tw ---
    old_mar = tblPr.find(qn('w:tblCellMar'))
    if old_mar is not None:
        tblPr.remove(old_mar)
    mar = OxmlElement('w:tblCellMar')
    for edge, tw in [('top', '20'), ('left', '60'), ('bottom', '20'), ('right', '60')]:
        e = OxmlElement(f'w:{edge}')
        e.set(qn('w:w'), tw)
        e.set(qn('w:type'), 'dxa')
        mar.append(e)
    tblPr.append(mar)

    # --- 1 pt column rule under the header row (cell-level, highest precedence) ---
    for cell in table.rows[0].cells:
        tc = cell._tc
        tcPr = tc.get_or_add_tcPr()
        old = tcPr.find(qn('w:tcBorders'))
        if old is not None:
            tcPr.remove(old)
        tcBorders = OxmlElement('w:tcBorders')
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '8')   # 1 pt bold column rule
        bottom.set(qn('w:space'), '0')
        bottom.set(qn('w:color'), 'auto')
        tcBorders.append(bottom)
        tcPr.append(tcBorders)


def add_table_to_doc(doc, table_lines):
    """Parse markdown table lines and add as a Word table."""
    rows = []
    for line in table_lines:
        line = line.strip()
        if line.startswith("|") and line.endswith("|"):
            cells = [c.strip() for c in line[1:-1].split("|")]
            rows.append(cells)

    if len(rows) < 2:
        return

    has_separator = len(rows) > 1 and all(
        re.match(r"^[-:]+$", c.replace(" ", "")) for c in rows[1]
    )
    if has_separator:
        header = rows[0]
        data_rows = rows[2:]
    else:
        header = rows[0]
        data_rows = rows[1:]

    n_cols = len(header)
    table = doc.add_table(rows=1 + len(data_rows), cols=n_cols)
    # Do NOT set Table Grid style — it overrides our three-line borders
    set_three_line_table(table)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for i, cell_text in enumerate(header):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        add_formatted_text(p, cell_text)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        for run in p.runs:
            run.bold = True
            run.font.size = Pt(10)

    for r_idx, row in enumerate(data_rows):
        for c_idx, cell_text in enumerate(row):
            if c_idx < n_cols:
                cell = table.rows[r_idx + 1].cells[c_idx]
                cell.text = ""
                p = cell.paragraphs[0]
                # Significance-column cells contain only asterisks/spaces:
                # write literally so markdown emphasis parsing does not eat the stars.
                if cell_text.strip() and set(cell_text.replace(" ", "")) <= {"*"}:
                    p.add_run(cell_text.replace(" ", ""))
                else:
                    add_formatted_text(p, cell_text)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.space_before = Pt(0)
                for run in p.runs:
                    run.font.size = Pt(10)

def add_figure_to_doc(doc, fig_num, fig_id, caption_text):
    """Add a figure image to the document with caption."""
    filename = None
    for key, val in FIGURE_INFO.items():
        if key == fig_num or fig_id in val[0]:
            filename = val[0] + ".png"
            break

    if not filename and fig_id:
        filename = fig_id + ".png"

    if filename:
        filepath = os.path.join(ARTIFACTS_DIR, filename)
        if os.path.exists(filepath):
            try:
                img = Image.open(filepath)
                w, h = img.size
                # Embed at the figure's native physical width (read from the PNG dpi
                # metadata) so in-figure text renders at the matplotlib font size
                # (~10-11 pt, close to body text) instead of being inflated by a fixed
                # 6.0-6.5" width. Wide figures are capped at the text-column width (6.0")
                # so they shrink slightly as well.
                dpi = img.info.get('dpi')
                if dpi and dpi[0]:
                    native = w / float(dpi[0])
                    cap = 6.5 if (w / h) > 1.5 else 6.0
                    max_width = min(native, cap)
                else:
                    max_width = 6.5 if (w / h) > 1.5 else 6.0
                doc.add_picture(filepath, width=Inches(max_width))
                last_paragraph = doc.paragraphs[-1]
                last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                # Keep the figure glued to its caption so they never split across a page break.
                last_paragraph.paragraph_format.keep_with_next = True
            except Exception:
                doc.add_paragraph(f"[Figure image could not be loaded: {filename}]")
        else:
            doc.add_paragraph(f"[Figure file not found: {filename}]")

    if caption_text:
        caption = doc.add_paragraph()
        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
        # keep_lines_together is not exposed in python-docx 1.2.0; set the XML directly.
        cpPr = caption._p.get_or_add_pPr()
        if cpPr.find(qn('w:keepLines')) is None:
            kl = OxmlElement('w:keepLines')
            kl.set(qn('w:val'), 'true')
            cpPr.append(kl)
        m_ga = re.match(r"^(Graphical Abstract|图形摘要)[:：]\s*(.*)$", caption_text.strip())
        m = re.match(r"^Figure\s+(\d+[a-c]?):?\s*(.*)$", caption_text.strip())
        if m_ga:
            label = m_ga.group(1)
            desc = m_ga.group(2).rstrip(". ").strip()
            r1 = caption.add_run(f"{label}: ")
            r1.bold = True
            r1.font.size = Pt(10)
            r2 = caption.add_run(desc)
            r2.font.size = Pt(10)
        elif m:
            fig_num = m.group(1)
            desc = m.group(2).rstrip(". ").strip()
            r1 = caption.add_run(f"Fig. {fig_num} ")
            r1.bold = True
            r1.font.size = Pt(10)
            r2 = caption.add_run(desc)
            r2.font.size = Pt(10)
        else:
            run = caption.add_run(caption_text)
            run.font.size = Pt(10)
        doc.add_paragraph()

def get_section_number(line):
    """Extract section number from a heading line."""
    match = re.match(r"^#{1,4}\s+(\d+(?:\.\d+)*)\s", line)
    if match:
        return match.group(1)
    return None

def should_insert_figure(current_section, target_section):
    """Check if we should insert figures for a given section after this heading."""
    if not current_section or not target_section:
        return False
    # Insert after the target section content (before next section)
    # We insert when current_section matches target_section
    return current_section == target_section

def _peek_next_nonempty(lines, i):
    """Return index of the first non-empty line at or after i."""
    j = i
    while j < len(lines) and not lines[j].strip():
        j += 1
    return j

def flush_table(doc, table_buffer, lines, i):
    """Add the buffered table, then add a spacing blank UNLESS the next
    non-empty line is a footnote (Note) or another table — those must stay
    glued to the table (no blank gap that makes the note look like the next
    table's explanation)."""
    add_table_to_doc(doc, table_buffer)
    j = _peek_next_nonempty(lines, i)
    if j < len(lines):
        nxt = lines[j].strip()
        if nxt.startswith("*Note") or nxt.startswith("Note:") or nxt.startswith("Note.") or nxt.startswith("|"):
            return
    doc.add_paragraph()

def parse_and_generate(doc, md_content):
    """Parse markdown and generate Word document."""
    lines = md_content.split("\n")
    i = 0
    in_table = False
    table_buffer = []
    inserted_figures = set()
    current_section = None
    in_figures_section = False
    pending_figures = []  # Figures to insert after current section content
    pending_level = 99     # Heading level of the section that queued pending_figures

    # Build a set of figures to insert after each section
    section_figures = {}
    for fig_num, info in FIGURE_INFO.items():
        target = info[2]
        if target not in section_figures:
            section_figures[target] = []
        section_figures[target].append(fig_num)

    while i < len(lines):
        line = lines[i]

        # Display equation block: lines between $$ ... $$
        if line.strip() == "$$":
            eq_lines = []
            i += 1
            while i < len(lines) and lines[i].strip() != "$$":
                eq_lines.append(lines[i])
                i += 1
            if i < len(lines):
                i += 1  # skip closing $$
            eq_text = " ".join(eq_lines).strip()
            if eq_text:
                try:
                    add_equation(doc, eq_text)
                except Exception as _eq_ex:
                    # Fallback: keep the build alive if a formula fails to parse.
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    run = p.add_run(eq_text)
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(13)
                    print("WARN: equation render failed, fell back to text:", _eq_ex)
            continue

        # Check for section headings to track current section
        section_match = re.match(r"^#{2,4}\s+(\d+(?:\.\d+)*)\s+(.*)", line)
        if section_match:
            # Determine the level of THIS heading so we can decide whether we are
            # LEAVING the section that queued pending figures (flush them) or
            # merely descending into a sub-section (keep them pending). Without
            # this, a figure lands directly under its section title — e.g.
            # Fig. 2 appeared right below "2.3" because 2.3 has sub-headings.
            if line.startswith("#### "):
                new_level = 4
            elif line.startswith("### "):
                new_level = 3
            elif line.startswith("## "):
                new_level = 2
            else:
                new_level = 0

            # Flush pending figures only when leaving the queuing section
            # (next heading at the same or higher level), not on a sub-heading.
            if pending_figures and new_level <= pending_level:
                for fig_num in pending_figures:
                    if fig_num not in inserted_figures:
                        info = FIGURE_INFO[fig_num]
                        add_figure_to_doc(doc, fig_num, info[0], f"Figure {fig_num}: {info[1]}")
                        inserted_figures.add(fig_num)
                pending_figures = []

            current_section = section_match.group(1)
            heading_text = section_match.group(2)

            # Check if we're entering the Figures section
            if heading_text.strip() == "Figures":
                in_figures_section = True
                doc.add_heading("Figures", level=2)
                i += 1
                continue

            in_figures_section = False

            if new_level == 4:
                doc.add_heading(line[5:].strip(), level=4)
            elif new_level == 3:
                doc.add_heading(line[4:].strip(), level=3)
            elif new_level == 2:
                doc.add_heading(line[3:].strip(), level=2)
            else:
                doc.add_heading(line[2:].strip(), level=0)

            # Check if this section has figures to insert
            if current_section in section_figures:
                pending_figures = list(section_figures[current_section])
                pending_level = new_level

            i += 1
            continue

        # Skip empty lines
        if not line.strip():
            if in_table and table_buffer:
                flush_table(doc, table_buffer, lines, i)
                table_buffer = []
                in_table = False
            i += 1
            continue

        # If in figures section, skip those lines (figures are embedded in text).
        # A heading line ends the figure list and must be rendered (e.g. Author Note / 作者注释).
        if in_figures_section:
            if re.match(r"^#{1,4}\s+\S", line):
                in_figures_section = False
                # fall through to heading handling below (do not skip)
            else:
                i += 1
                continue

        # Check for table start
        if line.strip().startswith("|") and line.strip().endswith("|"):
            in_table = True
            table_buffer.append(line)
            i += 1
            continue
        elif in_table:
            flush_table(doc, table_buffer, lines, i)
            table_buffer = []
            in_table = False

        # Graphical Abstract placeholder (before numbered figures)
        ga_match = re.match(r"\*\*\[(.*?)\]\[(fig_ga)\]\*\*", line.strip())
        if ga_match:
            fig_desc = ga_match.group(1).strip()
            fig_id = ga_match.group(2)
            if fig_id not in inserted_figures:
                add_figure_to_doc(doc, "", fig_id, fig_desc)
                inserted_figures.add(fig_id)
            i += 1
            continue

        # Check for explicit figure references in text: **[Figure X: description]** or simple 'Figure X: description'
        # Pattern 1: **[Figure X: description]** with optional figure id in brackets
        fig_match = re.match(
            r"\*\*\[Figure (\d+[a-c]?):\s*(.*?)\]\*\*\s*\[(fig[\w]+)\]",
            line.strip()
        )
        if fig_match:
            fig_num = fig_match.group(1)
            fig_desc = fig_match.group(2)
            fig_id = fig_match.group(3)
            if fig_num not in inserted_figures:
                add_figure_to_doc(doc, fig_num, fig_id, f"Figure {fig_num}: {fig_desc}")
                inserted_figures.add(fig_num)
            i += 1
            continue

        # Pattern 2: **[Figure X: description]** without explicit id
        fig_match2 = re.match(r"\*\*\[Figure (\d+[a-c]?):\s*(.*?)\]\*\*", line.strip())
        if fig_match2:
            fig_num = fig_match2.group(1)
            fig_desc = fig_match2.group(2)
            if fig_num not in inserted_figures:
                fig_id = FIGURE_INFO.get(fig_num, ("", ""))[0]
                add_figure_to_doc(doc, fig_num, fig_id, f"Figure {fig_num}: {fig_desc}")
                inserted_figures.add(fig_num)
            i += 1
            continue

        # Pattern 3: Simple 'Figure X: description' (no markdown).
        # NOTE: the colon is REQUIRED here. Making it optional causes body
        # sentences that begin with "Figure 7D places ..." to be misparsed as a
        # figure caption (hijacking the real caption). All genuine captions in
        # the markdown are bracketed (**[Figure ...**) or auto-inserted, so a
        # bare "Figure N: desc" line is the only legitimate Pattern-3 case.
        fig_match3 = re.match(r"^Figure\s+(\d+[a-c]?):\s*(.*)", line.strip())
        if fig_match3:
            fig_num = fig_match3.group(1)
            fig_desc = fig_match3.group(2).strip()
            if fig_desc:
                if fig_num not in inserted_figures:
                    fig_id = FIGURE_INFO.get(fig_num, ("", ""))[0]
                    add_figure_to_doc(doc, fig_num, fig_id, f"Figure {fig_num}: {fig_desc}")
                    inserted_figures.add(fig_num)
                i += 1
                continue

        # Check for table labels: **[Table X: description]** or **[表X：说明]**"
        table_label_match = re.match(r"\*\*\[(Table|表)\s*((?:[A-Z]\.)?\d+[a-c]?)\s*[:：]\s*(.*?)\]\*\*\]?\s*$", line.strip())
        if table_label_match:
            kw = table_label_match.group(1)
            table_num = table_label_match.group(2)
            table_desc = table_label_match.group(3)
            label = "Table" if kw == "Table" else "表"
            sep = ":" if kw == "Table" else "："
            p = doc.add_paragraph()
            run = p.add_run(f"{label} {table_num}{sep} {table_desc}")
            run.bold = True
            run.font.size = Pt(11)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            i += 1
            continue

        # Table caption style: **Table 1.** desc  /  **表 1.** desc  (centered)
        tbl_cap_match = re.match(r"^\*\*(Table|表)\s+((?:[A-Z]\.)?\d+[a-c]?)\.\*\*\s+(.*)$", line.strip())
        if tbl_cap_match:
            label = "Table" if tbl_cap_match.group(1) == "Table" else "表"
            num = tbl_cap_match.group(2)
            desc = tbl_cap_match.group(3)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(f"{label} {num}. {desc}")
            run.bold = True
            run.font.size = Pt(11)
            i += 1
            continue

        # Headings without section numbers
        if line.startswith("#### "):
            doc.add_heading(line[5:].strip(), level=4)
            i += 1
            continue
        elif line.startswith("### "):
            doc.add_heading(line[4:].strip(), level=3)
            i += 1
            continue
        elif line.startswith("## "):
            htext = line[3:].strip()
            if htext in ("Figures",):
                in_figures_section = True
                i += 1
                continue
            in_figures_section = False
            doc.add_heading(htext, level=2)
            i += 1
            continue
        elif line.startswith("# "):
            in_figures_section = False
            doc.add_heading(line[2:].strip(), level=0)
            i += 1
            continue

        # Horizontal rule
        if line.strip() == "---":
            # Before any section break, insert pending figures
            if pending_figures:
                for fig_num in pending_figures:
                    if fig_num not in inserted_figures:
                        info = FIGURE_INFO[fig_num]
                        add_figure_to_doc(doc, fig_num, info[0], f"Figure {fig_num}: {info[1]}")
                        inserted_figures.add(fig_num)
                pending_figures = []
            i += 1
            continue

        # Bullet points
        if line.startswith("- "):
            text = line[2:].strip()
            p = doc.add_paragraph(style="List Bullet")
            add_formatted_text(p, text)
            i += 1
            continue

        # Numbered lists
        num_match = re.match(r"^(\d+)\.\s+(.*)", line)
        if num_match:
            text = num_match.group(2)
            p = doc.add_paragraph(style="List Number")
            add_formatted_text(p, text)
            i += 1
            continue

        # Note lines (footnotes). Also catch the italic "*Note.*" form used in
        # the appendix so the footnote stays glued to its table (no blank gap).
        s = line.strip()
        if s.startswith("Note:") or s.startswith("*Note") or s.startswith("Note.") or s.startswith("R²") or s.startswith("R2"):
            p = doc.add_paragraph()
            add_formatted_text(p, s)
            for run in p.runs:
                run.font.size = Pt(10)
                run.italic = True
            i += 1
            doc.add_paragraph()  # gap before following body text
            continue

        # Regular paragraph
        p = doc.add_paragraph()
        add_formatted_text(p, line.strip())
        i += 1

    # Handle any remaining table buffer
    if table_buffer:
        flush_table(doc, table_buffer, lines, i)

    # Insert any remaining figures at the end
    for fig_num in FIGURE_INFO:
        if fig_num not in inserted_figures:
            info = FIGURE_INFO[fig_num]
            add_figure_to_doc(doc, fig_num, info[0], f"Figure {fig_num}: {info[1]}")
            inserted_figures.add(fig_num)

    print(f"  Figures inserted: {len(inserted_figures)} total ({len(FIGURE_INFO)} numbered figures)")

def main():
    print("Reading markdown file...")
    md_content = read_markdown()

    print("Creating Word document...")
    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    setup_document(doc)

    print("Parsing and generating content...")
    parse_and_generate(doc, md_content)

    print(f"Saving to {OUTPUT_FILE}...")
    doc.save(OUTPUT_FILE)
    print(f"Done! File saved: {OUTPUT_FILE}")
    print(f"File size: {os.path.getsize(OUTPUT_FILE) / 1024:.1f} KB")

if __name__ == "__main__":
    main()