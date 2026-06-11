"""Core analysis engine — 100% offline, no API keys needed."""
import re
from collections import Counter

SKILLS = {
    "python","java","javascript","typescript","c++","c#","go","rust","kotlin","swift",
    "php","ruby","scala","r","matlab","sql","html","css","bash","perl","dart","flutter",
    "react","next.js","angular","vue","node.js","django","flask","fastapi","spring",
    "spring boot",".net","express","laravel","rails","tensorflow","pytorch","scikit-learn",
    "pandas","numpy","keras","spark","hadoop","hive","airflow","dbt","snowflake",
    "aws","azure","gcp","docker","kubernetes","terraform","jenkins","git","github",
    "gitlab","ci/cd","linux","ansible","redis","kafka","rabbitmq","nginx","elasticsearch",
    "mysql","postgresql","mongodb","oracle","sqlite","firebase","supabase","dynamodb",
    "tableau","power bi","excel","looker","qlik","google analytics","mixpanel",
    "machine learning","deep learning","nlp","computer vision","statistics","data analysis",
    "figma","sketch","adobe xd","photoshop","illustrator","indesign","canva",
    "ui design","ux design","user research","wireframing","prototyping","design systems",
    "product management","jira","confluence","agile","scrum","kanban","notion",
    "seo","sem","google ads","facebook ads","email marketing","content marketing",
    "crm","salesforce","hubspot","lead generation","social media marketing","copywriting",
    "financial modeling","accounting","tally","sap","quickbooks","budgeting","gst",
    "supply chain","procurement","operations management","six sigma","lean",
    "communication","leadership","team management","project management","negotiation",
    "rest api","graphql","microservices","testing","selenium","jest","cypress",
    "blockchain","cybersecurity","networking","cloud computing","devops","mlops",
}

ACTION_VERBS = [
    "led","built","designed","launched","reduced","increased","delivered","managed",
    "migrated","automated","optimized","shipped","architected","mentored","created",
    "developed","implemented","improved","achieved","drove","established","negotiated",
    "streamlined","spearheaded","coordinated","executed","analyzed","trained","deployed",
    "engineered","scaled","secured","generated","saved","grew","transformed","collaborated",
]

WEAK_PHRASES = [
    "responsible for","worked on","helped with","involved in","assisted",
    "duties included","tasked with","participated in","was part of",
]

SECTION_HEADS = {
    "experience": r"(work\s+)?experience|employment|professional\s+background|work\s+history",
    "education":  r"education|academic|qualification",
    "skills":     r"skills|technologies|technical\s+skills|core\s+competencies|expertise",
    "projects":   r"projects|personal\s+projects|key\s+projects",
    "certifications": r"certifications?|licenses?|credentials?",
    "achievements":   r"achievements|awards|honors|accomplishments",
    "summary":    r"summary|objective|profile|about\s+me|career\s+objective",
}


