"""A round little bird with a berry"""
from clay.studio import poly

PALETTE = "sea"
AROUND = -12


def make(c):
    c.plinth()
    with c.group(at=(0, 0, .78), turn=(0, -8, 0)):
        c.ball(.72, "blue", squash=(1.12, .95, .95))
        c.ball(.5, "cream", at=(-.24, -.3, -.12), squash=(1, .82, 1))
        with c.group(at=(-.4, 0, .4), name="head"):
            c.ball(.47, "blue", at=(-.1, 0, .28))
            c.ball(.25, "cream", at=(-.28, -.24, .2), squash=(1, .8, 1))
            for y in (-.36, .36):
                c.ball(.06, "dark", at=(-.32, y, .4))
            c.slab(poly([(0, .1), (0, -.1), (-.3, -.02)], .03), .16, "hot", at=(-.5, 0, .26))
        # a tail and two wings, each a pinched leaf
        for z in (-9, 9):
            c.leaf(.85, .36, "dark", at=(.55, 0, .12), turn=(24, 0, -90 + z), bend=.1)
        for side in (-1, 1):
            with c.group(at=(-.22, side * .6, .22), name="wing_near" if side < 0 else "wing_far"):
                c.leaf(.95, .55, "dark", turn=(-8, side * 72, -90), bend=.15)
    for y in (-.2, .2):
        c.rope([(.02, y, .3), (0, y, .06)], .045, "hot")
        for x in (-.16, 0, .16):
            c.rope([(0, y, .05), (-.2, y + x, .04)], .04, "hot")
    c.ball(.15, "hot", at=(-.95, -.45, .14)); c.ball(.13, "hot", at=(-.72, -.66, .12))
