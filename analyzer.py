"""Niazi CV Analyzer — core analysis engine (pure Python, no heavy deps).

Transparent, rule-based scoring: every number can be explained to the user.
Optional AI suggestions hook: if an API key is provided by the user at runtime,
the Streamlit layer may enrich suggestions; the engine itself never fakes AI output.
"""
from __future__ import annotations
import re
from collections import Counter
from dataclasses import dataclass, field, asdict

SKILL_TAXONOMY = {
    "AI / ML": ["machine learning","deep learning","nlp","computer vision","llm","rag","langgraph","langchain","pytorch","tensorflow","scikit-learn","transformers","yolo","opencv","prompt engineering","agents","mcp","fine-tuning","embeddings","vector database"],
    "Programming": ["python","javascript","typescript","java","c++","sql","php","go","rust"],
    "Web / Full-Stack": ["react","next.js","node.js","fastapi","django","flask","laravel","rest api","graphql","html","css","tailwind","bootstrap"],
    "Data": ["pandas","numpy","data analysis","etl","power bi","tableau","excel","postgresql","mysql","mongodb","redis"],
    "Cloud / DevOps": ["aws","azure","gcp","docker","kubernetes","ci/cd","github actions","linux","git"],
    "Soft Skills": ["leadership","communication","teamwork","mentoring","project management","problem solving","stakeholder"],
}
ALL_SKILLS = sorted({s for v in SKILL_TAXONOMY.values() for s in v})
ACTION_VERBS = ["built","led","designed","developed","deployed","improved","reduced","increased","automated","launched","optimized","delivered","created","implemented","managed","trained","shipped","scaled"]
STOP = set("the and for with you your our are will have has from this that who can all any per etc job work team years year experience required requirements skills ability strong good excellent".split())

@dataclass
class Report:
    match_score: float = 0.0
    skill_coverage: float = 0.0
    keyword_coverage: float = 0.0
    matched_skills: list = field(default_factory=list)
    missing_skills: list = field(default_factory=list)
    cv_skills: list = field(default_factory=list)
    ats_keywords_found: list = field(default_factory=list)
    ats_keywords_missing: list = field(default_factory=list)
    contact: dict = field(default_factory=dict)
    years_experience: float | None = None
    action_verb_count: int = 0
    quantified_bullets: int = 0
    total_bullets: int = 0
    sections_found: list = field(default_factory=list)
    suggestions: list = field(default_factory=list)
    grade: str = ""
    def to_dict(self): return asdict(self)

def _norm(t): return re.sub(r"\s+", " ", (t or "").lower())
def find_skills(text):
    t = _norm(text); found=[]
    for s in ALL_SKILLS:
        if re.search(r"(?<![a-z0-9])"+re.escape(s)+r"(?![a-z0-9])", t): found.append(s)
    return sorted(found)
def jd_keywords(jd, top=25):
    words=[w for w in re.findall(r"[a-z][a-z+#.]{2,}", _norm(jd)) if w not in STOP]
    return [w for w,_ in Counter(words).most_common(top)]
def extract_contact(text):
    email=re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text or "")
    phone=re.search(r"(\+?\d[\d\s-]{8,}\d)", text or "")
    linkedin=re.search(r"linkedin\.com/in/[\w-]+", text or "", re.I)
    github=re.search(r"github\.com/[\w-]+", text or "", re.I)
    return {"email": email.group(0) if email else None, "phone": phone.group(1).strip() if phone else None,
            "linkedin": linkedin.group(0) if linkedin else None, "github": github.group(0) if github else None}
def years_experience(text):
    m=[float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\+?\s*(?:years|yrs)", _norm(text))]
    return max(m) if m else None

def analyze(cv_text: str, jd_text: str = "") -> Report:
    r=Report(); cv=cv_text or ""; jd=jd_text or ""
    r.cv_skills=find_skills(cv); jd_skills=find_skills(jd)
    r.matched_skills=sorted(set(r.cv_skills)&set(jd_skills))
    r.missing_skills=sorted(set(jd_skills)-set(r.cv_skills))
    r.skill_coverage=round(100*len(r.matched_skills)/len(jd_skills),1) if jd_skills else 0.0
    kws=jd_keywords(jd) if jd.strip() else []
    cvn=_norm(cv)
    r.ats_keywords_found=[k for k in kws if k in cvn]
    r.ats_keywords_missing=[k for k in kws if k not in cvn]
    r.keyword_coverage=round(100*len(r.ats_keywords_found)/len(kws),1) if kws else 0.0
    r.contact=extract_contact(cv); r.years_experience=years_experience(cv)
    bullets=[l for l in cv.splitlines() if l.strip().startswith(("-","•","*"))]
    r.total_bullets=len(bullets)
    r.quantified_bullets=sum(1 for b in bullets if re.search(r"\d", b))
    r.action_verb_count=sum(1 for v in ACTION_VERBS if re.search(r"\b"+v+r"\b", cvn))
    for sec in ["summary","experience","education","skills","projects","certifications"]:
        if sec in cvn: r.sections_found.append(sec)
    # Transparent weighted score
    contact_pts=sum(1 for v in r.contact.values() if v)/4*100
    structure_pts=len(r.sections_found)/6*100
    impact_pts=min(100, r.action_verb_count*8 + (r.quantified_bullets/max(1,r.total_bullets))*50) if r.total_bullets else min(100, r.action_verb_count*8)
    if jd.strip():
        r.match_score=round(0.45*r.skill_coverage+0.25*r.keyword_coverage+0.15*structure_pts+0.15*impact_pts,1)
    else:
        r.match_score=round(0.4*structure_pts+0.35*impact_pts+0.25*contact_pts,1)
    r.grade="A" if r.match_score>=80 else "B" if r.match_score>=65 else "C" if r.match_score>=50 else "D"
    s=[]
    if r.missing_skills: s.append(f"Add evidence for missing skills if you truly have them: {', '.join(r.missing_skills[:8])}. Never claim skills you cannot demonstrate.")
    if r.ats_keywords_missing: s.append(f"Mirror job-description wording where truthful: {', '.join(r.ats_keywords_missing[:8])}.")
    if r.total_bullets and r.quantified_bullets/r.total_bullets<0.4: s.append("Quantify more bullets with numbers (%, time saved, users, revenue).")
    if r.action_verb_count<5: s.append("Start bullets with strong action verbs: built, led, deployed, automated, reduced.")
    for sec in ["summary","experience","education","skills","projects"]:
        if sec not in r.sections_found: s.append(f"Add a clear '{sec.title()}' section heading for ATS parsing.")
    if not r.contact.get("linkedin"): s.append("Add your LinkedIn URL.")
    if not r.contact.get("github"): s.append("Add your GitHub URL — proof of work beats claims.")
    if not s: s.append("Strong CV. Tailor the summary to this exact role and keep metrics current.")
    r.suggestions=s
    return r

def report_markdown(r: Report, lang="en") -> str:
    title="CV Analysis Report" if lang=="en" else "سی وی تجزیہ رپورٹ"
    lines=[f"# {title}","",f"**Match score:** {r.match_score}/100 (Grade {r.grade})",
           f"**Skill coverage:** {r.skill_coverage}%  |  **ATS keyword coverage:** {r.keyword_coverage}%",
           "", "## Matched skills", ", ".join(r.matched_skills) or "—",
           "", "## Skill gaps", ", ".join(r.missing_skills) or "—",
           "", "## ATS keywords missing", ", ".join(r.ats_keywords_missing) or "—",
           "", "## Suggestions"]+[f"- {x}" for x in r.suggestions]
    return "\n".join(lines)
