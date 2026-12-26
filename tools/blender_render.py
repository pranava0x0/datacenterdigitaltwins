"""Renders a twin's GLB export in Blender (Cycles), using the camera presets stored in the twin's scene.js.

Run headless, with Blender's script auto-run and network access off:

  ~/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec --offline-mode \
      --python-exit-code 1 --python tools/blender_render.py -- gb300-nvl72-hall building hall rack

Options after the twin id:
  <camera> ...        stills for these camera presets (default: every preset in the twin)
  --style diagram     keep the twin's colour coding under flat light (default is "photo")
  --anim SECONDS      also render the twin's fly-through as blender-flythrough.mp4
  --fps N             animation frame rate (default 24)
  --size WxH          animation frame size (default 1280x720; stills are always 1920x1080)

Environment: TWIN_SAMPLES (stills, default 128), TWIN_ANIM_SAMPLES (default 24), TWIN_TMP (frame scratch folder),
TWIN_BUDGET_S (stop rendering animation frames after this many seconds; run the same command again to carry on.
Frames already on disk are kept, and the MP4 is written once every frame exists).

Photo style swaps each component type's colour for a real finish (FINISH below), lights the site with a
physical sky and the rooms with the twin's own light fittings, and picks one of three treatments per view:
  exterior   the camera is outside and looks at the site: roof on, walls solid
  interior   the camera is inside the building: roof on, room lights on
  cutaway    the camera looks into the building from above: roof off, walls shown as clear acrylic
The finishes are typical ones for this kind of equipment. They are not taken from the reference designs.

Output: renders/<twin-id>/blender-<camera>.png and blender-flythrough.mp4
"""
import json
import math
import os
import shutil
import sys
import tempfile
import time

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def opt(flag, default):
    if flag in argv:
        i = argv.index(flag)
        value = argv[i + 1]
        del argv[i:i + 2]
        return value
    return default


STYLE = opt("--style", "photo")
ANIM_S = float(opt("--anim", 0))
FPS = int(opt("--fps", 24))
ANIM_W, ANIM_H = (int(v) for v in opt("--size", "1280x720").split("x"))
twin = argv[0] if argv else "gb300-nvl72-hall"
SAMPLES = int(os.environ.get("TWIN_SAMPLES", "128"))
ANIM_SAMPLES = int(os.environ.get("TWIN_ANIM_SAMPLES", "24"))
BEVEL = os.environ.get("TWIN_BEVEL", "1") == "1"          # rounded-edge shading; costs extra rays at every hit
CEILING = os.environ.get("TWIN_CEILING", "1") == "1"      # grid of ceiling lights for rooms without modelled fittings
BOUNCES = int(os.environ.get("TWIN_BOUNCES", "8"))
out_dir = os.path.join(ROOT, "renders", twin)
os.makedirs(out_dir, exist_ok=True)

scene_js = open(os.path.join(ROOT, "twins", twin, "out", "scene.js")).read()
T = json.loads(scene_js[scene_js.index("{"):scene_js.rindex("}") + 1])
want = argv[1:] or ([] if ANIM_S else list(T["cameras"]))
to_bl = lambda p: Vector((p[0], -p[2], p[1]))            # twin is Y-up, Blender is Z-up
lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "twins", twin, "out", twin + ".glb"))
sc = bpy.context.scene

# The .glb is instanced: one object per part, sharing a unit-shape mesh named after its component
# type ("~cyl" marks a type's cylinders). Join them back into one object per type, as the materials,
# cutaways and the ground and roof extents below expect.
def _join_types():
    groups = {}
    for o in sc.objects:
        if o.type == "MESH":
            groups.setdefault(o.data.name.split("~")[0].split(".")[0], []).append(o)
    joined = {}
    for key, obs in groups.items():
        if len(obs) > 1:
            for o in obs:
                o.data = o.data.copy()                       # single user, so the join bakes each transform
            with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, object=obs[0]):
                bpy.ops.object.join()
        obs[0].data.name = key
        joined[key] = obs[0]
    for o in [o for o in sc.objects if o.type == "EMPTY" and not o.children]:
        bpy.data.objects.remove(o)
    return joined


