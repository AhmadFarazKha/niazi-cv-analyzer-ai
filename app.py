"""Niazi CV Analyzer AI — finest-grade upgrade.
Fixes the old Streamlit Cloud ModuleNotFoundError: PyMuPDF (fitz) is OPTIONAL.
PDF extraction falls back fitz -> pypdf -> clear user message. Never crashes on import.
"""
import io, json
import streamlit as st
from analyzer import analyze, report_markdown

st.set_page_config(page_title="Niazi CV Analyzer AI", page_icon="🧠", layout="wide")
st.markdown("""
<style>
.stApp{background:linear-gradient(135deg,#0f2027,#203a43,#2c5364);color:#fff}
.hero{background:linear-gradient(90deg,#f7971e,#ffd200,#11998e);-webkit-background-clip:text;-webkit-text-fill-color:transparent;
font-size:3rem;font-weight:900;text-align:center}
.sub{text-align:center;opacity:.9;font-size:1.1rem}
.card{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.18);border-radius:18px;padding:18px;backdrop-filter:blur(8px)}
.stButton>button{background:linear-gradient(90deg,#11998e,#38ef7d);color:#06281f;font-weight:800;border-radius:12px;border:0}
</style>""", unsafe_allow_html=True)

def extract_pdf(data: bytes) -> str:
    try:
        import fitz  # PyMuPDF, optional
        return "\n".join(p.get_text() for p in fitz.open(stream=data, filetype="pdf"))
    except Exception:
        pass
    try:
        from pypdf import PdfReader
        return "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(data)).pages)
    except Exception as e:
        st.error(f"Could not read this PDF ({e}). Try pasting the CV text instead.")
        return ""

SAMPLE_CV = """Ahmad Faraz Khan — Senior Full-Stack AI Engineer
ahmad@example.com | linkedin.com/in/example | github.com/example
Summary: 7+ years building RAG, agents and computer vision systems.
Skills: Python, FastAPI, React, LangGraph, RAG, YOLO, OpenCV, Docker, PostgreSQL, Git
Experience:
- Built a document AI pipeline that reduced manual entry by 70%
- Led deployment of a computer vision system for 12 sites
- Automated reporting, saving 10 hours per week
Projects: Urdu AI Tools, InvoiceLens, MCPAudit
Education: BS Software Engineering
Certifications: CEH"""
SAMPLE_JD = """Senior AI Engineer: Python, FastAPI, LangGraph, RAG, LLM agents, MCP,
computer vision, YOLO, Docker, Kubernetes, AWS, React, PostgreSQL.
Build production AI systems, mentoring, stakeholder communication."""

lang = st.sidebar.selectbox("Language / زبان", ["English", "اردو"])
ur = lang == "اردو"
st.markdown('<div class="hero">🧠 Niazi CV Analyzer AI</div>', unsafe_allow_html=True)
st.markdown(f'<div class="sub">{"سی وی اور نوکری کا میچ، مہارت کی کمی اور ATS تجاویز — سیکنڈوں میں" if ur else "CV ↔ job matching, skill gaps and ATS suggestions — in seconds"}</div>', unsafe_allow_html=True)

c1, c2 = st.columns(2)
with c1:
    st.subheader("📄 " + ("آپ کی سی وی" if ur else "Your CV"))
    up = st.file_uploader("Upload PDF / TXT", type=["pdf", "txt"])
    cv_text = ""
    if up:
        cv_text = extract_pdf(up.read()) if up.name.lower().endswith(".pdf") else up.read().decode("utf-8", "ignore")
    cv_text = st.text_area("…or paste CV text", value=cv_text, height=260)
with c2:
    st.subheader("💼 " + ("نوکری کی تفصیل" if ur else "Job description"))
    jd_text = st.text_area("Paste the job description", height=260)

b1, b2 = st.columns(2)
if b1.button("✨ Load sample demo"):
    st.session_state["demo"] = True
    cv_text, jd_text = SAMPLE_CV, SAMPLE_JD
if st.session_state.get("demo") and not cv_text:
    cv_text, jd_text = SAMPLE_CV, SAMPLE_JD

if b2.button("🚀 " + ("تجزیہ کریں" if ur else "Analyze now"), type="primary") or st.session_state.get("demo"):
    if not cv_text.strip():
        st.warning("Please upload or paste your CV first.")
    else:
        r = analyze(cv_text, jd_text)
        m = st.columns(4)
        m[0].metric("Match score", f"{r.match_score}/100", f"Grade {r.grade}")
        m[1].metric("Skill coverage", f"{r.skill_coverage}%")
        m[2].metric("ATS keywords", f"{r.keyword_coverage}%")
        m[3].metric("Experience", f"{r.years_experience or '—'} yrs")
        st.progress(min(1.0, r.match_score / 100))
        left, right = st.columns(2)
        with left:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("✅ Matched skills"); st.write(", ".join(r.matched_skills) or "—")
            st.subheader("🎯 Skill gaps"); st.write(", ".join(r.missing_skills) or "None 🎉")
            st.subheader("🔑 ATS keywords missing"); st.write(", ".join(r.ats_keywords_missing) or "None 🎉")
            st.markdown('</div>', unsafe_allow_html=True)
        with right:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("💡 Suggestions")
            for s in r.suggestions: st.write("•", s)
            st.subheader("📇 Contact detected"); st.json(r.contact)
            st.write(f"Action verbs: {r.action_verb_count} · Quantified bullets: {r.quantified_bullets}/{r.total_bullets} · Sections: {', '.join(r.sections_found)}")
            st.markdown('</div>', unsafe_allow_html=True)
        md = report_markdown(r, "ur" if ur else "en")
        d = st.columns(3)
        d[0].download_button("⬇ Report (.md)", md, "cv-report.md")
        d[1].download_button("⬇ Report (.json)", json.dumps(r.to_dict(), indent=2), "cv-report.json")
        d[2].download_button("⬇ Report (.html)", f"<pre>{md}</pre>", "cv-report.html")
        st.caption("Transparent rule-based scoring — every number is explainable. No data leaves your browser session.")
