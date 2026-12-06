"""Stage 4A only. Run in UE 5.6.1 via Tools > Execute Python Script.

Copies the saved Stage 2 world once, then upserts D-G in the owned copy.
No source asset/material or Stage 3 file is written. No external dependencies.
The retained unreal._aag_stage4a instance exposes assembly visibility and cable
connection controls; no fault scenarios or model evaluation are generated.
"""
import hashlib
import json
import math
from pathlib import Path
import struct
import time
import traceback
import zlib
import unreal

SOURCE = "/Game/ARAssemblyGuard/Stage2/Prototype_Panel"
LEVEL = "/Game/ARAssemblyGuard/Stage4A/Prototype_Panel_Expanded"
OWNER = "ARAssemblyGuard.Stage4A.v1"
MATERIALS = "/Game/ARAssemblyGuard/Stage2/Materials/"
RESOLUTION = (2560, 1440)


def xyz(v):
    return [float(v.x), float(v.y), float(v.z)]


def rot(r):
    return [float(r.pitch), float(r.yaw), float(r.roll)]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_json(p, value):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    temporary = p.with_suffix(p.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False), encoding="utf-8")
    temporary.replace(p)


def state(items):
    names = {a.get_path_name(): uid for uid, a in items.items()}
    result = {}
    for uid, a in items.items():
        p = a.get_attach_parent_actor()
        tc = a.get_component_by_class(unreal.TextRenderComponent)
        mc = a.get_component_by_class(unreal.StaticMeshComponent)
        result[uid] = {
            "location_cm": xyz(a.get_actor_location()), "rotation_degrees": rot(a.get_actor_rotation()),
            "scale": xyz(a.get_actor_scale3d()), "parent": names.get(p.get_path_name()) if p else None,
            "label": a.get_actor_label(), "tags": [str(t) for t in a.tags],
            "hidden": bool(a.get_editor_property("hidden")),
            "hidden_editor": bool(a.is_temporarily_hidden_in_editor(False)),
            "text": str(tc.text) if tc else None,
            "mesh": mc.static_mesh.get_path_name() if mc and mc.static_mesh else None,
            "materials": [m.get_path_name() if m else None for m in mc.get_materials()] if mc else [],
            "components": {c.get_name(): {"visible": bool(c.get_editor_property("visible")),
                "hidden_in_game": bool(c.get_editor_property("hidden_in_game"))}
                for c in a.get_components_by_class(unreal.SceneComponent)},
        }
    return result


def equivalent(a, b):
    if a.keys() != b.keys():
        return False
    for uid in a:
        for k in a[uid]:
            if k in ("location_cm", "rotation_degrees", "scale"):
                if any(abs(x-y) > 0.001 for x, y in zip(a[uid][k], b[uid][k])):
                    return False
            elif a[uid][k] != b[uid][k]:
                return False
    return True


