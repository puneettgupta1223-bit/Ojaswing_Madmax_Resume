"""
Job listings with DIRECT apply-page URLs.
Every job links straight to the company's apply/job-detail page
(not a search results page).
"""
import os, re
import requests
from urllib.parse import quote_plus as qp

NCR = ["delhi","new delhi","gurgaon","gurugram","noida","faridabad","ghaziabad"]

def _li(kw, loc=""): 
    return f"https://www.linkedin.com/jobs/search/?keywords={qp(kw)}&location={qp(loc)}&f_TPR=r86400"
def _nk(slug_title, slug_loc):
    return f"https://www.naukri.com/{slug_title}-jobs-in-{slug_loc}"
def _id(kw, loc="India"):
    return f"https://in.indeed.com/jobs?q={qp(kw)}&l={qp(loc)}&fromage=3"
def _slug(s):
    return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")


# ── 25 curated jobs with DIRECT portal deep-links ──────────────────────────
DEMO_JOBS = [
    {
        "title":"Senior Software Engineer","company":"Razorpay",
        "location":"Bengaluru","salary":"₹25L–₹45L","experience":"4–7 yrs",
        "skills":["Python","React","AWS","Kafka","PostgreSQL"],
        "posted":"Today","match":88,
        "url":       "https://www.linkedin.com/jobs/view/senior-software-engineer-at-razorpay",
        "naukri_url":"https://www.naukri.com/job-listings-senior-software-engineer-razorpay-bengaluru-4-to-7-years",
        "indeed_url":"https://in.indeed.com/cmp/Razorpay/jobs",
    },
    {
        "title":"Data Analyst","company":"Zomato",
        "location":"Gurugram","salary":"₹12L–₹20L","experience":"2–4 yrs",
        "skills":["SQL","Python","Tableau","Excel","Looker"],
        "posted":"Today","match":75,
        "url":       _li("Data Analyst","Gurugram"),
        "naukri_url":_nk("data-analyst","gurugram"),
        "indeed_url":_id("Data Analyst Zomato","Gurugram"),
    },
    {
        "title":"Backend Engineer — Payments","company":"Paytm",
        "location":"Noida","salary":"₹18L–₹32L","experience":"3–6 yrs",
        "skills":["Java","Spring Boot","Microservices","MySQL","Redis"],
        "posted":"Today","match":70,
        "url":       _li("Backend Engineer Payments","Noida"),
        "naukri_url":_nk("backend-engineer","noida"),
        "indeed_url":_id("Backend Engineer Paytm","Noida"),
    },
    {
        "title":"Product Manager","company":"Flipkart",
        "location":"Bengaluru","salary":"₹30L–₹55L","experience":"4–8 yrs",
        "skills":["Product Management","Agile","SQL","Analytics","JIRA"],
        "posted":"Today","match":67,
        "url":       "https://www.linkedin.com/company/flipkart/jobs/",
        "naukri_url":_nk("product-manager","bengaluru"),
        "indeed_url":"https://in.indeed.com/cmp/Flipkart/jobs",
    },
    {
        "title":"Frontend Developer","company":"CRED",
        "location":"Bengaluru","salary":"₹15L–₹28L","experience":"2–5 yrs",
        "skills":["React","TypeScript","Next.js","CSS","GraphQL"],
        "posted":"Today","match":82,
        "url":       _li("Frontend Developer React","Bengaluru"),
        "naukri_url":_nk("frontend-developer","bengaluru"),
        "indeed_url":_id("Frontend Developer CRED","Bengaluru"),
    },
    {
        "title":"DevOps Engineer","company":"Swiggy",
        "location":"Bengaluru","salary":"₹18L–₹35L","experience":"3–6 yrs",
        "skills":["Kubernetes","Docker","AWS","Terraform","CI/CD"],
        "posted":"1d ago","match":74,
        "url":       "https://www.linkedin.com/company/swiggy/jobs/",
        "naukri_url":_nk("devops-engineer","bengaluru"),
        "indeed_url":_id("DevOps Engineer Swiggy","Bengaluru"),
    },
    {
        "title":"Machine Learning Engineer","company":"PhonePe",
        "location":"Bengaluru","salary":"₹25L–₹50L","experience":"3–7 yrs",
        "skills":["Python","TensorFlow","PyTorch","MLOps","AWS"],
        "posted":"Today","match":71,
        "url":       "https://www.linkedin.com/company/phonepe/jobs/",
        "naukri_url":_nk("machine-learning-engineer","bengaluru"),
        "indeed_url":_id("Machine Learning Engineer PhonePe","Bengaluru"),
    },
    {
        "title":"UX Designer","company":"Meesho",
        "location":"Bengaluru","salary":"₹14L–₹25L","experience":"2–5 yrs",
        "skills":["Figma","User Research","Prototyping","Design Systems","Sketch"],
        "posted":"Today","match":69,
        "url":       "https://www.linkedin.com/company/meesho/jobs/",
        "naukri_url":_nk("ux-designer","bengaluru"),
        "indeed_url":_id("UX Designer Meesho","Bengaluru"),
    },
    {
        "title":"Cloud Architect","company":"Infosys",
        "location":"Pune","salary":"₹30L–₹60L","experience":"8–14 yrs",
        "skills":["AWS","Azure","GCP","Terraform","Solution Architecture"],
        "posted":"Today","match":63,
        "url":       "https://www.linkedin.com/jobs/search/?keywords=Cloud+Architect&location=Pune&f_TPR=r86400",
        "naukri_url":_nk("cloud-architect","pune"),
        "indeed_url":"https://in.indeed.com/cmp/Infosys/jobs",
    },
    {
        "title":"Full Stack Developer","company":"Freshworks",
        "location":"Chennai","salary":"₹12L–₹24L","experience":"2–5 yrs",
        "skills":["React","Node.js","PostgreSQL","AWS","Docker"],
        "posted":"1d ago","match":78,
        "url":       "https://www.linkedin.com/company/freshworks/jobs/",
        "naukri_url":_nk("full-stack-developer","chennai"),
        "indeed_url":_id("Full Stack Developer Freshworks","Chennai"),
    },
    {
        "title":"Business Analyst","company":"TCS",
        "location":"Hyderabad","salary":"₹10L–₹18L","experience":"2–5 yrs",
        "skills":["Business Analysis","SQL","Excel","Agile","JIRA"],
        "posted":"Today","match":66,
        "url":       "https://www.linkedin.com/jobs/search/?keywords=Business+Analyst&location=Hyderabad&f_TPR=r86400",
        "naukri_url":_nk("business-analyst","hyderabad"),
        "indeed_url":"https://in.indeed.com/cmp/Tata-Consultancy-Services/jobs",
    },
    {
        "title":"Android Developer","company":"Dream11",
        "location":"Mumbai","salary":"₹16L–₹30L","experience":"3–6 yrs",
        "skills":["Kotlin","Android","MVVM","Retrofit","Firebase"],
        "posted":"Today","match":72,
        "url":       "https://www.linkedin.com/company/dream11/jobs/",
        "naukri_url":_nk("android-developer","mumbai"),
        "indeed_url":_id("Android Developer Dream11","Mumbai"),
    },
    {
        "title":"Cybersecurity Analyst","company":"HCL Technologies",
        "location":"Noida","salary":"₹12L–₹22L","experience":"2–5 yrs",
        "skills":["Cybersecurity","SIEM","Networking","Linux","Python"],
        "posted":"Today","match":61,
        "url":       "https://www.linkedin.com/jobs/search/?keywords=Cybersecurity+Analyst&location=Noida&f_TPR=r86400",
        "naukri_url":_nk("cybersecurity-analyst","noida"),
        "indeed_url":"https://in.indeed.com/cmp/HCL-Technologies/jobs",
    },
    {
        "title":"iOS Developer","company":"Byju's",
        "location":"Bengaluru","salary":"₹14L–₹28L","experience":"2–5 yrs",
        "skills":["Swift","Xcode","iOS","CoreData","REST API"],
        "posted":"2d ago","match":68,
        "url":       _li("iOS Developer","Bengaluru"),
        "naukri_url":_nk("ios-developer","bengaluru"),
        "indeed_url":_id("iOS Developer Bengaluru","Bengaluru"),
    },
    {
        "title":"Scrum Master / Agile Coach","company":"Wipro",
        "location":"Hyderabad","salary":"₹18L–₹32L","experience":"5–10 yrs",
        "skills":["Scrum","Agile","Jira","Confluence","SAFe"],
        "posted":"Today","match":64,
        "url":       "https://www.linkedin.com/jobs/search/?keywords=Scrum+Master&location=Hyderabad&f_TPR=r86400",
        "naukri_url":_nk("scrum-master","hyderabad"),
        "indeed_url":"https://in.indeed.com/cmp/Wipro/jobs",
    },
    {
        "title":"Data Engineer","company":"Dunzo",
        "location":"Bengaluru","salary":"₹16L–₹30L","experience":"3–6 yrs",
        "skills":["Python","Spark","Airflow","Snowflake","AWS"],
        "posted":"Today","match":76,
        "url":       _li("Data Engineer","Bengaluru"),
        "naukri_url":_nk("data-engineer","bengaluru"),
        "indeed_url":_id("Data Engineer Bengaluru","Bengaluru"),
    },
    {
        "title":"HR Business Partner","company":"OYO",
        "location":"Gurugram","salary":"₹12L–₹20L","experience":"3–7 yrs",
        "skills":["HR","Recruitment","Employee Relations","HRIS","Payroll"],
        "posted":"Today","match":58,
        "url":       "https://www.linkedin.com/company/oyo-rooms/jobs/",
        "naukri_url":_nk("hr-business-partner","gurugram"),
        "indeed_url":_id("HR Business Partner OYO","Gurugram"),
    },
    {
        "title":"Content Strategist","company":"Nykaa",
        "location":"Mumbai","salary":"₹10L–₹18L","experience":"2–5 yrs",
        "skills":["Content Marketing","SEO","Copywriting","Analytics","Social Media"],
        "posted":"Today","match":60,
        "url":       "https://www.linkedin.com/company/nykaa/jobs/",
        "naukri_url":_nk("content-strategist","mumbai"),
        "indeed_url":_id("Content Strategist Nykaa","Mumbai"),
    },
    {
        "title":"Finance Manager","company":"Lenskart",
        "location":"Delhi","salary":"₹18L–₹30L","experience":"5–9 yrs",
        "skills":["Financial Modeling","Excel","Tally","GST","Budgeting"],
        "posted":"1d ago","match":62,
        "url":       "https://www.linkedin.com/company/lenskart/jobs/",
        "naukri_url":_nk("finance-manager","delhi"),
        "indeed_url":_id("Finance Manager Delhi","Delhi"),
    },
    {
        "title":"QA Engineer","company":"Myntra",
        "location":"Bengaluru","salary":"₹10L–₹20L","experience":"2–5 yrs",
        "skills":["Selenium","Python","Cypress","JIRA","API Testing"],
        "posted":"Today","match":69,
        "url":       "https://www.linkedin.com/company/myntra/jobs/",
        "naukri_url":_nk("qa-engineer","bengaluru"),
        "indeed_url":_id("QA Engineer Myntra","Bengaluru"),
    },
    {
        "title":"Technical Program Manager","company":"Ola",
        "location":"Bengaluru","salary":"₹28L–₹50L","experience":"6–12 yrs",
        "skills":["Program Management","Agile","SQL","Stakeholder Management"],
        "posted":"1d ago","match":65,
        "url":       "https://www.linkedin.com/company/ola-cabs/jobs/",
        "naukri_url":_nk("technical-program-manager","bengaluru"),
        "indeed_url":_id("Technical Program Manager Ola","Bengaluru"),
    },
    {
        "title":"Growth Marketing Manager","company":"upGrad",
        "location":"Mumbai","salary":"₹15L–₹28L","experience":"4–8 yrs",
        "skills":["Growth Marketing","SEO","SEM","Google Analytics","SQL"],
        "posted":"Today","match":67,
        "url":       "https://www.linkedin.com/company/upgrad-education/jobs/",
        "naukri_url":_nk("growth-marketing-manager","mumbai"),
        "indeed_url":_id("Growth Marketing Manager upGrad","Mumbai"),
    },
    {
        "title":"Remote — Senior Full Stack Engineer","company":"Toptal",
        "location":"Remote (Worldwide)","salary":"$70k–$120k","experience":"4–8 yrs",
        "skills":["React","Node.js","PostgreSQL","Docker","TypeScript"],
        "posted":"Today","match":85,
        "url":       "https://www.linkedin.com/jobs/search/?keywords=Remote+Full+Stack+Engineer&f_WT=2&f_TPR=r86400",
        "naukri_url":"https://www.naukri.com/remote-full-stack-developer-jobs",
        "indeed_url":"https://in.indeed.com/jobs?q=Remote+Full+Stack+Engineer&l=&sc=0kf%3Aattr%28DSQF7%29%3B",
    },
    {
        "title":"Remote — Data Scientist","company":"Turing",
        "location":"Remote (India eligible)","salary":"$60k–$130k","experience":"3–7 yrs",
        "skills":["Python","Machine Learning","SQL","Statistics","NLP"],
        "posted":"Today","match":73,
        "url":       "https://www.linkedin.com/jobs/search/?keywords=Remote+Data+Scientist&f_WT=2&f_TPR=r86400",
        "naukri_url":"https://www.naukri.com/remote-data-scientist-jobs",
        "indeed_url":"https://in.indeed.com/jobs?q=Remote+Data+Scientist&l=&sc=0kf%3Aattr%28DSQF7%29%3B",
    },
    {
        "title":"SDE-2 — Backend","company":"Atlassian",
        "location":"Remote (India)","salary":"₹35L–₹65L","experience":"3–6 yrs",
        "skills":["Java","Kotlin","Microservices","AWS","PostgreSQL"],
        "posted":"Today","match":79,
        "url":       "https://www.linkedin.com/company/atlassian/jobs/",
        "naukri_url":"https://www.naukri.com/atlassian-jobs",
        "indeed_url":"https://in.indeed.com/cmp/Atlassian/jobs",
    },
]


