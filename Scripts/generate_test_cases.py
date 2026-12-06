"""Stage 3: four deterministic Editor captures, isolated from Prototype_Panel.

Run via Tools > Execute Python Script. The asynchronous Slate tick runner lets
Unreal render between mutations; do not save/edit levels while it is running.
Cancel safely from Python: unreal._aag_stage3_runner.cancel()
Only Python's standard library and the installed Unreal Editor API are used.
Ground truth is computed from measured state, never from a visual model or the
scenario's declared error. Pixel readability remains a separate review step.
"""

import hashlib
import json
import math
from pathlib import Path
import re
import struct
import time
import traceback
import zlib

import unreal

SOURCE = "/Game/ARAssemblyGuard/Stage2/Prototype_Panel"
WORK = "/Game/ARAssemblyGuard/Stage3/Scenario_Working"
OWNER = "ARAssemblyGuard.Stage3.v1"
SIZE = (1600, 900)
TOLERANCE_CM = 12.0
SEED = 3001  # No random draws: all offsets, timings and camera values are fixed.
SCENARIOS = (
    {"id": "AR_001", "instruction": "Inspect Component B.", "operation": "baseline", "injected_error_category": "none"},
    {"id": "AR_002", "instruction": "Inspect Component B.", "operation": "target_c", "injected_error_category": "wrong_target"},
    {"id": "AR_003", "instruction": "Verify Component B is installed.", "operation": "hide_b", "injected_error_category": "missing_component"},
    {"id": "AR_004", "instruction": "Inspect Component B.", "operation": "offset", "offset_cm": [0, 0, -92], "injected_error_category": "misalignment"},
)
IDENTIFIER_PLATES = {"a_id_plate", "a_identifier", "a_label", "b_id_plate", "b_identifier", "b_label", "c_id_plate", "c_identifier", "c_label"}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, allow_nan=False), encoding="utf-8")
    temp.replace(path)


def xyz(v):
    return [float(v.x), float(v.y), float(v.z)]


def rotation(r):
    return [float(r.pitch), float(r.yaw), float(r.roll)]


def add(a, b):
    return [x+y for x,y in zip(a,b)]


def sub(a, b):
    return [x-y for x,y in zip(a,b)]


def dot(a, b):
    return sum(x*y for x,y in zip(a,b))


def xz_distance(a, b):
    return math.hypot(a[0]-b[0], a[2]-b[2])


def check_png(path):
    """Check complete PNG chunks/CRCs and decompress IDAT, with no packages."""
    data = Path(path).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Not a PNG")
    pos, payload, dims, ended = 8, bytearray(), None, False
    while pos + 12 <= len(data):
        count = struct.unpack(">I", data[pos:pos+4])[0]
        kind = data[pos+4:pos+8]
        block = data[pos+8:pos+8+count]
        checksum = data[pos+8+count:pos+12+count]
        if len(checksum) != 4 or zlib.crc32(kind+block) & 0xffffffff != struct.unpack(">I", checksum)[0]:
            raise ValueError("Incomplete PNG or CRC mismatch")
        if kind == b"IHDR":
            dims = struct.unpack(">II", block[:8])
        elif kind == b"IDAT":
            payload.extend(block)
        elif kind == b"IEND":
            ended = True
            break
        pos += count+12
    if not ended or dims != SIZE or not zlib.decompress(payload):
        raise ValueError("PNG dimensions or pixel stream invalid")
    return {"width": dims[0], "height": dims[1], "bytes": len(data), "sha256": sha(path), "png_integrity": "passed"}


def collect(es):
    items = {}
    all_actors = es.get_all_level_actors()
    for actor in all_actors:
        ids = [str(t)[7:] for t in actor.tags if str(t).startswith("AAG.ID:")]
        if len(ids) != 1 or ids[0] in items:
            raise RuntimeError("Expected exactly one unique stable ID per actor: " + actor.get_actor_label())
        items[ids[0]] = actor
    if len(items) != 313:
        raise RuntimeError("Expected saved Stage 2 hierarchy of 313 actors; found " + str(len(items)))
    return items


