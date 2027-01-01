"""A little sailing boat on a round of sea"""
from clay.studio import heart, oval, poly

PALETTE = "sea"
AROUND = 14


def make(c):
    c.plinth(1.5, "blue")
    # waves: fat ropes laid on the water
    for y, x, w in ((-.95, -.1, .8), (-.7, .55, .5), (.8, .1, .9)):
        c.rope([(x - w, y, .02), (x - w / 2, y - .05, .12), (x, y, .03), (x + w / 2, y - .05, .12), (x + w, y, .02)], .08, "cream")
    with c.group(at=(0, 0, .02), turn=(0, 5, -6)):
        # a hull made from three flat ovals, each wider than the one below
        for z, w, col in ((.14, 1.35, "hot"), (.34, 1.75, "hot"), (.54, 2.0, "cream")):
            c.slab(oval(w, w * .46), .24, col, at=(0, 0, z), turn=(-90, 0, 0))
        c.slab(oval(1.6, .6), .1, "sand", at=(0, 0, .65), turn=(-90, 0, 0))
        c.rope([(.05, 0, .55), (.06, 0, 2.3)], .06, "brown", taper=.8)
        c.slab(poly([(.16, .95), (.95, .95), (.16, 2.15)], .05), .12, "cream", turn=(0, 0, 8))
        c.slab(poly([(-.06, .95), (-.7, .95), (-.06, 1.85)], .05), .12, "pale", turn=(0, 0, -8))
        c.slab(heart(.3, .42, 1.27), .08, "hot", at=(0, -.03, 0), turn=(0, 0, 8))
        c.slab(poly([(.08, 2.1), (.08, 2.34), (-.32, 2.22)], .02), .08, "yellow")
