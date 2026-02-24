import requests
import time
from app.config import LLM_URL

KEYWORDS = {
    "finance": ["invoice", "payment", "tax", "balance"],
    "legal": ["agreement", "contract", "liability"],
    "insurance": ["policy", "claim", "coverage"]
}

DOMAINS = ["finance", "legal", "insurance", "technology", "general"]

def rule_based_domain(text):
    text = text.lower()
    for domain, words in KEYWORDS.items():
        if any(w in text for w in words):
            return domain, "rule"
    return None, None

def llm_domain(text):
    prompt = f"""
    Classify this document into one of:
    {DOMAINS}
    Return only one word.
    Document:
    {text[:4000]}
    """

    start = time.time()
    r = requests.post(
        LLM_URL,
        json={"model": "gpt-oss:20b", "prompt": prompt},
        timeout=60
    )
    latency = time.time() - start

    domain = r.json().get("response", "general").strip().lower()
    return domain, "llm", latency

def classify_document(text):
    domain, method = rule_based_domain(text)

    if domain:
        return {"domain": domain, "method": method, "latency": 0.0}

    domain, method, latency = llm_domain(text)
    return {"domain": domain, "method": method, "latency": latency}