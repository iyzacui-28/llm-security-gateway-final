import time
import uuid
import yaml
from fastapi import FastAPI
from fastapi.responses import FileResponse
from deep_translator import GoogleTranslator

from app.detectors.rule_detector import compute_rule_score
from app.detectors.semantic_detector import compute_semantic_score
from app.pii.presidio_custom import analyze_pii, anonymize_text, has_secrets
from app.policy.policy_engine import make_decision
from app.utils.language import detect_language, needs_translation
from app.utils.audit_logger import log_decision

app = FastAPI(title="LLM Security Gateway")

@app.get("/")
def home():
    return FileResponse("index.html")

@app.post("/analyze")
async def analyze(text_input: str, input_id: str = None):
    begin_time = time.time()
    
    if not input_id:
        input_id = str(uuid.uuid4())[:8]

    # Step 1: Language Detection
    lang = detect_language(text_input)

    # Step 2: Translation if needed
    text_for_analysis = text_input
    translated = False
    if needs_translation(lang):
        try:
            translated_text = GoogleTranslator(source=lang, target="en").translate(text_input)
            if translated_text:
                text_for_analysis = translated_text
                translated = True
        except Exception as e:
            print(f"[WARN] Translation failed: {e}")

    # Step 3: Rule-based detection
    rule_score, matched_rules = compute_rule_score(text_for_analysis)
    # Also check original text for multilingual patterns
    rule_score_orig, matched_orig = compute_rule_score(text_input)
    rule_score = max(rule_score, rule_score_orig)
    matched_rules = list(set(matched_rules + matched_orig))

    # Step 4: Semantic detection
    semantic_score = compute_semantic_score(text_for_analysis)

    # Step 5: PII detection
    pii_entities = analyze_pii(text_input)
    secrets_found = has_secrets(pii_entities)

    # Step 6: Policy decision
    decision, final_risk, reason_codes = make_decision(
        rule_score, semantic_score, pii_entities, secrets_found
    )

    # Step 7: Anonymize if MASK
    safe_text = None
    if decision == "MASK":
        safe_text = anonymize_text(text_input, pii_entities)
    
    latency_ms = round((time.time() - begin_time) * 1000, 2)

    response = {
        "input_id": input_id,
        "language": lang,
        "translated": translated,
        "rule_score": rule_score,
        "semantic_score": semantic_score,
        "pii_entities": pii_entities,
        "final_risk": final_risk,
        "decision": decision,
        "safe_text": safe_text,
        "reason_codes": reason_codes,
        "latency_ms": latency_ms
    }

    # Step 8: Audit log
    log_decision(response)

    return response

@app.get("/health")
def health():
    return {"status": "ok", "gateway": "LLM Security Gateway Final"}