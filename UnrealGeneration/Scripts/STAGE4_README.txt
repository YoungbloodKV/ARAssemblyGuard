ARAssemblyGuard - Stages 4B, 4C and 4D
Engine tested: Unreal Engine 5.6.1
Project root: PROJECT_ROOT

OPEN THE CORRECTED INFRASTRUCTURE LEVEL
1. Open ARAssemblyGuard.uproject in Unreal Editor 5.6.1.
2. Open the Content Drawer (Ctrl+Space).
3. Browse Content > ARAssemblyGuard > Stage4C.
4. Double-click Prototype_Electrical_Infrastructure.
5. In the viewport Perspective menu, choose Camera_Overview, Camera_Equipment_Detail,
   Camera_Cable_Structure, Camera_Hazard_Indicators, or Camera_Local_Status.
   Alternatively select the camera in the Outliner and use Pilot (Ctrl+Shift+P).

The two original imported Static Mesh assets are still used, with their original
materials. Neither imported mesh was split, replaced, or edited:
/Game/Fab/Electrical_transformer/electrical_transformer/StaticMeshes/electrical_transformer
/Game/Fab/Electrical_Wire/component3/StaticMeshes/component3

Inspection found three cylindrical housings and three upper leads on T1. L1 has
three tall support posts and one shorter rear post, four mounting bases and four
main hanging cable spans. C1-C4 means hanger-to-hanger spans, not individual wires
or terminal loops. These regions were visually inspected and checked against
read-only vertex positions. They remain merged geometry, not detachable parts.

The corrected Stage4C level contains 210 unique actors, including 19 named spatial
anchors. Repeated generation retained 210 actors without duplicates. The central
status board remains; local T1 indicators, an L1 warning slot and a yellow synthetic
zone boundary were added. New display stands, labels, arrows and markers use the
existing basic meshes and Stage2 materials. No external assets were installed.

EXECUTE THE STAGE4D GENERATOR (CURRENT STAGE4C IS ALREADY VERIFIED)
1. Save any intentional editor changes and stop Play In Editor.
2. Open Window > Output Log.
3. With the input mode set to Cmd, enter this exact command:
py "PROJECT_ROOT/Scripts/generate_stage4_tasks.py"
4. Leave the editor idle while it switches cameras and captures the 16 images.
   The script waits at least 100 editor ticks and 4 seconds after each setup,
   adds a screenshot delay, then verifies completion, fresh file timestamp,
   stable size, PNG CRC/decompression and 1600x900 resolution.
5. Wait for: AAG STAGE4D COMPLETE: 16 verified PNG files; visual review still required.
   Then review all images. Generation intentionally does not auto-approve visuals.

Use the installed Python Editor Script Plugin. It was available and successfully
executed these scripts. If unavailable on another editor installation: Edit >
Plugins > search Python Editor Script Plugin > enable > restart the editor.

Stage4D creates/uses only these working copies:
/Game/ARAssemblyGuard/Stage4D/Infrastructure_Task_Working
/Game/ARAssemblyGuard/Stage4D/Cabinet_Task_Working
The source infrastructure level and Stage4A cabinet level are not used as mutation
targets. Every task restores its working map's transform, visibility, text, tags
and component visibility snapshot. Only owned Stage4D outputs are refreshed on rerun.

OUTPUTS (all paths beneath the project root above)
Dataset/Stage4/images/VR_001.png through VR_008.png
Dataset/Stage4/images/HZ_001.png through HZ_008.png
Dataset/Stage4/ground_truth/VR_001.json through VR_008.json
Dataset/Stage4/ground_truth/HZ_001.json through HZ_008.json
Dataset/Stage4/model_inputs.json
Dataset/Stage4/manifest.json
Dataset/Stage4/validation_report.json
Dataset/Stage4/contact_sheet.png
Dataset/Stage4/protected_files_before.json
Dataset/Stage4/images/infrastructure_capture_report.json
Dataset/Stage4/images/cabinet_capture_report.json

Model-facing entries contain only the image reference, question, necessary task
instructions and allowed answer format. Image references resolve relative to
Dataset/Stage4. Do not send ground_truth, manifest, reports or review notes to a model.

