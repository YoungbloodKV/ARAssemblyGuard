# Final submission checklist — 6 December 2026

**Prepare only.** No hosting/domain purchase, repository publication, paid inference or new rendering has been authorized or performed. CPU-only hosting is approved by the organizer according to the user's confirmation. Preserve the original local 138-task / 144-image benchmark and revision 03 fallback. The separate **public revision 04 contains 128 tasks / 134 original images**, excluding ten restricted Electrical Wire tasks. See THIRD_PARTY_NOTICES.md and Reports/license_scope_04.json.

## 1. Verify the prepared files

From the extracted App or Final archive root:

```sh
python Deployment/verify_package.py
```

Then on Windows:

```bat
SETUP.bat
VALIDATE.bat
START.bat
DEMO.bat
```

Open http://127.0.0.1:8000. Review original multi-view evidence, independent reference reveal, recorded history and clickable validation. `STOP.bat` stops only the owned server. Root regression originally passed 61 tests; three additional budget/failure checks supplement them. Read final Reports for the actual latest private/public test counts rather than treating prepared commands as executed.

## 2. Publish GitHub only when ready

The proposed public repository is **YoungbloodKV/ARAssemblyGuard**. Use the `Publication/ARAssemblyGuard` staging tree, never the original project root. Check THIRD_PARTY_NOTICES and the publication audit; choose a license for original code if you intend an open-source grant. The CC BY attribution is included and restricted assets/images are omitted. Create an empty repository manually on GitHub, then:

```sh
git init -b main
git config user.name "YOUR_PUBLIC_NAME"
git config user.email "YOUR_GITHUB_NOREPLY_EMAIL"
git add .
git diff --cached --stat
git status --short
git commit -m "Release licensed ARAssemblyGuard research benchmark"
git remote add origin https://github.com/YoungbloodKV/ARAssemblyGuard.git
git push -u origin main
```

No credentials belong in URLs. GitHub rejects individual files above 100 MiB and warns above 50 MiB; staged files are scanned. ZIPs stay outside Git and are uploaded as release attachments. Root .gitattributes preserves artifact bytes across checkout so hash verification remains valid. Never publish .env.cloud, secrets, virtual environments, node_modules, caches or old private submission archives.

## 3. Deploy the CPU application

Choose an always-on CPU server only after approving its cost. Install Docker Engine + Compose per Documentation/DEPLOYMENT.md. Copy/extract the App ZIP or clone the published repository. Execute:

```sh
sh Deployment/install_docker_ubuntu.sh
sudo python3 Deployment/docker_smoke.py
cp Deployment/cloud.env.example .env.cloud
chmod 600 .env.cloud
nano .env.cloud
sudo docker compose -p aag --env-file .env.cloud -f compose.yaml -f compose.https.yaml config --quiet
sudo docker compose -p aag --env-file .env.cloud -f compose.yaml -f compose.https.yaml up -d --build --wait --wait-timeout 180
sudo docker compose -p aag --env-file .env.cloud -f compose.yaml -f compose.https.yaml ps
sudo docker compose -p aag exec -T studio python -m Backend.validation
```

Set chosen DNS hostname/email in .env.cloud. Configure DNS A/AAAA correctly; permit TCP80/443, optional UDP443, restricted SSH in the cloud firewall. App8000 is loopback only. Named Results/Reports and TLS volumes persist; never run production `down -v`. Restart policy and health checks are supplied. Daily backup, restore and monitoring steps are in DEPLOYMENT.md. No GPU is required. Docker build/runtime remain **prepared but untested here** because neither Docker nor a remote Docker host is available.

## 4. Verify real public access

On another network:

```sh
python3 Deployment/check_public.py https://YOUR-CHOSEN-HOST --network-label mobile-hotspot --output Reports/public_access_mobile.json
```

Also inspect original PNG zoom, paired views, demo, saved history, reference reveal and Run validation in a browser. Save the actual TLS/access report. The hostname, second-network check and seven-day availability are pending; do not substitute localhost. Keep the server running throughout the evaluation period.

## 5. Models and optional approved evaluation

The interface offers individually selectable compatible OpenAI/Gemini models and Select all compatible. Unconfigured/unsupported variants are disabled. Genuine existing records cover GPT-5.4 mini (six) and Gemini 3.8 Flash (one). GPT-5.4 has an adapter/catalog entry but no genuine inference record. Claude is not implemented. See Reports/model_inventory_04.json and Documentation/MODEL_INVENTORY_04.md.