def parse_resume(text: str) -> dict:
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    email = m.group(0) if (m := re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text)) else None
    phone = m.group(0).strip() if (m := re.search(r"(\+?\d[\d\s().-]{8,}\d)", text)) else None
    linkedin = m.group(0) if (m := re.search(r"linkedin\.com/in/[\w-]+", text, re.I)) else None
    github   = m.group(0) if (m := re.search(r"github\.com/[\w-]+", text, re.I)) else None

    name = None
    # Try first 8 lines for a name-like string
    for l in lines[:8]:
        l = l.strip()
        if not l: continue
        # Skip lines with email, phone, digits, URLs, or section headings
        if re.search(r"[@\d/\\|]", l): continue
        if any(re.search(p, l.lower().strip(":")) for p in SECTION_HEADS.values()): continue
        if len(l.split()) < 1 or len(l.split()) > 6: continue
        if len(l) < 3: continue
        # Must look like a name (mostly letters + spaces/hyphens)
        if re.fullmatch(r"[A-Za-z][A-Za-z .\-\']{1,40}", l):
            name = l.title() if l.isupper() else l
            break
    # Fallback: derive from email prefix with camelCase splitting
    if not name and email:
        prefix = email.split("@")[0]
        prefix = re.sub(r"[0-9._\-]+", " ", prefix).strip()
        # Split camelCase: "puneettgupta" → try common splits
        # heuristic: find 2-4 letter sequences that look like first/last
        camel = re.sub(r"([a-z])([A-Z])", r"\1 \2", prefix)
        words = camel.split()
        if len(words) == 1 and len(words[0]) > 6:
            # Try to split: first 4-6 chars as first name
            w = words[0]
            # common patterns: first 4-7 letters = first name
            for split_at in range(4, min(8, len(w)-2)):
                if w[split_at:split_at+1].lower() in "aeiou":
                    words = [w[:split_at], w[split_at:]]
                    break
            else:
                words = [w[:5], w[5:]] if len(w) > 8 else [w]
        words = [w.capitalize() for w in words if len(w) > 1]
        if words: name = " ".join(words[:2])

    sections, current = {}, "header"
    for l in lines:
        matched = next((k for k, p in SECTION_HEADS.items()
                        if re.fullmatch(p, l.lower().strip(": ").strip())), None)
        if matched:
            current = matched
        else:
            sections.setdefault(current, []).append(l)

    lower = text.lower()
    found_skills = []
    for s in SKILLS:
        if re.search(r"(?<![a-z+#])" + re.escape(s) + r"(?![a-z+#])", lower):
            found_skills.append(s)
    found_skills = sorted(set(found_skills), key=lambda s: lower.find(s))

    bullets = []
    for l in sections.get("experience", []):
        clean = l.lstrip("•-*– ").strip()
        if len(clean.split()) >= 5 and not re.search(r"^(19|20)\d{2}", clean):
            bullets.append(clean)

    import datetime
    current_year = datetime.datetime.now().year
    has_present = bool(re.search(r"\b(present|current|now)\b", text, re.I))
    exp_section = " ".join(sections.get("experience", []))
    exp_years_list = sorted({int(y) for y in re.findall(r"\b((?:19|20)\d{2})\b", exp_section)})
    if has_present and exp_years_list:
        exp_years = current_year - exp_years_list[0]
    elif len(exp_years_list) >= 2:
        exp_years = exp_years_list[-1] - exp_years_list[0]
    else:
        exp_years = None

    # Parse experience entries
    exp_entries = []
    current_exp = None
    for l in sections.get("experience", []):
        clean = l.lstrip("•-*– ").strip()
        if clean and not l.startswith(("•","-","*","–")) and len(clean.split()) <= 10:
            if re.search(r"(19|20)\d{2}|present|current", clean, re.I):
                if current_exp:
                    exp_entries.append(current_exp)
                current_exp = {"header": clean, "bullets": []}
        elif clean and current_exp and len(clean.split()) >= 4:
            current_exp["bullets"].append(clean)
    if current_exp:
        exp_entries.append(current_exp)

    return {
        "name": name, "email": email, "phone": phone,
        "linkedin": linkedin, "github": github,
        "summary": " ".join(sections.get("summary", []))[:400] or None,
        "skills": found_skills,
        "experience_bullets": bullets,
        "experience_entries": exp_entries,
        "education": sections.get("education", []),
        "certifications": sections.get("certifications", []),
        "achievements": sections.get("achievements", []),
        "projects": sections.get("projects", []),
        "approx_experience_years": exp_years,
        "_sections": sections,
    }


