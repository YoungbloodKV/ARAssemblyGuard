# Unreal Task Factory

## Supported bounded entry point

`Scripts/task_factory.py` consolidates three existing procedural environments: `industrial`, `gear` (landing-gear-like fixture, **not a gearbox**), and `aviation`. Count is bounded to 1–4 tasks, usually three captures per task. Seed is an integer 0–4294967295.

Options:

| Parameter | Values | Scope |
|---|---|---|
| `--fault` | none, missing | Missing physical A07 or TOP_BRACKET; not aviation gauges |
| `--ar` | mixed, misaligned, rotated, scaled | Matched no-AR / registered / varied-AR geometry; seeded displacement, angle or scale |
| `--view` | front, left, right, top_down, bottom_up, elevated_side, low | Actual camera transforms; answerability still requires review |
| `--lighting` | normal, glare, side, flashlight | Physical states remain independently controlled |
| `--occlusion` | none, clear, opaque | Deliberate visibility changes may make a registration question unanswerable; do not publish it automatically |
| `--sequence` | none, left_centre_right, drift | Three ordered views; drift uses camera-dependent virtual displacement |
| `--no-background`, `--foreground` | flags | Environment-specific dressing and an independent foreground object |

Existing AR4 source scripts additionally implement PCB controls, exploded assemblies and depth-test faults. They remain available, but are not falsely advertised as options of this narrower consolidated CLI. The studio's advanced configuration export is a draft design tool, not live generation.

## Rendering, reset and resume

The launcher enables Python/Editor Scripting plugins for that process without editing project settings. It runs a deferred bootstrap after asset loading, then uses Slate callbacks for settling, asynchronous screenshots and file-stability checks. Images are saved at 1600 × 900. Active actor, light, virtual and camera states are checked during capture. Every frame resets to baseline; the isolated level is saved. Hash-valid completed frames are reused on resume.

```bat
GENERATE.bat resume --request Dataset/Generated/gen_<id>/request.json --ue-root YOUR_UNREAL_ENGINE_ROOT
```

If Unreal is already open, do not start another instance. In the editor Output Log's **Cmd** input:

```text
py "C:/absolute/project/Scripts/factory_unreal.py" "C:/absolute/project/Dataset/Generated/gen_<id>/request.json"
```

The run writes `runtime/execution.json`, `render_budget.json`, `records/`, a protected-file checkpoint, candidate model inputs and ground truth. A 15-minute launcher wait bounds unattended monitoring. The editor is not force-killed on timeout. A screenshot timeout needs an unminimized editor. An existing image without a valid capture record is not silently overwritten: inspect it and use a new seed/revision.

The first cold-launch proof exposed Windows nested-quote handling and was completed using the documented editor console. The launcher was corrected to use a deferred Python `runpy` command. The subsequent cold CLI cached-resume test actually passed, verifying three existing capture records with zero new captures. Its execution and preservation records are included in Evidence/Factory/runtime in the submission.

## Review and import

Inspect **every original full-resolution image** against the question and independently calculated candidate answer. In the generated `visual_review.json`, record a reviewer, change each reviewed task status to `pass`, and add concrete notes. Existing image and answer hashes must remain unchanged. Uncertain tasks stay pending or rejected.

```bat
GENERATE.bat publish --request Dataset/Generated/gen_<id>/request.json
STOP.bat
START.bat
```

Publication verifies hashes, actual capture records and recalculated answers, then creates an immutable `Dataset/Imports/gen_<id>` export and appends its manifest hash to `Dataset/imports.json`. The studio discovers only reviewed imports. The original 137-task export is never rewritten. Changing a published image requires a separate generation run and renewed review.

## Reproduction inputs and limitations

The submission's `Content` contains the actual asset-registry dependency closure for the supported factory: source working levels, project materials, and built-in mesh references. Engine meshes/fonts require the installed Unreal engine. `Saved/ARAssemblyGuard/Checkpoint/<environment>/inventory.json` supplies stable identifiers and connection rules. No external Fab download is required by this bounded factory.

The supplied workspace at resumption had no `Source` directory or `.uproject` Modules entry. No C++ source was removed or converted during integration. Existing project files and levels were preserved. The historical request described a C++ project, but missing source cannot be reconstructed from that description.

[Unreal 5.6 Python documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python?application_version=5.6) describes full-editor scripting and startup readiness. Ordinary one-shot `ExecutePythonScript` exits after execution, so this asynchronous workflow uses a deferred callback rather than a blocking Python sleep.

## Clickable generation

Set `AAG_ENABLE_GENERATION=1` and `UE_ROOT` on a compatible Windows backend, then restart Studio. The Execution modes panel supports plan preview and a bounded actual worker job, with visible pending-review status. Hosted execution also requires an operator token. See DEPLOYMENT.md for mode detection, configuration and cloud limitations.
