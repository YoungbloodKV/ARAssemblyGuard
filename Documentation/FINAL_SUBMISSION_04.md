# Submission handoff — 6 December 2026

Prepared for `YoungbloodKV/ARAssemblyGuard`, proposed public visibility. **Nothing has been published or purchased.** The user reports explicit Hack2skill approval of a continuously accessible CPU-hosted evaluation application using pre-generated validated tasks, with the reproducible Unreal pipeline separately available as source. Continuous on-demand GPU generation is not required. The organizer correspondence itself is not included or independently authenticated here.

## Package layout

`Publication/ARAssemblyGuard` is the clean proposed repository. Its root is the standalone application; `UnrealGeneration/` is the separate local generation project. `Submission/ARAssemblyGuard_App_2026-12-06_04.zip` contains only the hosted application and benchmark. `Submission/ARAssemblyGuard_Unreal_2026-12-06_04.zip` contains the local generation source and supported factory assets. `Submission/ARAssemblyGuard_Final_2026-12-06_04.zip` is the combined handoff. Archives are release attachments, **not Git objects**. Revision 03 remains the fallback.

The source export retains the available project scripts and 55 asset-registry dependencies for the tested factory. The supplied project has no C++ Source directory or Modules declaration; no C++ was deleted or converted. Earlier workflows referencing externally acquired meshes need those assets obtained separately. Do not describe this as a complete export of every historical level or as a newly reconstructed C++ project.

## Before publication

1. Review THIRD_PARTY_NOTICES.md: transformer attribution is included; ten Electrical Wire tasks/images are excluded from the 128-task public subset. Raw external files are omitted. The original local benchmark is unchanged.
2. Choose a license for original code/content. No third-party or Epic rights can be granted by the project. No broad open-source license has been invented on the owner's behalf.
3. Read `Reports/publication_audit_04.json` and `package_manifest.json`; run the integrity verifier below. Confirm no private configuration has been added since staging.
4. Only after those gates and your decision to publish, create an **empty** public GitHub repository named `ARAssemblyGuard` under `YoungbloodKV`. Do not initialize a conflicting README or upload the original development workspace.

From the prepared repository, using Git installed locally:

```powershell
python Deployment/verify_package.py
git init -b main
git config user.name "YOUR_PUBLIC_AUTHOR_NAME"
git config user.email "YOUR_GITHUB_NOREPLY_EMAIL"
git add .
git diff --cached --stat
git status --short
git commit -m "Prepare reproducible ARAssemblyGuard benchmark and Research Studio"
git remote add origin https://github.com/YoungbloodKV/ARAssemblyGuard.git
git push -u origin main
```

Use Git Credential Manager/browser authentication; never paste a token in a command or remote URL. Create a `submission-2026-12-06` GitHub release and attach the three revision 04 ZIPs plus the archive receipt from `Submission/`. Do not commit ZIPs. GitHub warns above 50 MiB per file and blocks above 100 MiB; the audit checks all staged files against both limits. See [GitHub's limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).

## Execution and recording

Follow [deployment](DEPLOYMENT.md) for Docker, TLS, storage and second-network verification. Follow [the 180-second walkthrough](WALKTHROUGH_3_MINUTES.md) for recording. Recorded-result playback is fully usable without API keys. Paid comparative execution remains unapproved; [actual findings](MODEL_FINDINGS.md) separate the six OpenAI pilot records from the one Gemini result.

## Outstanding external work

Docker is absent on this workstation and no remote Docker host exists. Build, Linux container startup, container persistence, public HTTPS and access from another network are **not verified**. No domain or provider has been selected. No walkthrough video has been recorded by this packaging pass. These are handoff gates, not claimed successes. Local tests do not substitute for these deployment checks.

Preservation includes the historical M_Surface exception documented in REPRODUCIBILITY.md. Optional visual enhancement used existing originals: zero new captures, zero added benchmark tasks, no changed image/reference. Twenty gallery previews now select an informative existing view, and short neutral challenge titles leave full workspace questions intact.