def analyze_resume(text: str, parsed: dict) -> dict:
    lower = text.lower()
    words = len(text.split())
    present_sections = [k for k, p in SECTION_HEADS.items() if re.search(p, lower)]

    fmt_checks = [
        ("Standard headings (exp, edu, skills)", sum(k in present_sections for k in ["experience","education","skills"]) >= 2),
        ("Email address present",  parsed["email"] is not None),
        ("Phone number present",   parsed["phone"] is not None),
        ("Length 350–1200 words",  350 <= words <= 1200),
        ("No table characters",    not re.search(r"[|│┃]", text)),
        ("Dates in experience",    bool(re.search(r"\b((?:19|20)\d{2})\b", text))),
        ("LinkedIn URL present",   parsed["linkedin"] is not None),
    ]
    formatting_score = round(100 * sum(ok for _, ok in fmt_checks) / len(fmt_checks))

    bullets = parsed["experience_bullets"]
    weak, strong = [], 0
    for b in bullets:
        bl = b.lower()
        has_verb   = any(re.match(r"\b" + v, bl) or f" {v} " in bl[:50] for v in ACTION_VERBS)
        has_number = bool(re.search(r"\d", b))
        weak_p     = next((p for p in WEAK_PHRASES if p in bl), None)
        if weak_p or not has_verb:
            verb = "Led" if "team" in bl else "Delivered" if "project" in bl else "Drove"
            core = bl.lstrip("responsible for worked on helped with ").strip()
            weak.append({
                "original": b[:100],
                "issue": f'Passive phrase: "{weak_p}"' if weak_p else "Missing action verb",
                "suggestion": f"{verb} [scope/team size] — add what YOU did and a measurable result (%, ₹, time saved).",
            })
        else:
            strong += 1
    readability_score = round(100 * strong / len(bullets)) if bullets else 50
    keyword_score = min(100, len(parsed["skills"]) * 6)
    ats_score = round(0.35 * formatting_score + 0.35 * keyword_score + 0.30 * readability_score)

    suggestions = []
    if not parsed["summary"]:
        suggestions.append({"area":"Summary","impact":"high","recommendation":"Add a 2–3 line summary: job title + years of experience + top 3 skills + key achievement."})
    if len(parsed["skills"]) < 8:
        suggestions.append({"area":"Skills","impact":"high","recommendation":"Add a Skills section with 10–15 specific tools/technologies. ATS systems match on exact terms."})
    if weak:
        suggestions.append({"area":"Bullet points","impact":"high","recommendation":f"{len(weak)} bullet(s) are passive. Rewrite: Action verb + what you did + measurable result."})
    if not parsed["linkedin"]:
        suggestions.append({"area":"Contact","impact":"medium","recommendation":"Add your LinkedIn URL to the header."})
    if words < 350:
        suggestions.append({"area":"Length","impact":"medium","recommendation":"Too short — expand each role with 3–5 achievement bullets."})
    if words > 1200:
        suggestions.append({"area":"Length","impact":"low","recommendation":"Too long — focus on the last 10 years."})
    if not parsed["certifications"]:
        suggestions.append({"area":"Certifications","impact":"low","recommendation":"Add relevant certifications (AWS, Google, PMP, etc.) if you have any."})

    return {
        "ats_score": ats_score,
        "formatting_score": formatting_score,
        "keyword_score": keyword_score,
        "readability_score": readability_score,
        "fmt_checks": fmt_checks,
        "weak_bullets": weak[:8],
        "suggestions": suggestions,
        "detected_skills": parsed["skills"],
    }


def analyze_jd(jd: str) -> dict:
    lower = jd.lower()
    jd_skills = [s for s in SKILLS if re.search(r"(?<![a-z+#])" + re.escape(s) + r"(?![a-z+#])", lower)]
    tokens = re.findall(r"[a-z][a-z+#./-]{2,}", lower)
    stopwords = set("and or the a an to of in on at by with from as is are was were be been have has had do does did will would can could should may might must this that these those you your we our they their it its not no yes all any each every more most other some such only own same so than too very just about above after again against because before below between during into through over under out up down off once here there when where why how what which who whom while job role candidate work team company experience years skills strong good ability responsibilities requirements preferred required must plus etc looking seeking join apply position working using".split())
    keywords = [w for w, c in Counter(t for t in tokens if t not in stopwords and t not in set(SKILLS)).most_common(20) if c >= 2]
    title_line = next((l.strip() for l in jd.splitlines() if l.strip()), "")[:80]
    exp = re.search(r"(\d+)\s*(?:-|to|–)?\s*(\d+)?\+?\s*(?:years?|yrs?)", lower)
    return {
        "title": title_line,
        "skills": sorted(set(jd_skills)),
        "keywords": keywords[:12],
        "exp_min": int(exp.group(1)) if exp else None,
        "exp_max": int(exp.group(2)) if exp and exp.group(2) else None,
    }


