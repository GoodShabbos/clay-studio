"""A piece of garden fence, 1.8 wide, .7 high. Options: colour"""
from clay.studio import poly


def make(c, colour="cream"):
    for z in (.22, .46): c.rope([(-.9, .05, z), (0, .05, z + .02), (.9, .05, z)], .05, colour)
    for k in range(5): c.slab(poly([(-.09, 0), (.09, 0), (.09, .58), (0, .7), (-.09, .58)], .03), .1, colour, at=(-.72 + .36 * k, 0, 0), turn=(0, (-3, 2, 4, -2, 3)[k], 0))
