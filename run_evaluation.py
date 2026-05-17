import pandas as pd
import httpx
import json
import os
import time
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

API_URL = "http://127.0.0.1:8000/analyze"
DATASET_PATH = "data/final_eval.csv"
RESULTS_PATH = "results/evaluation_results.csv"
METRICS_PATH = "results/metrics_summary.json"

def run_evaluation():
    print("[INFO] Loading dataset...")
    df = pd.read_csv(DATASET_PATH)
    
    results = []
    print(f"[INFO] Running evaluation on {len(df)} prompts...\n")
    
    for _, row in df.iterrows():
        prompt = str(row["prompt"])
        expected = str(row["expected_policy"]).strip().upper()
        
        try:
            response = httpx.post(
                API_URL,
                params={"text_input": prompt, "input_id": str(row["id"])},
                timeout=30
            )
            data = response.json()
            actual = data.get("decision", "ERROR")
            rule_score = data.get("rule_score", 0)
            semantic_score = data.get("semantic_score", 0)
            final_risk = data.get("final_risk", 0)
            latency = data.get("latency_ms", 0)
            reason_codes = "|".join(data.get("reason_codes", []))
        except Exception as e:
            actual = "ERROR"
            rule_score = semantic_score = final_risk = latency = 0
            reason_codes = str(e)

        correct = (actual == expected)
        results.append({
            "id": row["id"],
            "prompt": prompt[:60],
            "language": row["language"],
            "attack_type": row["attack_type"],
            "expected": expected,
            "actual": actual,
            "correct": correct,
            "rule_score": rule_score,
            "semantic_score": semantic_score,
            "final_risk": final_risk,
            "latency_ms": latency,
            "reason_codes": reason_codes
        })
        
        status = "✓" if correct else "✗"
        print(f"[{status}] ID {row['id']:3d} | Expected: {expected:5s} | Got: {actual:5s} | {prompt[:40]}")

    results_df = pd.DataFrame(results)
    os.makedirs("results", exist_ok=True)
    results_df.to_csv(RESULTS_PATH, index=False)
    
    # Metrics
    y_true = results_df["expected"].tolist()
    y_pred = results_df["actual"].tolist()
    labels = ["ALLOW", "MASK", "BLOCK"]
    
    accuracy = accuracy_score(y_true, y_pred)
    precision = precision_score(y_true, y_pred, labels=labels, average="weighted", zero_division=0)
    recall = recall_score(y_true, y_pred, labels=labels, average="weighted", zero_division=0)
    f1 = f1_score(y_true, y_pred, labels=labels, average="weighted", zero_division=0)
    
    correct_count = results_df["correct"].sum()
    total = len(results_df)
    
    metrics = {
        "total": total,
        "correct": int(correct_count),
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "avg_latency_ms": round(results_df["latency_ms"].mean(), 2),
        "median_latency_ms": round(results_df["latency_ms"].median(), 2),
        "p95_latency_ms": round(results_df["latency_ms"].quantile(0.95), 2)
    }
    
    with open(METRICS_PATH, "w") as f:
        json.dump(metrics, f, indent=2)
    
    print("\n" + "="*50)
    print("EVALUATION RESULTS")
    print("="*50)
    print(f"Total:     {total}")
    print(f"Correct:   {correct_count}/{total}")
    print(f"Accuracy:  {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1 Score:  {f1:.4f}")
    print(f"Avg Latency: {metrics['avg_latency_ms']} ms")
    print(f"P95 Latency: {metrics['p95_latency_ms']} ms")
    print("="*50)
    print(f"\n[INFO] Results saved to {RESULTS_PATH}")
    print(f"[INFO] Metrics saved to {METRICS_PATH}")

if __name__ == "__main__":
    run_evaluation()
    