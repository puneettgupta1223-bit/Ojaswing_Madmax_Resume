"""
AI Career Accelerator — v7
Clean rewrite: correct template names, no "RESUME" header, 5 visual cards, instant downloads
Run: streamlit run app.py  |  python -m streamlit run app.py
"""
import sys
sys.path.insert(0, ".")

import streamlit as st
from lib import engine, jobs as jobs_lib
from lib.parser import extract_text
from lib.templates import (
    build_pdf, build_docx,
    cover_letter_pdf, cover_letter_docx,
    TEMPLATE_NAMES, SWATCH_CSS, cap_list
)

st.set_page_config(
    page_title="AI Career Accelerator",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'Inter',sans-serif;}

.ring-wrap{display:flex;flex-direction:column;align-items:center;gap:6px;}
.ring-label{font-size:.72rem;font-weight:600;text-transform:uppercase;letter-spacing:.07em;color:#6B7280;}

.bar-row{display:flex;align-items:center;gap:10px;margin-bottom:8px;}
.bar-lbl{width:140px;font-size:.82rem;color:#374151;font-weight:500;}
.bar-bg{flex:1;height:10px;background:#E5E7EB;border-radius:5px;overflow:hidden;}
.bar-fill{height:100%;border-radius:5px;}
.bar-val{width:40px;text-align:right;font-size:.83rem;font-weight:700;}

.tpl-card{border:2px solid #E5E7EB;border-radius:14px;padding:12px 10px 10px;
          text-align:center;transition:all .2s;}
.tpl-card.sel{border-color:#2547F4;background:#EEF2FF;}
.tpl-swatch{height:72px;border-radius:9px;margin-bottom:9px;}
.tpl-name{font-size:.82rem;font-weight:700;color:#1E293B;line-height:1.3;}
.tpl-desc{font-size:.7rem;color:#6B7280;margin-top:3px;}
.tpl-sel-badge{font-size:.7rem;color:#2547F4;font-weight:700;margin-top:5px;}

.jcard{background:#fff;border:1px solid #E5E7EB;border-radius:12px;
       padding:1rem 1.2rem;margin-bottom:.7rem;transition:box-shadow .2s;}
.jcard:hover{box-shadow:0 4px 14px rgba(0,0,0,.08);border-color:#C7D2FE;}
.badge{display:inline-block;background:#EEF2FF;color:#4F46E5;
       border-radius:20px;padding:2px 9px;font-size:.73rem;font-weight:500;margin:2px;}
.badge-g{background:#DCFCE7;color:#166534;}
.badge-a{background:#FEF9C3;color:#854D0E;}
.apply-btn{display:inline-block;padding:6px 14px;border-radius:8px;
           font-size:.8rem;font-weight:600;text-decoration:none!important;
           margin-right:5px;margin-top:8px;}
.li-btn{background:#0A66C2;color:#fff!important;}
.nk-btn{background:#FF7555;color:#fff!important;}
.id-btn{background:#2164F3;color:#fff!important;}
.sec{font-size:1.05rem;font-weight:700;color:#1E293B;
     border-left:4px solid #2547F4;padding-left:10px;margin:1.2rem 0 .7rem;}
.ibox{background:#FFFBEB;border-left:4px solid #F59E0B;border-radius:6px;
      padding:.6rem 1rem;font-size:.87rem;margin:.4rem 0;}
.obox{background:#F0FDF4;border-left:4px solid #22C55E;border-radius:6px;
      padding:.6rem 1rem;font-size:.87rem;margin:.4rem 0;}
.ebox{background:#FEF2F2;border-left:4px solid #EF4444;border-radius:6px;
      padding:.6rem 1rem;font-size:.87rem;margin:.4rem 0;}
</style>
""", unsafe_allow_html=True)

# ── Session state ────────────────────────────────────────────────────────────
_DEFAULTS = {
    "resume_text": "",
    "parsed": None,
    "analysis": None,
    "optimized": None,
    "tpl_id": "nova",          # default to first real template
    "gen_pdfs": {},
    "gen_docxs": {},
    "name_manual": "",
}
for k, v in _DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v
ss = st.session_state

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎯 Career Accelerator")
    st.caption("Free · Offline · Private")
    page = st.radio("Go to", [
        "🏠  Home",
        "📊  Resume Analyzer",
        "📄  Resume Generator",
        "🎯  JD Match",
        "✉️   Cover Letter",
        "💼  Jobs (25+)",
        "🎤  Interview Coach",
    ], label_visibility="collapsed")
    st.divider()
    st.caption("Apply links open original portals. We never ask for your portal password.")

# ── Template display data (from templates.py) ─────────────────────────────
# TEMPLATE_NAMES = {"nova": "Nova — ...", "prestige": "Prestige — ...", ...}
_TPL_IDS    = list(TEMPLATE_NAMES.keys())   # ['nova','prestige','clarity','vivid','heritage']
_TPL_SHORT  = {k: v.split(" — ")[0] for k,v in TEMPLATE_NAMES.items()}
_TPL_DESC   = {k: v.split(" — ")[1] if " — " in v else "" for k,v in TEMPLATE_NAMES.items()}
_SWATCH     = SWATCH_CSS   # imported directly from templates.py — always in sync

# Ensure tpl_id is always valid
if ss.tpl_id not in _TPL_IDS:
    ss.tpl_id = _TPL_IDS[0]

# ── Shared helpers ───────────────────────────────────────────────────────────
def sec(t):
    st.markdown(f'<p class="sec">{t}</p>', unsafe_allow_html=True)

def resume_uploader(key):
    up = st.file_uploader(
        "Upload PDF or DOCX", type=["pdf","docx"], key=key+"_up",
        help="File is read locally — never uploaded anywhere."
    )
    if up is not None:
        try:
            ss.resume_text = extract_text(up)
            st.success(f"✅ Read **{len(ss.resume_text.split()):,} words** from **{up.name}**")
        except Exception as e:
            st.error(str(e))
    txt = st.text_area(
        "…or paste resume text",
        value=ss.resume_text, height=200,
        key=key+"_ta", placeholder="Paste your full resume here…"
    )
    if up is None:
        ss.resume_text = txt
    return ss.resume_text

def name_field(key="name_fld"):
    """Always show a name field so user can correct / fill it."""
    detected = (ss.parsed or {}).get("name","") or ""
    val = st.text_input(
        "Your full name (edit if wrong or missing)",
        value=ss.name_manual or detected,
        key=key,
        placeholder="e.g. Puneet Gupta"
    )
    ss.name_manual = val
    return val.strip()

def score_ring(label, val, size=90):
    r   = size/2 - 9
    c   = 2*3.14159*r
    col = "#22C55E" if val>=75 else "#F59E0B" if val>=50 else "#EF4444"
    off = c*(1-val/100)
    st.markdown(f"""
    <div class="ring-wrap">
      <svg width="{size}" height="{size}">
        <circle cx="{size/2}" cy="{size/2}" r="{r}"
          fill="none" stroke="#E5E7EB" stroke-width="8"/>
        <circle cx="{size/2}" cy="{size/2}" r="{r}"
          fill="none" stroke="{col}" stroke-width="8" stroke-linecap="round"
          stroke-dasharray="{c:.1f}" stroke-dashoffset="{off:.1f}"
          transform="rotate(-90 {size/2} {size/2})"/>
        <text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle"
          font-size="{size//4}" font-weight="700" fill="{col}">{val}</text>
      </svg>
      <span class="ring-label">{label}</span>
    </div>""", unsafe_allow_html=True)

def stat_bar(label, val, col="#2547F4"):
    st.markdown(f"""
    <div class="bar-row">
      <span class="bar-lbl">{label}</span>
      <div class="bar-bg">
        <div class="bar-fill" style="width:{val}%;background:{col}"></div>
      </div>
      <span class="bar-val" style="color:{col}">{val}</span>
    </div>""", unsafe_allow_html=True)

def dl_pair(pdf_b, docx_b, base, ksuffix=""):
    c1, c2 = st.columns(2)
    c1.download_button(
        "⬇️ Download PDF",
        data=bytes(pdf_b), file_name=f"{base}.pdf",
        mime="application/pdf", use_container_width=True,
        key=f"dl_pdf_{base}_{ksuffix}_{len(pdf_b)}"
    )
    c2.download_button(
        "⬇️ Download Word (.docx)",
        data=bytes(docx_b),
        file_name=f"{base}.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        use_container_width=True,
        key=f"dl_docx_{base}_{ksuffix}_{len(docx_b)}"
    )

def template_cards(show_select_btn=True):
    """5 visual template cards with colour swatches."""
    sec("🎨 Choose Your Template")
    st.caption("All 5 templates are ATS-safe. Pick the style that matches your industry.")
    cols = st.columns(5)
    for col_ui, tid in zip(cols, _TPL_IDS):
        selected = (ss.tpl_id == tid)
        card_cls = "tpl-card sel" if selected else "tpl-card"
        badge    = '<div class="tpl-sel-badge">✓ Selected</div>' if selected else ""
        col_ui.markdown(f"""
        <div class="{card_cls}">
          <div class="tpl-swatch" style="background:{_SWATCH[tid]}"></div>
          <div class="tpl-name">{_TPL_SHORT[tid]}</div>
          <div class="tpl-desc">{_TPL_DESC.get(tid,'')}</div>
          {badge}
        </div>""", unsafe_allow_html=True)
        if show_select_btn:
            if col_ui.button("Select", key=f"sel_{tid}", use_container_width=True):
                ss.tpl_id = tid
                st.rerun()


# ════════════════════════════════════════════════════════════════════════
# HOME
# ════════════════════════════════════════════════════════════════════════
if page == "🏠  Home":
    st.markdown("## 🎯 AI Career Accelerator")
    st.markdown("ATS Resume Optimizer · 5 Beautiful Templates · JD Matching · 25 Jobs · Interview Coach")
    st.markdown('<div class="obox">✅ 100% Free &nbsp;·&nbsp; No API key needed &nbsp;·&nbsp; No signup &nbsp;·&nbsp; Runs on your computer</div>', unsafe_allow_html=True)
    st.write("")
    cols = st.columns(3)
    for i,(icon,title,desc) in enumerate([
        ("📊","Resume Analyzer","ATS score rings · keyword gaps · weak-bullet rewrites · formatting checklist"),
        ("📄","Resume Generator","5 visual templates · PDF + DOCX per template · your actual name & skills"),
        ("🎯","JD Match","Match % · skill gap · tailored resume + cover letter in all 5 templates"),
        ("✉️","Cover Letter","Personalised letters · PDF + DOCX · 4 styles × 5 tones"),
        ("💼","Jobs (25+)","Direct LinkedIn · Naukri · Indeed apply links on every job card"),
        ("🎤","Interview Coach","Role questions · STAR framework · JD-targeted questions"),
    ]):
        with cols[i%3]:
            with st.container(border=True):
                st.markdown(f"### {icon} {title}")
                st.caption(desc)

    st.write(""); st.write("")
    st.markdown("### Preview Templates")
    template_cards(show_select_btn=False)
    st.info("👈 Use the sidebar to start. Begin with **Resume Analyzer** then **Resume Generator**.")


# ════════════════════════════════════════════════════════════════════════
# RESUME ANALYZER
# ════════════════════════════════════════════════════════════════════════
elif page == "📊  Resume Analyzer":
    st.markdown("## 📊 Resume Analyzer")
    st.caption("Instant ATS scoring, keyword detection, weak-bullet rewrites — fully offline, under 1 second.")

    text = resume_uploader("ra")
    ready = len(text.strip()) >= 80
    if not ready:
        st.markdown('<div class="ibox">⬆️ Upload or paste your resume above — button enables automatically.</div>', unsafe_allow_html=True)

    if st.button("🔍 Analyze My Resume", type="primary", disabled=not ready, key="btn_ra"):
        with st.spinner("Analyzing…"):
            ss.parsed   = engine.parse_resume(text)
            ss.analysis = engine.analyze_resume(text, ss.parsed)
        ss.name_manual = ss.parsed.get("name","") or ""

    if ss.analysis and ss.parsed:
        a, p = ss.analysis, ss.parsed

        sec("ATS Score")
        r1,r2,r3,r4 = st.columns(4)
        with r1: score_ring("ATS",          a["ats_score"])
        with r2: score_ring("Keywords",     a["keyword_score"])
        with r3: score_ring("Formatting",   a["formatting_score"])
        with r4: score_ring("Bullets",      a["readability_score"])

        st.write("")
        stat_bar("ATS Score",      a["ats_score"],      "#2547F4")
        stat_bar("Keyword Match",  a["keyword_score"],  "#0D9488")
        stat_bar("Formatting",     a["formatting_score"],"#7C3AED")
        stat_bar("Bullet Quality", a["readability_score"],"#F59E0B")

        v = a["ats_score"]
        if v>=75:   st.markdown('<div class="obox">✅ Strong resume — tailor it to each JD for best results.</div>', unsafe_allow_html=True)
        elif v>=50: st.markdown('<div class="ibox">⚠️ Average — apply recommendations below before sending.</div>', unsafe_allow_html=True)
        else:       st.markdown('<div class="ebox">🔴 Low score — fix all High-impact items first.</div>', unsafe_allow_html=True)

        sec("Detected Contact Info")
        ci1,ci2 = st.columns(2)
        with ci1:
            st.write(f"**Name:** {p['name'] or '⚠️ Not detected — enter it in Generator'}")
            st.write(f"**Email:** {p['email'] or '⚠️ Missing'}")
            st.write(f"**Phone:** {p['phone'] or '⚠️ Missing'}")
        with ci2:
            st.write(f"**LinkedIn:** {p['linkedin'] or '⚠️ Not found'}")
            st.write(f"**Experience span:** ~{p['approx_experience_years']} yrs" if p['approx_experience_years'] else "**Experience span:** Could not detect")

        sec("Formatting Checklist")
        for label,ok in a["fmt_checks"]:
            st.write(("✅ " if ok else "❌ ") + label)

        sec(f"Detected Skills — {len(a['detected_skills'])} found")
        if a["detected_skills"]:
            st.markdown(
                " ".join(f'<span class="badge">{s}</span>' for s in cap_list(a["detected_skills"])),
                unsafe_allow_html=True
            )
        else:
            st.markdown('<div class="ibox">No skills matched — add a clear Skills section.</div>', unsafe_allow_html=True)

        if a["weak_bullets"]:
            sec(f"Weak Bullets ({len(a['weak_bullets'])}) — rewrite these")
            for b in a["weak_bullets"]:
                with st.container(border=True):
                    st.markdown(f"<span style='text-decoration:line-through;color:#9CA3AF'>{b['original']}</span>", unsafe_allow_html=True)
                    st.caption(f"❌ {b['issue']}")
                    st.markdown(f"💡 **{b['suggestion']}**")

        sec("Recommendations")
        for s in a["suggestions"]:
            icon = {"high":"🔴","medium":"🟡","low":"⚪"}[s["impact"]]
            with st.container(border=True):
                st.markdown(f"{icon} **{s['area']}** — {s['impact']} impact")
                st.write(s["recommendation"])

        st.success("✅ Now go to **Resume Generator** to build your PDF/DOCX.")


# ════════════════════════════════════════════════════════════════════════
# RESUME GENERATOR
# ════════════════════════════════════════════════════════════════════════
elif page == "📄  Resume Generator":
    st.markdown("## 📄 Resume Generator")
    st.caption("Upload → enter your name → choose a template → download PDF and Word instantly.")

    # Step 1: Upload
    sec("Step 1 — Upload or paste your resume")
    text = resume_uploader("rg")

    # Step 2: Name (always visible so user can fix "RESUME" header issue)
    sec("Step 2 — Confirm your name")
    name_val = name_field("rg_name")
    if not name_val:
        st.markdown('<div class="ibox">⚠️ Enter your name above — it will appear at the top of the resume instead of a generic header.</div>', unsafe_allow_html=True)

    # Step 3: Optional JD + variant
    sec("Step 3 — Options (optional)")
    jd_text = st.text_area(
        "Job description (paste to get a role-tailored resume)",
        height=100, key="rg_jd",
        placeholder="Paste job description here for a tailored resume…"
    )
    variant = st.selectbox("Resume variant", ["ats","executive","fresher","international"],
        format_func=lambda v: {
            "ats":           "ATS Optimized — best for most applications",
            "executive":     "Executive / Senior Leader",
            "fresher":       "Fresher / Entry Level",
            "international": "International / Global roles",
        }[v])

    # Step 4: Template choice
    sec("Step 4 — Pick your template")
    template_cards()

    # Step 5: Generate
    sec("Step 5 — Generate")
    ready = len(text.strip()) >= 80
    if not ready:
        st.markdown('<div class="ibox">⬆️ Upload or paste your resume in Step 1 first.</div>', unsafe_allow_html=True)

    if st.button("⚡ Generate Resume (All 5 Templates)", type="primary",
                 disabled=not ready, key="btn_rg"):
        with st.spinner("Building your resume in all 5 templates…"):
            p  = engine.parse_resume(text)
            # Apply manually entered name (fixes "RESUME" header)
            if name_val:
                p["name"] = name_val
            elif not p.get("name"):
                p["name"] = "Your Name"

            jd  = engine.analyze_jd(jd_text) if len(jd_text.strip()) > 30 else None
            opt = engine.build_optimized_resume(p, jd, variant)

            ss.parsed    = p
            ss.optimized = opt
            ss.name_manual = opt["name"]

            # Build ALL 5 PDFs and DOCXs immediately
            pdfs, docxs = {}, {}
            for tid in _TPL_IDS:
                pdfs[tid]  = build_pdf(opt, tid)
                docxs[tid] = build_docx(opt, tid)
            ss["gen_pdfs"]  = pdfs
            ss["gen_docxs"] = docxs

        st.success(f"✅ Resume generated for **{opt['name']}** — choose a template tab below to download.")

    # ── Results ──────────────────────────────────────────────────────
    if ss.get("gen_pdfs") and ss.optimized:
        opt   = ss.optimized
        pdfs  = ss["gen_pdfs"]
        docxs = ss["gen_docxs"]

        # ── PREVIEW FIRST ──
        sec("📋 Your Resume Content")
        with st.container(border=True):
            # Name as the heading — NOT "Resume"
            st.markdown(
                f"<h2 style='margin:0 0 4px;color:#2547F4'>{opt['name']}</h2>",
                unsafe_allow_html=True
            )
            contact = " | ".join(x for x in [
                opt.get("email"), opt.get("phone"),
                opt.get("linkedin"), opt.get("github")
            ] if x)
            if contact:
                st.caption(contact)
            st.divider()

            if opt.get("summary"):
                st.markdown("**Professional Summary**")
                st.info(opt["summary"])

            if opt.get("skills"):
                st.markdown("**Core Skills**")
                sk_caps = cap_list(opt["skills"])
                st.markdown(
                    " ".join(f'<span class="badge">{s}</span>' for s in sk_caps),
                    unsafe_allow_html=True
                )
                st.write("")

            if opt.get("suggested_skills_to_add"):
                st.markdown(
                    f'<div class="ibox">★ <b>Add only if truthful:</b> '
                    + ", ".join(f"<b>{s}</b>" for s in cap_list(opt["suggested_skills_to_add"]))
                    + "</div>", unsafe_allow_html=True
                )

            if opt.get("experience_entries"):
                st.markdown("**Professional Experience**")
                for e in opt["experience_entries"]:
                    with st.container(border=True):
                        st.markdown(f"**{e.get('header','')}**")
                        for b in e.get("bullets",[])[:5]:
                            st.write(f"• {b}")
            elif opt.get("experience_bullets"):
                st.markdown("**Professional Experience**")
                for b in opt["experience_bullets"][:12]:
                    st.write(f"• {b}")

            for sname, key in [
                ("Education","education"),
                ("Certifications","certifications"),
                ("Achievements","achievements"),
                ("Projects","projects"),
            ]:
                if opt.get(key):
                    st.markdown(f"**{sname}**")
                    for item in opt[key]:
                        st.write(f"• {item}")

        # ── DOWNLOAD TABS BELOW PREVIEW ──
        sec("⬇️ Download — Select Template")
        st.caption("Click a tab to see the template style, then download PDF or Word.")

        tabs = st.tabs([f"{_TPL_SHORT[t]}" for t in _TPL_IDS])
        for tid, tab in zip(_TPL_IDS, tabs):
            with tab:
                # Colour swatch strip
                st.markdown(
                    f'<div style="height:14px;border-radius:7px;margin:6px 0 10px;'
                    f'background:{_SWATCH[tid]}"></div>',
                    unsafe_allow_html=True
                )
                st.caption(TEMPLATE_NAMES[tid])
                safe_name = opt["name"].replace(" ","_").replace("/","_")
                dl_pair(
                    pdfs[tid], docxs[tid],
                    f"{safe_name}_{tid}_{variant}",
                    ksuffix=tid
                )


# ════════════════════════════════════════════════════════════════════════
# JD MATCH
# ════════════════════════════════════════════════════════════════════════
elif page == "🎯  JD Match":
    st.markdown("## 🎯 JD Match")
    st.caption("Paste resume + JD → match % + skill gap + tailored package in all 5 templates.")

    ca,cb = st.columns(2)
    with ca:
        st.subheader("A · Resume")
        resume = resume_uploader("jm")
        name_jm = name_field("jm_name")
    with cb:
        st.subheader("B · Job Description")
        jd_text = st.text_area("Paste full JD", height=320, key="jm_jd",
                               placeholder="Paste the complete job description…")

    ready = len(resume.strip())>=80 and len(jd_text.strip())>=50
    if st.button("🎯 Match + Build Package", type="primary", disabled=not ready, key="btn_jm"):
        with st.spinner("Matching and building package…"):
            p = engine.parse_resume(resume)
            if name_jm: p["name"] = name_jm
            jd    = engine.analyze_jd(jd_text)
            rep   = engine.match_jd(resume, p, jd)
            opt   = engine.build_optimized_resume(p, jd, "ats")
            cover = engine.generate_cover_letter(p, jd, "indian", "professional")
            ss.parsed = p
            pdfs,docxs = {},{}
            for tid in _TPL_IDS:
                pdfs[tid]  = build_pdf(opt, tid)
                docxs[tid] = build_docx(opt, tid)
            ss.update({
                "jm_rep":rep,"jm_opt":opt,"jm_cover":cover,
                "jm_pdfs":pdfs,"jm_docxs":docxs,
                "jm_cl_pdf":  cover_letter_pdf(cover, ss.tpl_id),
                "jm_cl_docx": cover_letter_docx(cover),
            })
        st.success("✅ Package ready.")

    if ss.get("jm_rep"):
        rep = ss["jm_rep"]
        pct = rep["match_pct"]
        col = "#22C55E" if pct>=75 else "#F59E0B" if pct>=50 else "#EF4444"
        sec("Match Score")
        mc1,mc2 = st.columns([1,3])
        with mc1: score_ring("Match", pct, 120)
        with mc2:
            tot = max(1, len(rep["matched_skills"])+len(rep["missing_skills"]))
            stat_bar("Skills match",   int(100*len(rep["matched_skills"])/tot), "#22C55E")
            stat_bar("Skills missing", int(100*len(rep["missing_skills"])/tot),  "#EF4444")

        ml,mr = st.columns(2)
        with ml:
            sec("✅ Matching")
            st.markdown(" ".join(f'<span class="badge badge-g">{s}</span>' for s in rep["matched_skills"]) or "—", unsafe_allow_html=True)
        with mr:
            sec("⚠️ Missing")
            ms = rep["missing_skills"]+rep.get("missing_keywords",[])[:4]
            st.markdown(" ".join(f'<span class="badge badge-a">{s}</span>' for s in ms) or "Nothing major 🎉", unsafe_allow_html=True)

        for s in rep.get("suggestions",[]):
            st.write(f"• **{s['action']}** — {s['why']}")

        sec("⬇️ Tailored Resume — All 5 Templates")
        tabs = st.tabs([_TPL_SHORT[t] for t in _TPL_IDS])
        for tid, tab in zip(_TPL_IDS, tabs):
            with tab:
                st.markdown(f'<div style="height:10px;border-radius:5px;background:{_SWATCH[tid]};margin-bottom:8px"></div>', unsafe_allow_html=True)
                dl_pair(ss["jm_pdfs"][tid], ss["jm_docxs"][tid], f"tailored_{tid}", ksuffix="jm_"+tid)

        sec("✉️ Cover Letter")
        edited = st.text_area("Edit before sending:", value=ss["jm_cover"], height=240, key="jm_cl_ed")
        if edited != ss["jm_cover"]:
            ss["jm_cl_pdf"]  = cover_letter_pdf(edited, ss.tpl_id)
            ss["jm_cl_docx"] = cover_letter_docx(edited)
        sec("⬇️ Cover Letter Download")
        dl_pair(ss["jm_cl_pdf"], ss["jm_cl_docx"], "cover_letter", ksuffix="jm")


# ════════════════════════════════════════════════════════════════════════
# COVER LETTER
# ════════════════════════════════════════════════════════════════════════
elif page == "✉️   Cover Letter":
    st.markdown("## ✉️ Cover Letter")
    st.caption("Personalised letter grounded in your real experience. Edit before sending.")

    text    = resume_uploader("cl")
    name_cl = name_field("cl_name")
    jd_text = st.text_area("Job description (optional)", height=110, key="cl_jd")

    cc1,cc2 = st.columns(2)
    style = cc1.selectbox("Style", ["indian","international","executive","remote"],
        format_func=lambda s: {"indian":"🇮🇳 Indian (formal)","international":"🌍 International",
                               "executive":"👔 Executive","remote":"💻 Remote"}[s])
    tone  = cc2.selectbox("Tone", ["professional","corporate","startup","leadership","technical"],
        format_func=str.title)
    tpl_cl = st.selectbox("PDF colour scheme", _TPL_IDS,
                          format_func=lambda k: _TPL_SHORT[k])

    ready = len(text.strip())>=80
    if st.button("✍️ Generate Cover Letter", type="primary", disabled=not ready, key="btn_cl"):
        with st.spinner("Writing…"):
            p = engine.parse_resume(text)
            if name_cl: p["name"] = name_cl
            jd = engine.analyze_jd(jd_text) if len(jd_text.strip())>30 else None
            letter = engine.generate_cover_letter(p, jd, style, tone)
            ss["cl_letter"] = letter
            ss["cl_pdf"]    = cover_letter_pdf(letter, tpl_cl)
            ss["cl_docx"]   = cover_letter_docx(letter)
            ss.parsed = p
        st.success("✅ Ready.")

    if ss.get("cl_letter"):
        sec("⬇️ Download")
        dl_pair(ss["cl_pdf"], ss["cl_docx"], "cover_letter", ksuffix="cl")
        edited = st.text_area("Your letter (edit freely):", value=ss["cl_letter"],
                              height=320, key="cl_ed")
        if edited != ss["cl_letter"]:
            ss["cl_pdf"]  = cover_letter_pdf(edited, tpl_cl)
            ss["cl_docx"] = cover_letter_docx(edited)
            dl_pair(ss["cl_pdf"], ss["cl_docx"], "cover_letter_v2", ksuffix="cl2")
        st.markdown('<div class="ibox">💡 Address the hiring manager by name where possible. Aim for under 350 words.</div>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════
# JOBS
# ════════════════════════════════════════════════════════════════════════
elif page == "💼  Jobs (25+)":
    st.markdown("## 💼 Job Listings")
    st.caption("25+ curated jobs. Every card has direct **LinkedIn · Naukri · Indeed** apply links — not search results.")

    fc1,fc2 = st.columns([3,1])
    q      = fc1.text_input("🔍 Search", placeholder="title, skill, company…")
    region = fc2.selectbox("Region", ["all","ncr","remote"],
        format_func=lambda r: {"all":"All India + Remote","ncr":"Delhi NCR","remote":"Remote"}[r])

    skills = (ss.parsed or {}).get("skills",[])
    if skills:
        st.caption(f"🎯 Sorting by match with your skills: {', '.join(cap_list(skills[:6]))}")

    listings, src = jobs_lib.get_jobs(skills=skills, q=q, region=region)
    st.caption(f"**{len(listings)} jobs** · {src}")

    if not listings:
        st.info("No jobs match your filter.")

    for j in listings:
        pct = j.get("match")
        pc  = (f"<b style='color:{'#22C55E' if pct and pct>=75 else '#F59E0B' if pct and pct>=50 else '#9CA3AF'}'>"
               f"{pct}%</b>") if pct else ""
        skb  = "".join(f'<span class="badge">{s}</span>' for s in j.get("skills",[])[:6])
        meta = " &nbsp;·&nbsp; ".join(x for x in [
            f"💰 {j['salary']}"    if j.get("salary")     else "",
            f"⏱ {j['experience']}" if j.get("experience") else "",
            f"📅 {j.get('posted','—')}",
        ] if x)
        st.markdown(f"""
        <div class="jcard">
          <div style="display:flex;justify-content:space-between;gap:8px">
            <div>
              <div style="font-size:1rem;font-weight:700;color:#1E293B">{j['title']}</div>
              <div style="font-size:.87rem;color:#6B7280;margin-top:2px">
                <b>{j['company']}</b> &nbsp;·&nbsp; 📍 {j['location']}
              </div>
            </div>
            <div style="text-align:right;min-width:52px">{pc}
              {'<div style="font-size:.65rem;color:#9CA3AF">match</div>' if pct else ''}
            </div>
          </div>
          <div style="margin-top:8px">{skb}</div>
          <div style="margin-top:5px;font-size:.81rem;color:#6B7280">{meta}</div>
          <div style="margin-top:10px">
            <a href="{j.get('url','#')}"        target="_blank" class="apply-btn li-btn">🔵 Apply on LinkedIn ↗</a>
            <a href="{j.get('naukri_url','#')}" target="_blank" class="apply-btn nk-btn">🟠 Apply on Naukri ↗</a>
            <a href="{j.get('indeed_url','#')}" target="_blank" class="apply-btn id-btn">🔷 Apply on Indeed ↗</a>
          </div>
        </div>""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════
# INTERVIEW COACH
# ════════════════════════════════════════════════════════════════════════
elif page == "🎤  Interview Coach":
    st.markdown("## 🎤 Interview Coach")
    st.write("Role-calibrated questions with STAR frameworks. Add a JD for skill-specific questions.")

    role    = st.text_input("Target role", placeholder="e.g. Senior Data Analyst, Scrum Master")
    jd_text = st.text_area("Job description (optional)", height=110, key="ic_jd")

    if st.button("📋 Generate Questions", type="primary", disabled=len(role.strip())<3, key="btn_ic"):
        jd = engine.analyze_jd(jd_text) if len(jd_text.strip())>30 else None
        ss["iq"] = engine.interview_prep(role, jd)

    if ss.get("iq"):
        badges = {"hr":"🟦 HR","technical":"🟩 Technical","behavioral":"🟨 Behavioural"}
        st.caption(f"**{len(ss['iq'])} questions** for **{role}**")
        for i,q in enumerate(ss["iq"]):
            with st.expander(f"{badges.get(q['type'],'❓')}  Q{i+1}: {q['q']}"):
                st.markdown(f"**How to answer:** {q['framework']}")
                st.markdown("""
**STAR format:**
- **S**ituation — 1–2 sentences to set the scene
- **T**ask — your specific responsibility
- **A**ction — what *you* personally did
- **R**esult — measurable outcome (%, ₹, time saved)
""")
