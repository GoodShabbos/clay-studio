"""The timelapse: a clay hand brings each part of any piece, presses it into place, and goes back for the next."""
import math

import bpy
from mathutils import Matrix, Vector

from .workshop import Film


class Lump:
    """Something the hand brings in one go."""

    def __init__(self, objs):
        self.objs = objs; pts = [o.matrix_world @ Vector(p) for o in objs if o.type == "MESH" for p in o.bound_box]
        self.lo, self.hi = (Vector(f(p[i] for p in pts) for i in range(3)) for f in (min, max))

    @property
    def mid(self): return (self.lo + self.hi) / 2

    def join(self, other): return Lump(self.objs + other.objs)


class Handmade(Film):
    def __init__(self, name, palette=None, rough=False, options=None, around=None, above=None, steps=14, seconds=None, skin="sand", sleeve="hot"):
        super().__init__(name, palette, rough, options, around, above); c = self.c
        self.at_rest(); self.first = c._view; self.box = self.lit = c.bounds(); bpy.context.view_layer.update()
        self.lumps = self._lumps(steps); n = len(self.lumps)
        # quicker and quicker, the way a timelapse feels, then a pause to look at it
        raw = [1 - .45 * i / max(1, n - 1) for i in range(n)]; total = (seconds or min(14, 2.2 + .62 * n)); hold = min(1.6, total * .25); k = (total - hold) / sum(raw)
        self.slots, t = [], 0
        for r in raw: self.slots.append((t, r * k)); t += r * k
        self.restarts = True; self.seconds, self.loop, self.moves, self.flicker = total, True, True, max(self.flicker, .5)
        a, e = math.radians(self._look("around")), math.radians(self._look("above")); right = Vector((math.cos(a), math.sin(a), 0))
        to_eye = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); up = to_eye.cross(right); self.eye, self.up = to_eye, up
        self.way = (right * .62 + up * .68 + to_eye * .42).normalized()  # the arm comes from the upper right, out of the way
        lo, hi = (Vector(f(p[i] for p in self.box) for i in range(3)) for f in (min, max)); wide = self.first["wide"] if self.first else (hi - lo).length
        self.far = wide * .95; self.hand_size = wide * .17 if self.first else min(wide * .24, (hi.z - lo.z) * .8)
        # every lump hangs from its own hook, so that pressing squashes it straight down whatever it was part of
        for l in self.lumps:
            l.foot = Vector((l.mid.x, l.mid.y, l.lo.z)); l.hook = bpy.data.objects.new("hook", None); c.scene.collection.objects.link(l.hook); l.hook.location = l.foot
            l.power = {o: o.data.energy for o in l.objs if o.type == "LIGHT"}
            for o in l.objs: w = o.matrix_world.copy(); o.parent = l.hook; o.matrix_parent_inverse = Matrix(); o.matrix_basis = Matrix.Translation(-l.foot) @ w
        self.hand = c.place("hand", name="the hand", size=self.hand_size, skin=skin, sleeve=sleeve); q = self.way.to_track_quat("Z", "Y")
        # roll the hand about its arm until its palm side faces the clay and its back faces us
        palm = q @ Vector((0, -1, 0)); want = (-to_eye - self.way * (-to_eye).dot(self.way)).normalized()
        roll = math.atan2(palm.cross(want).dot(self.way), palm.dot(want)); self.hand.obj.rotation_mode = "QUATERNION"; self.hand.obj.rotation_quaternion = (Matrix.Rotation(roll, 3, self.way).to_quaternion() @ q)
        self.hand.rest = (Vector(), self.hand.obj.rotation_quaternion.copy(), self.hand.obj.scale.copy())

    def _look(self, k): return (self.first or self.view)[k]

    def at_rest(self):
        """How it was made, but seen through the camera its film starts with."""
        super().at(0); self.c.rest()

    def _lumps(self, steps):
        done, lumps = set(), []; c = self.c
        skip = lambda o: o.type not in ("MESH", "LIGHT") or "rig" in o or "set" in o or "stand" in o
        letters = lambda o: next((a for a in self._above(o) if a.get("part", "").rstrip("0123456789") != a.get("part", "") and a.parent and a["part"].startswith(a.parent.get("part", "\\0"))), None)
        placed = set(c._roots)
        for o in c.scene.objects:
            if skip(o) or o in done: continue
            above = self._above(o); owner = next((a for a in reversed(above) if a in placed), None) or letters(o)  # a prop or a letter is brought whole
            mates = [q for q in (owner.children_recursive if owner else [o]) if not skip(q) and q not in done]; done.update(mates)
            if any(q.type == "MESH" for q in mates): lumps.append(Lump(mates))
        if not lumps: raise SystemExit("There is nothing here for the hand to bring")
        size = (max(l.hi.z for l in lumps) + max((l.hi - l.lo).length for l in lumps)) or 1
        while len(lumps) > max(1, steps):  # too many: bring neighbours that are small and close together
            def cost(i): a, b = lumps[i], lumps[i + 1]; return (a.mid - b.mid).length / size + .6 * max((a.hi - a.lo).length, (b.hi - b.lo).length) / size + .04 * (len(a.objs) + len(b.objs))
            i = min(range(len(lumps) - 1), key=cost); lumps[i:i + 2] = [lumps[i].join(lumps[i + 1])]
        return lumps

    def _above(self, o):
        out = []
        while o.parent: o = o.parent; out.append(o)
        return out

    def at(self, t):
        if not hasattr(self, "hand"): return super().at(t)
        c = self.c; c._view = dict(self.first, **self.turned) if self.first else None; hand = None
        for l, (start, long) in zip(self.lumps, self.slots):
            k = (t - start) / long; away = 0; flat = 0
            if k < 0: away = None
            elif k < .42: away = (1 - k / .42) ** 1.7
            elif k < .72: flat = .2 * math.sin(math.pi * (k - .42) / .3)
            s = 1 - flat; w = 1 / math.sqrt(s); l.hook.scale = (w, w, s) if away is not None else (.001,) * 3
            l.hook.location = l.foot + self.way * self.far * (away or 0); l.hook.hide_render = away is None
            for o in l.objs:
                o.hide_render = away is None
                if o in l.power: o.data.energy = l.power[o] * (1 if k > .55 else 0)
            if 0 <= k < 1:
                # fingertips on the side of the lump that faces the arm
                half = (l.hi - l.lo) / 2; tip = Vector((l.mid.x, l.mid.y, l.foot.z + (l.mid.z - l.foot.z) * s)) + Vector(self.way[i] * half[i] for i in range(3)) * .78 + self.eye * .04 * self.far
                out = away if k < .42 else 0 if k < .72 else ((k - .72) / .28) ** 1.7; hand = tip + self.way * self.far * out, 10 if k < .6 else -14 * min(1, (k - .6) / .15)
        if hand: self.hand.pose(at=hand[0]); self.hand["fingers"].pose(turn=(-hand[1], 0, 0)); self.hand["thumb"].pose(turn=(hand[1], 0, 0))
        else: self.hand.pose(at=self.way * self.far * 9 + Vector((0, 0, 500)))
