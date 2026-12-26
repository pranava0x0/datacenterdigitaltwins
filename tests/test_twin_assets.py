"""Scene packing round trip, and instanced .glb/.usda exports that reproduce every baked vertex."""
import json
import math
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from pack_twin_assets import pack_scene_script
from twinlib import Twin


def read_glb(path):
    blob = Path(path).read_bytes()
    size = struct.unpack_from("<I", blob, 12)[0]
    doc, binary = json.loads(blob[20:20 + size]), blob[28 + size:]

    def acc(i):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        n = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
        fmt = {5126: "f", 5123: "H", 5125: "I"}[a["componentType"]]
        vals = struct.unpack_from("<%d%s" % (a["count"] * n, fmt), binary, view.get("byteOffset", 0))
        return [vals[j:j + n] for j in range(0, len(vals), n)] if n > 1 else list(vals)
    return doc, acc


def expand_glb(path):
    """Independent expansion: every instance's triangle corners in world space, per component type and shape."""
    doc, acc = read_glb(path)
    out = {}
    for node in doc["nodes"]:
        mesh = doc["meshes"][node["mesh"]]
        prim = mesh["primitives"][0]
        pos, idx = acc(prim["attributes"]["POSITION"]), acc(prim["indices"])
        at = node["extensions"]["EXT_mesh_gpu_instancing"]["attributes"]
        T, S = acc(at["TRANSLATION"]), acc(at["SCALE"])
        R = acc(at["ROTATION"]) if "ROTATION" in at else [(0.0, 0.0, 0.0, 1.0)] * len(T)
        rows = out.setdefault(mesh["name"].split("~")[0], [])
        for t, q, s in zip(T, R, S):
            rows.append([Twin.place((t, q, s), pos[i]) for i in idx])
    return doc, out


def fixture():
    tw = Twin("fixture", "Test twin", {"source": "fixture"})
    tw.deftype("box", "Box", "structure", [0.5, 0.2, 0.1])
    tw.deftype("pipe", "Pipe", "liquid", [0.1, 0.2, 0.8], shape="cyl", alpha=0.5)
    tw.deftype("ground", "Ground", "site", [0.3, 0.5, 0.2])
    for i in range(3):
        tw.box("box", 1 + i, 2, 3, 4, 5, 6)
    tw.box("box", 2, 3, 4, 5, 6, 7, rot=37)
    tw.box("box", 812.5, 1.0, -644.25, 1.2, 2.4, 0.6, rot=90)
    for axis in ("x", "y", "z"):
        tw.cyl("pipe", 1, 2, 3, 1.2, 6, axis=axis)
    tw.cyl("box", 0, 0, 0, 0.3, 2, axis="z")          # a type with both shapes
    tw.box("ground", 0, -0.15, 0, 2000, 0.3, 2000, rot=17)  # large and rotated: too big for half-float rotation
    return tw


def baked_triangles(tw):
    """The old exporter's geometry: per part, its world-space triangle corners, from _box_mesh/_cyl_mesh."""
    out = {}
    for p in tw.parts:
        pts, faces = tw._cyl_mesh(p) if "a" in p else tw._box_mesh(p)
        out.setdefault((p["t"], tw.shape(p)), []).append(
            [pts[i] for f in faces for j in range(1, len(f) - 1) for i in (f[0], f[j], f[j + 1])])
    return out


