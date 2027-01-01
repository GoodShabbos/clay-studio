"""A clay hand, its fingertips at 0 and its arm going up. About 1 wide. Options: skin, sleeve. Parts: fingers, thumb"""


def make(c, skin="sand", sleeve="hot"):
    c.ball(.42, skin, at=(0, .05, 1.12), squash=(1.05, .56, 1.1)); c.ball(.3, skin, at=(.02, .05, 1.5), squash=(1, .72, 1.1))
    c.rope([(.02, .06, 1.5), (.03, .1, 2), (.03, .1, 2.3)], .24, skin)
    with c.group(at=(0, .05, .84), name="fingers"):
        for x, r, long in ((-.3, .105, .66), (-.1, .115, .8), (.11, .115, .78), (.3, .1, .62)):
            c.rope([(x, 0, .12), (x * .92, -.03, -.3), (x * .72, -.16, -long)], r, skin, taper=.9)
    with c.group(at=(-.36, -.04, 1.16), name="thumb"): c.rope([(.08, 0, .1), (-.14, -.13, -.16), (-.06, -.28, -.5)], .125, skin, taper=.88)
    c.turned([(0, 2), (.33, 2), (.38, 2.08), (.36, 2.3), (.4, 5), (.42, 9), (0, 9)], sleeve); c.turned([(0, 1.96), (.36, 1.96), (.42, 2.06), (.36, 2.2), (0, 2.2)], "cream")
