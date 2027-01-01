"""A round leafy tree, 2.6 high. Options: colour, fruit (a colour). Parts: crown"""


def make(c, colour="leaf", fruit=None):
    c.rope([(0, 0, -.05), (.05, 0, .6), (-.02, 0, 1.3)], .15, "brown", taper=.75)
    with c.group(at=(0, 0, 1.05), name="crown"):
        for x, y, z, r in ((0, 0, .8, .68), (-.48, -.05, .45, .48), (.5, .05, .5, .5), (.05, -.35, .4, .45)):
            c.ball(r, colour, at=(x, y, z))
        if fruit:
            for x, y, z in ((-.5, -.5, .5), (.1, -.78, .55), (.55, -.42, .6), (-.15, -.62, 1.05), (.35, -.55, 1.05)): c.ball(.09, fruit, at=(x, y, z))