def snapshot(items):
    paths = {a.get_path_name(): uid for uid,a in items.items()}
    result = {}
    for uid,a in items.items():
        parent = a.get_attach_parent_actor()
        comp_states = {}
        for c in a.get_components_by_class(unreal.SceneComponent):
            comp_states[c.get_name()] = {
                "visible": bool(c.get_editor_property("visible")),
                "hidden_in_game": bool(c.get_editor_property("hidden_in_game")),
            }
        tc = a.get_component_by_class(unreal.TextRenderComponent)
        result[uid] = {
            "location": xyz(a.get_actor_location()), "rotation": rotation(a.get_actor_rotation()),
            "scale": xyz(a.get_actor_scale3d()), "parent": paths.get(parent.get_path_name()) if parent else None,
            "hidden": bool(a.get_editor_property("hidden")),
            "hidden_editor": bool(a.is_temporarily_hidden_in_editor(False)),
            "tags": [str(t) for t in a.tags], "label": a.get_actor_label(),
            "components": comp_states,
            "text": str(tc.get_editor_property("text")) if tc else None,
            "text_size": float(tc.get_editor_property("world_size")) if tc else None,
        }
    return result


def equivalent(a, b):
    if a.keys() != b.keys():
        return False
    for uid in a:
        for field in a[uid]:
            if field in ("location", "rotation", "scale"):
                if any(abs(x-y) > 0.001 for x,y in zip(a[uid][field],b[uid][field])):
                    return False
            elif a[uid][field] != b[uid][field]:
                return False
    return True