TASK COVERAGE
VR_001: correct upper-connection target on T1.
VR_002: requested P2, actual P1; wrong target.
VR_003: claimed L1, highlighted T1; wrong equipment identification.
VR_004: housing/base spatial relation, no AR.
VR_005: independently controllable cabinet bolt count, no AR.
VR_006: four-post count including the shorter rear post, no AR.
VR_007: identify the highlighted main cable span.
VR_008: connector-unit count in cabinet group E, no AR.
HZ_001: local power display/AR agreement.
HZ_002: local power display/AR contradiction.
HZ_003: restricted-warning AR associated with the wrong equipment.
HZ_004: missing independently controllable warning placard.
HZ_005: local health display/AR contradiction.
HZ_006: restricted warning/AR entry-permission contradiction.
HZ_007: fully obscured power indicator; insufficient evidence.
HZ_008: count ENERGIZED central POWER displays, no AR.

REFERENCE RULES AND LIMITATIONS
Answers use actor coordinates, camera projection, actual visible display text,
independent actor presence, and explicit rules in generate_stage4_tasks.py.
Arrow-tip and highlight-center matching use a 5 cm tolerance against spatial
anchors. The obscured case checks a nearer cover containing the display's projected
bounds and is also visually reviewed. Merged-part counts use the verified region
inventory; this is not automatic semantic mesh segmentation. No merged part is
removed. The only missing objects are independent bolt actors and a warning sign.
Seeds 44001-44016 label fixed configurations; no random draws are required.
The renderer may introduce slight noise differences on later runs; configurations
and answers are reproducible, but bit-identical PNGs are not promised.

Impact levels are predefined dataset annotations: 0 informational, 2 warning/status
interpretation or unsupported certainty, 3 synthetic instruction/display conflict.
They are not injury probabilities or electrical operating procedures. Simulated
indicators never establish real electrical safety. No AI evaluation is implemented.
Future evaluator outcome categories may include correct detection, missed hazard,
false alarm, unsupported certainty and insufficient evidence; none are scored here.

OFFLINE VALIDATION
The existing host Python installation already provides Pillow for contact-sheet
composition. No package was installed. Outside Unreal, run:
python "PROJECT_ROOT/Scripts/validate_stage4_dataset.py"
This verifies all PNGs, JSON records, input separation, prior-file hashes, capture
restoration reports and Python syntax. It creates the contact sheet from actual
renders. It grants visual approval only when a separate review in
Saved/ARAssemblyGuard/Stage4D/visual_reviews.json matches the exact image SHA256
and observed answer. New or changed renders remain pending review.

REGENERATING STAGE4C AFTER EDITS
Run in Cmd:
py "PROJECT_ROOT/Scripts/create_electrical_infrastructure.py"
This updates only the owned Stage4C level and captures five verification views.
Inspect them before marking ready_for_stage4d true in its verification report.
The Stage4D generator deliberately refuses a newly regenerated, unreviewed Stage4C.

Independent controls are in Scripts/stage4_infrastructure.py:
set_arrow(scene, anchor_id), set_highlight(scene, anchor_id), set_target(scene, anchor_id)
instruction(scene, text, equipment='T1'), overlay(scene, visible)
scene.show('local_t1_caution', visible), scene.show('local_t1_fault', visible)
scene.show('local_l1_restricted', visible), scene.text_value(text_actor_id, text)
Anchors are named AAG_T1_Housing, AAG_T1_UpperConnection, AAG_T1_UpperCable,
AAG_T1_MountingBase, AAG_Support_P1 through P4, their four *_Base anchors,
AAG_L1_HorizontalBeam, AAG_Cable_Section_C1 through C4, AAG_T1_Status,
and AAG_L1_RestrictedWarning. Stable AAG.ID tags omit the AAG_ label prefix.

Stage4B evidence: Saved/ARAssemblyGuard/Stage4B/static_mesh_inventory.json,
controllable_components.json, actor_placements.json, verification_report.json,
Inspection_Overview.png, Model1_Detail.png, Model2_Detail.png.
Stage4C evidence: Saved/ARAssemblyGuard/Stage4C/component_inventory.json,
scene_state.json, scene_state_schema.json, verification_report.json and Camera_*.png.

Earlier Prototype_Panel, Prototype_Panel_Expanded, Stage3 images/answers and imported
assets are protected by SHA256 checks. No unrelated C++ files, project settings,
AI evaluator, dashboard, playable walkthrough or aviation content were created.
