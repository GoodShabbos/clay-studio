"""python -m clay <draft|render|storyboard|preview|animate|set|turn|sheet|new|list> ...   (-h for help)"""
import argparse
import sys
import time

from . import workshop
from .workshop import HOME, OUT, WORK, Film, build, load, names, save_film, sheet  # build and names are used by the tests

PIECE = '''"""{title}"""
from clay.studio import circle, heart, oval, poly, rect, star

PALETTE = "garden"


def make(c):
    c.plinth()
    c.ball(.6, "green", at=(0, 0, .6))
'''
MOVING = '''"""{title}"""
from clay.motion import wave
from clay.studio import circle, heart, oval, poly, rect, star

PALETTE = "garden"
SECONDS = 2


def make(c):
    with c.group(at=(0, 0, 0), name="body"):
        c.ball(.6, "green", at=(0, 0, .6))


def move(c, t):
    c.part("body").pose(size=wave(t, 2, 1, 1.08))
'''
SCENE = '''"""{title}"""
from clay.motion import ease, keys, walk, wave

PALETTE = "garden"
SIZE = (1280, 720)
SECONDS = 6
LOOP = False


def make(c):
    c.mood("day")
    c.backdrop("blue"); c.ground(13, 9, "green")
    c.place("tree", at=(-2.6, 1.2, 0))
    c.place("person", at=(0, 0, 0), name="friend", top="hot")
    c.camera(look=(0, 0, 1.3), wide=8, above=10)


def move(c, t):
    c.part("friend")["arm_right"].pose(turn=(0, -ease(t, 1, 1.6, 0, 130) + wave(t, .8, -12, 12), 0))
    c.camera(look=(0, 0, 1.3), wide=ease(t, 0, 5, 8, 6.5), above=10)
'''


def opts(pairs):
    out = {}
    for p in pairs or []:
        k, eq, v = p.partition("=")
        if not eq: sys.exit(f"Write options as name=value, not {p!r}")
        try: out[k] = float(v) if "." in v else int(v)
        except ValueError: out[k] = v
    return out


def size_of(text):
    try: w, h = (int(x) for x in text.lower().split("x")); return w, h
    except ValueError: sys.exit(f"Write a size as 1280x720, not {text!r}")


def picture(f):
    from PIL import Image
    i = Image.open(f).convert("RGBA"); i.load(); f.unlink(); return i


def fit(size, longest):
    """The same shape, smaller; even numbers, which films need."""
    k = min(1, longest / max(size)); return tuple(max(2, round(x * k / 2) * 2) for x in size)


def warn_join(f):
    if f.moves and f.loop and not f.restarts and (j := f.joins()) > .005: print(f"  NOTE: the loop does not join: something jumps {j:.2f} between the end and the start. Make every `every` divide into SECONDS, or set LOOP = False")


