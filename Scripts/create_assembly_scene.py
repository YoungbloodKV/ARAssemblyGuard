"""Stage 2 only: build a repeatable electrical-panel prototype in Unreal Editor.

Run with Tools > Execute Python Script or the Output Log Cmd command:
py "C:/.../ARAssemblyGuard/Scripts/create_assembly_scene.py"

All distances are centimetres. Front is -Y, up is +Z. No dependencies.
Only assets marked with this generator's ownership metadata can be reused.
All important assemblies have separate movable roots and stable actor tags.
"""

import json
import math
from pathlib import Path

import unreal


OWNER = "ARAssemblyGuard.Stage2.v1"
BASE = "/Game/ARAssemblyGuard/Stage2"
MAP = BASE + "/Prototype_Panel"
META = "AAGGenerator"
ID_PREFIX = "AAG.ID:"

# Populate only after manually importing and reviewing a model. Imported meshes
# retain their own materials. fit_cm scales their bounds to the placeholder size.
# Asset paths are explicit because names cannot establish provenance or licensing.
ASSET_OVERRIDES = {
    "component_a": None,
    "component_b": None,
    "component_c": None,
}

PALETTE = {
    "Paint": ((0.18, 0.23, 0.25), 0.65, 0.38),
    "Backplate": ((0.39, 0.43, 0.44), 0.78, 0.4),
    "Steel": ((0.42, 0.48, 0.52), 0.92, 0.26),
    "White": ((0.72, 0.75, 0.70), 0.02, 0.46),
    "Black": ((0.018, 0.024, 0.029), 0.05, 0.5),
    "Orange": ((0.82, 0.19, 0.025), 0.05, 0.43),
    "Blue": ((0.016, 0.16, 0.42), 0.03, 0.42),
    "Red": ((0.47, 0.025, 0.018), 0.02, 0.4),
    "Green": ((0.035, 0.28, 0.10), 0.04, 0.4),
    "Yellow": ((0.83, 0.54, 0.045), 0.02, 0.5),
    "Concrete": ((0.16, 0.18, 0.19), 0.0, 0.87),
    "Wall": ((0.27, 0.31, 0.32), 0.0, 0.86),
    "Cyan": ((0.01, 0.70, 0.88), 0.0, 0.3),
    "Lamp": ((0.85, 0.92, 1.0), 0.0, 0.3),
}

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
by_id = {}
materials = {}
mesh_cache = {}
used_ids = set()
asset_inventory = []


def vec(xyz):
    return unreal.Vector(*xyz)


def own(asset):
    EAL.set_metadata_tag(asset, META, OWNER)


def owned(asset):
    return EAL.get_metadata_tag(asset, META) == OWNER


def guard_path(path):
    if EAL.does_asset_exist(path) and not owned(unreal.load_asset(path)):
        raise RuntimeError("Refusing to overwrite unowned asset: " + path)


