"""A crooked cottage with a smoking chimney"""
from clay.studio import circle, poly, rect

PALETTE = "earth"
AROUND = 24


def make(c):
    c.plinth(1.6, "green")
    c.block(1.5, 1.2, 1.0, "cream")
    gable = poly([(-.72, .95), (.72, .95), (0, 1.72)], .03)
    c.slab(gable, 1.12, "cream")
    # two slabs of roof leaning on each other, with rows of tiles pressed on
    for side in (-1, 1):
        with c.group(at=(side * .44, 0, 1.33), turn=(0, side * 47, 0)):
            c.block(1.28, 1.5, .13, "hot")
            for r in range(3):
                for k in range(5):
                    c.ball(.19, "pink" if (r + k) % 3 else "hot", at=(side * (.42 - .4 * r), -.6 + .3 * k, .13), squash=(1.15, .85, .32))
    c.slab(rect(.42, .7, .2, 0, .33), .12, "dark", at=(-.28, -.62, 0))
    c.ball(.045, "yellow", at=(-.15, -.71, .34))
    c.slab(rect(.4, .4, .08, 0, .55), .1, "yellow", at=(.36, -.61, 0))
    c.rope([(.36, -.68, .37), (.36, -.68, .73)], .025, "brown"); c.rope([(.18, -.68, .55), (.54, -.68, .55)], .025, "brown")
    c.slab(circle(.14, 0, 1.25), .1, "yellow", at=(0, -.58, 0))
    c.block(.28, .28, .62, "sand", at=(.45, .25, 1.35))
    for k, (x, z, r) in enumerate(((.5, 2.12, .11), (.6, 2.36, .15), (.52, 2.66, .2))):
        with c.group(at=(x, .25, z), name=f"smoke{k}"): c.ball(r, "cream")
    for x, y, r in ((-.95, -.55, .2), (-1.12, -.25, .15), (.98, -.5, .24)):
        c.ball(r, "leaf", at=(x, y, r * .8))
    for k in range(3):
        c.ball(.14, "sand", at=(-.28 + .05 * k, -.86 - .24 * k, .01), squash=(1.3, .8, .35))
