"""Text cleaning and NLP preprocessing helpers for TalentMatch AI."""

from __future__ import annotations

import re

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS


# Preserve common technical tokens before punctuation removal
TECH_TOKEN_MAP = {
    r"\bc\+\+\b": " cplusplus ",
    r"(?<![a-z0-9])c\+\+(?![a-z0-9])": " cplusplus ",
    r"(?<![a-z0-9])c#(?![a-z0-9])": " csharp ",
    r"\bscikit-learn\b": " scikitlearn ",
    r"\bpower\s+bi\b": " powerbi ",
    r"\bnode\.js\b": " nodejs ",
}


def clean_text(text: str) -> str:
    """Normalize whitespace and control characters while keeping readable content intact.

    Args:
        text: Raw input text from a resume or job description.

    Returns:
        Cleaned, readable text string.
    """
    if not text:
        return ""

    # Replace common bullet symbols with spaces and normalize line breaks
    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = re.sub(r"[\u2022\u2023\u25e6\u2043\u2219•●▪◦]", " ", cleaned)
    # Collapse repeated spaces/tabs on each line while preserving paragraph structure
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in cleaned.split("\n")]
    cleaned = "\n".join(line for line in lines if line)
    return cleaned.strip()


def preprocess_for_tfidf(text: str) -> str:
    """Preprocess text for TF-IDF vectorization and cosine similarity.

    Steps:
    1. Lowercase the text.
    2. Normalize special technical terms (e.g., C++, Scikit-learn, Power BI).
    3. Remove URLs, email addresses, and non-alphabetic characters.
    4. Remove English stop words using scikit-learn's built-in stop-word list.

    Args:
        text: Input text from a resume or job description.

    Returns:
        Space-joined preprocessed tokens ready for TfidfVectorizer.
    """
    if not text:
        return ""

    processed = text.lower()

    # Remove emails and URLs so contact info does not skew similarity
    processed = re.sub(r"\S+@\S+\.\S+", " ", processed)
    processed = re.sub(r"https?://\S+|www\.\S+", " ", processed)

    for pattern, replacement in TECH_TOKEN_MAP.items():
        processed = re.sub(pattern, replacement, processed)

    # Keep only letters and spaces
    processed = re.sub(r"[^a-z\s]", " ", processed)

    tokens = [
        token
        for token in processed.split()
        if token not in ENGLISH_STOP_WORDS and len(token) > 1
    ]
    return " ".join(tokens)
