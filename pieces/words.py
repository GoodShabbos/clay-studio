"""Your own words in clay. Options: text, font (round, chunky, storybook), colours (with commas), arch, how, stand, size
how: pop, drop, rise, spin, press (they come in and stay) or wave, wobble, bounce, breathe (they loop)"""
from clay.motion import lettering

PALETTE = "garden"
ABOVE = 8
COMING = ("pop", "drop", "rise", "spin", "press")


def make(c, text="hello", font="round", colours="hot,yellow,green,blue,pink", arch=0, how="wave", stand=0):
    c.text(text, colours.split(","), font=font, arch=arch, standing=bool(stand))
    if stand:  # a long low base of clay under the words
        half = max(abs(p.obj.location.x) for p in c.parts("word")) + .9
        c.block(half * 2, 1.3, .4, "base", at=(0, 0, -.38))["stand"] = 1


def timing(text="hello", how="wave", **_):
    return (round(1.2 + .11 * len(text) + 1.2, 1), False, "end") if how in COMING else (2, True)


def move(c, t, options):
    lettering(c.parts("word"), t, options.get("how", "wave"))
