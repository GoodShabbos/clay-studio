"""A little village at dusk, smoke rising, lanterns lit (a 6 second loop)"""
from clay.motion import wave

PALETTE = "earth"
SIZE = (1280, 720)
SECONDS = 6
DETAIL = .028


def make(c):
    c.mood("dusk")
    c.backdrop("#A99AC4", w=26, h=10, y=6); c.ground(17, 11, "#86AD82")
    for x, y, r in ((-5, 4.6, 2.6), (.5, 5.4, 3), (5.6, 4.6, 2.5)): c.ball(r, "#6F9A78", at=(x, y, -.5), squash=(1.3, .5, .8))
    # the path winds from the front up between the houses
    for k in range(9): c.ball(.3, "sand", at=(.5 * (-1) ** k * .35 + .05 * k, -3.6 + .62 * k, .01), squash=(1.35, .8, .25), turn=(0, 0, 25 * k))
    c.place("cottage", at=(-2.3, .6, 0), turn=18, size=1.05, name="home")
    c.place("cottage", at=(2.5, 1.5, 0), turn=-24, size=.95, name="neighbour")
    c.place("cottage", at=(.1, 3, 0), turn=6, size=.85, name="far")
    for k, (x, y, s) in enumerate(((-4.6, 1.5, 1.05), (4.7, .6, .95), (-1.05, 3.2, .8))): c.place("tree", at=(x, y, 0), turn=70 * k, size=s, name=f"tree{k}", fruit="hot")
    for x, y, s in ((-5.6, 2.9, 1.1), (5.7, 2.6, 1.2), (1.5, 3.6, .8), (-3.7, 2.9, .9)): c.place("pine", at=(x, y, 0), turn=x * 40, size=s)
    c.place("lantern", at=(-.85, -.9, 0), size=.85); c.place("lantern", at=(1.25, -.2, 0), size=.8)
    c.place("fence", at=(-3.5, -1.2, 0), turn=6); c.place("fence", at=(3.6, -.9, 0), turn=-8)
    c.place("person", at=(-.35, -1.9, 0), turn=35, size=.62, name="papa", top="blue", cap="dark")
    c.place("person", at=(.25, -1.95, 0), turn=-25, size=.42, name="child", top="hot", cap="blue")
    for x, y in ((-2.6, -2), (-3.3, -2.3), (2.7, -2), (3.4, -2.3)): c.place("flower", at=(x, y, 0), size=.55, colour="pink")
    for k, (x, z) in enumerate(((-4, 5.1), (3.6, 5.5))): c.place("cloud", at=(x, 4.1, z), size=.85, name=f"cloud{k}", colour="pale")
    c.camera(look=(0, .4, 1.55), wide=10.4, above=13)


def move(c, t):
    for k in range(3): c.part(f"tree{k}")["crown"].pose(turn=(0, wave(t, 3, -2, 2, late=k * .6), 0))
    for k in range(2): c.part(f"cloud{k}").pose(shift=(wave(t, 6, -.2, .2, late=k * 2), 0, 0))
    for home in ("home", "neighbour", "far"):
        for k in range(3):  # each puff climbs to where the next one started, so the loop joins
            p = (t / 3 + k / 3) % 1; c.part(home)[f"smoke{k}"].pose(at=(.5 + .12 * wave(p, 1), .25, 2.02 + .75 * p), size=min(1, 6 * p, 5 * (1 - p)) * (.6 + .7 * p))
    papa, child = c.part("papa"), c.part("child")
    papa["head"].pose(turn=(wave(t, 6, 2, 12), 0, wave(t, 6, 0, 12))); child["head"].pose(turn=(-10, 0, wave(t, 6, -14, 0)))
    child["arm_right"].pose(turn=(0, -115 + wave(t, 1, -14, 14), 0))
    c.camera(look=(0, .4, 1.55), wide=wave(t, 6, 10.4, 10), around=wave(t, 6, -2, 2), above=13)
