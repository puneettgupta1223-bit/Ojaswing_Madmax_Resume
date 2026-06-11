"""
5 Beautiful Resume Templates — canvas-based PDF + styled DOCX.
Each template is pixel-perfect, graphically designed, ATS-safe.
"""
from io import BytesIO
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import stringWidth

W, H = A4  # 595.27 x 841.89 pts

# ── Skill capitalisation map ────────────────────────────────────────────────
_CAP = {
    "python":"Python","java":"Java","javascript":"JavaScript",
    "typescript":"TypeScript","c++":"C++","c#":"C#","go":"Go","rust":"Rust",
    "kotlin":"Kotlin","swift":"Swift","php":"PHP","ruby":"Ruby","scala":"Scala",
    "html":"HTML","css":"CSS","bash":"Bash","sql":"SQL","r":"R",
    "react":"React","next.js":"Next.js","angular":"Angular","vue":"Vue.js",
    "node.js":"Node.js","django":"Django","flask":"Flask","fastapi":"FastAPI",
    "spring":"Spring","spring boot":"Spring Boot",".net":".NET",
    "express":"Express","tensorflow":"TensorFlow","pytorch":"PyTorch",
    "pandas":"Pandas","numpy":"NumPy","keras":"Keras","spark":"Spark",
    "hadoop":"Hadoop","aws":"AWS","azure":"Azure","gcp":"GCP",
    "docker":"Docker","kubernetes":"Kubernetes","terraform":"Terraform",
    "jenkins":"Jenkins","git":"Git","github":"GitHub","gitlab":"GitLab",
    "ci/cd":"CI/CD","linux":"Linux","redis":"Redis","kafka":"Kafka",
    "mysql":"MySQL","postgresql":"PostgreSQL","mongodb":"MongoDB",
    "sqlite":"SQLite","firebase":"Firebase","elasticsearch":"Elasticsearch",
    "tableau":"Tableau","power bi":"Power BI","excel":"Excel",
    "looker":"Looker","snowflake":"Snowflake","dbt":"dbt","airflow":"Airflow",
    "rest api":"REST API","graphql":"GraphQL","figma":"Figma","jira":"JIRA",
    "agile":"Agile","scrum":"Scrum","kanban":"Kanban","sap":"SAP",
    "salesforce":"Salesforce","hubspot":"HubSpot","seo":"SEO","sem":"SEM",
    "nlp":"NLP","mlops":"MLOps","etl":"ETL","data analysis":"Data Analysis",
    "machine learning":"Machine Learning","deep learning":"Deep Learning",
    "communication":"Communication","leadership":"Leadership",
    "project management":"Project Management","lean":"Lean",
    "six sigma":"Six Sigma","gst":"GST","tally":"Tally",
    "selenium":"Selenium","jest":"Jest","cypress":"Cypress",
    "scikit-learn":"Scikit-learn","alteryx":"Alteryx",
}
def cap(s):
    return _CAP.get(s.lower(), " ".join(w.capitalize() for w in s.split()))
def cap_list(lst):
    return [cap(s) for s in lst]

# ── Template metadata ────────────────────────────────────────────────────────
TEMPLATE_NAMES = {
    "nova":       "Nova — Modern two-column with cobalt sidebar",
    "prestige":   "Prestige — Executive dark header, corporate",
    "clarity":    "Clarity — Ultra-clean minimal, FAANG/Tech",
    "vivid":      "Vivid — Creative teal accent, SaaS/Product",
    "heritage":   "Heritage — Classic formal, Finance/Legal/Govt",
}
SWATCH_CSS = {
    "nova":     "linear-gradient(135deg,#2547F4 30%,#1a34b8 70%,#0F9D6B 100%)",
    "prestige": "linear-gradient(135deg,#1E293B 20%,#334155 65%,#2547F4 100%)",
    "clarity":  "linear-gradient(135deg,#f8fafc 0%,#CBD5E1 50%,#1E293B 100%)",
    "vivid":    "linear-gradient(135deg,#0D9488 20%,#134E4A 65%,#F59E0B 100%)",
    "heritage": "linear-gradient(135deg,#7C3AED 20%,#4C1D95 65%,#059669 100%)",
}

# ── Canvas helper ────────────────────────────────────────────────────────────
def _rgb(h):
    h = h.lstrip("#")
    return colors.Color(int(h[0:2],16)/255, int(h[2:4],16)/255, int(h[4:6],16)/255)

