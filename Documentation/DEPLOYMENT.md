# CPU deployment handoff — 6 December 2026

Hack2skill's architecture approval is recorded from the user's explicit confirmation: the hosted evaluation application must stay accessible for seven days; continuously available Unreal/GPU generation is **not required**. Mode A is the CPU dataset application. Mode B is a separately executed local Unreal pipeline. Nothing has been purchased, published or provisioned.

## Local Windows

Run `SETUP.bat`, then `START.bat`. Open http://127.0.0.1:8000. `DEMO.bat` opens genuine saved-result playback; `VALIDATE.bat` executes checks. `STOP.bat` verifies its owned process before stopping it. The prebuilt frontend needs no Node. Python 3.10+ and requirements.txt are required. Local verification used the existing Python 3.10.9 environment, not a fresh installation.

## Server size and cost

Use one always-on Linux CPU server, one Uvicorn worker and persistent disk. A 2 GiB / 1 vCPU VM is a reasonable low-traffic starting point; 4 GiB / 2 vCPU gives more margin during validation and concurrent image requests. These are estimates, not measured cloud capacity. Allocate at least 10 GiB free for Docker layers, logs and backups. The 134 eligible original images occupy 280,020,826 bytes (about 267 MiB). See Reports/public_statistics_04.json and the archive receipt for exact release storage sizes. The publication audit gives exact packaged sizes. No GPU, Unreal installation or Node runtime is required in the container.

