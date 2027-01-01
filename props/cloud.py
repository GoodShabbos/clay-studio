"""A puffy cloud, 2 wide, its middle at `at`. Options: colour"""


def make(c, colour="cream"):
    for x, z, r in ((0, .1, .48), (-.5, -.06, .34), (.52, -.05, .37), (-.85, -.16, .2), (.9, -.15, .22)): c.ball(r, colour, at=(x, 0, z), squash=(1, .7, .9))
