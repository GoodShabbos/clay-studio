# Clay Studio: how to make a piece

This repo turns an idea ("a fox reading a book") into a picture that looks like hand-pressed clay. You write a short Python
file that builds the thing out of simple shapes; Blender's engine lights and photographs it. No image generator is involved,
so every piece can be changed, recoloured, turned round and made again exactly.

## Steps

1. **Picture it first.** Name the 5 to 12 lumps of clay a person would really roll, press and stick together. Leave out small detail.
2. `python -m clay new fox_reading`, then write `make(c)` in `pieces/fox_reading.py`. Read `pieces/bird.py` and `pieces/cottage.py` for the style.
3. `python -m clay draft fox_reading` (about 10 seconds). **Open `out/fox_reading-draft.png` and look at it**: front on the left, turned 50 degrees on the right.
4. Fix what is wrong and draft again. Expect three to five rounds. Use the list under "Look for".
5. `python -m clay render fox_reading` (about half a minute). Look at that one too before showing it to anyone.

Other commands: `turn` (the piece turning round, animated), `sheet a.png b.png` (side by side), `list`. Add `-h` for the options:
`--palette earth`, `--background "#FDF6F0"`, `--size 1600x900`, `--around 30`, `--above 20`.
Pictures have a see-through background unless you ask for one.

## Space

x is right, **y is away from the viewer** (so the front of things is at negative y), z is up, the ground is z = 0.
Keep a piece within about 3 wide and 3 high. Angles are degrees, `turn=(x, y, z)`. At `turn=(0, 0, 90)` something that pointed away points left.

## Shapes (all take `colour`, `at`, `turn`)

| | |
|---|---|
| `c.ball(r, colour, squash=(1, 1, .6))` | heads, bodies, eyes, pebbles, buttons |
| `c.block(w, d, h, colour)` | stands on its base |
| `c.slab(outline, thick, colour)` | cut from rolled clay, standing and facing the viewer; `turn=(-90, 0, 0)` lays it flat |
| `c.turned([(radius, height), ...], colour)` | pots, cups, bottles, mushrooms; go up the outside and down the inside to make it hollow |
| `c.rope([(x, y, z), ...], r, colour, taper=1)` | stems, arms, tails, handles, smiles |
| `c.leaf(length, width, colour, bend=.35)` | leaves, wings, ears, petals, feathers; grows away along y |
| `c.plinth(r=1.4, colour="base")` | the round stand |
| `with c.group(at=, turn=, size=):` | move several parts together |

Outlines for `slab`: `rect(w, h, round)`, `circle(r)`, `oval(w, h)`, `heart(size)`, `star(r)`, `poly(points)`. They are shapely
shapes: join with `a.union(b)`, cut holes with `a - b`, move with `clay.outlines.move(a, x, y)`.

Colours: a name from the piece's palette (`clay/palettes.py`) or any `#RRGGBB`. Optional settings at the top of a piece:
`PALETTE`, `AROUND` and `ABOVE` (camera), `DENTS` (0 smooth, 1 hand-pressed, 2 rough), `DETAIL` (smaller is finer and slower).

## What makes it look like clay

- **Never shiny.** No gloss, no highlights, no glass. Shine reads as plastic.
- **Chubby.** Nothing thinner than about .05. Details are fat little pillows pressed on, not lines.
- **Parts sink into each other.** Overlap neighbours by .03 to .1 so they look pressed together. Nothing floats by accident.
- **A little crooked.** Tilt things 3 to 10 degrees. Perfect symmetry looks made by machine.
- **Few, muted colours.** Three or four to a piece, plus a small warm accent. No pure white, black or neon.
- **One clear shape.** You should be able to tell what it is from its outline alone.

## Look for, in the draft

- A part hidden inside another, or floating: check its `at`, and remember the front is negative y.
- A face pointing the wrong way, or only one eye showing: change `AROUND`.
- Spikes, holes or missing bits: the part is too thin, so make it fatter.
- Muddle: take something away.

## Changing the studio itself

The clay, light and camera live in `clay/studio.py`. After a change there run `python tests/test_shapes.py` and draft two old pieces
to see that they still look right. Keep pieces free of Blender code: if a piece needs a new shape, add it to the studio.
Commit the piece files. `out/` is not committed; copy pictures worth keeping to `examples/`.
