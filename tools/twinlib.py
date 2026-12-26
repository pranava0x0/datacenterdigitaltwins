"""twinlib: zero-dependency parametric scene builder for data center digital twins.

Units are metres, Y is up. A twin is a flat list of parts (boxes and cylinders),
each tagged with a component type. Types carry the metadata that links geometry
to the BOM (vendors, unit power, unit cost, source tags).

Exports:
  scene.js   - window.TWIN payload for the bundled WebGL viewer (works from file://)
  *.glb      - binary glTF 2.0: one unit box and one unit cylinder, each part an instance of them
               (EXT_mesh_gpu_instancing; Blender, three.js). One node per component type.
  *.usda     - OpenUSD ASCII: one PointInstancer per component type over the same two shapes
               (Omniverse, Blender). Parts whose rotation USD's half-precision quaternions
               cannot hold to 0.05 mm are written as a plain mesh beside it.

Both exports reproduce every vertex of the old baked meshes to float32 rounding
(research/data-optimization-2026-12-03.md) at about a twentieth (.glb) and a third (.usda) of the size.
  parts.csv  - one row per component type with instance counts (feeds the BOM)

Python 3.9+, standard library only.
"""
import json
import math
import os
import struct

LAYERS = ["site", "structure", "it", "network", "power", "liquid", "air", "detail"]


