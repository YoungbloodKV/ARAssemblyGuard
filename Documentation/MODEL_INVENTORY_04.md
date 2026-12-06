# Model selection and pipeline audit — revision 04

| Provider | API model ID | Vision evidence | Current configuration | Genuine runs | Frontend |
|---|---|---|---|---:|---|
| openai | gpt-5.4-mini | actual stored visual evaluation | not_configured | 6 | Present; disabled |
| openai | gpt-5.4 | existing documented catalog entry; no live verification | not_configured | 0 | Present; disabled |
| gemini | gemini-3.8-flash | actual stored visual evaluation | not_configured | 1 | Present; disabled |

Claude is not implemented or displayed. Unsupported configured IDs are disabled. Historical success does not establish current account access, quotas or model availability. No credentials or provider availability probe were used for this inventory. The UI supports individual checkboxes, multiple choices, Select all compatible and Clear selection.

The 16 preserved comparison tests verify identical provider prompt text and original PNG bytes/order, allowlisted payload fields, confirmation scope/expiry/single use, scoring, persistence and batch resume/budget gates using isolated SDK fixtures. No reference/scene-state metadata enters provider payloads. Three added tests cover rate-limit/timeout separation and durable hosted spending limits. The complete local suite passed 64 tests; these are implementation checks, not new live model requests.

Live evidence remains seven real records: six GPT-5.4 mini and one Gemini 3.8 Flash. GPT-5.4 has no actual inference proof and must not be advertised as verified. The 40-task paired run is prepared and unexecuted. Recorded playback is labeled; no response is synthesized for the demo.

API failures remain api_error with error_category rate_limit, timeout or provider_failure; malformed/incomplete outputs have separate statuses. Completed incorrect predictions alone are accuracy failures. Reports expose failure/status counts, accuracy of completed responses and service-inclusive accuracy of attempted requests with explicit denominator labels. No raw provider exception body is saved.

Hosted judge inference additionally requires a private operator token and explicit cumulative request/cost settings. Unknown usage/in-flight state blocks continuation. Thresholds rely on returned usage and estimates, can overshoot by one request, and are not a provider billing cap. Configure a provider project budget too. See SUBMISSION_CHECKLIST.md for exact commands.
