"""Starts the studio from anywhere, and sets it up the first time.

    python run.py setup            once: fetches Blender's engine into a private folder (a few hundred MB)
    python run.py draft bird       the same as `python -m clay draft bird`, for the folder you are in

Your own pieces, scenes and pictures go in the folder you run it from, never in the studio's folder.
"""
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ENV = pathlib.Path(os.environ.get("CLAY_HOME") or pathlib.Path.home() / ".clay-studio") / "venv"
PY = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def ready(python):
    look = "import importlib.util as u, sys; sys.exit(not all(u.find_spec(m) for m in ('bpy', 'shapely', 'PIL', 'fontTools', 'imageio_ffmpeg')))"
    return subprocess.run([str(python), "-c", look], stderr=subprocess.DEVNULL).returncode == 0


def setup():
    uv, need = shutil.which("uv"), str(HERE / "requirements.txt")
    if uv:  # uv can fetch the right Python by itself
        if not PY.exists(): subprocess.check_call([uv, "venv", "--python", "3.13", str(ENV)])
        subprocess.check_call([uv, "pip", "install", "--python", str(PY), "-r", need])
    else:
        if not PY.exists():
            tries = [[sys.executable]] if sys.version_info[:2] == (3, 13) else []
            tries += [["py", "-3.13"]] if os.name == "nt" and shutil.which("py") else [[p] for p in [shutil.which("python3.13")] if p]
            for t in tries:
                if subprocess.run([*t, "-m", "venv", str(ENV)]).returncode == 0: break
            else: sys.exit("The studio needs Python 3.13 exactly. Get it from https://www.python.org/downloads/ or install uv (https://docs.astral.sh/uv/), then run setup again.")
        subprocess.check_call([str(PY), "-m", "pip", "install", "-r", need])
    print("The studio is ready." if ready(PY) else sys.exit("Something is still missing; see the messages above."))


def main():
    if sys.argv[1:2] == ["setup"]: return setup()
    python = sys.executable if ready(sys.executable) else PY if PY.exists() and ready(PY) else None
    if not python: sys.exit(f"The studio is not set up yet. Run once:  python \"{HERE / 'run.py'}\" setup")
    env = dict(os.environ, CLAY_WORK=os.environ.get("CLAY_WORK") or os.getcwd(), PYTHONPATH=os.pathsep.join(filter(None, [str(HERE), os.environ.get("PYTHONPATH")])))
    sys.exit(subprocess.run([str(python), "-m", "clay", *sys.argv[1:]], env=env).returncode)


if __name__ == "__main__": main()
