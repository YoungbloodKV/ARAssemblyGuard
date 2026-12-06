ARAssemblyGuard - Stage 5A Aviation Instrumentation
Project: PROJECT_ROOT
Engine: Unreal Engine 5.6.1

SCOPE
An editor-only aviation-inspired inspection fixture with physical round lamps,
analog needles, toggle levers, push buttons and a reflective metal console.
This is fictional training equipment, not a certified aircraft panel or aircraft
operating procedure. It creates 12 environment-verification baselines, not a new
benchmark question set. No evaluator, scores, playable mode or external assets.

OPEN THE LEVEL
Content Drawer > Content > ARAssemblyGuard > Stage5A >
Prototype_Aviation_Instrumentation
Asset path: /Game/ARAssemblyGuard/Stage5A/Prototype_Aviation_Instrumentation
File: PROJECT_ROOT/Content/ARAssemblyGuard/Stage5A/Prototype_Aviation_Instrumentation.umap

RERUN IN UNREAL
1. Save intentional edits in any unrelated level and stop Play In Editor.
2. Open Window > Output Log; use the Cmd input at the bottom.
3. Run this exact command:
py "PROJECT_ROOT/Scripts/create_aviation_scene.py"
4. Leave Unreal visible and idle while shaders and asynchronous captures finish.
   The script waits for rendering, screenshot-task completion, fresh file times,
   stable file sizes and valid PNG data. Completion is logged as:
   AAG STAGE5A CAPTURES COMPLETE: 12 verified PNGs; visual review pending.
5. Review the individual 1600x900 PNGs, then run the offline validator below.
   Visual approval is bound to the exact image SHA256; changed pixels require
   a new review. A completed render alone is not visual or reflection approval.

SCRIPT FILES
Scripts/create_aviation_scene.py  - Unreal entry point
Scripts/stage5_aviation.py       - owned assets, scene construction, controls,
                                 state readback and asynchronous capture
Scripts/stage5_spec.py           - deterministic configurations and fictional scales
Scripts/validate_stage5a.py      - offline PNG/state/integrity checks and contact sheet

OUTPUT ROOT
PROJECT_ROOT/Saved/ARAssemblyGuard/Stage5A/
  images/AV_001.png through AV_012.png
  configurations/AV_001.json through AV_012.json
  inventory.json                 identifiers, geometry, cameras and lighting
  fictional_specification.json    non-operational training rules
  build_report.json              actual build and second-pass identity check
  capture_report.json            actual screenshot completion and restoration
  verification_report.json       final integrity and visual verification
  visual_reviews.json            observations bound to individual image hashes
  reflection_review.json         paired rendered reflection observations
  contact_sheet.png              overview of all 12 baselines
  manifest.json                  exact image/configuration paths and hashes
  comparison_groups.json         eight verified pairs for future multi-image use
  automation_readiness.json       independent state schema, paired-view checks,
                                 simultaneous-state evidence and fictional rules
  protected_files_before.json    fingerprints of earlier work and settings

INSTRUMENTS
L01-L12: 12 independent round colored lenses with metal housings and unique IDs.
Red, amber, green, blue and white hardware colors remain fixed when switched off.
Active lamps have emissive output and a small linked colored point light; on/off
does not change camera exposure or environmental lighting. Brightness is 0.1-4.0.
Inactive lenses retain their base material and very small residual emission (0.05),
not an active lamp. The active emission multiplier is 250 * brightness.

G1 FLUX: 0-120 FU, nominal fictional band 40-80.
G2 SPIN: 0-300 RU, nominal fictional band 100-200.
G3 THERM: -30 to 90 TU, nominal fictional band 10-50.
Each gauge has 31 ticks, seven numeric labels, a green nominal arc and one movable
needle. Scale sweep is -135 to +135 degrees from vertical. Readback uses the
actual needle-root world up-vector, not the requested value:
  angle = degrees(atan2(-up.x, up.z))
  value = minimum + (angle + 135) / 270 * (maximum - minimum)
Units and nominal bands are invented and have no aircraft operational meaning.

SW1-SW6: six similar toggle levers with upper/lower physical position marks.
PB1-PB4: four similar round push buttons with seven-centimeter cap travel and
visible annular witness collars. Depressed black caps remain visible inside the
opening; released caps protrude in front. Switch and button geometry can be changed independently.
The exaggerated travel is intentional for an interpretable synthetic prototype.

