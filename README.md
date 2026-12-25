# 🧠 Niazi CV Analyzer AI — Upgraded

Beautiful, colorful, robust CV ↔ job matching. Upload a CV (PDF/TXT) or paste text,
paste a job description, and get an explainable match score in seconds.

## ✨ Features
- **Match score + grade** with transparent weighted formula (no black box, no fake metrics)
- **Skill coverage & skill gaps** across AI/ML, Programming, Web, Data, Cloud/DevOps, Soft Skills
- **ATS keyword analysis** — found vs missing job-description keywords
- **Impact check** — action verbs + quantified bullets
- **Structure & contact check** — sections, email, phone, LinkedIn, GitHub, years of experience
- **Actionable suggestions** (truthful only — never claim skills you cannot demonstrate)
- **Urdu / English** interface toggle
- **Export** report as Markdown, JSON or HTML
- **Sample demo** built in — one click, no file needed
- **Robust PDF reading**: PyMuPDF → pypdf fallback → clear message. The old
  Streamlit Cloud `ModuleNotFoundError: fitz` crash is fixed; imports never crash the app.

## 🚀 Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## ☁️ Deploy (Streamlit Community Cloud)
Point the app at this repo, main file `app.py`. `requirements.txt` pins
`streamlit`, `pypdf` and `PyMuPDF`, so the deployment installs everything it needs.

## 🧪 Tests
```bash
python -m pytest tests -q
```
Core engine (`analyzer.py`) is pure Python with zero heavy dependencies.

## 🔒 Privacy
Analysis runs in your session. No CV data is stored or sent anywhere.
