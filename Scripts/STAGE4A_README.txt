ARAssemblyGuard -- Stage 4A: expanded electrical cabinet

OPEN THE SAVED LEVEL
1. In Unreal Editor, save any current work and stop Play In Editor.
2. Open the Content Drawer and navigate to:
   Content > ARAssemblyGuard > Stage4A
3. Double-click Prototype_Panel_Expanded.
   Unreal asset path:
   /Game/ARAssemblyGuard/Stage4A/Prototype_Panel_Expanded
4. To use the overview camera, select AAG4A_camera_expanded in the Outliner,
   right-click it and choose Pilot. Use Game View (G) to hide editor icons.

REGENERATE AND CAPTURE
Tools > Execute Python Script... > select:
PROJECT_ROOT/Scripts/create_expanded_panel.py

Alternatively, in the Output Log's Cmd field:
py "PROJECT_ROOT/Scripts/create_expanded_panel.py"

Leave the editor idle until "ARAssemblyGuard Stage 4A COMPLETE" appears.
The script uses the installed Unreal Python API and Python standard library.
It refuses unsaved map changes, PIE, an unowned destination, or a changed source.
It resets its own generated parts to baseline on rerun and replaces its own
inventory, verification report and overview image. Manual changes to generated
parts should be saved to a separate level before rebuilding.

COMPONENT INVENTORY
D -- component_d: blue modular auxiliary enclosure, removable cover, yellow
     asymmetric stripe, status display and four green terminals.
E -- component_e: e_socket_1 (S1), e_socket_2 (S2) and e_plug (P1).
     Each has four contacts and a visible offset key. P1 is displayed detached
     below the sockets. Socket labels remain as location references.
F -- component_f: f_bolt_01 through f_bolt_06, labeled F1 through F6.
     Each bolt has its own root and attached head/slot geometry. The six
     mounting washers, holes and F1-F6 labels stay when a bolt is hidden.
G -- component_g: g_source_connector (green SRC), g_destination_connector
     (blue DST), g_cable, g_source_plug and g_destination_plug.
     An orange routed cable joins both endpoint plugs; both start connected.

Each actor has a unique Outliner label AAG4A_<id> and stable tag AAG.ID:<id>.
D, E, F and G have independent movable roots. Child geometry follows parent
translations and rotations. Socket, plug and bolt roots can also move alone.
The main cabinet and new mounting-reference labels are separate from D-G.
All new geometry uses built-in Cube/Cylinder/Sphere meshes and existing Stage 2
materials. These are procedural prototype parts, not imported CAD/Fab models.

CONTROLS (AFTER RUNNING THE GENERATOR IN THE CURRENT EDITOR SESSION)
The live controller is unreal._aag_stage4a. Use Output Log Python mode.
Select a single bolt:
unreal._aag_stage4a.es.set_selected_level_actors([unreal._aag_stage4a.items['f_bolt_01']])

Hide/show an assembly, socket, plug or bolt, including its attached geometry:
unreal._aag_stage4a.set_assembly_visible('component_d', False)
unreal._aag_stage4a.set_assembly_visible('component_d', True)

Change either G endpoint independently (False disconnects; True reconnects):
unreal._aag_stage4a.set_cable_connection('source', False)
unreal._aag_stage4a.set_cable_connection('source', True)
unreal._aag_stage4a.set_cable_connection('destination', False)
unreal._aag_stage4a.set_cable_connection('destination', True)

The endpoint control moves the chosen plug and flexible cable end segment;
the fixed socket and other endpoint stay in place. It snaps relative to the
current connector transform. Editor visibility toggles do not alter the
component-specific visibility defaults of editor-only billboard icons.
The live controller must be recreated by rerunning the generator after an
editor restart or level switch; ordinary Outliner transforms work anytime.
No benchmark variations, screenshot test cases or AI evaluation are included.

PRESERVATION AND VERIFICATION
Prototype_Panel is copied once, never saved or modified. The 313 inherited
actors remain in the copy. Only the copied workshop bench and bins shift
270 cm to make space for the adjoining cabinet. A-C, their original camera
and the original AR overlay are retained without changes in the copy.
A separate camera and one fill light serve the expanded bay.
The generator performs two construction passes and checks identical object
paths, transforms, IDs and labels: no duplicated actors. It verifies movement,
rotation, hiding/showing and cable endpoint controls, restores baseline, saves,
reloads the source to compare its hierarchy, then reloads the expanded level.
The final overview uses 2560 x 1440, at least 5 seconds/150 ticks of settling
and a 2-second screenshot delay. The file must be fresh, stable, complete and
pass PNG CRC/decompression checks before success is reported.
All pre-existing Content .uasset/.umap files, Dataset files, Stage 3 evidence
and earlier generator scripts are SHA-256 checked before and after.
Visual review is separate from automated checks and is reset on each rerun.

EXACT OUTPUT PATHS
PROJECT_ROOT/Scripts/create_expanded_panel.py
PROJECT_ROOT/Scripts/STAGE4A_README.txt
PROJECT_ROOT/Content/ARAssemblyGuard/Stage4A/Prototype_Panel_Expanded.umap
PROJECT_ROOT/Saved/ARAssemblyGuard/Stage4A/Prototype_Panel_Expanded_Overview.png
PROJECT_ROOT/Saved/ARAssemblyGuard/Stage4A/component_inventory.json
PROJECT_ROOT/Saved/ARAssemblyGuard/Stage4A/verification_report.json
PROJECT_ROOT/Saved/ARAssemblyGuard/Stage4A/source_actor_snapshot.json
PROJECT_ROOT/Saved/ARAssemblyGuard/Stage4A/protected_files_before.json
