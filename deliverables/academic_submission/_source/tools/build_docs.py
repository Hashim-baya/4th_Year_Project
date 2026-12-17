"""Build the academic submission documents (.docx) from Markdown sources.

Each source in ../documents/*.md starts with a front-matter block and may pull in
approved repository documents with ::include directives, so the approved text is
reused verbatim instead of being retyped. Mermaid/PlantUML blocks in included files
are replaced by the figures rendered by diagrams.py (same source file and block order).

Formatting (proposed defaults, NOT official Egerton University rules):
A4, 1-inch margins, Times New Roman 12 pt body, 1.5 line spacing, justified;
chapter headings 14 pt bold, sub-headings 12 pt bold; roman page numbers for the
preliminary pages, arabic from the first chapter; automatic TOC, list of figures and
list of tables (Word fields, refreshed by update_and_export.ps1); APA 7 references.

Usage:  python build_docs.py [name ...]      (names = source file stems; default all)

Directives (one per line):
  ::include <repo path> [sections=1,2,4-6] [level=N] [keep_intro] [keep_refs] [skip_figs=a,b]
  ::toc  ::lof  ::lot  ::pagebreak  ::body  ::appendices  ::references
  ::figure <diagram name> | <caption>
  ::note <text>          (shaded note box)
Inline: **bold**, *italic*, `code`, [text](link), <br/>, [[placeholder]] (highlighted).
Heading suffix {-} = unnumbered. "Table: caption" line directly before a table.
"""
from __future__ import annotations

import json
import tempfile
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor
from PIL import Image

TOOLS = Path(__file__).resolve().parent
SRC = TOOLS.parent / "documents"
OUT = TOOLS.parent.parent  # deliverables/academic_submission
REPO = OUT.parent.parent
DIAG = OUT / "12_supporting_materials" / "diagrams"
FONT = "Times New Roman"
PROJECT_TITLE = "School-Level Performance and Resource Allocation Analytics System"
# Confirmed by the student (2026-12-06). Used on every title page.
STUDENT = "Hashim Baya Nassoro"
REG_NO = "S13/02928/23"
FACULTY = "Faculty of Science"
DEPARTMENT = "Department of Computer Science"
SUPERVISOR = "Dr. Bosire"
DEGREE = "BSc Computer Science"

MANIFEST = {}
for d in json.loads((DIAG / "diagram_manifest.json").read_text(encoding="utf-8"))["diagrams"]:
    MANIFEST[(d["source_file"], d["block_index"])] = d
BY_NAME = {d["name"]: d for d in MANIFEST.values()}


# ----------------------------------------------------------------------------- references
def load_references():
    text = (REPO / "docs" / "REFERENCES.md").read_text(encoding="utf-8")
    block = text.split("## 2. Reference list (APA 7)")[1].split("## 3.")[0]
    entries = []
    for line in block.splitlines():
        if not line.startswith("- "):
            continue
        e = line[2:].strip()
        m = re.match(r"(.+?)\s\((\d{4}|n\.d\.-[ab]|n\.d\.)[a-z]?(?:,[^)]*)?\)\.", e)
        if not m:
            raise SystemExit("cannot parse reference: " + e)
        auth, year = m.group(1), m.group(2)
        first = auth.split(",")[0].strip().rstrip(".")
        if first.startswith("ISO/IEC/IEEE"):
            keys = ["ISO/IEC/IEEE"]
        elif first.startswith("OWASP"):
            keys = ["OWASP"]
        elif first == "World Wide Web Consortium" or first.startswith("W3C"):
            keys = ["W3C", "World Wide Web Consortium"]
        elif first.startswith("United Nations"):
            keys = ["United Nations"]
        else:
            keys = [first]
        entries.append({"text": e, "keys": keys, "year": year, "first": first})
    return entries


REFS = load_references()


SOURCE_REF_LINES: list = []
TITLE_ALIASES = {  # citations by title used in the approved documents
    ("Republic of Kenya", "2019"): r"Data Protection Act,? (?:No\. 24 of )?2019",
    ("Republic of Kenya", "2013"): r"Basic Education Act,? (?:No\. 14 of )?2013",
    ("W3C", "2018"): r"WCAG 2\.1",
}


def cited_refs(doc_text: str):
    """Entries cited in the text (author/organisation within 60 characters of the year, or a known
    title alias) plus the entries of the reference lists of the included source documents."""
    out = []
    for r in REFS:
        if any(r["first"].startswith(k[0]) and r["year"] == k[1] and re.search(pt, doc_text)
               for k, pt in TITLE_ALIASES.items()):
            out.append(r)
            continue
        if any(l.startswith(r["first"]) and f"({r['year']})" in l for l in SOURCE_REF_LINES):
            out.append(r)
            continue
        y = re.escape(r["year"])
        for k in r["keys"]:
            kk = re.escape(k)
            if k == "UNESCO":
                kk = r"UNESCO(?! Institute)"
            pat = rf"{kk}[^()\n]{{0,60}}?{y}|{kk}[^\n]{{0,8}}\({y}"
            if r["year"] == "2018" and k == "ISO/IEC/IEEE":
                pat = r"ISO/IEC/IEEE[ ]?29148"
            if k == "OWASP":
                pat = {"2025": r"OWASP Top 10", "n.d.-a": r"(?i)CSV[ -]injection", "n.d.-b": r"(?i)file[ -]upload cheat"}.get(r["year"], r"OWASP")
            if re.search(pat, doc_text):
                out.append(r)
                break
    # sort APA-style by text
    return sorted(out, key=lambda r: re.sub(r"[^a-z0-9 ]", "", r["text"].lower()))


