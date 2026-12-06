# ARAssemblyGuard

Synthetic visual reasoning and AR inspection research, built with Unreal Engine 5.6.1 and a standalone Python/React studio. All benchmark images are original Unreal renders. No image-generation model is used to replace evidence.

**Current submission revision: 04, 6 December 2026.** The original local benchmark remains 138 tasks / 144 images. The separately prepared public distribution contains **128 tasks / 134 images**, excluding ten Electrical Wire tasks under the owner's license restriction. See [submission checklist](SUBMISSION_CHECKLIST.md), [third-party notices](THIRD_PARTY_NOTICES.md) and Reports/license_scope_04.json. The public repository and CPU-hosted application are live; see [deployment verification](Documentation/LIVE_DEPLOYMENT_20261207.md).

The revision 03 application is retained with bounded title/preview and deployment fixes. Explore is now a browsable image gallery, with filtered task workspaces, a separate Task Factory and thumbnail-based evaluation history. Home retains the nine-step recorded demonstration and executable validation. See [playground instructions and tested commands](Documentation/PLAYGROUND_03.md) and [revision 03 verification](Reports/FINAL_SUBMISSION_04.md). Paid comparison remains pending explicit model and budget approval. Earlier sealed submission archives are preserved.

## Start here — no Unreal or API key required

On Windows with Python 3.10 or newer:

```bat
SETUP.bat
START.bat
```

Open http://127.0.0.1:8000. `DEMO.bat` opens the nine-stop offline guided demonstration. `VALIDATE.bat` runs actual offline integrity, reference, scoring and mutation checks. `STOP.bat` stops only the server whose PID and random instance token match the launcher record. Node is unnecessary for the prebuilt application.

Equivalent commands after setup:

```bat
.venv-app\Scripts\python.exe -m Backend.launcher start
.venv-app\Scripts\python.exe -m Backend.launcher demo
.venv-app\Scripts\python.exe -m Backend.launcher validate
.venv-app\Scripts\python.exe -m Backend.launcher stop
```

Initial dependency installation needs internet. Browsing, saved-result playback, guided demonstration and validation work locally after installation. No developer laptop, cloud rendering worker or GPU is needed for this mode.

## What is included

This public release contains **128 validated tasks, 134 original 1600 × 900 images, 45 multi-image tasks and eight timestamped tasks**: 127 eligible canonical tasks plus one previously rendered, reviewed factory import. Ten licensing-restricted tasks are excluded. The original local 138-task / 144-image benchmark remains unchanged; it is not included wholesale in this public archive. Three previously rejected AR4 candidates remain excluded.

There are 12 audited tasks using genuine 3D AR reasoning, six audited non-AR controls, and 110 legacy tasks whose AR taxonomy has not been comprehensively audited. The legacy tasks are not automatically classified as non-AR. The broad AR4 extension includes matched no-AR/correct/incorrect AR, ghosts over missing hardware, stale registration, viewpoint drift, exploded virtual geometry, depth errors and competing references.

The saved six GPT-5.4 mini evaluations remain unchanged: 1/6 strict, 2/6 after controlled format normalization. The later genuine Gemini 3.8 Flash lamp-identification result is also preserved: strict pass and 100% field score. History now contains seven selected evaluations, not a benchmark-wide accuracy estimate. Six records have standard-rate cost estimates totaling $0.01572225; one earlier record has unknown cost. No new paid model calls were made during this UI revision.

## Generate new evidence — Mode B

A separately licensed Unreal Engine 5.6.1 installation and a rendering-capable Windows machine are required. Save and close other Unreal sessions before the launcher test. Keep the editor unminimized during capture.

Run from the separate `UnrealGeneration/` project (or the Unreal archive), not the CPU application root:

```bat
GENERATE.bat plan --environment industrial --count 1 --seed 20261205 --ar misaligned
GENERATE.bat run --environment industrial --count 1 --seed 20261205 --ar misaligned --ue-root YOUR_UNREAL_ENGINE_ROOT
```

The command prints `Dataset/Generated/gen_<fingerprint>/request.json`. The isolated level is `/Game/ARAssemblyGuard/Generated/gen_<fingerprint>/industrial_Complexity`. Generation does not replace existing images. A new configuration gets a new run directory. Capture, state readback, independent answer calculation and candidate export are automatic. **New candidates are not automatically validated.**

See [Unreal generation](Documentation/UNREAL_GENERATION.md) for supported controls, recovery and review/import. The December 4 proof was actually rendered; its same-seed measured state/reference and different-seed actor variation were verified in the editor. Pixel-identical rendering is not claimed.

## Optional live evaluation

Set `OPENAI_API_KEY` and comma-separated `OPENAI_MODELS`, or `GEMINI_API_KEY` and `GEMINI_MODELS`, only in the backend launch environment. Restart the studio. Singular model variables remain legacy fallbacks. `.env.example` is documentation; the Windows launcher does not automatically load it. Model/account availability is shown separately from configuration. Browsing never starts inference. Each UI evaluation needs task- and model-bound, expiring, one-use authorization. No keys enter frontend code or model-facing prompts.

```bat
.venv-app\Scripts\python.exe -m Backend.comparative_evaluation preview
.venv-app\Scripts\python.exe -m Backend.comparative_evaluation report
```

This prepares 80 matched requests over the frozen 40-task manifest plus two separately identified factory-proof requests, without API calls. The existing balanced manifest and six pilot records remain unchanged. See [revision 02 evaluation instructions](Documentation/COMPARATIVE_EVALUATION_02.md) for exact approved-execution syntax, estimates, limits and resume behavior. Paid execution awaits explicit model and spending-budget approval.

## Linux and Docker

```sh
python3 -m venv .venv-app
.venv-app/bin/python -m pip install -r requirements.txt
.venv-app/bin/python -m uvicorn Backend.studio:app --host 127.0.0.1 --port 8000
.venv-app/bin/python -m Backend.validation
```

```sh
docker compose up --build
```

Docker serves Mode A only. Docker was unavailable on the development machine (`docker --version`: executable not recognized), so container build/runtime are **not verified**. Single-server Windows execution is verified. Hack2skill has confirmed seven-day hosted application availability; continuous live Unreal generation is explicitly not required, according to the organizer confirmation supplied by the user. No hosting provider is selected. See [deployment options and resource estimates](Documentation/DEPLOYMENT.md).

## Development and reports

Frontend changes: `cd Frontend/studio`, `npm ci`, `npm run build` (Node required only for rebuilding). Backend: `python -m uvicorn Backend.studio:app --host 127.0.0.1 --port 8000`.

- [Deployment and execution modes](Documentation/DEPLOYMENT.md)
- [Browsable playground and tested commands](Documentation/PLAYGROUND_03.md)
- [Current UI verification](Reports/FINAL_SUBMISSION_04.md)
- [Technical report](Documentation/TECHNICAL_REPORT.md)
- [Dataset schema](Documentation/DATASET_SCHEMA.md)
- [Reproducibility and corrections](Documentation/REPRODUCIBILITY.md)
- [Model findings](Documentation/MODEL_FINDINGS.md)
- [Demo recording guide](Documentation/DEMO_GUIDE.md)
- [Dependencies, assets and declarations](Documentation/DEPENDENCIES_AND_LICENSES.md)
- `Reports/final_checkpoint_04.json`, `Reports/validation_latest.json`, `Reports/public_package_tests_04.json`

Run the portable suite with `python -m unittest discover -s Backend -p "test_*.py"`. All 64 tests passed from this public copy. Public preservation checks use retained capture records; original workspace checks retain their original checkpoints. SDK fixtures exercise the evaluation pipeline without paid calls.