class TwinAssetTests(unittest.TestCase):
    def test_scene_values_and_row_independence(self):
        data = dict(id="fixture", title="Café twin", meta={"precision": 1.23456789012345},
                    parts=[[1, -0.0, 0.0, 2.25, 3, 4, 5, -1, None, True]] * 200)
        raw = "window.TWIN = " + json.dumps(data) + ";\n"
        packed = pack_scene_script(raw)
        self.assertLess(len(packed), len(raw) / 3)
        self.assertEqual(packed, pack_scene_script(packed))
        subprocess.run(["node", "-e", r'''
const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const {raw,packed}=JSON.parse(fs.readFileSync(0,'utf8'));
const decode=s=>{const c=vm.createContext({window:{}});vm.runInContext(s,c);return c.window.TWIN;};
const a=decode(raw),b=decode(packed);
assert.deepEqual(JSON.parse(JSON.stringify(a)),JSON.parse(JSON.stringify(b)));
assert(Object.is(b.parts[0][1],-0));assert(Object.is(b.parts[0][2],0));
b.parts[0][0]=999;assert.equal(b.parts[1][0],1);
'''], input=json.dumps(dict(raw=raw, packed=packed)), text=True, check=True)

    def test_empty_ragged_and_other_scripts_are_untouched(self):
        for script in ('window.NOISE = {};', 'window.TWIN = {"parts":[]};',
                       'window.TWIN = {"parts":[[],[]]};', 'window.TWIN = {"parts":[[1],[1,2]]};'):
            self.assertEqual(script, pack_scene_script(script))

    def test_instance_transforms_equal_baked_parts_in_float64(self):
        tw = fixture()
        for p in tw.parts:
            pts, _ = tw._cyl_mesh(p) if "a" in p else tw._box_mesh(p)
            unit, _ = tw.UNIT[tw.shape(p)]
            for a, b in zip(pts, (tw.place(tw.trs(p), v) for v in unit)):
                self.assertLess(max(abs(x - y) for x, y in zip(a, b)), 1e-9)

    def test_glb_reproduces_every_baked_triangle(self):
        tw = fixture()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.glb"
            tw.write_glb(path)
            doc, got = expand_glb(path)
        self.assertEqual(doc["extensionsRequired"], ["EXT_mesh_gpu_instancing"])
        want = baked_triangles(tw)
        for (key, shape), parts in want.items():
            mine = [r for r in got[key] if len(r) == len(parts[0])]   # box and cylinder corner counts differ
            self.assertEqual(len(mine), len(parts), key)
            for a_part, b_part in zip(parts, mine):
                for a, b in zip(a_part, b_part):
                    # float32 storage: relative error ~6e-8 of the coordinate, at most 1e-4 m at 2 km
                    tol = 1e-6 + 1.2e-7 * max(abs(c) for c in a) * 4
                    self.assertLess(max(abs(x - y) for x, y in zip(a, b)), tol, (key, a, b))
        # materials, metadata and per-type nodes are kept
        self.assertEqual({m["name"] for m in doc["materials"]}, {"Box", "Pipe", "Ground"})
        self.assertEqual({m["name"] for m in doc["meshes"]}, {"box", "box~cyl", "pipe", "ground"})
        self.assertEqual(doc["materials"][1]["alphaMode"], "BLEND")

    def test_usda_instances_and_bakes_large_rotations(self):
        tw = fixture()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.usda"
            tw.write_usda(path)
            text = path.read_text()
        self.assertIn('def PointInstancer "parts"', text)
        self.assertIn("quath[] orientations", text)
        ground = text[text.index('def Xform "ground"'):]
        ground = ground[:ground.index('def Xform "structure"') if 'def Xform "structure"' in ground else None]
        self.assertIn('def Mesh "baked"', ground)            # 2 km plane at 17 degrees: half floats would move it metres
        self.assertNotIn("PointInstancer", ground)
        # every part is in exactly one place: instance count plus baked part count equals the part count
        n_inst = sum(len(m.split("),(")) for m in re.findall(r"point3f\[\] positions = \[(.*?)\]", text))
        n_baked = sum(len(re.findall(r"\d+", m)) // 1 for m in re.findall(r'def Mesh "baked".*?int\[\] faceVertexCounts = \[(.*?)\]', text, re.S))
        faces_per = {"box": 6, "cyl": 18}
        baked_faces = sum(faces_per[tw.shape(p)] for p in tw.parts if not tw._half_ok(p))
        self.assertEqual(n_baked, baked_faces)
        self.assertEqual(n_inst + sum(1 for p in tw.parts if not tw._half_ok(p)), len(tw.parts))

    def test_half_float_rotation_error_bound(self):
        tw = fixture()
        for p in tw.parts:
            if tw._half_ok(p):
                t3, q, s = tw.trs(p)
                qh = struct.unpack("<4e", struct.pack("<4e", *q))
                for v in tw.UNIT[tw.shape(p)][0]:
                    a, b = tw.place((t3, q, s), v), tw.place((t3, qh, s), v)
                    self.assertLessEqual(max(abs(x - y) for x, y in zip(a, b)), tw.HALF_TOL)


if __name__ == "__main__":
    unittest.main()
