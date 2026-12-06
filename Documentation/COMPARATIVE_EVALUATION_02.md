# Current submission note — 6 December 2026

Seven genuine historical evaluations (six OpenAI, one Gemini) are preserved. The frozen balanced 40 plus separate proof contain no restricted Electrical Wire tasks. Use SUBMISSION_CHECKLIST.md for revision 04 commands. Historical preparation notes follow; no new paid comparison was run.

# Comparative evaluation revision 02

Prepared 5 December 2026. No paid requests were executed for this revision. The existing six pilot records, 138 validated tasks, 144 original images and sealed revision 01 package remain preserved. The original pilot is not an estimate of overall benchmark accuracy.

## Models and configuration

| Provider | Exact API model ID | Documented input | Standard input / cached input / output, USD per million tokens |
|---|---|---|---|
| OpenAI | `gpt-5.4-mini` | Text and images | $0.75 / $0.075 / $4.50 |
| OpenAI, optional | `gpt-5.4` | Text and images | $2.50 / $0.25 / $15.00 |
| Gemini | `gemini-3.8-flash` | Text and images | $0.75 / $0.075 / $3.75 through 31 December 2026 |

These IDs and image capabilities were checked in the [GPT-5.4 mini model documentation](https://developers.openai.com/api/docs/models/gpt-5.4-mini), [GPT-5.4 documentation](https://developers.openai.com/api/docs/models/gpt-5.4), and [Gemini 3.8 Flash documentation](https://aistudio.google.com/docs/models/gemini-3.8-flash). Prices are from those pages and [Google's pricing table](https://aistudio.google.com/docs/pricing#gemini-3.8-flash). Gemini's listed standard rates double on 1 January 2027. The reviewed catalog expires on 31 December; refresh documentation and rates before later execution. OpenAI uses the standard/default service tier, not the EU-only priority tier affected by the [deprecation notice](https://developers.openai.com/api/docs/deprecations).

Availability has two separate meanings: documentation confirms the model supports image input; it does not confirm access for a particular account, billing project or region. This workspace currently has no configured API keys or model environment variables. Every account is therefore shown as unverified. A documented model with a key and explicit ID becomes selectable; an unknown ID stays disabled pending documentation review. No availability/inference API probe runs during browsing. No inference success has been claimed.

The installed `openai 3.62.2` Responses API and `google-genai 2.33.0` `generate_content` interfaces were exercised with isolated SDK response fixtures. Google documents the existing generateContent path in its [API reference](https://aistudio.google.com/api-reference/generate-content) and [3.8 migration guidance](https://aistudio.google.com/docs/whats-new-gemini-3.8#migrate-to-gemini-3-8-flash). No dependency upgrade is needed. This is local SDK compatibility verification, not an account-level integration test.

For local Windows, configure secrets in the PowerShell session used to launch the backend. Do not paste real keys into chat, commit them, or put them into frontend files. One way to enter them without command-history literals is:

```powershell
$env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'OpenAI API key' -AsSecureString)).Password
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'Gemini API key' -AsSecureString)).Password
$env:OPENAI_MODELS = 'gpt-5.4-mini,gpt-5.4'
$env:GEMINI_MODELS = 'gemini-3.8-flash'
.\STOP.bat
.\START.bat
```

`OPENAI_MODELS` and `GEMINI_MODELS` accept comma-separated IDs. The singular legacy variables are fallback values when the corresponding plural variable is empty. Keys remain backend-only. `.env.example` is a template; Windows START deliberately does not auto-load it. Compose loads a local `.env`, passes the plural variables, and retains public operator authorization. Hosted deployments need `AAG_OPERATOR_TOKEN` and the actual `AAG_PUBLIC_ORIGIN`; the operator token is entered only in the browser's live session. Never distribute populated `.env` files.

## Identical evidence and scoring

Each model receives the same `studio-evidence-1` prompt, original PNG bytes, question, fictional rules, answer schema, image order and timestamp labels. The input allowlist excludes reference answers, scene configuration, fault labels, difficulty, seeds and internal metadata. Each request is independent. The stored evidence fingerprint covers the exact prompt, labels and ordered image hashes.

OpenAI uses Responses, high image detail, standard service tier, no storage, provider-default reasoning and a 2,000-token output cap. Gemini uses generateContent, JSON MIME mode, LOW thinking and the same output cap. Provider-specific decoding and image tokenization differ; identical input is not identical computational effort. These settings are recorded. No sampling parameter or temperature is overridden. Both adapters disable automatic retries.

Strict and documented format-normalized matching remain separate. Normalization removes known wrappers, not semantic errors. Answer-field accuracy, separate narrow-alias fault precision/recall/F1 and ordered-frame/transition metrics are retained. Truncated or failed responses are not scored as successful answers. Raw responses, provider IDs, usage and latency are preserved. Cost is calculated from actual reported tokens and reviewed rates, including cached-input and Gemini thinking tokens; it is an estimate of usage charges, not an invoice. Missing usage/cost remains unknown and stops batch execution.

## Prepared plan and exact commands

Run from the project/package root. All commands below are offline except the explicitly labeled execution command.

```powershell
.\.venv-app\Scripts\python.exe -m Backend.comparative_evaluation preview --models openai:gpt-5.4-mini gemini:gemini-3.8-flash
.\.venv-app\Scripts\python.exe -m Backend.comparative_evaluation report
```

Plan: `Evaluation/comparison_40_plus_proof_02.json`. It pins the unchanged `Evaluation/balanced_40.json`, 40 tasks in eight strata, prompt version, image hashes, rates, settings and plan hash. The 41st task is the actual reviewed three-image factory proof and is marked `demonstration_only`. Two models produce **80 balanced requests plus 2 demonstration requests**. Historical pilot records are not appended to this cohort.

The planning allowance is 1,500 text tokens plus 4,000 tokens per image and the full 2,000-token output cap. Total allowance: **$1.206750**, of which **$0.036750** is the separate two-request factory demonstration. This is not a tokenizer prediction. Image tokenization, reasoning, actual outputs and account billing can differ. There is no assumed free-tier discount.

**Do not run this command until the user approves both models and a spending budget.** The `$2` below is an example to review, not approval already received:

```powershell
.\.venv-app\Scripts\python.exe -m Backend.comparative_evaluation execute --models openai:gpt-5.4-mini gemini:gemini-3.8-flash --authorize-paid --max-requests 82 --max-cost-usd 2
```

The request and dollar limits are cumulative across resumes. To authorize a smaller first tranche, use `--max-requests 2`; raising the cumulative limit later needs approval. Repeating an approved command resumes the same `Results/comparisons/comparison_02/events.jsonl`, skips completed requests and preserves original run IDs. An OS lock excludes simultaneous executors. The ledger is flushed before each provider call. An interrupted in-flight request, truncated ledger, unknown usage or changed plan fails closed rather than automatically sending again. Reconcile ambiguous requests against provider records before any further run; there is no automatic retry or guessed cost recovery.

Before every request, the executor reserves the planning allowance against the remaining dollar limit. This is **not a provider-enforced hard cap**: if actual usage exceeds the allowance, the most recent call can exceed the chosen threshold. Set provider-side billing controls where available. No deployment choice, package installation or cloud purchase is made by these commands.

## Findings and guided playback

`Reports/comparison_findings_02.json` starts with `awaiting_authorized_execution`, null accuracies, zero attempted requests and explicitly unassessed findings. After actual execution, rerun `report`. It separates balanced scores from demonstration scores and supplies model/capability metrics, per-task diagnostics, known/unknown cost and latency. Results from comparison ledgers also appear in Studio History without copying or modifying the original pilot file.

The paired cohort is stratified, not a population-random sample. Shared-image groups are enumerated in the plan/report; scenes also share equipment and procedural templates even when image hashes differ. Treat related tasks as correlated. Report descriptive paired task outcomes, counts and denominators; do not infer independent-sample confidence intervals from 40 rows. Review physical/virtual confusion, misleading guidance, geometry, optical uncertainty, multi-image/temporal errors and fault false positives/misses against the original evidence before attributing causes.

The nine-step guide remains available with genuine saved successes and failures. History navigation exits and stops autoplay. Only after a real completed model response exists for the factory proof does step one automatically show that proof, its saved response and independent reference. The guide never performs live inference itself.

## Verification commands

```powershell
.\.venv-app\Scripts\python.exe -m Backend.test_studio
.\.venv-app\Scripts\python.exe -m Backend.test_submission
.\.venv-app\Scripts\python.exe -m Backend.test_modes
.\.venv-app\Scripts\python.exe -m Backend.test_comparison
.\VALIDATE.bat
```

Production frontend: in `Frontend/studio`, run `npm run build`. The packaged frontend is prebuilt. All model fixtures use temporary directories and never call providers. Docker runtime, provider-account inference, paid comparative findings, hosting and seven-day uptime remain separate deployment/evaluation checks. The organizer's continuous-Unreal requirement remains unresolved; both execution modes are preserved.