def match_jd(resume_text: str, parsed: dict, jd: dict) -> dict:
    rl = resume_text.lower()
    resume_skills_lower = [s.lower() for s in parsed["skills"]]
    matched  = [s for s in jd["skills"] if s in resume_skills_lower or s in rl]
    missing  = [s for s in jd["skills"] if s not in matched]
    kw_hit   = [k for k in jd["keywords"] if k in rl]
    kw_miss  = [k for k in jd["keywords"] if k not in kw_hit]
    skill_pct = 100 * len(matched) / len(jd["skills"]) if jd["skills"] else 65
    kw_pct    = 100 * len(kw_hit)  / len(jd["keywords"]) if jd["keywords"] else 65
    exp_pct   = 70
    if jd["exp_min"] and parsed["approx_experience_years"]:
        exp_pct = min(100, 100 * parsed["approx_experience_years"] / jd["exp_min"])
    match_pct = round(0.50 * skill_pct + 0.30 * kw_pct + 0.20 * exp_pct)
    suggestions = []
    for s in missing[:5]:
        suggestions.append({"action": f'Add "{s}" if you genuinely have it', "why": "In JD but absent from your resume — ATS matches exact terms. Never add skills you don't have."})
    if kw_miss:
        suggestions.append({"action": f"Mirror JD vocabulary: {', '.join(kw_miss[:5])}", "why": "Using the JD's own words (where truthful) improves ATS keyword matching."})
    if jd["exp_min"] and parsed["approx_experience_years"] and parsed["approx_experience_years"] < jd["exp_min"]:
        suggestions.append({"action": "Address experience gap in cover letter", "why": f"JD needs {jd['exp_min']}+ yrs; your dates show ~{parsed['approx_experience_years']}. Emphasise depth and impact."})
    return {"match_pct": match_pct, "matched_skills": matched, "missing_skills": missing, "missing_keywords": kw_miss, "suggestions": suggestions}


def build_optimized_resume(parsed: dict, jd: dict | None, variant: str) -> dict:
    """Return an optimized structured resume dict ready for PDF/DOCX generation."""
    bullets = parsed.get("experience_bullets", [])
    # Promote strong bullets to top
    strong  = [b for b in bullets if re.search(r"\d", b) and any(b.lower().startswith(v) for v in ACTION_VERBS)]
    rest    = [b for b in bullets if b not in strong]
    reordered = (strong + rest)[:20]

    skills = list(parsed.get("skills", []))
    if jd:
        for s in jd.get("skills", []):
            if s not in skills:
                skills.append(s + " *")   # mark as "add if truthful"

    summary = parsed.get("summary") or ""
    if not summary:
        name    = parsed.get("name","Candidate")
        exp_y   = parsed.get("approx_experience_years")
        top3    = ", ".join(skills[:3]) if skills else "key skills"
        exp_txt = f"{exp_y}+ years" if exp_y else "extensive experience"
        summary = f"Results-driven professional with {exp_txt} in {top3}. Proven track record of delivering measurable outcomes across complex projects."

    # Variant-specific tweaks
    if variant == "fresher":
        summary = "Motivated fresh graduate with strong foundation in " + (", ".join(skills[:4]) or "relevant technologies") + ". Eager to contribute to a dynamic team."
    elif variant == "executive":
        summary = "Senior leader with " + (f"{parsed.get('approx_experience_years', 10)}+ years" ) + " driving organizational transformation through " + (", ".join(skills[:3]) or "strategic initiatives") + "."

    # Clean name — never None, never "Your Name" if we have email
    raw_name = parsed.get("name")
    if not raw_name and parsed.get("email"):
        prefix = parsed["email"].split("@")[0]
        prefix = re.sub(r"[0-9._\-]+", " ", prefix).strip()
        raw_name = " ".join(w.capitalize() for w in prefix.split() if len(w)>1)
    candidate_name = raw_name or "Your Name"

    return {
        "name":           candidate_name,
        "email":          parsed.get("email",""),
        "phone":          parsed.get("phone",""),
        "linkedin":       parsed.get("linkedin",""),
        "github":         parsed.get("github",""),
        "summary":        summary,
        "skills":         [s for s in skills if not s.endswith(" *")][:20],
        "suggested_skills_to_add": [s.rstrip(" *") for s in skills if s.endswith(" *")][:8],
        "experience_entries": parsed.get("experience_entries", []),
        "experience_bullets": reordered,
        "education":      parsed.get("education", []),
        "certifications": parsed.get("certifications", []),
        "achievements":   parsed.get("achievements", []),
        "projects":       parsed.get("projects", []),
        "variant":        variant,
    }


