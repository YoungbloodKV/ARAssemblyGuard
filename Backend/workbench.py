
import json
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "Dataset"
RESULTS = ROOT / "Results"
RESULTS.mkdir(exist_ok=True)

app = FastAPI(title="ARAssemblyGuard")

STAGES = ["Stage6A", "Stage6B", "Stage6C", "Stage6D"]

TASKS = {}
WARNINGS = []

UNORDERED = {
    "illuminated", "inactive",
    "illuminated_physical_lamps",
    "pressed", "released",
    "missing_components", "missing_fasteners",
    "missing_modules", "incorrectly_oriented",
    "installed", "removed", "faults",
    "not_verifiable", "always_illuminated",
    "always_inactive", "changing"
}


def read_json(path):
    return json.loads(
        path.read_text(encoding="utf-8-sig")
    )


def discover_tasks():
    TASKS.clear()
    WARNINGS.clear()

    for stage in STAGES:
        folder = DATASET / stage

        try:
            inputs = read_json(folder / "model_inputs.json")
            manifest = read_json(folder / "manifest.json")

            inventory = manifest.get(
                "task_inventory",
                manifest.get("inventory", [])
            )

            references = {
                x["task_id"]: x
                for x in inventory
                if x.get("status") == "validated"
            }

            for item in inputs:
                tid = item["task_id"]
                ref = references.get(tid)

                if not ref or "reference_answer" not in ref:
                    continue

                paths = [
                    (folder / p).resolve()
                    for p in item["images"]
                ]

                if not paths or not all(
                    p.is_file()
                    and p.is_relative_to(folder.resolve())
                    for p in paths
                ):
                    WARNINGS.append(
                        f"Missing or invalid images: {tid}"
                    )
                    continue

                uid = f"{stage}:{tid}"

                TASKS[uid] = {
                    "id": uid,
                    "stage": stage,
                    "family": ref["family"],
                    "question": item["question"],
                    "rules": item.get("fictional_rules", ""),
                    "format": item.get(
                        "required_response_format", {}
                    ),
                    "difficulty": ref.get("difficulty"),
                    "timestamps": item.get("timestamps_ms", []),
                    "paths": paths,
                    "reference": ref["reference_answer"]
                }

        except (OSError, ValueError, KeyError, TypeError) as e:
            WARNINGS.append(f"{stage}: {e}")


def get_task(uid):
    if uid not in TASKS:
        raise HTTPException(404, "Unknown task")
    return TASKS[uid]


def public_task(task):
    return {
        k: v for k, v in task.items()
        if k not in {"paths", "reference"}
    } | {
        "image_count": len(task["paths"])
    }


def normalize(value, field=""):
    if isinstance(value, str):
        return value.strip().casefold()

    if isinstance(value, dict):
        return {
            k: normalize(v, k)
            for k, v in value.items()
        }

    if isinstance(value, list):
        values = [normalize(v) for v in value]

        if field in UNORDERED:
            return sorted(
                values,
                key=lambda x: json.dumps(x, sort_keys=True)
            )

        return values

    return value


def equal(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) == type(b) and a == b

    if isinstance(a, dict):
        return (
            isinstance(b, dict)
            and a.keys() == b.keys()
            and all(equal(a[k], b[k]) for k in a)
        )

    if isinstance(a, list):
        return (
            isinstance(b, list)
            and len(a) == len(b)
            and all(equal(x, y) for x, y in zip(a, b))
        )

    return a == b


def score(reference, prediction):
    fields = {
        k: (
            k in prediction
            and equal(
                normalize(v, k),
                normalize(prediction[k], k)
            )
        )
        for k, v in reference.items()
    }

    extras = set(prediction) - set(reference) - {
        "observations", "supporting_observation"
    }

    return {
        "correct": all(fields.values()) and not extras,
        "field_results": fields,
        "unexpected_fields": sorted(extras),
        "field_accuracy": (
            sum(fields.values()) / len(fields)
            if fields else 0
        )
    }


class Prediction(BaseModel):
    prediction: dict


@app.get("/api/refresh")
def refresh():
    discover_tasks()
    return {"loaded": len(TASKS), "warnings": WARNINGS}


@app.get("/api/stats")
def stats():
    tasks = list(TASKS.values())

    return {
        "tasks": len(tasks),
        "stages": dict(
            Counter(t["stage"] for t in tasks)
        ),
        "single_image": sum(
            len(t["paths"]) == 1 for t in tasks
        ),
        "multi_image": sum(
            len(t["paths"]) > 1 for t in tasks
        ),
        "temporal": sum(
            any(x is not None for x in t["timestamps"])
            for t in tasks
        ),
        "warnings": WARNINGS
    }


@app.get("/api/tasks")
def tasks():
    return [public_task(t) for t in TASKS.values()]


@app.get("/api/tasks/{uid}/images/{index}")
def get_image(uid: str, index: int):
    task = get_task(uid)

    if index < 0 or index >= len(task["paths"]):
        raise HTTPException(404, "Unknown image")

    return FileResponse(task["paths"][index])


