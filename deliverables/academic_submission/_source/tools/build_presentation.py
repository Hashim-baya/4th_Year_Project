"""Build the project presentation (.pptx) for the lecturer/supervisor review.

Content comes from the approved pre-development documentation (see the proposal);
diagrams are the rendered figures in 12_supporting_materials/diagrams.
Usage: python build_presentation.py   ->  11_presentation/Project_Presentation.pptx
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

TOOLS = Path(__file__).resolve().parent
OUT = TOOLS.parent.parent / "11_presentation" / "Project_Presentation.pptx"
DIAG = TOOLS.parent.parent / "12_supporting_materials" / "diagrams"

NAVY = RGBColor(0x0B, 0x3C, 0x5D)
TEAL = RGBColor(0x1D, 0x6F, 0x8C)
ICE = RGBColor(0xE6, 0xEF, 0xF5)
AMBER = RGBColor(0xD9, 0x8E, 0x04)
INK = RGBColor(0x1F, 0x29, 0x33)
MUTED = RGBColor(0x5B, 0x67, 0x73)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
HEAD, BODY = "Cambria", "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
W, H = 13.333, 7.5
count = 0


def box(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, name=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1)
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.08
    if name:
        s.name = name
    return s


def text(slide, x, y, w, h, runs, size=16, color=INK, font=BODY, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, bullets=False, space=6, italic=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    items = runs if isinstance(runs, list) else [runs]
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space)
        parts = item if isinstance(item, tuple) else (item,)
        if bullets:
            pPr = p._p.get_or_add_pPr()
            pPr.set("marL", str(int(Inches(0.28))))
            pPr.set("indent", str(int(-Inches(0.22))))
            from pptx.oxml.ns import qn
            bu = pPr.makeelement(qn("a:buChar"), {"char": "•"})
            pPr.append(bu)
        for j, part in enumerate(parts):
            r = p.add_run()
            r.text = part
            r.font.size = Pt(size)
            r.font.name = font
            r.font.color.rgb = color
            r.font.italic = italic
            # tuple items: first part bold (label), rest regular
            r.font.bold = bold or (isinstance(item, tuple) and j == 0 and len(parts) > 1)
    return tb


def footer(slide, dark=False):
    global count
    c = WHITE if dark else MUTED
    text(slide, 0.6, 7.0, 8, 0.3, "School-Level Performance and Resource Allocation Analytics System · Egerton University",
         size=10, color=c)
    text(slide, 11.9, 7.0, 0.85, 0.3, str(count), size=10, color=c, align=PP_ALIGN.RIGHT)


def new(title=None, dark=False, notes=""):
    global count
    count += 1
    s = prs.slides.add_slide(BLANK)
    bg = s.background.fill
    bg.solid()
    bg.fore_color.rgb = NAVY if dark else WHITE
    if title:
        text(s, 0.6, 0.4, 12.1, 0.9, title, size=32, font=HEAD, bold=True, color=WHITE if dark else NAVY,
             anchor=MSO_ANCHOR.MIDDLE)
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    footer(s, dark)
    return s


def picture(slide, name, x, y, w, h):
    p = DIAG / f"{name}.png"
    iw, ih = Image.open(p).size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    pic = slide.shapes.add_picture(str(p), Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))
    pic.name = name
    return pic


def circle_num(slide, x, y, label, fill=TEAL, d=0.55, size=16):
    c = box(slide, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    tf = c.text_frame
    tf.margin_left = tf.margin_right = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.name = BODY
    r.font.color.rgb = WHITE
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    return c


def card(slide, x, y, w, h, head, body, num=None, size=14):
    box(slide, x, y, w, h, fill=ICE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    tx = x + 0.25
    if num:
        circle_num(slide, x + 0.2, y + 0.22, num)
        tx = x + 0.9
    text(slide, tx, y + 0.18, w - (tx - x) - 0.2, 0.6, head, size=16, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    text(slide, x + 0.25, y + 0.85, w - 0.45, h - 0.95, body.split(chr(10)), size=size, color=INK, space=4)


def stat(slide, x, y, w, value, label, color=NAVY, size=40):
    text(slide, x, y, w, 0.9, value, size=size, font=HEAD, bold=True, color=color, align=PP_ALIGN.LEFT)
    text(slide, x, y + 0.9, w, 0.7, label.split(chr(10)), size=13, color=MUTED, space=0)


# 1 Title -----------------------------------------------------------------------------
s = new(dark=True, notes="Introduce the project title, the student and the supervisor. State that the project is at the end of pre-development: the scope, objectives, requirements, synthetic-dataset approach and underperformance definition have been approved, and no application code has been written yet.")
text(s, 0.8, 1.2, 11.5, 0.5, "FINAL-YEAR PROJECT PROPOSAL · EGERTON UNIVERSITY", size=14, color=AMBER, bold=True)
text(s, 0.8, 1.8, 11.5, 2.0, "School-Level Performance and Resource Allocation Analytics System", size=40, font=HEAD,
     bold=True, color=WHITE)
text(s, 0.8, 3.9, 11.0, 0.9, "A decision-support system for analysing school resources, predicting performance and flagging schools for review",
     size=18, color=ICE, italic=True)
text(s, 0.8, 5.2, 11.0, 1.2, ["Presented by: [Student's full name] · [Registration number]",
                              "Supervisor: [Supervisor's name and title] · [Faculty and department to be confirmed] · [Date]"],
     size=14, color=WHITE)

# 2 Problem -----------------------------------------------------------------------------
s = new("The problem: data exists, dependable evidence does not",
        notes="Planners must distribute teachers, classrooms, textbooks, infrastructure and funding. School-level data exists but is often incomplete and analysed by hand, and research on resources and outcomes is mixed (Hanushek 1997; Hedges et al. 1994; Glewwe et al. 2013). The gap is an integrated, transparent and reproducible tool.")
text(s, 0.6, 1.5, 5.6, 4.8, [
    "Scarce resources (teachers, classrooms, textbooks, infrastructure, funding) must be shared across many schools",
    "School-level data is collected but often incomplete or inconsistent, and analysed manually",
    "Evidence on how resources relate to outcomes is mixed and context-dependent",
    "Without a tool, analysis is slow, hard to reproduce and open to undetected errors"], size=17, bullets=True, space=12)
labels = ["Assess data quality", "Describe resource disparities", "Quantify resource–performance associations",
          "Flag schools at risk, with probabilities", "Do it reproducibly, with an audit trail"]
text(s, 6.9, 1.45, 5.8, 0.5, "Stakeholders lack a tool that can:", size=16, bold=True, color=TEAL)
for i, l in enumerate(labels):
    y = 2.05 + i * 0.92
    box(s, 6.9, y, 5.8, 0.75, fill=ICE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    circle_num(s, 7.05, y + 0.1, str(i + 1))
    text(s, 7.75, y, 4.85, 0.75, l, size=16, anchor=MSO_ANCHOR.MIDDLE)

# 3 Solution ----------------------------------------------------------------------------
s = new("Proposed solution: a guided, auditable analytics workflow",
        notes="Each stage stores versioned artefacts, so any analysis can be repeated. The outputs are evidence for people who decide; the system never allocates resources and never ranks schools officially.")
steps = ["Upload", "Validate", "Clean", "Explore", "Features", "Train", "Evaluate", "Predict", "Classify risk", "Compare", "Report"]
x0, y0 = 0.6, 1.7
for i, st in enumerate(steps):
    row, col = divmod(i, 6)
    x = x0 + col * 2.05
    y = y0 + row * 1.25
    b = box(s, x, y, 1.8, 0.85, fill=TEAL if i < 7 else NAVY, shape=MSO_SHAPE.CHEVRON if col else MSO_SHAPE.PENTAGON)
    tf = b.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = st
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = WHITE
    r.font.name = BODY
card(s, 0.6, 4.4, 3.9, 1.9, "Linear Regression", "Predicts a school's mean examination score from resource indicators")
card(s, 4.72, 4.4, 3.9, 1.9, "Logistic Regression", "Estimates the probability that a school is in the bottom quartile of its cohort, and flags it for review")
card(s, 8.84, 4.4, 3.9, 1.9, "Decision support", "Evidence for people who decide: no automatic allocation, no official ranking, no causal claims")

# 4 Objectives --------------------------------------------------------------------------
s = new("Objectives",
        notes="Read the general objective, then the six specific objectives. Each has a measurable indicator in the proposal (Table 1.1).")
box(s, 0.6, 1.45, 12.1, 1.25, fill=NAVY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, 0.85, 1.5, 11.6, 1.15, ("General objective: ", "develop and evaluate a web-based decision-support system that identifies resource disparities, predicts mean examination performance (Linear Regression) and classifies schools at risk of underperformance (Logistic Regression), supporting evidence-based planning aligned with SDG 4"),
     size=15, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
sos = [("SO1", "Review the literature and derive a conceptual framework"),
       ("SO2", "Prepare the dataset; validation and cleaning with an audit trail"),
       ("SO3", "Analyse resource disparities and resource–performance associations"),
       ("SO4", "Develop and evaluate a Linear Regression model for mean score"),
       ("SO5", "Develop and evaluate a Logistic Regression model for underperformance risk"),
       ("SO6", "Design, implement and test the integrated web system")]
for i, (k, v) in enumerate(sos):
    col, row = divmod(i, 3)
    x, y = 0.6 + col * 6.15, 3.0 + row * 1.25
    box(s, x, y, 5.95, 1.05, fill=ICE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    circle_num(s, x + 0.18, y + 0.2, k, d=0.68, size=13)
    text(s, x + 1.0, y, 4.8, 1.05, v, size=15, anchor=MSO_ANCHOR.MIDDLE)

# 5 Research questions --------------------------------------------------------------------
s = new("Research questions",
        notes="RQ1–RQ4 are answered on the synthetic data, so they demonstrate the method and the system rather than findings about Kenyan schools. RQ5 uses the clean reference file to measure the effect of data quality. RQ6 concerns the usability of the system.")
rqs = [("RQ1", "How are resources distributed, and what disparities exist by county/region, location, ownership and level?"),
       ("RQ2", "Which resource indicators are associated with mean examination performance, and how strongly?"),
       ("RQ3", "How accurately does Linear Regression predict mean scores for unseen schools and future years?"),
       ("RQ4", "How effectively does Logistic Regression identify schools at risk of underperformance?"),
       ("RQ5", "How do data-quality problems affect the reliability of analytics and models?"),
       ("RQ6", "How can a web-based system make this workflow usable while communicating its limitations?")]
for i, (k, v) in enumerate(rqs):
    y = 1.45 + i * 0.86
    circle_num(s, 0.6, y + 0.06, k, fill=AMBER if i < 4 else TEAL, d=0.62, size=12)
    text(s, 1.4, y, 11.3, 0.75, v, size=17, anchor=MSO_ANCHOR.MIDDLE)

# 6 Context & literature ------------------------------------------------------------------
s = new("Context and literature: why careful analysis matters",
        notes="SDG 4 indicators 4.a.1 (basic services in schools) and 4.c.1 (trained teachers) are school-level resource measures. Kenyan experiments show heterogeneous effects: textbooks did not raise average scores (Glewwe, Kremer and Moulin 2009); contract-teacher effects depended on who taught and on governance (Duflo, Dupas and Kremer 2015). Gaps G1–G3 come from the verified literature; C1–C5 are candidate gaps still to be confirmed by the search.")
card(s, 0.6, 1.5, 3.9, 2.45, "SDG 4", "Equity (4.5), school facilities (4.a.1) and qualified teachers (4.c.1) are school-level resource measures", size=14)
card(s, 4.72, 1.5, 3.9, 2.45, "Mixed evidence", "Resource–achievement associations are inconsistent across studies and settings (Hanushek; Hedges et al.; Glewwe et al.)", size=14)
card(s, 8.84, 1.5, 3.9, 2.45, "Kenyan experiments", "Textbooks and extra teachers had heterogeneous effects (Glewwe et al., 2009; Duflo et al., 2015)", size=14)
text(s, 0.6, 4.25, 12, 0.5, "Research gaps the project responds to", size=18, bold=True, color=NAVY)
gaps = [("G1 ", "Context-dependent relationships: transparent, context-specific analysis is needed"),
        ("G2 ", "Predictive models risk leakage and over-interpretation: group and temporal validation"),
        ("G3 ", "Ethical and bias risks: decision-support framing, subgroup analysis, human oversight")]
text(s, 0.6, 4.8, 12.1, 1.9, gaps, size=16, bullets=True, space=8)

# 7 Methodology ---------------------------------------------------------------------------
s = new("Methodology: design-science research with CRISP-DM",
        notes="Pragmatic paradigm. The contribution is an artefact plus a documented method (Hevner et al. 2004), following the six DSR activities of Peffers et al. (2007). Analysis follows CRISP-DM (Chapman et al. 2000). Associations, predictions and causal claims are kept apart (Shmueli 2010).")
acts = ["Identify problem", "Define objectives", "Design & develop", "Demonstrate", "Evaluate", "Communicate"]
for i, a in enumerate(acts):
    x = 0.6 + i * 2.05
    circle_num(s, x + 0.6, 1.55, str(i + 1), fill=NAVY, d=0.62)
    text(s, x, 2.25, 1.85, 0.7, a, size=14, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
text(s, 0.6, 3.15, 12, 0.4, "Design-science research activities (Peffers et al., 2007) mapped to the SDLC phases", size=12, color=MUTED, italic=True)
card(s, 0.6, 3.75, 5.95, 2.2, "Analytical strategy (CRISP-DM)",
     "Data understanding → cleaning → EDA → feature engineering → Linear and Logistic Regression → evaluation, in eight reproducible notebooks", size=15)
card(s, 6.75, 3.75, 5.95, 2.2, "What the results can claim",
     "Associations and predictions on the synthetic data: yes. Causal effects (\"one more teacher raises scores by X\"): no", size=15)

# 8 Dataset -------------------------------------------------------------------------------
s = new("Data: a supervisor-approved synthetic dataset",
        notes="Synthetic data was approved because real school microdata is not assumed to be available. The values are generated: plausible but not calibrated to official statistics. A hidden school-quality factor drives part of the score but is not exported, mirroring real omitted factors. The raw file has 32 documented issue types; the clean reference file scores the cleaning.")
for i, (v, l) in enumerate([("100,000", "school-year records (reference)"), ("11,081", "schools in 47 Kenyan counties"),
                            ("2015–24", "ten academic years · 61 columns"), ("32", "injected data-quality issue types")]):
    stat(s, 0.6 + i * 3.1, 1.6, 2.9, v, l, color=NAVY if i < 3 else AMBER)
box(s, 0.6, 3.6, 12.1, 2.35, fill=ICE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, 0.9, 3.75, 11.5, 2.7, [
    ("Synthetic: ", "every value is generated; it must not be presented as describing real schools"),
    ("Ground truth: ", "a clean reference file and a log of 114,740 injected problems make cleaning accuracy measurable"),
    ("Reproducible: ", "fixed seed; regenerated byte-for-byte; validator 43/43 and independent integrity check 31/31"),
    ("Underperformance: ", "mean score below the 25th percentile of the school's year × level cohort (approved)")],
     size=16, bullets=True, space=8)

# 9 Workflow + models ----------------------------------------------------------------------
s = new("Analysis and models",
        notes="Two prediction questions: unseen schools (GroupKFold by school) and future years of known schools (temporal split). Baselines, confidence intervals, subgroup error analysis and a leakage audit before any result is reported. The Logistic Regression threshold is chosen on validation folds to reach recall of at least 0.80.")
picture(s, "data_science_workflow", 0.5, 1.4, 5.0, 5.4)
card(s, 5.9, 1.45, 3.35, 3.15, "Linear Regression", "Target: mean score\nMAE, RMSE, R² vs mean baseline\nResidual diagnostics\nCoefficients with 95% CIs", size=14)
card(s, 9.4, 1.45, 3.35, 3.15, "Logistic Regression", "Target: bottom quartile\nPrecision, recall, F1, ROC-AUC, PR-AUC\nThreshold for recall ≥ 0.80\nCalibration check", size=14)
box(s, 5.9, 4.85, 6.85, 1.85, fill=NAVY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, 6.15, 4.95, 6.4, 1.7, [("Validation: ", "school-grouped CV for unseen schools; temporal split for future years"),
                               ("Safeguards: ", "no identifiers or target-derived features; leakage audit; subgroup errors")],
     size=14, color=WHITE, bullets=True, space=6, anchor=MSO_ANCHOR.MIDDLE)

# 10 Architecture ------------------------------------------------------------------------------
s = new("System design",
        notes="Modular monolith with a layered back end. The analytics core is framework-independent, so the same functions run in the Phase C notebooks and in the API. Dataset contents are stored as Parquet files per version; PostgreSQL holds metadata, lineage, logs, models, predictions, users and the audit log.")
picture(s, "system_architecture", 0.5, 1.35, 6.4, 5.5)
text(s, 7.2, 1.5, 5.5, 0.5, "Approved requirements and design", size=18, bold=True, color=NAVY)
for i, (v, l) in enumerate([("111", "functional requirements\n75 Must · 31 Should · 5 Could"), ("23", "non-functional requirements"),
                            ("13", "use cases · 3 roles"), ("89", "traced test cases"), ("17", "database tables"), ("70", "API endpoints")]):
    col, row = divmod(i, 3)
    stat(s, 7.2 + col * 2.8, 2.2 + row * 1.55, 2.6, v, l, color=TEAL)

# 11 Work plan --------------------------------------------------------------------------------
s = new("Work plan: about 32 weeks, phases A–J",
        notes="Weeks are relative; they will be mapped to the academic calendar once the official dates are known. The critical path runs through data science research, the ML and reporting services, integration, testing and the report. A three-week buffer precedes submission.")
picture(s, "project_gantt_chart", 0.5, 1.3, 7.4, 5.55)
ms = [("M1", "Proposal and SRS approved", "W4"), ("M2", "DS research findings", "W11"), ("M3", "Vertical slice", "W14"),
      ("M5", "Integration complete", "W21"), ("M6", "Testing complete", "W24"), ("M8", "Final report", "W29"), ("M9", "Defence", "W31–32")]
text(s, 8.3, 1.4, 4.5, 0.5, "Key milestones", size=18, bold=True, color=NAVY)
for i, (k, v, w) in enumerate(ms):
    y = 2.0 + i * 0.66
    circle_num(s, 8.3, y, k, fill=TEAL, d=0.52, size=11)
    text(s, 8.95, y, 2.9, 0.52, v, size=14, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 11.75, y, 1.0, 0.52, w, size=14, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.RIGHT)

# 12 Ethics & budget -------------------------------------------------------------------------
s = new("Ethics, safeguards and resources",
        notes="Usability sessions with participants need the Egerton University ethics procedure and approvals first; that procedure has not yet been obtained (item E1). Budget figures are planning estimates in Kenya shillings.")
card(s, 0.6, 1.5, 5.95, 3.0, "Research ethics", "Synthetic, school-level data only; no personal data. Usability sessions with participants require the Egerton University ethics procedure and approvals before they begin (open item E1)", size=15)
card(s, 6.75, 1.5, 5.95, 3.0, "Responsible use", "Outputs are advisory and reviewed by accountable people; uncertainty and limitations shown; subgroup errors checked; Data Protection Act, 2019 principles; OWASP Top 10:2025 controls", size=15)
stat(s, 0.6, 4.85, 3.9, "KES 1,500–3,000", "one-off (printing and binding), estimate", color=AMBER, size=28)
stat(s, 4.75, 4.85, 3.9, "KES 1,000–3,000", "per month (internet), estimate", color=AMBER, size=28)
stat(s, 8.9, 4.85, 3.9, "Free tools", "open-source software, free hosting tiers", color=AMBER, size=28)

# 13 Outcomes -------------------------------------------------------------------------------
s = new("Expected outcomes",
        notes="No model performance figures are promised. A preliminary verification run (R² about 0.64, ROC-AUC about 0.89 on the clean reference file) only confirms that the dataset is learnable without leakage; it is not a research finding.")
outs = [("1", "Tested web system", "All Must requirements: data versioning, validation, cleaning, EDA, models, prediction, comparison, reports"),
        ("2", "Reproducible notebooks", "Answers to RQ1–RQ5 on the synthetic data with baselines and confidence intervals"),
        ("3", "Data-quality evidence", "Detection and correction rates, and the effect of cleaning on model results"),
        ("4", "Benchmark dataset", "Documented synthetic dataset with generator, validator and data dictionary"),
        ("5", "Report and defence", "Associations, predictions and causation kept apart; limits of synthetic data stated")]
for i, (n, h, b) in enumerate(outs):
    y = 1.45 + i * 1.0
    circle_num(s, 0.6, y + 0.12, n, fill=NAVY, d=0.6)
    text(s, 1.4, y, 3.4, 0.85, h, size=17, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 4.9, y, 7.8, 0.85, b, size=15, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.6, 6.45, 12.1, 0.45, "Not included: automatic allocation, school rankings, causal effect estimates or claims about real Kenyan schools",
     size=14, italic=True, color=MUTED)

# 14 Next steps ---------------------------------------------------------------------------------
s = new("Next steps and items for confirmation",
        notes="Phase C (data science notebooks) can start now. Application development waits for the tested analytics core and the repaired Python environment.")
card(s, 0.6, 1.5, 5.95, 3.9, "Next steps", "1. Start Phase C: notebook 01 (data understanding)\n2. Structured literature search and full-text reading; Chapter 2 draft\n3. Map the relative-week plan to the academic calendar\n4. Repair the Python 3.12/3.13 environment before application development (T1)", size=15)
card(s, 6.75, 1.5, 5.95, 3.9, "To confirm with the supervisor / university", "• Egerton University ethics procedure for usability sessions (E1)\n• Report and proposal formatting guidelines (proposed defaults used)\n• Title-page details and declaration wording\n• Whether to use the optional descriptive subtitle\n• Open reference points (Coleman et al., 1966; Harris et al., 2020; SUS source)", size=15)

# 15 Close --------------------------------------------------------------------------------------
s = new(dark=True, notes="Invite questions and comments.")
text(s, 0.8, 2.3, 11.5, 1.2, "Thank you", size=48, font=HEAD, bold=True, color=WHITE)
text(s, 0.8, 3.6, 11.5, 0.8, "Questions and comments", size=24, color=ICE)
text(s, 0.8, 4.8, 11.5, 0.9, "Synthetic data notice: all data in this project is generated. Results will demonstrate the method and the system, not findings about real Kenyan schools.",
     size=14, color=AMBER, italic=True)

OUT.parent.mkdir(parents=True, exist_ok=True)
prs.core_properties.title = "School-Level Performance and Resource Allocation Analytics System — Project Presentation"
prs.core_properties.author = "[Student's full name]"
prs.core_properties.last_modified_by = ""
prs.save(OUT)
print("saved", OUT, count, "slides")