def unmatched_citations(doc_text: str):
    known = {k for r in REFS for k in r["keys"]}
    for r in REFS:
        known.update(re.findall(r"[A-Z][A-Za-z'\-]+", r["text"].split("(")[0]))
    bad = set()
    for m in re.finditer(r"([A-Z][A-Za-z'\-]+)(?: et al\.| & [A-Z][A-Za-z'\-]+)?,? \(?((?:19|20)\d{2})[a-z]?\)?", doc_text):
        name = m.group(1)
        if name in {"Figure", "Table", "Version", "Phase", "Week", "December", "January", "Python", "Act", "Kenya",
                    "Since", "In", "From", "The", "Top", "WCAG", "Cap", "Section", "Release", "Edition", "May",
                    "June", "November", "September", "October", "April", "March", "February", "July", "August",
                    "Sprint", "Grade", "Form", "Std", "Class", "Year", "KCSE", "KCPE", "SDG", "Draft", "No", "Agenda",
                    "Excel", "Windows", "Office", "Standard", "Article", "Report", "Constitution", "Order", "Edn",
                    "CBC", "Foundation", "Data", "Protection", "Education", "Basic", "Calendar", "UTC", "EAT", "PostgreSQL"}:
            continue
        if not any(name in k for k in known):
            bad.add(m.group(0))
    return sorted(bad)


# ----------------------------------------------------------------------------- styles
def set_cell_shading(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def set_par_shading(p, hex_fill):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    pPr.append(shd)


def set_par_border(p, side="left", sz=18, color="5A6B8C"):
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    el = OxmlElement(f"w:{side}")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(sz))
    el.set(qn("w:space"), "6")
    el.set(qn("w:color"), color)
    bdr.append(el)
    pPr.append(bdr)


def style_font(style, size, bold=False, italic=False, color=None):
    f = style.font
    f.name = FONT
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    if color:
        f.color.rgb = RGBColor.from_string(color)
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(a), FONT)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rfonts.get(qn(a)) is not None:
            del rfonts.attrib[qn(a)]


def para_format(style, before=0, after=6, line=1.5, align=None, keep_next=False, indent=None, first=None):
    pf = style.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if align is not None:
        pf.alignment = align
    pf.keep_with_next = keep_next
    if indent is not None:
        pf.left_indent = indent
    if first is not None:
        pf.first_line_indent = first