CONTROL API (inside Unreal Python, after generation has finished)
import stage5_aviation as a
s = unreal._aag5_scene
cfg = a.spec.config(['L01','L03'], gauges={'G1':100.0}, switches={'SW2':'UP'})
cfg['lamps']['L03']['brightness'] = 0.5
cfg['lighting'] = 'low'
cfg['exposure'] = -6.5
cfg['inspection_position'] = [-280,-220,330]
cfg['inspection_target'] = [0,0,160]
cfg['occlusion'] = True
cfg['ar'].update(arrow=True, highlight=True, instruction=True, target='L03', text='INSPECT L03')
cfg['camera_overrides'] = {'Oblique': {'position':[300,-750,320]}}
a.configure(s,cfg)
s.view('Camera_Oblique')
actual = a.assert_configuration(s,cfg)
Restore: a.configure(s,a.spec.BASE)

Individual functions: set_lamp, set_gauge, set_switch, set_button, set_ar.
The full configure function sets every state deterministically. AR arrow, highlight
and instruction visibility are independent. All baselines except AV_012 omit AR.
The occluder is an independently movable actor group, initially covering L03.

LIGHTING AND CAMERAS
Presets: normal, low, directional, glare. Lamp, gauge and switch states remain
independent of these presets. Camera exposure is manual and separately configured.
Cameras: Overview, Indicators, Gauges, Controls, Oblique, LowLight, Reflection.
Lighting controls include ambient and key rectangles, a small directional
inspection source, a bright glare source, and per-lamp point lights.
No project rendering settings are changed. Lumen is already enabled in the project.
The reflection surface is real metallic geometry, not a texture of fake lights or
duplicated reflected actors. Reflections are evaluated from AV_009/AV_010 and are
claimed only if the paired visual review passes. Quality is camera-dependent.

BASELINES
AV_001 all lamps inactive, overview.
AV_002 L01/L03/L06/L08/L12 active, same overview.
AV_003 nine lamps active, SW1/SW3/SW6 up, PB2 pressed.
AV_004 same equipment states as AV_003, low-light environment.
AV_005 indicator close-up with selected active and inactive lenses.
AV_006 gauge close-up: G1=60, G2=150, G3=30.
AV_007 same gauge camera: G1=100, G2=50, G3=70.
AV_008 controls close-up: SW1/SW3/SW5 up; PB1/PB3 pressed.
AV_009 selected active lamps, reflective surface and glare.
AV_010 identical reflection camera and lighting, all lamps inactive.
AV_011 oblique view with directional inspection light and shadows.
AV_012 partial panel occlusion plus AR instruction and lamp target.

VALIDATE OUTSIDE UNREAL
python "PROJECT_ROOT/Scripts/validate_stage5a.py"
Pillow is already installed and is used only for image inspection/composition.
The validator checks PNG CRC, decompression, dimensions, file hashes, actual needle
angles, equipment state independence, prior-file integrity and visual-review hashes.
Pixel metrics support the review but do not substitute for examining reflections.

COMPARISON AND MULTIPLE-FAULT READINESS
The comparison manifest verifies pairs for on/off lamps, lighting-only variation,
different gauge readings, reflection control, overview/close-up, directional light,
partial occlusion, and control-position changes. Instrument-state fingerprints
exclude camera/lighting changes. AV_007 contains three simultaneous readings outside
their fictional nominal bands; AV_003 and AV_008 combine several independent states.
No benchmark questions, model predictions or evaluation scores are generated.
Clear reference views: AV_001/002/003/005/006/007/008.
Deliberately challenging views: AV_004/009/010/011/012.
Low-light controls have reduced contrast. Glare and shadows can obscure subtle
detail. AV_012 is partial occlusion: green indirect-light cues remain around L03;
do not treat it as a fully blinded power-status example. Use the paired clear view
when a future task requires evidence not available in its challenging image.

PRESERVATION AND RERUN BEHAVIOR
All new Unreal assets live under Content/ARAssemblyGuard/Stage5A. Earlier Content,
Dataset, Config and Scripts are fingerprinted before work and verified afterwards.
Builds refuse unowned destinations. Stable IDs are upserted; an immediate second
build checks that actor identities remain identical. Capture restores transforms,
visibility, materials' emission, light intensity and camera exposure after each
baseline. The saved baseline has all lamps inactive and needles at midscale.

API REFERENCES
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MaterialEditingLibrary?application_version=5.6
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/PostProcessSettings?application_version=5.6
Installed UE5.6 MaterialEditingLibrary.cpp returns false unconditionally from its
scalar/vector parameter setters. This script verifies the actual parameter value
with the corresponding getter instead of treating that return value as a failure.
