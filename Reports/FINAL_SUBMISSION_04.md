# Final public release verification — 6 December 2026

The prepared public revision contains **128 validated tasks and 134 original PNGs**. Ten Electrical Wire tasks are excluded under the owner's restriction; eleven transformer-only images retain CC BY 4.0 attribution to Myall1. THIRD_PARTY_NOTICES.md identifies both listings and distinguishes verified listing details from owner-supplied license evidence. No new rendering, reconstruction, paid inference or publishing occurred.

## Completed and tested

- Original local benchmark: 138 tasks / 144 images; 302 offline checks passed. All 554 protected checkpoint files remain unchanged, including existing evaluations and fallback archives.
- Separate public benchmark: 128 tasks / 134 images; 282 offline checks passed with no catalog warnings. All retained questions, independent references and ordered original image hashes match the source.
- Application suite: all 61 existing checks plus three new budget/failure tests, **64/64 passed** in both original and public contexts. The final attribution/deployment and spending-gate subset passed **7/7 in 0.125 seconds**. A sandboxed attempt produced no result and was stopped; the successful run used the existing authorized Python environment.
- Frontend: production build passed; 18 browsing assertions passed. Local browser review confirmed the 128-task gallery, original multi-image inspection, reference reveal, disabled unconfigured models, seven genuine history records and guided demo.
- Evaluation: mocked end-to-end individual/multiple-model and batch checks passed for identical original inputs, structured parsing, independent scoring, persistence, failures and resume. Ground truth is excluded from provider payloads. The new paired paid comparison has **not** executed.
- Preserved actual inference: six OpenAI GPT-5.4 mini results and one Gemini 3.8 Flash result. These selected records are not a fair paired benchmark or a general accuracy estimate. GPT-5.4 has no genuine run; Claude is unsupported.
- Presentation: seven groups, sixteen byte-identical original PNGs, complete questions/references and a visually inspected contact sheet. Zero new images or accepted tasks; no original evidence was modified. Short gallery titles preserve full workspace questions.

## Prepared, not verified on a deployment host

CPU Dockerfile, Compose, HTTPS reverse proxy, persistent volumes, health checks, restart policy, server installer and smoke/access verifiers are included. Docker is unavailable here and no remote host was supplied. Build, container startup/persistence, public HTTPS, external-network access, restore and seven-day uptime remain unverified. No provider or hostname is selected.

Secure judge inference requires backend credentials, an operator token, explicit request/cost limits and budget authorization. Defaults disable paid inference. Cached replay requires no keys. Cost thresholds can overshoot by one request; provider-side spending controls are also needed.

The eligible comparison plan contains forty balanced tasks plus one separately reported factory proof: two models, 82 planned requests, estimated $1.20675 using the recorded planning assumptions. No budget is authorized. Preview, execution/resume and export commands are in SUBMISSION_CHECKLIST.md.

## Delivery and remaining operator actions

The App archive contains the CPU application and eligible benchmark. The Unreal archive contains the available generation source and 55 measured procedural factory dependencies, with no raw Fab assets. The Final archive combines those with presentation and actual generation evidence. Exact archive sizes and SHA-256 checksums are in the adjacent Submission/archive_receipt_04.json; every archive contains its own file-integrity manifest.

Use SUBMISSION_CHECKLIST.md in execution order. Remaining actions are: choose the original code/content license if offering an open-source grant; authorize and perform GitHub publication; choose/provision a CPU host and hostname; run the supplied Docker/HTTPS/external-network checks; maintain seven-day availability; record and submit the three-minute walkthrough; and optionally authorize paid comparison. No further dataset expansion or Unreal reconstruction is required.

Historical M_Surface preservation exception remains documented in Documentation/REPRODUCIBILITY.md; it was not changed during this work. Revision 03 remains the fallback. The public folder is a separate filtered release, not a rewrite of the original local benchmark.
