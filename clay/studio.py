"""The studio: clay, shapes, light and camera. Runs on Blender's own engine (the `bpy` package), no Blender window needed.

Directions: x is right, y is away from the viewer, z is up. The ground is z = 0. One unit is about the size of an apple;
a whole piece should fit roughly within 3 wide and 3 high. A scene is many pieces on a shared ground.

How movement works: make(c) builds everything once. `settle` then bakes each part, dents and all, so a part keeps its own
surface while it moves. After that a pose only moves, turns and stretches parts that are already made.
"""
import contextlib
import math
import random

import bpy
from mathutils import Euler, Vector

from . import outlines
from .palettes import MOODS, PALETTES


def _linear(hex_):
    c = [int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


class Part:
    """Something that can be posed: a named group, a placed piece, or a single shape."""

    def __init__(self, studio, obj):
        self.studio, self.obj = studio, obj
        self.rest = obj.location.copy(), obj.rotation_euler.to_quaternion(), obj.scale.copy()

    def __getitem__(self, name): return self.studio.part(name, self)

    def pose(self, shift=(0, 0, 0), turn=(0, 0, 0), size=1, at=None):
        """Move away from how it was made. shift: how far, in the space of whatever holds it. turn: degrees, in the part's own
        directions, about its own `at`. size: a number, or (x, y, z) to squash and stretch. at: an exact place instead of shift."""
        loc, rot, scale = self.rest; size = (size,) * 3 if isinstance(size, (int, float)) else size; o = self.obj
        o.rotation_mode = "QUATERNION"; o.location = (Vector(at) if at is not None else loc) + Vector(shift)
        o.rotation_quaternion = rot @ Euler(map(math.radians, turn)).to_quaternion()
        o.scale = [a * max(b, .001) for a, b in zip(scale, size)]  # exactly 0 would break the light on it
        return self


class Studio:
    def __init__(self, palette="garden", seed=1, detail=.022, dents=1.0):
        """detail: size of the finest lump of clay (smaller is finer and slower). dents: 0 smooth, 1 hand-pressed, 2 rough."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene, self.palette, self.detail, self.dents = bpy.context.scene, PALETTES[palette], detail, dents
        self.rnd, self._mats, self._at = random.Random(seed), {}, [None]
        self._parts, self._placed, self._view, self._mood, self._sky, self._rig, self._stands = {}, {}, None, "day", None, None, True; self._making, self._roots, self.recut = [], [], 0
        self.wobble = bpy.data.textures.new("wobble", "CLOUDS")
        self.wobble.noise_scale, self.wobble.noise_depth = .55, 1

    # ---- the clay itself ------------------------------------------------------------------------------------
    def clay(self, colour):
        """Matte, slightly uneven in colour, with thumb dents, dimples and a fine grain. Never shiny: shine reads as plastic."""
        name, _, glow = colour.partition("*"); hex_ = self.palette.get(name, name)
        if not hex_.startswith("#") or len(hex_) != 7:
            raise ValueError(f"unknown colour {colour!r}; use #RRGGBB or one of {', '.join(self.palette)}")
        glow = float(glow or 0); key = f"{hex_}*{glow}" if glow else hex_
        if key in self._mats:
            return self._mats[key]
        m = bpy.data.materials.new(key); m.use_nodes = True
        t = m.node_tree; b = t.nodes["Principled BSDF"].inputs; c = _linear(hex_)
        for k, v in {"Roughness": 1, "Specular IOR Level": 0, "Coat Weight": 0, "Sheen Weight": 0, "Subsurface Weight": 0}.items():
            b[k].default_value = v
        if glow: b["Emission Color"].default_value, b["Emission Strength"].default_value = c, glow
        # the grain follows where each bit of clay was when it was made, so it does not slide about when the part moves
        rest = t.nodes.new("ShaderNodeAttribute"); rest.attribute_name = "rest"
        still = rest.outputs["Vector"]; info = t.nodes.new("ShaderNodeObjectInfo"); add = t.nodes.new("ShaderNodeVectorMath")
        t.links.new(still, add.inputs[0]); t.links.new(info.outputs["Color"], add.inputs[1]); fresh = add.outputs[0]

        def noise(size, depth, rough=.6, where=still):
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
            n.inputs["Distance"].default_value = height; t.links.new(noise(size, depth, rough, fresh), n.inputs["Height"])
            if last: t.links.new(last, n.inputs["Normal"])
            last = n.outputs[0]
        t.links.new(last, b["Normal"]); self._mats[key] = m
        return m

    # ---- placing --------------------------------------------------------------------------------------------
    @contextlib.contextmanager
    def group(self, at=(0, 0, 0), turn=(0, 0, 0), size=1, name=None):
        """Everything made inside moves, turns and grows together. Groups can sit inside groups. Give it a name to pose it
        later with c.part(name); it then turns about `at`, so put `at` at the joint (a shoulder, a neck, a hinge)."""
        e = bpy.data.objects.new("group", None); self.scene.collection.objects.link(e)
        if name: e["part"] = name
        e.parent, e.location, e.rotation_euler, e.scale = self._at[-1], at, Euler(map(math.radians, turn)), (size,) * 3
        self._at.append(e)
        try: yield self
        finally: self._at.pop()

    def part(self, which, inside=None):
        """Find a named group so it can be posed. which: its name, or a shape you kept (b = c.ball(...); c.part(b))."""
        if isinstance(which, Part): return which
        key = (inside.obj.name if inside else "", which if isinstance(which, str) else which.name)
        if key not in self._parts:
            if isinstance(which, str):
                among = [o for o in (inside.obj.children_recursive if inside else self.scene.objects) if "part" in o]
                found = [o for o in among if o["part"] == which]
                if not found: raise ValueError(f"no part is called {which!r}; there are: {', '.join(sorted({o['part'] for o in among})) or 'none'}")
                which = found[0]
            # one object, one Part: a second one made mid-movement would mistake the pose for how it was made
            self._parts[key] = next((p for p in self._parts.values() if p.obj == which), None) or Part(self, which)
        return self._parts[key]

    def place(self, piece, at=(0, 0, 0), turn=0, size=1, name=None, stand=False, palette=None, **options):
        """Put another piece (or a prop) into this one, without its stand. turn: degrees round. options go to its make().
        Gives back a Part: bird = c.place("bird"); bird["head"].pose(turn=(0, 20, 0)). Repeats are nearly free."""
        from .workshop import load
        m = load(piece)
        if piece in self._making: raise ValueError(f"{piece!r} is being placed inside itself; if a prop has the same name as your piece, rename your piece")
        turn = (0, 0, turn) if isinstance(turn, (int, float)) else turn
        fine = round(self.detail / max(size, .15), 3); key = (piece, repr(sorted(options.items())), stand, palette, fine, self.palette is not None and id(self.palette))
        if key not in self._placed:
            root = bpy.data.objects.new("group", None); self.scene.collection.objects.link(root)
            keep = self.detail, self.palette, self._stands, self._at, self._view, self._mood, self._sky
            self.detail, self._stands, self._at = fine, stand, [root]
            if palette: self.palette = PALETTES[palette]
            self._making.append(piece)
            try: m.make(self, **options)
            finally: self._making.pop(); self.detail, self.palette, self._stands, self._at, self._view, self._mood, self._sky = keep
            self.settle(); self._placed[key] = root
        else: root = self._copy(self._placed[key])
        root["part"] = name or piece; root.parent = self._at[-1]; root.location, root.rotation_euler, root.scale = at, Euler(map(math.radians, turn)), (size,) * 3
        if not self._making[1:]: self._roots.append(root)
        return self.part(root)

    def _copy(self, root):
        made = {}
        for o in [root, *root.children_recursive]:
            n = o.copy(); made[o] = n; self.scene.collection.objects.link(n)  # shares the same clay, so it costs almost nothing
            if o is not root:
                n.parent = made[o.parent]
                if n.type == "MESH": n.color = [self.rnd.uniform(-9, 9) for _ in range(3)] + [1]; n["base"] = list(n.color)
        return made[root]

    def settle(self):
        """Bake every new part: its dents become part of it, and it can move without its surface changing."""
        bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get()
        new = [(o, bpy.data.meshes.new_from_object(o.evaluated_get(deps), depsgraph=deps)) for o in self.scene.objects if o.type == "MESH" and "done" not in o and "hole" not in o]
        for i, (o, me) in enumerate(new):
            if "holes" in o: new[i] = o, self._check_cut(o, me)
        for o, me in new:
            old = o.data; o.modifiers.clear(); o.data = me; o["done"] = 1; o.color = (0, 0, 0, 1)
            n = len(me.vertices)
            if n:
                import numpy as np
                v = np.empty(n * 3, "f"); me.vertices.foreach_get("co", v); w = np.array(o.matrix_world, "f")
                v = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]; me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", v.ravel().astype("f"))
            if not old.users: bpy.data.meshes.remove(old)
        for h in [o for o in self.scene.objects if "hole" in o]: bpy.data.objects.remove(h, do_unlink=True)

    def _check_cut(self, o, me):
        """Now and then a cut goes wrong: it swallows the part, or keeps the plug and not the letter. A good one has the right
        amount of clay and the right number of holes; if not, cut again another way and keep the best."""
        import bmesh

        def wrong(me):
            if len(me.vertices) < 9: return 9
            bm = bmesh.new(); bm.from_mesh(me); v = abs(bm.calc_volume()); bm.free()
            return abs(v / o["clay"] - 1) + .2 * (2 - 2 * o["holes"] != len(me.vertices) - len(me.edges) + len(me.polygons))

        best, cuts = wrong(me), [m for m in o.modifiers if m.type == "BOOLEAN"]
        for solver, nudge in (("MANIFOLD", 1), ("EXACT", 1.004), ("MANIFOLD", 1.004), ("EXACT", .994)):
            if best < .2: break
            for m in cuts: m.solver, m.object.scale = solver, (nudge, 1, nudge)
            bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get(); self.recut += 1
            other = bpy.data.meshes.new_from_object(o.evaluated_get(deps), depsgraph=deps); w = wrong(other)
            if w < best: me, other, best = other, me, w
            bpy.data.meshes.remove(other)
        if best > .7: raise ValueError("a part with a hole could not be cut: make it fatter, or its holes smaller")
        return me

    def rest(self):
        """Put every posed part back to how it was made."""
        for p in self._parts.values(): p.pose()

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
        r = bpy_o.modifiers.new("lumps", "REMESH"); r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", min(max(self.detail, max(bpy_o.dimensions) / 260), thin), True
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
            if q.interiors: o["holes"], o["clay"] = len(q.interiors), q.area * thick
            for hole in q.interiors:
                self._cut(o, list(hole.coords)[:-1], thick)
        return o

    def _cut(self, o, pts, thick):
        n = len(pts); v = [(x, s * thick, z) for s in (-1, 1) for x, z in pts]
        f = [tuple(range(n)), tuple(range(2*n - 1, n - 1, -1))] + [(i, i + n, (i+1) % n + n, (i+1) % n) for i in range(n)]
        me = bpy.data.meshes.new("hole"); me.from_pydata(v, [], f); me.update()
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        h = bpy.data.objects.new("hole", me); self.scene.collection.objects.link(h); h.parent = o; h.hide_render = True; h["hole"] = 1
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

    def text(self, words, colour="hot", size=1, thick=.34, font="round", at=(0, 0, 0), turn=(0, 0, 0), arch=0, gap=.04, line=1.45, crooked=1, standing=False, name="word"):
        """Chunky letters standing on `at`, each its own lump of clay. colour: one, or a list to go through. size: height of a
        capital. font: round, chunky, storybook or a .ttf file. arch: degrees the line bends up. crooked: 0 straight, 1 by hand.
        standing: the bottom line is on a shelf, so letters with tails (g, j, p, q, y) are lifted to stand on them.
        Gives a list of Parts, one a letter, which turn about the middle of their feet; find them again with c.parts(name)."""
        from .letters import layout
        colours = [colour] if isinstance(colour, str) else list(colour); made = []; r = random.Random(words); letters = layout(words, size, font, gap, line)
        if not letters: raise ValueError("there are no letters to make")
        half = max(max(abs(x + p.bounds[0]), abs(x + p.bounds[2])) for _, p, x, _ in letters)
        with self.group(at=at, turn=turn, name=name):
            for i, (ch, shape, x, z) in enumerate(letters):
                lean = r.uniform(-4, 4) * crooked; up = r.uniform(-.02, .02) * size * crooked; spin = r.uniform(-5, 5) * crooked
                if standing and z == 0 and shape.bounds[1] < -.08 * size: up -= shape.bounds[1]
                if arch:
                    a = math.radians(arch) / 2; R = half / math.sin(a); q = x / half * a; x, z = (R + z) * math.sin(q), (R + z) * math.cos(q) - R * math.cos(a); lean += math.degrees(q)
                with self.group(at=(x, 0, z + up), turn=(0, lean, spin), name=f"{name}{i}") as _:
                    self.slab(shape, thick * size, colours[i % len(colours)], soft=.13 * size)
                made.append(self.part(f"{name}{i}"))
        return made

    def parts(self, name):
        """Every part called name0, name1, name2 ... in order, such as the letters of a text."""
        out = []
        have = {o["part"] for o in self.scene.objects if "part" in o}
        while f"{name}{len(out)}" in have: out.append(self.part(f"{name}{len(out)}"))
        if not out: raise ValueError(f"no parts are called {name}0, {name}1 ...")
        return out

    def plinth(self, r=1.4, colour="base"):
        """The round stand under a piece. Its top is the ground (z = 0)."""
        if not self._stands: return None  # placed in a scene, which has a ground of its own
        o = self.turned([(0, -.6), (r, -.6), (r * 1.01, -.28), (r * .985, -.13), (r * .94, -.05), (r * .86, 0), (0, 0)], colour); o["stand"] = 1
        return o

    # ---- the set: ground, backdrop, mood, lamps, camera -------------------------------------------------------
    def ground(self, w=12, d=9, colour="green", at=(0, 0, 0), thick=.5):
        """A big soft-edged slab to stand a scene on. Its top is z = 0. Not counted when the camera frames the scene."""
        pts = []
        for i in range(72):
            a = i * math.pi / 36; k = (abs(math.cos(a)) ** 4 + abs(math.sin(a)) ** 4) ** -.25 * (1 + .025 * math.sin(3 * a + 1) + .015 * math.sin(7 * a))
            pts.append((w / 2 * k * math.cos(a), d / 2 * k * math.sin(a)))
        o = self.slab(pts, thick, colour, at=(at[0], at[1], at[2] - thick / 2), turn=(-90, 0, 0), soft=.2); o["set"] = 1
        return o

    def backdrop(self, colour="blue", w=18, h=9, y=4.5, curve=2.5, thick=.3):
        """A curved wall of clay behind everything, for sky or a room. Light passes through it, so it throws no shadow."""
        pts = [(w / 2 * k / 20, -curve * (k / 20) ** 2) for k in range(-20, 21)]; pts += [(x, q + thick) for x, q in reversed(pts)]
        o = self.slab(pts, h, colour, at=(0, y, h / 2 - .6), turn=(-90, 0, 0), soft=.05); o["set"] = 1; o.visible_shadow = False
        return o

    def sky(self, top, bottom=None):
        """A plain painted background behind the clay, fading from top to bottom."""
        self._sky = self._hex(top), self._hex(bottom or top)

    def _hex(self, colour): return self.palette.get(colour, colour)

    def mood(self, name):
        """The time of day: day, morning, dusk, night or cosy."""
        if name not in MOODS: raise ValueError(f"no mood is called {name!r}; there are: {', '.join(MOODS)}")
        self._mood = name

    def lamp(self, at, colour="#FFD08A", power=40, size=.3):
        """A small light inside the scene: a lantern, a window, a fire. It lights what is near it; the lamp itself is not seen."""
        l = bpy.data.lights.new("glow", "POINT"); l.shadow_soft_size, l.energy, l.color = size, power, _linear(self._hex(colour))[:3]
        o = bpy.data.objects.new("glow", l); self.scene.collection.objects.link(o); o.parent, o.location = self._at[-1], at
        return o

    def camera(self, look=(0, 0, 1), wide=8, around=0, above=14, lens=24):
        """Point the camera. look: the place in the middle of the picture. wide: how much fits from left to right there.
        lens: 12 is flat and toy-like, 24 natural, 40 deep. Call it in move(c, t) with changing numbers to move the camera."""
        self._view = dict(look=tuple(look), wide=wide, around=around, above=above, lens=lens)

    # ---- light, camera, picture -----------------------------------------------------------------------------
    def _lamp(self, at, size, power, colour, aim):
        l = bpy.data.lights.new("lamp", "AREA"); l.size, l.energy, l.color = size, power, _linear(colour)[:3]
        o = bpy.data.objects.new("lamp", l); self.scene.collection.objects.link(o); o.location = at; o["rig"] = 1
        o.rotation_euler = (Vector(aim) - Vector(at)).to_track_quat("-Z", "Y").to_euler()

    def _light(self, lo, hi):
        """One lamp high on the left does most of the work; two big soft ones keep the shadows gentle."""
        rig = (self._mood, *(round(x, 4) for x in (*lo, *hi)))
        if rig == self._rig: return
        for o in [o for o in self.scene.objects if "rig" in o]: bpy.data.objects.remove(o, do_unlink=True)
        mid = (lo + hi) / 2; span = max((hi - lo).length / 3.6, .3); m = MOODS[self._mood]
        for at, size, power, colour in m["lamps"]:
            self._lamp([mid[i] + at[i] * span for i in range(3)], size * span, power * span * span, colour, mid)
        w = bpy.data.worlds.new("sky"); self.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"].inputs
        b[0].default_value, b[1].default_value = _linear(m["sky"] or self.palette["sky"]), m["soft"]; self._rig = rig

    def bounds(self):
        """The outermost corners of every part made so far, as it will be seen. The ground and backdrop do not count."""
        self.settle(); bpy.context.view_layer.update(); all_ = [o for o in self.scene.objects if o.type == "MESH" and not o.hide_render]
        pts = [o.matrix_world @ Vector(c) for o in [o for o in all_ if "set" not in o] or all_ for c in o.bound_box]
        if not pts: raise ValueError("there is nothing to photograph yet: make() added no shapes")
        return pts

    def freshen(self, k, amount):
        """Press the surface again for pose number k, the gentle flicker of real stop-motion. amount: 0 none, 1 clearly seen."""
        r = random.Random(k % 4)
        for o in self.scene.objects:
            if o.type == "MESH": b = o.get("base", (0, 0, 0)); o.color = [b[i] + r.uniform(-.06, .06) * amount for i in range(3)] + [1]

    def aim(self, size=(1000, 1000), samples=48, around=0, above=14, margin=1.12, points=None, still=False, lit=None):
        """Set the lights and the camera without taking the picture. points: frame these corners instead of what is there now.
        still: with points, centre on them too (a film); without it a piece keeps turning about its middle. lit: corners to light."""
        sc = self.scene; self.settle(); pts = points or self.bounds(); W, H = size
        lo, hi = (Vector(f(p[i] for p in pts) for i in range(3)) for f in (min, max)); mid = (lo + hi) / 2
        self._light(*((Vector(f(p[i] for p in lit) for i in range(3)) for f in (min, max)) if lit else (lo, hi)))
        co = sc.camera
        if not co: co = bpy.data.objects.new("camera", bpy.data.cameras.new("camera")); sc.collection.objects.link(co); sc.camera = co
        cam = co.data; cam.clip_end = 2000; v = self._view
        if v: around, above = v["around"], v["above"]
        a, e = math.radians(around), math.radians(above); away = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        if v:
            cam.sensor_fit = "HORIZONTAL"; cam.angle = math.radians(v["lens"]); co.location = Vector(v["look"]) + away * (v["wide"] / 2 / math.tan(cam.angle / 2))
        else:
            cam.sensor_fit = "HORIZONTAL" if W >= H else "VERTICAL"; cam.angle = math.radians(12)
            right = Vector((math.cos(a), math.sin(a), 0)); up = right.cross(-away); pts = [p - mid for p in pts]
            if not points or still:  # centre what the camera sees; a turning piece keeps one centre instead
                shift = sum((d * (min(p.dot(d) for p in pts) + max(p.dot(d) for p in pts)) / 2 for d in (right, up)), Vector((0, 0, 0)))
                pts = [p - shift for p in pts]; mid = mid + shift
            need = max(max(abs(p.dot(right)) for p in pts) * 2 * (max(W, H) / W), max(abs(p.dot(up)) for p in pts) * 2 * (max(W, H) / H)) * margin
            co.location = mid + away * (need / 2 / math.tan(cam.angle / 2) + (hi - lo).length / 4)
        co.rotation_euler = (-away).to_track_quat("-Z", "Y").to_euler()
        r = sc.render; r.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = samples; cy.use_denoising = True; cy.max_bounces = 4
        r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.film_transparent = True; r.use_persistent_data = True
        r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"; sc.view_settings.view_transform = "Standard"

    def snap(self, path, background=None):
        """Take the picture that `aim` set up."""
        self.scene.render.filepath = str(path); bpy.ops.render.render(write_still=True)
        two = (self._hex(background),) * 2 if background else self._sky
        if two:
            from PIL import Image, ImageColor
            i = Image.open(path).convert("RGBA"); a, b = (ImageColor.getrgb(x) for x in two); col = Image.new("RGB", (1, i.height))
            for y in range(i.height): col.putpixel((0, y), tuple(round(a[k] + (b[k] - a[k]) * y / max(1, i.height - 1)) for k in range(3)))
            p = col.resize(i.size).convert("RGBA"); p.alpha_composite(i); p.convert("RGB").save(path)
        return path

    def shoot(self, path, size=(1000, 1000), samples=48, around=0, above=14, margin=1.12, background=None, points=None):
        """Light it and take the picture. around: degrees round the piece; above: how far the camera looks down."""
        self.aim(size, samples, around, above, margin, points); return self.snap(path, background)


# so that a piece needs only one import
rect, circle, oval, heart, star, poly = outlines.rect, outlines.circle, outlines.oval, outlines.heart, outlines.star, outlines.poly
