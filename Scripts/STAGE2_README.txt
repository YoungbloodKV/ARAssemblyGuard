ARAssemblyGuard -- Stage 2

Open /Game/ARAssemblyGuard/Stage2/Prototype_Panel in the Content Browser.
Generator: Scripts/create_assembly_scene.py

RUN IN UNREAL EDITOR
1. Save any unrelated level you are editing.
2. Tools > Execute Python Script... > select create_assembly_scene.py.
   Alternatively, in the Output Log's Cmd field enter:
   py "PROJECT_ROOT/Scripts/create_assembly_scene.py"
3. The script saves Prototype_Panel and pilots AAG_camera_main.
4. Focus the viewport and press G to hide editor icons. F11 toggles immersive view.

COMPATIBILITY
Inspected UE 5.6.1, Python 3.11.8. Python Editor Script Plugin is active.
The initial Content directory contained no assets, including no imported Fab models.
The project descriptor targets 5.6. It contains no Modules declaration, and this
checkout has no Source directory. No C++ files or project settings were changed.

ASSETS
All cabinet, component, wire, furniture and environment geometry is temporary
procedural assembly of these installed engine meshes:
  /Engine/BasicShapes/Cube
  /Engine/BasicShapes/Cylinder
  /Engine/BasicShapes/Cone
Fifteen materials are generated under /Game/ARAssemblyGuard/Stage2/Materials.
Painted metal, steel, plastic and concrete use procedural noise and PBR values.
Labels derive from /Engine/EngineMaterials/DefaultTextMaterialOpaque, duplicated
into the generated folder; the original engine material is unchanged.
There are no external texture downloads or third-party model dependencies.
This is a detailed placeholder prototype, not a manufacturer-accurate assembly.

STABLE IDENTIFIERS
Actors have tags AAG.ID:<identifier> and ARAssemblyGuard.Stage2.v1.
Important IDs:
  panel          - cabinet and structural details
  component_a    - power supply, with attached housing/display/labels
  component_b    - three-pole circuit breaker, with attached switches/labels
  component_c    - terminal bank, with attached terminals/labels
  ar_overlay     - independently movable instruction, arrow and corner highlight
  camera_main    - baseline camera
  light_key, light_fill, light_top, light_workshop
AR target tag: AAG.Target:component_b
The baseline instruction is INSPECT COMPONENT B.
Components and overlay have independent roots; moving a root moves its children.
Cable routing belongs to the panel, separate from removable component assemblies.

RERUN BEHAVIOR
The script updates actors by stable ID rather than spawning duplicates. It resets
the generated scene to its baseline transforms, camera, lighting and instruction.
Only destinations carrying AAGGenerator=ARAssemblyGuard.Stage2.v1 are reused.
Unowned asset conflicts and dirty unrelated maps cause a safe stop.
Generated materials are reused; cyan/lamp emission is reset to the baseline.
No actors or assets are deleted. No unrelated levels are saved or modified.

FAB IMPORT GUIDANCE
Search terms:
  modular industrial electrical control cabinet
  DIN rail circuit breaker separate parts
  terminal block connector PBR
  industrial cable connector wiring harness
  industrial workshop props
Filter for free assets and Unreal Engine format where available. Confirm the
listing's license covers your intended use before manually acquiring/importing.
Prefer separate cabinet shells, breakers, switches, terminals and cables, with
usable pivots, centimetre scale, UVs and PBR materials. Avoid one fused mesh if
components need to move independently. For FBX imports, preserve separate meshes
rather than combining all parts. Import into /Game/Fab/Industrial or similar.

The generator has explicit ASSET_OVERRIDES entries for component_a/b/c. Supply
reviewed StaticMesh paths there to use imported models and preserve their materials.
When replacing an already-generated procedural component, use a new BASE/MAP
destination (MAP still named Prototype_Panel inside that new folder). The guard
prevents overlapping old placeholder parts with a newly supplied imported mesh.
Automated name matching is intentionally avoided: filenames cannot establish
licensing, suitability or which submesh is the independently movable component.

OUTPUT AND SCOPE
Saved/ARAssemblyGuard/stage2_manifest.json records IDs, source paths and baseline.
Saved/ARAssemblyGuard/stage2_verification.json records the executed final checks.
Saved/ARAssemblyGuard/Stage2_Preview.png is a single visual verification capture.
The generator itself does not capture images. Its render_verified field is false
because saving a map alone is not evidence of a successful rendered view.
Wrong targets, missing parts, rotations, overlay offsets, camera/light variations
are only future extension points. No benchmark variants or batch capture exist.
