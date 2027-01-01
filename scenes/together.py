"""Together: someone is carrying something heavy, a friend comes, and they carry it together (12 seconds)"""
from clay.motion import blink, ease, keys, walk, wave

PALETTE = "garden"
SIZE = (1280, 720)
SECONDS = 12
LOOP = False


def make(c):
    c.mood("morning")
    c.backdrop("blue", w=24, h=10, y=5); c.ground(20, 9, "green")
    for x, r in ((-6, 2), (-1.5, 2.6), (4.5, 2.3)): c.ball(r, "mint", at=(x, 4, -.4), squash=(1.4, .5, .8))
    c.place("tree", at=(-4.4, 1.9, 0), size=1.1, name="tree0"); c.place("tree", at=(4.6, 2, 0), turn=80, size=1.2, name="tree1", fruit="hot")
    c.place("pine", at=(-2.6, 2.6, 0)); c.place("pine", at=(2.7, 2.7, 0), size=.9)
    for k, (x, z) in enumerate(((-2.6, 4.1), (2.2, 4.5))): c.place("cloud", at=(x, 3.3, z), name=f"cloud{k}", size=.8)
    for x, y, col in ((-3.4, -1.7, "pink"), (-1.2, -2, "yellow"), (1.5, -1.9, "pink"), (3.2, -1.6, "pale")): c.place("flower", at=(x, y, 0), size=.6, colour=col)
    c.place("person", name="one", turn=62, top="hot", mood="calm"); c.place("person", name="friend", turn=-62, top="yellow", hair="#5A4238", long_hair=True, mood="happy")
    c.place("stone", name="stone", size=1.1)
    c.camera(look=(0, 0, 1.3), wide=7)


def move(c, t):
    one, friend, stone = c.part("one"), c.part("friend"), c.part("stone")
    # where everyone is: a slow, heavy walk; a rest; then off together
    x = keys(t, [(0, -3.2), (3.6, -.75), (8, -.75), (11.6, .9)]); fx = keys(t, [(4, 4.6), (6.3, .95), (8, .95), (11.6, 2.6)])
    heavy = keys(t, [(0, 1), (3.6, 1), (4.3, .55), (6.3, .55), (7.2, 0)]); held = ease(t, 6.6, 7.4)
    going = keys(t, [(0, 1), (3.1, 1), (3.6, 0), (8, 0), (8.5, 1), (11.2, 1), (11.6, 0)]); coming = keys(t, [(4, 1), (5.9, 1), (6.3, 0), (8, 0), (8.5, 1), (11.2, 1), (11.6, 0)])
    bob = walk(one, t, going * .75, 1.2); fbob = walk(friend, t, coming, .9 if t < 7 else 1.2)
    one.pose(at=(x, 0, bob)); friend.pose(at=(fx, 0, fbob), turn=(0, 0, 0))
    one["body"].pose(turn=(24 * heavy, 0, 0)); one["head"].pose(turn=(-9 * heavy - 6 * held, 0, 0))
    friend["head"].pose(turn=(wave(t, 2, 0, 8) * held, 0, 0))
    lift = .1 * held
    stone.pose(at=(x + .9, -.02, .4 - .2 * heavy + lift + bob))
    # both arms forward, round the stone
    for side in ("arm_left", "arm_right"): one[side].pose(turn=(-58 - 18 * (1 - heavy), 0, 0))
    if t > 6.3:
        for side in ("arm_left", "arm_right"): friend[side].pose(turn=(-76 * ease(t, 6.3, 7.1), 0, 0))
    one["eyes"].pose(size=(1, 1, blink(t, 2.6, .8))); friend["eyes"].pose(size=(1, 1, blink(t, 3.1, .3)))
    for k in range(2): c.part(f"tree{k}")["crown"].pose(turn=(0, wave(t, 4, -2, 2, late=k), 0)); c.part(f"cloud{k}").pose(shift=(.06 * t, 0, 0))
    c.camera(look=keys(t, [(0, (-1.3, 0, 1.25)), (3.6, (-.2, 0, 1.25)), (6, (.1, 0, 1.3)), (8, (.1, 0, 1.3)), (11.8, (1.3, 0, 1.5))]),
             wide=keys(t, [(0, 6.4), (3.8, 5.6), (6.2, 6), (7.4, 4.8), (8.2, 4.8), (12, 7.6)]), above=9)