def material(name, color, metal, rough):
    path = BASE + "/Materials/M_" + name
    if EAL.does_asset_exist(path):
        mat = unreal.load_asset(path)
        if name in ("Cyan", "Lamp"):
            node = MEL.get_material_property_input_node(mat, unreal.MaterialProperty.MP_EMISSIVE_COLOR)
            node.set_editor_property("constant", unreal.LinearColor(*(c * 64 for c in color), 1))
            MEL.recompile_material(mat)
            EAL.save_loaded_asset(mat)
        return mat
    mat = tools.create_asset("M_" + name, BASE + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    if not mat:
        raise RuntimeError("Material creation failed: " + path)
    own(mat)

    def expression(cls, **properties):
        node = MEL.create_material_expression(mat, cls)
        for key, value in properties.items():
            node.set_editor_property(key, value)
        return node

    base = expression(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(*color, 1))
    if name in ("Cyan", "Lamp"):
        mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
        base.set_editor_property("constant", unreal.LinearColor(*(c * 64 for c in color), 1))
        MEL.connect_material_property(base, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    else:
        # Fine world-space mottling supplies a seamless procedural texture.
        dark = expression(unreal.MaterialExpressionConstant3Vector,
                          constant=unreal.LinearColor(*(c * 0.82 for c in color), 1))
        noise = expression(unreal.MaterialExpressionNoise, scale=0.3 if name in ("Wall", "Concrete") else 4.0)
        blend = expression(unreal.MaterialExpressionLinearInterpolate)
        MEL.connect_material_expressions(dark, "", blend, "A")
        MEL.connect_material_expressions(base, "", blend, "B")
        MEL.connect_material_expressions(noise, "", blend, "Alpha")
        MEL.connect_material_property(blend, "", unreal.MaterialProperty.MP_BASE_COLOR)
        for value, prop in ((metal, unreal.MaterialProperty.MP_METALLIC), (rough, unreal.MaterialProperty.MP_ROUGHNESS)):
            scalar = expression(unreal.MaterialExpressionConstant, r=value)
            MEL.connect_material_property(scalar, "", prop)
    MEL.recompile_material(mat)
    if not EAL.save_loaded_asset(mat):
        raise RuntimeError("Could not save material " + path)
    return mat


def text_material():
    path = BASE + "/Materials/M_Labels"
    if EAL.does_asset_exist(path):
        return unreal.load_asset(path)
    mat = EAL.duplicate_asset("/Engine/EngineMaterials/DefaultTextMaterialOpaque", path)
    own(mat)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    color = MEL.create_material_expression(mat, unreal.MaterialExpressionVertexColor)
    strength = MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply)
    strength.set_editor_property("const_b", 64.0)
    MEL.connect_material_expressions(color, "", strength, "A")
    MEL.connect_material_property(strength, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(mat)
    EAL.save_loaded_asset(mat)
    return mat


def actor(uid, cls, location, rotation=(0, 0, 0), parent=None, role="detail"):
    if uid in used_ids:
        raise RuntimeError("Duplicate specification ID: " + uid)
    used_ids.add(uid)
    obj = by_id.get(uid)
    if obj and obj.get_class() != cls.static_class():
        raise RuntimeError("Actor class mismatch: " + uid)
    if obj is None:
        obj = actors.spawn_actor_from_class(cls, vec(location), unreal.Rotator(pitch=rotation[0], yaw=rotation[1], roll=rotation[2]))
    if obj is None:
        raise RuntimeError("Actor spawn failed: " + uid)
    by_id[uid] = obj
    obj.set_actor_label("AAG_" + uid)
    obj.set_editor_property("tags", [OWNER, ID_PREFIX + uid, "AAG.Role:" + role])
    obj.set_folder_path("ARAssemblyGuard/" + ("Overlay" if uid.startswith("ar_") else role))
    root = obj.root_component
    if root:
        root.set_mobility(unreal.ComponentMobility.MOVABLE)
    obj.set_actor_location(vec(location), False, False)
    obj.set_actor_rotation(unreal.Rotator(pitch=rotation[0], yaw=rotation[1], roll=rotation[2]), False)
    obj.set_actor_scale3d(vec((1, 1, 1)))
    if parent:
        rule = unreal.AttachmentRule.KEEP_WORLD
        obj.attach_to_actor(parent, "", rule, rule, rule, False)
    return obj


def group(uid, location, role):
    # Empty StaticMeshActor supplies an editor-visible transform and scene root.
    obj = actor(uid, unreal.StaticMeshActor, location, role=role)
    obj.static_mesh_component.set_static_mesh(None)
    return obj


def mesh(uid, location, size, mat, shape="Cube", rotation=(0, 0, 0), parent=None, role="detail"):
    obj = actor(uid, unreal.StaticMeshActor, location, rotation, parent, role)
    path = "/Engine/BasicShapes/" + shape
    if path not in mesh_cache:
        mesh_cache[path] = unreal.load_asset(path)
        if not mesh_cache[path]:
            raise RuntimeError("Missing built-in mesh: " + path)
    obj.static_mesh_component.set_static_mesh(mesh_cache[path])
    obj.static_mesh_component.set_material(0, materials[mat])
    obj.set_actor_scale3d(vec(tuple(v / 100.0 for v in size)))
    return obj


def text(uid, value, location, height=5, color=(220, 230, 230), parent=None):
    obj = actor(uid, unreal.TextRenderActor, location, (0, -90, 0), parent, "label")
    comp = obj.get_component_by_class(unreal.TextRenderComponent)
    comp.set_text(value)
    comp.set_world_size(height)
    comp.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
    comp.set_vertical_alignment(unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    comp.set_text_render_color(unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    comp.set_text_material(materials["Labels"])
    return obj


def rod(uid, start, end, radius, mat, parent=None):
    delta = vec(tuple(b - a for a, b in zip(start, end)))
    length = math.sqrt(sum(v * v for v in (delta.x, delta.y, delta.z)))
    rotation = unreal.MathLibrary.make_rot_from_z(delta)
    return mesh(uid, tuple((a+b)/2 for a, b in zip(start, end)), (radius*2, radius*2, length), mat,
                "Cylinder", (rotation.pitch, rotation.yaw, rotation.roll), parent)


def screw(uid, x, y, z, parent=None):
    mesh(uid, (x, y, z), (2.2, 2.2, 0.8), "Steel", "Cylinder", (90, 0, 0), parent)
    mesh(uid+"_slot", (x, y-0.46, z), (1.5, 0.1, 0.25), "Black", parent=parent)


def imported(uid, parent, center, fit_cm):
    path = ASSET_OVERRIDES.get(uid)
    if not path:
        return False
    asset = unreal.load_asset(path)
    if not isinstance(asset, unreal.StaticMesh):
        raise RuntimeError("Override must be an imported StaticMesh: " + str(path))
    obj = actor(uid+"_imported", unreal.StaticMeshActor, center, parent=parent)
    obj.static_mesh_component.set_static_mesh(asset)
    bounds = asset.get_bounding_box()
    extent = bounds.max - bounds.min
    scale = tuple(f / max(e, 0.001) for f, e in zip(fit_cm, (extent.x, extent.y, extent.z)))
    obj.set_actor_scale3d(vec(scale))
    midpoint = (bounds.max + bounds.min) * 0.5
    obj.set_actor_location(vec(tuple(c - m*s for c, m, s in zip(center, (midpoint.x, midpoint.y, midpoint.z), scale))), False, False)
    return True


def preflight():
    global asset_inventory
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    registry.scan_paths_synchronous(["/Game"], True)
    asset_inventory = [str(d.package_name) for d in registry.get_assets_by_path("/Game", recursive=True)
                       if not str(d.package_name).startswith(BASE + "/")]
    # Validate every destination and override BEFORE changing the current level.
    for path in [MAP, BASE + "/Materials/M_Labels"] + [BASE + "/Materials/M_" + n for n in PALETTE]:
        guard_path(path)
    for uid, path in ASSET_OVERRIDES.items():
        if path and not isinstance(unreal.load_asset(path), unreal.StaticMesh):
            raise RuntimeError("Invalid override for " + uid + ": " + str(path))
    dirty = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    if dirty:
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        if (world.get_path_name().split(".")[0] == MAP and owned(world)
                and all(p.get_name() == MAP for p in dirty)):
            # Preserve edits to our own map before resetting its baseline.
            if not levels.save_current_level():
                raise RuntimeError("Could not save the managed prototype before rerun")
        else:
            raise RuntimeError("Save your current level before running Stage 2; unsaved maps: " + str(dirty))


def build():
    preflight()
    if EAL.does_asset_exist(MAP):
        if not levels.load_level(MAP):
            raise RuntimeError("Could not load managed prototype")
    elif not levels.new_level(MAP):
        raise RuntimeError("Could not create prototype map")
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    own(world)
    levels.save_current_level()
    for obj in actors.get_all_level_actors():
        tags = [str(t) for t in obj.tags]
        if OWNER not in tags:
            continue
        ids = [t[len(ID_PREFIX):] for t in tags if t.startswith(ID_PREFIX)]
        if len(ids) != 1 or ids[0] in by_id:
            raise RuntimeError("Invalid/duplicate managed actor IDs")
        by_id[ids[0]] = obj
    # Guard override changes on a generated map: changing mesh families requires
    # a fresh destination so stale procedural parts cannot silently overlap.
    for uid, path in ASSET_OVERRIDES.items():
        if path and uid+"_body" in by_id:
            raise RuntimeError("Use a new MAP/BASE for imported replacements of " + uid)
        if not path and uid+"_imported" in by_id:
            raise RuntimeError("Restore the imported override for " + uid)
    for name, (color, metal, rough) in PALETTE.items():
        materials[name] = material(name, color, metal, rough)
    materials["Labels"] = text_material()

    panel = group("panel", (0, 0, 165), "panel")
    mesh("panel_shell", (0, 12, 165), (262, 18, 272), "Paint", parent=panel)
    mesh("panel_backplate", (0, -1, 165), (243, 7, 250), "Backplate", parent=panel)
    for x in (-128, 128):
        mesh("panel_side_"+str(x), (x, -10, 165), (6, 44, 272), "Paint", parent=panel)
        for z in (38, 292):
            screw("frame_bolt_%s_%s" % (x, z), x, -32.5, z, panel)
    for z in (32, 298):
        mesh("panel_edge_"+str(z), (0, -10, z), (262, 44, 6), "Paint", parent=panel)
    for x in (-95, 95):
        mesh("panel_foot_"+str(x), (x, 8, 14), (15, 35, 28), "Black", parent=panel)
    mesh("header_plate", (0, -7, 276), (214, 2, 23), "Black", parent=panel)
    text("header_title", "ARASSEMBLYGUARD  /  CONTROL UNIT 07", (0, -8.2, 279), 5.8, parent=panel)
    text("header_subtitle", "ASSEMBLY INSPECTION STATION     |     24 VDC", (0, -8.3, 271), 3.2, (145, 168, 175), panel)
    for z in (211, 151):
        mesh("din_rail_"+str(z), (0, -8, z), (223, 4, 8), "Steel", parent=panel)
        for offset in (-4, 4):
            mesh("rail_lip_%s_%s" % (z, offset), (0, -11, z+offset), (223, 2, 1), "Steel", parent=panel)
    for z in (250, 90):
        mesh("wire_duct_"+str(z), (0, -13, z), (223, 20, 16), "White", parent=panel)
        for i in range(38):
            mesh("duct_slot_%s_%s" % (z, i), (-107+i*5.8, -23.1, z), (1.5, 0.2, 11), "Black", parent=panel)

    a = group("component_a", (-76, -25, 181), "component")
    if not imported("component_a", a, (-76, -25, 181), (49, 36, 72)):
        mesh("component_a_body", (-76, -25, 181), (49, 36, 72), "White", parent=a)
        mesh("a_face", (-76, -44, 181), (44, 3, 62), "Paint", parent=a)
        for i in range(9):
            mesh("a_vent_"+str(i), (-76, -45.7, 190+i*2.5), (34, 0.4, 1.0), "Black", parent=a)
        mesh("a_display", (-76, -46, 172), (29, 1, 14), "Black", parent=a)
        text("a_display_text", "24.0 V", (-76, -46.8, 172), 5, (80, 240, 160), a)
        text("a_model", "DC POWER", (-76, -46.8, 158), 3.6, parent=a)
        for x in (-93, -59):
            screw("a_screw_"+str(x), x, -46, 151, a)

    b = group("component_b", (0, -27, 181), "component")
    if not imported("component_b", b, (0, -27, 181), (48, 40, 70)):
        mesh("component_b_body", (0, -27, 181), (49, 38, 72), "Black", parent=b)
        for i, x in enumerate((-16, 0, 16)):
            mesh("b_pole_"+str(i), (x, -30, 181), (15.2, 38, 70), "White", parent=b)
            mesh("b_switch_socket_"+str(i), (x, -49.5, 183), (12, 1.5, 22), "Black", parent=b)
            mesh("b_switch_"+str(i), (x, -52, 188), (10, 6, 10), "Orange", rotation=(-18, 0, 0), parent=b)
            text("b_rating_"+str(i), "C16", (x, -50, 165), 3.8, (35, 42, 42), b)
            for z in (152, 210):
                mesh("b_port_%s_%s" % (i, z), (x, -49.2, z), (9, 0.8, 7), "Black", parent=b)
                screw("b_screw_%s_%s" % (i, z), x, -50, z, b)
        mesh("b_ganged_handle", (0, -56, 188), (42, 4, 3.4), "Orange", parent=b)

    c = group("component_c", (77, -24, 181), "component")
    if not imported("component_c", c, (77, -24, 181), (51, 33, 66)):
        mesh("component_c_body", (77, -22, 181), (54, 25, 68), "Black", parent=c)
        for i in range(6):
            x = 55+i*8.8
            mesh("c_terminal_"+str(i), (x, -31, 181), (7.8, 25, 61), "Blue" if i<4 else "Green", parent=c)
            mesh("c_tab_"+str(i), (x, -45, 182), (6.4, 3, 11), "White", parent=c)
            text("c_number_"+str(i), str(i+1), (x, -47, 182), 3.2, (20, 30, 35), c)
            for z in (164, 200):
                screw("c_screw_%s_%s" % (i,z), x, -45, z, c)

    for uid, x, name, root in (("a", -76, "POWER SUPPLY", a), ("b", 0, "CIRCUIT BREAKER", b), ("c", 77, "TERMINAL BANK", c)):
        mesh(uid+"_id_plate", (x, -23, 232), (57, 2, 21), "Black", parent=root)
        text(uid+"_identifier", uid.upper(), (x-21, -24.2, 233), 10, (30, 220, 250) if uid=="b" else (232, 235, 230), root)
        text(uid+"_label", name, (x+6, -24.2, 232), 2.7, parent=root)

    # Separate cable routes, with deliberate bends and insulated conductors.
    for index, (x, mat) in enumerate(((-90,"Red"),(-76,"Black"),(-62,"Blue"),(-16,"Red"),(0,"Black"),(16,"Blue"),(57,"Blue"),(75,"Blue"),(93,"Green"))):
        points = [(x,-19,145),(x,-19,126-index%3*5),(x+8,-19,115-index%3*5),(x+8,-19,99)]
        for j in range(len(points)-1):
            rod("wire_lower_%s_%s" % (index,j), points[j], points[j+1], 1.05, mat, panel)
        rod("wire_upper_"+str(index), (x,-17,218), (x,-17,242), 0.95, mat, panel)
    mesh("warning_plate", (-52, -9, 59), (112, 2, 16), "Yellow", parent=panel)
    text("warning_text", "CAUTION  /  ISOLATE BEFORE SERVICE", (-52,-10.2,59), 3.8, (22,25,25), panel)
    text("serial", "AG-07   |   REV 02   |   PROTOTYPE", (64,-6,57), 3.4, (35,40,40), panel)

    # AR root is not attached to B: overlay and target can move independently.
    ar = group("ar_overlay", (0,-67,181), "overlay")
    ar.set_editor_property("tags", [OWNER, ID_PREFIX+"ar_overlay", "AAG.Role:overlay", "AAG.Target:component_b"])
    for x in (-29, 29):
        for z in (139,223):
            mesh("ar_bracket_h_%s_%s" % (x,z), (x+(-5 if x>0 else 5),-61,z), (10,0.9,0.9), "Cyan", parent=ar)
            mesh("ar_bracket_v_%s_%s" % (x,z), (x,-61,z+(-5 if z>181 else 5)), (0.9,0.9,10), "Cyan", parent=ar)
    mesh("ar_instruction_backing", (15,-65,342), (230,2,30), "Black", parent=ar)
    mesh("ar_instruction_topline", (15,-66.2,358), (230,0.8,0.8), "Cyan", parent=ar)
    text("ar_instruction", "INSPECT COMPONENT B", (15,-66.5,344), 10.5, (30,235,255), ar)
    text("ar_step", "01 / VISUAL CHECK     -     TARGET LOCKED", (15,-66.5,333), 3.8, (80,175,190), ar)
    rod("ar_arrow_shaft", (0,-63,325), (0,-63,239), 0.8, "Cyan", ar)
    # Cone apex points down, terminating immediately above B's highlight.
    mesh("ar_arrow_head", (0,-63,232), (7,7,14), "Cyan", "Cone", (180,0,0), ar)

    env = group("workshop", (0,0,0), "environment")
    mesh("floor", (0,0,-5), (1800,1600,10), "Concrete", parent=env)
    mesh("wall", (0,160,240), (1600,15,480), "Wall", parent=env)
    mesh("wall_lower", (0,150,65), (1600,4,130), "Paint", parent=env)
    for x in range(-700,701,175):
        mesh("wall_seam_"+str(x), (x,149,285), (1,0.8,310), "Black", parent=env)
    text("workshop_sign", "ASSEMBLY  /  BAY 07", (-390,139,300), 18, (155,174,175), env)
    mesh("bench_top", (-360,65,95), (240,95,8), "Steel", parent=env)
    for x in (-465,-255):
        for y in (28,100):
            mesh("bench_leg_%s_%s" % (x,y), (x,y,45), (8,8,90), "Paint", parent=env)
    for i in range(3):
        mesh("parts_bin_"+str(i), (-420+i*60,62,112), (42,45,26), "Blue", parent=env)
        mesh("bin_inset_"+str(i), (-420+i*60,38.8,116), (33,1,12), "Black", parent=env)
    for x in (315,470):
        mesh("rack_post_"+str(x), (x,95,148), (7,7,296), "Paint", parent=env)
    for z in (38,128,218):
        mesh("rack_shelf_"+str(z), (392,85,z), (170,70,5), "Steel", parent=env)
        for i in range(2):
            mesh("rack_case_%s_%s" % (z,i), (350+i*80,90,z+23), (58,45,40), "Black", parent=env)
    for x in (-170,170):
        mesh("floor_safety_line_"+str(x), (x,-90,0.2), (4,260,0.3), "Yellow", parent=env)
    mesh("floor_safety_front", (0,-218,0.2), (344,4,0.3), "Yellow", parent=env)
    for x in (-300,300):
        rod("wall_conduit_"+str(x), (x,138,160), (x,138,440), 2.3, "Steel", env)
        mesh("ceiling_fixture_"+str(x), (x,50,425), (145,35,6), "Black", parent=env)
        mesh("ceiling_light_"+str(x), (x,50,421), (130,25,1), "Lamp", parent=env)

    for uid, location, target, intensity, width, height, temp in (
        ("light_key", (-240,-280,400), (0,0,170), 16000,220,180,4800),
        ("light_fill", (280,-190,280), (0,0,170), 9500,180,220,6500),
        ("light_top", (0,40,420), (0,0,130), 11000,230,130,5700),
        ("light_workshop", (-300,-80,360), (-300,140,170), 7000,160,160,4700),
    ):
        rot = unreal.MathLibrary.find_look_at_rotation(vec(location), vec(target))
        light = actor(uid, unreal.RectLight, location, (rot.pitch,rot.yaw,rot.roll), role="lighting")
        comp = light.get_component_by_class(unreal.RectLightComponent)
        comp.set_editor_property("intensity_units", unreal.LightUnits.LUMENS)
        comp.set_intensity(intensity)
        comp.set_editor_property("source_width", width)
        comp.set_editor_property("source_height", height)
        comp.set_editor_property("attenuation_radius", 1600)
        comp.set_editor_property("use_temperature", True)
        comp.set_temperature(temp)

    camera_pos = (230,-800,300)
    look = unreal.MathLibrary.find_look_at_rotation(vec(camera_pos),vec((0,0,178)))
    camera = actor("camera_main", unreal.CameraActor, camera_pos, (look.pitch,look.yaw,look.roll), role="camera")
    cam = camera.get_component_by_class(unreal.CameraComponent)
    cam.set_field_of_view(48)
    cam.set_aspect_ratio(16/9)
    cam.set_editor_property("constrain_aspect_ratio", True)
    pp = cam.get_editor_property("post_process_settings")
    pp.set_editor_property("override_auto_exposure_method", True)
    pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    pp.set_editor_property("override_auto_exposure_bias", True)
    pp.set_editor_property("auto_exposure_bias", -7.0)
    pp.set_editor_property("override_auto_exposure_apply_physical_camera_exposure", True)
    pp.set_editor_property("auto_exposure_apply_physical_camera_exposure", False)
    pp.set_editor_property("override_bloom_intensity", True)
    pp.set_editor_property("bloom_intensity", 0.18)
    cam.set_editor_property("post_process_settings", pp)
    cam.set_editor_property("post_process_blend_weight", 1.0)
    if not levels.save_current_level():
        raise RuntimeError("Saving Prototype_Panel failed")
    levels.pilot_level_actor(camera)
    levels.set_exact_camera_view(True)
    levels.editor_set_game_view(True)

    # Verify the persisted actor identities and the baseline target association.
    scene_ids = [str(t)[len(ID_PREFIX):] for obj in actors.get_all_level_actors()
                 for t in obj.tags if str(t).startswith(ID_PREFIX)]
    if len(scene_ids) != len(set(scene_ids)):
        raise RuntimeError("Duplicate stable IDs in generated scene")
    if "AAG.Target:component_b" not in [str(t) for t in ar.tags]:
        raise RuntimeError("AR target association failed")
    report = {
        "generator": OWNER, "engine": unreal.SystemLibrary.get_engine_version(),
        "map": MAP, "actor_count": len(scene_ids), "ids": sorted(scene_ids),
        "components": {k: {"actor_id": k, "mesh": v or "procedural built-in placeholders"} for k,v in ASSET_OVERRIDES.items()},
        "ar": {"root_id": "ar_overlay", "instruction": "INSPECT COMPONENT B", "target_id": "component_b"},
        "camera_id": "camera_main", "lighting_ids": ["light_key","light_fill","light_top","light_workshop"],
        "mesh_paths": sorted(mesh_cache), "material_directory": BASE + "/Materials",
        "preexisting_project_assets": asset_inventory,
        "future_variations": ["wrong_target","missing_component","component_rotation","overlay_offset","camera","lighting"],
        "variations_implemented": False, "render_verified": False,
    }
    output = Path(unreal.Paths.project_saved_dir()) / "ARAssemblyGuard"
    output.mkdir(parents=True,exist_ok=True)
    (output / "stage2_manifest.json").write_text(json.dumps(report, indent=2),encoding="utf-8")
    unreal.log("ARAssemblyGuard: Stage 2 saved %s; %s unique actors; AR target=component_b" % (MAP,len(scene_ids)))


if __name__ == "__main__":
    build()
