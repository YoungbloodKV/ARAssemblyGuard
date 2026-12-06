
import json
import argparse
from pathlib import Path
from datetime import datetime

VERSION = "2.0"
MISSING = object()

UNORDERED_FIELDS = {
    "illuminated",
    "inactive",
    "illuminated_physical_lamps",
    "pressed",
    "released",
    "missing_components",
    "missing_fasteners",
    "missing_modules",
    "incorrectly_oriented",
    "installed",
    "removed",
    "corrected",
    "remaining",
    "faults",
    "not_verifiable",
    "always_illuminated",
    "always_inactive",
    "changing"
}

IGNORED_FIELDS = {
    "observations",
    "supporting_observation"
}


def same(expected, actual, field=""):
    if actual is MISSING:
        return False

    if isinstance(expected, bool) or isinstance(actual, bool):
        return (
            type(expected) == type(actual)
            and expected == actual
        )

    if isinstance(expected, str):
        return (
            isinstance(actual, str)
            and expected.strip().casefold()
            == actual.strip().casefold()
        )

    if isinstance(expected, dict):
        return (
            isinstance(actual, dict)
            and expected.keys() == actual.keys()
            and all(
                same(expected[k], actual[k], k)
                for k in expected
            )
        )

    if isinstance(expected, list):
        if not isinstance(actual, list):
            return False

        if len(expected) != len(actual):
            return False

        if field in UNORDERED_FIELDS:
            remaining = list(actual)

            for item in expected:
                match = next(
                    (
                        i for i, candidate in enumerate(remaining)
                        if same(item, candidate)
                    ),
                    None
                )

                if match is None:
                    return False

                remaining.pop(match)

            return True

        return all(
            same(e, a)
            for e, a in zip(expected, actual)
        )

    return expected == actual


def compare_fields(expected, actual, path="", field=""):
    results = {}

    if isinstance(expected, dict) and expected:
        for key, value in expected.items():
            child = f"{path}.{key}" if path else key

            actual_value = (
                actual.get(key, MISSING)
                if isinstance(actual, dict)
                else MISSING
            )

            results.update(
                compare_fields(
                    value,
                    actual_value,
                    child,
                    key
                )
            )

    else:
        results[path or "answer"] = same(
            expected,
            actual,
            field
        )

    return results


def fault_metrics(expected, predicted):
    remaining = list(predicted)
    true_positives = 0
    missed_faults = []

    for fault in expected:
        match = next(
            (
                i for i, item in enumerate(remaining)
                if same(fault, item)
            ),
            None
        )

        if match is None:
            missed_faults.append(fault)
        else:
            true_positives += 1
            remaining.pop(match)

    false_positives = len(remaining)
    false_negatives = len(missed_faults)

    precision_denominator = (
        true_positives + false_positives
    )

    recall_denominator = (
        true_positives + false_negatives
    )

    precision = (
        true_positives / precision_denominator
        if precision_denominator else None
    )

    recall = (
        true_positives / recall_denominator
        if recall_denominator else None
    )

    f1_denominator = (
        2 * true_positives
        + false_positives
        + false_negatives
    )

    f1 = (
        2 * true_positives / f1_denominator
        if f1_denominator else None
    )

    return {
        "true_positives": true_positives,
        "false_positives": false_positives,
        "false_negatives": false_negatives,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "missed_faults": missed_faults,
        "unexpected_faults": remaining
    }


def score(reference, prediction):
    clean_prediction = {
        k: v for k, v in prediction.items()
        if k not in IGNORED_FIELDS
    }

    top_level = {
        key: same(
            expected,
            clean_prediction.get(key, MISSING),
            key
        )
        for key, expected in reference.items()
    }

    detailed = compare_fields(
        reference,
        clean_prediction
    )

    correct_fields = sum(detailed.values())
    total_fields = len(detailed)

    missing_fields = sorted(
        set(reference) - set(clean_prediction)
    )

    unexpected_fields = sorted(
        set(clean_prediction) - set(reference)
    )

    result = {
        "scoring_version": VERSION,
        "correct": same(reference, clean_prediction),
        "field_results": top_level,
        "detailed_field_results": detailed,
        "correct_fields": correct_fields,
        "total_fields": total_fields,
        "field_accuracy": (
            correct_fields / total_fields
            if total_fields else None
        ),
        "top_level_accuracy": (
            sum(top_level.values()) / len(top_level)
            if top_level else None
        ),
        "missing_fields": missing_fields,
        "unexpected_fields": unexpected_fields,
        "incorrect_fields": [
            key for key, correct in detailed.items()
            if not correct
        ]
    }

    if (
        isinstance(reference.get("faults"), list)
        and isinstance(clean_prediction.get("faults"), list)
    ):
        result["fault_metrics"] = fault_metrics(
            reference["faults"],
            clean_prediction["faults"]
        )

    return result


def self_test():
    reference = {
        "rules_satisfied": {
            "R1": True,
            "R2": True
        },
        "all_satisfied": True
    }

    prediction = {
        "rules_satisfied": {
            "R1": True,
            "R2": False
        },
        "all_satisfied": False
    }

    result = score(reference, prediction)

    assert result["correct"] is False
    assert result["correct_fields"] == 1
    assert result["total_fields"] == 3

    assert same(
        ["L01", "L03"],
        ["L03", "L01"],
        "illuminated"
    )

    assert not same(
        [True, False],
        [False, True],
        "ordered_states"
    )

    assert not same(True, 1)
    assert not same(None, MISSING)

    metrics = fault_metrics(
        ["A07", "A08"],
        ["A07", "A09"]
    )

    assert metrics["true_positives"] == 1
    assert metrics["false_positives"] == 1
    assert metrics["false_negatives"] == 1

    print(json.dumps(result, indent=2))
    print("\nAll scoring tests passed.")


def rescore_history():
    root = Path(__file__).resolve().parents[1]
    source = root / "Results" / "ai_evaluations.jsonl"

    if not source.exists():
        print("No previous AI evaluations found.")
        return

    stamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    destination = source.parent / (
        f"rescored_{stamp}.jsonl"
    )

    count = 0
    skipped = 0

    with source.open("r", encoding="utf-8") as src:
        with destination.open("x", encoding="utf-8") as dst:

            for line in src:
                if not line.strip():
                    continue

                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    skipped += 1
                    continue

                if (
                    record.get("status") != "completed"
                    or not isinstance(record.get("reference"), dict)
                    or not isinstance(record.get("prediction"), dict)
                ):
                    skipped += 1
                    dst.write(json.dumps(record) + "\n")
                    continue

                record["previous_score"] = record.get("score")

                record["score"] = score(
                    record["reference"],
                    record["prediction"]
                )

                dst.write(json.dumps(record) + "\n")
                count += 1

    print(f"Rescored evaluations: {count}")
    print(f"Skipped or unscored records: {skipped}")
    print(f"Saved to: {destination}")
    print("Original results remain unchanged.")
    print("No API requests were made.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--rescore",
        action="store_true"
    )

    args = parser.parse_args()

    self_test()

    if args.rescore:
        rescore_history()
