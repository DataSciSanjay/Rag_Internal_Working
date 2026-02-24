# app/utils/language.py

from langdetect import detect, LangDetectException


def detect_language(text: str) -> str:
    """
    Detect language safely.
    """

    try:
        if not text.strip():
            return "unknown"

        return detect(text)

    except LangDetectException:
        return "unknown"