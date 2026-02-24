# app/utils/pii.py

from presidio_analyzer import AnalyzerEngine

analyzer = AnalyzerEngine()

def detect_pii(text: str):
    """
    Detect PII entities.
    Returns unique list of entity types.
    """

    if not text.strip():
        return []

    results = analyzer.analyze(
        text=text,
        language="en"
    )

    return list(set([r.entity_type for r in results]))