"""Generate ATS-clean PDF and DOCX resumes from structured resume dict."""
from io import BytesIO

# ─── DOCX ───────────────────────────────────────────────────────────────────
def resume_to_docx(r: dict) -> bytes:
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc = Document()

    # Narrow margins
    for section in doc.sections:
        section.top_margin    = Inches(0.6)
        section.bottom_margin = Inches(0.6)
        section.left_margin   = Inches(0.75)
        section.right_margin  = Inches(0.75)

    def add_hr(doc):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after  = Pt(2)
        pPr = p._p.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '6')
        bottom.set(qn('w:space'), '1')
        bottom.set(qn('w:color'), '2547F4')
        pBdr.append(bottom)
        pPr.append(pBdr)
        return p

    def h1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(1)
        run = p.add_run(text.upper())
        run.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0x25, 0x47, 0xF4)
        add_hr(doc)

    def body(text, bold=False, size=10):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(1)
        run = p.add_run(text)
        run.bold = bold
        run.font.size = Pt(size)
        return p

    def bullet(text):
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.left_indent   = Inches(0.2)
        p.paragraph_format.space_before  = Pt(0)
        p.paragraph_format.space_after   = Pt(1)
        run = p.add_run(text)
        run.font.size = Pt(10)
        return p

    # ── Header ──
    name_p = doc.add_paragraph()
    name_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    name_r = name_p.add_run(r.get("name","Your Name").upper())
    name_r.bold = True
    name_r.font.size = Pt(18)
    name_r.font.color.rgb = RGBColor(0x13, 0x16, 0x1F)

    contact_parts = [x for x in [r.get("email"), r.get("phone"), r.get("linkedin"), r.get("github")] if x]
    contact_p = doc.add_paragraph()
    contact_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    contact_p.paragraph_format.space_after = Pt(4)
    cr = contact_p.add_run(" | ".join(contact_parts))
    cr.font.size = Pt(9)
    cr.font.color.rgb = RGBColor(0x44, 0x44, 0x44)

    # ── Summary ──
    if r.get("summary"):
        h1("Professional Summary")
        body(r["summary"])

    # ── Skills ──
    if r.get("skills"):
        h1("Core Skills")
        cols, row = 3, []
        table = doc.add_table(rows=0, cols=cols)
        table.style = "Table Grid"
        for i, s in enumerate(r["skills"][:18]):
            if i % cols == 0:
                row = table.add_row().cells
            row[i % cols].text = s
            row[i % cols].paragraphs[0].runs[0].font.size = Pt(9)
        if r.get("suggested_skills_to_add"):
            body("★ Consider adding (only if truthful): " + ", ".join(r["suggested_skills_to_add"]), size=9)

    # ── Experience ──
    if r.get("experience_entries") or r.get("experience_bullets"):
        h1("Professional Experience")
        if r.get("experience_entries"):
            for e in r["experience_entries"]:
                body(e.get("header",""), bold=True)
                for b in e.get("bullets",[])[:6]:
                    bullet(b)
        else:
            for b in r.get("experience_bullets",[])[:12]:
                bullet(b)

    # ── Projects ──
    if r.get("projects"):
        h1("Projects")
        for p_item in r["projects"][:6]:
            body(p_item if isinstance(p_item, str) else str(p_item))

    # ── Education ──
    if r.get("education"):
        h1("Education")
        for e in r["education"]:
            body(e if isinstance(e, str) else str(e))

    # ── Certifications ──
    if r.get("certifications"):
        h1("Certifications")
        for c in r["certifications"]:
            bullet(c if isinstance(c, str) else str(c))

    # ── Achievements ──
    if r.get("achievements"):
        h1("Achievements")
        for a in r["achievements"]:
            bullet(a if isinstance(a, str) else str(a))

    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()