@app.get("/api/tasks/{uid}/reference")
def reference(uid: str):
    return get_task(uid)["reference"]


@app.post("/api/tasks/{uid}/score")
def evaluate(uid: str, body: Prediction):
    task = get_task(uid)
    result = score(task["reference"], body.prediction)

    record = {
        "source": "manual_prediction",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "task_id": uid,
        "prediction": body.prediction,
        "reference": task["reference"],
        "score": result
    }

    with (RESULTS / "manual_evaluations.jsonl").open(
        "a", encoding="utf-8"
    ) as file:
        file.write(json.dumps(record) + "\n")

    return result


@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE


discover_tasks()

PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARAssemblyGuard</title>

<style>
* { box-sizing: border-box; }
body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #101417;
    color: #e1e5e8;
}
header {
    padding: 22px 30px;
    border-bottom: 1px solid #30373d;
    background: #171d22;
}
h1 { margin: 0; font-size: 24px; }
h2 { font-size: 18px; }
small, .muted { color: #9ca9b3; }
.layout {
    display: grid;
    grid-template-columns: 260px minmax(0,1fr);
    min-height: 90vh;
}
aside {
    padding: 20px;
    background: #171d22;
    border-right: 1px solid #30373d;
}
main { padding: 24px; min-width: 0; }
.metrics {
    display: grid;
    grid-template-columns: repeat(4,1fr);
    gap: 14px;
    margin-bottom: 24px;
}
.panel {
    padding: 18px;
    background: #1a2025;
    border: 1px solid #303940;
    border-radius: 8px;
}
.metric {
    font-size: 30px;
    margin-top: 12px;
}
.workbench {
    display: grid;
    grid-template-columns: minmax(0,1.6fr) minmax(0,1fr);
    gap: 16px;
}
button, select, input, textarea {
    background: #252d34;
    color: #e1e5e8;
    border: 1px solid #46515a;
    padding: 10px;
    border-radius: 5px;
    font: inherit;
}
button { cursor: pointer; }
button:hover { background: #34424c; }
select, input, textarea { width: 100%; }
textarea {
    min-height: 135px;
    font-family: monospace;
}
.primary { background: #315c69; }
.task {
    display: block;
    width: 100%;
    text-align: left;
    margin-bottom: 5px;
}
.task.active { border-color: #75b8c5; }
#taskList {
    margin-top: 14px;
    max-height: 68vh;
    overflow-y: auto;
}
#evidence {
    width: 100%;
    display: none;
    cursor: zoom-in;
    background: #080b0d;
}
.toolbar {
    display: flex;
    gap: 8px;
    align-items: center;
    flex-wrap: wrap;
    margin: 14px 0;
}
pre {
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    font-size: 13px;
}
#question {
    line-height: 1.65;
}
#warning {
    white-space: pre-wrap;
    color: #dabf82;
    font-size: 12px;
}
@media(max-width: 900px) {
    .layout, .workbench { grid-template-columns: 1fr; }
    .metrics { grid-template-columns: repeat(2,1fr); }
    #taskList { max-height: 250px; }
}
</style>
</head>
<body>

<header>
    <h1>ARAssemblyGuard</h1>
    <small>Visual Intelligence Research Workbench</small>
</header>

<div class="layout">
<aside>
    <h2>Dataset Explorer</h2>

    <input id="search" placeholder="Search task family">

    <br><br>

    <select id="stage">
        <option value="">All stages</option>
        <option>Stage6A</option>
        <option>Stage6B</option>
        <option>Stage6C</option>
        <option>Stage6D</option>
    </select>

    <br><br>

    <button onclick="refresh()">Refresh dataset</button>
    <div id="taskList"></div>
</aside>

<main>
    <div class="metrics">
        <div class="panel">
            <small>Loaded tasks</small>
            <div class="metric" id="total">—</div>
        </div>

        <div class="panel">
            <small>Single image</small>
            <div class="metric" id="single">—</div>
        </div>

        <div class="panel">
            <small>Multi-image</small>
            <div class="metric" id="multi">—</div>
        </div>

        <div class="panel">
            <small>Timestamped tasks</small>
            <div class="metric" id="temporal">—</div>
        </div>
    </div>

    <div class="workbench">
        <section class="panel">
            <h2>Visual Evidence Inspector</h2>
            <p id="taskTitle" class="muted">
                Select a benchmark task.
            </p>

            <img id="evidence" alt="Benchmark evidence">

            <div class="toolbar">
                <button onclick="step(-1)">Previous</button>
                <button onclick="step(1)">Next</button>
                <button onclick="togglePlay()">Play / Pause</button>
                <span id="frameLabel" class="muted"></span>
            </div>

            <p class="muted">
                Click the image to view its original resolution.
            </p>
        </section>

        <section class="panel">
            <h2>Inspection Task</h2>
            <p id="question">No task selected.</p>

            <small>Fictional operating rules</small>
            <p id="rules"></p>

            <small>Required answer format</small>
            <pre id="format"></pre>

            <h2>Manual Prediction</h2>

            <textarea id="prediction"
                placeholder='Enter a JSON prediction'></textarea>

            <div class="toolbar">
                <button class="primary" onclick="evaluate()">
                    Score prediction
                </button>
                <button onclick="reveal()">
                    Reference answer
                </button>
            </div>

            <pre id="result"></pre>
            <pre id="reference"></pre>
        </section>
    </div>

    <p id="warning"></p>