objs = _join_types()                                         # component type key -> its one joined object
print("imported objects:", len(objs), "| triangles:", sum(len(o.data.loop_triangles) or len(o.data.polygons) for o in objs.values()))

# ---------------------------------------------------------------- finishes (photo style)
# key -> colour (sRGB, None keeps the twin's colour), metallic, roughness, then options:
#   keep   share of the twin's own colour mixed in, so colour-coded parts stay readable
#   grain  (size in metres, darker colour) for a two-tone surface with a matching bump
#   glow   emission strength; glass  True for clear panels; alpha  for see-through mesh such as fencing
GREY, WHITE, BLACK, STEEL = (0.74, 0.75, 0.73), (0.86, 0.86, 0.84), (0.035, 0.035, 0.04), (0.62, 0.63, 0.64)
CONCRETE = dict(c=(0.60, 0.59, 0.56), r=0.85, grain=(0.6, (0.50, 0.49, 0.47)))
CABINET = dict(c=GREY, m=0.2, r=0.45)                      # painted sheet steel, the usual light grey
PIPE = dict(c=None, m=0.0, r=0.35, keep=0.85)              # painted pipework keeps its colour code
FINISH = {
    "ground": dict(c=(0.25, 0.30, 0.15), r=1.0, grain=(3.0, (0.16, 0.21, 0.10))),
    "paving": dict(c=(0.11, 0.11, 0.12), r=0.9, grain=(0.25, (0.07, 0.07, 0.08))),
    "pad": CONCRETE, "slab": CONCRETE,
    "fence": dict(c=(0.10, 0.12, 0.11), m=0.6, r=0.5, alpha=0.30),
    "guard": dict(c=WHITE, r=0.7), "firetank": dict(c=STEEL, m=0.9, r=0.45),
    "wall": dict(c=(0.80, 0.80, 0.78), r=0.8, grain=(1.5, (0.74, 0.74, 0.72))),
    "partition": dict(c=(0.90, 0.90, 0.88), r=0.7),
    "column": dict(c=(0.55, 0.56, 0.58), m=0.5, r=0.5),
    "zone_hall": dict(c=(0.70, 0.71, 0.72), r=0.22), "zone_elec": dict(c=(0.58, 0.58, 0.56), r=0.3),
    "zone_mech": dict(c=(0.52, 0.55, 0.57), r=0.35), "zone_office": dict(c=(0.36, 0.38, 0.40), r=0.95),
    "light": dict(c=(1.0, 0.97, 0.90), glow=4.0),
    "crate": dict(c=(0.62, 0.48, 0.30), r=0.8, grain=(0.08, (0.52, 0.39, 0.24))),
    "dock": dict(c=(0.82, 0.83, 0.84), m=0.6, r=0.4),
    "frame": dict(c=BLACK, m=0.5, r=0.4), "blank": dict(c=(0.05, 0.05, 0.055), m=0.4, r=0.45),
    "compute": dict(c=(0.09, 0.10, 0.11), m=0.7, r=0.35), "nvswitch": dict(c=(0.25, 0.42, 0.02), m=0.5, r=0.4),
    "cartridge": dict(c=(0.72, 0.42, 0.20), m=1.0, r=0.3), "oob": dict(c=(0.10, 0.10, 0.12), m=0.6, r=0.4),
    "netrack": dict(c=BLACK, m=0.5, r=0.4), "mmr": dict(c=BLACK, m=0.5, r=0.4),
    "fibertray": dict(c=(0.95, 0.75, 0.05), r=0.5),
    "pshelf": dict(c=(0.55, 0.56, 0.58), m=0.8, r=0.35), "busbar": dict(c=(0.80, 0.45, 0.25), m=1.0, r=0.25),
    "busway": dict(c=(0.78, 0.79, 0.80), m=0.9, r=0.35), "tapoff": dict(c=(0.85, 0.40, 0.08), r=0.45),
    "feeder": dict(c=(0.74, 0.75, 0.76), m=0.9, r=0.4),
    "ups": CABINET, "swbd": CABINET, "dist": CABINET, "ats": CABINET, "mswbd": CABINET, "mechups": CABINET, "rmu": CABINET,
    "battery": dict(c=(0.20, 0.21, 0.22), m=0.3, r=0.45), "mvgear": dict(c=(0.70, 0.71, 0.68), r=0.6),
    "xfmr": dict(c=(0.36, 0.42, 0.38), m=0.3, r=0.5), "mxfmr": dict(c=(0.36, 0.42, 0.38), m=0.3, r=0.5),
    "gen": dict(c=(0.84, 0.84, 0.80), m=0.2, r=0.5), "mgen": dict(c=(0.84, 0.84, 0.80), m=0.2, r=0.5),
    "gentank": dict(c=(0.06, 0.06, 0.07), m=0.3, r=0.5), "stack": dict(c=STEEL, m=1.0, r=0.3),
    "duct": dict(c=(0.55, 0.30, 0.22), r=0.9),
    "man_s": dict(c=STEEL, m=1.0, r=0.25, keep=0.35), "man_r": dict(c=STEEL, m=1.0, r=0.25, keep=0.35),
    "cdu": dict(c=WHITE, m=0.2, r=0.4), "pump": dict(c=(0.10, 0.25, 0.42), m=0.4, r=0.4),
    "tank": dict(c=(0.80, 0.81, 0.82), m=1.0, r=0.3), "skid": dict(c=STEEL, m=0.8, r=0.4),
    "htchiller": dict(c=(0.80, 0.81, 0.80), m=0.3, r=0.5), "ltchiller": dict(c=(0.80, 0.81, 0.80), m=0.3, r=0.5),
    "fan": dict(c=BLACK, m=0.4, r=0.5), "fanwall": dict(c=(0.70, 0.72, 0.72), m=0.4, r=0.45),
    "contain": dict(glass=True),
    "t_base": dict(c=STEEL, m=1.0, r=0.35), "t_board": dict(c=(0.02, 0.16, 0.08), r=0.35),
    "t_gpu": dict(c=(0.72, 0.45, 0.22), m=1.0, r=0.25), "t_cpu": dict(c=(0.72, 0.45, 0.22), m=1.0, r=0.3),
    "t_ssd": dict(c=(0.08, 0.08, 0.10), m=0.6, r=0.4), "t_nic": dict(c=(0.55, 0.56, 0.58), m=0.9, r=0.35),
    "t_dpu": dict(c=(0.55, 0.56, 0.58), m=0.9, r=0.35), "t_pwr": dict(c=(0.80, 0.45, 0.25), m=1.0, r=0.3),
    "t_hose_s": dict(c=(0.05, 0.12, 0.35), r=0.4), "t_hose_r": dict(c=(0.40, 0.06, 0.05), r=0.4),
    "t_nvl": dict(c=(0.75, 0.60, 0.25), m=1.0, r=0.3),
}
for k in ("tcs_s", "tcs_r", "ht_s", "ht_r", "lt_s", "lt_r"):
    FINISH[k] = PIPE