# ─── PDF (via ReportLab) ────────────────────────────────────────────────────
def resume_to_pdf(r: dict) -> bytes:
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                     Table, TableStyle, HRFlowable)
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from reportlab.lib import colors

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            leftMargin=1.8*cm, rightMargin=1.8*cm,
                            topMargin=1.5*cm, bottomMargin=1.5*cm)

    COBALT   = colors.HexColor("#2547F4")
    INK      = colors.HexColor("#13161F")
    GRAY     = colors.HexColor("#555555")
    DIVIDER  = colors.HexColor("#CCCCCC")
    styles   = getSampleStyleSheet()

    S_NAME   = ParagraphStyle("name",   fontSize=20, fontName="Helvetica-Bold", textColor=INK, alignment=TA_CENTER, spaceAfter=4)
    S_CONTACT= ParagraphStyle("contact",fontSize=8,  fontName="Helvetica",      textColor=GRAY,alignment=TA_CENTER, spaceAfter=8)
    S_H1     = ParagraphStyle("h1",     fontSize=9,  fontName="Helvetica-Bold", textColor=COBALT, spaceBefore=10, spaceAfter=2, textTransform="uppercase")
    S_BODY   = ParagraphStyle("body",   fontSize=9,  fontName="Helvetica",      textColor=INK, spaceAfter=3, leading=13)
    S_BOLD   = ParagraphStyle("bold",   fontSize=9,  fontName="Helvetica-Bold", textColor=INK, spaceAfter=2)
    S_BULLET = ParagraphStyle("bullet", fontSize=9,  fontName="Helvetica",      textColor=INK, leftIndent=12, firstLineIndent=-10, spaceAfter=2, leading=13)

    story = []

    def hr():
        story.append(HRFlowable(width="100%", thickness=0.8, color=COBALT, spaceAfter=4))

    def section(title):
        story.append(Spacer(1, 6))
        story.append(Paragraph(title.upper(), S_H1))
        hr()

    # Header
    story.append(Paragraph(r.get("name","Your Name").upper(), S_NAME))
    contact = " | ".join(x for x in [r.get("email"), r.get("phone"), r.get("linkedin"), r.get("github")] if x)
    if contact:
        story.append(Paragraph(contact, S_CONTACT))

    # Summary
    if r.get("summary"):
        section("Professional Summary")
        story.append(Paragraph(r["summary"], S_BODY))

    # Skills table
    if r.get("skills"):
        section("Core Skills")
        sk = r["skills"][:18]
        rows = [sk[i:i+3] for i in range(0, len(sk), 3)]
        tbl = Table([[Paragraph(c, S_BODY) for c in row + [""]*(3-len(row))] for row in rows],
                    colWidths=[5.5*cm, 5.5*cm, 5.5*cm])
        tbl.setStyle(TableStyle([
            ("GRID", (0,0),(-1,-1), 0.3, DIVIDER),
            ("BACKGROUND",(0,0),(-1,-1), colors.HexColor("#F4F4F4")),
            ("TOPPADDING",(0,0),(-1,-1), 3),
            ("BOTTOMPADDING",(0,0),(-1,-1), 3),
        ]))
        story.append(tbl)
        if r.get("suggested_skills_to_add"):
            story.append(Spacer(1, 4))
            story.append(Paragraph("★ Consider adding (only if truthful): " + ", ".join(r["suggested_skills_to_add"]), S_BODY))

    # Experience
    if r.get("experience_entries") or r.get("experience_bullets"):
        section("Professional Experience")
        if r.get("experience_entries"):
            for e in r["experience_entries"]:
                story.append(Paragraph(e.get("header",""), S_BOLD))
                for b in e.get("bullets", [])[:6]:
                    story.append(Paragraph("• " + b, S_BULLET))
        else:
            for b in r.get("experience_bullets",[])[:12]:
                story.append(Paragraph("• " + b, S_BULLET))

    # Projects
    if r.get("projects"):
        section("Projects")
        for p_item in r["projects"][:5]:
            story.append(Paragraph("• " + (p_item if isinstance(p_item, str) else str(p_item)), S_BULLET))

    # Education
    if r.get("education"):
        section("Education")
        for e in r["education"]:
            story.append(Paragraph(e if isinstance(e, str) else str(e), S_BODY))

    # Certifications
    if r.get("certifications"):
        section("Certifications")
        for c in r["certifications"]:
            story.append(Paragraph("• " + (c if isinstance(c, str) else str(c)), S_BULLET))

    # Achievements
    if r.get("achievements"):
        section("Achievements")
        for a in r["achievements"]:
            story.append(Paragraph("• " + (a if isinstance(a, str) else str(a)), S_BULLET))

    doc.build(story)
    return buf.getvalue()


def cover_letter_to_docx(text: str) -> bytes:
    from docx import Document
    from docx.shared import Pt, Inches
    doc = Document()
    for s in doc.sections:
        s.left_margin = s.right_margin = Inches(1.0)
        s.top_margin  = s.bottom_margin = Inches(1.0)
    for para in text.split("\n\n"):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(8)
        p.add_run(para).font.size = Pt(11)
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()
