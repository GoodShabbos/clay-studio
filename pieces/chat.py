"""Two speech bubbles: one typing, one sending love"""
from clay.studio import heart, poly, rect

PALETTE = "garden"


def bubble(w, h, side):
    """A speech bubble whose tail is on the left (-1) or the right (1)."""
    x = side * (w / 2 - .4)
    body = rect(w, h, .38, 0, h / 2).union(poly([(x - .2, .16), (x + .22, .16), (x + side * .2, -.26)], .04))
    return body.buffer(-.05).buffer(.1).buffer(-.05)


def make(c):
    c.plinth()
    with c.group(at=(-.35, .25, 1.45), turn=(-4, -3, -10)):
        c.slab(bubble(1.75, 1, -1), .36, "green")
        for x in (-.4, 0, .4):
            c.ball(.115, "cream", at=(x, -.2, .5))
    with c.group(at=(.45, -.2, .3), turn=(-4, 3, 10)):
        c.slab(bubble(1.4, .85, 1), .36, "cream")
        c.slab(heart(.52, 0, .43), .16, "hot", at=(0, -.2, 0))