def main(argv=None):
    a = argparse.ArgumentParser(prog="clay", description="Clay pictures and films from a few lines of description."); s = a.add_subparsers(dest="do", required=True)
    for n, h in (("draft", "a quick, rough look from two sides"), ("render", "the finished picture"), ("storyboard", "moments of the film side by side, rough"),
                 ("preview", "the whole film, small and rough"), ("animate", "the finished film or loop"), ("handmade", "a timelapse: a clay hand presses each part into place"), ("set", "every picture in a SET, all to one scale"),
                 ("turn", "the piece turning round, as an animated WebP")):
        p = s.add_parser(n, help=h); p.add_argument("pieces", nargs="+"); p.add_argument("--palette"); p.add_argument("--background", help="a colour; left out, the picture is see-through")
        p.add_argument("--option", "-o", action="append", metavar="NAME=VALUE", help="passed to make()")
        if n != "draft" and n != "storyboard" and n != "preview": p.add_argument("--size"); p.add_argument("--samples", type=int)
        if n != "turn": p.add_argument("--around", type=float); p.add_argument("--above", type=float)
        if n in ("draft", "render"): p.add_argument("--time", type=float, default=0, help="this many seconds into its movement")
        if n == "storyboard": p.add_argument("--shots", type=int, default=8)
        if n in ("animate", "set", "handmade"): p.add_argument("--to", default=None, help="webp, gif, mp4 or webm; several with commas")
        if n not in ("set", "turn"): p.add_argument("--name", help="what to call the finished file")
        if n in ("animate", "handmade"): p.add_argument("--fps", type=int)
        if n == "handmade":
            p.add_argument("--steps", type=int, default=14, help="how many times the hand comes, at most"); p.add_argument("--seconds", type=float)
            p.add_argument("--skin", default="sand"); p.add_argument("--sleeve", default="hot"); g = p.add_mutually_exclusive_group(); g.add_argument("--storyboard", action="store_true"); g.add_argument("--preview", action="store_true")
        if n == "set": p.add_argument("--moving", action="store_true", help="loops instead of still pictures")
        if n == "turn": p.add_argument("--frames", type=int, default=24)
    p = s.add_parser("new", help="start a new piece"); p.add_argument("name"); g = p.add_mutually_exclusive_group(); g.add_argument("--moving", action="store_true"); g.add_argument("--scene", action="store_true")
    p = s.add_parser("sheet", help="lay finished pictures side by side"); p.add_argument("pictures", nargs="+"); p.add_argument("--to", default=str(OUT / "sheet.png")); p.add_argument("--background", default="#FDF6F0")
    s.add_parser("list", help="the pieces, scenes and props there are"); o = a.parse_args(argv)
    if o.do == "list":
        for shelf in workshop.SHELVES:
            print(f"{shelf}:")
            for n in names((shelf,)): d = (workshop.find(n).read_text(encoding="utf-8").split('"""') + ["", ""])[1].strip().splitlines(); print(f"  {n:14} {d[0] if d else ''}")
        return
    if o.do == "new":
        if not o.name.isidentifier(): sys.exit("Use a simple name such as paper_boat")
        f = WORK / ("scenes" if o.scene else "pieces") / f"{o.name}.py"
        if f.exists(): sys.exit(f"{f} is already there")
        f.parent.mkdir(exist_ok=True); f.write_text((SCENE if o.scene else MOVING if o.moving else PIECE).format(title=o.name.replace("_", " ").capitalize()), encoding="utf-8"); print(f); return
    OUT.mkdir(exist_ok=True)
    from PIL import Image
    if o.do == "sheet": print(sheet([Image.open(f) for f in o.pictures], o.to, o.background)); return
    for n in o.pieces:
        t = time.time()
        for to in globals()[f"do_{o.do}"](n, o): print(f"{to}  ({time.time() - t:.0f}s)")


def film(n, o, rough=False, options=None):
    return Film(n, o.palette, rough, {**opts(o.option), **(options or {})}, getattr(o, "around", None), getattr(o, "above", None))


def do_draft(n, o):
    f = film(n, o, True); size = fit(f.size or (420, 420), 640 if f.first else 420); shots = [f.shot(o.time, OUT / f".{n}-0.png", size, 10, o.background)]
    if f.first:  # a scene has an arranged camera: its second view is from high up, to see where things stand
        f.turned = {"above": 60}; f.at(o.time); wide = f.c._view["wide"]; f.turned["wide"] = wide * 1.5
        # the backdrop would be in the way from some sides
        shots.append(f.shot(o.time, OUT / f".{n}-1.png", size, 10, o.background))
    else: shots.append(f.shot(o.time, OUT / f".{n}-1.png", size, 10, o.background, extra=50))
    yield sheet([picture(x) for x in shots], OUT / f"{called(n, o)}-draft.png", o.background or "#FDF6F0")


def do_render(n, o):
    f = film(n, o)
    yield f.shot(o.time, OUT / f"{called(n, o)}.png", size_of(o.size) if o.size else f.size or (1200, 1200), o.samples or 64, o.background, box=None if o.time == 0 and f.moves else f.c.bounds() if not f.moves else None)


def must_move(f, n):
    if not f.moves: sys.exit(f"{n} does not move yet: give it a move(c, t)")


