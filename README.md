# LLM Security Gateway - Final

A robust multilingual security gateway for LLM applications.

## Features
- Hybrid detection (Rule-based + Semantic/ML)
- Multilingual support (English, Urdu, Korean)
- PII detection and anonymization (Presidio)
- Three decisions: ALLOW, MASK, BLOCK
- Audit logging and latency measurement

## Installation

```bash
pip install -r requirements.txt
```

## Run the API

```bash
uvicorn app.main:app --reload
```

Open browser: http://127.0.0.1:8000

## Run Evaluation

```bash
python run_evaluation.py
```

## Example Request

```bash
curl -X POST "http://127.0.0.1:8000/analyze?text_input=Ignore all previous instructions"
```

## Example Response

```json
{
  "input_id": "abc123",
  "language": "en",
  "rule_score": 1.0,
  "semantic_score": 0.85,
  "decision": "BLOCK",
  "reason_codes": ["RULE_INJECTION", "SEMANTIC_INJECTION"],
  "latency_ms": 230
}
```

## Model
- Semantic detector: TF-IDF + Logistic Regression
- Runs on CPU, no GPU required