
import os
import json
import time
import base64
import mimetypes
import uuid

from datetime import datetime, timezone
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel

from Backend import workbench as wb
from Backend.scoring import score





wb.score = score


app = wb.app


class AIRequest(BaseModel):
    provider: Literal["openai", "gemini"]
    authorize_request: bool = False


def get_model_config(provider):
    prefix = provider.upper()

    return (
        os.getenv(f"{prefix}_API_KEY"),
        os.getenv(f"{prefix}_MODEL")
    )


def build_prompt(task):
    response_format = task["format"]

    return (
        "You are performing a synthetic visual reasoning test.\n"
        "Inspect only the supplied images.\n"
        "Distinguish physical objects from virtual AR content.\n"
        "Do not assume AR guidance is correct.\n"
        "Do not guess hidden evidence.\n"
        "Apply only the supplied fictional rules.\n\n"

        f"Question: {task['question']}\n\n"
        f"Rules: {task['rules']}\n\n"

        "Return exactly one JSON object.\n"
        "Place the requested answer fields directly "
        "at the top level of the JSON object.\n"
        "Do not wrap your answers inside a 'fields' object.\n"
        "Do not reproduce the response format description.\n"
        "Do not include a 'type' field.\n\n"

        "Required answer fields:\n"
        f"{response_format.get('fields', '')}\n\n"

        "Include a short supporting visual observation "
        "under the observations field."
    )


def image_label(task, index):
    label = f"Image {index + 1}"
    timestamps = task["timestamps"]

    if index < len(timestamps):
        if timestamps[index] is not None:
            label += f" | {timestamps[index]} ms"

    return label


def get_mime(path):
    return mimetypes.guess_type(str(path))[0] or "image/png"


def predict_openai(task, key, model):
    from openai import OpenAI

    client = OpenAI(
        api_key=key,
        timeout=90,
        max_retries=0
    )

    content = [{
        "type": "input_text",
        "text": build_prompt(task)
    }]

    for index, path in enumerate(task["paths"]):
        encoded = base64.b64encode(
            path.read_bytes()
        ).decode("utf-8")

        content.extend([
            {
                "type": "input_text",
                "text": image_label(task, index)
            },
            {
                "type": "input_image",
                "image_url": (
                    f"data:{get_mime(path)};base64,{encoded}"
                ),
                "detail": "high"
            }
        ])

    response = client.responses.create(
        model=model,
        input=[{
            "role": "user",
            "content": content
        }],
        max_output_tokens=2000,
        store=False
    )

    return response.output_text or ""


def predict_gemini(task, key, model):
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=key)

    content = [build_prompt(task)]

    for index, path in enumerate(task["paths"]):
        content.append(image_label(task, index))

        content.append(
            types.Part.from_bytes(
                data=path.read_bytes(),
                mime_type=get_mime(path)
            )
        )

    response = client.models.generate_content(
        model=model,
        contents=content,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            max_output_tokens=2000
        )
    )

    return response.text or ""


def parse_prediction(raw):
    text = raw.strip()

    if text.startswith("```"):
        lines = text.splitlines()

        if lines[-1].strip() == "```":
            text = "\n".join(lines[1:-1])

    prediction = json.loads(text)

    if not isinstance(prediction, dict):
        raise ValueError("Expected a JSON object")

    return prediction


def save_result(record):
    wb.RESULTS.mkdir(exist_ok=True)

    path = wb.RESULTS / "ai_evaluations.jsonl"

    with path.open("a", encoding="utf-8") as file:
        file.write(
            json.dumps(record, ensure_ascii=False) + "\n"
        )


@app.get("/api/ai/providers")
def providers():
    output = {}

    for provider in ["openai", "gemini"]:
        key, model = get_model_config(provider)

        output[provider] = {
            "configured": bool(key and model),
            "model": model or None
        }

    return output