def setup_styles(doc):
    st = doc.styles
    normal = st["Normal"]
    style_font(normal, 12)
    para_format(normal, 0, 8, 1.5, WD_ALIGN_PARAGRAPH.JUSTIFY)
    for i, (size, before, after) in enumerate([(14, 18, 12), (12, 14, 8), (12, 10, 6), (12, 8, 4)], start=1):
        h = st[f"Heading {i}"]
        style_font(h, size, bold=True, italic=(i == 4), color="000000")
        para_format(h, before, after, 1.5, WD_ALIGN_PARAGRAPH.LEFT, keep_next=True)
        h.paragraph_format.keep_together = True
        h.paragraph_format.widow_control = True
    # heading 1 always starts on a new page (chapters / main sections)
    st["Heading 1"].paragraph_format.page_break_before = True

    def add(name, base="Normal", kind=WD_STYLE_TYPE.PARAGRAPH):
        try:
            return st[name]
        except KeyError:
            s = st.add_style(name, kind)
            if base:
                s.base_style = st[base]
            return s

    s = add("Prelim Heading")
    style_font(s, 14, bold=True)
    para_format(s, 0, 12, 1.5, WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
    s.paragraph_format.page_break_before = True
    # outline level 0 so that prelim headings like Abstract appear in the TOC
    pPr = s.element.get_or_add_pPr()
    ol = OxmlElement("w:outlineLvl")
    ol.set(qn("w:val"), "0")
    pPr.append(ol)

    s = add("TOC Title")
    style_font(s, 14, bold=True)
    para_format(s, 0, 12, 1.5, WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
    s.paragraph_format.page_break_before = True

    for name, size, bold, italic in [("Figure Caption", 11, False, False), ("Table Caption", 11, False, False)]:
        s = add(name)
        style_font(s, size, bold, italic)
        para_format(s, 4, 10, 1.0, WD_ALIGN_PARAGRAPH.CENTER, keep_next=(name == "Table Caption"))
    s = add("Figure Image")
    para_format(s, 6, 2, 1.0, WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
    s = add("Table Text")
    style_font(s, 10)
    para_format(s, 1, 1, 1.0, WD_ALIGN_PARAGRAPH.LEFT)
    s = add("Code Block")
    style_font(s, 9)
    s.font.name = "Consolas"
    para_format(s, 0, 0, 1.0, WD_ALIGN_PARAGRAPH.LEFT)
    s = add("Note Box")
    style_font(s, 11)
    para_format(s, 6, 10, 1.15, WD_ALIGN_PARAGRAPH.LEFT, indent=Cm(0.3))
    s = add("Title Page")
    style_font(s, 12)
    para_format(s, 0, 6, 1.15, WD_ALIGN_PARAGRAPH.CENTER)
    s = add("Ref Entry")
    style_font(s, 12)
    para_format(s, 0, 8, 1.5, WD_ALIGN_PARAGRAPH.LEFT, indent=Inches(0.5), first=Inches(-0.5))
    for lvl in (1, 2, 3):
        try:
            t = st[f"TOC {lvl}"]
        except KeyError:
            t = st.add_style(f"TOC {lvl}", WD_STYLE_TYPE.PARAGRAPH)
            t.base_style = st["Normal"]
        style_font(t, 12, bold=(lvl == 1))
        para_format(t, 0, 2, 1.15, WD_ALIGN_PARAGRAPH.LEFT, indent=Cm(0.6 * (lvl - 1)))
    try:
        tof = st["Table of Figures"]
    except KeyError:
        tof = st.add_style("Table of Figures", WD_STYLE_TYPE.PARAGRAPH)
        tof.base_style = st["Normal"]
    style_font(tof, 12)
    para_format(tof, 0, 2, 1.15, WD_ALIGN_PARAGRAPH.LEFT)
    for name in ("List Bullet", "List Bullet 2", "List Number"):
        s = st[name]
        style_font(s, 12)
        para_format(s, 0, 4, 1.5, WD_ALIGN_PARAGRAPH.JUSTIFY)


def setup_section(section):
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(section, side, Inches(1))
    section.header_distance = Cm(1.25)
    section.footer_distance = Cm(1.25)


def add_field(paragraph, instr, placeholder=""):
    run = paragraph.add_run()
    b = OxmlElement("w:fldChar")
    b.set(qn("w:fldCharType"), "begin")
    b.set(qn("w:dirty"), "true")
    run._r.append(b)
    run2 = paragraph.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {instr} "
    run2._r.append(it)
    run3 = paragraph.add_run()
    s = OxmlElement("w:fldChar")
    s.set(qn("w:fldCharType"), "separate")
    run3._r.append(s)
    paragraph.add_run(placeholder)
    run5 = paragraph.add_run()
    e = OxmlElement("w:fldChar")
    e.set(qn("w:fldCharType"), "end")
    run5._r.append(e)


def page_number_footer(section, fmt):
    sectPr = section._sectPr
    pg = sectPr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        sectPr.append(pg)
    pg.set(qn("w:fmt"), fmt)
    pg.set(qn("w:start"), "1")
    section.footer.is_linked_to_previous = False
    fp = section.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.style = section.part.document.styles["Normal"] if False else fp.style
    add_field(fp, "PAGE", "1")
    for r in fp.runs:
        r.font.name = FONT
        r.font.size = Pt(11)


# ----------------------------------------------------------------------------- inline
INLINE = re.compile(r"(\*\*.+?\*\*|(?<![\w*])\*(?!\s)[^*]+?\*(?!\w)|`[^`]+`|\[\[.+?\]\]|\[[^\]]+\]\([^)]+\)|<br\s*/?>|\\[*_`\[\]#|<>])")


def clean_inline(text: str) -> str:
    text = re.sub(r"<!--.*?-->", "", text)
    text = text.replace("&nbsp;", " ").replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
    text = re.sub(r"<sup>(.*?)</sup>", r"^\1", text)
    text = re.sub(r"</?(?:sub|span|b|i|u|small)[^>]*>", "", text)
    return text


def add_inline(p, text, base_bold=False, base_italic=False, size=None):
    text = clean_inline(text)
    pos = 0
    for m in INLINE.finditer(text):
        if m.start() > pos:
            _run(p, text[pos:m.start()], base_bold, base_italic, size=size)
        tok = m.group(0)
        if tok.startswith("**"):
            add_inline(p, tok[2:-2], True, base_italic, size)
        elif tok.startswith("[["):
            r = _run(p, "[" + tok[2:-2] + "]", base_bold, base_italic, size=size)
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        elif tok.startswith("*"):
            add_inline(p, tok[1:-1], base_bold, True, size)
        elif tok.startswith("`"):
            r = _run(p, tok[1:-1], base_bold, base_italic, size=(size or 12) - 1)
            r.font.name = "Consolas"
        elif tok.startswith("["):
            mm = re.match(r"\[([^\]]+)\]\(([^)]+)\)", tok)
            label, url = mm.group(1), mm.group(2)
            add_inline(p, label, base_bold, base_italic, size)
        elif tok.startswith("<br"):
            p.add_run().add_break()
        elif tok.startswith("\\"):
            _run(p, tok[1], base_bold, base_italic, size=size)
        pos = m.end()
    if pos < len(text):
        _run(p, text[pos:], base_bold, base_italic, size=size)


def _run(p, t, bold, italic, size=None):
    r = p.add_run(t)
    r.bold = bold or None
    r.italic = italic or None
    if size:
        r.font.size = Pt(size)
    return r


# ----------------------------------------------------------------------------- markdown preprocessing
def strip_heading_number(t: str) -> str:
    t = re.sub(r"^(?:\d+(?:\.[\dA-Z]+)*\.?|[A-Z]\.\d+(?:\.\d+)*\.?|[A-Z]\.)\s+", "", t.strip())
    return t


def read_include(spec: str):
    parts = spec.split()
    path = parts[0]
    opts = {}
    for o in parts[1:]:
        if "=" in o:
            k, v = o.split("=", 1)
            opts[k] = v
        else:
            opts[o] = True
    text = (REPO / path).read_text(encoding="utf-8")
    lines = text.splitlines()
    # mark diagram blocks with their index
    out, idx, i = [], 0, 0
    skip_figs = set(str(opts.get("skip_figs", "")).split(",")) - {""}
    while i < len(lines):
        ln = lines[i]
        if re.match(r"^```(mermaid|plantuml)", ln.strip()):
            idx += 1
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith("```"):
                j += 1
            d = MANIFEST.get((path, idx))
            # drop the following "*Figure n. caption*" line
            k = j + 1
            while k < len(lines) and not lines[k].strip():
                k += 1
            cap = None
            if k < len(lines) and re.match(r"^\*?\*?Figure \d+[.:]", lines[k].strip()):
                cap = re.sub(r"^\*?\*?Figure \d+[.:]\*?\*?\s*", "", lines[k].strip()).rstrip("*").strip()
                j = k
            if d and d["name"] not in skip_figs:
                out.append(f"::figure {d['name']} | {cap or d['caption']}")
            elif d:
                while out and not out[-1].strip():
                    out.pop()
                if out and out[-1].strip().endswith(":") and len(out[-1]) < 60:
                    out.pop()
            i = j + 1
            continue
        out.append(ln)
        i += 1
    lines = out
    # drop the one-line "Status/Version" style metadata directly under the H1 unless keep_intro
    body = []
    seen_h2 = False
    if not any(l.startswith("## ") for l in lines):
        first = next((k for k, l in enumerate(lines) if re.match(r"^#{3,} ", l)), None)
        if first is None:  # no sub-headings: everything after the H1 title and its metadata lines
            first = 1
        lines = ["## __start__"] + lines[first:]
    in_code = False
    for ln in lines:
        if ln.strip().startswith("```"):
            in_code = not in_code
        if ln.startswith("# ") and not in_code:
            continue
        if ln.startswith("## "):
            seen_h2 = True
        if not seen_h2 and not opts.get("keep_intro"):
            continue
        body.append(ln)
    # split into H2 sections
    secs, cur = [], None
    pre = []
    for ln in body:
        if ln.startswith("## "):
            cur = [ln]
            secs.append(cur)
        elif cur is None:
            pre.append(ln)
        else:
            cur.append(ln)
    for sct in (secs if "sections" not in opts else []):  # whole-file include: keep its verified reference list
        if re.match(r"^## (\d+\.\s*)?(References|Reference list)\b", sct[0]):
            SOURCE_REF_LINES.extend(l[2:] for l in sct if l.startswith("- "))
    if not opts.get("keep_refs"):
        secs = [s for s in secs if not re.match(r"^## (\d+\.\s*)?(References|Reference list)\b", s[0])]
    if "sections" in opts:
        want = []
        for tok in str(opts["sections"]).split(","):
            if "-" in tok and tok.split("-")[0].isdigit():
                a, b = tok.split("-")
                want += [str(x) for x in range(int(a), int(b) + 1)]
            else:
                want.append(tok)
        sel = []
        for w in want:
            for s in secs:
                num = re.match(r"^## (\d+|[A-Z])\.?\s", s[0])
                if (num and num.group(1) == w) or (not w.isdigit() and len(w) > 1 and w.lower() in s[0].lower()):
                    if s not in sel:
                        sel.append(s)
        secs = sel
    lines = pre + [ln for s in secs for ln in s if ln != "## __start__"]
    # shift heading levels: H2 -> level
    level = int(opts.get("level", 2))
    shift = int(opts["shift"]) if "shift" in opts else level - 2
    res = []
    in_code = False
    for ln in lines:
        if ln.strip().startswith("```"):
            in_code = not in_code
        if not in_code:
            m = re.match(r"^(#{2,6}) (.*)$", ln)
            if ln.strip() == "---":
                ln = ""
            if m:
                n = max(1, min(4, len(m.group(1)) + shift))
                ln = "#" * n + " " + m.group(2)
        res.append(ln)
    return res


def expand(lines):
    out = []
    for ln in lines:
        if ln.startswith("::include "):
            out += expand(read_include(ln[len("::include "):].strip()))
        else:
            out.append(ln)
    return out


# ----------------------------------------------------------------------------- builder
class Builder:
    def __init__(self, meta, lines):
        self.meta = meta
        self.lines = lines
        self.doc = Document()
        setup_styles(self.doc)
        if meta.get("compact"):  # short documents: chapters do not start on a new page
            self.doc.styles["Heading 1"].paragraph_format.page_break_before = False
        setup_section(self.doc.sections[0])
        self.counters = [0, 0, 0, 0]
        self.appendix = False
        self.in_body = False
        self.fig = 0
        self.tab = 0
        self.last_heading = ""
        self.heading_tables = {}
        self.pending_caption = None
        self.warnings = []
        self.figures = []
        self.is_land = False
        self.pending_portrait = False
        self.land_break_added = 0
        self.text_for_refs = "\n".join(lines)

    # numbering ---------------------------------------------------------
    def chap(self):
        if self.appendix:
            return chr(ord("A") + self.counters[0] - 1)
        return str(self.counters[0]) if self.counters[0] else ""

    def number_label(self, kind):
        c = self.chap()
        if kind == "fig":
            self.fig += 1
            n = self.fig
        else:
            self.tab += 1
            n = self.tab
        return f"{c}.{n}" if c and self.in_body else str(n)

    # elements ----------------------------------------------------------
    def heading(self, level, text):
        unnumbered = text.rstrip().endswith("{-}")
        text = text.replace("{-}", "").strip()
        text = strip_heading_number(clean_inline(re.sub(r"\*\*|`", "", text)))
        self.last_heading = text
        if not self.in_body:
            p = self.doc.add_paragraph(style="Prelim Heading" if level == 1 else "Heading 2")
            if level != 1:
                p.style = self.doc.styles["Heading 3"]
            add_inline(p, text)
            return
        if unnumbered:
            p = self.doc.add_paragraph(style=f"Heading {level}")
            if level == 1:
                p.style = self.doc.styles["Heading 1"]
            p.add_run(text)
            return
        self.counters[level - 1] += 1
        for k in range(level, 4):
            self.counters[k] = 0
        if level == 1:
            self.fig = self.tab = 0
        if self.appendix:
            nums = [chr(ord("A") + self.counters[0] - 1)] + [str(c) for c in self.counters[1:level]]
            label = ".".join(nums)
            if level == 1:
                label = f"Appendix {label}:"
        else:
            nums = [str(c) for c in self.counters[:level]]
            label = ".".join(nums)
            if level == 1 and self.meta.get("chapter_label"):
                label = f"Chapter {label}:"
        p = self.doc.add_paragraph(style=f"Heading {level}")
        p.add_run(f"{label}  " if level > 1 else f"{label} ")
        add_inline(p, text)
        if level == 1 and self.meta.get("chapter_label") and not self.appendix:
            pass

    def paragraph(self, text, style=None):
        p = self.doc.add_paragraph(style=style)
        add_inline(p, text)
        return p

    def list_item(self, text, ordered, depth, num=None):
        if ordered:
            p = self.doc.add_paragraph()
            ind = 0.63 + 0.63 * depth
            p.paragraph_format.left_indent = Cm(ind)
            p.paragraph_format.first_line_indent = Cm(-0.63)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.add_run(f"{num}.\t")
            pPr = p._p.get_or_add_pPr()
            tabs = OxmlElement("w:tabs")
            t = OxmlElement("w:tab")
            t.set(qn("w:val"), "left")
            t.set(qn("w:pos"), str(int(ind / 2.54 * 1440)))
            tabs.append(t)
            pPr.append(tabs)
        else:
            p = self.doc.add_paragraph(style="List Bullet" if depth == 0 else "List Bullet 2")
        add_inline(p, text)

    def note(self, text):
        p = self.doc.add_paragraph(style="Note Box")
        set_par_shading(p, "EEF2F8")
        set_par_border(p)
        add_inline(p, text)

    def code(self, lines):
        longest = max((len(l) for l in lines), default=1)
        size = max(6.5, min(9.0, 6.1 * 72 / (0.6 * max(longest, 1))))
        size = int(size * 2) / 2
        for ln in lines:
            p = self.doc.add_paragraph(style="Code Block")
            set_par_shading(p, "F2F2F2")
            r = p.add_run(ln if ln else " ")
            r.font.size = Pt(size)
            r.font.name = "Consolas"
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    def figure(self, name, caption):
        d = BY_NAME.get(name)
        png = DIAG / f"{name}.png"
        if not png.exists():
            self.warnings.append(f"missing figure {name}")
            return
        im = Image.open(png)
        w, h = im.size
        dpi = (im.info.get("dpi") or (220, 220))[0]
        W, H = w / dpi, h / dpi
        s_port = min(6.27 / W, 8.3 / H, 1.0)
        s_land = min(9.69 / W, 5.6 / H, 1.0)
        landscape = self.in_body and s_land > 1.15 * s_port
        if landscape:
            if self.is_land:  # already on a landscape page: start a new one unless a break was just added
                self.pending_portrait = False
                if self.land_break_added:
                    carried = self.land_break_added - 1
                else:
                    self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
                    carried = 0
                self.land_break_added = 0
            else:
                carried = self._orient(True)
            maxw, maxh = 9.69, 5.25 - 0.5 * carried - (0.2 if len(caption) > 110 else 0)
        else:
            maxw, maxh = 6.27, float(self.meta.get("fig_max_h", 8.0))
        if w / h >= maxw / maxh:
            width = Inches(maxw)
        else:
            width = Inches(maxh * w / h)
        # small diagrams should not be blown up beyond ~ their 160 dpi size
        if W < width.inches:
            width = Inches(max(W, 3.2))
        p = self.doc.add_paragraph(style="Figure Image")
        p.add_run().add_picture(str(embed_copy(png, width.inches)), width=width)
        lab = self.number_label("fig")
        c = self.doc.add_paragraph(style="Figure Caption")
        r = c.add_run(f"Figure {lab}: ")
        r.bold = True
        add_inline(c, caption.strip().rstrip("."))
        c.add_run(".")
        src = d["source_file"] if d else ""
        self.figures.append((lab, name, caption, src))
        if landscape:
            n = self.doc.add_paragraph(style="Table Text")
            n.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_inline(n, f"*Full-size vector version: 12_supporting_materials/diagrams/{name}.pdf*", size=9)
            self.pending_portrait = True

    def settle(self, line, ahead=()):
        """Return to portrait after a landscape figure unless the next element is another landscape figure
        (possibly preceded by its headings, which then start a new landscape page)."""
        if not self.pending_portrait or not line.strip():
            return
        if line.startswith("::figure") and self.wants_landscape(line[8:].split("|")[0].strip()):
            return
        seq = [line] + [a for a in ahead if a.strip()]
        k = 0
        while k < len(seq) and seq[k].startswith("#"):
            k += 1
        if 0 < k < len(seq) and seq[k].startswith("::figure") and self.wants_landscape(seq[k][8:].split("|")[0].strip()):
            self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            self.pending_portrait = False
            self.land_break_added = 1 + k
            return
        self.pending_portrait = False
        self._orient(False)

    def wants_landscape(self, name):
        png = DIAG / f"{name}.png"
        if not png.exists():
            return False
        im = Image.open(png)
        dpi = (im.info.get("dpi") or (220, 220))[0]
        W, H = im.size[0] / dpi, im.size[1] / dpi
        return self.in_body and min(9.69 / W, 5.6 / H, 1.0) > 1.15 * min(6.27 / W, 8.3 / H, 1.0)

    def _orient(self, land):
        from docx.enum.section import WD_ORIENT
        body = self.doc.element.body
        carry = []
        if land:  # keep trailing headings (and their lead-in text) with the figure
            kids = [k for k in body.iterchildren() if k.tag == qn("w:p")]
            k = len(kids) - 1
            while k >= 0:
                el = kids[k]
                ps = el.find(qn("w:pPr"))
                sty = ps.find(qn("w:pStyle")).get(qn("w:val")) if ps is not None and ps.find(qn("w:pStyle")) is not None else ""
                if sty.startswith("Heading"):
                    carry.insert(0, el)
                    k -= 1
                    continue
                break
            for el in carry:
                body.remove(el)
        paras = [k for k in body.iterchildren() if k.tag in (qn("w:p"), qn("w:tbl"))]
        last = paras[-1] if paras else None
        empty_section = last is not None and last.tag == qn("w:p") and last.find(qn("w:pPr")) is not None             and last.find(qn("w:pPr")).find(qn("w:sectPr")) is not None
        if land and empty_section:  # nothing on the current page yet: turn this section landscape
            sec = self.doc.sections[-1]
            sec.orientation = WD_ORIENT.LANDSCAPE
            sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
            for el in carry:
                body.sectPr.addprevious(el)
            self.is_land = True
            return len(carry)
        sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        for el in carry:
            body.sectPr.addprevious(el) if body.sectPr is not None else body.append(el)
        self.is_land = land
        setup_section(sec)
        if land:
            sec.orientation = WD_ORIENT.LANDSCAPE
            sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
        else:
            sec.orientation = WD_ORIENT.PORTRAIT
        pg = sec._sectPr.find(qn("w:pgNumType"))
        if pg is not None and pg.get(qn("w:start")) is not None:
            del pg.attrib[qn("w:start")]
        sec.footer.is_linked_to_previous = True
        sec.different_first_page_header_footer = False
        return len(carry)

    def table(self, rows, caption=None):
        header = rows[0]
        ncol = len(header)
        body = [r + [""] * (ncol - len(r)) for r in rows[2:]]
        body = [r[:ncol] for r in body]
        if caption is None:
            base = self.last_heading or "Table"
            k = self.heading_tables.get(base, 0) + 1
            self.heading_tables[base] = k
            caption = base if k == 1 else f"{base} (continued, part {k})"
        lab = self.number_label("tab")
        c = self.doc.add_paragraph(style="Table Caption")
        r = c.add_run(f"Table {lab}: ")
        r.bold = True
        add_inline(c, caption.rstrip("."))
        size = 10 if ncol <= 4 else (9 if ncol <= 6 else 8)
        t = self.doc.add_table(rows=1 + len(body), cols=ncol)
        t.style = self.doc.styles["Table Grid"]
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        # widths
        def plain(s):
            return re.sub(r"\*\*|`|\[|\]\([^)]*\)", "", s)
        cw = size * 0.50 / 72  # average character width in inches
        mins, weights = [], []
        for ci in range(ncol):
            col = [plain(header[ci])] + [plain(rw[ci]) for rw in body]
            longest_word = max((len(w) for s in col for w in s.split()), default=3)
            avg = sum(len(s) for s in col) / max(1, len(col))
            mins.append(min(2.2, (longest_word + 1.5) * cw + 0.16))
            weights.append(max(avg, 1.0))
        total_w = 6.27
        if sum(mins) >= total_w:
            widths = [m * total_w / sum(mins) for m in mins]
        else:
            # columns whose text fits on one line get exactly what they need; the rest share the remainder
            need = [(len(max(([plain(header[ci])] + [plain(rw[ci]) for rw in body]), key=len)) + 1.5) * cw + 0.16
                    for ci in range(ncol)]
            widths = list(mins)
            rest = total_w - sum(widths)
            for _ in range(4):
                open_cols = [ci for ci in range(ncol) if widths[ci] < need[ci]]
                if not open_cols or rest <= 1e-6:
                    break
                wsum = sum(weights[ci] for ci in open_cols)
                spent = 0
                for ci in open_cols:
                    add = min(rest * weights[ci] / wsum, need[ci] - widths[ci])
                    widths[ci] += add
                    spent += add
                rest -= spent
            if rest > 1e-6:
                widths = [w + rest * w / sum(widths) for w in widths]
        for ri, row in enumerate([header] + body):
            cells = t.rows[ri].cells
            for ci in range(ncol):
                cell = cells[ci]
                cell.width = Inches(widths[ci])
                p = cell.paragraphs[0]
                p.style = self.doc.styles["Table Text"]
                txt = row[ci].strip()
                add_inline(p, txt, base_bold=(ri == 0), size=size)
                if ri == 0:
                    set_cell_shading(cell, "D9E2F3")
            trPr = t.rows[ri]._tr.get_or_add_trPr()
            cs = OxmlElement("w:cantSplit")
            trPr.append(cs)
            if ri == 0:
                th = OxmlElement("w:tblHeader")
                trPr.append(th)
        # fixed layout + grid
        tblPr = t._tbl.tblPr
        lay = OxmlElement("w:tblLayout")
        lay.set(qn("w:type"), "fixed")
        tblPr.append(lay)
        grid = t._tbl.tblGrid
        for gi, gc in enumerate(grid.findall(qn("w:gridCol"))):
            gc.set(qn("w:w"), str(int(widths[gi] * 1440)))
        sp = self.doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(4)
        sp.paragraph_format.line_spacing = 1.0

    def toc(self, kind):
        titles = {"toc": "Table of Contents", "lof": "List of Figures", "lot": "List of Tables"}
        p = self.doc.add_paragraph(titles[kind], style="TOC Title")
        p2 = self.doc.add_paragraph()
        if kind == "toc":
            add_field(p2, 'TOC \\o "1-3" \\h \\z \\u', "Right-click and choose Update Field to build the table of contents.")
        elif kind == "lof":
            add_field(p2, 'TOC \\h \\z \\t "Figure Caption,1"', "No figures.")
        else:
            add_field(p2, 'TOC \\h \\z \\t "Table Caption,1"', "No tables.")

    def references(self):
        refs = cited_refs(self.text_for_refs)
        self.ref_count = len(refs)
        if not refs:
            self.paragraph("No works are cited in this document.")
        for r in refs:
            p = self.doc.add_paragraph(style="Ref Entry")
            add_inline(p, r["text"])

    def title_page(self):
        m = self.meta
        d = self.doc

        def tp(text, size=12, bold=False, after=6, before=0, italic=False):
            p = d.add_paragraph(style="Title Page")
            p.paragraph_format.space_after = Pt(after)
            p.paragraph_format.space_before = Pt(before)
            add_inline(p, text, base_bold=bold, base_italic=italic, size=size)
            return p

        # Confirmed identity details (STUDENT, REG_NO, FACULTY, DEPARTMENT, SUPERVISOR, see top of file).
        tp("EGERTON UNIVERSITY", 16, True, 4)
        tp(m.get("doc_type", "").upper(), 14, True, 30, before=36)

        def block(label, value, after=16, value_size=12):
            tp(label, 10, True, 1)
            tp(value, value_size, False, after)

        block("PROJECT TITLE", "**" + PROJECT_TITLE.upper() + "**", after=6, value_size=14)
        if m.get("subtitle"):
            tp(m["subtitle"], 12, False, 6, italic=True)
        tp("", 12, False, 14)
        block("PREPARED BY", STUDENT.upper())
        block("REGISTRATION NUMBER", REG_NO)
        block("FACULTY", FACULTY.upper())
        block("DEPARTMENT", DEPARTMENT.upper())
        block("DEGREE PROGRAMME", "BSc " + DEGREE[4:].upper())
        block("PROJECT SUPERVISOR", SUPERVISOR.upper(), after=6)
        if m.get("statement"):
            tp(m["statement"], 11, False, 6, before=40, italic=True)
        if m.get("version"):
            tp(m["version"], 10, False, 2, before=18, italic=True)

    # main loop ----------------------------------------------------------
    def build(self):
        self.title_page()
        lines = self.lines
        i = 0
        para_buf = []

        def flush():
            if para_buf:
                self.paragraph(" ".join(s.strip() for s in para_buf))
                para_buf.clear()

        while i < len(lines):
            ln = lines[i]
            s = ln.strip()
            if s and self.pending_portrait:
                flush()
                self.settle(s, [l.strip() for l in lines[i + 1:i + 8]])
            if s.startswith("::"):
                flush()
                cmd, _, arg = s[2:].partition(" ")
                if cmd in ("toc", "lof", "lot"):
                    self.toc(cmd)
                elif cmd == "pagebreak":
                    self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
                elif cmd == "body":
                    sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
                    setup_section(sec)
                    page_number_footer(sec, "decimal")
                    self.in_body = True
                    self.fig = self.tab = 0
                elif cmd == "appendices":
                    self.appendix = True
                    self.counters = [0, 0, 0, 0]
                elif cmd == "references":
                    self.references()
                elif cmd == "figure":
                    name, _, cap = arg.partition("|")
                    self.figure(name.strip(), cap.strip() or BY_NAME[name.strip()]["caption"])
                elif cmd == "note":
                    self.note(arg)
                i += 1
                continue
            if s.startswith("```"):
                flush()
                j = i + 1
                block = []
                while j < len(lines) and not lines[j].strip().startswith("```"):
                    block.append(lines[j].rstrip())
                    j += 1
                self.code(block)
                i = j + 1
                continue
            m = re.match(r"^(#{1,6}) (.*)$", s)
            if m:
                flush()
                self.heading(min(len(m.group(1)), 4), m.group(2))
                i += 1
                continue
            if s.startswith("Table:") and i + 1 < len(lines):
                flush()
                self.pending_caption = s[6:].strip()
                i += 1
                continue
            if s.startswith("|"):
                flush()
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    row = lines[i].strip()
                    cells = re.split(r"(?<!\\)\|", row.strip("|"))
                    rows.append([c.strip().replace("\\|", "|") for c in cells])
                    i += 1
                if len(rows) >= 2 and re.match(r"^:?-{2,}", rows[1][0].strip() or "---"):
                    self.table(rows, self.pending_caption)
                self.pending_caption = None
                continue
            if s.startswith(">"):
                flush()
                buf = []
                while i < len(lines) and lines[i].strip().startswith(">"):
                    buf.append(lines[i].strip().lstrip(">").strip())
                    i += 1
                self.note(" ".join(b for b in buf if b))
                continue
            lm = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", ln)
            if lm and not s.startswith("**") or (lm and re.match(r"^\s*[-+]\s", ln)):
                flush()
                depth = min(len(lm.group(1).replace("\t", "    ")) // 2, 2)
                depth = 1 if depth >= 1 else 0
                ordered = lm.group(2)[0].isdigit()
                text = lm.group(3)
                i += 1
                # continuation lines
                while i < len(lines) and lines[i].strip() and not re.match(r"^\s*([-*+]|\d+[.)])\s+", lines[i]) \
                        and lines[i].startswith(" ") and not lines[i].strip().startswith(("|", "::", "#", ">")):
                    text += " " + lines[i].strip()
                    i += 1
                self.list_item(text, ordered, depth, lm.group(2).rstrip(".)"))
                continue
            if re.match(r"^(-{3,}|\*{3,}|_{3,})$", s):
                flush()
                i += 1
                continue
            if not s:
                flush()
                i += 1
                continue
            if s.startswith("<!--"):
                while i < len(lines) and "-->" not in lines[i]:
                    i += 1
                i += 1
                continue
            para_buf.append(s)
            i += 1
        flush()
        # prelim section page numbering (roman); title page without number
        sec0 = self.doc.sections[0]
        page_number_footer(sec0, "lowerRoman")
        sec0.different_first_page_header_footer = True
        self.doc.settings.element.append(OxmlElement("w:updateFields"))
        upd = self.doc.settings.element.find(qn("w:updateFields"))
        upd.set(qn("w:val"), "true")
        return self.doc


EMBED_CACHE = Path(tempfile.gettempdir()) / "spraas_docx_images"


def embed_copy(png: Path, width_in: float) -> Path:
    """A smaller copy of a diagram for embedding: at most 300 dpi at its printed width, 128-colour palette.
    The full-resolution exports in the diagrams folder are unchanged."""
    EMBED_CACHE.mkdir(exist_ok=True)
    out = EMBED_CACHE / f"{png.stem}_{int(width_in * 100)}.png"
    if out.exists() and out.stat().st_mtime > png.stat().st_mtime:
        return out
    im = Image.open(png).convert("RGB")
    target = int(width_in * 300)
    if im.width > target:
        im = im.resize((target, round(im.height * target / im.width)), Image.LANCZOS)
    im.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(out, optimize=True, dpi=(300, 300))
    return out


def parse_source(path: Path):
    SOURCE_REF_LINES.clear()
    text = path.read_text(encoding="utf-8")
    meta = {}
    if text.startswith("---"):
        head, body = text[3:].split("\n---", 1)
        for ln in head.strip().splitlines():
            if ":" in ln:
                k, v = ln.split(":", 1)
                v = v.strip()
                meta[k.strip()] = {"yes": True, "no": False}.get(v, v)
        text = body
    return meta, expand(text.splitlines())


def build(path: Path):
    meta, lines = parse_source(path)
    b = Builder(meta, lines)
    doc = b.build()
    out = OUT / meta["out"]
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.core_properties.title = f"{meta.get('doc_type', '')}: {PROJECT_TITLE}"
    doc.core_properties.author = STUDENT
    doc.core_properties.comments = "Generated from approved pre-development documentation."
    doc.save(str(out) + ".docx")
    um = unmatched_citations(b.text_for_refs)
    log = TOOLS.parent / "build_log"  # QC output; not part of the deliverables
    log.mkdir(exist_ok=True)
    (log / f"{path.stem}_references.txt").write_text(
        "\n".join(r["text"] for r in cited_refs(b.text_for_refs)), encoding="utf-8")
    print(f"built {out.name}.docx  figures={len(b.figures)} refs={getattr(b, 'ref_count', '-')}"
          + (f"  WARN {b.warnings}" if b.warnings else "")
          + (f"\n   possible citations without a reference entry: {um}" if um else ""))
    return out


if __name__ == "__main__":
    names = sys.argv[1:]
    srcs = sorted(SRC.glob("*.md"))
    if names:
        srcs = [s for s in srcs if s.stem in names or any(n in s.stem for n in names)]
    for s in srcs:
        build(s)
