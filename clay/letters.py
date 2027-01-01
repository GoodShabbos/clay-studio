"""Letters as outlines, from the open-licensed fonts in fonts/ (or any .ttf / .otf file)."""
import functools
import pathlib

from shapely.affinity import scale, translate
from shapely.geometry import MultiPolygon, Polygon
from shapely.ops import unary_union

FONTS = pathlib.Path(__file__).resolve().parent.parent / "fonts"
NAMES = {"round": "Fredoka.ttf", "chunky": "LilitaOne.ttf", "storybook": "Caprasimo.ttf"}


@functools.lru_cache(None)
def _font(name):
    from fontTools.ttLib import TTFont
    path = FONTS / NAMES[name] if name in NAMES else pathlib.Path(name)
    if not path.exists(): raise ValueError(f"no font is called {name!r}; use {', '.join(NAMES)} or the path of a .ttf file")
    f = TTFont(path); axes = {a.axisTag: min(a.maxValue, 620) for a in f["fvar"].axes if a.axisTag == "wght"} if "fvar" in f else None
    glyphs = f.getGlyphSet(location=axes) if axes else f.getGlyphSet(); m = f.getBestCmap()
    return f, glyphs, m, _trace(glyphs, m[ord("H")]).bounds[3]


def _trace(glyphs, name):
    """One letter's outline, its curves turned into short straight steps and its holes cut out."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    pen = DecomposingRecordingPen(glyphs); glyphs[name].draw(pen); rings, ring = [], []
    for op, a in pen.value:
        if op == "moveTo": ring = [a[0]]
        elif op == "lineTo": ring.append(a[0])
        elif op == "qCurveTo":
            pts = list(a)
            if pts[-1] is None:  # a ring with no corner points at all
                pts = pts[:-1]; start = tuple((p + q) / 2 for p, q in zip(pts[-1], pts[0])); ring = [start]; pts.append(start)
            for i, q in enumerate(pts[:-1]):
                p0 = ring[-1]; end = pts[-1] if i == len(pts) - 2 else tuple((u + v) / 2 for u, v in zip(q, pts[i + 1]))
                ring += [tuple((1-t)**2 * u + 2*t*(1-t) * v + t*t * w for u, v, w in zip(p0, q, end)) for t in (k / 8 for k in range(1, 9))]
        elif op == "curveTo":
            p0 = ring[-1]; ring += [tuple((1-t)**3 * u + 3*t*(1-t)**2 * v + 3*t*t*(1-t) * w + t**3 * x for u, v, w, x in zip(p0, *a)) for t in (k / 10 for k in range(1, 11))]
        elif op in ("closePath", "endPath") and len(ring) > 2: rings.append(ring)
    # solid parts run one way round and holes the other; the biggest ring is always solid
    def area(r): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))
    if not rings: return Polygon()
    way = area(max(rings, key=lambda r: abs(area(r)))) > 0; solid = Polygon(); twice = Polygon(); holes = Polygon()
    for r in rings:
        p = Polygon(r).buffer(0)
        if (area(r) > 0) == way: twice = twice.union(solid.intersection(p)); solid = solid.union(p)
        else: holes = holes.union(p)
    return solid.difference(holes).union(twice)  # a stroke laid across a hole, like the bar of a B, stays


def _open(p, size):
    """Widen the narrow gaps in a letter, such as the mouth of an f or an e, which soft clay would close up."""
    parts = lambda q: [b for b in getattr(q, "geoms", [q]) if b.area > .004 * size * size]
    whole = unary_union([Polygon(q.exterior) for q in parts(p)])
    # where strokes overlap, slivers are left that are not really holes
    holes = [q for q in getattr(whole.difference(p), "geoms", [whole.difference(p)]) if q.area > .002 * size * size]
    for g, more in ((.04, .022), (.03, .012), (0, 0)):
        gaps = whole.buffer(g * size).buffer(-g * size).difference(whole); r = .02 * size
        wide = [q.buffer(more * size) for q in getattr(gaps, "geoms", [gaps]) if q.area > .0025 * size * size]  # smaller ones are only corners
        cut = whole.difference(unary_union(wide)).buffer(-r).buffer(2 * r).buffer(-r) if wide else whole
        if len(parts(cut)) == len(parts(whole)): break  # never let it break a letter apart
    bits = parts(cut.difference(unary_union(holes)))
    return bits[0] if len(bits) == 1 else MultiPolygon(bits)


def layout(text, size, font="round", gap=.04, line=1.45):
    """[(letter, outline standing on its own origin, x of its middle, z of its baseline)], each line centred on x = 0.
    size is the height of a capital letter."""
    f, glyphs, cmap, cap = _font(font); k = size / cap; out = []; lines = text.replace("\\n", "\n").split("\n")
    missing = sorted({ch for ch in text if ord(ch) not in cmap and ch not in "\n\\"})
    if missing: raise ValueError(f"the {font} font has no {' '.join(missing)}")
    for n, row in enumerate(lines):
        x, done = 0, []
        for ch in row:
            g = cmap[ord(ch)]; wide = glyphs[g].width * k; p = _trace(glyphs, g)
            if not p.is_empty: p = _open(scale(p, k, k, origin=(0, 0)), size); mid = (p.bounds[0] + p.bounds[2]) / 2; done.append((ch, translate(p, -mid), x + mid))
            x += wide + gap * size
        if done:
            lo, hi = done[0][1].bounds[0] + done[0][2], done[-1][1].bounds[2] + done[-1][2]
            out += [(ch, p, q - (lo + hi) / 2, (len(lines) - 1 - n) * line * size) for ch, p, q in done]
    return out
