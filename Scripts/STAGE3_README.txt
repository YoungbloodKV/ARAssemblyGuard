ARAssemblyGuard -- Stage 3: four synthetic instruction verification cases

EXECUTION (Unreal Engine 5.6.1, Python Editor Script Plugin enabled)
1. Save any unrelated level currently being edited. Stop Play In Editor.
2. Tools > Execute Python Script... > Scripts/generate_test_cases.py.
   Alternatively, enter this exact command in the Output Log's Cmd field:
   py "PROJECT_ROOT/Scripts/generate_test_cases.py"
3. Leave the editor idle while the asynchronous workflow runs. First-run loading
   can take longer than subsequent runs. No additional packages are needed.
4. Wait for "ARAssemblyGuard Stage 3 COMPLETE" in the Output Log and verify
   Dataset/manifest.json has status "complete" and four cases.
5. Inspect the four images. A new run resets visual review to pending; PNG and
   geometry checks alone are not OCR, occlusion checks, or visual approval.

Cancel from the Output Log's Python mode if needed:
   unreal._aag_stage3_runner.cancel()
An interrupted run is marked failed and must not be treated as a complete dataset.

PRESERVATION
The Stage 2 generator is not called. Prototype_Panel is only loaded and read.
A single copy is created at /Game/ARAssemblyGuard/Stage3/Scenario_Working using
LevelEditorSubsystem.new_level_from_template. Its existing 313 actor copies
are reused for all cases. No scene actors are spawned or deleted per scenario.
Transform, visibility, text and tag snapshots are restored after every capture.
Scenario changes are never saved. The source map is reloaded at completion.
All pre-existing .uasset/.umap hashes are compared before and after execution.
This includes the user's newly imported Fab models, which are left untouched.
The source hierarchy, tags, transforms, text and visibility are also compared.
The working map is reused only if its ownership and source-hash markers match.
A changed source requires choosing a new WORK path in the script.

SCENARIOS
AR_001: Inspect Component B. Baseline arrow/highlight on B.
AR_002: Inspect Component B. Indicator meshes shift 77 cm along world +X to C.
AR_003: Verify Component B is installed. Physical B meshes and their attached
        detail labels are hidden. The B nameplate, mounting rails and AR frame
        remain, showing the expected mounting location clearly.
AR_004: Inspect Component B. Indicators shift 92 cm down in world Z, away from
        all labeled components. The instruction banner stays readable in place.

CAPTURE
All images use the source level's saved camera_main, 1600 x 900 resolution,
fixed lighting and manual exposure. The actual camera transform is recorded;
it is read from the saved level, not copied from old generator constants.
After each mutation, Slate ticks continue for at least 3 seconds and 90 frames.
AutomationLibrary.take_high_res_screenshot adds a 2-second capture delay.
Completion waits for the task and a newly written, stable file, then checks
PNG signature, chunk CRCs, IDAT decompression, exact dimensions and SHA-256.
Scene state is checked for changes during capture before writing ground truth.
Rendering can differ at the pixel level across GPUs/driver versions or temporal
sampling. Geometry, camera, lighting, scenario offsets and answers are fixed.

REFERENCE RULES (computed without a visual model)
The intended component is parsed from the actual TextRender instruction.
Presence is measured from the physical component mesh visibility; nameplates
do not count as installed components. The actual AR target is measured from
the highlight center and arrow tip relative to component mounting anchors.
The baseline arrow-tip offset is calibrated from the saved correct B overlay.
Distance is measured on the panel's XZ plane, with tolerance 12 cm. Y is excluded
because simulated AR elements intentionally float in front of the hardware.
Both tip and highlight must align within tolerance to identify a target slot.
1. If the required component has no visible physical meshes: missing_component.
2. If no labeled component slot aligns within tolerance: misalignment.
3. If the aligned slot differs from the instruction: wrong_target.
4. Otherwise: correct.
The injected-error field and AAG.Target tags are not used to derive the answer.
For AR_003, the AR target is component_b_mounting_location; B is absent.
For AR_004, actual_ar_overlay_target is null rather than a guessed nearest part.

COORDINATES AND REVIEW
Ground truth stores component bounds, mounting anchors, arrow tip, highlight
center, world offsets, image projections and measured alignment errors.
Image coordinates use the measured camera's horizontal FOV and basis vectors,
with top-left origin and x right/y down. Bounding boxes are projected 3D bounds,
not segmentation masks. Projection does not establish line-of-sight visibility.
Any unreadable, occluded, ambiguous or clipped condition must be flagged for
manual review. Assistant visual review is separately identified in the JSON;
it never changes the independently computed reference answer.

OUTPUTS (relative to the exact project root below)
PROJECT_ROOT/

Scripts/generate_test_cases.py
Scripts/STAGE3_README.txt
Content/ARAssemblyGuard/Stage3/Scenario_Working.umap
Dataset/images/AR_001.png
Dataset/images/AR_002.png
Dataset/images/AR_003.png
Dataset/images/AR_004.png
Dataset/ground_truth/AR_001.json
Dataset/ground_truth/AR_002.json
Dataset/ground_truth/AR_003.json
Dataset/ground_truth/AR_004.json
Dataset/model_inputs.json   -- only image paths and neutral questions
Dataset/manifest.json       -- run status, source preservation and file hashes
Saved/ARAssemblyGuard/Stage3/source_actor_snapshot.json
Saved/ARAssemblyGuard/Stage3/source_content_sha256.json
Saved/ARAssemblyGuard/Stage3/review_and_validate.py
Saved/ARAssemblyGuard/Stage3/validation_report.json

VERIFIED RUN
All four captures were actually executed in Unreal Editor 5.6.1 and inspected
at 1600 x 900. Python syntax, PNG integrity, reference-rule recalculation and
model-input schema checks passed. All 313 source actors and all 24 pre-existing
content files were preserved. AR_004 displacement is 92 cm (12 cm tolerance),
or approximately 231.32 pixels at the highlight center. The top edge of the
banner backing is clipped, but all instruction characters remain visible.
No unresolved visual cases were found in this assistant review.
The offline audit pins the four inspected image hashes; it refuses to apply
these review results to changed images. Future captures require fresh review.

Only Dataset/model_inputs.json and its referenced images are intended for a
future model. Ground truth and manifest must remain separate from model input.
No AI evaluator, dashboard, additional scenarios or large dataset is included.
