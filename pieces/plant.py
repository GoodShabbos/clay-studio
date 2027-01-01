"""A little plant in a pot"""
import math

PALETTE = "garden"


def make(c):
    c.plinth()
    c.turned([(0, 0), (.42, 0), (.47, .05), (.6, .68), (.7, .7), (.72, .78), (.7, .9), (.62, .92), (.56, .88), (.54, .78), (0, .76)], "hot")
    c.turned([(0, .7), (.53, .7), (.5, .8), (.2, .85), (0, .86)], "brown")
    c.rope([(0, 0, .8), (.03, 0, 1.2), (-.02, .02, 1.7)], .06, "leaf", taper=.7)
    # leaves go round the stem, the lower ones bigger and flatter
    for i in range(9):
        k = i / 8
        c.leaf(.95 - .4 * k, .46 - .16 * k, ("green", "leaf", "mint")[i % 3], at=(0, 0, 1.05 + .62 * k), turn=(28 + 38 * k, 0, i * 137.5), bend=.75 - .3 * k)
