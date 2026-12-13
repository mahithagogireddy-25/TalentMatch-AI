"""TalentMatch AI - Intelligent Resume & Job Matching System (Streamlit App)."""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any

import plotly.graph_objects as go
import streamlit as st

from modules.job_matcher import match_resume_to_job
from modules.pdf_reader import extract_text_from_pdf, validate_pdf_file
from modules.report_generator import (
    generate_csv_report,
    generate_pdf_report,
    save_report_to_disk,
)


BASE_DIR = Path(__file__).resolve().parent
STYLE_PATH = BASE_DIR / "assets" / "style.css"
SAMPLE_RESUME_PATH = BASE_DIR / "data" / "sample_resume.pdf"
SAMPLE_JOBS_PATH = BASE_DIR / "data" / "sample_jobs.txt"
REPORTS_DIR = BASE_DIR / "reports"


st.set_page_config(
    page_title="TalentMatch AI",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_css() -> None:
    """Inject custom CSS styling into the Streamlit app."""
    if STYLE_PATH.exists():
        css = STYLE_PATH.read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def load_sample_jobs() -> dict[str, str]:
    """Parse sample job descriptions from data/sample_jobs.txt."""
    if not SAMPLE_JOBS_PATH.exists():
        return {}

    raw = SAMPLE_JOBS_PATH.read_text(encoding="utf-8")
    jobs: dict[str, str] = {}
    current_title: str | None = None
    buffer: list[str] = []

    for line in raw.splitlines():
        stripped = line.strip()
        if stripped.startswith("===") and stripped.endswith("==="):
            if current_title and buffer:
                jobs[current_title] = "\n".join(buffer).strip()
            current_title = stripped.strip("=").strip()
            buffer = []
        else:
            buffer.append(line)

    if current_title and buffer:
        jobs[current_title] = "\n".join(buffer).strip()

    return jobs


def render_skill_badges(skills: list[str], badge_class: str, empty_message: str) -> None:
    """Render a list of skills as styled HTML pill badges."""
    if not skills:
        st.info(empty_message)
        return

    badges_html = "".join(
        f'<span class="skill-badge {badge_class}">{html.escape(skill)}</span>'
        for skill in skills
    )
    st.markdown(f'<div class="badge-wrap">{badges_html}</div>', unsafe_allow_html=True)


def create_score_chart(result: dict[str, Any]) -> go.Figure:
    """Create a Plotly horizontal bar chart visualizing alignment scores."""
    labels = ["Combined Alignment", "Required-Skill Coverage", "TF-IDF Text Similarity"]
    values = [
        result["combined_alignment_score"],
        result["skill_coverage_score"],
        result["text_similarity_score"],
    ]
    colors = ["#4f46e5", "#10b981", "#2563eb"]

    fig = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            text=[f"{v:.1f}%" for v in values],
            textposition="outside",
        )
    )
    fig.update_layout(
        title="Score Breakdown (0–100%)",
        xaxis=dict(range=[0, 112], title="Score (%)"),
        yaxis=dict(title=""),
        height=320,
        margin=dict(l=20, r=30, t=50, b=35),
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
    )
    return fig


def create_skill_pie_chart(result: dict[str, Any]) -> go.Figure:
    """Create a Plotly pie chart comparing matching vs missing job skills."""
    matched_count = len(result["matching_skills"])
    missing_count = len(result["missing_skills"])

    if matched_count == 0 and missing_count == 0:
        labels = ["No Catalog Skills in Job Description"]
        values = [1]
        colors = ["#cbd5e1"]
    else:
        labels = ["Matching Skills", "Missing Skills"]
        values = [matched_count, missing_count]
        colors = ["#10b981", "#ef4444"]

    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.48,
                marker=dict(colors=colors),
                textinfo="label+value+percent" if (matched_count + missing_count) > 0 else "label",
            )
        ]
    )
    fig.update_layout(
        title="Job Skill Match Ratio",
        height=320,
        margin=dict(l=15, r=15, t=50, b=20),
        showlegend=True,
        paper_bgcolor="#ffffff",
    )
    return fig


def create_skill_bar_chart(result: dict[str, Any]) -> go.Figure:
    """Create a Plotly bar chart comparing matching, missing, and additional skills."""
    categories = ["Matching Skills", "Missing Skills", "Additional Resume Skills"]
    counts = [
        len(result["matching_skills"]),
        len(result["missing_skills"]),
        len(result["additional_skills"]),
    ]
    colors = ["#10b981", "#ef4444", "#3b82f6"]

    fig = go.Figure(
        data=[
            go.Bar(
                x=categories,
                y=counts,
                marker_color=colors,
                text=counts,
                textposition="auto",
            )
        ]
    )
    fig.update_layout(
        title="Matching vs. Missing Skills Count",
        yaxis=dict(title="Number of Skills", dtick=1),
        xaxis=dict(title=""),
        height=320,
        margin=dict(l=20, r=20, t=50, b=35),
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
    )
    return fig


