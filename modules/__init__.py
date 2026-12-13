"""TalentMatch AI backend modules package."""

from modules.pdf_reader import extract_text_from_pdf, validate_pdf_file
from modules.text_preprocessing import clean_text, preprocess_for_tfidf
from modules.skill_extractor import (
    SKILL_CATALOG,
    analyze_resume_profile,
    extract_skills,
    extract_skills_by_category,
)
from modules.job_matcher import match_resume_to_job
from modules.report_generator import (
    generate_csv_report,
    generate_pdf_report,
    save_report_to_disk,
)

__all__ = [
    "SKILL_CATALOG",
    "analyze_resume_profile",
    "clean_text",
    "extract_skills",
    "extract_skills_by_category",
    "extract_text_from_pdf",
    "generate_csv_report",
    "generate_pdf_report",
    "match_resume_to_job",
    "preprocess_for_tfidf",
    "save_report_to_disk",
    "validate_pdf_file",
]
