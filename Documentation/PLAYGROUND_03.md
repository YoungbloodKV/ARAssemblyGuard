# Browsable Research Playground — revision 03

6 December 2026, Asia/Calcutta. This revision changes presentation and navigation. The validated benchmark, original evidence, reference answers and recorded evaluations remain unchanged.

## Open and browse

Run `START.bat` after the initial `SETUP.bat`. Open `http://127.0.0.1:8000/`. The prebuilt frontend needs no Node installation. Explore is directly accessible at `http://127.0.0.1:8000/?page=explore`.

- **Home:** existing branding, featured original Unreal scenes, nine-step recorded demonstration and actual offline validation.
- **Explore:** all 138 challenges through image cards, instant search, categories, environment and capability filters, single/multiple/timestamped evidence, audited AR/control filters and evaluated/unevaluated filters. Switch grid/list, load another 24 or select a random challenge from the filtered collection.
- **Challenge workspace:** original-resolution evidence, comparison/single views, timestamps, expanded viewer, 100% pixel zoom, model cards and saved responses. Rules and response schemas expand when needed. Previous/next follows the current filtered collection. URLs preserve task and filters; Back to Explore restores the gallery entry.
- **Task Factory:** optional seeded retrieval of existing tasks, generation-parameter preview, request export and actual worker execution when enabled. Advanced variation design is separate from ordinary browsing.
- **History:** seven genuine preserved evaluations, with model, capability, status and correctness filters. Open a record to inspect its saved answer, diagnostics and original evidence without an API request.

The guided demonstration retains nine stops, autoplay, pause, restart and manual progression. Independent navigation exits the guide. The validation button runs actual image integrity, reference, scoring and isolated mutation checks; it does not infer visual answerability from PNG decoding.

## Evidence and metadata

The active library consists of 137 frozen canonical tasks plus one reviewed factory import: **138 tasks, 144 unique original PNGs, 45 multi-image tasks and eight timestamped tasks**. Twelve tasks have audited advanced AR classification and six audited non-AR classification. The other 120 retain unknown AR classification. Missing environments display “Environment unrecorded”; difficulty is not invented.

Display titles are shortened existing public questions. Human-readable capability labels group recorded codes without changing canonical identifiers. Fault-free and faulty assembly tasks use the same neutral browsing category. No reference answer, physical/virtual state or injection configuration is added to gallery metadata or evaluated-model inputs.

Gallery images are first-view derivatives: 108 deduplicated 480 × 270 JPEGs totaling 2,471,037 bytes serve 138 cards. Images load lazily; a page initially renders 24 cards. Full evidence inspection and model requests continue to use the original 1600 × 900 PNGs. Original hashes were checked during derivative creation and preservation verification.

`Frontend/studio/public/thumbnail_manifest.json` binds each card to its source SHA-256 and derivative hash. The production build copies these files into `dist`. A future import without a prepared derivative falls back to its original-image route. Regeneration is optional developer work using an existing Pillow installation:

```powershell
python Scripts/generate_gallery_thumbnails.py
npm --prefix Frontend/studio run build
```

Pillow is not needed by the standalone server or prebuilt application. No dependency was installed for this revision.

## Models, recorded findings and authorization

The preserved history contains the original six GPT-5.4 mini pilot evaluations and the later genuine Gemini 3.8 Flash lamp-identification result. The Gemini record has a strict match, normalized match and 100% field score. These selected examples are not benchmark-wide accuracy. The current backend can display saved successes while its live credentials are unconfigured.

Model cards distinguish recorded results from configured account access. Unconfigured models stay disabled. Backend keys, task/model-bound one-use consent, public-operator authorization and spending controls are retained. Standard-rate cost estimates are explicitly separated from billing charges; unknown costs stay unknown. No new paid requests were made during this UI revision.

The paired 40-task-plus-proof evaluation plan is still prepared, not executed. See [comparison setup](COMPARATIVE_EVALUATION_02.md) for model configuration, explicit authorization, estimates, resume behavior and exact commands.

## Generation and deployment

The exported generation request is the body accepted by `POST /api/generation/plan` or `/api/generation/start`: `environment`, `seed`, `count`, `ar`, `fault`. Preview/export do not render. The existing CLI alternative remains:

```bat
GENERATE.bat plan --environment industrial --count 1 --seed 20261205 --ar misaligned
GENERATE.bat run --environment industrial --count 1 --seed 20261205 --ar misaligned --ue-root YOUR_UNREAL_ENGINE_ROOT
```

These commands are documented for future authorized rendering; this revision did not rerun captures. The previously executed Unreal proof and independent measured-state checks remain included. A real generation job identifier is retained in browser session storage so navigation away from Task Factory does not lose polling. Candidate validation and human visual review still precede import/publication.

Mode A remains fully functional without Unreal. The current backend truthfully reports live generation unavailable. Windows launchers, Docker configuration and deployment architecture remain supported as documented in [deployment readiness](DEPLOYMENT.md). Docker runtime, public hosting and seven-day uptime have not been verified here. No hosting provider was selected.

## Tested commands

From the project root, using the configured Python environment:

```powershell
.venv-app/Scripts/python.exe -m unittest Backend.test_studio Backend.test_submission Backend.test_modes Backend.test_comparison Backend.test_gallery
node --experimental-strip-types Frontend/studio/tests/browsing.test.ts
npm --prefix Frontend/studio run build
.venv-app/Scripts/python.exe -m Backend.validation
```

Results: 56 application tests, 18 frontend assertions, production TypeScript/Vite build and 302 offline checks passed. SDK calls in tests use isolated mocks; they do not create production evaluation records. Browser checks cover gallery filters, deep links, comparison/zoom, model configuration status, real saved history, generation preview/export, guide exit and responsive layouts. Native fullscreen is implemented, but its native state was not conclusively observable in the embedded test browser; expanded viewing and 100% zoom were verified.

The revision 03 report and submission receipt are under `Reports`. The portable submission is `Submission/ARAssemblyGuard_2026-12-06_03.zip`; older sealed revisions remain unchanged. The historical `M_Surface` preservation exception remains documented in [reproducibility](REPRODUCIBILITY.md).
