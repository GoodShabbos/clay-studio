---
name: clay-studio
description: Makes pictures and animations that look like hand-pressed clay (claymation, plasticine, stop-motion, 3D clay style), by building them from simple shapes and photographing them with Blender's engine. Covers icons and small illustrations, matching icon sets, clay lettering and typography, full scenes with characters, and timelapses where a clay hand presses each piece into place; each still (PNG) or animated (WebP, GIF, MP4). Use it whenever someone asks for anything clay, claymation, plasticine or stop-motion, for a soft 3D or handmade-looking icon, illustration, logo word, sticker, loop or short film, or wants to change a piece made with it, even if they do not name the skill.
---

# Clay Studio

You turn an idea into clay by writing a short Python file that builds it out of simple shapes. Blender's engine lights and
photographs it. No image generator is involved, so every piece can be changed, recoloured, moved and made again exactly.

## Starting

`CLAY` below means `python <this skill's folder>/run.py`. Run it from the person's own folder: pieces are saved in `pieces/` and
`scenes/` there, and pictures in `out/`. (Working inside the studio's own repository, `python -m clay` does the same.)

If it says it is not set up, run `CLAY setup` once. It downloads a few hundred megabytes and takes about 1.3 GB of disk, so tell the person first. Then `CLAY list`
shows what already exists; reuse it.

## Which kind?

| They want | Start with | Then read | Finished with |
|---|---|---|---|
| an icon or small illustration | `CLAY new fox` | this page | `CLAY render fox` |
| the same, moving | `CLAY new fox --moving` | `references/animation.md` | `CLAY animate fox` |
| a matching set of icons | a piece with a `SET` | `references/icon-sets.md` | `CLAY set feelings` (`--moving`) |
| words or letters | the ready-made `words` piece | `references/lettering.md` | `CLAY render words -o "text=Be kind"` |
| a full scene, still | `CLAY new park --scene` | `references/scenes.md` | `CLAY render park` |
| a full scene, moving | the same | `references/scenes.md` and `references/animation.md` | `CLAY animate park` |
| to watch it being made by hand | any piece, scene or words | `references/handmade.md` | `CLAY handmade fox` |

## Steps

1. **Picture it first.** Name the 5 to 12 lumps of clay a person would really roll, press and stick together. Leave out small detail.
2. Write `make(c)`. Look at `pieces/bird.py`, `pieces/feelings.py` or `scenes/village.py` in this skill's folder for the style.
3. `CLAY draft fox` (a few seconds). **Open `out/fox-draft.png` and look at it**: front on the left, turned 50 degrees on the right
   (for a scene: the real view, and one from high up). You cannot tell from the code whether it works; the picture is the only test.
4. Fix what is wrong and draft again. Expect three to five rounds. Use the list under "Look for".
5. If it moves: `CLAY storyboard fox` (moments side by side; look at it), then `CLAY preview fox` for the person to watch.
6. Make the finished one and look at that too before showing it. Films take a while (see `references/animation.md`): say roughly
   how long, run them in the background, and get a yes to the storyboard first.

Useful options: `--palette earth`, `--background "#FDF6F0"` (otherwise see-through), `--size 1600x900`, `--around 30`, `--above 20`,
`-o name=value` (passed to `make`), `--name other_file_name`. `CLAY turn fox` shows a piece turning round; `CLAY sheet a.png b.png` puts
pictures side by side.

## Space

x is right, **y is away from the viewer** (so the front of things is at negative y), z is up, the ground is z = 0.
Keep a piece within about 3 wide and 3 high. Angles are degrees, `turn=(x, y, z)`. At `turn=(0, 0, 90)` something that faced the
viewer faces right, and something that pointed away points left.

## Shapes (all take `colour`, `at`, `turn`)

| | |
|---|---|
| `c.ball(r, colour, squash=(1, 1, .6))` | heads, bodies, eyes, pebbles, buttons |
| `c.block(w, d, h, colour)` | stands on its base |
| `c.slab(outline, thick, colour)` | cut from rolled clay, standing and facing the viewer; `turn=(-90, 0, 0)` lays it flat |
| `c.turned([(radius, height), ...], colour)` | pots, cups, bottles, mushrooms; go up the outside and down the inside to make it hollow |
| `c.rope([(x, y, z), ...], r, colour, taper=1)` | stems, arms, tails, handles, smiles |
| `c.leaf(length, width, colour, bend=.35)` | leaves, wings, ears, petals, feathers; grows away along y |
| `c.text("hello", colours, size=1, font="round")` | chunky letters, see `references/lettering.md` |
| `c.plinth(r=1.4, colour="base")` | the round stand |
| `with c.group(at=, turn=, size=, name=):` | move several parts together; a name lets you pose it later |
| `c.place("tree", at=, turn=, size=)` | put in another piece or prop, without its stand |

Outlines for `slab`: `rect(w, h, round)`, `circle(r)`, `oval(w, h)`, `heart(size)`, `star(r)`, `poly(points)`, imported from
`clay.studio`. They are shapely shapes: join with `a.union(b)`, cut holes with `a - b`, move with `clay.outlines.move(a, x, y)`.

Colours: a name from the piece's palette (`garden`, `earth`, `sea`: green, dark, mint, leaf, pink, pale, hot, cream, sand, brown,
yellow, blue, base) or any `#RRGGBB`. Add `*1.5` to make it glow from inside: `"yellow*1.5"`.
Optional settings at the top of a piece: `PALETTE`, `AROUND` and `ABOVE` (camera), `SIZE = (1280, 720)`, `DENTS` (0 smooth,
1 hand-pressed, 2 rough), `DETAIL` (smaller is finer and slower).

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

## Showing it

Show the picture, say in a line what it is, and offer one or two changes in plain words ("rounder", "warmer", "a little wave").
Pieces about feelings or hard times are often for real people going through them: keep faces kind, and never make the
struggling character the joke.
