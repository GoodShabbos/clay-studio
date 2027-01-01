"""Quick check that every shape and every piece can be built and photographed. Run: python tests/test_shapes.py (about a minute)"""
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PIL import Image
from clay.__main__ import build, names
from clay.studio import Studio, circle, heart, oval, poly, rect, star


def seen(c, name):
    """How much of a tiny picture is clay."""
    with tempfile.TemporaryDirectory() as d:
        i = Image.open(c.shoot(f"{d}/x.png", (80, 80), 2)); i.load()
    a = i.getchannel("A").histogram(); share = sum(a[128:]) / 6400
    assert .03 < share < .98, f"{name}: {share:.0%} of the picture is clay"
    return share


SHAPES = {
    "ball": lambda c: c.ball(.5, "green"),
    "block": lambda c: c.block(1, .5, .7, "#AA8866"),
    "slab": lambda c: c.slab(heart(1), .2, "hot"),
    "ring": lambda c: c.slab(circle(.6) - circle(.35), .2, "pink"),
    "star and oval": lambda c: (c.slab(star(.6), .2, "yellow"), c.slab(oval(1, .5), .2, "blue", at=(1, 0, 0))),
    "points": lambda c: c.slab(poly([(0, 0), (1, 0), (0, 1)]), .2, "mint"),
    "turned": lambda c: c.turned([(0, 0), (.5, 0), (.6, .8), (.5, .8), (.4, .1), (0, .1)], "sand"),
    "rope": lambda c: c.rope([(0, 0, 0), (.3, 0, .5), (1, 0, .6)], .1, "brown", taper=.4),
    "leaf": lambda c: c.leaf(1, .5, "leaf", turn=(40, 0, 90)),
    "group": lambda c: c.group(at=(1, 0, 0), size=.5).__enter__().slab(rect(1, 1), .3, "cream"),
}
if __name__ == "__main__":
    for n, make in SHAPES.items():
        c = Studio(detail=.05); make(c); s = seen(c, n); print(f"ok  {n:14} {s:.0%}")
    ring = Studio(detail=.04); SHAPES["ring"](ring)
    a = seen(ring, "ring")
    disc = Studio(detail=.04); disc.slab(circle(.6), .2, "pink"); assert a < seen(disc, "disc") - .1, "the hole was not cut"
    for n in names():
        c, _ = build(n, rough=True); print(f"ok  piece {n:8} {seen(c, n):.0%}")
    try: Studio().clay("grean"); raise SystemExit("a misspelt colour went unnoticed")
    except ValueError: print("ok  misspelt colour is refused")