def render_home_page() -> None:
    """Render the TalentMatch AI landing dashboard."""
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-badge">AI-Powered Career & Resume Assistant</div>
            <h1 class="hero-title">TalentMatch AI</h1>
            <div class="hero-tagline">Bridging the Gap Between Talent and Opportunity Through AI</div>
            <p class="hero-desc">
                TalentMatch AI helps students, fresh graduates, and job seekers understand how well
                their resumes align with target job descriptions. Upload a PDF resume, paste any job
                posting, inspect extracted skills and NLP similarity scores, discover skill gaps, and
                download a personalized improvement report.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_cta, col_info = st.columns([1.2, 2.8])
    with col_cta:
        if st.button("Get Started →", type="primary", use_container_width=True):
            st.session_state["active_page"] = "Analyzer"
            st.rerun()
    with col_info:
        st.caption(
            "Runs 100% locally with open-source Python NLP libraries (Scikit-learn, pypdf, Plotly). "
            "No paid API keys required."
        )

    st.markdown("### Key Capabilities")
    c1, c2, c3, c4 = st.columns(4)
    features = [
        (
            c1,
            "📄 Smart PDF Extraction",
            "Validates uploaded resumes, extracts clean text with pypdf, shows a readable preview, and detects scanned image PDFs gracefully.",
        ),
        (
            c2,
            "🧠 Skill & Profile Analysis",
            "Identifies programming languages, frameworks, databases, tools, education details, and projects strictly from your resume text.",
        ),
        (
            c3,
            "📊 Transparent NLP Matching",
            "Computes TF-IDF Cosine Similarity and Required-Skill Coverage independently, visualized with interactive Plotly charts.",
        ),
        (
            c4,
            "📥 Actionable Reports",
            "Provides tailored skill-gap recommendations and exports clean PDF or CSV reports you can save and track.",
        ),
    ]
    for col, title, desc in features:
        with col:
            st.markdown(
                f"""
                <div class="tm-card">
                    <div class="tm-card-title">{title}</div>
                    <p class="tm-card-body">{desc}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("### How TalentMatch AI Works")
    s1, s2, s3, s4 = st.columns(4)
    steps = [
        (s1, "1. Upload Resume", "Upload your PDF resume or load the included fictional sample resume."),
        (s2, "2. Paste Job Posting", "Paste any job description or pick one of the built-in sample roles."),
        (s3, "3. Review AI Insights", "Inspect text similarity, skill coverage, matching/missing skills, and charts."),
        (s4, "4. Improve & Export", "Follow targeted suggestions and download your PDF or CSV report."),
    ]
    for col, title, desc in steps:
        with col:
            st.markdown(
                f"""
                <div class="tm-card">
                    <div class="tm-card-title">{title}</div>
                    <p class="tm-card-body">{desc}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown(
        """
        <div class="disclaimer-box">
            <strong>Responsible Use Notice:</strong> TalentMatch AI is built to support job seekers
            by highlighting resume strengths and skill gaps. It does not automatically select, rank,
            or reject candidates, and its alignment scores do not represent a probability of getting hired.
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_analyzer_page() -> None:
    """Render the Resume Upload, Job Description Input, and Analysis Results Dashboard."""
    st.title("Resume & Job Matching Workspace")
    st.caption(
        "Upload a machine-readable PDF resume and paste a job description to analyze skill alignment."
    )

    sample_jobs = load_sample_jobs()

    # Initialize session state keys safely
    if "job_description_input" not in st.session_state:
        st.session_state["job_description_input"] = ""
    if "use_sample_resume" not in st.session_state:
        st.session_state["use_sample_resume"] = False
    if "analysis_result" not in st.session_state:
        st.session_state["analysis_result"] = None

    col_left, col_right = st.columns(2, gap="large")

    extracted_resume_data: dict[str, Any] | None = None

    # --- Left Column: Resume Upload ---
    with col_left:
        st.subheader("1. Upload Resume (PDF)")
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=["pdf"],
            help="Upload a text-based PDF resume (not a scanned image).",
        )

        use_sample = st.checkbox(
            "Use fictional sample resume for testing (Alex Rivera)",
            value=st.session_state["use_sample_resume"],
            help="Loads data/sample_resume.pdf so you can test the system immediately.",
        )
        st.session_state["use_sample_resume"] = use_sample

        if uploaded_file is not None:
            is_valid, validation_msg = validate_pdf_file(uploaded_file)
            if not is_valid:
                st.error(validation_msg)
            else:
                st.success(f"Uploaded file: **{uploaded_file.name}**")
                extracted_resume_data = extract_text_from_pdf(uploaded_file, uploaded_file.name)
        elif use_sample:
            if SAMPLE_RESUME_PATH.exists():
                st.info(f"Using sample resume: **{SAMPLE_RESUME_PATH.name}**")
                extracted_resume_data = extract_text_from_pdf(SAMPLE_RESUME_PATH)
            else:
                st.warning("Sample resume file was not found at data/sample_resume.pdf.")

        if extracted_resume_data is not None:
            if not extracted_resume_data["success"]:
                st.error(extracted_resume_data["error"])
            else:
                st.caption(
                    f"Pages: {extracted_resume_data['page_count']} | "
                    f"Words extracted: {extracted_resume_data['word_count']} | "
                    f"Characters: {extracted_resume_data['char_count']}"
                )
                with st.expander("Preview Extracted Resume Text", expanded=False):
                    st.text(extracted_resume_data["text"])

    # --- Right Column: Job Description Input ---
    with col_right:
        st.subheader("2. Job Description")

        if sample_jobs:
            sample_col1, sample_col2 = st.columns([2.2, 1.2])
            with sample_col1:
                selected_sample = st.selectbox(
                    "Optional: Pick a sample job description",
                    options=list(sample_jobs.keys()),
                )
            with sample_col2:
                st.markdown("<div style='height: 1.75rem;'></div>", unsafe_allow_html=True)
                if st.button("Load Sample Job", use_container_width=True):
                    st.session_state["job_description_input"] = sample_jobs[selected_sample]
                    st.rerun()

        job_description = st.text_area(
            "Paste the target job description below",
            key="job_description_input",
            height=265,
            placeholder="Paste job responsibilities, required skills, and qualifications here...",
        )

    st.markdown("---")
    analyze_clicked = st.button("Analyze Resume & Match Job", type="primary", use_container_width=True)

    if analyze_clicked:
        if extracted_resume_data is None or not extracted_resume_data.get("success"):
            st.warning("Please upload a valid, readable PDF resume (or select the sample resume) first.")
        elif not job_description.strip():
            st.warning("Please paste a job description (or load a sample job) before running the analysis.")
        else:
            with st.spinner("Analyzing resume skills and calculating NLP similarity..."):
                result = match_resume_to_job(
                    resume_text=extracted_resume_data["text"],
                    job_description=job_description,
                    resume_filename=extracted_resume_data["filename"],
                )
                st.session_state["analysis_result"] = result

    # --- Results Dashboard ---
    result = st.session_state.get("analysis_result")
    if result:
        render_results_dashboard(result)


def render_results_dashboard(result: dict[str, Any]) -> None:
    """Render the full results dashboard, Plotly visualizations, recommendations, and downloads."""
    st.markdown("## Analysis Results Dashboard")
    st.caption(f"Analyzed Resume: **{result['resume_filename']}**")

    # Top KPI Row
    k1, k2, k3 = st.columns(3)
    with k1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Resume-Job Text Similarity</div>
                <div class="kpi-value">{result['text_similarity_score']}%</div>
                <div class="kpi-subtext">TF-IDF Vectorizer + Cosine Similarity</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k2:
        matched_n = len(result["matching_skills"])
        jd_n = len(result["jd_skills"])
        cov_display = f"{result['skill_coverage_score']}%" if result["has_jd_skills"] else "N/A"
        cov_sub = (
            f"{matched_n} of {jd_n} job skills found in resume"
            if result["has_jd_skills"]
            else "No dictionary skills detected in job description"
        )
        st.markdown(
            f"""
            <div class="kpi-card green">
                <div class="kpi-label">Required-Skill Coverage</div>
                <div class="kpi-value">{cov_display}</div>
                <div class="kpi-subtext">{cov_sub}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f"""
            <div class="kpi-card indigo">
                <div class="kpi-label">Combined Alignment Score</div>
                <div class="kpi-value">{result['combined_alignment_score']}%</div>
                <div class="kpi-subtext">Weighted content & skill indicator (not hiring odds)</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.info(result["score_explanation"])

    # Plotly Visualizations
    st.markdown("### Visual Analytics")
    v1, v2, v3 = st.columns(3)
    with v1:
        st.plotly_chart(create_score_chart(result), use_container_width=True)
    with v2:
        st.plotly_chart(create_skill_pie_chart(result), use_container_width=True)
    with v3:
        st.plotly_chart(create_skill_bar_chart(result), use_container_width=True)

    # Skills Comparison Cards
    st.markdown("### Skill Comparison")
    sc1, sc2, sc3 = st.columns(3)
    with sc1:
        st.markdown(f"**Matching Skills ({len(result['matching_skills'])})**")
        render_skill_badges(
            result["matching_skills"],
            "skill-match",
            "No overlapping dictionary skills found yet.",
        )
    with sc2:
        st.markdown(f"**Missing Skills ({len(result['missing_skills'])})**")
        render_skill_badges(
            result["missing_skills"],
            "skill-missing",
            "No missing skills detected from the job description.",
        )
    with sc3:
        st.markdown(f"**Additional Resume Skills ({len(result['additional_skills'])})**")
        render_skill_badges(
            result["additional_skills"],
            "skill-extra",
            "No additional skills outside the job description were detected.",
        )

    # Detailed Resume Analysis
    st.markdown("### Resume Profile Breakdown")
    profile = result["resume_profile"]
    rp1, rp2 = st.columns(2)

    with rp1:
        with st.container(border=True):
            st.markdown("**Detected Skills by Category**")
            any_cat_skill = False
            for category, cat_skills in profile["skills_by_category"].items():
                if cat_skills:
                    any_cat_skill = True
                    st.markdown(f"*{category}*")
                    render_skill_badges(cat_skills, "skill-neutral", "")
                    st.write("")
            if not any_cat_skill:
                st.write("No catalog skills were detected in the uploaded resume.")

    with rp2:
        with st.container(border=True):
            st.markdown("**Education Details Found in Resume**")
            if profile["education"]:
                for item in profile["education"]:
                    st.markdown(f"- {item}")
            else:
                st.caption("No explicit education details detected in the uploaded resume.")

            st.markdown("---")
            st.markdown("**Experience & Projects Found in Resume**")
            if profile["experience_and_projects"]:
                for item in profile["experience_and_projects"]:
                    st.markdown(f"- {item}")
            else:
                st.caption("No explicit experience or project lines detected under standard headings.")

    # Improvement Recommendations
    st.markdown("### Improvement Recommendations")
    for rec in result["recommendations"]:
        st.markdown(f'<div class="rec-item">{html.escape(rec)}</div>', unsafe_allow_html=True)

    # Downloadable Reports
    st.markdown("### Download Analysis Report")
    pdf_bytes = generate_pdf_report(result)
    csv_bytes = generate_csv_report(result)
    base_name = Path(result["resume_filename"]).stem or "resume"

    dl1, dl2, dl3 = st.columns(3)
    with dl1:
        st.download_button(
            label="Download Report (PDF)",
            data=pdf_bytes,
            file_name=f"TalentMatch_Report_{base_name}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    with dl2:
        st.download_button(
            label="Download Report (CSV)",
            data=csv_bytes,
            file_name=f"TalentMatch_Report_{base_name}.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with dl3:
        if st.button("Save Reports to reports/ Folder", use_container_width=True):
            pdf_path = save_report_to_disk(pdf_bytes, f"TalentMatch_Report_{base_name}.pdf", REPORTS_DIR)
            csv_path = save_report_to_disk(csv_bytes, f"TalentMatch_Report_{base_name}.csv", REPORTS_DIR)
            st.success(f"Saved {pdf_path.name} and {csv_path.name} inside reports/.")


def main() -> None:
    """Main Streamlit entry point."""
    load_css()

    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "Home"

    with st.sidebar:
        st.markdown("## 🎯 TalentMatch AI")
        st.caption("Intelligent Resume & Job Matching")
        st.markdown("---")

        nav_choice = st.radio(
            "Navigation",
            options=["Home", "Analyzer"],
            index=0 if st.session_state["active_page"] == "Home" else 1,
        )
        if nav_choice != st.session_state["active_page"]:
            st.session_state["active_page"] = nav_choice
            st.rerun()

        st.markdown("---")
        st.markdown("**Tech Stack**")
        st.caption("Python • Streamlit • pypdf • Scikit-learn (TF-IDF + Cosine Similarity) • Pandas • Plotly")
        st.markdown("---")
        st.caption(
            "Note: Scores reflect text and skill alignment to guide resume improvements, "
            "not automated hiring decisions."
        )

    if st.session_state["active_page"] == "Home":
        render_home_page()
    else:
        render_analyzer_page()


if __name__ == "__main__":
    main()
