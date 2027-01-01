"""A breathing flower: it opens as you breathe in and closes as you breathe out (an 8 second loop)"""
from clay.motion import wave

PALETTE = "garden"
ABOVE = 4
SECONDS = 8


def make(c):
    for ring, (many, r, colour, y) in enumerate(((8, .78, "mint", .16), (8, .52, "green", 0))):
        for k in range(many):
            with c.group(at=(0, y, 1.3), turn=(0, (k + ring / 2) * 360 / many, 0), name=f"petal{ring}{k}"):
                c.ball(.36, colour, at=(0, 0, r), squash=(.82, .4, 1.25))
    with c.group(at=(0, -.16, 1.3), name="heart"):
        c.ball(.4, "pale", squash=(1, .6, 1))
        for x in (-.13, .13): c.rope([(x - .06, -.235, .05), (x, -.25, .015), (x + .06, -.235, .05)], .02, "dark")
        c.rope([(-.07, -.235, -.08), (0, -.25, -.115), (.07, -.235, -.08)], .02, "hot")


def move(c, t):
    for ring in (0, 1):
        for k in range(8): c.part(f"petal{ring}{k}").pose(size=wave(t, 8, .74, 1.08, late=.25 * (1 - ring)) if ring == 0 else wave(t, 8, .84, 1.06), turn=(0, wave(t, 8, -9, 9), 0))
    c.part("heart").pose(size=wave(t, 8, .96, 1.06))
