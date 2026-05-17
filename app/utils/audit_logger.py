import json
import os
from datetime import datetime

LOG_FILE = "results/audit_log.jsonl"

def log_decision(entry: dict):
    os.makedirs("results", exist_ok=True)
    entry["timestamp"] = datetime.utcnow().isoformat()
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
        