class RC:
    def __init__(self, buf):
        self.c = rl_canvas.Canvas(buf, pagesize=A4)
        self.c.setTitle("Resume")

    def fill(self, x,y,w,h, col):
        self.c.setFillColor(col); self.c.rect(x,y,w,h, fill=1, stroke=0)

    def stroke_rect(self, x,y,w,h, col, lw=0.6):
        self.c.setStrokeColor(col); self.c.setLineWidth(lw)
        self.c.rect(x,y,w,h, fill=0, stroke=1)

    def line(self, x1,y1,x2,y2, col, lw=0.7):
        self.c.setStrokeColor(col); self.c.setLineWidth(lw)
        self.c.line(x1,y1,x2,y2)

    def txt(self, x,y, s, font, size, col, align="left"):
        if not s: return
        self.c.setFont(font, size); self.c.setFillColor(col)
        s = str(s)
        if align=="center": self.c.drawCentredString(x,y,s)
        elif align=="right": self.c.drawRightString(x,y,s)
        else: self.c.drawString(x,y,s)

    def wrapped(self, x,y, text, font, size, col, max_w, lh, max_lines=30):
        """Word-wrap text. Returns final y."""
        self.c.setFont(font,size); self.c.setFillColor(col)
        words = str(text).split(); line = ""; drawn = 0
        for w in words:
            test = (line+" "+w).strip()
            if stringWidth(test,font,size) <= max_w:
                line = test
            else:
                if line:
                    self.c.drawString(x,y,line); y-=lh; drawn+=1
                    if drawn>=max_lines: return y
                line = w
        if line: self.c.drawString(x,y,line); y-=lh
        return y

    def bullets(self, x,y, items, font, size, col, max_w, lh,
                sym="•", sym_w=10, max_n=6):
        for item in (items or [])[:max_n]:
            self.c.setFont(font,size); self.c.setFillColor(col)
            self.c.drawString(x,y,sym)
            y = self.wrapped(x+sym_w,y,item,font,size,col,max_w-sym_w,lh,3)
            y -= 2
        return y

    def pill(self, x,y,w,h, bg_col, text, font, size, text_col):
        """Draw a rounded pill badge."""
        self.fill(x,y,w,h,bg_col)
        # text centred vertically
        self.c.setFont(font,size); self.c.setFillColor(text_col)
        self.c.drawCentredString(x+w/2, y+(h-size)/2+1, text)

    def save(self):
        self.c.showPage(); self.c.save()


def _split_header(hdr):
    """Split 'Title — Company (dates)' into (title_company, dates)."""
    import re
    m = re.search(r"\(([^)]+)\)\s*$", hdr)
    dates = m.group(1) if m else ""
    base  = hdr[:m.start()].strip() if m else hdr
    # Also handle | separator
    if "|" in base:
        parts = base.split("|",1)
        return parts[0].strip(), (parts[1].strip()+" "+dates).strip()
    if "—" in base:
        parts = base.split("—",1)
        return parts[0].strip(), (parts[1].strip()+" "+dates).strip()
    if "-" in base and not base.startswith("-"):
        idx = base.rfind(" - ")
        if idx>0:
            return base[:idx].strip(), (base[idx+3:].strip()+" "+dates).strip()
    return base.strip(), dates


