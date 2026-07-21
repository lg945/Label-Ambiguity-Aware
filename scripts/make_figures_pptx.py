"""Generate an editable PPTX (native shapes + textboxes) reproducing the two figures.
All text is editable in PowerPoint. Layout is a reconstruction from the discussed
structure (system cannot read the source PNG pixels).
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn

# ---- palette ----
SAS_BLUE = RGBColor(0x2E, 0x75, 0xB6)
CDRISC_GREEN = RGBColor(0x54, 0x8C, 0x2B)
APNI_PURPLE = RGBColor(0x70, 0x3C, 0xA0)
EPQ_ORANGE = RGBColor(0xED, 0x7D, 0x31)
GREY = RGBColor(0x80, 0x80, 0x80)
RED = RGBColor(0xC0, 0x00, 0x00)
DARK = RGBColor(0x20, 0x20, 0x20)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = RGBColor(0xF2, 0xF2, 0xF2)
SOFTBLUE = RGBColor(0xDE, 0xEB, 0xF7)
SOFTRED = RGBColor(0xF8, 0xD7, 0xD7)
SOFTGREEN = RGBColor(0xE2, 0xEF, 0xDA)

prs = Presentation()
prs.slide_width = Inches(13.33)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]


def box(slide, l, t, w, h, text, fill=None, line=None, fs=11, bold=False,
        color=DARK, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE):
    if fill is not None or (line is not None):
        sp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
        if fill is None:
            sp.fill.background()
        else:
            sp.fill.solid()
            sp.fill.fore_color.rgb = fill
        if line is None:
            sp.line.fill.background()
        else:
            sp.line.color.rgb = line
            sp.line.width = Pt(1)
        sp.shadow.inherit = False
    sh = slide.shapes.add_textbox(l, t, w, h)
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Pt(4)
    tf.margin_right = Pt(4)
    tf.margin_top = Pt(2)
    tf.margin_bottom = Pt(2)
    p = tf.paragraphs[0]
    p.alignment = align
    for i, ln in enumerate(text.split("\n")):
        if i > 0:
            p = tf.add_paragraph()
            p.alignment = align
        r = p.add_run()
        r.text = ln
        r.font.size = Pt(fs)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = "Calibri"
    return sh


def arrow(slide, x1, y1, x2, y2):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
    conn.line.color.rgb = DARK
    conn.line.width = Pt(2)
    ln = conn.line._get_or_add_ln()
    tail = ln.find(qn('a:tailEnd'))
    if tail is None:
        tail = ln.makeelement(qn('a:tailEnd'),
                              {'type': 'triangle', 'w': 'med', 'len': 'med'})
        ln.append(tail)
    else:
        tail.set('type', 'triangle')
        tail.set('w', 'med')
        tail.set('len', 'med')


# =====================================================================
# SLIDE 1 — Graphical Abstract
# =====================================================================
s1 = prs.slides.add_slide(blank)
box(s1, 0, 0.12, 13.33, 0.5, "Graphical Abstract", fs=24, bold=True)
box(s1, 0, 0.58, 13.33, 0.4,
    "A label-ambiguity-aware multi-view ensemble for subthreshold depression risk screening in college students",
    fs=13, color=GREY)

# left column
box(s1, 0.3, 1.2, 2.4, 0.55, "College students\n(N = 1,498)",
    fill=SOFTBLUE, line=SAS_BLUE, fs=13, bold=True)
box(s1, 0.3, 2.05, 2.4, 0.6, "Not flagged by any cutoff\n(double-negative)",
    fill=LIGHT, line=GREY, fs=10)
box(s1, 0.3, 2.85, 2.4, 0.6, "Flagged by ensemble\n(double-subthreshold)",
    fill=SOFTRED, line=RED, fs=10)

# four views
box(s1, 3.0, 1.1, 4.6, 0.4, "Four psychological views", fs=13, bold=True, align=PP_ALIGN.LEFT)
v = [("Anxiety\n(SAS)", SAS_BLUE), ("Resilience\n(CDRISC)", CDRISC_GREEN),
     ("Attentional bias\n(APNI)", APNI_PURPLE), ("Personality\n(EPQ-Neuroticism)", EPQ_ORANGE)]
for i, (txt, col) in enumerate(v):
    box(s1, 3.0 + i * 1.65, 1.55, 1.55, 0.7, txt, fill=col, line=None,
        fs=10, bold=True, color=WHITE)

# teacher / soft label
box(s1, 3.0, 2.55, 6.5, 0.62,
    "Cross-view teacher -> soft label\n(mean of OOF probabilities -> sample-specific soft label in [0,1])",
    fill=LIGHT, line=DARK, fs=11)
box(s1, 3.0, 3.35, 6.5, 0.5,
    "Gaussian-like continuous distribution (soft label)", fs=10, color=GREY)

# ensemble + calibration
box(s1, 3.0, 4.05, 6.5, 0.62,
    "Multi-view ensemble (Stacking)\nMeta-learner: Logistic Regression",
    fill=SOFTGREEN, line=CDRISC_GREEN, fs=11, bold=True)
box(s1, 3.0, 4.85, 6.5, 0.55,
    "Calibration: Isotonic regression -> calibrated risk probability",
    fill=LIGHT, line=DARK, fs=10)

# outcomes
box(s1, 10.1, 1.1, 2.9, 0.4, "Outcomes", fs=13, bold=True, align=PP_ALIGN.LEFT)
box(s1, 10.1, 1.55, 2.9, 1.35,
    "Subthreshold recovery\n84 students (top decile) invisible to both SDS (53) and SAS (50) cutoffs",
    fill=SOFTRED, line=RED, fs=10)
box(s1, 10.1, 3.05, 2.9, 1.05,
    "Deployable short form\n20-item scale (LAA-SF20)\nAUC = 0.932 (approx 91-item AUC = 0.941)",
    fill=SOFTBLUE, line=SAS_BLUE, fs=10)
box(s1, 10.1, 4.25, 2.9, 1.05,
    "Model-disagreement routing\nHigh-disagreement cases\nrouted to human review",
    fill=LIGHT, line=DARK, fs=10)

# bottom metric bar
mb = [("Discrimination:\nAUC = 0.941 (95% CI 0.931-0.951)", SAS_BLUE),
      ("Calibration:\nBrier score = 0.0919 (after Isotonic)", CDRISC_GREEN),
      ("Subthreshold benefit:\nall 84 double-subthreshold students identified", RED),
      ("Interpretability:\nSHAP reveals anxiety-dominant contributions", APNI_PURPLE)]
for i, (txt, col) in enumerate(mb):
    box(s1, 0.3 + i * 3.25, 6.05, 3.05, 1.1, txt, fill=LIGHT, line=col, fs=10, bold=True)

# arrows
arrow(s1, Inches(2.7), Inches(1.45), Inches(3.0), Inches(1.45))
arrow(s1, Inches(6.25), Inches(2.25), Inches(6.25), Inches(2.55))
arrow(s1, Inches(6.25), Inches(3.85), Inches(6.25), Inches(4.05))
arrow(s1, Inches(9.5), Inches(4.4), Inches(10.1), Inches(4.4))


# =====================================================================
# SLIDE 2 — Figure 3 Pipeline
# =====================================================================
s2 = prs.slides.add_slide(blank)
box(s2, 0, 0.15, 13.33, 0.5,
    "Figure 3. Pipeline of the label-ambiguity-aware multi-view ensemble", fs=20, bold=True)

# step 1
box(s2, 0.3, 0.8, 5.0, 0.4, "1. Four psychological views", fs=13, bold=True, align=PP_ALIGN.LEFT)
for i, (txt, col) in enumerate(v):
    box(s2, 0.3 + i * 1.45, 1.25, 1.35, 0.6, txt, fill=col, line=None,
        fs=9, bold=True, color=WHITE)

# step 2
box(s2, 0.3, 2.1, 6.5, 0.4, "2. Cross-view teacher (OOF predictions)", fs=13, bold=True, align=PP_ALIGN.LEFT)
rf = [("RF (OOF)", SAS_BLUE), ("RF (OOF)", CDRISC_GREEN), ("RF (OOF)", APNI_PURPLE), ("RF (OOF)", EPQ_ORANGE)]
for i, (txt, col) in enumerate(rf):
    box(s2, 0.3 + i * 1.4, 2.55, 1.25, 0.55, txt, fill=col, line=None, fs=9, bold=True, color=WHITE)
box(s2, 6.1, 2.55, 1.5, 0.55, "Mean\n(probability)", fill=LIGHT, line=DARK, fs=9, bold=True)
box(s2, 7.9, 2.55, 1.8, 0.55, "Soft label\n(sample-specific)", fill=LIGHT, line=DARK, fs=9, bold=True)

# step 3
box(s2, 0.3, 3.9, 6.0, 0.4, "3. Multi-view ensemble (Stacking)", fs=13, bold=True, align=PP_ALIGN.LEFT)
box(s2, 0.3, 4.35, 6.0, 0.6,
    "Meta-learner: Logistic Regression\n(OOF predictions from base learners)",
    fill=SOFTGREEN, line=CDRISC_GREEN, fs=10)

# step 4
box(s2, 0.3, 5.05, 6.0, 0.4, "4. Calibration (Isotonic regression)", fs=13, bold=True, align=PP_ALIGN.LEFT)
box(s2, 0.3, 5.5, 6.0, 0.55, "Calibrated risk probability", fill=LIGHT, line=DARK, fs=10)

# step 5 downstream
box(s2, 0.3, 6.2, 6.0, 0.4, "5. Downstream applications", fs=13, bold=True, align=PP_ALIGN.LEFT)
dn = [("Subthreshold recovery", SOFTRED, RED),
      ("Short form\n(20 items)", SOFTBLUE, SAS_BLUE),
      ("Model-disagreement\nrouting", LIGHT, DARK)]
for i, (txt, fill, line) in enumerate(dn):
    box(s2, 0.3 + i * 2.1, 6.65, 1.95, 0.7, txt, fill=fill, line=line, fs=9)

# vertical arrows between steps
arrow(s2, Inches(2.7), Inches(1.85), Inches(2.7), Inches(2.1))
arrow(s2, Inches(2.7), Inches(3.1), Inches(2.7), Inches(3.9))
arrow(s2, Inches(2.7), Inches(4.95), Inches(2.7), Inches(5.05))
arrow(s2, Inches(2.7), Inches(6.05), Inches(2.7), Inches(6.2))

out = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\paper\figures_editable.pptx"
prs.save(out)
print("saved", out)
