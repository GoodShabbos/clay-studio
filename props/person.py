"""A small round person, 1.9 high, facing the viewer. Options: top, legs, skin, hair, cap, long_hair, mood
Parts: body, head, eyes, arm_left, arm_right, leg_left, leg_right (left and right as the viewer sees them)"""


def make(c, top="green", legs="dark", skin="sand", hair="brown", cap=None, long_hair=False, mood="happy"):
    for side, name in ((-1, "left"), (1, "right")):
        with c.group(at=(side * .15, 0, .48), name=f"leg_{name}"):
            c.rope([(0, 0, .02), (0, 0, -.2), (0, 0, -.38)], .115, legs)
            c.ball(.13, "brown", at=(0, -.06, -.39), squash=(.95, 1.35, .7))
    with c.group(at=(0, 0, .45), name="body"):
        c.turned([(0, -.06), (.27, -.05), (.36, .08), (.33, .35), (.23, .62), (.1, .7), (0, .7)], top)
        for side, name in ((-1, "left"), (1, "right")):
            with c.group(at=(side * .24, 0, .53), name=f"arm_{name}"):
                c.rope([(0, 0, 0), (side * .11, -.02, -.2), (side * .13, -.05, -.42)], .09, top)
                c.ball(.1, skin, at=(side * .13, -.06, -.47))
        with c.group(at=(0, 0, .66), name="head"):
            c.ball(.4, skin, at=(0, 0, .36), squash=(1, .95, .97))
            c.ball(.425, hair, at=(0, .07, .44), squash=(1, .93, .9))
            if long_hair:
                for side in (-1, 1): c.ball(.19, hair, at=(side * .34, .08, .22), squash=(.75, 1, 1.6))
                c.ball(.36, hair, at=(0, .16, .2), squash=(1, .7, 1))
            c.ball(.34, skin, at=(0, -.13, .31), squash=(1.03, .83, .88))
            if cap: c.ball(.3, cap, at=(0, .12, .77), squash=(1, 1, .3), turn=(-14, 0, 0))
            with c.group(at=(0, -.4, .35), name="eyes"):
                for side in (-1, 1): c.ball(.045, "#4A3B36", at=(side * .13, 0, 0), squash=(1, .7, 1.15))
            for side in (-1, 1): c.ball(.06, "pink", at=(side * .22, -.34, .24), squash=(1.1, .5, .75))
            c.ball(.045, skin, at=(0, -.405, .27), squash=(1.1, .8, .9))
            z = {"happy": -.035, "sad": .035, "calm": -.012}[mood]
            c.rope([(-.075, -.35, .17), (0, -.362, .17 + z), (.075, -.35, .17)], .019, "brown")