# ═══════════════════════════════════════════════════════════════════════════
# TEMPLATE 1 — NOVA (Two-column cobalt sidebar)
# ═══════════════════════════════════════════════════════════════════════════
def _nova(r):
    buf = BytesIO(); rc = RC(buf)
    C_COBALT  = _rgb("#2547F4"); C_DARK = _rgb("#13161F")
    C_MID     = _rgb("#4B5563"); C_WHITE = colors.white
    C_LTBG    = _rgb("#EEF2FF"); C_ACCENT = _rgb("#0F9D6B")
    C_SIDETXT = _rgb("#CBD5E1"); C_SIDEDIM = _rgb("#94A3B8")

    SW = 178  # sidebar width
    # Sidebar background
    rc.fill(0, 0, SW, H, C_COBALT)
    # Dark header strip full width
    rc.fill(0, H-95, W, 95, _rgb("#0F172A"))
    # Cobalt accent line under header
    rc.fill(0, H-99, W, 4, C_COBALT)

    # ── Header: Name + contact ──
    name = r.get("name") or "Your Name"
    rc.txt(W/2, H-42, name.upper(), "Helvetica-Bold", 20, C_WHITE, "center")
    title_line = cap_list(r.get("skills",[]))[:3]
    if title_line:
        rc.txt(W/2, H-60, "  ·  ".join(title_line), "Helvetica", 9, C_SIDETXT, "center")
    contact = "   |   ".join(x for x in [r.get("email"), r.get("phone")] if x)
    rc.txt(W/2, H-76, contact, "Helvetica", 8.5, C_SIDEDIM, "center")
    links = "   |   ".join(x for x in [r.get("linkedin"), r.get("github")] if x)
    if links: rc.txt(W/2, H-89, links, "Helvetica", 8, C_SIDEDIM, "center")

    # ── Sidebar content ──
    sy = H - 114
    def side_section(title, y):
        rc.txt(14, y, title, "Helvetica-Bold", 8, C_WHITE)
        rc.line(14, y-5, SW-14, y-5, _rgb("#4B7BFF"), 0.6)
        return y - 17

    skills = cap_list(r.get("skills",[]))
    if skills:
        sy = side_section("SKILLS", sy)
        for s in skills[:15]:
            sw_txt = stringWidth(s, "Helvetica", 8.5) + 16
            sw_txt = min(sw_txt, SW-28)
            rc.fill(12, sy-3, SW-26, 14, _rgb("#1E3A8A"))
            rc.txt(20, sy+1, s, "Helvetica", 8.5, C_WHITE)
            sy -= 18

    if r.get("education"):
        sy -= 6
        sy = side_section("EDUCATION", sy)
        for e in (r["education"] or [])[:3]:
            sy = rc.wrapped(14, sy, str(e), "Helvetica", 8, C_SIDETXT, SW-28, 12, 3)
            sy -= 4

    if r.get("certifications"):
        sy -= 4
        sy = side_section("CERTIFICATIONS", sy)
        for c in (r["certifications"] or [])[:4]:
            sy = rc.wrapped(14, sy, "▸ "+str(c), "Helvetica", 8, C_SIDETXT, SW-28, 12, 2)
            sy -= 3

    if r.get("achievements") and sy > 150:
        sy -= 4
        sy = side_section("ACHIEVEMENTS", sy)
        for a in (r["achievements"] or [])[:3]:
            sy = rc.wrapped(14, sy, "★ "+str(a), "Helvetica", 7.5, _rgb("#FCD34D"), SW-28, 12, 2)
            sy -= 3

    # ── Main content ──
    MX = SW + 20;  MW = W - SW - 32
    my = H - 112

    def main_section(title, y):
        rc.txt(MX, y, title, "Helvetica-Bold", 9, C_COBALT)
        rc.line(MX, y-5, MX+MW, y-5, C_COBALT, 0.9)
        return y - 18

    if r.get("summary"):
        my = main_section("PROFESSIONAL SUMMARY", my)
        my = rc.wrapped(MX, my, r["summary"], "Helvetica", 9.5, C_DARK, MW, 14, 3)
        my -= 10

    if r.get("experience_entries") or r.get("experience_bullets"):
        my = main_section("PROFESSIONAL EXPERIENCE", my)
        entries = r.get("experience_entries") or []
        if entries:
            for e in entries[:4]:
                hdr = e.get("header","")
                title_co, dates = _split_header(hdr)
                rc.txt(MX, my, title_co, "Helvetica-Bold", 10.5, C_DARK)
                if dates: rc.txt(MX+MW, my, dates, "Helvetica", 8.5, C_MID, "right")
                my -= 13
                my = rc.bullets(MX+8, my, e.get("bullets",[]), "Helvetica", 9.5,
                                 C_MID, MW-8, 13, max_n=5)
                my -= 6
        else:
            my = rc.bullets(MX, my, r.get("experience_bullets",[]),
                             "Helvetica", 9.5, C_MID, MW, 13, max_n=10)

    if r.get("projects") and my > 110:
        my = main_section("KEY PROJECTS", my)
        my = rc.bullets(MX, my, [str(p) for p in r["projects"][:4]],
                         "Helvetica", 9.5, C_MID, MW, 13, max_n=4)

    rc.save(); return buf.getvalue()


