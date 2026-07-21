# -*- coding: utf-8 -*-
"""LaTeX math string -> Word OMML or image-based equation.

The historical path was LaTeX -> MathML (latex2mathml) -> OMML (<m:oMath>).
Word's rendering of the resulting OMML proved unreliable for nested accents,
subscripts and superscripts in this environment, so the default entry point
`add_equation` now renders the equation as a high-DPI PNG using matplotlib
mathtext and inserts the image into the document. The OMML converter is kept
as a fallback for reference.
"""
import io
import re

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches
from PIL import Image

import matplotlib
matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt

# legacy OMML imports (kept for the fallback converter)
from latex2mathml.converter import convert
from lxml import etree

M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

# accent character -> OMML m:chr value
_ACCENTS = {
    "^": "^", "\u005e": "^", "\u02c6": "^", "\u02c7": "^",
    "~": "~", "\u007e": "~", "\u02c9": "~",
    "\u00af": "\u00af", "\u2192": "\u2192", "\u00b7": "\u00b7",
}


def _m(tag):
    return etree.QName(M, tag)


def _text(node):
    return "".join(node.itertext())


def _run(parent, text, italic=False, plain=False):
    r = etree.SubElement(parent, _m("r"))
    rPr = etree.SubElement(r, _m("rPr"))
    rf = etree.SubElement(rPr, _m("rFonts"))
    rf.set(_m("ascii"), "Cambria Math")
    rf.set(_m("hAnsi"), "Cambria Math")
    if italic:
        etree.SubElement(rPr, _m("i"))
    if plain:
        sty = etree.SubElement(rPr, _m("sty"))
        sty.set(_m("val"), "p")
    t = etree.SubElement(r, _m("t"))
    t.set(XML_SPACE, "preserve")
    t.text = text
    return r


def _convert(node, parent):
    if not isinstance(node.tag, str):
        return
    tag = node.tag.split("}")[-1]
    if tag in ("math", "mrow", "semantics"):
        for c in node:
            _convert(c, parent)
        return
    if tag in ("mi", "mn", "mo", "mtext"):
        txt = _text(node)
        if not txt:
            return
        mv = node.get("mathvariant", "")
        italic = (tag == "mi") and (len(txt) == 1) and txt.isalpha() and (mv != "normal")
        plain = (tag != "mi") or (len(txt) != 1) or (mv == "normal")
        _run(parent, txt, italic=italic, plain=plain)
        return
    if tag == "mspace":
        return
    if tag == "msub":
        el = etree.SubElement(parent, _m("sub"))
        _arg_fill(el, "e", node[0])
        _arg_fill(el, "sub", node[1])
        return
    if tag == "msup":
        el = etree.SubElement(parent, _m("sup"))
        _arg_fill(el, "e", node[0])
        _arg_fill(el, "sup", node[1])
        return
    if tag == "msubsup":
        el = etree.SubElement(parent, _m("subSup"))
        _arg_fill(el, "e", node[0])
        _arg_fill(el, "sub", node[1])
        _arg_fill(el, "sup", node[2])
        return
    if tag == "mfrac":
        el = etree.SubElement(parent, _m("f"))
        _arg_fill(el, "num", node[0])
        _arg_fill(el, "den", node[1])
        return
    if tag in ("mover", "munder"):
        el = etree.SubElement(parent, _m("acc"))
        accPr = etree.SubElement(el, _m("accPr"))
        ch = etree.SubElement(accPr, _m("chr"))
        ch.set(_m("val"), _ACCENTS.get(_text(node[1]), "^"))
        _arg_fill(el, "e", node[0])
        return
    if tag == "msqrt":
        el = etree.SubElement(parent, _m("rad"))
        deg = etree.SubElement(el, _m("deg"))
        etree.SubElement(deg, _m("e"))  # empty degree => square root
        _arg_fill(el, "e", node[0])
        return
    if tag == "mroot":
        el = etree.SubElement(parent, _m("rad"))
        _arg_fill(el, "deg", node[1])
        _arg_fill(el, "e", node[0])
        return
    if tag == "mstyle":
        for c in node:
            _convert(c, parent)
        return
    # fallback
    _run(parent, _text(node), plain=True)


def _arg_fill(parent, arg_tag, node):
    a = etree.SubElement(parent, _m(arg_tag))
    _convert(node, a)
    return a


def latex_to_oMath(latex):
    """Return an lxml <m:oMath> element for the given LaTeX string (legacy OMML)."""
    mathml = convert(latex)
    root = etree.fromstring(mathml.encode("utf-8"))
    omath = etree.Element(_m("oMath"))
    _convert(root, omath)
    return omath


def split_number(eq_text):
    """Strip \\quad/\\qquad and separate a trailing '(N)' equation number."""
    eq_text = eq_text.replace("\\quad", " ").replace("\\qquad", " ")
    m = re.search(r"^(.*?)\s*\((\d+)\)\s*$", eq_text, re.DOTALL)
    if m:
        return m.group(1).strip(), m.group(2)
    return eq_text.strip(), None


def _render_equation_image(latex, fontsize=12, dpi=300):
    """Render a LaTeX display equation as a high-DPI PNG using matplotlib mathtext.

    Returns a BytesIO buffer containing the PNG.
    """
    # Wrap in $ for mathtext rendering
    text = f"${latex}$"
    # Generous figure size; tight bbox crops to the actual ink
    fig = plt.figure(figsize=(12, 1.5), dpi=dpi)
    fig.text(0.5, 0.5, text, ha="center", va="center", fontsize=fontsize)
    buf = io.BytesIO()
    fig.savefig(
        buf,
        format="png",
        dpi=dpi,
        bbox_inches="tight",
        pad_inches=0.05,
        transparent=True,
    )
    plt.close(fig)
    buf.seek(0)
    return buf


def add_equation(doc, eq_text):
    """Add a centered, crisp equation image to `doc`, with an optional number."""
    latex, num = split_number(eq_text)
    buf = _render_equation_image(latex)

    # Determine native width from the PNG, cap at 6.0 inches so wide equations
    # do not overflow the page.
    img = Image.open(buf)
    dpi = img.info.get("dpi", (300, 300))[0] or 300
    native_width = img.width / float(dpi)
    width = min(native_width, 6.0)
    buf.seek(0)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(buf, width=Inches(width))
    if num:
        p.add_run(" (%s)" % num)
    return p


def add_inline_math(paragraph, latex, height_in=0.18):
    """Render a short inline LaTeX expression as a small transparent PNG and
    insert it as a run *inside* `paragraph` so it flows with the text.

    Falls back to the literal `$...$` token if rendering fails, so a single
    bad expression can never break the document build.
    """
    try:
        buf = _render_equation_image(latex, fontsize=11, dpi=300)
        run = paragraph.add_run()
        run.add_picture(buf, height=Inches(height_in))
    except Exception:
        paragraph.add_run("$%s$" % latex)
