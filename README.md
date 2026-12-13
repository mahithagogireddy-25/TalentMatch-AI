# TalentMatch AI – Intelligent Resume & Job Matching System

**Bridging the Gap Between Talent and Opportunity Through AI**

TalentMatch AI is a beginner-friendly, 100% local, open-source web application built with **Python** and **Streamlit** that helps students, fresh graduates, and job seekers understand how well their resumes align with target job descriptions.

> **Disclaimer:** TalentMatch AI is designed strictly to support job seekers with resume review and skill-gap insights. It does not automatically select, rank, or reject candidates, and its scores do not represent a probability of getting hired.

---

## Features

- **Modern SaaS Home Dashboard:** Clean landing experience introducing the workflow and capabilities.
- **PDF Resume Upload & Validation:** Uses `pypdf` to validate uploaded PDFs, extract readable text, display previews, and handle scanned/image-only or empty PDFs gracefully.
- **Job Description Input & Sample Data:** Paste any job description or load built-in fictional sample resumes and job postings for instant testing.
- **Maintainable Skill Extraction:** Dictionary-based extractor (`modules/skill_extractor.py`) organized by category (Programming Languages, Frameworks, AI & Data Science, Databases, Tools, Professional Skills).
- **Transparent NLP Matching Engine:**
  - **Resume-Job Text Similarity Score:** Calculated using `TfidfVectorizer` and `cosine_similarity` from `scikit-learn`.
  - **Required-Skill Coverage Score:** Percentage of job-required dictionary skills detected in the resume.
  - **Combined Alignment Score:** Transparently explained weighted indicator (`40% Text Similarity + 60% Skill Coverage`).
- **Interactive Plotly Dashboard:** Score breakdown bar chart, skill match pie chart, and matching vs. missing skills comparison chart.
- **Actionable Recommendations & Downloadable Reports:** Tailored resume suggestions and one-click **PDF** and **CSV** report downloads.

---

## Project Structure

```text
TalentMatch-AI/
│
├── app.py                      # Streamlit user interface and dashboard
├── requirements.txt            # Open-source Python dependencies
├── README.md                   # Project documentation
│
├── modules/
│   ├── __init__.py
│   ├── pdf_reader.py           # PDF validation and text extraction (pypdf)
│   ├── text_preprocessing.py   # Text cleaning and NLP preprocessing
│   ├── skill_extractor.py      # Skill dictionary & resume profile extraction
│   ├── job_matcher.py          # TF-IDF similarity, skill gap & recommendations
│   └── report_generator.py     # PDF & CSV report generation
│
├── data/
│   ├── sample_jobs.txt         # Fictional sample job descriptions
│   └── sample_resume.pdf       # Fictional sample resume (Alex Rivera)
│
├── assets/
│   └── style.css               # Custom dashboard styling
│
└── reports/                    # Folder for locally saved analysis reports
```

---

## Setup & Run Instructions (Windows / PowerShell)

Keep your virtual environment **outside** the `TalentMatch-AI` folder so it stays separate from your source code and is never uploaded to GitHub:

1. **Create and activate a virtual environment (outside the project folder):**
   ```powershell
   python -m venv ..\talentmatch-venv
   ..\talentmatch-venv\Scripts\Activate.ps1
   ```

2. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Run the Streamlit application:**
   ```powershell
   streamlit run app.py
   ```

4. Open the local URL shown in your terminal (typically `http://localhost:8501`).

---

## Adding New Skills

Open `modules/skill_extractor.py` and add an entry to `SKILL_CATALOG` under the appropriate category:

```python
"Kubernetes": {"aliases": ["kubernetes", "k8s"], "case_sensitive": False},
```

Save the file and rerun the app—your new skill will automatically be recognized in resumes, job descriptions, charts, and reports.
