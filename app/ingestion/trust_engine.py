def calculate_trust_score(source_type, domain_method, has_pii):

    score = 0.5

    if source_type == "internal_system":
        score += 0.2
    elif source_type == "user_upload":
        score += 0.05

    if domain_method == "rule":
        score += 0.1
    else:
        score += 0.05

    if has_pii:
        score -= 0.05

    return round(min(max(score, 0.0), 1.0), 2)