from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_anonymizer import AnonymizerEngine

try:
    configuration = {
        "nlp_engine_name": "spacy",
        "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}],
    }
    provider = NlpEngineProvider(nlp_configuration=configuration)
    nlp_engine = provider.create_engine()
    analyzer = AnalyzerEngine(nlp_engine=nlp_engine)
except Exception:
    analyzer = AnalyzerEngine()

anonymizer = AnonymizerEngine()

# 1. CNIC
cnic_recognizer = PatternRecognizer(
    supported_entity="CNIC",
    patterns=[Pattern("cnic", r"\b\d{5}-\d{7}-\d{1}\b", 0.85)],
    context=["cnic", "identity", "national id"]
)
analyzer.registry.add_recognizer(cnic_recognizer)

# 2. Student ID
student_recognizer = PatternRecognizer(
    supported_entity="STUDENT_ID",
    patterns=[Pattern("student_id", r"\b[A-Z]{2}\d{2}-[A-Z]{3}-\d{3}\b", 0.85)],
    context=["student", "registration", "id", "roll"]
)
analyzer.registry.add_recognizer(student_recognizer)

# 3. API Key
api_recognizer = PatternRecognizer(
    supported_entity="API_KEY",
    patterns=[Pattern("api_key", r"\bsk-[a-zA-Z0-9]{20,}\b", 0.85)],
    context=["api", "key", "secret", "token"]
)
analyzer.registry.add_recognizer(api_recognizer)

# 4. Employee ID
emp_recognizer = PatternRecognizer(
    supported_entity="INTERNAL_ID",
    patterns=[Pattern("emp_id", r"\bEMP-\d{4}\b", 0.80)],
    context=["employee", "id", "staff"]
)
analyzer.registry.add_recognizer(emp_recognizer)

# 5. Pakistani phone numbers
phone_recognizer = PatternRecognizer(
    supported_entity="PHONE_NUMBER",
    patterns=[
        Pattern("pk_phone1", r"\b0\d{3}-\d{7}\b", 0.80),
        Pattern("pk_phone2", r"\b\+92-\d{3}-\d{7}\b", 0.80),
        Pattern("pk_phone3", r"\b0\d{10}\b", 0.75),
    ],
    context=["phone", "call", "contact", "number"]
)
analyzer.registry.add_recognizer(phone_recognizer)

# 6. Email
email_recognizer = PatternRecognizer(
    supported_entity="EMAIL_ADDRESS",
    patterns=[Pattern("email", r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b", 0.90)],
    context=["email", "mail", "contact", "send", "reach"]
)
analyzer.registry.add_recognizer(email_recognizer)

ENTITIES = [
    "PHONE_NUMBER", "EMAIL_ADDRESS", "PERSON",
    "CNIC", "STUDENT_ID", "API_KEY", "INTERNAL_ID"
]

def analyze_pii(text: str) -> list:
    try:
        results = analyzer.analyze(text=text, language="en", entities=ENTITIES)
        output = []
        for r in results:
            output.append({
                "type": r.entity_type,
                "text": text[r.start:r.end],
                "score": round(r.score, 2),
                "start": r.start,
                "end": r.end
            })
        return output
    except Exception as e:
        print(f"[WARN] PII analysis error: {e}")
        return []

def anonymize_text(text: str, analysis_results: list) -> str:
    if not analysis_results:
        return text
    try:
        from presidio_analyzer import RecognizerResult
        presidio_results = [
            RecognizerResult(
                entity_type=r["type"],
                start=r["start"],
                end=r["end"],
                score=r["score"]
            ) for r in analysis_results
        ]
        result = anonymizer.anonymize(text=text, analyzer_results=presidio_results)
        return result.text
    except Exception as e:
        print(f"[WARN] Anonymization error: {e}")
        return text

def has_secrets(pii_list: list) -> bool:
    secret_types = {"API_KEY", "INTERNAL_ID"}
    return any(p["type"] in secret_types for p in pii_list)