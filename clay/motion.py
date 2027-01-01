"""Numbers that change with time, for move(c, t). t is in seconds. Everything depends on t alone, so any frame can be made on
its own and a loop joins up exactly when every `every` divides evenly into SECONDS."""
import math


def _mix(a, b, k):
    return tuple(_mix(x, y, k) for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * k


def _soft(k): return k * k * (3 - 2 * k)


def wave(t, every=1, low=-1, high=1, late=0):
    """Smoothly from low to high and back, once in `every` seconds, starting low. late: start this many seconds later."""
    return low + (high - low) * (.5 - .5 * math.cos(2 * math.pi * (t - late) / every))


def ease(t, start, end, a=0, b=1):
    """a until `start`, b from `end` on, gently in between. a and b can be numbers or points."""
    return _mix(a, b, _soft(min(1, max(0, (t - start) / max(end - start, 1e-6)))))


def keys(t, points):
    """Through several values in turn: keys(t, [(0, a), (1.5, b), (2, b), (3, c)]). Repeat a value to hold it."""
    if t <= points[0][0]: return points[0][1]
    for (t0, a), (t1, b) in zip(points, points[1:]):
        if t < t1: return ease(t, t0, t1, a, b)
    return points[-1][1]


def pop(t, start, length=.6):
    """0 before `start`, then springs up past 1 and settles at 1. Use it as a size to make something appear."""
    k = (t - start) / length
    return 0 if k <= 0 else 1 if k >= 1 else 1 + 2.70158 * (k - 1) ** 3 + 1.70158 * (k - 1) ** 2


def squash(amount):
    """A size that gets shorter and fatter (amount above 0) or taller and thinner (below 0) but keeps the same clay."""
    z = 1 - amount; w = 1 / math.sqrt(z)
    return (w, w, z)


def hop(t, every=1, height=.4, late=0):
    """(height off the ground, squash amount) of something hopping: lift, squash on landing."""
    k = ((t - late) / every) % 1
    return (height * math.sin(math.pi * (k - .2) / .8), -.08 * math.sin(math.pi * (k - .2) / .8)) if k > .2 else (0, .18 * math.sin(math.pi * k / .2))


def blink(t, every=3, late=0, length=.25):
    """1 with eyes open, nearly 0 for a moment once in `every` seconds. Use it as the z of an eye's size."""
    k = (t - late) % every
    return max(.12, abs(2 * k / length - 1)) if k < length else 1


def along(points, k):
    """The point a share k (0 to 1) of the way along a smooth path through points."""
    k = min(1, max(0, k)) * (len(points) - 1); i = min(int(k), len(points) - 2); t = k - i
    a, b, c, d = points[max(0, i - 1)], points[i], points[i + 1], points[min(len(points) - 1, i + 2)]
    return tuple(.5 * (2*q + (r - p) * t + (2*p - 5*q + 4*r - s) * t*t + (3*q - p - 3*r + s) * t**3) for p, q, r, s in zip(a, b, c, d))


def walk(who, t, amount=1, step=.8):
    """Swing the arms and legs of a `person` and bob it. amount: 0 standing, 1 walking; ease it in and out. Move it along yourself."""
    s = math.sin(2 * math.pi * t / step)
    for part, k in (("leg_left", 26), ("leg_right", -26), ("arm_left", -20), ("arm_right", 20)): who[part].pose(turn=(k * s * amount, 0, 0))
    return .05 * amount * abs(s)


def lettering(parts, t, how="pop", start=.2, each=.11, every=2):
    """Move the letters of a text. Coming in, one after another: pop, drop, rise, spin, press. Going on for ever, joining up
    when `every` divides into SECONDS: wave, wobble, bounce, breathe."""
    n = len(parts)
    for i, p in enumerate(parts):
        b = start + i * each; late = every * i / max(n, 6)
        if how == "pop": p.pose(size=pop(t, b, .55))
        elif how == "drop":
            k = min(1, max(0, (t - b) / .35)); s = .3 * math.exp(-5 * (t - b - .35)) * math.cos(14 * (t - b - .35)) if k == 1 else -.12
            p.pose(shift=(0, 0, 4 * (1 - k * k)), size=squash(s) if k else .001)
        elif how == "rise": k = pop(t, b, .6); p.pose(shift=(0, 0, -.5 * (1 - k)), turn=(70 * (1 - k), 0, 0), size=min(1, 4 * k))
        elif how == "spin": k = pop(t, b, .7); p.pose(turn=(0, 0, 200 * (1 - k)), size=k)
        elif how == "press": k = min(1, max(0, (t - b) / .3)); p.pose(shift=(0, -2.2 * (1 - k) ** 2, 0), size=(1, 1 - .35 * math.sin(math.pi * min(1, max(0, (t - b - .3) / .3))), 1) if k else .001)
        elif how == "wave": p.pose(shift=(0, 0, wave(t, every, 0, .28, late)), turn=(0, wave(t, every, -4, 4, late), 0))
        elif how == "wobble": p.pose(turn=(0, wave(t, every / 2, -7, 7, late), wave(t, every, -10, 10, late)))
        elif how == "bounce": z, s = hop(t, every / 2, .3, late); p.pose(shift=(0, 0, z), size=squash(s))
        elif how == "breathe": p.pose(size=wave(t, every, .95, 1.07, late / 3))
        else: raise ValueError(f"no lettering is called {how!r}; use pop, drop, rise, spin, press, wave, wobble, bounce or breathe")
