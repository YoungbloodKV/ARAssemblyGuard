# Live deployment — 7 December 2026

Application: https://arassemblyguard.34.47.220.44.sslip.io

Public source: https://github.com/YoungbloodKV/ARAssemblyGuard (release-04 default branch).

CPU Docker build, healthy startup, external trusted HTTPS, original images, 128-task catalog, hosted validation and real container restart persistence were verified. Seven-day availability remains an ongoing operational requirement. Keep the existing VM running; do not delete its disk or Docker volumes.

Two authorized live diagnostic requests succeeded through the deployed HTTPS evaluation endpoints. Both produced structured predictions, automatic scoring and saved history; the browser displayed their actual results. OpenAI returned an answer mismatch; Gemini matched the independent reference. Combined usage-based estimate: $0.0038715. These outcomes do not establish overall model accuracy.

The deployment hotfix queues selected models instead of racing the persistent spending lock, exposes a memory-only judge-token field in the task workspace, and limits inference to six starts per minute using persistent timestamps. Judge access is authorized for 20 cumulative requests and a $2 estimated-cost threshold. Diagnostic spending records were preserved separately before opening this judge phase; no automatic reset occurs on restart. Unknown outcomes/costs block retry. Replay requires no token and remains available when spending is exhausted. The threshold is not a provider billing guarantee and can overshoot by one request.

Paste the privately supplied judge token into the task workspace, select configured models, choose Run experiment, then explicitly confirm the requested inference. Do not show the token or API credentials in the walkthrough. API keys remain on the backend. Original sealed archives remain unchanged fallback artifacts; this narrowly scoped hotfix is a later Git commit.

Seventy-nine existing comparison attempts were imported without rerunning inference: 77 completed, one incomplete and one API error. Hosted history has 88 records including the seven original records and two diagnostics. The planned 82-request comparison is not claimed complete. Imported results do not consume the judge budget.

Runtime Caddy configuration omits the optional ACME email block and uses the free sslip.io hostname. Named Results/Reports volumes persist, Docker is enabled at boot, and both services use restart unless-stopped. The server path is ~/aag-release-04/ARAssemblyGuard. Use the existing Compose commands with --env-file .env.cloud -f compose.yaml -f compose.https.yaml. Never publish .env.cloud, delete production volumes, or reset the budget ledger.

The owner records the walkthrough and submits the portal links. No additional rendering, VM creation or hosting purchase occurred.

## Local launcher correction

START.bat now loads the external file `%USERPROFILE%\ARAssemblyGuard.env.local` (or AAG_CREDENTIALS_FILE). Only OpenAI/Gemini key and model settings are accepted; file values take precedence, quoted values are supported, and no shell code is executed. A singular model in the file also supplies the corresponding model list. Changed configuration restarts only the launcher-owned PID/nonce-verified local server. Unowned processes are not stopped. The legacy PowerShell launcher uses the same implementation.

Three loader tests passed. Both local models were selectable in the actual browser. Two additionally authorized localhost diagnostics completed with predictions, scoring and saved history. Combined estimates for all four cloud/local diagnostics were $0.00790875, below $0.10. Local diagnosis did not restart the cloud service or alter its separate judge allowance. See Reports/local_inference_fix_20261207.json.
