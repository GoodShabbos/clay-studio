"""A set of six feelings, each a round clay face that moves a little. Make them with: set feelings"""
from clay.motion import blink, hop, wave, squash
from clay.studio import heart

PALETTE = "garden"
ABOVE = 6
SECONDS = 3
SET = {"calm": dict(feeling="calm"), "happy": dict(feeling="happy"), "sad": dict(feeling="sad"),
       "worried": dict(feeling="worried"), "angry": dict(feeling="angry"), "loved": dict(feeling="loved")}
COLOURS = dict(calm="green", happy="yellow", sad="blue", worried="#C9B8DC", angry="hot", loved="pale")
INK = "#4A3B36"


def make(c, feeling="calm"):
    F = -.72  # the front of the face
    with c.group(name="face"):
        c.ball(.9, COLOURS[feeling], at=(0, 0, .8), squash=(1.05, .8, .95))
        for s in (-1, 1): c.ball(.13, "pink" if feeling != "loved" else "hot", at=(s * .56, F + .18, .64), squash=(1.1, .5, .75))
        if feeling == "calm":
            for s in (-1, 1): c.rope([(s * .3 - .13, F + .06, .93), (s * .3, F - .01, .85), (s * .3 + .13, F + .06, .93)], .035, INK)
        else:
            with c.group(at=(0, F + .03, .92), name="eyes"):
                for s in (-1, 1): c.ball(.085, INK, at=(s * .3, 0, 0), squash=(1, .6, 1.2))
        bend = dict(calm=-.06, happy=-.17, sad=.11, worried=0, angry=.07, loved=-.11)[feeling]
        if feeling == "worried": c.rope([(-.18, F + .02, .56), (-.09, F, .61), (0, F, .55), (.09, F, .61), (.18, F + .02, .56)], .035, INK)
        else: c.rope([(-.19, F + .03, .6), (0, F, .6 + bend), (.19, F + .03, .6)], .037, INK)
        tilt = dict(sad=-20, worried=-16, angry=24).get(feeling)
        if tilt:
            for s in (-1, 1): c.rope([(-.13, 0, 0), (.13, 0, 0)], .04, INK, at=(s * .32, F + .09, 1.17), turn=(0, s * -tilt, 0))
    if feeling == "sad":
        with c.group(at=(.34, F - .03, .74), name="tear"): c.turned([(0, -.1), (.07, -.07), (.085, 0), (.05, .09), (.015, .17), (0, .18)], "#7FB2D6")
    if feeling == "loved":
        with c.group(at=(.72, -.5, 1.42), turn=(0, 14, 0), name="heart"): c.slab(heart(.5), .2, "hot")


def move(c, t, options):
    f = options.get("feeling", "calm"); face = c.part("face")
    if f != "calm": c.part("eyes").pose(size=(1, 1, blink(t, 3, .9)))
    if f == "calm": face.pose(size=squash(wave(t, 3, .02, -.03)))
    if f == "happy": z, s = hop(t, 1, .16); face.pose(shift=(0, 0, z), size=squash(s * .6), turn=(0, wave(t, 3, -4, 4), 0))
    if f == "sad":
        face.pose(size=squash(wave(t, 3, .01, .05)), turn=(wave(t, 3, 2, 6), 0, 0)); k = (t / 3 + .25) % 1
        c.part("tear").pose(shift=(.02 * k, -.03, -.5 * k * k), size=min(1, 5 * k, 6 * (1 - k)))
    if f == "worried": face.pose(shift=(wave(t, .5, -.018, .018), 0, 0), turn=(0, 0, wave(t, 3, -8, 8)))
    if f == "angry": face.pose(shift=(wave(t, .375, -.02, .02), 0, 0), size=squash(wave(t, 1.5, 0, .06)))
    if f == "loved": face.pose(turn=(0, wave(t, 3, -4, 5), 0)); c.part("heart").pose(size=wave(t, 1, .9, 1.15))
