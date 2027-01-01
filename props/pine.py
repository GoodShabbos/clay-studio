"""A pine tree, 2.5 high. Options: colour, tip. Parts: crown"""


def make(c, colour="dark", tip="leaf"):
    c.rope([(0, 0, -.05), (0, 0, .7)], .14, "brown")
    with c.group(at=(.02, 0, .4), turn=(0, 3, 0), name="crown"):
        for z, r, col in ((0, .74, colour), (.55, .6, colour), (1.1, .43, tip)):
            c.turned([(0, 0), (r * .85, -.03), (r, .06), (r * .93, .16), (r * .4, .68), (.08, .95), (0, .97)], col, at=(0, 0, z))
