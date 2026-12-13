"""NLP job matching engine using TF-IDF vectorization, cosine similarity, and skill gap analysis."""

from __future__ import annotations

from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from modules.skill_extractor import analyze_resume_profile, extract_skills
from modules.text_preprocessing import clean_text, preprocess_for_tfidf


TEXT_SIMILARITY_WEIGHT = 0.40
SKILL_COVERAGE_WEIGHT = 0.60


def calculate_tfidf_similarity(resume_text: str, job_description: str) -> float:
    """Compute TF-IDF cosine similarity percentage (0.0 to 100.0) between two texts."""
    processed_resume = preprocess_for_tfidf(resume_text)
    processed_jd = preprocess_for_tfidf(job_description)

    if not processed_resume or not processed_jd:
        return 0.0

    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform([processed_resume, processed_jd])
    similarity = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0])
    return round(max(0.0, min(similarity * 100.0, 100.0)), 1)


def generate_recommendations(
    matching_skills: list[str],
    missing_skills: list[str],
    resume_profile: dict[str, Any],
    text_similarity_score: float,
) -> list[str]:
    """Generate honest, actionable resume improvement recommendations.

    Never claims that the candidate possesses a skill unless it was found in the resume.
    """
    recommendations: list[str] = []

    if missing_skills:
        top_missing = missing_skills[:5]
        for skill in top_missing:
            if skill in {"SQL", "MySQL", "PostgreSQL", "MongoDB", "SQLite"}:
                recommendations.append(
                    f"Consider learning {skill} (or adding database coursework/projects if you have relevant experience), "
                    f"as {skill} is requested in the job description but was not found in your resume."
                )
            elif skill in {"Python", "Java", "C", "C++", "JavaScript", "TypeScript"}:
                recommendations.append(
                    f"Consider building and showcasing projects that demonstrate {skill} skills, "
                    f"since {skill} appears in the job requirements."
                )
            elif skill in {"Git", "GitHub", "Docker", "VS Code"}:
                recommendations.append(
                    f"Consider gaining hands-on practice with {skill} and listing public repositories or workflows "
                    f"if you use version control or developer tooling."
                )
            else:
                recommendations.append(
                    f"Consider learning {skill} or highlighting relevant coursework and projects if you have worked with it, "
                    f"as it is missing from your current resume."
                )

        if len(missing_skills) > 5:
            remaining = ", ".join(missing_skills[5:])
            recommendations.append(
                f"Additional job requirements not detected in your resume include: {remaining}. "
                "Review the job description to prioritize which of these to learn next."
            )
    else:
        recommendations.append(
            "Great skill alignment: all recognized skills from the job description were found in your resume."
        )

    if matching_skills:
        highlighted = ", ".join(matching_skills[:4])
        recommendations.append(
            f"Improve your resume by emphasizing measurable achievements or projects that demonstrate your matching skills ({highlighted})."
        )

    if not resume_profile.get("experience_and_projects"):
        recommendations.append(
            "Add a clearly labeled 'Projects' or 'Experience' section describing what you built, the tools you used, and the outcomes achieved."
        )

    if not resume_profile.get("education"):
        recommendations.append(
            "Ensure your Education details (degree, institution, and timeline) appear under a clear 'Education' heading."
        )

    recommendations.append(
        "Include relevant certifications or completed online courses if you have earned them."
    )

    if text_similarity_score < 35.0:
        recommendations.append(
            "Your overall wording differs noticeably from the job description. Where truthful, mirror the job posting's terminology "
            "for tools, responsibilities, and domain concepts."
        )

    return recommendations


def _summarize_job_description(job_description: str, max_chars: int = 320) -> str:
    """Create a concise summary excerpt of the job description for dashboards and reports."""
    cleaned = clean_text(job_description).replace("\n", " ")
    if len(cleaned) <= max_chars:
        return cleaned
    return cleaned[: max_chars - 3].rstrip() + "..."


def match_resume_to_job(
    resume_text: str,
    job_description: str,
    resume_filename: str = "resume.pdf",
) -> dict[str, Any]:
    """Run the full resume analysis and job-matching pipeline.

    Returns separate TF-IDF text similarity and required-skill coverage scores,
    plus an explicitly explained combined alignment indicator.
    """
    cleaned_resume = clean_text(resume_text)
    cleaned_jd = clean_text(job_description)

    resume_profile = analyze_resume_profile(cleaned_resume)
    resume_skills = resume_profile["all_skills"]
    jd_skills = extract_skills(cleaned_jd)

    resume_skill_set = set(resume_skills)
    jd_skill_set = set(jd_skills)

    matching_skills = [skill for skill in jd_skills if skill in resume_skill_set]
    missing_skills = [skill for skill in jd_skills if skill not in resume_skill_set]
    additional_skills = [skill for skill in resume_skills if skill not in jd_skill_set]

    text_similarity_score = calculate_tfidf_similarity(cleaned_resume, cleaned_jd)

    has_jd_skills = len(jd_skills) > 0
    if has_jd_skills:
        skill_coverage_score = round((len(matching_skills) / len(jd_skills)) * 100.0, 1)
        combined_alignment_score = round(
            (TEXT_SIMILARITY_WEIGHT * text_similarity_score)
            + (SKILL_COVERAGE_WEIGHT * skill_coverage_score),
            1,
        )
        score_explanation = (
            f"Combined Alignment Score = (40% x Text Similarity [{text_similarity_score}%]) "
            f"+ (60% x Required-Skill Coverage [{skill_coverage_score}%]) = {combined_alignment_score}%. "
            "This score measures keyword and skill alignment to help you improve your resume; "
            "it is NOT a probability of getting hired."
        )
    else:
        skill_coverage_score = 0.0
        combined_alignment_score = text_similarity_score
        score_explanation = (
            "No skills from the TalentMatch skill dictionary were detected in this job description, "
            f"so the Combined Alignment Score equals the Text Similarity Score ({text_similarity_score}%). "
            "This reflects wording overlap only and is NOT a probability of getting hired."
        )

    recommendations = generate_recommendations(
        matching_skills=matching_skills,
        missing_skills=missing_skills,
        resume_profile=resume_profile,
        text_similarity_score=text_similarity_score,
    )

    return {
        "resume_filename": resume_filename,
        "job_description_summary": _summarize_job_description(cleaned_jd),
        "text_similarity_score": text_similarity_score,
        "skill_coverage_score": skill_coverage_score,
        "combined_alignment_score": combined_alignment_score,
        "has_jd_skills": has_jd_skills,
        "score_explanation": score_explanation,
        "resume_profile": resume_profile,
        "resume_skills": resume_skills,
        "jd_skills": jd_skills,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "additional_skills": additional_skills,
        "recommendations": recommendations,
    }