@app.post("/api/ai/evaluate/{uid}")
def evaluate_ai(uid: str, body: AIRequest):
    if not body.authorize_request:
        raise HTTPException(
            400,
            "Explicit API usage authorization required."
        )

    task = wb.get_task(uid)
    key, model = get_model_config(body.provider)

    if not key or not model:
        raise HTTPException(
            400,
            f"{body.provider} API key or model not configured."
        )

    record = {
        "run_id": uuid.uuid4().hex,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "source": "actual_model_evaluation",
        "provider": body.provider,
        "model": model,
        "task_id": uid,
        "stage": task["stage"],
        "family": task["family"],
        "difficulty": task["difficulty"],
        "image_count": len(task["paths"])
    }

    started = time.perf_counter()

    try:
        if body.provider == "openai":
            raw = predict_openai(task, key, model)
        else:
            raw = predict_gemini(task, key, model)

        record["raw_prediction"] = raw

        try:
            prediction = parse_prediction(raw)
        except (ValueError, TypeError):
            record["status"] = "invalid_response"
        else:
            record.update({
                "status": "completed",
                "prediction": prediction,
                "reference": task["reference"],
                "score": wb.score(
                    task["reference"],
                    prediction
                )
            })

    except Exception as error:
        record.update({
            "status": "api_error",
            "error_type": type(error).__name__
        })

    record["latency_seconds"] = round(
        time.perf_counter() - started, 3
    )

    save_result(record)

    return record


@app.get("/api/ai/results")
def ai_results():
    path = wb.RESULTS / "ai_evaluations.jsonl"

    if not path.exists():
        return []

    return [
        json.loads(line)
        for line in path.read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip()
    ]


AI_PANEL = """
<h2>AI Model Evaluation</h2>

<select id="aiProvider">
    <option value="openai">OpenAI</option>
    <option value="gemini">Gemini</option>
</select>

<p id="providerStatus" class="muted"></p>

<button class="primary" id="runAIButton"
        onclick="runAI()">
    Evaluate selected task
</button>

<pre id="aiResult"></pre>

<hr style="border-color:#303940">
"""


AI_SCRIPT = r"""
async function checkProvider() {
    try {
        const configs = await api("/api/ai/providers");
        const provider = el("aiProvider").value;
        const config = configs[provider];

        el("providerStatus").textContent =
            config.configured
                ? "Configured: " + config.model
                : "API key or model not configured.";

        el("runAIButton").disabled = !config.configured;

    } catch(error) {
        el("providerStatus").textContent = error.message;
    }
}

async function runAI() {
    if (!selected) {
        alert("Select a benchmark task first.");
        return;
    }

    if (!confirm(
        "Send the selected images and question to the " +
        "chosen AI provider? API charges may apply."
    )) return;

    const uid = selected.id;
    const provider = el("aiProvider").value;
    const button = el("runAIButton");

    button.disabled = true;

    el("aiResult").textContent =
        "Evaluating " + selected.family + "...";

    try {
        const result = await api(
            "/api/ai/evaluate/" + encodeURIComponent(uid),
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    provider: provider,
                    authorize_request: true
                })
            }
        );

        if (selected && selected.id === uid) {
            el("aiResult").textContent =
                JSON.stringify(result, null, 2);
        } else {
            el("aiResult").textContent =
                "Previous task evaluation saved to Results.";
        }

    } catch(error) {
        el("aiResult").textContent = error.message;
    } finally {
        await checkProvider();
    }
}

const originalSelectTask = selectTask;

selectTask = function(task) {
    originalSelectTask(task);
    el("aiResult").textContent = "";
};

el("aiProvider").onchange = checkProvider;

checkProvider();
"""


# Extend the existing interface without replacing workbench.py.

wb.PAGE = wb.PAGE.replace(
    "<h2>Manual Prediction</h2>",
    AI_PANEL + "<h2>Manual Prediction</h2>",
    1
)

wb.PAGE = wb.PAGE.replace(
    "</script>",
    AI_SCRIPT + "\n</script>",
    1
)
