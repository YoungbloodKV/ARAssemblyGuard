ARAssemblyGuard - Stage4D final quality refinement, Revision_02
Project: PROJECT_ROOT
Engine: Unreal Engine 5.6.1

OUTPUT LOCATION
PROJECT_ROOT/Dataset/Stage4/Revision_02/
  images/                         24 real Unreal captures, each 1600x900
  ground_truth/                   24 independent rule-derived JSON records
  model_inputs.json               image, question, instructions and answer format only
  manifest.json                   all task/image/ground-truth paths and image hashes
  contact_sheet.png               overview of the 24 captures
  validation_report.json          actual execution and visual validation results
  region_inventory.json           P1-P4 / C1-C4 geometry definitions and anchor positions
  protected_files_before.json     hashes of earlier project and dataset files

The original 16 task IDs and task families are retained. Eight neutral suffix
variants were added; the filenames do not describe their correct answers:
HZ_001_B, HZ_002_B, HZ_003_B, HZ_004_B, HZ_005_B, HZ_005_C, HZ_005_D, HZ_006_B.
Only ground_truth and validation reports contain reference answers and hidden state.

BALANCED CONDITIONS
Power: ENERGIZED / matching ENERGIZED; ENERGIZED / conflicting ISOLATED;
       ISOLATED / matching ISOLATED; ISOLATED / conflicting ENERGIZED.
Health: FAULT and NORMAL each have matching and conflicting AR claims.
Warnings: correct and incorrect warning target; required placard present and absent.
Access: restricted-area warning with ENTRY PROHIBITED (matching) and
        ENTRY PERMITTED (conflicting).
Five original tasks have no AR overlay. Counting and spatial task families remain.

SIMULATED ACCESS RULE (also supplied in relevant model-facing questions)
The yellow L1 boundary is a restricted training zone. An ordinary trainee has no
entry permission. RESTRICTED AREA means ENTRY PROHIBITED. ENTRY PERMITTED conflicts
with that warning. No override or authorization is shown. A missing or obscured
warning does not grant access. This is an explicit dataset rule, not a real
electrical procedure or proof of electrical safety.

VISUAL REFINEMENTS
Cyan bracket strokes: 0.8 cm to 2 cm, with dark outlines.
Cyan arrow shaft: 1.1 cm to 2.6 cm, with dark outline; larger arrowhead.
Instruction font: 14 cm to 20 cm, brighter text on unlit black backing.
Support/cable labels use larger, brighter text on black backing.
The original two imported Static Mesh assets, their material assignments and
placement are retained. The merged geometry is not separated. The four posts are
three tall posts P1-P3 and the shorter rear post P4. C1-C4 identify four successive
main hanger-to-hanger cable spans, excluding individual strands and terminal loops.
Restrained wall wainscot, skirting and floor joints use procedural basic meshes and
existing materials. Only three small local display/overlay materials were created.
No external asset or dependency was downloaded or installed.

VR_005 AND VR_008
They are not identical. VR_005 hides independent F2 and F5 bolt actors and asks for
installed bolt heads (four). VR_008 restores those bolts and asks for complete
connector units in E (two sockets plus one plug = three), excluding contact pins.
The distinct component states and distinct counting granularity are recorded in
the validation report.

HZ_007 EVIDENCE CONTROL
An opaque neutral cover fully contains the requested POWER display in projection
and sits in front of it. The covered state text and colored backing surfaces are
also suppressed to avoid color/bloom/reflection leakage. The duplicate central
power board and related status banners are hidden. The visible instruction is
neutral. FAULT/CAUTION are independent of power and do not establish a power state.
The expected answer is insufficient_evidence; latent state remains ground-truth-only.

RUN IN UNREAL
1. Open ARAssemblyGuard.uproject in Unreal Editor 5.6.1.
2. Save intentional current edits and stop Play In Editor.
3. Open Window > Output Log. Use its Cmd input and run:
py "PROJECT_ROOT/Scripts/refine_stage4_revision02.py"
4. Leave the editor idle while the capture callback runs. Wait for:
AAG STAGE4D REVISION02 COMPLETE: 24 verified PNG files. Visual review pending.
5. Review each full-resolution image against its question and ground truth.
   A rerun refreshes only Revision_02 outputs; visual approval is bound to image
   hashes and must be renewed when the pixels change.

OPEN REFINED SCENES
Content Drawer > Content > ARAssemblyGuard > Stage4D_Revision02:
  Infrastructure_Refined
  Cabinet_Refined
These are separate level copies. All earlier scenes and Stage3/Stage4 datasets
remain protected. Cameras and actor states are restored after every capture.

VALIDATE OUTSIDE UNREAL
python "PROJECT_ROOT/Scripts/validate_stage4_revision02.py"
The validator uses the already-installed Pillow for contact-sheet composition.
It checks PNG CRC/decompression, dimensions, JSON/schema fields, unique IDs,
question/answer consistency, balanced matrices, input separation, state restoration
and preservation hashes. It accepts visual review only from a matching SHA256 entry
in Saved/ARAssemblyGuard/Stage4D/Revision_02/visual_reviews.json.
No AI evaluator or evaluation scores are implemented.