ACRYLIC = dict(wall=0.16, partition=0.10)                  # alpha of walls in cutaway views


def socket(node, *names):
    for n in names:
        if n in node.inputs:
            return node.inputs[n]
    return None


def put(node, names, value):
    s = socket(node, *names)
    if s is not None:
        s.default_value = value


def finish(key, ttype):
    """Rebuilds one component type's material from the FINISH table."""
    o = objs.get(key)
    if not o or not o.active_material:
        return
    m = o.active_material
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    if not b:
        return
    f = FINISH.get(key, dict(c=None, r=0.5, keep=0.6))
    own = [lin(v) for v in ttype["color"]]
    if f.get("glass"):
        put(b, ["Base Color"], (0.80, 0.90, 0.92, 1.0))
        put(b, ["Transmission Weight", "Transmission"], 1.0)
        put(b, ["Roughness"], 0.04)
        put(b, ["IOR"], 1.45)
        put(b, ["Alpha"], 1.0)
        return
    keep = f.get("keep", 0.0 if f.get("c") else 0.6)
    base = [lin(v) for v in (f.get("c") or (0.62, 0.63, 0.64))]
    col = [base[i] * (1 - keep) + own[i] * keep for i in range(3)]
    put(b, ["Base Color"], (*col, 1.0))
    put(b, ["Metallic"], f.get("m", 0.0))
    put(b, ["Roughness"], f.get("r", 0.5))
    put(b, ["Alpha"], f.get("alpha", 1.0))
    if f.get("glow"):
        put(b, ["Emission Color", "Emission"], (*col, 1.0))
        put(b, ["Emission Strength"], f["glow"])
    normal = socket(b, "Normal")
    last = None
    if BEVEL:
        bevel = nt.nodes.new("ShaderNodeBevel")            # rounds every hard edge slightly so edges catch light
        bevel.samples = 4
        bevel.inputs["Radius"].default_value = 0.004 if ttype["layer"] in ("it", "detail") else 0.012
        last = bevel.outputs["Normal"]
    if f.get("grain"):
        size, dark = f["grain"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 1.0 / size
        noise.inputs["Detail"].default_value = 6.0
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.65
        ramp.color_ramp.elements[0].color = (*[lin(v) for v in dark], 1.0)
        ramp.color_ramp.elements[1].color = (*col, 1.0)
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], socket(b, "Base Color"))
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.25
        bump.inputs["Distance"].default_value = min(0.02, size * 0.02)
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        if last is not None:
            nt.links.new(last, bump.inputs["Normal"])
        last = bump.outputs["Normal"]
    if normal is not None and last is not None:
        nt.links.new(last, normal)


