"""python -m clay <draft|render|turn|sheet|new|list> ...   (python -m clay -h for help)"""
import argparse
import importlib.util
import inspect
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
PIECES, OUT = ROOT / "pieces", ROOT / "out"

NEW = '''"""{title}"""
from clay.studio import circle, heart, oval, poly, rect, star

PALETTE = "garden"


def make(c):
    c.plinth()
    c.ball(.6, "green", at=(0, 0, .6))
'''


def names(): return sorted(p.stem for p in PIECES.glob("*.py") if not p.stem.startswith("_"))


def load(name):
    path = PIECES / f"{name}.py"
    if not path.exists(): sys.exit(f"There is no piece called {name!r}. There are: {', '.join(names()) or 'none yet'}")
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def build(name, palette=None, rough=False):
    from .studio import Studio
    m = load(name); c = Studio(palette or getattr(m, "PALETTE", "garden"), detail=.035 if rough else getattr(m, "DETAIL", .022), dents=getattr(m, "DENTS", 1.0))
    m.make(c); return c, m


def main(argv=None):
    a = argparse.ArgumentParser(prog="python -m clay", description="Clay artwork from a few lines of description."); s = a.add_subparsers(dest="do", required=True)
    for n, h in (("draft", "a quick, rough look: front and side together"), ("render", "the finished picture"), ("turn", "the piece turning round, as an animated WebP")):
        p = s.add_parser(n, help=h); p.add_argument("pieces", nargs="+"); p.add_argument("--palette"); p.add_argument("--background", help="a colour; left out, the picture is see-through")
        if n != "draft": p.add_argument("--size", default="1200x1200" if n == "render" else "480x480"); p.add_argument("--samples", type=int, default=64 if n == "render" else 20)
        if n == "render": p.add_argument("--around", type=float); p.add_argument("--above", type=float)
        if n == "turn": p.add_argument("--frames", type=int, default=24)
    p = s.add_parser("new", help="start a new piece"); p.add_argument("name")
    p = s.add_parser("sheet", help="lay finished pictures side by side"); p.add_argument("pictures", nargs="+"); p.add_argument("--to", default=str(OUT / "sheet.png")); p.add_argument("--background", default="#FDF6F0")
    s.add_parser("list", help="the pieces there are"); o = a.parse_args(argv)
    OUT.mkdir(exist_ok=True)
    if o.do == "list": print("\n".join(names())); return
    if o.do == "new":
        if not o.name.isidentifier(): sys.exit("Use a simple name such as paper_boat")
        f = PIECES / f"{o.name}.py"
        if f.exists(): sys.exit(f"{f} is already there")
        f.write_text(NEW.format(title=o.name.replace("_", " ").capitalize()), encoding="utf-8"); print(f); return
    from PIL import Image
    if o.do == "sheet": print(sheet([Image.open(f).convert("RGBA") for f in o.pictures], o.to, o.background)); return
    for n in o.pieces:
        t = time.time(); c, m = build(n, o.palette, o.do == "draft"); view = dict(around=getattr(m, "AROUND", 0), above=getattr(m, "ABOVE", 14))
        if o.do == "draft":
            shots = []
            for k, turn in enumerate((0, 50)):
                f = OUT / f".{n}-{k}.png"; c.shoot(f, (420, 420), 10, **{**view, "around": view["around"] + turn}); shots.append(Image.open(f).convert("RGBA")); shots[-1].load(); f.unlink()
            to = sheet(shots, OUT / f"{n}-draft.png", o.background or "#FDF6F0")
        else:
            size = tuple(int(x) for x in o.size.lower().split("x"))
            if o.do == "render":
                view.update({k: v for k, v in (("around", o.around), ("above", o.above)) if v is not None}); to = c.shoot(OUT / f"{n}.png", size, o.samples, background=o.background, **view)
            else:
                box, shots = c.bounds(), []
                for k in range(o.frames):
                    f = OUT / f".{n}-{k}.png"; c.shoot(f, size, o.samples, around=360 * k / o.frames, above=view["above"], background=o.background, points=box); shots.append(Image.open(f)); shots[-1].load(); f.unlink()
                to = OUT / f"{n}-turn.webp"; shots[0].save(to, save_all=True, append_images=shots[1:], duration=90, loop=0, quality=88)
        print(f"{to}  ({time.time() - t:.0f}s)")


def sheet(pics, to, background):
    from PIL import Image
    h = min(p.height for p in pics); pics = [p.resize((round(p.width * h / p.height), h)) for p in pics]; gap = h // 30
    per = min(len(pics), 4) if len(pics) != 4 else 2; rows = [pics[i:i + per] for i in range(0, len(pics), per)]
    o = Image.new("RGBA", (max(sum(p.width for p in r) + gap * (len(r) + 1) for r in rows), (h + gap) * len(rows) + gap), background)
    for j, r in enumerate(rows):
        x = gap
        for p in r: o.alpha_composite(p, (x, gap + j * (h + gap))); x += p.width + gap
    o.convert("RGB").save(to); return to


if __name__ == "__main__": main()