Offline commands (no paid requests):

```sh
python -m Backend.comparative_evaluation preview --models openai:gpt-5.4-mini gemini:gemini-3.8-flash --plan Evaluation/comparison_public_04.json
python -m Backend.comparative_evaluation report --plan Evaluation/comparison_public_04.json --output Results/comparisons/public_04
```

The frozen balanced 40 tasks are all eligible, plus one separately reported generated proof: 82 requests for two models. Questions, original image bytes/order, timestamps, response schema and scoring are matched. Provider-specific inference settings are disclosed, not claimed identical. Ground truth is excluded from both provider payloads. Estimated spend uses recorded rates and conservative assumptions; confirm current rates/account access before authorization.

**Do not run until the owner explicitly approves the models and budget:**

```sh
python -m Backend.comparative_evaluation execute --plan Evaluation/comparison_public_04.json --output Results/comparisons/public_04 --authorize-paid --max-requests 82 --max-cost-usd 2
```

Repeat that exact execute command to resume the same plan/ledger. Finished requests are skipped. Request/cost caps are cumulative. Unknown/in-flight costs stop execution and require provider reconciliation, not automatic retry. The cost threshold can overshoot by a request and is not a provider billing cap. Use an isolated provider project with a provider-side budget as well. Export with the `report` command; output is Reports/comparison_findings_02.json (legacy filename) and Results/comparisons/public_04/events.jsonl. API rate limits, timeouts, malformed/incomplete responses and wrong predictions are distinct outcomes.

For secure judge access to individual live inference, set backend keys, exact model IDs, a strong `AAG_OPERATOR_TOKEN`, and explicit `AAG_LIVE_MAX_REQUESTS` / `AAG_LIVE_MAX_COST_USD` in private .env.cloud after spending approval. Defaults are zero. Provide the operator token privately to judges; never include it in a URL, repository or video. UI confirms each model request. The persistent hosted_budget ledger enforces cumulative thresholds, serializes requests and blocks uncertain-cost retries. It is separate from the CLI comparison budget; use one shared provider budget across both. Cached replay needs no token or credentials.

## 6. Deliverables and recording

| Item | Location / status |
|---|---|
| Eligible dataset | Dataset/Unified/Stage7_AR_Revision_04 plus Dataset/Imports; publication_policy.json distinguishes this licensed public subset |
| Seven genuine evaluations | Results/ai_evaluations.jsonl and Results/studio_evaluations.jsonl; unchanged source records |
| Local Unreal source | UnrealGeneration/ with 55 supported factory asset dependencies; no raw restricted Fab assets |
| Actual generation proof | Evidence/Factory/ and separately reviewed three-image import in Dataset/Imports |
| Presentation | Presentation/Final_04: 7 groups, 16 unchanged PNGs, contact sheet, full questions/answers and provenance |
| Technical documentation | Documentation/TECHNICAL_REPORT.md, UNREAL_GENERATION.md, DATASET_SCHEMA.md, REPRODUCIBILITY.md |
| Three-minute recording | Documentation/WALKTHROUGH_3_MINUTES.md; recording itself pending |
| File integrity | package_manifest.json; verify_package.py |
| New archives | Submission/ARAssemblyGuard_App_2026-12-06_04.zip; ARAssemblyGuard_Unreal_2026-12-06_04.zip; ARAssemblyGuard_Final_2026-12-06_04.zip |
| Archive SHA-256 receipt | Submission/archive_receipt_04.json, adjacent to ZIPs, avoiding a self-referential archive checksum |

Record the exact 180-second sequence in WALKTHROUGH_3_MINUTES.md: problem → genuine recorded Unreal generation → independent references → actual validation/review → Studio → genuine saved model result and reference → actual hosted app. Label dataset retrieval, recorded generation, recorded inference and optional live inference accurately. Do not show a fake public URL or claim a cached render is new.

Required final links/files: actual HTTPS application URL, public GitHub URL, release/download URL, public three-minute video URL, technical report, third-party notices, validation reports and archive receipt. Their preparation is complete only when final reports say so; hosting, publication, video and authorized paid comparison remain operator actions. No further rendering or reconstruction is needed for this submission.
