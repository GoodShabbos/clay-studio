"""Flat outlines to cut from a slab of clay. All are shapely Polygons, so they can be joined (a | b),
cut (a - b), grown (a.buffer(.1)), and moved with move() / turn() / scaled()."""
import math
from shapely.affinity import rotate, scale, translate
from shapely.geometry import Polygon


def rect(w, h, round=.1, x=0, y=0):
    r = min(round, w * .499, h * .499)
    return translate(Polygon([(-w/2+r, -h/2+r), (w/2-r, -h/2+r), (w/2-r, h/2-r), (-w/2+r, h/2-r)]).buffer(r, 12), x, y)


def circle(r, x=0, y=0):
    return Polygon([(x + r * math.cos(a * math.pi / 36), y + r * math.sin(a * math.pi / 36)) for a in range(72)])


def oval(w, h, x=0, y=0):
    return translate(scale(circle(.5), w, h), x, y)


def heart(size=1, x=0, y=0):
    p = []
    for i in range(90):
        t = i / 90 * 2 * math.pi
        p.append((16 * math.sin(t) ** 3, 13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t) + 2))
    return translate(scale(Polygon(p), size / 33, size / 33, origin=(0, 0)), x, y)


def star(r, points=5, inner=.55, x=0, y=0):
    p = [((r if i % 2 == 0 else r * inner) * math.sin(i * math.pi / points) + x,
          (r if i % 2 == 0 else r * inner) * math.cos(i * math.pi / points) + y) for i in range(points * 2)]
    return Polygon(p).buffer(-r * .06).buffer(r * .1)


def poly(points, round=.05):
    """Any outline from corner points, with its corners softened."""
    return Polygon(points).buffer(-round).buffer(round * 2, 12).buffer(-round, 12)


def move(p, x=0, y=0): return translate(p, x, y)
def turn(p, degrees): return rotate(p, degrees, origin=(0, 0))
def scaled(p, sx, sy=None): return scale(p, sx, sx if sy is None else sy, origin=(0, 0))