OPENINGS = {
    "professional": "I am writing to apply for the {title} position. With {exp} of demonstrated experience in {skills}, I am confident in my ability to add immediate value.",
    "corporate":    "Please consider my application for the {title} role. My background in {skills} aligns closely with the requirements, and I am eager to bring this expertise to your organisation.",
    "startup":      "The {title} role caught my attention immediately — I thrive in environments where ownership and speed matter. With {exp} building with {skills}, I move fast without breaking things.",
    "leadership":   "I am applying for the {title} position. Over {exp}, I have built and led high-performing teams, delivering results through {skills} in fast-paced, high-stakes environments.",
    "technical":    "I am applying for the {title} role. My core technical stack — {skills} — maps directly to your requirements, and my work history demonstrates depth, not just familiarity.",
}
CLOSINGS = {
    "indian":        "I am available to join within the standard notice period and would welcome the opportunity to discuss my candidature at your convenience.\n\nThanking you,",
    "international": "I would welcome the opportunity to discuss how my experience aligns with your team's goals. Thank you for your time and consideration.\n\nBest regards,",
    "executive":     "I welcome the opportunity to discuss how I can contribute to your organisation's strategic objectives.\n\nSincerely,",
    "remote":        "I have experience working effectively in distributed, async-first environments and am comfortable with documentation-first practices and flexible timezone overlap.\n\nBest regards,",
}

def generate_cover_letter(parsed: dict, jd: dict | None, style: str, tone: str) -> str:
    name   = parsed.get("name") or "Your Name"
    skills = parsed.get("skills", [])
    s_txt  = ", ".join(skills[:4]) if len(skills) >= 2 else (skills[0] if skills else "my field")
    exp    = f"{parsed['approx_experience_years']}+ years" if parsed.get("approx_experience_years") else "several years"
    title  = (jd or {}).get("title") or "the advertised"
    opening = OPENINGS[tone].format(title=title, exp=exp, skills=s_txt)
    proof_b = next((b for b in parsed.get("experience_bullets",[]) if re.search(r"\d",b)), None)
    proof   = f"For example, I {proof_b[0].lower()+proof_b[1:].rstrip('.')}. " if proof_b else ""
    jd_overlap = ""
    if jd:
        overlap = [s for s in jd.get("skills",[]) if s in [x.lower() for x in skills]][:3]
        if overlap:
            jd_overlap = f"Your posting highlights {', '.join(overlap)} — areas where I have hands-on, delivery-level experience. "
    middle = (jd_overlap + proof +
              "I bring not just the listed skills but the judgement to apply them effectively: "
              "prioritising what moves outcomes, communicating clearly across teams, and seeing work through to completion.")
    closing = CLOSINGS[style]
    return f"Dear Hiring Manager,\n\n{opening}\n\n{middle}\n\n{closing}\n{name}"


