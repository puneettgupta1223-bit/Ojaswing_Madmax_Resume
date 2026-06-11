# AI Career Accelerator — v7 (Final)

100% Free · No API key · No signup · Runs entirely on your computer

────────────────────────────────────────────
HOW TO RUN (3 commands, Windows)
────────────────────────────────────────────
  cd career-pro
  pip install -r requirements.txt
  streamlit run app.py

Opens automatically at http://localhost:8501

If "streamlit not found":
  python -m streamlit run app.py
  py     -m streamlit run app.py

────────────────────────────────────────────
FEATURES
────────────────────────────────────────────
1. Resume Analyzer   — ATS score rings, keyword detection,
                       weak-bullet rewrites, formatting checklist

2. Resume Generator  — Upload → enter your name → pick template
                       → PREVIEW first → download PDF + DOCX
   5 Templates:
     Nova      — Two-column cobalt sidebar (Tech/Startup)
     Prestige  — Dark executive header + grid (Senior/Leadership)
     Clarity   — Ultra-clean pill badges (FAANG/Top Tech)
     Vivid     — Teal creative with amber accents (SaaS/Product)
     Heritage  — Formal centred, violet/green borders (Corporate/Finance)

3. JD Match          — Match %, skill gap, tailored resume + 
                       cover letter in ALL 5 templates

4. Cover Letter      — 4 styles × 5 tones · PDF + DOCX download

5. Jobs (25+)        — Direct LinkedIn · Naukri · Indeed apply
                       links on every card (not search results)

6. Interview Coach   — Role questions + STAR framework

────────────────────────────────────────────
WHAT'S FIXED IN v7
────────────────────────────────────────────
✅ "RESUME" header removed — your name appears at top
✅ Name entry field always visible so you can correct it
✅ Skills properly capitalised (Power BI, SQL, Scrum, not lowercase)
✅ Template swatches visible BEFORE generating — pick first, then generate
✅ Resume PREVIEW shown first, download tabs BELOW (not above)
✅ 5 template download tabs — PDF + DOCX per template
✅ All 25 jobs have direct LinkedIn + Naukri + Indeed apply links
✅ No old template names causing blank screens
✅ Buttons activate instantly after upload

────────────────────────────────────────────
REQUIREMENTS
────────────────────────────────────────────
Python 3.10+
pip install streamlit pypdf python-docx requests reportlab

Next time you run it: just Step 3 (cd) + Step 5 (streamlit run)
Packages only need installing once.