def _lin(c):
    """sRGB display value -> linear, which is what glTF baseColorFactor and USD displayColor expect."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


class Twin:
    def __init__(self, twin_id, title, meta=None):
        self.id = twin_id
        self.title = title
        self.meta = meta or {}
        self.types = {}      # key -> dict
        self.type_order = []
        self.parts = []      # dicts
        self.cameras = {}    # name -> {eye, target}
        self.groups = []     # group labels (e.g. rack ids)
        self._group_idx = {}

    # ---- definitions -------------------------------------------------
    def deftype(self, key, label, layer, color, shape="box", alpha=1.0, **info):
        assert layer in LAYERS, layer
        if key not in self.types:
            self.type_order.append(key)
        self.types[key] = dict(key=key, label=label, layer=layer, color=color,
                               shape=shape, alpha=alpha, info=info)
        return key

    def group(self, label):
        if label not in self._group_idx:
            self._group_idx[label] = len(self.groups)
            self.groups.append(label)
        return self._group_idx[label]

    # ---- geometry ----------------------------------------------------
    def box(self, tkey, cx, cy, cz, sx, sy, sz, rot=0.0, group=None):
        """Box centred at (cx,cy,cz) with full sizes; rot is yaw in degrees."""
        assert tkey in self.types, tkey
        self.parts.append(dict(t=tkey, p=(cx, cy, cz), s=(sx, sy, sz), r=rot,
                               g=self.group(group) if group else -1))

    def box0(self, tkey, x, y, z, sx, sy, sz, group=None):
        """Box from min corner (x,y,z)."""
        self.box(tkey, x + sx / 2, y + sy / 2, z + sz / 2, sx, sy, sz, 0.0, group)

    def cyl(self, tkey, cx, cy, cz, dia, length, axis="y", group=None):
        """Cylinder centred at (cx,cy,cz); axis is x, y or z."""
        assert tkey in self.types, tkey
        ax = {"x": 0, "y": 1, "z": 2}[axis]
        self.parts.append(dict(t=tkey, p=(cx, cy, cz), s=(dia, length, dia), r=0.0,
                               a=ax, g=self.group(group) if group else -1))

    def pipe(self, tkey, p0, p1, dia, group=None):
        """Axis-aligned pipe between two points."""
        d = [p1[i] - p0[i] for i in range(3)]
        ax = max(range(3), key=lambda i: abs(d[i]))
        c = [(p0[i] + p1[i]) / 2 for i in range(3)]
        self.cyl(tkey, c[0], c[1], c[2], dia, abs(d[ax]), "xyz"[ax], group)

    def camera(self, name, eye, target, label=None):
        self.cameras[name] = dict(eye=list(eye), target=list(target), label=label or name)

    # ---- stats -------------------------------------------------------
    def counts(self):
        c = {k: 0 for k in self.type_order}
        for p in self.parts:
            c[p["t"]] += 1
        return c

    def bounds(self):
        lo = [1e9] * 3
        hi = [-1e9] * 3
        for p in self.parts:
            for i in range(3):
                h = max(p["s"]) / 2 if p["r"] else self._size_world(p)[i] / 2
                lo[i] = min(lo[i], p["p"][i] - h)
                hi[i] = max(hi[i], p["p"][i] + h)
        return lo, hi

    @staticmethod
    def _size_world(p):
        s = p["s"]
        if "a" in p:  # cylinder: s = (dia, length, dia) along axis a
            out = [s[0], s[0], s[0]]
            out[p["a"]] = s[1]
            return out
        return s

    # ---- shapes and instances for exporters --------------------------
    @staticmethod
    def _box_mesh(p):
        cx, cy, cz = p["p"]
        hx, hy, hz = (v / 2 for v in p["s"])
        c, s = math.cos(math.radians(p["r"])), math.sin(math.radians(p["r"]))
        corners = []
        for dx, dy, dz in [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                           (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]:
            x, y, z = dx * hx, dy * hy, dz * hz
            corners.append((cx + x * c + z * s, cy + y, cz - x * s + z * c))
        quads = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]
        return corners, quads

    @staticmethod
    def _cyl_mesh(p, seg=16):
        cx, cy, cz = p["p"]
        r, half, ax = p["s"][0] / 2, p["s"][1] / 2, p["a"]
        pts = []
        for end in (-1, 1):
            for i in range(seg):
                a = 2 * math.pi * i / seg
                u, v = r * math.cos(a), r * math.sin(a)
                loc = [0, 0, 0]
                loc[ax] = end * half
                loc[(ax + 1) % 3] = u
                loc[(ax + 2) % 3] = v
                pts.append((cx + loc[0], cy + loc[1], cz + loc[2]))
        quads = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
        caps = [tuple(reversed(range(seg))), tuple(range(seg, 2 * seg))]
        return pts, quads + caps

    # Unit shapes: the box spans +-0.5; the cylinder has diameter 1 and length 1 along Y.
    UNIT = {"box": _box_mesh.__func__(dict(p=(0, 0, 0), s=(1, 1, 1), r=0.0)),
            "cyl": _cyl_mesh.__func__(dict(p=(0, 0, 0), s=(1, 1, 1), a=1))}
    # Cylinders along X or Z: the cyclic axis permutations that take the Y cylinder there (x, y, z, w).
    _AXIS_Q = {0: (-0.5, -0.5, -0.5, 0.5), 1: (0.0, 0.0, 0.0, 1.0), 2: (0.5, 0.5, 0.5, 0.5)}

    @staticmethod
    def shape(p):
        return "cyl" if "a" in p else "box"

    @classmethod
    def trs(cls, p):
        """Translation, rotation quaternion (x, y, z, w) and scale that place the unit shape as part p."""
        if "a" in p:
            d, length = p["s"][0], p["s"][1]
            return tuple(p["p"]), cls._AXIS_Q[p["a"]], (d, length, d)
        h = math.radians(p["r"]) / 2
        return tuple(p["p"]), (0.0, math.sin(h), 0.0, math.cos(h)), tuple(p["s"])

    @staticmethod
    def place(trs, v):
        """Unit-shape vertex v -> world, as a glTF/USD viewer applies T * R * S."""
        (tx, ty, tz), (x, y, z, w), (sx, sy, sz) = trs
        vx, vy, vz = v[0] * sx, v[1] * sy, v[2] * sz
        cx, cy, cz = 2 * (y * vz - z * vy), 2 * (z * vx - x * vz), 2 * (x * vy - y * vx)
        return (vx + w * cx + (y * cz - z * cy) + tx, vy + w * cy + (z * cx - x * cz) + ty,
                vz + w * cz + (x * cy - y * cx) + tz)

    def _mesh_by_type(self):
        """Returns {type: (points, faces)}: every part baked into world coordinates (for checks and tools)."""
        out = {k: ([], []) for k in self.type_order}
        for p in self.parts:
            pts, faces = out[p["t"]]
            base = len(pts)
            cp, fs = self._cyl_mesh(p) if "a" in p else self._box_mesh(p)
            pts.extend(cp)
            faces.extend(tuple(base + i for i in f) for f in fs)
        return {k: v for k, v in out.items() if v[0]}

    def _parts_by_type(self):
        by = {}
        for p in self.parts:
            by.setdefault(p["t"], []).append(p)
        return [(k, by[k]) for k in self.type_order if k in by]

    # ---- exporters ---------------------------------------------------
    def write_scene_js(self, path):
        tindex = {k: i for i, k in enumerate(self.type_order)}
        parts = []
        for p in self.parts:
            row = [tindex[p["t"]]] + [round(v, 4) for v in p["p"]] + [round(v, 4) for v in p["s"]]
            row += [round(p["r"], 2), p.get("a", -1), p["g"]]
            parts.append(row)
        payload = dict(id=self.id, title=self.title, meta=self.meta,
                       types=[self.types[k] for k in self.type_order],
                       groups=self.groups, cameras=self.cameras, parts=parts,
                       counts=self.counts())
        with open(path, "w") as f:
            f.write("window.TWIN = ")
            json.dump(payload, f, separators=(",", ":"))
            f.write(";\n")

    HALF_TOL = 5e-5   # metres; USD PointInstancer orientations are half floats

    def _half_ok(self, p):
        """True if storing this part's rotation as a half-float quaternion moves no vertex more than HALF_TOL."""
        t3, q, s = self.trs(p)
        qh = struct.unpack("<4e", struct.pack("<4e", *q))
        return all(abs(a - b) <= self.HALF_TOL for v in self.UNIT[self.shape(p)][0]
                   for a, b in zip(self.place((t3, q, s), v), self.place((t3, qh, s), v)))

    def write_usda(self, path):
        def mesh(name, pts, faces, ind, fmt):
            return [ind + 'def Mesh "%s"' % name, ind + '{',
                    ind + '    uniform token subdivisionScheme = "none"',
                    ind + '    uniform bool doubleSided = 1',
                    ind + '    int[] faceVertexCounts = [%s]' % ",".join(str(len(f)) for f in faces),
                    ind + '    int[] faceVertexIndices = [%s]' % ",".join(str(i) for f in faces for i in f),
                    ind + '    point3f[] points = [%s]' % ",".join(fmt % q for q in pts), ind + '}']

        L = ['#usda 1.0', '(', '    defaultPrim = "Twin"', '    metersPerUnit = 1', '    upAxis = "Y"',
             '    doc = "%s"' % self.title.replace('"', "'"), ')', '', 'def Xform "Twin"', '{']
        by = self._parts_by_type()
        for layer in LAYERS:
            keys = [(k, ps) for k, ps in by if self.types[k]["layer"] == layer]
            if not keys:
                continue
            L += ['    def Xform "%s"' % layer, '    {']
            for k, ps in keys:
                t = self.types[k]
                name = "".join(ch if ch.isalnum() else "_" for ch in k)
                L += ['        def Xform "%s"' % name, '        {']
                L.append('            color3f[] primvars:displayColor = [(%.3f,%.3f,%.3f)]' % tuple(_lin(v) for v in t["color"]))
                if t["alpha"] < 1:
                    L.append('            float[] primvars:displayOpacity = [%.2f]' % t["alpha"])
                L.append('            custom string twin:label = "%s"' % t["label"].replace('"', "'"))
                for ik, iv in t["info"].items():
                    if isinstance(iv, (int, float)):
                        L.append('            custom double twin:%s = %s' % (ik, iv))
                    elif isinstance(iv, str):
                        L.append('            custom string twin:%s = "%s"' % (ik, iv.replace('"', "'")))
                inst = [p for p in ps if self._half_ok(p)]
                baked = [p for p in ps if not self._half_ok(p)]
                if baked:
                    pts, faces = [], []
                    for p in baked:
                        cp, fs = self._cyl_mesh(p) if "a" in p else self._box_mesh(p)
                        faces += [tuple(len(pts) + i for i in f) for f in fs]
                        pts += cp
                    L += mesh("baked", pts, faces, '            ', "(%.4f,%.4f,%.4f)")
                if inst:
                    shapes = sorted({self.shape(p) for p in inst})
                    T, R, S = zip(*(self.trs(p) for p in inst))
                    L += ['            def PointInstancer "parts"', '            {',
                          '                rel prototypes = [%s]' % ", ".join("<Protos/%s>" % s for s in shapes),
                          '                int[] protoIndices = [%s]' % ",".join(str(shapes.index(self.shape(p))) for p in inst),
                          '                point3f[] positions = [%s]' % ",".join("(%.4f,%.4f,%.4f)" % v for v in T),
                          '                quath[] orientations = [%s]' % ",".join("(%.9g,%.9g,%.9g,%.9g)" % (q[3], q[0], q[1], q[2]) for q in R),
                          '                float3[] scales = [%s]' % ",".join("(%.4f,%.4f,%.4f)" % v for v in S),
                          '                def Scope "Protos"', '                {']
                    for s in shapes:
                        L += mesh(s, *self.UNIT[s], '                    ', "(%.9g,%.9g,%.9g)")
                    L += ['                }', '            }']
                L.append('        }')
            L.append('    }')
        L.append('}')
        with open(path, "w") as f:
            f.write("\n".join(L) + "\n")

    def write_glb(self, path):
        gltf = dict(asset=dict(version="2.0", generator="twinlib-instanced"), scene=0, scenes=[dict(nodes=[])],
                    nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[],
                    extensionsUsed=["EXT_mesh_gpu_instancing"], extensionsRequired=["EXT_mesh_gpu_instancing"],
                    extras=dict(title=self.title, meta=self.meta))
        chunks, offset = [], 0

        def accessor(data, ctype, count, typ, target=None, **kw):
            nonlocal offset
            view = dict(buffer=0, byteOffset=offset, byteLength=len(data))
            if target:
                view["target"] = target
            gltf["bufferViews"].append(view)
            chunks.append(data + b"\x00" * ((-len(data)) % 4))
            offset += len(chunks[-1])
            gltf["accessors"].append(dict(bufferView=len(gltf["bufferViews"]) - 1, componentType=ctype,
                                          count=count, type=typ, **kw))
            return len(gltf["accessors"]) - 1

        protos = {}
        for shape, (pts, faces) in self.UNIT.items():
            pos, nrm, idx = [], [], []
            for f in faces:  # flat shading: duplicate vertices per face
                a, b, c = pts[f[0]], pts[f[1]], pts[f[2]]
                u = [b[i] - a[i] for i in range(3)]
                v = [c[i] - a[i] for i in range(3)]
                n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
                ln = math.sqrt(sum(x * x for x in n)) or 1.0
                n = [x / ln for x in n]
                base = len(pos)
                for i in f:
                    pos.append(pts[i])
                    nrm.append(n)
                for i in range(1, len(f) - 1):
                    idx.extend((base, base + i, base + i + 1))
            lo = [min(q[i] for q in pos) for i in range(3)]
            hi = [max(q[i] for q in pos) for i in range(3)]
            protos[shape] = dict(
                POSITION=accessor(b"".join(struct.pack("<3f", *q) for q in pos), 5126, len(pos), "VEC3", 34962, min=lo, max=hi),
                NORMAL=accessor(b"".join(struct.pack("<3f", *q) for q in nrm), 5126, len(nrm), "VEC3", 34962),
                indices=accessor(struct.pack("<%dH" % len(idx), *idx), 5123, len(idx), "SCALAR", 34963))

        for k, ps in self._parts_by_type():
            t = self.types[k]
            mat = dict(name=t["label"], pbrMetallicRoughness=dict(
                baseColorFactor=[round(_lin(v), 5) for v in t["color"]] + [t["alpha"]], metallicFactor=0.1, roughnessFactor=0.7),
                doubleSided=True)
            if t["alpha"] < 1:
                mat["alphaMode"] = "BLEND"
            gltf["materials"].append(mat)
            for shape in ("box", "cyl"):
                sel = [p for p in ps if self.shape(p) == shape]
                if not sel:
                    continue
                pr = protos[shape]
                # Mesh name is the component type key (a "~cyl" suffix when a type also has boxes).
                name = k if shape == "box" or len(sel) == len(ps) else k + "~cyl"
                gltf["meshes"].append(dict(name=name, primitives=[dict(
                    attributes=dict(POSITION=pr["POSITION"], NORMAL=pr["NORMAL"]), indices=pr["indices"],
                    material=len(gltf["materials"]) - 1)]))
                T, R, S = zip(*(self.trs(p) for p in sel))
                attrs = dict(TRANSLATION=accessor(b"".join(struct.pack("<3f", *v) for v in T), 5126, len(T), "VEC3"))
                if any(q != (0.0, 0.0, 0.0, 1.0) for q in R):
                    attrs["ROTATION"] = accessor(b"".join(struct.pack("<4f", *v) for v in R), 5126, len(R), "VEC4")
                attrs["SCALE"] = accessor(b"".join(struct.pack("<3f", *v) for v in S), 5126, len(S), "VEC3")
                gltf["nodes"].append(dict(name=t["label"], mesh=len(gltf["meshes"]) - 1,
                                          extensions=dict(EXT_mesh_gpu_instancing=dict(attributes=attrs)),
                                          extras=dict(layer=t["layer"], **t["info"])))
                gltf["scenes"][0]["nodes"].append(len(gltf["nodes"]) - 1)

        blob = b"".join(chunks)
        gltf["buffers"].append(dict(byteLength=len(blob)))
        js = json.dumps(gltf, separators=(",", ":")).encode()
        js += b" " * ((-len(js)) % 4)
        with open(path, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)))
            f.write(struct.pack("<I4s", len(js), b"JSON") + js)
            f.write(struct.pack("<I4s", len(blob), b"BIN\x00") + blob)

    def write_parts_csv(self, path):
        import csv
        c = self.counts()
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["type", "label", "layer", "shape", "instances", "info_json"])
            for k in self.type_order:
                t = self.types[k]
                w.writerow([k, t["label"], t["layer"], t["shape"], c[k], json.dumps(t["info"])])

    def write_all(self, outdir):
        os.makedirs(outdir, exist_ok=True)
        self.write_scene_js(os.path.join(outdir, "scene.js"))
        self.write_glb(os.path.join(outdir, self.id + ".glb"))
        self.write_usda(os.path.join(outdir, self.id + ".usda"))
        self.write_parts_csv(os.path.join(outdir, "parts.csv"))
        return dict(parts=len(self.parts), types=len(self.type_order))