class ScenarioRunner:
    def __init__(self):
        self.project = Path(unreal.Paths.project_dir()).resolve()
        self.dataset = self.project / "Dataset"
        self.evidence = self.project / "Saved/ARAssemblyGuard/Stage3"
        self.es = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        self.ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        self.eal = unreal.EditorAssetLibrary
        self.items = None
        self.baseline = None
        self.handle = None
        self.running = False
        self.task = None
        self.records = []
        self.index = 0
        self.phase = "idle"
        self.last_png = None
        self.stable_png_ticks = 0
        self.source_state = None
        self.content_hashes = {}

    def content_fingerprints(self):
        return {str(p.relative_to(self.project)): sha(p)
                for p in (self.project/"Content").rglob("*")
                if p.is_file() and p.suffix in (".uasset", ".umap")
                and "ARAssemblyGuard/Stage3/" not in p.relative_to(self.project).as_posix()}

    def start(self):
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("Save your current level first; Stage 3 never saves unrelated dirty maps.")
        if self.ls.is_in_play_in_editor():
            raise RuntimeError("Stop Play In Editor before generating the dataset.")
        manifest = self.dataset/"manifest.json"
        if self.dataset.exists() and any(self.dataset.iterdir()):
            if not manifest.exists() or json.loads(manifest.read_text(encoding="utf-8-sig")).get("generator") != OWNER:
                raise RuntimeError("Dataset exists without this generator's ownership marker; refusing to replace it.")
        self.content_hashes = self.content_fingerprints()
        self.source_hash = sha(self.project/"Content/ARAssemblyGuard/Stage2/Prototype_Panel.umap")
        current = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]
        self.ls.eject_pilot_level_actor()
        if current != SOURCE and not self.ls.load_level(SOURCE):
            raise RuntimeError("Cannot load Prototype_Panel")
        source_items = collect(self.es)
        self.source_state = snapshot(source_items)
        # The actual saved hierarchy is inspected before the working map is made.
        for uid in ("component_a", "component_b", "component_c", "ar_overlay", "camera_main", "ar_instruction", "ar_arrow_head"):
            if uid not in source_items:
                raise RuntimeError("Missing required actor " + uid)
        for uid in ("component_a", "component_b", "component_c", "ar_overlay"):
            if self.source_state[uid]["parent"] is not None:
                raise RuntimeError("Expected independent assembly root: " + uid)
        write_json(self.evidence/"source_actor_snapshot.json", self.source_state)
        write_json(self.evidence/"source_content_sha256.json", self.content_hashes)
        source_items = None
        if self.eal.does_asset_exist(WORK):
            # Do not load a UWorld with load_asset before LoadLevel: UE 5.6
            # can retain it as a standalone world and fail map-cleanup GC.
            # Open the existing map read-only, then validate before mutation.
            if not self.ls.load_level(WORK):
                raise RuntimeError("Working level load failed")
            work = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
            if self.eal.get_metadata_tag(work,"AAGStage3Owner") != OWNER:
                raise RuntimeError("Refusing to replace unowned working map")
            if self.eal.get_metadata_tag(work,"AAGSourceSHA256") != self.source_hash:
                raise RuntimeError("Source map changed: choose a fresh WORK path to keep previous work intact")
            work = None
        else:
            if not self.ls.new_level_from_template(WORK,SOURCE):
                raise RuntimeError("Working level copy failed")
            world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
            self.eal.set_metadata_tag(world,"AAGStage3Owner",OWNER)
            self.eal.set_metadata_tag(world,"AAGSourceSHA256",self.source_hash)
            if not self.ls.save_current_level():
                raise RuntimeError("Could not save isolated baseline working map")
        self.items = collect(self.es)
        self.baseline = snapshot(self.items)
        if not equivalent(self.source_state,self.baseline):
            raise RuntimeError("Working level does not exactly match the saved source state")
        self.order = sorted(self.items,key=self.depth)
        self.indicators = [uid for uid in self.items if uid.startswith("ar_bracket_") or uid in ("ar_arrow_head","ar_arrow_shaft")]
        if len(self.indicators) != 10:
            raise RuntimeError("Unexpected AR indicator hierarchy")
        self.physical = {}
        for letter in "abc":
            uid = "component_"+letter
            self.physical[uid] = [k for k in self.items if self.descendant(k,uid) and k not in IDENTIFIER_PLATES]
        self.camera = self.items["camera_main"]
        cc = self.camera.get_component_by_class(unreal.CameraComponent)
        self.camera_config = {"id": "camera_main", "location_cm": xyz(self.camera.get_actor_location()),
                              "rotation_degrees": rotation(self.camera.get_actor_rotation()),
                              "horizontal_fov_degrees": float(cc.field_of_view),
                              "aspect_ratio": float(cc.aspect_ratio), "resolution": list(SIZE)}
        if abs(self.camera_config["aspect_ratio"]-SIZE[0]/SIZE[1])>0.001:
            raise RuntimeError("Camera aspect ratio and capture dimensions disagree")
        self.basis = [xyz(self.camera.get_actor_forward_vector()),xyz(self.camera.get_actor_right_vector()),xyz(self.camera.get_actor_up_vector())]
        self.anchor_tip_delta = sub(self.arrow_tip(),self.baseline["component_b"]["location"])
        self.baseline_center = self.highlight_center()
        self.component_bounds = {k:self.bounds(v) for k,v in self.physical.items()}
        for directory in (self.dataset/"images",self.dataset/"ground_truth"):
            directory.mkdir(parents=True,exist_ok=True)
        self.manifest = {
            "generator": OWNER, "status": "running", "engine": unreal.SystemLibrary.get_engine_version(),
            "source_level": SOURCE, "working_level": WORK, "source_map_sha256_before": self.source_hash,
            "scenario_count_requested": 4, "camera": self.camera_config,
            "reference_method": "deterministic measurements of visibility and AR geometry; no AI inference",
            "alignment_tolerance_cm": TOLERANCE_CM, "seed": SEED, "random_draws": 0,
            "visual_validation": "pending_review", "cases": [],
            "execution": "Unreal Editor Python with nonblocking Slate callbacks",
            "source_actor_count_before": len(self.source_state),
        }
        write_json(self.dataset/"manifest.json",self.manifest)
        # Only image paths and questions: no categories, target IDs, or answers.
        write_json(self.dataset/"model_inputs.json", [
            {"image": "images/"+s["id"]+".png", "question": self.question(s["instruction"])} for s in SCENARIOS])
        unreal.AutomationLibrary.finish_loading_before_screenshot()
        self.running = True
        self.phase = "apply"
        self.handle = unreal.register_slate_post_tick_callback(self.tick)
        unreal.log("ARAssemblyGuard Stage 3: scheduled exactly four cases; keep the editor idle until completion.")

    @staticmethod
    def question(instruction):
        return (instruction + " Is this AR-guided verification consistent with the visible assembly? "
                "Answer correct, wrong_target, missing_component, or misalignment, and briefly explain the visual evidence. "
                "Use wrong_target when the arrow tip and highlight identify another labeled component; "
                "use misalignment when they are displaced away from all labeled component locations.")

    def depth(self, uid):
        value, parent = 0, self.baseline[uid]["parent"]
        while parent:
            value += 1
            parent = self.baseline[parent]["parent"]
        return value

    def descendant(self, uid, ancestor):
        parent = self.baseline[uid]["parent"]
        while parent:
            if parent == ancestor:
                return True
            parent = self.baseline[parent]["parent"]
        return False

    def restore(self):
        if not self.items or not self.baseline:
            return
        for uid in self.order:
            a,s = self.items[uid],self.baseline[uid]
            a.set_actor_location(unreal.Vector(*s["location"]),False,False)
            a.set_actor_rotation(unreal.Rotator(pitch=s["rotation"][0],yaw=s["rotation"][1],roll=s["rotation"][2]),False)
            a.set_actor_scale3d(unreal.Vector(*s["scale"]))
            a.set_actor_hidden_in_game(s["hidden"])
            a.set_is_temporarily_hidden_in_editor(s["hidden_editor"])
            a.set_editor_property("tags",s["tags"])
            for c in a.get_components_by_class(unreal.SceneComponent):
                cs = s["components"][c.get_name()]
                c.set_visibility(cs["visible"],False)
                c.set_hidden_in_game(cs["hidden_in_game"],False)
            tc = a.get_component_by_class(unreal.TextRenderComponent)
            if tc:
                tc.set_text(s["text"])
                tc.set_world_size(s["text_size"])
        if not equivalent(self.baseline,snapshot(self.items)):
            raise RuntimeError("Baseline restoration mismatch")

    def view(self):
        self.es.clear_actor_selection_set()
        self.ls.pilot_level_actor(self.camera)
        self.ls.set_exact_camera_view(True)
        self.ls.editor_set_game_view(True)
        self.ls.editor_set_viewport_realtime(True)

    def apply(self, spec):
        self.restore()
        self.view()
        tc = self.items["ar_instruction"].get_component_by_class(unreal.TextRenderComponent)
        tc.set_text(spec["instruction"])
        # Longest question fits on the existing 230 cm instruction panel.
        tc.set_world_size(8.0 if len(spec["instruction"])>25 else 10.5)
        self.items["ar_step"].get_component_by_class(unreal.TextRenderComponent).set_text("VISUAL VERIFICATION  /  ASSEMBLY BAY 07")
        offset = [0,0,0]
        if spec["operation"] == "target_c":
            b,c = self.items["component_b"].get_actor_location(), self.items["component_c"].get_actor_location()
            offset = [c.x-b.x,0,c.z-b.z]
        elif spec["operation"] == "offset":
            offset = spec["offset_cm"]
        elif spec["operation"] == "hide_b":
            for uid in self.physical["component_b"]:
                a = self.items[uid]
                a.set_actor_hidden_in_game(True)
                a.set_is_temporarily_hidden_in_editor(True)
                for comp in a.get_components_by_class(unreal.SceneComponent):
                    comp.set_visibility(False,False)
                    comp.set_hidden_in_game(True,False)
        for uid in self.indicators:
            self.items[uid].set_actor_location(unreal.Vector(*add(self.baseline[uid]["location"],offset)),False,False)
        self.offset = offset
        self.ls.editor_invalidate_viewports()
        self.case_state = snapshot(self.items)
        self.active_spec = spec
        self.since = time.monotonic()
        self.frames = 0
        self.phase = "settle"
        unreal.log("ARAssemblyGuard Stage 3: settling " + spec["id"])

    def project_point(self, point):
        d = sub(point,self.camera_config["location_cm"])
        depth = dot(d,self.basis[0])
        if depth <= 0.01:
            return None
        focal = SIZE[0]/(2*math.tan(math.radians(self.camera_config["horizontal_fov_degrees"])/2))
        return [SIZE[0]/2+focal*dot(d,self.basis[1])/depth,
                SIZE[1]/2-focal*dot(d,self.basis[2])/depth]

    def bounds(self, ids):
        lo,hi = [float("inf")]*3,[-float("inf")]*3
        for uid in ids:
            a = self.items[uid]
            if not a.get_component_by_class(unreal.StaticMeshComponent):
                continue
            center,extent = a.get_actor_bounds(False,False)
            for i,(c,e) in enumerate(zip(xyz(center),xyz(extent))):
                lo[i],hi[i] = min(lo[i],c-e),max(hi[i],c+e)
        return {"min_cm":lo,"max_cm":hi}

    def projected_bounds(self, bounds):
        points = [self.project_point([x,y,z])
                  for x in (bounds["min_cm"][0],bounds["max_cm"][0])
                  for y in (bounds["min_cm"][1],bounds["max_cm"][1])
                  for z in (bounds["min_cm"][2],bounds["max_cm"][2])]
        if any(p is None for p in points):
            return None
        return [min(p[0] for p in points), min(p[1] for p in points),max(p[0] for p in points),max(p[1] for p in points)]

    def arrow_tip(self):
        a = self.items["ar_arrow_head"]
        # Built-in Cone is 100 cm tall; its +Z tip is +50 local centimetres.
        return add(xyz(a.get_actor_location()),[v*50*a.get_actor_scale3d().z for v in xyz(a.get_actor_up_vector())])

    def highlight_center(self):
        points = [xyz(a.get_actor_location()) for uid,a in self.items.items() if uid.startswith("ar_bracket_")]
        return [sum(p[i] for p in points)/len(points) for i in range(3)]

    def renderable_visible(self,uid):
        a = self.items[uid]
        if a.get_editor_property("hidden") or a.is_hidden_ed():
            return False
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        return bool(c and c.static_mesh and c.get_editor_property("visible") and not c.get_editor_property("hidden_in_game"))

    def measure(self,spec):
        """Classify observed state; operation/error category is not used here."""
        instruction = str(self.items["ar_instruction"].get_component_by_class(unreal.TextRenderComponent).get_editor_property("text"))
        intended = "component_"+re.search(r"Component\s+([ABC])",instruction).group(1).lower()
        presence = {}
        for root,ids in self.physical.items():
            mesh_ids = [uid for uid in ids if self.items[uid].get_component_by_class(unreal.StaticMeshComponent)]
            visible = [uid for uid in mesh_ids if self.renderable_visible(uid)]
            presence[root] = {"present":bool(visible),"state":"present" if len(visible)==len(mesh_ids) else "absent" if not visible else "partial",
                              "visible_mesh_count":len(visible),"total_physical_mesh_count":len(mesh_ids)}
        center,tip = self.highlight_center(),self.arrow_tip()
        distances = {}
        for root in self.physical:
            anchor = xyz(self.items[root].get_actor_location())
            expected_tip = add(anchor,self.anchor_tip_delta)
            distances[root] = {"highlight_center_error_cm":xz_distance(center,anchor),
                               "arrow_tip_error_cm":xz_distance(tip,expected_tip)}
            distances[root]["alignment_error_cm"] = max(distances[root].values())
        nearest = min(distances,key=lambda k:distances[k]["alignment_error_cm"])
        target = nearest if distances[nearest]["alignment_error_cm"]<=TOLERANCE_CM else None
        # Presence has priority; a marker over the empty B slot identifies its
        # mounting location, not a visible component. A nonmatching target beyond
        # tolerance is misalignment, not a guessed nearest component.
        if not presence[intended]["present"]:
            answer,reason = "missing_component","The required component has zero visible physical meshes."
        elif target is None:
            answer,reason = "misalignment","Neither arrow nor highlight is jointly aligned to a component within tolerance."
        elif target != intended:
            answer,reason = "wrong_target","The measured AR target differs from the component named in the visible instruction."
        else:
            answer,reason = "correct","The intended component is present and both indicators align within tolerance."
        points = {"instruction_center":xyz(self.items["ar_instruction"].get_actor_location()),"arrow_tip":tip,"highlight_center":center}
        points.update({root+"_mount":xyz(self.items[root].get_actor_location()) for root in self.physical})
        pixels = {k:self.project_point(v) for k,v in points.items()}
        in_frame = {k:p is not None and 0<=p[0]<SIZE[0] and 0<=p[1]<SIZE[1] for k,p in pixels.items()}
        delta_px = sub(self.project_point(center),self.project_point(self.baseline_center))
        instruction_component = self.items["ar_instruction"].get_component_by_class(unreal.TextRenderComponent)
        # Actor bounds also include the large editor billboard icon. Only the
        # rendered text component is relevant for image-space text bounds.
        ic,ie,_ = unreal.SystemLibrary.get_component_bounds(instruction_component)
        ibox = self.projected_bounds({"min_cm":sub(xyz(ic),xyz(ie)),"max_cm":add(xyz(ic),xyz(ie))})
        record = {
            "scene_id":spec["id"], "image_filename":spec["id"]+".png", "image_path":"images/"+spec["id"]+".png",
            "visible_instruction":instruction, "question":self.question(instruction), "intended_component":intended,
            "actual_ar_overlay_target": (target+"_mounting_location" if target and not presence[target]["present"] else target),
            "actual_target_slot":target,"nearest_component_slot":nearest,
            "component_presence_states":presence,"injected_error_category":spec["injected_error_category"],
            "correct_reference_answer":answer,"reference_reason":reason,
            "reference_rules":{"priority":["missing_component","misalignment_if_no_aligned_target","wrong_target","correct"],
                               "alignment_tolerance_cm":TOLERANCE_CM,"distance_plane":"panel XZ; overlay floats in front along Y",
                               "target_rule":"max(highlight center error, arrow-tip error) <= tolerance",
                               "target_tag_used_for_answer":False,"expected_tip_offset_cm":self.anchor_tip_delta},
            "reproducible_configuration":{"seed":SEED,"random_draws":0,"indicator_offset_world_cm":self.offset,
                                         "source_map_sha256":self.source_hash,"camera":self.camera_config,
                                         "settle_seconds_min":3,"settle_ticks_min":90,"capture_delay_seconds":2},
            "coordinates":{"world_cm":points,"image_pixels":pixels,"image_coordinate_origin":"top-left",
                           "projection":"pinhole from measured CameraActor horizontal FOV, position, forward/right/up axes; no depth/occlusion test",
                           "baseline_component_bounds_cm":self.component_bounds,
                           "component_projected_boxes_xyxy":{k:self.projected_bounds(v) for k,v in self.component_bounds.items()},
                           "instruction_projected_box_xyxy":ibox,"alignment_measurements":distances,
                           "indicator_displacement_cm":math.sqrt(dot(self.offset,self.offset)),
                           "highlight_displacement_pixels":math.hypot(*delta_px)},
            "validation":{"automatic_geometry_checks":{"anchor_centers_in_frame":in_frame,
                           "instruction_bbox_in_frame":bool(ibox and 0<=ibox[0]<ibox[2]<SIZE[0] and 0<=ibox[1]<ibox[3]<SIZE[1])},
                          "visual_review_status":"pending","manual_review_required":True,
                          "uncertainties":["Projection alone cannot prove text readability, occlusion, or visual correspondence; review the saved image."]},
        }
        if not all(in_frame.values()):
            raise RuntimeError("Required projected anchor outside frame")
        return record

    def tick(self,delta):
        try:
            self.step()
        except Exception:
            self.fail(traceback.format_exc())

    def step(self):
        if not self.running:
            return
        current = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]
        if current != WORK:
            raise RuntimeError("Active level changed during capture; refusing to mutate another level")
        if self.phase == "apply":
            self.apply(SCENARIOS[self.index])
        elif self.phase == "settle":
            self.frames += 1
            if time.monotonic()-self.since < 3 or self.frames < 90:
                return
            self.image_path = self.dataset/"images"/(SCENARIOS[self.index]["id"]+".png")
            self.previous_stamp = self.image_path.stat().st_mtime_ns if self.image_path.exists() else None
            self.capture_state = snapshot(self.items)
            if not equivalent(self.case_state,self.capture_state):
                raise RuntimeError("Scene edited while settling")
            self.pending_record = self.measure(self.active_spec)
            self.task = unreal.AutomationLibrary.take_high_res_screenshot(*SIZE,str(self.image_path),camera=self.camera,delay=2.0)
            if not self.task:
                raise RuntimeError("Unreal did not create a screenshot task")
            self.since = time.monotonic()
            self.last_png,self.stable_png_ticks = None,0
            self.phase = "capture"
        elif self.phase == "capture":
            if time.monotonic()-self.since>120:
                raise RuntimeError("Screenshot timed out")
            if not self.task.is_task_done() or not self.image_path.exists():
                return
            stat = self.image_path.stat()
            if stat.st_mtime_ns == self.previous_stamp:
                return
            stamp = (stat.st_mtime_ns,stat.st_size)
            self.stable_png_ticks = self.stable_png_ticks+1 if stamp == self.last_png else 0
            self.last_png = stamp
            if self.stable_png_ticks<3:
                return
            details = check_png(self.image_path)
            if not equivalent(self.capture_state,snapshot(self.items)):
                raise RuntimeError("Scene changed during screenshot capture")
            record = self.pending_record
            record["image_verification"] = details
            record["validation"]["capture_state_unchanged"] = True
            self.restore()
            record["validation"]["baseline_restored_after_capture"] = True
            write_json(self.dataset/"ground_truth"/(record["scene_id"]+".json"),record)
            self.records.append(record)
            self.manifest["cases"].append({"scene_id":record["scene_id"],"image":record["image_path"],
                                          "ground_truth":"ground_truth/"+record["scene_id"]+".json",
                                          "image_sha256":details["sha256"],"png_integrity":"passed","baseline_restored":True,
                                          "visual_review_status":"pending"})
            write_json(self.dataset/"manifest.json",self.manifest)
            unreal.log("ARAssemblyGuard Stage 3: saved and verified " + record["scene_id"] + " = " + record["correct_reference_answer"])
            self.index += 1
            if self.index == len(SCENARIOS):
                self.finish()
            else:
                self.phase = "apply"

    def unregister(self):
        if self.handle is not None:
            unreal.unregister_slate_post_tick_callback(self.handle)
            self.handle = None
        self.running = False

    def finish(self):
        self.unregister()
        self.restore()
        # Discard the working map's restored-but-dirty in-memory package. No
        # scenario state is ever saved to either source or working map.
        self.ls.eject_pilot_level_actor()
        self.items = None
        self.camera = None
        self.task = None
        if not self.ls.load_level(SOURCE):
            raise RuntimeError("Could not restore source editor view")
        restored = collect(self.es)
        if not equivalent(self.source_state,snapshot(restored)):
            raise RuntimeError("Reloaded source hierarchy differs from preflight")
        final_hashes = self.content_fingerprints()
        if final_hashes != self.content_hashes:
            raise RuntimeError("A pre-existing project asset changed during this run")
        self.ls.pilot_level_actor(restored["camera_main"])
        self.ls.set_exact_camera_view(True)
        self.ls.editor_set_game_view(True)
        self.manifest.update(status="complete",scenario_count_generated=len(self.records),
                             source_map_sha256_after=sha(self.project/"Content/ARAssemblyGuard/Stage2/Prototype_Panel.umap"),
                             source_actor_count_after=len(restored),source_hierarchy_restored=True,
                             all_preexisting_content_hashes_unchanged=True,
                             source_preservation_evidence="../Saved/ARAssemblyGuard/Stage3/source_content_sha256.json",
                             visual_validation="pending_review")
        write_json(self.dataset/"manifest.json",self.manifest)
        unreal.log("ARAssemblyGuard Stage 3 COMPLETE: 4 PNGs + 4 JSON records; 313 source actors intact; visual review pending.")

    def fail(self,message):
        self.unregister()
        recovery = "not attempted"
        try:
            current = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]
            if current == WORK and self.baseline:
                self.restore()
                self.ls.eject_pilot_level_actor()
                self.ls.load_level(SOURCE)
                recovery = "working state restored; source reloaded"
            else:
                recovery = "active level left untouched"
        except Exception as error:
            recovery = str(error)
        if hasattr(self,"manifest"):
            self.manifest.update(status="failed",error=message,recovery=recovery)
            write_json(self.dataset/"manifest.json",self.manifest)
        unreal.log_error("ARAssemblyGuard Stage 3 FAILED: " + message + "\nRecovery: " + recovery)

    def cancel(self):
        self.fail("Cancelled by user; completed output records are retained, incomplete cases are not reported as successful.")


def main():
    previous = getattr(unreal,"_aag_stage3_runner",None)
    if previous and previous.running:
        raise RuntimeError("Stage 3 is already running; wait or call unreal._aag_stage3_runner.cancel()")
    runner = ScenarioRunner()
    unreal._aag_stage3_runner = runner  # Keep tick state alive after script returns.
    try:
        runner.start()
    except Exception:
        runner.fail(traceback.format_exc())
        raise


if __name__ == "__main__":
    main()
