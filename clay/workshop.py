"""Finding pieces, and turning them into pictures and films."""
import hashlib
import importlib.util
import inspect
import os
import pathlib
import subprocess
import sys

HOME = pathlib.Path(__file__).resolve().parent.parent  # the studio's own pieces and props
WORK = pathlib.Path(os.environ.get("CLAY_WORK") or os.getcwd()).resolve()  # the person's own folder
OUT = WORK / "out"
SHELVES = ("pieces", "scenes", "props")
_loaded = {}


def find(name):
    """The person's own pieces come first, then the studio's."""
    return next((f for root in (WORK, HOME) for s in SHELVES if (f := root / s / f"{name}.py").exists()), None)


def names(shelves=SHELVES, roots=None):
    return sorted({p.stem for root in roots or (WORK, HOME) for s in shelves for p in (root / s).glob("*.py") if not p.stem.startswith("_")})


def load(name):
    if name in _loaded: return _loaded[name]
    path = find(name)
    if not path: raise SystemExit(f"There is no piece called {name!r}. There are: {', '.join(names()) or 'none yet'}")
    spec = importlib.util.spec_from_file_location(f"clay_piece_{name}", path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    _loaded[name] = m; return m


def build(name, palette=None, rough=False, options=None):
    from .studio import Studio
    m = load(name); fine = getattr(m, "DETAIL", .022)
    c = Studio(palette or getattr(m, "PALETTE", "garden"), detail=max(.035, fine * 1.5) if rough else fine, dents=getattr(m, "DENTS", 1.0))
    takes = inspect.signature(m.make).parameters
    options = {k: v for k, v in (options or {}).items() if k in takes or any(p.kind is p.VAR_KEYWORD for p in takes.values())}
    c.options = options; c._making.append(name); m.make(c, **options); c.settle(); return c, m


class Film:
    """A piece with its movement. `at(t)` puts it, and the camera, where they are at that moment."""

    def __init__(self, name, palette=None, rough=False, options=None, around=None, above=None):
        self.name = name; self.c, self.m = build(name, palette, rough, options); m = self.m
        self.moves, self.seconds = hasattr(m, "move"), float(getattr(m, "SECONDS", 2)) if hasattr(m, "move") else 0
        self.loop, self.fps, self.flicker = getattr(m, "LOOP", True), getattr(m, "FPS", 12), getattr(m, "FLICKER", 0)
        self.restarts, settled = False, getattr(m, "FRAME", "all") == "end"
        if hasattr(m, "timing"): self.seconds, self.loop, *more = m.timing(**self.c.options); settled = settled or "end" in more
        self.view = dict(around=getattr(m, "AROUND", 0) if around is None else around, above=getattr(m, "ABOVE", 14) if above is None else above)
        self.turned = {k: v for k, v in (("around", around), ("above", above)) if v is not None}
        self.size, self.first = getattr(m, "SIZE", None), self.c._view
        # Light for how it was made, so the light holds still, and frame everywhere it goes, so nothing leaves the picture.
        self.lit = self.c.bounds(); self.box = self.lit if not self.moves else self.reach(self.seconds) if settled else [p for k in range(25) for p in self.reach(self.seconds * k / 25)]

    def reach(self, t): self.at(t); return self.c.bounds()

    def at(self, t):
        self.c.rest(); self.c._view = dict(self.first) if self.first else None
        if self.moves: self.m.move(self.c, t, **({"options": self.c.options} if "options" in inspect.signature(self.m.move).parameters else {}))
        if self.c._view: self.c._view.update(self.turned)

    def shot(self, t, path, size, samples, background=None, extra=0, box=None, k=None):
        """One picture of time t. extra: degrees further round."""
        self.at(t); v = dict(self.view, around=self.view["around"] + extra)
        if k is not None and self.flicker: self.c.freshen(k, self.flicker)
        self.c.aim(size, samples, points=box or self.box, still=True, lit=self.lit, **v)
        return self.c.snap(path, background)

    def joins(self):
        """For a loop: is the end the same as the beginning? Gives the biggest jump, in units."""
        import numpy as np, bpy
        def now(t):
            self.at(t); bpy.context.view_layer.update(); w = {o.name: np.array(o.matrix_world) for o in self.c.scene.objects if o.type == "MESH"}
            return w, self.c._view
        (a, va), (b, vb) = now(0), now(self.seconds)
        jump = max((float(abs(a[k] - b[k]).max()) for k in a), default=0)
        if va: jump = max([jump] + [float(abs(np.array(va[k]) - np.array(vb[k])).max()) for k in va])
        return jump

    def frames(self, fps, size, samples, background=None, say=print):
        """Every frame, as files. A frame is known by everything in it, so only new ones are made: a stopped film carries on
        where it was, holds are free, and after a change only the changed frames are made again."""
        import bpy, numpy as np, time
        store = OUT / ".frames" / self.name; store.mkdir(parents=True, exist_ok=True); c = self.c; clay = hashlib.sha1()
        clay.update((pathlib.Path(__file__).with_name("studio.py").read_bytes()) + bpy.app.version_string.encode())
        for o in c.scene.objects:
            if o.type != "MESH": continue
            v = np.empty(len(o.data.vertices) * 3, "f"); o.data.vertices.foreach_get("co", v); clay.update(v.tobytes()); clay.update(o.data.materials[0].name.encode())
        total = max(1, round(self.seconds * fps)); files = []; made = 0; began = time.time()
        for k in range(total):
            self.at(k / fps)
            if self.flicker: c.freshen(k, self.flicker)
            c.aim(size, samples, points=self.box, still=True, lit=self.lit, **self.view); bpy.context.view_layer.update(); key = clay.copy()
            for o in c.scene.objects:
                key.update((np.array(o.matrix_world).round(5) + 0.0).tobytes())
                if o.type == "MESH": key.update(np.array(o.color).round(5).tobytes())
                if o.type == "LIGHT": key.update(repr((o.data.energy, tuple(o.data.color))).encode())
            key.update(repr((size, samples, background, c._sky, c._mood, c.palette["sky"], round(c.scene.camera.data.angle, 6))).encode())
            f = store / f"{key.hexdigest()[:20]}.png"
            if not f.exists():
                part = store / "part.png"; c.snap(part, background); os.replace(part, f); made += 1
                if made == 2 or made % 24 == 0: say(f"  frame {k + 1} of {total}, about {(time.time() - began) / made * (total - k - 1):.0f}s more at most", flush=True)
            files.append(f)
        say(f"  {total} frames, {made} of them new", flush=True); return files


def ffmpeg():
    import shutil
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception: return shutil.which("ffmpeg") or sys.exit("No film maker found. Run: pip install imageio-ffmpeg")


def save_film(files, to, fps, loop=True, background="#FDF6F0"):
    """webp, gif and webm keep a see-through background; mp4 cannot, so it gets a plain one."""
    from PIL import Image
    to = pathlib.Path(to); kind = to.suffix[1:]
    if kind in ("webp", "gif"):
        pics = [Image.open(f) for f in files]; step = 1000 / fps; each = [round(step * (k + 1)) - round(step * k) for k in range(len(pics))]
        if kind == "gif": pics, each = [_few_colours(p) for p in pics], round(step / 10) * 10
        more = dict(quality=82, method=4) if kind == "webp" else dict(disposal=2)
        if loop: more["loop"] = 0
        elif kind == "webp": more["loop"] = 1
        pics[0].save(to, save_all=True, append_images=pics[1:], duration=each, **more); return to
    if kind not in ("mp4", "webm"): sys.exit(f"Films can be webp, gif, mp4 or webm, not {kind}")
    w, h = Image.open(files[0]).size
    how = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-r", "24", "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-movflags", "+faststart"] if kind == "mp4" else ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", "24", "-b:v", "0"]
    p = subprocess.Popen([ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", *how, str(to)], stdin=subprocess.PIPE)
    for f in files:
        i = Image.open(f).convert("RGBA")
        if kind == "mp4": b = Image.new("RGBA", i.size, background); b.alpha_composite(i); i = b
        p.stdin.write(i.tobytes())
    p.stdin.close()
    if p.wait(): sys.exit("The film could not be put together")
    return to


def _few_colours(p):
    """GIF has 256 colours and no soft edges: keep one colour free to be see-through."""
    from PIL import Image
    p = p.convert("RGBA"); a = p.getchannel("A"); flat = Image.new("RGBA", p.size, "#FDF6F0"); flat.alpha_composite(p)
    q = flat.convert("RGB").quantize(255); q.paste(255, mask=a.point(lambda x: 255 if x < 128 else 0)); q.info["transparency"] = 255; return q


def sheet(pics, to, background="#FDF6F0", per=None, labels=None):
    """Pictures side by side, in rows."""
    from PIL import Image, ImageDraw
    h = min(p.height for p in pics); pics = [p.convert("RGBA").resize((round(p.width * h / p.height), h)) for p in pics]; gap = h // 30
    per = per or (min(len(pics), 4) if len(pics) != 4 else 2); rows = [pics[i:i + per] for i in range(0, len(pics), per)]
    o = Image.new("RGBA", (max(sum(p.width for p in r) + gap * (len(r) + 1) for r in rows), (h + gap) * len(rows) + gap), background); n = 0
    for j, r in enumerate(rows):
        x = gap
        for p in r:
            o.alpha_composite(p, (x, gap + j * (h + gap)))
            if labels: ImageDraw.Draw(o).text((x + 6, gap + j * (h + gap) + 4), labels[n], fill="#5B4A42", stroke_width=2, stroke_fill="#FDF6F0", font_size=max(12, h // 14))
            x += p.width + gap; n += 1
    o.convert("RGB").save(to); return to