class ExpandedPanel:
    def __init__(self):
        self.project = Path(unreal.Paths.project_dir()).resolve()
        self.output = self.project / "Saved/ARAssemblyGuard/Stage4A"
        self.es = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        self.ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        self.eal = unreal.EditorAssetLibrary
        self.items = {}
        self.materials = {}
        self.meshes = {}
        self.handle = None
        self.running = False
        self.report = None
        self.task = None
        self.connections = {"source": True, "destination": True}

    def world(self):
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

    def require_expanded(self):
        if self.world().get_path_name().split(".")[0] != LEVEL:
            raise RuntimeError("Open Prototype_Panel_Expanded before using Stage 4A controls")

    def collect(self):
        result = {}
        for a in self.es.get_all_level_actors():
            ids = [str(t)[7:] for t in a.tags if str(t).startswith("AAG.ID:")]
            if len(ids) != 1 or ids[0] in result:
                raise RuntimeError("Missing or duplicate stable ID: " + a.get_actor_label())
            result[ids[0]] = a
        labels = [a.get_actor_label() for a in result.values()]
        if len(labels) != len(set(labels)):
            raise RuntimeError("Duplicate actor labels")
        return result

    def protected_hashes(self):
        paths = []
        for p in (self.project/"Content").rglob("*"):
            if p.is_file() and p.suffix in (".umap", ".uasset") and "ARAssemblyGuard/Stage4A/" not in p.relative_to(self.project).as_posix():
                paths.append(p)
        for folder in ("Dataset", "Saved/ARAssemblyGuard/Stage3"):
            paths.extend(p for p in (self.project/folder).rglob("*") if p.is_file())
        paths.extend(self.project/"Scripts"/n for n in ("create_assembly_scene.py", "generate_test_cases.py", "STAGE3_README.txt"))
        return {p.relative_to(self.project).as_posix(): sha(p) for p in sorted(paths)}

    def start(self):
        if self.ls.is_in_play_in_editor():
            raise RuntimeError("Stop Play In Editor first")
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("Save current level edits first. Stage 4A never saves unrelated maps.")
        self.protected = self.protected_hashes()
        source_file = self.project/"Content/ARAssemblyGuard/Stage2/Prototype_Panel.umap"
        self.source_hash = sha(source_file)
        self.ls.eject_pilot_level_actor()
        if self.world().get_path_name().split(".")[0] != SOURCE and not self.ls.load_level(SOURCE):
            raise RuntimeError("Could not inspect source level")
        source = self.collect()
        if len(source) != 313:
            raise RuntimeError("Expected 313 actors in the preserved source")
        self.source_state = state(source)
        write_json(self.output/"source_actor_snapshot.json", self.source_state)
        write_json(self.output/"protected_files_before.json", self.protected)
        source = None
        if self.eal.does_asset_exist(LEVEL):
            # Never load a map using load_asset before LoadLevel (UE world GC).
            if not self.ls.load_level(LEVEL):
                raise RuntimeError("Could not load expanded level")
            if self.eal.get_metadata_tag(self.world(), "AAGStage4AOwner") != OWNER:
                raise RuntimeError("Expanded destination exists without ownership; refusing mutation")
            if self.eal.get_metadata_tag(self.world(), "AAGSourceSHA256") != self.source_hash:
                raise RuntimeError("Source changed; choose a new LEVEL path to preserve the prior expansion")
        else:
            if not self.ls.new_level_from_template(LEVEL, SOURCE):
                raise RuntimeError("Could not create independent expanded level")
            self.eal.set_metadata_tag(self.world(), "AAGStage4AOwner", OWNER)
            self.eal.set_metadata_tag(self.world(), "AAGSourceSHA256", self.source_hash)
            if not self.ls.save_current_level():
                raise RuntimeError("Could not save the baseline recovery copy")
        self.items = self.collect()
        for name in ("Paint", "Backplate", "Steel", "White", "Black", "Orange", "Blue", "Red", "Green", "Yellow", "Cyan", "Labels"):
            self.materials[name] = unreal.load_asset(MATERIALS+"M_"+name)
            if not self.materials[name]:
                raise RuntimeError("Missing existing material: " + name)
        for name in ("Cube", "Cylinder", "Sphere", "Cone"):
            self.meshes[name] = unreal.load_asset("/Engine/BasicShapes/"+name)
            if not self.meshes[name]:
                raise RuntimeError("Missing built-in mesh: " + name)
        self.report = {"generator": OWNER, "status": "building", "engine": unreal.SystemLibrary.get_engine_version(),
                       "level": LEVEL, "source_level": SOURCE, "source_actor_count": 313,
                       "source_map_sha256_before": self.source_hash, "resolution": list(RESOLUTION),
                       "visual_review": "pending", "test_cases_generated": 0, "external_assets_imported": 0}
        write_json(self.output/"verification_report.json", self.report)
        self.build()
        first = state(self.items)
        first_paths = {k: a.get_path_name() for k, a in self.items.items()}
        # A real second construction pass proves identity-preserving upserts.
        self.build()
        second = state(self.items)
        if not equivalent(first, second) or first_paths != {k:a.get_path_name() for k,a in self.items.items()}:
            raise RuntimeError("Second build changed actor identities or baseline state")
        self.report.update(actor_count=len(self.items), added_actor_count=len(self.items)-313,
                           build_passes_verified=2, duplicate_ids=0, duplicate_labels=0,
                           rerun_same_actor_objects=True, rerun_same_scene_state=True)
        self.verify_controls()
        self.verify_inherited()
        if not self.ls.save_current_level():
            raise RuntimeError("Expanded level save failed")
        saved_state = state(self.items)
        # Verify the saved level actually reloads, not merely an in-memory scene.
        self.ls.eject_pilot_level_actor()
        self.items = {}
        if not self.ls.load_level(SOURCE):
            raise RuntimeError("Source reload failed")
        source = self.collect()
        if not equivalent(self.source_state, state(source)):
            raise RuntimeError("Source hierarchy changed")
        source = None
        if not self.ls.load_level(LEVEL):
            raise RuntimeError("Saved expanded level reload failed")
        self.items = self.collect()
        if not equivalent(saved_state, state(self.items)):
            raise RuntimeError("Saved expanded level differs from verified state")
        self.report.update(saved_level_reload_verified=True, original_hierarchy_unchanged=True)
        self.write_inventory()
        self.view()
        unreal.AutomationLibrary.finish_loading_before_screenshot()
        self.capture_state = state(self.items)
        self.started = time.monotonic()
        self.frames = 0
        self.phase = "settle"
        self.running = True
        self.handle = unreal.register_slate_post_tick_callback(self.tick)
        unreal.log("ARAssemblyGuard Stage 4A: expanded level saved; settling overview capture.")

    def actor(self, uid, cls, loc, rotation=(0,0,0), parent=None, role="detail"):
        if uid in self.used:
            raise RuntimeError("Repeated specification ID: "+uid)
        self.used.add(uid)
        a = self.items.get(uid)
        if a and OWNER not in [str(t) for t in a.tags]:
            raise RuntimeError("Actor ID collides with inherited content: "+uid)
        if a and a.get_class() != cls.static_class():
            raise RuntimeError("Actor class changed: "+uid)
        r = unreal.Rotator(pitch=rotation[0], yaw=rotation[1], roll=rotation[2])
        if a is None:
            a = self.es.spawn_actor_from_class(cls, unreal.Vector(*loc), r)
        if not a:
            raise RuntimeError("Spawn failed: "+uid)
        self.items[uid] = a
        a.set_actor_label("AAG4A_"+uid)
        a.set_editor_property("tags", [OWNER, "AAG.ID:"+uid, "AAG.Role:"+role])
        a.set_folder_path("ARAssemblyGuard_Expanded/"+role)
        a.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        a.set_actor_location(unreal.Vector(*loc), False, False)
        a.set_actor_rotation(r, False)
        a.set_actor_scale3d(unreal.Vector(1,1,1))
        a.set_actor_hidden_in_game(False)
        a.set_is_temporarily_hidden_in_editor(False)
        # Editor sprite icons are not scene geometry. Preserve their game-hidden
        # state even when an entire assembly is shown after a visibility check.
        for icon in a.get_components_by_class(unreal.BillboardComponent):
            icon.set_hidden_in_game(True, False)
        if parent:
            rule = unreal.AttachmentRule.KEEP_WORLD
            a.attach_to_actor(self.items[parent], "", rule, rule, rule, False)
        return a

    def group(self, uid, loc, parent=None, role="assembly"):
        a = self.actor(uid, unreal.StaticMeshActor, loc, parent=parent, role=role)
        a.static_mesh_component.set_static_mesh(None)
        a.static_mesh_component.set_visibility(True, False)
        a.static_mesh_component.set_hidden_in_game(False, False)
        return a

    def mesh(self, uid, loc, size, material, shape="Cube", rotation=(0,0,0), parent=None, role="detail"):
        a = self.actor(uid, unreal.StaticMeshActor, loc, rotation, parent, role)
        c = a.static_mesh_component
        c.set_static_mesh(self.meshes[shape])
        c.set_material(0, self.materials[material])
        c.set_visibility(True, False)
        c.set_hidden_in_game(False, False)
        a.set_actor_scale3d(unreal.Vector(*(s/100.0 for s in size)))
        return a

    def text(self, uid, value, loc, height=5, parent=None, color=(224,234,234)):
        a = self.actor(uid, unreal.TextRenderActor, loc, (0,-90,0), parent, "labels")
        c = a.get_component_by_class(unreal.TextRenderComponent)
        c.set_text(value)
        c.set_world_size(height)
        c.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
        c.set_vertical_alignment(unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        c.set_text_render_color(unreal.Color(r=color[0],g=color[1],b=color[2],a=255))
        c.set_text_material(self.materials["Labels"])
        c.set_visibility(True,False)
        c.set_hidden_in_game(False,False)
        return a

    def rod(self, uid, start, end, radius, material, parent):
        delta = [b-a for a,b in zip(start,end)]
        length = math.sqrt(sum(v*v for v in delta))
        r = unreal.MathLibrary.make_rot_from_z(unreal.Vector(*delta))
        return self.mesh(uid, [(a+b)/2 for a,b in zip(start,end)], (radius*2,radius*2,length),
                         material,"Cylinder",rot(r),parent)

    def plate(self, uid, label, loc, width, parent, letter=None):
        x,y,z = loc
        self.mesh(uid+"_plate",loc,(width,2,17),"Black",parent=parent)
        if letter:
            self.text(uid+"_letter",letter,(x+width/2-9,y-1.3,z),10,parent,(40,220,245))
            self.text(uid+"_text",label,(x-7,y-1.3,z),4.0,parent)
        else:
            self.text(uid+"_text",label,(x,y-1.3,z),5,parent)

    def build(self):
        self.require_expanded()
        self.used = set()
        # Reset modified inherited scenery from the original saved transforms;
        # never apply relative deltas repeatedly on rerun.
        self.modified_inherited = []
        for uid,a in self.items.items():
            if uid in self.source_state and (uid.startswith("bench_") or uid.startswith("parts_bin_") or uid.startswith("bin_inset_")):
                p = self.source_state[uid]["location_cm"][:]
                p[0] -= 270
                a.set_actor_location(unreal.Vector(*p),False,False)
                self.modified_inherited.append(uid)
        self.group("expanded_cabinet",(-286,0,165),role="cabinet")
        p = "expanded_cabinet"
        self.mesh("exp_shell",(-286,12,165),(270,18,272),"Paint",parent=p)
        self.mesh("exp_backplate",(-286,-1,165),(252,7,250),"Backplate",parent=p)
        for x in (-418,-154):
            self.mesh("exp_side_"+str(x),(x,-10,165),(6,44,272),"Paint",parent=p)
        for z in (32,298):
            self.mesh("exp_edge_"+str(z),(-286,-10,z),(270,44,6),"Paint",parent=p)
        for x in (-386,-186):
            self.mesh("exp_foot_"+str(x),(x,8,14),(15,35,28),"Black",parent=p)
        self.mesh("exp_bridge",(-143,5,165),(24,15,268),"Steel",parent=p)
        self.plate("exp_header","AUXILIARY  /  CONNECTION BAY",(-286,-9,278),237,p)
        for z in (230,179):
            self.mesh("exp_din_"+str(z),(-286,-8,z),(239,5,7),"Steel",parent=p)
        self.mesh("exp_duct",(-286,-12,48),(239,18,13),"White",parent=p)
        for i in range(40):
            self.mesh("exp_duct_slot_%02d"%i,(-402+i*6,-21.2,48),(1.5,.3,9),"Black",parent=p)
        # Cabinet indicators are permanent mounting references, independent of
        # removable components. The source AR overlay stays on B.
        self.plate("d_id","AUXILIARY MODULE",(-222,-24,256),104,p,"D")
        self.plate("e_id","KEYED CONNECTORS",(-350,-24,256),119,p,"E")
        self.plate("f_id","MOUNTING FASTENERS",(-222,-24,153),104,p,"F")
        self.plate("g_id","CABLE ASSEMBLY",(-350,-24,153),119,p,"G")
        # D: a modular blue enclosure with a contrasting yellow stripe, removable
        # front cover and terminal strips. Its independent root is not the bay.
        self.group("component_d",(-222,-27,205),role="D_auxiliary")
        d = "component_d"
        self.mesh("d_housing",(-222,-25,205),(63,35,70),"Paint",parent=d)
        self.mesh("d_cover",(-222,-44,205),(58,5,64),"Blue",parent=d)
        self.mesh("d_orientation_stripe",(-244,-47,205),(7,1,58),"Yellow",parent=d)
        for i in range(7):
            self.mesh("d_vent_%02d"%i,(-216,-47,217+i*2.4),(34,.5,.9),"Black",parent=d)
        self.mesh("d_status_window",(-216,-47.3,197),(31,1,12),"Black",parent=d)
        self.text("d_status","AUX / 24 V",(-216,-48.1,197),4,d,(80,240,160))
        self.text("d_body_letter","D",(-222,-48,182),8,d)
        for i in range(4):
            x=-242+i*13
            self.mesh("d_terminal_%d"%i,(x,-30,169),(9,14,6),"Green",parent=d)
            self.mesh("d_terminal_pin_%d"%i,(x,-37.3,169),(3,3,1),"Steel","Cylinder",(0,0,90),d)
        # E: two individual socket actors, each with a one-sided key tab, four
        # visible contacts and a detachable keyed plug displayed immediately below.
        self.group("component_e",(-350,-27,210),role="E_connectors")
        for n,x in ((1,-320),(2,-381)):
            uid="e_socket_%d"%n
            self.group(uid,(x,-28,220),"component_e","E_connectors")
            self.mesh(uid+"_housing",(x,-27,220),(38,16,35),"White",parent=uid)
            self.mesh(uid+"_cavity",(x,-36,220),(27,2,25),"Black",parent=uid)
            self.mesh(uid+"_key",(x+9,-39,231),(7,6,6),"Orange",parent=uid)
            for j,(dx,dz) in enumerate(((-6,-6),(6,-6),(-6,6),(6,6))):
                self.mesh(uid+"_pin_%d"%j,(x+dx,-38,220+dz),(3.3,3.3,3),"Steel","Cylinder",(0,0,90),uid)
            self.mesh(uid+"_label_backing",(x,-35,242),(22,2,9),"Black",parent="component_e")
            self.text(uid+"_label","S%d"%n,(x,-38,242),5.5,"component_e")
        self.group("e_plug",(-350,-36,184),"component_e","E_connectors")
        self.mesh("e_plug_housing",(-350,-34,184),(34,19,20),"Orange",parent="e_plug")
        self.mesh("e_plug_face",(-350,-44,184),(28,2,16),"Black",parent="e_plug")
        self.mesh("e_plug_key",(-341,-45,194),(7,5,6),"Yellow",parent="e_plug")
        for j,(dx,dz) in enumerate(((-6,-6),(6,-6),(-6,6),(6,6))):
            self.mesh("e_plug_contact_%d"%j,(-350+dx,-46,184+dz),(3,3,3),"Steel","Cylinder",(0,0,90),"e_plug")
        self.text("e_plug_label","P1  /  KEY UP",(-350,-47,168),4.5,"component_e")
        # F: permanent six mount holes and labels, with six separate bolt roots.
        self.group("component_f",(-222,-18,106),role="F_fasteners")
        self.mesh("f_mounting_plate",(-222,-15,106),(105,5,78),"Paint",parent="component_f")
        for i,(x,z) in enumerate(( (x,z) for z in (125,91) for x in (-188,-222,-256)),1):
            uid="f_bolt_%02d"%i
            self.mesh("f_mount_%02d"%i,(x,-19,z),(14,14,2),"Steel","Cylinder",(0,0,90),"component_f","F_mounts")
            self.mesh("f_hole_%02d"%i,(x,-20.3,z),(9,9,1),"Black","Cylinder",(0,0,90),"component_f","F_mounts")
            self.group(uid,(x,-24,z),"component_f","F_fasteners")
            self.mesh(uid+"_head",(x,-24,z),(10,10,6),"Steel","Cylinder",(0,0,90),uid)
            self.mesh(uid+"_slot",(x,-27.2,z),(6,.3,1.3),"Black",parent=uid)
            self.mesh(uid+"_cross",(x,-27.4,z),(1.3,.3,6),"Black",parent=uid)
            self.text("f_mount_label_%02d"%i,"F%d"%i,(x,-24,z-12),5.7,"component_f")
        # G: fixed source/destination connectors and a complete removable cable
        # with independent endpoint plugs. Orange route is isolated from F holes.
        self.group("component_g",(-350,-20,106),role="G_cable")
        self.mesh("g_mounting_plate",(-350,-14,105),(111,5,79),"Paint",parent="component_g")
        for endpoint,x,mat,label in (("source",-313,"Green","SRC"),("destination",-388,"Blue","DST")):
            uid="g_"+endpoint+"_connector"
            self.group(uid,(x,-23,119),"component_g","G_connectors")
            self.mesh(uid+"_housing",(x,-23,119),(19,12,19),mat,parent=uid)
            self.mesh(uid+"_port",(x,-30,119),(12,2,12),"Black",parent=uid)
            self.text(uid+"_label",label,(x,-31,135),5.2,"component_g")
        self.group("g_cable",(-350,-37,95),"component_g","G_cable")
        for endpoint,x in (("source",-313),("destination",-388)):
            uid="g_"+endpoint+"_plug"
            self.group(uid,(x,-37,119),"g_cable","G_endpoints")
            self.mesh(uid+"_body",(x,-37,119),(13,14,13),"Black",parent=uid)
            self.mesh(uid+"_band",(x,-44.4,119),(11,1,6),"Orange",parent=uid)
            self.mesh(uid+"_boot",(x,-37,109),(8,9,10),"Orange",parent=uid)
        self.route_points=[[-313,-37,104],[-313,-37,85],[-325,-37,73],[-376,-37,73],[-388,-37,85],[-388,-37,104]]
        for i,(a,b) in enumerate(zip(self.route_points,self.route_points[1:])):
            self.rod("g_route_%02d"%i,a,b,2.4,"Orange","g_cable")
        for i,point in enumerate(self.route_points[1:-1],1):
            self.mesh("g_bend_%02d"%i,point,(4.8,4.8,4.8),"Orange","Sphere",parent="g_cable")
        self.text("g_cable_label","G / LINK 01",(-350,-41,91),4.8,"component_g")
        self.connections={"source":True,"destination":True}
        # A separate overview camera preserves the inherited camera_main actor.
        loc=(-145,-1080,325)
        r=unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*loc),unreal.Vector(-145,0,177))
        camera=self.actor("camera_expanded",unreal.CameraActor,loc,rot(r),role="camera")
        cc=camera.get_component_by_class(unreal.CameraComponent)
        cc.set_field_of_view(40)
        cc.set_aspect_ratio(16/9)
        cc.set_editor_property("constrain_aspect_ratio",True)
        cc.set_editor_property("post_process_settings",self.items["camera_main"].get_component_by_class(unreal.CameraComponent).get_editor_property("post_process_settings"))
        cc.set_editor_property("post_process_blend_weight",1.0)
        loc=(-485,-280,370)
        r=unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*loc),unreal.Vector(-286,0,165))
        light=self.actor("light_expanded",unreal.RectLight,loc,rot(r),role="lighting")
        lc=light.get_component_by_class(unreal.RectLightComponent)
        lc.set_editor_property("intensity_units",unreal.LightUnits.LUMENS)
        lc.set_intensity(18000)
        lc.set_editor_property("source_width",220)
        lc.set_editor_property("source_height",200)
        lc.set_editor_property("attenuation_radius",1600)
        lc.set_editor_property("use_temperature",True)
        lc.set_temperature(5200)
        owned_ids={k for k,a in self.items.items() if OWNER in [str(t) for t in a.tags]}
        if owned_ids!=self.used:
            raise RuntimeError("Stale or unexpected Stage 4A actor IDs; no actors were deleted")
        self.items=self.collect()

    def descendants(self, uid):
        result=[]
        root=self.items[uid]
        for a in self.items.values():
            p=a
            while p:
                if p==root:
                    result.append(a)
                    break
                p=p.get_attach_parent_actor()
        return result

    def set_assembly_visible(self, uid, visible):
        """Hide/show a whole assembly; Unreal actor hiding alone is not recursive."""
        self.require_expanded()
        for a in self.descendants(uid):
            a.set_actor_hidden_in_game(not visible)
            a.set_is_temporarily_hidden_in_editor(not visible)
            # Actor visibility applies to its components; do not overwrite
            # component-specific defaults such as editor billboard visibility.

    def set_cable_connection(self, endpoint, connected):
        """Move only the chosen G plug and its flexible end segment; keep socket fixed."""
        self.require_expanded()
        if endpoint not in ("source","destination"):
            raise ValueError("endpoint must be source or destination")
        # Snap to the current connector, even if the cable or G root has moved.
        # The flexible end segment follows the plug; fixed sockets never move.
        cable=self.items["g_cable"]
        transform=cable.get_actor_transform()
        connector=self.items["g_"+endpoint+"_connector"]
        delta=0 if connected else (-18 if endpoint=="source" else 18)
        local=unreal.Vector(delta,-14 if connected else -34,0)
        position=unreal.MathLibrary.transform_location(connector.get_actor_transform(),local)
        plug=self.items["g_"+endpoint+"_plug"]
        plug.set_actor_rotation(connector.get_actor_rotation(),False)
        plug.set_actor_location(position,False,False)
        endpoint_point=unreal.MathLibrary.transform_location(plug.get_actor_transform(),unreal.Vector(0,0,-15))
        joint_index=1 if endpoint=="source" else 4
        point=self.route_points[joint_index]
        joint=unreal.MathLibrary.transform_location(transform,unreal.Vector(point[0]+350,point[1]+37,point[2]-95))
        segment=self.items["g_route_00" if endpoint=="source" else "g_route_04"]
        start,end=(endpoint_point,joint) if endpoint=="source" else (joint,endpoint_point)
        dv=end-start
        segment.set_actor_location((start+end)*0.5,False,False)
        segment.set_actor_rotation(unreal.MathLibrary.make_rot_from_z(dv),False)
        segment.set_actor_scale3d(unreal.Vector(.048,.048,math.sqrt(dv.x*dv.x+dv.y*dv.y+dv.z*dv.z)/100))
        self.connections[endpoint]=bool(connected)

    def verify_controls(self):
        # Reversible in-memory smoke checks, restored before saving/capture. These
        # are control verification, not generated fault scenarios or datasets.
        baseline=state(self.items)
        roots=["component_d","component_e","e_socket_1","e_socket_2","e_plug","component_f","component_g","g_cable",
               "g_source_connector","g_destination_connector","g_source_plug","g_destination_plug"]+["f_bolt_%02d"%i for i in range(1,7)]
        for uid in roots:
            a=self.items[uid]
            if a.root_component.mobility!=unreal.ComponentMobility.MOVABLE:
                raise RuntimeError("Root is not movable: "+uid)
            location=a.get_actor_location()
            rotation=a.get_actor_rotation()
            a.set_actor_location(location+unreal.Vector(3,-4,2),False,False)
            a.set_actor_rotation(unreal.Rotator(pitch=rotation.pitch,yaw=rotation.yaw+7,roll=rotation.roll),False)
            self.set_assembly_visible(uid,False)
            if not all(o.is_temporarily_hidden_in_editor(False) for o in self.descendants(uid)):
                raise RuntimeError("Visibility control failed: "+uid)
            self.set_assembly_visible(uid,True)
            a.set_actor_rotation(rotation,False)
            a.set_actor_location(location,False,False)
        for endpoint in ("source","destination"):
            self.set_cable_connection(endpoint,False)
            if self.connections[endpoint]:
                raise RuntimeError("Connection state failed")
            self.set_cable_connection(endpoint,True)
        after=state(self.items)
        if not equivalent(baseline,after):
            write_json(self.output/"control_restore_difference.json", {
                uid:{key:[baseline[uid][key],after[uid][key]] for key in baseline[uid] if baseline[uid][key]!=after[uid][key]}
                for uid in baseline if baseline[uid]!=after[uid]})
            raise RuntimeError("Control verification did not restore baseline")
        self.report["controls_verified"]=roots
        self.report["control_verification_restored"]=True

    def verify_inherited(self):
        current=state({k:a for k,a in self.items.items() if k in self.source_state})
        unchanged={k:v for k,v in self.source_state.items() if k not in self.modified_inherited}
        if not equivalent(unchanged,{k:current[k] for k in unchanged}):
            raise RuntimeError("Unexpected inherited scene changes in the copy")
        self.report["inherited_actor_count"]=len(current)
        self.report["inherited_changes_in_copy_only"]={"bench_shift_cm":[-270,0,0],"actor_ids":sorted(self.modified_inherited)}
        self.report["inherited_abc_camera_ar_unchanged_in_copy"]=True

    def write_inventory(self):
        snapshot=state(self.items)
        components={
            "D":{"root":"component_d","description":"Blue auxiliary module with yellow orientation stripe and terminal strip"},
            "E":{"root":"component_e","sockets":["e_socket_1","e_socket_2"],"detachable_plug":"e_plug","baseline":"plug detached below sockets; key up"},
            "F":{"root":"component_f","bolts":["f_bolt_%02d"%i for i in range(1,7)],"mounts":["f_mount_%02d"%i for i in range(1,7)],"installed_count":6},
            "G":{"root":"component_g","cable_root":"g_cable","source_connector":"g_source_connector","destination_connector":"g_destination_connector",
                 "source_plug":"g_source_plug","destination_plug":"g_destination_plug","connections":self.connections.copy(),"route_points_world_cm":self.route_points},
        }
        owned={uid:row for uid,row in snapshot.items() if OWNER in row["tags"]}
        for uid,row in owned.items():
            row["object_path"]=self.items[uid].get_path_name()
            row["mobility"]="MOVABLE"
        inventory={"level":LEVEL,"components":components,"inherited_components":["component_a","component_b","component_c"],
                   "actor_count":len(self.items),"new_actor_count":len(owned),"new_actors":owned,
                   "material_assets":[m.get_path_name() for m in self.materials.values()],
                   "mesh_assets":[m.get_path_name() for m in self.meshes.values()],
                   "external_assets_used":False,"geometry":"procedural assemblies of Unreal built-in shapes",
                   "selection":"Select unique AAG4A_<id> labels in Outliner or query AAG.ID:<id> actor tags",
                   "visibility_control":"unreal._aag_stage4a.set_assembly_visible(id, visible)",
                   "connection_control":"unreal._aag_stage4a.set_cable_connection('source' or 'destination', connected)"}
        write_json(self.output/"component_inventory.json",inventory)

    def view(self):
        self.es.clear_actor_selection_set()
        self.ls.pilot_level_actor(self.items["camera_expanded"])
        self.ls.set_exact_camera_view(True)
        self.ls.editor_set_game_view(True)
        self.ls.editor_set_viewport_realtime(True)
        self.ls.editor_invalidate_viewports()

    def png_check(self,p):
        data=p.read_bytes()
        if data[:8]!=b"\x89PNG\r\n\x1a\n":
            raise RuntimeError("Overview is not a PNG")
        pos=8
        payload=bytearray()
        ended=False
        dims=None
        while pos+12<=len(data):
            count=struct.unpack(">I",data[pos:pos+4])[0]
            kind=data[pos+4:pos+8]
            block=data[pos+8:pos+8+count]
            crc=data[pos+8+count:pos+12+count]
            if len(crc)!=4 or zlib.crc32(kind+block)&0xffffffff!=struct.unpack(">I",crc)[0]:
                raise RuntimeError("Overview PNG CRC failure")
            if kind==b"IHDR": dims=struct.unpack(">II",block[:8])
            elif kind==b"IDAT": payload.extend(block)
            elif kind==b"IEND":
                ended=True
                break
            pos+=count+12
        if not ended or dims!=RESOLUTION or not zlib.decompress(payload):
            raise RuntimeError("Overview incomplete or wrong dimensions")
        return {"path":str(p),"width":dims[0],"height":dims[1],"bytes":len(data),"sha256":sha(p),"integrity":"passed"}

    def tick(self,delta):
        try:
            self.require_expanded()
            if self.phase=="settle":
                self.frames+=1
                if self.frames<150 or time.monotonic()-self.started<5:
                    return
                if not equivalent(self.capture_state,state(self.items)):
                    raise RuntimeError("Scene changed while settling")
                self.image_path=self.output/"Prototype_Panel_Expanded_Overview.png"
                self.old_stamp=self.image_path.stat().st_mtime_ns if self.image_path.exists() else None
                self.task=unreal.AutomationLibrary.take_high_res_screenshot(*RESOLUTION,str(self.image_path),camera=self.items["camera_expanded"],delay=2.0)
                if not self.task:
                    raise RuntimeError("No screenshot task returned")
                self.started=time.monotonic()
                self.last_stamp=None
                self.stable=0
                self.phase="capture"
            elif self.phase=="capture":
                if time.monotonic()-self.started>120:
                    raise RuntimeError("Overview capture timed out")
                if not self.task.is_task_done() or not self.image_path.exists(): return
                stat=self.image_path.stat()
                if stat.st_mtime_ns==self.old_stamp: return
                stamp=(stat.st_mtime_ns,stat.st_size)
                self.stable=self.stable+1 if stamp==self.last_stamp else 0
                self.last_stamp=stamp
                if self.stable<3: return
                details=self.png_check(self.image_path)
                if not equivalent(self.capture_state,state(self.items)):
                    raise RuntimeError("Scene changed during overview capture")
                final=self.protected_hashes()
                if final!=self.protected:
                    raise RuntimeError("Protected source or Stage 3 files changed")
                self.report.update(status="complete",overview=details,all_protected_hashes_unchanged=True,
                    protected_file_count=len(final),stage3_dataset_files_unchanged=sum(k.startswith("Dataset/") for k in final),
                    source_map_sha256_after=sha(self.project/"Content/ARAssemblyGuard/Stage2/Prototype_Panel.umap"),
                    expanded_map_sha256=sha(self.project/"Content/ARAssemblyGuard/Stage4A/Prototype_Panel_Expanded.umap"),
                    component_counts={"D":1,"E_sockets":2,"E_plugs":1,"F_bolts":6,"G_cables":1,"G_endpoints":2},
                    generator_script_sha256=sha(self.project/"Scripts/create_expanded_panel.py"))
                write_json(self.output/"verification_report.json",self.report)
                self.unregister()
                unreal.log("ARAssemblyGuard Stage 4A COMPLETE: %d actors; saved expanded level and overview; original + Stage 3 unchanged."%len(self.items))
        except Exception:
            self.fail(traceback.format_exc())

    def unregister(self):
        if self.handle is not None:
            unreal.unregister_slate_post_tick_callback(self.handle)
            self.handle=None
        self.running=False

    def fail(self,message):
        self.unregister()
        if self.report:
            self.report.update(status="failed",error=message)
            write_json(self.output/"verification_report.json",self.report)
        unreal.log_error("ARAssemblyGuard Stage 4A FAILED: "+message)


def main():
    old=getattr(unreal,"_aag_stage4a",None)
    if old and old.running:
        raise RuntimeError("Stage 4A already running")
    # Drop stale world references before any map transition on rerun.
    if old:
        old.items={}
        old.task=None
    runner=ExpandedPanel()
    unreal._aag_stage4a=runner
    try:
        runner.start()
    except Exception:
        runner.fail(traceback.format_exc())
        raise


if __name__=="__main__":
    main()