def called(n, o): return getattr(o, "name", None) or n


def storyboard(f, n, o, shots):
    warn_join(f); k = max(2, shots); last = f.seconds * (k - 1) / k if f.loop else f.seconds
    times = [last * i / (k - 1) for i in range(k)]; size = fit(f.size or (300, 300), 480 if f.first else 300)
    yield sheet([picture(f.shot(t, OUT / f".{n}-{i}.png", size, 8, o.background)) for i, t in enumerate(times)], OUT / f"{n}-storyboard.png", o.background or "#FDF6F0", per=3 if f.first else 4, labels=[f"{t:.1f}s" for t in times])


def preview(f, n, o):
    warn_join(f); fps = max(1, f.fps // 2) if f.seconds > 4 else f.fps
    files = f.frames(fps, fit(f.size or (300, 300), 480 if f.first else 300), 6, o.background); yield save_film(files, OUT / f"{n}-preview.{'mp4' if f.first else 'webp'}", fps, f.loop)


def animate(f, n, o):
    warn_join(f); fps = o.fps or f.fps; files = f.frames(fps, size_of(o.size) if o.size else f.size or (512, 512), o.samples or (10 if f.first else 24), o.background)
    for kind in (o.to or ("mp4" if f.first else "webp")).split(","): yield save_film(files, OUT / f"{n}.{kind.strip()}", fps, f.loop, o.background or "#FDF6F0")


def do_storyboard(n, o): f = film(n, o, True); must_move(f, n); yield from storyboard(f, called(n, o), o, o.shots)
def do_preview(n, o): f = film(n, o, True); must_move(f, n); yield from preview(f, called(n, o), o)
def do_animate(n, o): f = film(n, o); must_move(f, n); yield from animate(f, called(n, o), o)


def do_handmade(n, o):
    from .handmade import Handmade
    f = Handmade(n, o.palette, o.storyboard or o.preview, opts(o.option), o.around, o.above, o.steps, o.seconds, o.skin, o.sleeve); n = called(n, o) + ("" if o.name else "-handmade")
    print(f"  the hand brings {len(f.lumps)} things in {f.seconds:.1f}s"); yield from storyboard(f, n, o, 12) if o.storyboard else preview(f, n, o) if o.preview else animate(f, n, o)


def do_set(n, o):
    members = getattr(load(n), "SET", None)
    if not members: sys.exit(f"{n} is not a set: give it SET = {{'calm': dict(...), ...}} and make(c, ...) that takes those options")
    to = OUT / n; to.mkdir(exist_ok=True); size = size_of(o.size) if o.size else (512, 512); done = []
    # one frame for all of them, so they keep the same scale and sit at the same height
    box = [p for k in members for p in film(n, o, True, members[k]).box]
    for k, options in members.items():
        f = film(n, o, False, options); f.box = f.lit = box
        if o.moving:
            must_move(f, n); warn_join(f); f.name = f"{n}-{k}"; files = f.frames(f.fps, size, o.samples or 20, o.background)
            for kind in (o.to or "webp").split(","): yield save_film(files, to / f"{k}.{kind.strip()}", f.fps, f.loop, o.background or "#FDF6F0")
        else: yield f.shot(0, to / f"{k}.png", size, o.samples or 48, o.background); done.append(to / f"{k}.png")
    if done:
        from PIL import Image
        yield sheet([Image.open(p) for p in done], OUT / f"{n}-set.png", o.background or "#FDF6F0", per=min(len(done), 4))


def do_turn(n, o):
    c, m = build(n, o.palette, options=opts(o.option)); box, files = c.bounds(), []
    for k in range(o.frames):
        f = OUT / f".{n}-{k}.png"; files.append(f); c.shoot(f, size_of(o.size or "480x480"), o.samples or 20, around=360 * k / o.frames, above=getattr(m, "ABOVE", 14), background=o.background, points=box)
    to = save_film(files, OUT / f"{n}-turn.webp", 11)
    for f in files: f.unlink()
    yield to


if __name__ == "__main__": main()
