

import json
from pathlib import Path
from Backend.scoring import score

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Results" / "ai_evaluations.jsonl"
OUTPUT = ROOT / "Results" / "evaluation_audit.json"


def normalize_prediction(prediction):
    allowed_wrapper_keys = {
        "type",
        "fields",
        "observations",
        "supporting_observation"
    }

    if (
        prediction.get("type") == "JSON object"
        and isinstance(prediction.get("fields"), dict)
        and set(prediction).issubset(allowed_wrapper_keys)
    ):
        return dict(prediction["fields"]), True

    return dict(prediction), False


def audit():
    records = []

    for line in SOURCE.read_text(
        encoding="utf-8"
    ).splitlines():

        if not line.strip():
            continue

        record = json.loads(line)

        if record.get("status") != "completed":
            continue

        prediction = record["prediction"]
        reference = record["reference"]

        normalized, changed = normalize_prediction(
            prediction
        )

        strict_score = score(reference, prediction)
        normalized_score = score(reference, normalized)

        item = {
            "family": record["family"],
            "task_id": record["task_id"],
            "model": record["model"],
            "raw_prediction": prediction,
            "normalized_prediction": normalized,
            "reference": reference,
            "format_normalized": changed,
            "strict_score": strict_score,
            "normalized_score": normalized_score,
            "latency_seconds": record.get(
                "latency_seconds"
            ),
            "estimated_cost_usd": record.get(
                "estimated_cost_usd"
            )
        }

        if changed and normalized_score["correct"]:
            item["audit_category"] = (
                "response_format_mismatch"
            )
        elif strict_score["correct"]:
            item["audit_category"] = "passed"
        else:
            item["audit_category"] = (
                "requires_failure_review"
            )

        records.append(item)

    count = len(records)

    strict_correct = sum(
        r["strict_score"]["correct"]
        for r in records
    )

    normalized_correct = sum(
        r["normalized_score"]["correct"]
        for r in records
    )

    summary = {
        "evaluated": count,
        "strict_correct": strict_correct,
        "normalized_correct": normalized_correct,
        "strict_accuracy": (
            strict_correct / count if count else None
        ),
        "normalized_accuracy": (
            normalized_correct / count if count else None
        )
    }

    OUTPUT.write_text(
        json.dumps(
            {
                "summary": summary,
                "evaluations": records
            },
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print(json.dumps(summary, indent=2))
    print("Saved:", OUTPUT)
    print("Original predictions preserved.")
    print("No API requests made.")


if __name__ == "__main__":
    audit()
