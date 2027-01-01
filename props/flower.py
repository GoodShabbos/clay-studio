"""A flower on a stem, .9 high, facing the viewer. Options: colour, middle. Parts: bloom"""


def make(c, colour="pink", middle="yellow"):
    c.rope([(0, 0, -.05), (.03, 0, .35), (0, 0, .7)], .05, "leaf")
    c.leaf(.35, .2, "leaf", at=(.02, 0, .22), turn=(25, 0, -80)); c.leaf(.3, .18, "leaf", at=(.02, 0, .3), turn=(30, 0, 95))
    with c.group(at=(0, -.03, .74), turn=(-14, 0, 4), name="bloom"):
        for k in range(6):
            with c.group(turn=(0, k * 60, 0)): c.ball(.13, colour, at=(0, 0, .17), squash=(.85, .5, 1.05))
        c.ball(.11, middle, at=(0, -.06, 0), squash=(1, .7, 1))
