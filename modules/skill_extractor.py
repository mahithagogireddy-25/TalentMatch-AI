"""Maintainable dictionary-based skill extraction and resume section parser."""

from __future__ import annotations

import re
from typing import Any


# Maintainable skill dictionary organized by category.
# Beginners can easily add new skills by appending a new entry under any category.
# Format: "Display Name": {"aliases": [...], "case_sensitive": bool}
SKILL_CATALOG: dict[str, dict[str, dict[str, Any]]] = {
    "Programming Languages": {
        "Python": {"aliases": ["python"], "case_sensitive": False},
        "Java": {"aliases": ["java"], "case_sensitive": False},
        "C": {"aliases": ["C"], "case_sensitive": True},
        "C++": {"aliases": ["c++", "cpp"], "case_sensitive": False},
        "JavaScript": {"aliases": ["javascript", "js"], "case_sensitive": False},
        "TypeScript": {"aliases": ["typescript"], "case_sensitive": False},
    },
    "Web & App Frameworks": {
        "HTML": {"aliases": ["html", "html5"], "case_sensitive": False},
        "CSS": {"aliases": ["css", "css3"], "case_sensitive": False},
        "React": {"aliases": ["react", "reactjs", "react.js"], "case_sensitive": False},
        "Flask": {"aliases": ["flask"], "case_sensitive": False},
        "Django": {"aliases": ["django"], "case_sensitive": False},
        "Streamlit": {"aliases": ["streamlit"], "case_sensitive": False},
        "FastAPI": {"aliases": ["fastapi"], "case_sensitive": False},
    },
    "AI & Data Science": {
        "Machine Learning": {"aliases": ["machine learning", "ml"], "case_sensitive": False},
        "Deep Learning": {"aliases": ["deep learning"], "case_sensitive": False},
        "Artificial Intelligence": {"aliases": ["artificial intelligence", "AI"], "case_sensitive": "mixed"},
        "Data Science": {"aliases": ["data science"], "case_sensitive": False},
        "Natural Language Processing": {"aliases": ["natural language processing", "nlp"], "case_sensitive": False},
        "Pandas": {"aliases": ["pandas"], "case_sensitive": False},
        "NumPy": {"aliases": ["numpy"], "case_sensitive": False},
        "Scikit-learn": {"aliases": ["scikit-learn", "scikitlearn", "sklearn"], "case_sensitive": False},
        "TensorFlow": {"aliases": ["tensorflow"], "case_sensitive": False},
        "PyTorch": {"aliases": ["pytorch"], "case_sensitive": False},
        "Plotly": {"aliases": ["plotly"], "case_sensitive": False},
    },
    "Databases": {
        "SQL": {"aliases": ["sql"], "case_sensitive": False},
        "MySQL": {"aliases": ["mysql"], "case_sensitive": False},
        "PostgreSQL": {"aliases": ["postgresql", "postgres"], "case_sensitive": False},
        "MongoDB": {"aliases": ["mongodb"], "case_sensitive": False},
        "SQLite": {"aliases": ["sqlite"], "case_sensitive": False},
    },
    "Tools & Analytics": {
        "Excel": {"aliases": ["excel", "microsoft excel", "ms excel"], "case_sensitive": False},
        "Power BI": {"aliases": ["power bi", "powerbi"], "case_sensitive": False},
        "Tableau": {"aliases": ["tableau"], "case_sensitive": False},
        "Git": {"aliases": ["git"], "case_sensitive": False},
        "GitHub": {"aliases": ["github"], "case_sensitive": False},
        "Docker": {"aliases": ["docker"], "case_sensitive": False},
        "VS Code": {"aliases": ["vs code", "visual studio code"], "case_sensitive": False},
    },
    "Professional Skills": {
        "Communication": {"aliases": ["communication", "communicate", "written and verbal communication"], "case_sensitive": False},
        "Problem Solving": {"aliases": ["problem solving", "problem-solving"], "case_sensitive": False},
        "Teamwork": {"aliases": ["teamwork", "collaboration", "team player"], "case_sensitive": False},
        "Data Analysis": {"aliases": ["data analysis", "data analytics"], "case_sensitive": False},
    },
}


