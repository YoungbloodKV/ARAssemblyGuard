
import os
import json
import time
import uuid
import base64
import argparse
from datetime import datetime, timezone

from Backend import workbench as wb
from Backend import ai_workbench as ai
from Backend.scoring import score

MODEL = "gpt-5.4-mini"

INPUT_RATE = 0.75
CACHED_INPUT_RATE = 0.075
OUTPUT_RATE = 4.50

PILOT = [
    "OPT_006",
    "OPT_012",
    "CMP_013",
    "MEC_009",
    "TMP_020"
]


def estimate_cost(usage):
    if usage is None:
        return None

    input_tokens = usage.input_tokens
    output_tokens = usage.output_tokens

    details = getattr(
        usage, "input_tokens_details", None
    )

    cached = getattr(details, "cached_tokens", 0) or 0

    return (
        (input_tokens - cached) * INPUT_RATE
        + cached * CACHED_INPUT_RATE
        + output_tokens * OUTPUT_RATE
    ) / 1_000_000


def evaluate(client, task):
    record = {
        "run_id": uuid.uuid4().hex,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "source": "actual_model_evaluation",
        "provider": "openai",
        "model": MODEL,
        "task_id": task["id"],
        "stage": task["stage"],
        "family": task["family"],
        "difficulty": task["difficulty"],
        "image_count": len(task["paths"])
    }

    content = [{
        "type": "input_text",
        "text": ai.build_prompt(task)
    }]

    for index, path in enumerate(task["paths"]):
        encoded = base64.b64encode(
            path.read_bytes()
        ).decode("utf-8")

        content.extend([
            {
                "type": "input_text",
                "text": ai.image_label(task, index)
            },
            {
                "type": "input_image",
                "image_url": (
                    f"data:{ai.get_mime(path)};"
                    f"base64,{encoded}"
                ),
                "detail": "high"
            }
        ])

    started = time.perf_counter()

    try:
        response = client.responses.create(
            model=MODEL,
            input=[{
                "role": "user",
                "content": content
            }],
            max_output_tokens=2000,
            store=False
        )

    except Exception as error:
        record["status"] = "api_error"
        record["error_type"] = type(error).__name__
        record["estimated_cost_usd"] = None

    else:
        usage = response.usage

        record["usage"] = (
            usage.model_dump() if usage else None
        )

        record["estimated_cost_usd"] = estimate_cost(
            usage
        )

        raw = response.output_text or ""
        record["raw_prediction"] = raw

        if response.status != "completed":
            record["status"] = "incomplete_response"

        else:
            try:
                prediction = ai.parse_prediction(raw)

                record.update({
                    "status": "completed",
                    "prediction": prediction,
                    "reference": task["reference"],
                    "score": score(
                        task["reference"],
                        prediction
                    )
                })

            except Exception as error:
                record["status"] = "invalid_response"
                record["error_type"] = type(error).__name__

    record["latency_seconds"] = round(
        time.perf_counter() - started, 3
    )

    ai.save_result(record)

    return record


def completed_tasks():
    path = wb.RESULTS / "ai_evaluations.jsonl"

    if not path.exists():
        return set()

    completed = set()

    for line in path.read_text(
        encoding="utf-8"
    ).splitlines():
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue

        if (
            record.get("model") == MODEL
            and record.get("status") == "completed"
        ):
            completed.add(record.get("task_id"))

    return completed


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--execute",
        action="store_true"
    )

    parser.add_argument(
        "--budget",
        type=float,
        default=0.10
    )

    args = parser.parse_args()

    if not 0 < args.budget <= 0.50:
        parser.error("Budget must be above $0 and at most $0.50")

    completed = completed_tasks()

    tasks = [
        task for family in PILOT
        for task in wb.TASKS.values()
        if task["family"] == family
        and task["id"] not in completed
    ][:5]

    print("\nARAssemblyGuard Evaluation Pilot")
    print("Model:", MODEL)

    for task in tasks:
        print(
            task["family"],
            "| Images:", len(task["paths"])
        )

    print("Pending requests:", len(tasks))
    print("Soft spending limit:", args.budget)

    if not args.execute:
        print("Preview only. No API requests made.")
        return

    if not os.getenv("OPENAI_API_KEY"):
        parser.error("OpenAI API key not configured")

    from openai import OpenAI

    client = OpenAI(
        timeout=90,
        max_retries=0
    )

    spent = 0
    correct = 0
    scored = 0
    attempted = 0

    for task in tasks:
        if spent >= args.budget:
            print("Spending threshold reached.")
            break

        attempted += 1

        print("\nEvaluating:", task["family"])

        result = evaluate(client, task)

        cost = result.get("estimated_cost_usd")

        if result["status"] == "completed":
            scored += 1
            correct += int(result["score"]["correct"])

            print("Correct:", result["score"]["correct"])
            print(
                "Field accuracy:",
                result["score"]["field_accuracy"]
            )

        print("Status:", result["status"])

        if cost is None:
            print("Cost unavailable. Stopping pilot.")
            break

        spent += cost

        print("Request cost:", round(cost, 6))
        print("Total estimated cost:", round(spent, 6))

    print("\nPILOT SUMMARY")
    print("Attempted:", attempted)
    print("Scored:", scored)
    print("Correct:", correct)

    if scored:
        print("Accuracy:", correct / scored)

    if attempted:
        print("Coverage:", scored / attempted)

    print("Estimated expenditure:", round(spent, 6))


if __name__ == "__main__":
    main()