Example prices checked 6 December 2026: DigitalOcean Basic 1 vCPU / 2 GiB / 50 GiB costs $12/month or $0.01786/hour (~$3.00 for 168 hours); 2 vCPU / 4 GiB / 80 GiB costs $24/month or $0.03571/hour (~$6.00 for 168 hours). Taxes, domain, backups, excess transfer and model API costs are extra. These are options, not a provider commitment. Verify the region/price at checkout. [Provider pricing](https://www.digitalocean.com/pricing/droplets).

## Docker installation and actual smoke test

Docker/WSL is absent locally and no remote host was supplied. `Reports/docker_smoke_04.json` records the unavailable executable. Build, Linux container startup and container persistence are **pending**. On an authorized Ubuntu 24.04 server, install Docker Engine and Compose using the [official apt repository instructions](https://docs.docker.com/engine/install/ubuntu/), or choose a provider Docker image. Verify:

```sh
sh Deployment/install_docker_ubuntu.sh
sudo docker version
sudo docker compose version
```

Extract the **App** revision 04 archive into a directory you own, or clone the repository after actual publication:

```sh
git clone https://github.com/YoungbloodKV/ARAssemblyGuard.git
cd ARAssemblyGuard
python3 Deployment/verify_package.py
sudo python3 Deployment/docker_smoke.py
```

The smoke runner creates a unique Compose project on port 18080, disables API credentials, builds/starts the real image, checks images/gallery/history/demo/reference, executes validation, and recreates containers to verify persistent data. It stops its own containers and retains its test volumes for inspection. Read `Reports/docker_smoke_04.json`; both `executed` and `passed` must be true before claiming success. Resolve Linux failures before deployment.

Manual startup and validation:

```sh
sudo docker compose -p aag build
sudo docker compose -p aag up -d --wait --wait-timeout 180
curl --fail http://127.0.0.1:8000/api/health
sudo docker compose -p aag exec -T studio python -m Backend.validation
```

UID 10001, read-only root, temporary /tmp, dropped capabilities, bounded logs and restart-unless-stopped are configured. Readiness requires the full catalog with no warnings. Named Results/Reports volumes copy their initial contents from the image, including the seven genuine evaluation records. Never use `down -v` on production: it deletes persisted data. Keep the Compose project name `aag` stable.

To restart after an operator-approved configuration change, use `sudo docker compose -p aag --env-file .env.cloud -f compose.yaml -f compose.https.yaml up -d --force-recreate studio`. To restart unchanged configuration use `sudo docker compose -p aag restart studio`. Check `curl --fail https://YOUR-CHOSEN-HOST/api/health`; inspect failures with `sudo docker compose -p aag logs --tail 100 studio`. Do not print expanded Compose configuration containing secrets into shared logs.

## HTTPS after choosing a hostname

Point the selected DNS A record at the server; add AAAA only if IPv6 actually routes there. Provider firewall: permit TCP 80/443, optionally UDP 443, and restrict SSH to your administration IP. Port 8000 remains loopback-only. Replace hostname/email placeholders in the private environment file:

```sh
cp Deployment/cloud.env.example .env.cloud
chmod 600 .env.cloud
nano .env.cloud
sudo docker compose -p aag --env-file .env.cloud -f compose.yaml -f compose.https.yaml config --quiet
sudo docker compose -p aag --env-file .env.cloud -f compose.yaml -f compose.https.yaml up -d --build --wait --wait-timeout 180
sudo docker compose -p aag --env-file .env.cloud -f compose.yaml -f compose.https.yaml ps
sudo docker compose -p aag --env-file .env.cloud -f compose.yaml -f compose.https.yaml logs --tail 80 proxy
```

Caddy requests/renews TLS certificates and persists ACME state. Keep .env.cloud out of Git. Initially leave API keys/operator token empty: browsing, scoring, references, demo/history and validation work without them. Generation remains explicitly unavailable; dataset retrieval is not rendering. Ensure no existing service owns ports 80/443.

From a laptop on a **different network**, e.g. a mobile hotspot:

```sh
python3 Deployment/check_public.py https://YOUR-CHOSEN-HOST --network-label mobile-hotspot --output Reports/public_access_mobile.json
```

This verifies real TLS, health, original PNGs, history, demo and CPU mode. The network label is supplied by the operator, not automatically proven. Also inspect multi-view zoom in a browser and click Run validation. Save the real results and public URL. HTTPS and second-network accessibility are currently **unverified**; localhost is not a submission URL.

## Persistence and the seven-day window

Use an always-on plan, keep the VM running and arrange health monitoring/operator alerts for the whole evaluation window. Docker health status alone does not restart an unhealthy-but-running process. Investigate failures before restarting. Back up Results/Reports daily and keep an off-server copy. Back up Caddy's volume using provider disk backup or volume tooling; do not delete it during redeploy. For a consistent manual data backup, briefly pause writes:

```sh
mkdir -p backups
backup_dir="backups/$(date -u +%Y%m%dT%H%M%SZ)"
mkdir "$backup_dir"
sudo docker compose -p aag stop studio
sudo docker compose -p aag cp studio:/app/Results "$backup_dir/Results"
sudo docker compose -p aag cp studio:/app/Reports "$backup_dir/Reports"
sudo docker compose -p aag start studio
```

Before restore, retain another backup of the current data. Use a maintenance container to copy the verified backup to the named volumes, restore ownership to 10001:10001, then start and validate. Test restore on a disposable deployment first. Cloud backup/restore and seven-day uptime have not been tested here. Never merge synthetic test records into production history.

## Optional inference and local Unreal

Only after explicit spending approval, add backend API keys, exact model IDs and a strong operator token to .env.cloud, then recreate the service. The UI requires task/model-bound confirmation. Keys never belong in React or URLs. See COMPARATIVE_EVALUATION_02.md for the prepared comparison, per-request limits and cost caveats. No new paid calls were made. This is a single-instance research app, not a multi-tenant service.

UnrealGeneration has its own project, scripts, backend reference helpers and GENERATE launcher. Use licensed UE 5.6.1 on a rendering-capable Windows machine with an interactive, unminimized editor. See its README and UNREAL_GENERATION.md. Review all new candidates before publication; copy an approved immutable import and its registry entry into the app, validate, then deploy a new image. No remote GPU worker is required or added.
