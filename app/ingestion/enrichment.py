from app.ingestion.domain_classifier import classify_document
from app.ingestion.trust_engine import calculate_trust_score

def enrich_document(docs, source_type="user_upload"):

    full_text = "\n".join([d.page_content for d in docs])

    domain_info = classify_document(full_text)

    has_pii = any(len(d.metadata.get("pii", [])) > 0 for d in docs)

    trust_score = calculate_trust_score(
        source_type=source_type,
        domain_method=domain_info["method"],
        has_pii=has_pii
    )

    return {
        "domain": domain_info["domain"],
        "domain_method": domain_info["method"],
        "trust_score": trust_score,
        "region": "US",
        "access_level": "internal"
    }