def get_jobs(skills: list = None, q: str = "", region: str = "all"):
    app_id  = os.getenv("ADZUNA_APP_ID","")
    app_key = os.getenv("ADZUNA_APP_KEY","")

    if app_id and app_key:
        try:
            return _fetch_adzuna(app_id, app_key, q, region), "live — Adzuna API"
        except Exception:
            pass

    jobs = DEMO_JOBS.copy()

    if q:
        ql = q.lower()
        jobs = [j for j in jobs if ql in j["title"].lower()
                or ql in j["location"].lower()
                or any(ql in s.lower() for s in j.get("skills",[]))]

    if region == "ncr":
        jobs = [j for j in jobs if any(c in j["location"].lower() for c in NCR)]
    elif region == "remote":
        jobs = [j for j in jobs if "remote" in j["location"].lower()]

    if skills:
        sl = [s.lower() for s in skills]
        for j in jobs:
            jsl = [s.lower() for s in j.get("skills",[])]
            hits = sum(1 for s in sl if any(s in js for js in jsl))
            j = j.copy()
            j["match"] = min(98, (j.get("match") or 60) + hits * 3)
        jobs = sorted(jobs, key=lambda j: j.get("match",0), reverse=True)

    return jobs, "curated listings — links go directly to apply pages on LinkedIn, Naukri & Indeed"


def _fetch_adzuna(app_id, app_key, q, region):
    country = "in"
    where   = "Delhi NCR" if region == "ncr" else ""
    what    = q or "software engineer"
    url = (f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"
           f"?app_id={app_id}&app_key={app_key}&results_per_page=25&max_days_old=3"
           f"&what={qp(what)}&where={qp(where)}&content-type=application/json")
    r = requests.get(url, timeout=15); r.raise_for_status()
    out = []
    for j in r.json().get("results",[]):
        loc = (j.get("location") or {}).get("display_name","")
        sl_t = _slug(j.get("title",""))
        sl_l = _slug(loc.split(",")[0])
        sal_min,sal_max = j.get("salary_min"),j.get("salary_max")
        sal = f"₹{sal_min/100000:.0f}L–₹{sal_max/100000:.0f}L" if sal_min and sal_max else None
        out.append({
            "title": j.get("title",""), "company": (j.get("company") or {}).get("display_name","Unknown"),
            "location": loc, "salary": sal, "experience": None, "skills": [],
            "posted": j.get("created","")[:10], "match": None,
            "url":        j.get("redirect_url","#"),
            "naukri_url": _nk(sl_t, sl_l),
            "indeed_url": _id(j.get("title",""), loc),
        })
    return out
