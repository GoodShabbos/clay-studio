"""Quick check that every shape and piece can be built and photographed, and that movement works. Run: python tests/test_shapes.py (about a minute)"""
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PIL import Image
from clay import motion
from clay.handmade import Handmade
from clay.workshop import HOME, Film, build, names, save_film
from clay.studio import Studio, circle, heart, oval, poly, rect, star


def seen(c, name):
    """How much of a tiny picture is clay."""
    with tempfile.TemporaryDirectory() as d:
        i = Image.open(c.shoot(f"{d}/x.png", (80, 80), 2)); i.load()
    a = i.getchannel("A").histogram(); share = sum(a[128:]) / 6400
    assert .03 < share and (share < .98 or c._view), f"{name}: {share:.0%} of the picture is clay"  # a scene may fill it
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
    "text": lambda c: c.text("Be 8!", ["hot", "blue"], arch=40),
    "group": lambda c: c.group(at=(1, 0, 0), size=.5).__enter__().slab(rect(1, 1), .3, "cream"),
}
if __name__ == "__main__":
    for n, make in SHAPES.items():
        c = Studio(detail=.05); make(c); s = seen(c, n); print(f"ok  {n:14} {s:.0%}")
    ring = Studio(detail=.04); SHAPES["ring"](ring)
    a = seen(ring, "ring")
    disc = Studio(detail=.04); disc.slab(circle(.6), .2, "pink"); assert a < seen(disc, "disc") - .1, "the hole was not cut"
    for n in names(roots=(HOME,)):
        c, _ = build(n, rough=True); print(f"ok  piece {n:8} {seen(c, n):.0%}")
    try: Studio().clay("grean"); raise SystemExit("a misspelt colour went unnoticed")
    except ValueError: print("ok  misspelt colour is refused")

    def refused(what, f, error=ValueError):
        try: f()
        except error: print(f"ok  {what}"); return
        raise SystemExit(f"this went unnoticed: {what}")
    import bpy
    # clay keeps its own surface when it moves
    c = Studio(detail=.05); o = c.ball(.5, "green"); c.settle(); before = [v.co.copy() for v in o.data.vertices]
    c.part(o).pose(shift=(3, 0, 1), turn=(0, 40, 0)); bpy.context.view_layer.update(); now = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices
    assert all((a - b.co).length < 1e-6 for a, b in zip(before, now)) and abs(o.matrix_world.translation.x - 3) < 1e-5; c.rest(); bpy.context.view_layer.update()
    assert o.matrix_world.translation.length < 1e-5; print("ok  clay moves without its surface changing")
    c = Studio(detail=.06); a, b = c.place("person", name="a"), c.place("person", name="b", at=(2, 0, 0)); a["head"].pose(turn=(0, 0, 50)); bpy.context.view_layer.update()
    assert a["head"].obj != b["head"].obj and a["head"].obj.matrix_world.to_euler().z > .5 > abs(b["head"].obj.matrix_world.to_euler().z); print("ok  two of the same prop move apart")
    refused("misspelt part is refused", lambda: a["haed"]); refused("letters a font lacks are refused", lambda: c.text("\u4f60"))
    for n in names(roots=(HOME,)):
        f = Film(n, rough=True)
        if f.moves and f.loop: assert f.joins() < .005, f"{n}: the loop jumps by {f.joins():.2f}"; print(f"ok  loop {n} joins")
    for how in ("pop", "drop", "rise", "spin", "press", "wave", "wobble", "bounce", "breathe"):
        f = Film("words", rough=True, options=dict(text="ab", how=how)); f.at(f.seconds)
        if not f.loop:
            bpy.context.view_layer.update(); assert all(abs(x - 1) < .03 for x in f.c.parts("word")[1].obj.scale), f"{how} does not settle"
        else: assert f.joins() < .005, f"{how} does not join"
    print("ok  lettering settles or joins")
    h = Handmade("bird", rough=True, steps=5); assert len(h.lumps) == 5; h.at(h.seconds); bpy.context.view_layer.update()
    assert all((l.hook.location - l.foot).length < 1e-6 and not l.objs[0].hide_render for l in h.lumps); print("ok  the hand leaves everything in place")
    # every letter is there, with as many holes as it should have
    import string
    for font in ("round", "chunky", "storybook"):
        c = Studio(detail=.03); all_ = string.ascii_letters + string.digits + "&?!.,'"; c.text(all_, font=font); c.settle()
        from clay.letters import layout
        holes = {ch: sum(len(q.interiors) for q in getattr(p, "geoms", [p])) for ch, p, _, _ in layout(all_, 1, font)}
        bits = {ch: len(getattr(p, "geoms", [p])) for ch, p, _, _ in layout(string.ascii_letters + string.digits, 1, font)}
        assert all(n == (2 if ch in "ij" else 1) for ch, n in bits.items()), f"{font} has a broken letter: {bits}"
        for part, (ch, p, _, _) in zip(c.parts("word"), layout(all_, 1, font)):
            bits = [o for o in part.obj.children if o.type == "MESH"]; wide = max(v.co.x for o in bits for v in o.data.vertices) - min(v.co.x for o in bits for v in o.data.vertices)
            assert abs(wide - (p.bounds[2] - p.bounds[0])) < .15, f"the {ch} of {font} is not whole"
        assert holes["8"] == 2 and holes["O"] == holes["D"] == holes["e"] == 1 and holes["f"] == 0, f"{font}: {holes}"
    print("ok  every letter of every font is whole")
    from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        for k in range(4): Image.new("RGBA", (40, 30), (200, 60 * k, 90, 255 if k else 0)).save(f"{d}/{k}.png")
        for kind in ("webp", "gif", "mp4", "webm"): assert save_film([f"{d}/{k}.png" for k in range(4)], f"{d}/x.{kind}", 12).stat().st_size > 100
        assert Image.open(f"{d}/x.webp").n_frames == 4; print("ok  films are saved as webp, gif, mp4 and webm")
