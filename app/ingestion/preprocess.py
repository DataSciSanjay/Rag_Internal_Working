# app/ingestion/preprocess.py

import re
from app.utils.language import detect_language
from app.utils.pii import detect_pii


def clean_text(text: str) -> str:
    """
    Clean text:
    - Normalize whitespace
    - Remove excessive line breaks
    - Strip leading/trailing spaces
    """

    text = re.sub(r"\s+", " ", text)
    return text.strip()


def preprocess(docs):
    """
    Apply cleaning, language detection, and PII tagging
    to each document page.
    """

    processed_docs = []

    for doc in docs:

        cleaned = clean_text(doc.page_content)

        language = detect_language(cleaned)

        pii_entities = detect_pii(cleaned)

        doc.page_content = cleaned

        doc.metadata.update({
            "language": language,
            "pii": pii_entities,
            "pii_detected": len(pii_entities) > 0
        })

        processed_docs.append(doc)

    return processed_docs