# ---------------------------------------------------------------- render settings
sc.render.engine = "CYCLES"
sc.cycles.use_denoising = True
sc.cycles.max_bounces = BOUNCES
sc.render.image_settings.file_format = "PNG"
try:                                                      # use the Apple GPU if Cycles can see it
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = True
    sc.cycles.device = "GPU"
except Exception as e:                                    # falls back to CPU
    print("GPU not used:", e)

world = bpy.data.worlds.new("sky")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
PHOTO = STYLE == "photo"
roof = None
room_lights = []
footprint = None                                          # (x0, x1, y0, y1, top) of the building shell, Blender axes

if PHOTO:
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception as e:
        print("colour transform left at default:", e)
    sky = world.node_tree.nodes.new("ShaderNodeTexSky")
    for kind in ("MULTIPLE_SCATTERING", "NISHITA"):       # name of the physical sky model differs between versions
        try:
            sky.sky_type = kind
            break
        except Exception:
            continue
    for attr, value in (("sun_elevation", math.radians(40)), ("sun_rotation", math.radians(215)), ("sun_intensity", 1.0),
                        ("air_density", 1.0), ("ozone_density", 1.0)):
        if hasattr(sky, attr):
            setattr(sky, attr, value)
    world.node_tree.links.new(sky.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = float(os.environ.get("TWIN_SKY", "0.06"))
    for t in T["types"]:
        finish(t["key"], t)
    land = objs.get("ground")
    if land:                                              # carry the ground out to the horizon so no view looks past its edge
        pts = [land.matrix_world @ Vector(c) for c in land.bound_box]
        bpy.ops.mesh.primitive_circle_add(vertices=64, radius=3000, fill_type="NGON", location=(
            sum(p.x for p in pts) / 8, sum(p.y for p in pts) / 8, max(p.z for p in pts) - 0.02))
        bpy.context.active_object.data.materials.append(land.active_material)
    shell = objs.get("wall")
    if shell:
        pts = [shell.matrix_world @ Vector(c) for c in shell.bound_box]
        x0, x1 = min(p.x for p in pts), max(p.x for p in pts)
        y0, y1 = min(p.y for p in pts), max(p.y for p in pts)
        top = max(p.z for p in pts)
        footprint = (x0, x1, y0, y1, top)
        bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, top + 0.15))
        roof = bpy.context.active_object
        roof.name = "roof"
        roof.scale = (x1 - x0 + 0.6, y1 - y0 + 0.6, 0.3)
        rm = bpy.data.materials.new("roof membrane")
        rm.use_nodes = True
        rb = rm.node_tree.nodes["Principled BSDF"]
        put(rb, ["Base Color"], (0.78, 0.78, 0.76, 1.0))
        put(rb, ["Roughness"], 0.8)
        roof.data.materials.append(rm)
    # one area light under every light fitting in the twin, so rooms are lit once the roof is on
    ti = next((i for i, t in enumerate(T["types"]) if t["key"] == "light"), -1)
    for p in T["parts"]:
        if p[0] != ti:
            continue
        ld = bpy.data.lights.new("fitting", "AREA")
        ld.shape = "RECTANGLE"
        ld.size, ld.size_y = max(p[4], 0.1), max(p[6], 0.1)
        ld.energy = 45.0 * max(p[4], p[6])                # watts per metre of fitting, tuned by eye
        ld.color = (1.0, 0.96, 0.88)
        lo = bpy.data.objects.new("fitting", ld)
        sc.collection.objects.link(lo)
        lo.location = to_bl((p[1], p[2] - 0.05, p[3]))
        room_lights.append(lo)
    # rooms without modelled fittings: a soft grid of ceiling lights across the building
    if footprint and CEILING:
        x0, x1, y0, y1, top = footprint
        nx, ny = max(1, int((x1 - x0) // 9)), max(1, int((y1 - y0) // 9))
        for i in range(nx):
            for j in range(ny):
                ld = bpy.data.lights.new("ceiling", "AREA")
                ld.size = 1.2
                ld.energy = 160.0
                ld.color = (1.0, 0.97, 0.92)
                lo = bpy.data.objects.new("ceiling", ld)
                sc.collection.objects.link(lo)
                lo.location = (x0 + (i + 0.5) * (x1 - x0) / nx, y0 + (j + 0.5) * (y1 - y0) / ny, top - 0.4)
                room_lights.append(lo)
else:
    sc.view_settings.view_transform = "Standard"
    bg.inputs[0].default_value = (0.78, 0.86, 0.95, 1.0)
    bg.inputs[1].default_value = 0.55
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy, sun.angle = 2.6, math.radians(3.0)
    so = bpy.data.objects.new("sun", sun)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(42), 0.0, math.radians(-28))
    for m in bpy.data.materials:                          # matte painted-metal look; keep the twin's colours
        b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
        if b:
            b.inputs["Roughness"].default_value = 0.55
            b.inputs["Metallic"].default_value = 0.0

cam = bpy.data.cameras.new("cam")
cam.sensor_fit = "VERTICAL"
cam.angle_y = math.radians(40)
cam.clip_start, cam.clip_end = 0.05, 2000
co = bpy.data.objects.new("cam", cam)
sc.collection.objects.link(co)
sc.camera = co


def treatment(eye, tgt):
    """exterior, interior or cutaway for a camera position (Blender coordinates)."""
    if not footprint:
        return "exterior"
    x0, x1, y0, y1, top = footprint
    inside = lambda p: x0 < p.x < x1 and y0 < p.y < y1
    if inside(eye) and eye.z < top:
        return "interior"
    d = tgt - eye
    pitch = math.degrees(math.atan2(-d.z, math.hypot(d.x, d.y)))
    if inside(tgt) and (d.length < 120 or pitch > 50):
        return "cutaway"
    return "exterior"


def set_alpha(key, a):
    o = objs.get(key)
    b = o.active_material.node_tree.nodes.get("Principled BSDF") if o and o.active_material else None
    if b:
        put(b, ["Alpha"], a)
        put(b, ["Roughness"], 0.08 if a < 1 else FINISH[key].get("r", 0.6))


state = {"mode": None}


def aim(eye, tgt, close_up=False):
    eye, tgt = to_bl(eye), to_bl(tgt)
    co.location = eye
    co.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
    if not PHOTO:
        return "diagram"
    mode = treatment(eye, tgt)
    if mode != state["mode"]:
        state["mode"] = mode
        if roof:
            roof.hide_render = mode == "cutaway"
        for lo in room_lights:
            lo.hide_render = mode == "exterior"
        for key, a in ACRYLIC.items():
            set_alpha(key, a if mode == "cutaway" else 1.0)
    dist = (tgt - eye).length
    cam.dof.use_dof = mode == "interior" and dist < 6
    cam.dof.focus_distance = dist
    cam.dof.aperture_fstop = 8.0 if dist < 1.5 else 4.0
    return mode


# ---------------------------------------------------------------- stills
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = int(os.environ.get("TWIN_PERCENT", "100"))
sc.cycles.samples = SAMPLES
for name in want:
    c = T["cameras"].get(name)
    if not c:
        print("no such camera:", name)
        continue
    t0 = time.time()
    mode = aim(c["eye"], c["target"])
    sc.render.filepath = os.path.join(out_dir, "blender-" + name + ".png")
    bpy.ops.render.render(write_still=True)
    print("wrote %s (%s, %.0f s)" % (sc.render.filepath, mode, time.time() - t0))

# ---------------------------------------------------------------- fly-through
if ANIM_S > 0:
    seq = [T["cameras"][n] for n in (T["meta"].get("flythrough") or list(T["cameras"])) if n in T["cameras"]]
    frames = int(ANIM_S * FPS)
    tmp = os.path.join(os.environ.get("TWIN_TMP") or tempfile.gettempdir(), "twin-frames-%s-%dx%d-%d" % (twin, ANIM_W, ANIM_H, frames))
    os.makedirs(tmp, exist_ok=True)
    budget = float(os.environ.get("TWIN_BUDGET_S", "0"))
    sc.render.resolution_x, sc.render.resolution_y = ANIM_W, ANIM_H
    sc.cycles.samples = ANIM_SAMPLES
    sc.render.use_persistent_data = True
    lerp = lambda a, b, k: [a[i] + (b[i] - a[i]) * k for i in range(3)]
    t0 = time.time()
    todo = [f for f in range(frames) if not os.path.exists(os.path.join(tmp, "f%05d.png" % f))]
    for n, fno in enumerate(todo):                        # same path as the viewer: ease between consecutive presets
        if budget and time.time() - t0 > budget:
            print("stopped at the time budget: %d of %d frames on disk; run again to continue" % (frames - len(todo) + n, frames))
            sys.exit(0)
        x = min(0.9999, fno / max(1, frames - 1)) * (len(seq) - 1)
        i = int(x)
        k = x - i
        k = k * k * (3 - 2 * k)
        aim(lerp(seq[i]["eye"], seq[i + 1]["eye"], k), lerp(seq[i]["target"], seq[i + 1]["target"], k))
        sc.render.filepath = os.path.join(tmp, "f%05d.png" % fno)
        bpy.ops.render.render(write_still=True)
        if n % 24 == 0:
            done = time.time() - t0
            print("frame %d of %d, %.0f s elapsed, about %.0f s left" % (fno + 1, frames, done, done / (n + 1) * (len(todo) - n - 1)), flush=True)

    # encode the frames with Blender's bundled FFmpeg, through a scene that holds only an image strip
    ed = bpy.data.scenes.new("encode")
    bpy.context.window.scene = ed
    ed.render.resolution_x, ed.render.resolution_y, ed.render.fps = ANIM_W, ANIM_H, FPS
    ed.frame_start, ed.frame_end = 1, frames
    ed.sequence_editor_create()
    se = ed.sequence_editor
    strips = se.strips if hasattr(se, "strips") else se.sequences
    strip = strips.new_image("frames", os.path.join(tmp, "f00000.png"), 1, 1)
    for fno in range(1, frames):
        strip.elements.append("f%05d.png" % fno)
    try:
        ed.view_settings.view_transform = "Standard"      # frames are already display-referred
        ed.view_settings.look = "None"
    except Exception:
        pass
    if hasattr(ed.render.image_settings, "media_type"):
        ed.render.image_settings.media_type = "VIDEO"
    ed.render.image_settings.file_format = "FFMPEG"
    ed.render.ffmpeg.format = "MPEG4"
    ed.render.ffmpeg.codec = "H264"
    ed.render.ffmpeg.constant_rate_factor = "HIGH"
    ed.render.filepath = os.path.join(out_dir, "blender-flythrough.mp4")
    ed.render.use_file_extension = False
    bpy.ops.render.render(animation=True, scene=ed.name)
    shutil.rmtree(tmp, ignore_errors=True)
    print("wrote %s (%d frames, %.0f s)" % (ed.render.filepath, frames, time.time() - t0))