</main>
</div>

<script>
let tasks = [];
let selected = null;
let frame = 0;
let timer = null;

const el = id => document.getElementById(id);

async function api(url, options) {
    const response = await fetch(url, options);
    const data = await response.json();
    if (!response.ok) {
        throw new Error(JSON.stringify(data.detail));
    }
    return data;
}

function renderList() {
    const stage = el("stage").value;
    const query = el("search").value.toLowerCase();

    el("taskList").replaceChildren();

    tasks.filter(t =>
        (!stage || t.stage === stage)
        && (t.family.toLowerCase().includes(query)
            || t.question.toLowerCase().includes(query))
    ).forEach(t => {
        const button = document.createElement("button");
        button.className = "task";
        if (selected && selected.id === t.id)
            button.classList.add("active");

        button.textContent =
            `${t.family} · ${t.image_count} image(s)`;

        button.onclick = () => selectTask(t);
        el("taskList").appendChild(button);
    });
}

function selectTask(task) {
    clearInterval(timer);
    timer = null;
    selected = task;
    frame = 0;

    el("taskTitle").textContent =
        `${task.family} | Difficulty ${task.difficulty ?? "—"}`;

    el("question").textContent = task.question;
    el("rules").textContent = task.rules || "None specified.";
    el("format").textContent =
        JSON.stringify(task.format, null, 2);

    el("prediction").value = "";
    el("reference").textContent = "";
    el("result").textContent = "";

    showFrame();
    renderList();
}

function showFrame() {
    if (!selected) return;

    const url =
        `/api/tasks/${encodeURIComponent(selected.id)}/images/${frame}`;

    el("evidence").src = url;
    el("evidence").style.display = "block";
    el("evidence").onclick = () => window.open(url, "_blank");

    const time = selected.timestamps[frame];
    const stamp = time == null ? "" : ` · ${time} ms`;

    el("frameLabel").textContent =
        `${frame + 1} / ${selected.image_count}${stamp}`;
}

function step(direction) {
    if (!selected) return;

    frame = (
        frame + direction + selected.image_count
    ) % selected.image_count;

    showFrame();
}

function togglePlay() {
    if (!selected || selected.image_count < 2) return;

    if (timer) {
        clearInterval(timer);
        timer = null;
    } else {
        timer = setInterval(() => step(1), 800);
    }
}

async function reveal() {
    if (!selected) return;
    const uid = selected.id;

    try {
        const data = await api(
            `/api/tasks/${encodeURIComponent(uid)}/reference`
        );

        if (selected.id === uid)
            el("reference").textContent =
                "RESEARCHER REFERENCE\\n" +
                JSON.stringify(data, null, 2);
    } catch (error) {
        el("result").textContent = error.message;
    }
}

async function evaluate() {
    if (!selected) return;
    const uid = selected.id;

    try {
        const prediction = JSON.parse(
            el("prediction").value
        );

        const result = await api(
            `/api/tasks/${encodeURIComponent(uid)}/score`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({prediction})
            }
        );

        if (selected.id === uid)
            el("result").textContent =
                "MANUAL SCORE\\n" +
                JSON.stringify(result, null, 2);
    } catch (error) {
        el("result").textContent = error.message;
    }
}

async function refresh() {
    try {
        clearInterval(timer);
        timer = null;

        await api("/api/refresh");

        const stats = await api("/api/stats");
        tasks = await api("/api/tasks");

        el("total").textContent = stats.tasks;
        el("single").textContent = stats.single_image;
        el("multi").textContent = stats.multi_image;
        el("temporal").textContent = stats.temporal;
        el("warning").textContent = stats.warnings.join("\\n");

        if (tasks.length) {
            selectTask(tasks.find(
                t => selected && t.id === selected.id
            ) || tasks[0]);
        } else {
            selected = null;
            el("evidence").style.display = "none";
            el("question").textContent = "No valid tasks loaded.";
            el("taskTitle").textContent = "";
            el("rules").textContent = "";
            el("format").textContent = "";
            el("reference").textContent = "";
            el("result").textContent = "";
            el("frameLabel").textContent = "";
        }
        renderList();
    } catch (error) {
        el("warning").textContent = error.message;
    }
}

el("search").oninput = renderList;
el("stage").onchange = renderList;

refresh();
</script>

</body>
</html>
"""