SECTION_HEADERS = {
    "education": re.compile(r"^(education|academic background|qualifications)\b[:\s]*$", re.IGNORECASE),
    "experience": re.compile(
        r"^(experience|work experience|professional experience|internships?|projects?|academic projects?|key projects?)\b[:\s]*$",
        re.IGNORECASE,
    ),
    "other": re.compile(
        r"^(skills|technical skills|core competencies|certifications?|achievements?|awards?|summary|profile|objective|contact|references)\b[:\s]*$",
        re.IGNORECASE,
    ),
}

DEGREE_LINE_PATTERN = re.compile(
    r"\b(bachelor|master|b\.?\s?tech|m\.?\s?tech|b\.?\s?sc|m\.?\s?sc|b\.?\s?e\.?|b\.?\s?s\.?|m\.?\s?s\.?|ph\.?\s?d|diploma|university|college|institute of technology|gpa)\b",
    re.IGNORECASE,
)


def _alias_matches_text(text: str, alias: str, case_sensitive_mode: bool | str) -> bool:
    """Match an alias cleanly using token boundaries so e.g. 'Java' does not match 'JavaScript'."""
    escaped = re.escape(alias)
    pattern = rf"(?<![A-Za-z0-9_+#]){escaped}(?![A-Za-z0-9_+#])"

    if case_sensitive_mode == "mixed":
        # Uppercase short acronyms like 'AI' are matched case-sensitively; full phrases case-insensitively
        flags = 0 if alias.isupper() and len(alias) <= 3 else re.IGNORECASE
    elif case_sensitive_mode:
        flags = 0
    else:
        flags = re.IGNORECASE

    return re.search(pattern, text, flags) is not None


def extract_skills_by_category(text: str) -> dict[str, list[str]]:
    """Extract skills grouped by category from input text.

    Args:
        text: Resume or job description text.

    Returns:
        Dictionary mapping each category name to a list of matched skill display names.
    """
    if not text or not text.strip():
        return {category: [] for category in SKILL_CATALOG}

    found_by_category: dict[str, list[str]] = {}

    for category, skills_map in SKILL_CATALOG.items():
        matched_skills: list[str] = []
        for skill_name, config in skills_map.items():
            aliases = config.get("aliases", [skill_name])
            case_mode = config.get("case_sensitive", False)
            if any(_alias_matches_text(text, alias, case_mode) for alias in aliases):
                matched_skills.append(skill_name)
        found_by_category[category] = matched_skills

    return found_by_category


def extract_skills(text: str) -> list[str]:
    """Return a deduplicated, sorted list of all skills detected in text."""
    by_category = extract_skills_by_category(text)
    all_skills: list[str] = []
    for skills in by_category.values():
        for skill in skills:
            if skill not in all_skills:
                all_skills.append(skill)
    return all_skills


def _extract_section_lines(text: str, target_section: str) -> list[str]:
    """Extract raw lines belonging to a recognized resume section without inventing content."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    collected: list[str] = []
    current_section: str | None = None

    for line in lines:
        cleaned_header = line.rstrip(":").strip()
        if SECTION_HEADERS["education"].match(cleaned_header):
            current_section = "education"
            continue
        if SECTION_HEADERS["experience"].match(cleaned_header):
            current_section = "experience"
            continue
        if SECTION_HEADERS["other"].match(cleaned_header):
            current_section = "other"
            continue

        if current_section == target_section:
            collected.append(line)

    return collected


def analyze_resume_profile(resume_text: str) -> dict[str, Any]:
    """Analyze a resume for skills, education details, and experience/projects present in the text.

    Never invents or infers details not directly present in the uploaded resume.
    """
    skills_by_category = extract_skills_by_category(resume_text)
    all_skills = [skill for skills in skills_by_category.values() for skill in skills]

    # Education extraction from Education section + explicit degree lines in resume text
    education_lines = _extract_section_lines(resume_text, "education")
    if not education_lines:
        education_lines = [
            line.strip()
            for line in resume_text.splitlines()
            if line.strip() and DEGREE_LINE_PATTERN.search(line)
        ]

    # Deduplicate while preserving order
    unique_education = list(dict.fromkeys(education_lines))[:6]

    # Experience and projects extraction directly from relevant sections
    experience_lines = _extract_section_lines(resume_text, "experience")
    unique_experience = list(dict.fromkeys(experience_lines))[:10]

    return {
        "skills_by_category": skills_by_category,
        "all_skills": all_skills,
        "total_skills_found": len(all_skills),
        "education": unique_education,
        "experience_and_projects": unique_experience,
    }