# ═══════════════════════════════════════════════════════════════════════════
# TEMPLATE 2 — PRESTIGE (Dark executive header)
# ═══════════════════════════════════════════════════════════════════════════
def _prestige(r):
    buf = BytesIO(); rc = RC(buf)
    C_NAVY = _rgb("#1E293B"); C_COBALT = _rgb("#2547F4")
    C_DARK  = _rgb("#0F172A"); C_MID   = _rgb("#475569")
    C_LIGHT = _rgb("#F1F5F9"); C_WHITE = colors.white
    C_GOLD  = _rgb("#F59E0B"); C_ACC   = _rgb("#2547F4")

    LM, RM = 42, W-42

    # ── Full-width dark header ──
    rc.fill(0, H-115, W, 115, C_DARK)
    # Gold accent bar
    rc.fill(0, H-118, W, 3, C_GOLD)
    # Bottom border of header
    rc.fill(0, H-121, W, 3, C_COBALT)

    name = r.get("name") or "Your Name"
    rc.txt(LM, H-50, name.upper(), "Helvetica-Bold", 24, C_WHITE)

    # Tagline from skills
    sk = cap_list(r.get("skills",[]))[:4]
    if sk:
        rc.txt(LM, H-70, "  ·  ".join(sk), "Helvetica", 9.5, _rgb("#94A3B8"))

    contact_parts = [x for x in [r.get("email"), r.get("phone"),
                                   r.get("linkedin"), r.get("github")] if x]
    contact = "   |   ".join(contact_parts)
    rc.txt(LM, H-88, contact, "Helvetica", 8.5, _rgb("#64748B"))

    if r.get("approx_experience_years"):
        exp_tag = f"{r['approx_experience_years']}+ Years Experience"
        rc.txt(RM, H-60, exp_tag, "Helvetica-Bold", 9, C_GOLD, "right")

    y = H - 140

    def section(title, yy):
        rc.txt(LM, yy, title, "Helvetica-Bold", 9.5, C_COBALT)
        rc.line(LM, yy-6, RM, yy-6, C_COBALT, 1.1)
        return yy - 20

    # Competency grid
    skills = cap_list(r.get("skills",[]))
    if skills:
        y = section("CORE COMPETENCIES", y)
        cw = (RM-LM)/4
        for i, s in enumerate(skills[:16]):
            col=i%4; row=i//4
            bx = LM + col*cw
            by = y - row*17
            rc.fill(bx+1, by-3, cw-4, 14, _rgb("#F8FAFC"))
            rc.stroke_rect(bx+1, by-3, cw-4, 14, _rgb("#CBD5E1"), 0.5)
            rc.txt(bx+7, by, s, "Helvetica-Bold", 8.5, C_COBALT)
        rows = ((min(len(skills),16)-1)//4)+1
        y -= rows*17 + 10

    if r.get("summary"):
        y = section("EXECUTIVE SUMMARY", y)
        y = rc.wrapped(LM, y, r["summary"], "Helvetica", 10, C_DARK, RM-LM, 15, 3)
        y -= 10

    if r.get("experience_entries") or r.get("experience_bullets"):
        y = section("PROFESSIONAL EXPERIENCE", y)
        entries = r.get("experience_entries") or []
        if entries:
            for e in entries[:4]:
                hdr = e.get("header","")
                title_co, dates = _split_header(hdr)
                rc.txt(LM, y, title_co, "Helvetica-Bold", 11, C_DARK)
                if dates: rc.txt(RM, y, dates, "Helvetica", 9, C_MID, "right")
                y -= 14
                y = rc.bullets(LM+12, y, e.get("bullets",[]), "Helvetica", 9.5,
                                C_MID, RM-LM-12, 13, sym="▸", sym_w=12, max_n=5)
                y -= 7
        else:
            y = rc.bullets(LM, y, r.get("experience_bullets",[]),
                            "Helvetica", 9.5, C_MID, RM-LM, 13, max_n=10)

    # Education + Certs
    if r.get("education") and y > 110:
        y = section("EDUCATION & CERTIFICATIONS", y)
        half = (RM-LM-20)//2
        ey = y; cy = y
        for e in (r["education"] or [])[:2]:
            ey = rc.wrapped(LM, ey, "▸ "+str(e), "Helvetica", 9.5, C_MID, half, 13, 2)
            ey -= 4
        for c in (r.get("certifications") or [])[:3]:
            cy = rc.wrapped(LM+half+20, cy, "▸ "+str(c), "Helvetica", 9.5, C_MID, half, 13, 2)
            cy -= 4

    rc.save(); return buf.getvalue()


# ═══════════════════════════════════════════════════════════════════════════
# TEMPLATE 3 — CLARITY (Ultra-clean minimal)
# ═══════════════════════════════════════════════════════════════════════════
def _clarity(r):
    buf = BytesIO(); rc = RC(buf)
    C_DARK  = _rgb("#111827"); C_MID = _rgb("#6B7280")
    C_LINE  = _rgb("#E5E7EB"); C_ACC = _rgb("#1D4ED8")
    C_PILL  = _rgb("#EFF6FF"); C_PIB = _rgb("#BFDBFE")

    LM, RM = 52, W-52; y = H-52

    # Thin top accent bar
    rc.fill(LM, H-8, RM-LM, 3, C_ACC)

    name = r.get("name") or "Your Name"
    rc.txt(LM, y, name, "Helvetica-Bold", 26, C_DARK)
    y -= 22

    # Contact row with separator dots
    parts = [x for x in [r.get("email"), r.get("phone"),
                           r.get("linkedin"), r.get("github")] if x]
    contact = "   ·   ".join(parts)
    rc.txt(LM, y, contact, "Helvetica", 9, C_MID)
    y -= 8
    rc.line(LM, y, RM, y, C_LINE, 1.5); y -= 16

    def section(title, yy):
        rc.txt(LM, yy, title, "Helvetica-Bold", 8, C_MID)
        rc.line(LM, yy-5, RM, yy-5, C_LINE, 0.6)
        return yy - 17

    if r.get("summary"):
        y = section("SUMMARY", y)
        y = rc.wrapped(LM, y, r["summary"], "Helvetica", 10.5, C_DARK, RM-LM, 16, 3)
        y -= 12

    skills = cap_list(r.get("skills",[]))
    if skills:
        y = section("SKILLS", y)
        x_pos = LM
        for s in skills[:22]:
            sw = stringWidth(s, "Helvetica-Bold", 9) + 18
            if x_pos+sw > RM: x_pos = LM; y -= 17
            rc.fill(x_pos, y-4, sw, 15, C_PILL)
            rc.stroke_rect(x_pos, y-4, sw, 15, C_PIB, 0.5)
            rc.txt(x_pos+9, y, s, "Helvetica-Bold", 9, C_ACC)
            x_pos += sw + 6
        y -= 20

    if r.get("experience_entries") or r.get("experience_bullets"):
        y = section("EXPERIENCE", y)
        entries = r.get("experience_entries") or []
        if entries:
            for e in entries[:4]:
                hdr = e.get("header","")
                title_co, dates = _split_header(hdr)
                rc.txt(LM, y, title_co, "Helvetica-Bold", 11, C_DARK)
                if dates: rc.txt(RM, y, dates, "Helvetica", 9, C_MID, "right")
                y -= 14
                y = rc.bullets(LM+14, y, e.get("bullets",[]), "Helvetica", 9.5,
                                C_MID, RM-LM-14, 13, sym="—", sym_w=12, max_n=5)
                y -= 8
        else:
            y = rc.bullets(LM, y, r.get("experience_bullets",[]),
                            "Helvetica", 9.5, C_MID, RM-LM, 13, max_n=10)

    for title, key in [("PROJECTS","projects"),("EDUCATION","education"),
                       ("CERTIFICATIONS","certifications"),("ACHIEVEMENTS","achievements")]:
        if r.get(key) and y > 100:
            y = section(title, y)
            for item in (r[key] or [])[:4]:
                y = rc.wrapped(LM+14, y, "— "+str(item), "Helvetica", 9.5,
                                C_MID, RM-LM-14, 13, 2)
                y -= 4

    # Bottom accent
    rc.fill(LM, 18, RM-LM, 2, C_ACC)
    rc.save(); return buf.getvalue()


# ═══════════════════════════════════════════════════════════════════════════
# TEMPLATE 4 — VIVID (Teal creative)
# ═══════════════════════════════════════════════════════════════════════════
def _vivid(r):
    buf = BytesIO(); rc = RC(buf)
    C_TEAL  = _rgb("#0D9488"); C_DTEAL = _rgb("#134E4A")
    C_DARK  = _rgb("#1C1917"); C_MID   = _rgb("#57534E")
    C_WHITE = colors.white;    C_AMBER = _rgb("#F59E0B")
    C_LTEAL = _rgb("#CCFBF1"); C_BG    = _rgb("#F0FDFA")

    LM, RM = 44, W-44

    # ── Header band ──
    rc.fill(0, H-105, W, 105, C_DTEAL)
    # Teal gradient strip
    rc.fill(0, H-108, W, 3, C_TEAL)
    # Amber accent dot grid (decorative)
    for i in range(6):
        rc.fill(RM - 30 - i*12, H-30, 4, 4, _rgb("#FCD34D"))
        rc.fill(RM - 26 - i*12, H-42, 4, 4, _rgb("#FCD34D"))

    name = r.get("name") or "Your Name"
    rc.txt(LM, H-46, name, "Helvetica-Bold", 22, C_WHITE)
    sk_preview = "  ·  ".join(cap_list(r.get("skills",[]))[:4])
    rc.txt(LM, H-66, sk_preview, "Helvetica", 9, C_LTEAL)
    contact = "  |  ".join(x for x in [r.get("email"), r.get("phone"),
                                         r.get("linkedin")] if x)
    rc.txt(LM, H-84, contact, "Helvetica", 8.5, _rgb("#99F6E4"))
    if r.get("approx_experience_years"):
        tag = f"  {r['approx_experience_years']}+ YRS EXP"
        rc.txt(RM, H-52, tag, "Helvetica-Bold", 9, C_AMBER, "right")

    y = H - 122

    def section(title, yy):
        # Teal left marker
        rc.fill(LM-6, yy-1, 3, 12, C_TEAL)
        rc.txt(LM+2, yy, title, "Helvetica-Bold", 9, C_TEAL)
        rc.line(LM+2, yy-6, RM, yy-6, _rgb("#99F6E4"), 0.7)
        return yy - 20

    if r.get("summary"):
        y = section("PROFILE", y)
        y = rc.wrapped(LM, y, r["summary"], "Helvetica", 10, C_DARK, RM-LM, 15, 3)
        y -= 10

    skills = cap_list(r.get("skills",[]))
    if skills:
        y = section("SKILLS & TOOLS", y)
        cw = (RM-LM)/3
        for i, s in enumerate(skills[:15]):
            col=i%3; row=i//3
            bx = LM + col*cw
            by = y - row*17
            rc.fill(bx+1, by-3, cw-4, 14, C_BG)
            rc.stroke_rect(bx+1, by-3, cw-4, 14, C_LTEAL, 0.6)
            rc.txt(bx+8, by, s, "Helvetica-Bold", 8.5, C_TEAL)
        rows = ((min(len(skills),15)-1)//3)+1
        y -= rows*17 + 8

    if r.get("experience_entries") or r.get("experience_bullets"):
        y = section("EXPERIENCE", y)
        entries = r.get("experience_entries") or []
        if entries:
            for e in entries[:4]:
                hdr = e.get("header","")
                title_co, dates = _split_header(hdr)
                rc.txt(LM, y, title_co, "Helvetica-Bold", 10.5, C_DARK)
                if dates: rc.txt(RM, y, dates, "Helvetica", 8.5, C_MID, "right")
                y -= 13
                y = rc.bullets(LM+10, y, e.get("bullets",[]), "Helvetica", 9.5,
                                C_MID, RM-LM-10, 13, sym="◆", sym_w=12, max_n=5)
                y -= 7
        else:
            y = rc.bullets(LM, y, r.get("experience_bullets",[]),
                            "Helvetica", 9.5, C_MID, RM-LM, 13, max_n=10)

    if r.get("education") and y > 120:
        y = section("EDUCATION & CERTIFICATIONS", y)
        for edu in (r["education"] or [])[:2]:
            y = rc.wrapped(LM, y, "◆ "+str(edu), "Helvetica", 9.5, C_MID, RM-LM, 13, 2)
            y -= 3
        for c in (r.get("certifications") or [])[:2]:
            y = rc.wrapped(LM, y, "◆ "+str(c), "Helvetica", 9.5, C_MID, RM-LM, 13, 2)
            y -= 3

    # Footer teal bar
    rc.fill(0, 0, W, 10, C_DTEAL)
    rc.save(); return buf.getvalue()


# ═══════════════════════════════════════════════════════════════════════════
# TEMPLATE 5 — HERITAGE (Classic formal)
# ═══════════════════════════════════════════════════════════════════════════
def _heritage(r):
    buf = BytesIO(); rc = RC(buf)
    C_VIOLET = _rgb("#6D28D9"); C_DVIOLET = _rgb("#4C1D95")
    C_DARK   = _rgb("#1E1B4B"); C_MID    = _rgb("#4B5563")
    C_WHITE  = colors.white;    C_GREEN  = _rgb("#059669")
    C_LVIOLET= _rgb("#EDE9FE")

    LM, RM = 48, W-48

    # ── Top border ──
    rc.fill(0, H-6, W, 6, C_VIOLET)
    rc.fill(0, H-10, W, 4, C_GREEN)

    y = H - 40
    # Name centred
    name = r.get("name") or "Your Name"
    rc.txt(W/2, y, name.upper(), "Helvetica-Bold", 22, C_DARK, "center")
    y -= 18

    # Contact centred
    parts = [x for x in [r.get("email"), r.get("phone"),
                          r.get("linkedin"), r.get("github")] if x]
    rc.txt(W/2, y, "   |   ".join(parts), "Helvetica", 9, C_MID, "center")
    y -= 12

    # Double rule
    rc.line(LM, y, RM, y, C_VIOLET, 2.0); y -= 3
    rc.line(LM, y, RM, y, C_GREEN, 0.8);  y -= 14

    def section(title, yy):
        rc.txt(LM, yy, title, "Helvetica-Bold", 10, C_VIOLET)
        rc.line(LM, yy-6, RM, yy-6, C_VIOLET, 0.9)
        return yy - 20

    if r.get("summary"):
        y = section("PROFESSIONAL SUMMARY", y)
        y = rc.wrapped(LM, y, r["summary"], "Helvetica", 10, C_DARK, RM-LM, 15, 3)
        y -= 10

    skills = cap_list(r.get("skills",[]))
    if skills:
        y = section("CORE COMPETENCIES", y)
        # 3-column
        cw = (RM-LM)/3
        for i, s in enumerate(skills[:15]):
            col=i%3; row=i//3
            rc.txt(LM+col*cw+8, y-row*16, "•  "+s, "Helvetica", 9.5, C_MID)
        rows = ((min(len(skills),15)-1)//3)+1
        y -= rows*16 + 8

    if r.get("experience_entries") or r.get("experience_bullets"):
        y = section("PROFESSIONAL EXPERIENCE", y)
        entries = r.get("experience_entries") or []
        if entries:
            for e in entries[:4]:
                hdr = e.get("header","")
                title_co, dates = _split_header(hdr)
                rc.txt(LM, y, title_co, "Helvetica-Bold", 11, C_DARK)
                if dates: rc.txt(RM, y, dates, "Helvetica", 9, C_MID, "right")
                y -= 14
                y = rc.bullets(LM+14, y, e.get("bullets",[]), "Helvetica", 9.5,
                                C_MID, RM-LM-14, 13, max_n=5)
                y -= 7
        else:
            y = rc.bullets(LM, y, r.get("experience_bullets",[]),
                            "Helvetica", 9.5, C_MID, RM-LM, 13, max_n=10)

    for title, key in [("EDUCATION","education"),
                       ("CERTIFICATIONS","certifications"),
                       ("ACHIEVEMENTS","achievements")]:
        if r.get(key) and y > 100:
            y = section(title, y)
            for item in (r[key] or [])[:3]:
                y = rc.wrapped(LM, y, "•  "+str(item), "Helvetica", 9.5,
                                C_MID, RM-LM, 14, 2)
                y -= 4

    # Bottom border
    rc.fill(0, 0, W, 6, C_VIOLET)
    rc.fill(0, 6, W, 4, C_GREEN)
    rc.save(); return buf.getvalue()


# ── Public API ───────────────────────────────────────────────────────────────
_BUILDERS = {
    "nova": _nova, "prestige": _prestige, "clarity": _clarity,
    "vivid": _vivid, "heritage": _heritage,
}

def build_pdf(r, tid): return _BUILDERS.get(tid, _nova)(r)

def build_docx(r, tid):
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.oxml.ns import qn; from docx.oxml import OxmlElement
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    ACC = {"nova":"2547F4","prestige":"2547F4","clarity":"1D4ED8",
           "vivid":"0D9488","heritage":"6D28D9"}.get(tid,"2547F4")
    DRK = {"nova":"13161F","prestige":"0F172A","clarity":"111827",
           "vivid":"1C1917","heritage":"1E1B4B"}.get(tid,"13161F")

    def rgb(h): return RGBColor(int(h[:2],16),int(h[2:4],16),int(h[4:],16))
    def hr(doc, col):
        p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(1); p.paragraph_format.space_after=Pt(3)
        pPr=p._p.get_or_add_pPr(); pBdr=OxmlElement('w:pBdr')
        b=OxmlElement('w:bottom'); b.set(qn('w:val'),'single')
        b.set(qn('w:sz'),'8'); b.set(qn('w:space'),'1'); b.set(qn('w:color'),col)
        pBdr.append(b); pPr.append(pBdr)

    doc = Document()
    for s in doc.sections:
        s.left_margin=s.right_margin=Inches(0.75)
        s.top_margin=s.bottom_margin=Inches(0.6)

    skills = cap_list(r.get("skills",[]))
    name   = r.get("name") or "Your Name"

    # Name
    np = doc.add_paragraph(); np.alignment = WD_ALIGN_PARAGRAPH.CENTER
    nr = np.add_run(name.upper()); nr.bold=True; nr.font.size=Pt(20)
    nr.font.color.rgb = rgb(ACC); np.paragraph_format.space_after=Pt(2)

    # Contact
    cp = doc.add_paragraph(); cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    contact = "   |   ".join(x for x in [r.get("email"),r.get("phone"),
                              r.get("linkedin"),r.get("github")] if x)
    cr = cp.add_run(contact); cr.font.size=Pt(8.5)
    cr.font.color.rgb=rgb("555555"); cp.paragraph_format.space_after=Pt(6)
    hr(doc, ACC)

    def sec(t):
        p=doc.add_paragraph(); run=p.add_run(t.upper())
        run.bold=True; run.font.size=Pt(9); run.font.color.rgb=rgb(ACC)
        p.paragraph_format.space_before=Pt(8); p.paragraph_format.space_after=Pt(1)
        hr(doc, ACC)

    def bold_line(text):
        p=doc.add_paragraph(); run=p.add_run(str(text))
        run.bold=True; run.font.size=Pt(10.5); run.font.color.rgb=rgb(DRK)
        p.paragraph_format.space_after=Pt(2)

    def bul(text):
        p=doc.add_paragraph(style="List Bullet")
        p.paragraph_format.left_indent=Inches(0.2); p.paragraph_format.space_after=Pt(2)
        r2=p.add_run(str(text)); r2.font.size=Pt(9.5); r2.font.color.rgb=rgb("444444")

    def skill_grid():
        cols_n=3; sk=skills[:18]
        rows=[sk[i:i+cols_n] for i in range(0,len(sk),cols_n)]
        t=doc.add_table(rows=len(rows),cols=cols_n); t.style="Table Grid"
        for ri,row_items in enumerate(rows):
            for ci in range(cols_n):
                cell=t.rows[ri].cells[ci]
                cell.text=row_items[ci] if ci<len(row_items) else ""
                runs=cell.paragraphs[0].runs
                run=runs[0] if runs else cell.paragraphs[0].add_run(cell.text)
                run.font.size=Pt(9); run.bold=True; run.font.color.rgb=rgb(ACC)

    if r.get("summary"):
        sec("Professional Summary")
        p=doc.add_paragraph(); p.add_run(r["summary"]).font.size=Pt(10)

    if skills:
        sec("Core Skills"); skill_grid()
        if r.get("suggested_skills_to_add"):
            p=doc.add_paragraph()
            p.add_run("★ Consider adding (only if truthful): "+
                      ", ".join(r["suggested_skills_to_add"])).font.size=Pt(8.5)

    if r.get("experience_entries") or r.get("experience_bullets"):
        sec("Professional Experience")
        entries = r.get("experience_entries") or []
        if entries:
            for e in entries:
                hdr=e.get("header",""); title_co, dates = _split_header(hdr)
                p=doc.add_paragraph()
                r1=p.add_run(title_co); r1.bold=True; r1.font.size=Pt(10.5)
                r1.font.color.rgb=rgb(DRK)
                if dates:
                    r2=p.add_run("  |  "+dates); r2.font.size=Pt(9)
                    r2.font.color.rgb=rgb("777777")
                for b in (e.get("bullets") or [])[:6]: bul(b)
        else:
            for b in (r.get("experience_bullets") or [])[:12]: bul(b)

    for title, key in [("Projects","projects"),("Education","education"),
                       ("Certifications","certifications"),("Achievements","achievements")]:
        if r.get(key):
            sec(title)
            for item in (r[key] or []): bul(item)

    buf=BytesIO(); doc.save(buf); return buf.getvalue()


def cover_letter_pdf(text, tid="nova"):
    PAL = {"nova":"2547F4","prestige":"1E293B","clarity":"1D4ED8",
           "vivid":"0D9488","heritage":"6D28D9"}
    acc = _rgb("#"+PAL.get(tid,"2547F4"))
    buf = BytesIO(); rc = RC(buf)
    LM, RM = 55, W-55; y = H-50

    rc.fill(0, H-8, W, 8, acc)
    rc.txt(LM, y, "Cover Letter", "Helvetica-Bold", 16, acc)
    y -= 8; rc.line(LM, y, RM, y, acc, 1.5); y -= 22

    dark = _rgb("#1E293B"); mid = _rgb("#4B5563")
    for para in text.split("\n\n"):
        para = para.strip()
        if not para: continue
        y = rc.wrapped(LM, y, para, "Helvetica", 11, dark, RM-LM, 17, 20)
        y -= 10
        if y < 70: break

    rc.fill(0, 0, W, 8, acc)
    rc.save(); return buf.getvalue()


def cover_letter_docx(text):
    from docx import Document
    from docx.shared import Pt, Inches
    doc = Document()
    for s in doc.sections:
        s.left_margin=s.right_margin=Inches(1.0)
        s.top_margin=s.bottom_margin=Inches(1.0)
    for para in text.split("\n\n"):
        if para.strip():
            p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(10)
            p.add_run(para).font.size=Pt(11)
    buf=BytesIO(); doc.save(buf); return buf.getvalue()
