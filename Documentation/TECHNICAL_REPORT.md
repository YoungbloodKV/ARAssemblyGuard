# ARAssemblyGuard technical report source

Current public release: 128 tasks / 134 images, a license-filtered subset of the unchanged local 138 / 144 benchmark. Ten overhead-support tasks are excluded. CPU-only hosting is approved according to the organizer confirmation supplied by the owner; live local Unreal generation remains separate. See SUBMISSION_CHECKLIST.md and THIRD_PARTY_NOTICES.md. Historical counts below describe the original research checkpoint.

## Problem and contribution

The project examines whether multimodal models can inspect physical equipment while distinguishing real geometry from potentially misleading AR content. Ordinary visual inspection tasks remain useful baseline controls. Advanced AR tasks require independently controlled three-dimensional geometry rather than merely adding a banner to a standard image.

The implementation separates an Unreal generation system from a portable evidence and evaluation application. Judges can use the latter without a renderer or live inference credentials.

## Architecture

`task_factory.plan` samples bounded deterministic configurations. `factory_unreal` applies those configurations to isolated copies of existing industrial, mechanical and aviation scenes through the installed Unreal Python API. `complexity_runtime` handles settling, screenshots, state readback, file verification and reset. `ar4_reference` calculates answers from measured transforms, component states, visibility evidence and explicit fictional tolerances. A separate visual-review gate prevents successful rendering from being mistaken for semantic validity.

FastAPI loads the frozen validated export and reviewed imports. React/TypeScript presents original images, multi-image sequences, optional comparisons, independent verification and saved model runs. Production React assets are served by the same FastAPI process. The UI does not require Node at runtime. Backend provider clients receive identical permitted evidence for paired model requests.

## Geometry and variation

Environment-specific procedural dressing replaces repeated auxiliary racks in the focused extension. Functional cable routing remains, while decorative crossing wires are hidden. Multi-mesh virtual components are cloned from physical source meshes into independent actors. Translation, rotation, scale, world-stale placement, camera drift, depth testing and explosion offsets are separate controls. Camera and optical variation are independent of equipment states.

The compact PCB has independently controlled ICs, capacitor bodies, pins, orientation marks and a solder-like bridge. The mechanical environment is a landing-gear-like inspection fixture. A gearbox was not built; no gear-train physics is claimed. All equipment rules and operational ranges are fictional.

## References and validity

Registration uses actual actor coordinates: position tolerance 5 cm, orientation 5 degrees and relative scale tolerance 5%, with a documented front-surface reference offset. Presence is calculated from physical actor state, not from ghost visibility. Optical and occlusion settings support evidence limitations but never automatically establish answerability. Images and question-specific references are reviewed together.

The canonical benchmark has 137 accepted tasks; one new, separately reviewed factory import brings the active library to 138. Three candidate tasks remain excluded: two camera sequences crop relevant mechanical components, and a localized-light lamp sequence makes inactive lenses ambiguous. Four earlier verification-only extension frames remain uncaptured and are not benchmark tasks. The new factory's actual same-seed and changed-seed editor audit is recorded separately.

## Evaluation findings and metrics

Six genuine GPT-5.4 mini calls are preserved, with strict exact-match accuracy 1/6 and controlled format-normalized accuracy 2/6. This selected pilot is too small and biased to characterize overall performance. Metrics distinguish field accuracy, missing/unexpected fields, narrow fault aliases, fault precision/recall/F1, ordered frame accuracy and temporal transition errors. Strict scores remain unchanged when a controlled alias or wrapper normalization is applied.

No new paid evaluation was executed during final integration. A 40-task evaluation plan samples five examples in each of eight capability strata. OpenAI batch execution requires explicit authorization, a request cap, an output-token cap, supplied pricing and a recorded-cost stopping threshold. That threshold can overshoot by one request; it is not a provider-side hard billing cap. Gemini 3.8 Flash has one additional genuine successful record; paired automated comparison remains prepared, not executed.

## Validation and limitations

Portable validation checks PNG CRC/decompression/scanline structure, SHA-256 integrity, safe relative paths, unique IDs, required fields, question-image correspondence, timestamp ordering, answer isolation and independent AR4/generated references. Eleven isolated mutations test rejection behavior. Five portable scoring tests and application integration tests run without paid calls. Original images are never mutated for testing.

Deterministic measured state is verified; pixel-identical Lumen/TAA images are not promised. Legacy AR classification and some metadata remain unaudited. Glare can make lens color misleading; multi-view tasks require sufficient combined evidence. Human review is still appropriate before broad release. The newest review explicitly identifies the coding agent as reviewer rather than claiming independent human review.

Docker configuration exists for the standalone studio, but Docker is not installed locally and was not executed. Cross-platform dependency installation and GPU/driver differences need independent-machine verification. The official organizer guide and 11-slide template were not present in the supplied workspace; this submission structure follows the user's brief without claiming independent organizer confirmation.
