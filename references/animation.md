# Movement

Add `move(c, t)` to any piece or scene. `make(c)` builds it once; then, for every frame, everything goes back to how it was made and
`move` is called with the time in seconds. So say where things are *at time t*; never add to where they were.

```python
from clay.motion import wave, blink

SECONDS = 2        # how long
LOOP = True        # False for something that ends
FPS = 12           # 12 poses a second is real stop-motion; 24 is smoother, twice as slow, and looks less like clay
FLICKER = .5       # optional: the clay is pressed afresh in each pose, as in old films (0 to 1)

def make(c):
    with c.group(at=(0, 0, 1.2), name="head"):     # at = the joint it turns about (a neck, a shoulder, a hinge)
        c.ball(.5, "blue", at=(0, 0, .4))          # placed from the joint

def move(c, t):
    c.part("head").pose(turn=(0, wave(t, 2, -6, 6), 0))
```

`pose(shift=(x, y, z), turn=(x, y, z), size=1 or (x, y, z), at=(x, y, z))`: away from how it was made. `turn` is about the part's own
joint; `at` is an exact place instead of a shift. A part inside a placed piece: `c.part("friend")["head"]`. A single shape: keep what
the call gives back in `c.extra = ...` and use `c.part(c.extra)`.
If `move` needs the options given to `make`, write `move(c, t, options)`.

## Helpers, from `clay.motion`

| | |
|---|---|
| `wave(t, every, low, high, late=0)` | there and back, for ever; starts at low |
| `ease(t, start, end, a, b)` | from a to b between two moments, gently; numbers or points |
| `keys(t, [(0, a), (1.5, b), (2, b)])` | through several values; repeat one to hold it |
| `pop(t, start)` | a size that springs up from 0 to 1 |
| `squash(.15)` | a size: shorter and fatter; below 0 taller and thinner |
| `hop(t, every, height)` | gives (height, squash amount) |
| `blink(t, every)` | the z of an eye's size: `eyes.pose(size=(1, 1, blink(t, 3)))` |
| `walk(person, t, amount)` | swings a `person`'s arms and legs, gives its bob; move it along yourself |
| `along(points, k)` | a place on a smooth path, k from 0 to 1 |
| `lettering(parts, t, how)` | see lettering.md |

## What makes it feel alive

- **One main movement**, and one or two tiny ones behind it. Everything moving at once is noise.
- **Small.** A nod is 6 degrees, a breath is 4 percent. Clay is heavy.
- **Squash on landing, stretch in the air.** And let things overlap: the hand arrives after the arm (`late=.1`).
- **Hold still sometimes.** Repeated poses are natural, and holds cost nothing to render.
- Something calm (a breathing guide, a candle) should be slow: 8 to 10 seconds for a whole breath.

**Loops** join only if every `every` divides evenly into `SECONDS`. The studio checks and prints a NOTE if the end and the start differ.

## Camera in films

Without `c.camera`, the camera holds still and fits everything that happens. To move it, or cut, call `c.camera(...)` in `move`:

```python
if t < 4: c.camera(look=(0, 0, 1.2), wide=7)
else:     c.camera(look=(1, 0, 1.6), wide=3)        # a cut to a close-up
```

Move it slowly (`ease` or `keys` over seconds, `wide` changing by a fifth or so).

## How long it takes

Measured on a 4-core computer with no graphics card: an icon at 512x512 takes 3 to 4 seconds a frame, so a 2 second loop is under two minutes. A full
scene takes about 16 seconds a frame at 1280x720 and 11 at 960x540, so a 10 second film is 20 to 35 minutes. Run long ones in the background, and
settle everything in the storyboard and preview first. `--samples 16` is a little cleaner but takes nearly twice as long.
Frames are kept in `out/.frames`. A stopped film carries on where it was, and after a change only frames that look different are made again.

Output: `--to webp,gif,mp4,webm` (several at once). WebP and WebM keep a see-through background with soft edges; GIF has hard edges; MP4 has
none, so it gets a cream one or your `--background`.
