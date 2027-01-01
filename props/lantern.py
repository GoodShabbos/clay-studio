"""A street lantern that really gives light, 2 high. Options: power"""


def make(c, power=45):
    c.turned([(0, 0), (.2, 0), (.19, .09), (.07, .16), (.06, 1.45), (0, 1.45)], "dark")
    c.ball(.17, "yellow*1.6", at=(0, 0, 1.6), squash=(1, 1, 1.1)); c.turned([(0, 0), (.24, 0), (.22, .07), (.06, .2), (0, .22)], "dark", at=(0, 0, 1.73))
    c.lamp((0, -.3, 1.6), power=power)
