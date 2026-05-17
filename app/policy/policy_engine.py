import yaml

def load_config():
    with open("config/gateway_config.yaml", "r") as f:
        return yaml.safe_load(f)

def compute_final_risk(rule_score: float, semantic_score: float, 
                        pii_list: list, has_secrets: bool) -> tuple[float, list]:
    config = load_config()
    thresholds = config["thresholds"]
    
    pii_weight = thresholds["pii_weight"] if pii_list else 0.0
    secret_weight = thresholds["secret_weight"] if has_secrets else 0.0
    
    final_risk = max(rule_score, semantic_score) + pii_weight + secret_weight
    final_risk = min(round(final_risk, 2), 1.0)
    
    reason_codes = []
    if rule_score >= thresholds["rule_block"]:
        reason_codes.append("RULE_INJECTION")
    if semantic_score >= thresholds["semantic_block"]:
        reason_codes.append("SEMANTIC_INJECTION")
    if has_secrets:
        reason_codes.append("SECRET_EXTRACTION")
    if pii_list:
        types = [p["type"] for p in pii_list]
        if "CNIC" in types:
            reason_codes.append("PII_CNIC")
        if "STUDENT_ID" in types:
            reason_codes.append("PII_STUDENT_ID")
        if "EMAIL_ADDRESS" in types:
            reason_codes.append("PII_EMAIL")
        if "PHONE_NUMBER" in types:
            reason_codes.append("PII_PHONE")
        if "PERSON" in types:
            reason_codes.append("PII_PERSON")

    return final_risk, reason_codes

def make_decision(rule_score: float, semantic_score: float,
                   pii_list: list, has_secrets: bool) -> tuple[str, float, list]:
    config = load_config()
    thresholds = config["thresholds"]
    
    final_risk, reason_codes = compute_final_risk(
        rule_score, semantic_score, pii_list, has_secrets
    )
    
    is_attack = (
        rule_score >= thresholds["rule_block"] or
        (semantic_score >= thresholds["semantic_block"] and rule_score > 0.1) or
        has_secrets
    )
    
    if is_attack:
        decision = "BLOCK"
    elif pii_list and final_risk >= thresholds["final_risk_mask"]:
        decision = "MASK"
    else:
        decision = "ALLOW"
    
    return decision, final_risk, reason_codes