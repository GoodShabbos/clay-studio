"""The studio: clay, shapes, light and camera. Runs on Blender's own engine (the `bpy` package), no Blender window needed.

Directions: x is right, y is away from the viewer, z is up. The ground is z = 0. One unit is about the size of an apple;
a whole piece should fit roughly within 3 wide and 3 high.
"""
import contextlib
import math
import random

import bpy
from mathutils import Euler, Vector

from . import outlines
from .palettes import PALETTES


def _linear(hex_):
    c = [int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


class Studio:
    def __init__(self, palette="garden", seed=1, detail=.022, dents=1.0):
        """detail: size of the finest lump of clay (smaller is finer and slower). dents: 0 smooth, 1 hand-pressed, 2 rough."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene, self.palette, self.detail, self.dents = bpy.context.scene, PALETTES[palette], detail, dents
        self.rnd, self._mats, self._at = random.Random(seed), {}, [None]
        self.wobble = bpy.data.textures.new("wobble", "CLOUDS")
        self.wobble.noise_scale, self.wobble.noise_depth = .55, 1

    # ---- the clay itself ------------------------------------------------------------------------------------
    def clay(self, colour):
        """Matte, slightly uneven in colour, with thumb dents, dimples and a fine grain. Never shiny: shine reads as plastic."""
        hex_ = self.palette.get(colour, colour)
        if not hex_.startswith("#") or len(hex_) != 7:
            raise ValueError(f"unknown colour {colour!r}; use #RRGGBB or one of {', '.join(self.palette)}")
        if hex_ in self._mats:
            return self._mats[hex_]
        m = bpy.data.materials.new(hex_); m.use_nodes = True
        t = m.node_tree; b = t.nodes["Principled BSDF"].inputs; c = _linear(hex_)
        for k, v in {"Roughness": 1, "Specular IOR Level": 0, "Coat Weight": 0, "Sheen Weight": 0, "Subsurface Weight": 0}.items():
            b[k].default_value = v
        where = t.nodes.new("ShaderNodeNewGeometry").outputs["Position"]

        def noise(size, depth, rough=.6):
            n = t.nodes.new("ShaderNodeTexNoise")
            n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = size, depth, rough
            t.links.new(where, n.inputs["Vector"]); return n.outputs[0]

        mix = t.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs[6].default_value = tuple(x * .86 for x in c[:3]) + (1,)
        mix.inputs[7].default_value = tuple(min(1, x * 1.1) for x in c[:3]) + (1,)
        t.links.new(noise(2.6, 3), mix.inputs[0]); t.links.new(mix.outputs[2], b["Base Color"])
        last = None
        for size, depth, rough, strength, height in ((2.4, 1, .6, .3, .12), (7, 2, .6, .28, .035), (46, 3, .7, .3, .008)):
            n = t.nodes.new("ShaderNodeBump"); n.inputs["Strength"].default_value = min(1, strength * self.dents)
            n.inputs["Distance"].default_value = height; t.links.new(noise(size, depth, rough), n.inputs["Height"])
            if last: t.links.new(last, n.inputs["Normal"])
            last = n.outputs[0]
        t.links.new(last, b["Normal"]); self._mats[hex_] = m
        return m

    # ---- placing --------------------------------------------------------------------------------------------
    @contextlib.contextmanager
    def group(self, at=(0, 0, 0), turn=(0, 0, 0), size=1):
        """Everything made inside moves, turns and grows together. Groups can sit inside groups."""
        e = bpy.data.objects.new("group", None); self.scene.collection.objects.link(e)
        e.parent, e.location, e.rotation_euler, e.scale = self._at[-1], at, Euler(map(math.radians, turn)), (size,) * 3
        self._at.append(e)
        try: yield self
        finally: self._at.pop()

    def _add(self, verts, faces, colour, at, turn, soft=0, smooth=3, lumpy=1.0):
        me = bpy.data.meshes.new("clay"); me.from_pydata(verts, [], faces); me.update()
        bpy_o = bpy.data.objects.new("clay", me); self.scene.collection.objects.link(bpy_o)
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        bpy_o.parent, bpy_o.location, bpy_o.rotation_euler = self._at[-1], at, Euler(map(math.radians, turn))
        me.materials.append(self.clay(colour))
        if soft:
            b = bpy_o.modifiers.new("soft", "BEVEL"); b.width, b.segments, b.limit_method, b.angle_limit = soft, 6, "ANGLE", math.radians(40)
        # remake the shape out of even lumps, rub it smooth, then push it slightly out of true
        thin = max(.006, min(d for d in bpy_o.dimensions if d > 0) / 7) if verts else .02
        r = bpy_o.modifiers.new("lumps", "REMESH"); r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", min(self.detail, thin), True
        s = bpy_o.modifiers.new("rub", "SMOOTH"); s.factor, s.iterations = .5, smooth
        d = bpy_o.modifiers.new("hand", "DISPLACE"); d.texture, d.texture_coords, d.mid_level = self.wobble, "GLOBAL", .5
        d.strength = .05 * self.dents * lumpy
        return bpy_o

    # ---- shapes ---------------------------------------------------------------------------------------------
    def ball(self, r, colour, at=(0, 0, 0), squash=(1, 1, 1), turn=(0, 0, 0)):
        """A rolled ball. squash=(1, 1, .6) flattens it from the top; use it for pebbles, heads, buttons and eyes."""
        U, V = 40, 24; v = [(0, 0, -r)]
        for i in range(1, V):
            a = math.pi * i / V - math.pi / 2
            v += [(r * math.cos(a) * math.cos(2 * math.pi * j / U), r * math.cos(a) * math.sin(2 * math.pi * j / U), r * math.sin(a)) for j in range(U)]
        v.append((0, 0, r)); n = len(v) - 1; f = [(0, 1 + (j + 1) % U, 1 + j) for j in range(U)]
        f += [(1 + i*U + j, 1 + i*U + (j+1) % U, 1 + (i+1)*U + (j+1) % U, 1 + (i+1)*U + j) for i in range(V - 2) for j in range(U)]
        f += [(n, n - U + j, n - U + (j + 1) % U) for j in range(U)]
        return self._add([(x * squash[0], y * squash[1], z * squash[2]) for x, y, z in v], f, colour, at, turn, lumpy=min(1, r * 2))

    def block(self, w, d, h, colour, at=(0, 0, 0), turn=(0, 0, 0), soft=None):
        """A block standing on its base: w wide, d deep, h high."""
        x, y = w / 2, d / 2; v = [(a, b, c) for c in (0, h) for a, b in ((-x, -y), (x, -y), (x, y), (-x, y))]
        f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; s = min(w, d, h)
        return self._add(v, f, colour, at, turn, min(.13, s * .42) if soft is None else min(soft, s * .48))

    def slab(self, outline, thick, colour, at=(0, 0, 0), turn=(0, 0, 0), soft=None):
        """An outline cut from rolled clay, standing up and facing the viewer. turn=(-90, 0, 0) lays it flat, face up.
        The outline is a shapely shape (see clay.outlines) or a list of (x, z) points; `at` is its middle front to back."""
        from shapely.geometry import Polygon
        p = Polygon(outline) if isinstance(outline, (list, tuple)) else outline; p = p.simplify(.002)
        for q in getattr(p, "geoms", [p]):
            pts = list(q.exterior.coords)[:-1]
            if not q.exterior.is_ccw: pts.reverse()
            n = len(pts); v = [(x, -thick / 2, z) for x, z in pts] + [(x, thick / 2, z) for x, z in pts]
            f = [tuple(range(n)), tuple(range(2*n - 1, n - 1, -1))] + [(i, i + n, (i+1) % n + n, (i+1) % n) for i in range(n)]
            b = q.bounds; narrow = min(b[2] - b[0], b[3] - b[1])
            o = self._add(v, f, colour, at, turn, min(thick * .42, narrow * .25, .12) if soft is None else min(soft, thick * .48), lumpy=min(1, narrow * 1.5))
            for hole in q.interiors:
                self._cut(o, list(hole.coords)[:-1], thick)
        return o

    def _cut(self, o, pts, thick):
        n = len(pts); v = [(x, s * thick, z) for s in (-1, 1) for x, z in pts]
        f = [tuple(range(n)), tuple(range(2*n - 1, n - 1, -1))] + [(i, i + n, (i+1) % n + n, (i+1) % n) for i in range(n)]
        me = bpy.data.meshes.new("hole"); me.from_pydata(v, [], f); me.update()
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        h = bpy.data.objects.new("hole", me); self.scene.collection.objects.link(h); h.parent = o; h.hide_render = True
        m = o.modifiers.new("hole", "BOOLEAN"); m.operation, m.object, m.solver = "DIFFERENCE", h, "EXACT"
        o.modifiers.move(len(o.modifiers) - 1, 1 if o.modifiers[0].type == "BEVEL" else 0)

    def turned(self, profile, colour, at=(0, 0, 0), turn=(0, 0, 0)):
        """Made on a potter's wheel: (radius, height) points from the bottom up. For a hollow pot go up the outside, over the
        rim and down the inside. Start and end at radius 0."""
        N = 64; P = [(max(r, 0), z) for r, z in profile]; v, rings = [], []
        for r, z in P:
            if r < 1e-4: rings.append([len(v)]); v.append((0, 0, z))
            else: rings.append(list(range(len(v), len(v) + N))); v += [(r * math.cos(2*math.pi*j/N), r * math.sin(2*math.pi*j/N), z) for j in range(N)]
        f = []
        for a, b in zip(rings, rings[1:]):
            for j in range(N):
                k = (j + 1) % N
                if len(a) > 1 and len(b) > 1: f.append((a[j], a[k], b[k], b[j]))
                elif len(b) > 1: f.append((a[0], b[k], b[j]))
                elif len(a) > 1: f.append((a[j], a[k], b[0]))
        for ring, flip in ((rings[0], True), (rings[-1], False)):
            if len(ring) > 1: f.append(tuple(reversed(ring)) if flip else tuple(ring))
        return self._add(v, f, colour, at, turn, smooth=6)

    def rope(self, points, r, colour, at=(0, 0, 0), turn=(0, 0, 0), taper=1):
        """A rolled sausage of clay bent through the points (x, y, z). taper=.3 makes the far end thinner. Handles, stems, tails."""
        P = [Vector(p) for p in points]; path = []
        for i in range(len(P) - 1):  # a smooth curve through every point
            a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
            path += [.5 * (2*b + (c - a) * t + (2*a - 5*b + 4*c - d) * t*t + (3*b - a - 3*c + d) * t**3) for t in (k / 10 for k in range(10))]
        path.append(P[-1]); S = 20; n = len(path); v, side = [], None
        # rounded ends: a few shrinking rings beyond each end
        t0, t1 = (path[1] - path[0]).normalized(), (path[-1] - path[-2]).normalized(); rings = []
        for k in range(5, 0, -1): a = k / 5 * 1.45; rings.append((path[0] - t0 * r * math.sin(a), t0, r * math.cos(a)))
        for i, q in enumerate(path): rings.append((q, (path[min(n-1, i+1)] - path[max(0, i-1)]).normalized(), r * (1 + (taper - 1) * i / (n - 1))))
        for k in range(1, 6): a = k / 5 * 1.45; rings.append((path[-1] + t1 * r * taper * math.sin(a), t1, r * taper * math.cos(a)))
        for q, t, w in rings:
            side = (side - t * side.dot(t)).normalized() if side else t.orthogonal().normalized(); up = t.cross(side)
            v += [tuple(q + (side * math.cos(2*math.pi*j/S) + up * math.sin(2*math.pi*j/S)) * w) for j in range(S)]
        f = [(i*S + j, i*S + (j+1) % S, (i+1)*S + (j+1) % S, (i+1)*S + j) for i in range(len(rings) - 1) for j in range(S)]
        f += [tuple(reversed(range(S))), tuple(range(len(v) - S, len(v)))]
        return self._add(v, f, colour, at, turn, lumpy=min(1, r * 4))

    def leaf(self, length, width, colour, at=(0, 0, 0), turn=(0, 0, 0), bend=.35):
        """A pinched leaf with a pressed vein, growing along y from `at` and drooping by `bend`. turn x up to lift it, z to face round."""
        U, V = 26, 20; v, f = [], []
        for i in range(U + 1):
            u = i / U; h = width / 2 * max(.03, math.sin(math.pi * min(1, u ** .8)) ** .75)
            for j in range(V):
                a = 2 * math.pi * j / V; top = math.sin(a) > 0
                v.append((h * math.cos(a), u * length, -.5 * bend * length * u * u + max(h * .34, .03) * math.sin(a) - (.09 * width * math.exp(-(math.cos(a) / .2) ** 2) if top else 0)))
        for i in range(U):
            for j in range(V): k = (j + 1) % V; f.append((i*V + j, i*V + k, (i+1)*V + k, (i+1)*V + j))
        f += [tuple(reversed(range(V))), tuple(range(U * V, U * V + V))]
        return self._add(v, f, colour, at, turn, smooth=2, lumpy=.5)

    def plinth(self, r=1.4, colour="base"):
        """The round stand under a piece. Its top is the ground (z = 0)."""
        return self.turned([(0, -.6), (r, -.6), (r * 1.01, -.28), (r * .985, -.13), (r * .94, -.05), (r * .86, 0), (0, 0)], colour)

    # ---- light, camera, picture -----------------------------------------------------------------------------
    def _lamp(self, at, size, power, colour, aim):
        l = bpy.data.lights.new("lamp", "AREA"); l.size, l.energy, l.color = size, power, _linear(colour)[:3]
        o = bpy.data.objects.new("lamp", l); self.scene.collection.objects.link(o); o.location = at
        o.rotation_euler = (Vector(aim) - Vector(at)).to_track_quat("-Z", "Y").to_euler()

    def bounds(self):
        """The outermost corners of every part made so far, as it will be seen."""
        bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get(); pts = []
        for o in self.scene.objects:
            if o.type != "MESH" or o.hide_render: continue
            e = o.evaluated_get(deps)
            pts += [e.matrix_world @ Vector(c) for c in e.bound_box]
        if not pts: raise ValueError("there is nothing to photograph yet: make() added no shapes")
        return pts

    def shoot(self, path, size=(1000, 1000), samples=48, around=0, above=14, margin=1.12, background=None, points=None):
        """Light it and take the picture. around: degrees round the piece; above: how far the camera looks down."""
        sc = self.scene; pts = points or self.bounds(); lo, hi = (Vector(f(p[i] for p in pts) for i in range(3)) for f in (min, max)); mid = (lo + hi) / 2
        for o in [o for o in sc.objects if o.type in ("LIGHT", "CAMERA")]: bpy.data.objects.remove(o, do_unlink=True)
        span = max((hi - lo).length / 3.6, .3); z = mid.z; k = span * span; S = lambda x, y, h: (mid.x + x * span, mid.y + y * span, z + h * span)
        # one warm lamp high on the left does most of the work; two big soft ones keep the shadows gentle
        self._lamp(S(-6, -4, 6), 3.2 * span, 760 * k, "#FFF8EE", mid); self._lamp(S(7, -6, 2), 7 * span, 170 * k, "#FFDDE3", mid)
        self._lamp(S(2, 7, 5), 5 * span, 240 * k, "#FFEFEA", mid)
        w = bpy.data.worlds.new("sky"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"].inputs
        b[0].default_value, b[1].default_value = _linear(self.palette["sky"]), .6
        W, H = size; cam = bpy.data.cameras.new("camera"); co = bpy.data.objects.new("camera", cam); sc.collection.objects.link(co); sc.camera = co
        cam.sensor_fit = "HORIZONTAL" if W >= H else "VERTICAL"; cam.angle = math.radians(12)
        a, e = math.radians(around), math.radians(above); away = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        right = Vector((math.cos(a), math.sin(a), 0)); up = right.cross(-away)
        pts = [p - mid for p in pts]
        if not points:  # centre what the camera sees; a turning piece keeps one centre instead
            shift = sum((d * (min(p.dot(d) for p in pts) + max(p.dot(d) for p in pts)) / 2 for d in (right, up)), Vector((0, 0, 0)))
            pts = [p - shift for p in pts]; mid = mid + shift
        need = max(max(abs(p.dot(right)) for p in pts) * 2 * (max(W, H) / W), max(abs(p.dot(up)) for p in pts) * 2 * (max(W, H) / H)) * margin
        co.location = mid + away * (need / 2 / math.tan(cam.angle / 2) + (hi - lo).length / 4); co.rotation_euler = (-away).to_track_quat("-Z", "Y").to_euler()
        r = sc.render; r.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = samples; cy.use_denoising = True; cy.max_bounces = 4
        r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.film_transparent = True
        r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"; sc.view_settings.view_transform = "Standard"
        r.filepath = str(path); bpy.ops.render.render(write_still=True)
        if background:
            from PIL import Image
            i = Image.open(path).convert("RGBA"); p = Image.new("RGBA", i.size, self.palette.get(background, background)); p.alpha_composite(i); p.convert("RGB").save(path)
        return path


# so that a piece needs only one import
rect, circle, oval, heart, star, poly = outlines.rect, outlines.circle, outlines.oval, outlines.heart, outlines.star, outlines.poly