INTERVIEW_BANKS = {
    "engineering": [
        ("technical","Walk me through the architecture of a system you designed from scratch.","Name the constraints, the trade-offs you made, and what you'd change today."),
        ("technical","Describe a production incident you owned end-to-end.","Explain the root cause, your fix, and the preventive measure you added."),
        ("technical","How do you decide between optimising existing code and a full rewrite?","Show you consider risk, team capacity, and business impact — not just technical elegance."),
        ("behavioral","Tell me about a time you disagreed with a technical decision that was already made.","Describe how you raised it professionally and what happened."),
        ("technical","How do you approach code reviews?","What do you look for beyond syntax — security, readability, test coverage?"),
    ],
    "data": [
        ("technical","Walk me through an analysis that changed a real business decision.","Explain the question, your approach, the insight, and the outcome."),
        ("technical","How do you handle missing or inconsistent data in a real dataset?","Give a specific example — what was missing, how you identified it, and what you did."),
        ("technical","Write a SQL query to find the top 5 customers by revenue in the last 30 days.","Think out loud — mention edge cases like NULLs and ties."),
        ("behavioral","Tell me about a time your analysis was challenged by a stakeholder.","How did you defend your methodology or revise your approach?"),
        ("technical","What metrics would you design to measure product health for our app?","Show you think about leading vs lagging indicators."),
    ],
    "design": [
        ("technical","Walk me through your design process for a recent project, decision by decision.","Focus on how research shaped the direction, not just the final visual."),
        ("behavioral","Tell me about a design that user testing forced you to completely change.","What was wrong with the original, and what did you learn?"),
        ("technical","How do you handle disagreement with a PM or engineer over a design?","Give a real example — not a hypothetical."),
        ("technical","How do you measure whether a design actually worked?","What metrics did you track and what would you do differently now?"),
    ],
    "marketing": [
        ("technical","Walk me through a campaign you ran: goal, channels, budget, and result.","Be specific about the numbers."),
        ("technical","How do you decide which channel deserves more budget?","Show you use data, not just intuition."),
        ("behavioral","Tell me about a campaign that failed. What did you change after?","Own the failure; demonstrate learning."),
        ("technical","How would you grow our top-of-funnel with zero additional budget?","Show creativity + analytical thinking."),
    ],
    "general": [
        ("behavioral","Walk me through your resume — what's the thread connecting your roles?","Tell a coherent career story, not just a list."),
        ("behavioral","Describe the achievement you're most proud of, with numbers.","Impact + ownership + what you'd do differently."),
        ("behavioral","Tell me about a conflict with a colleague and how you resolved it.","Show emotional intelligence and outcome focus."),
        ("hr","Tell me about yourself.","2 minutes max: current/recent role → top achievement → why this role."),
    ],
}
HR_QS = [
    ("hr","Why are you leaving your current role?","Be honest and forward-looking. Never speak negatively about your employer."),
    ("hr","What are your salary expectations?","Give a range based on research. It's fine to say you're open to discussion."),
    ("hr","Where do you see yourself in 5 years?","Align with the company's growth trajectory. Show ambition + realism."),
]

def interview_prep(role: str, jd: dict | None) -> list:
    r = role.lower()
    bank = ("engineering" if any(k in r for k in ["engineer","developer","sde","backend","frontend","fullstack","devops"])
            else "data"    if any(k in r for k in ["data","analyst","analytics","scientist","ml","ai"])
            else "design"  if any(k in r for k in ["design","ux","ui"])
            else "marketing" if any(k in r for k in ["marketing","growth","seo","brand"])
            else "general")
    out = [{"type":t,"q":q,"framework":f} for t,q,f in INTERVIEW_BANKS[bank]]
    out += [{"type":t,"q":q,"framework":f} for t,q,f in HR_QS]
    if jd and jd.get("skills"):
        for s in jd["skills"][:4]:
            out.append({"type":"technical",
                "q":f"The JD emphasises {s}. Describe your most substantial hands-on work with it.",
                "framework":"Name the project, your exact role, the scale, and one thing that went wrong and how you fixed it."})
    out.append({"type":"behavioral","q":"Tell me about a time you missed a deadline or failed to meet a target.",
                "framework":"Own it plainly, name the cause without blaming others, lead with what you changed afterward."})
    return out
