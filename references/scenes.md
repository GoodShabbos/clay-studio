# Full scenes

`CLAY new park --scene` gives you a working start in `scenes/park.py`. Good examples: `scenes/village.py` (a loop) and
`scenes/together.py` (a story).

## Plan it in one sentence

Who is there, what is happening, how does it feel? Then choose: **one thing to look at**, two or three things that support it, and a quiet
background. If everything is interesting, nothing is.

## Building the set

| | |
|---|---|
| `c.mood("dusk")` | day, morning, dusk, night, cosy |
| `c.ground(w, d, colour)` | the land, its top at z = 0; make it wider than the view |
| `c.backdrop(colour, w, h, y)` | a curved clay wall for sky or a room |
| `c.sky(top, bottom)` | or a plain painted fade instead of a backdrop |
| `c.lamp(at, colour, power)` | a light in the scene; put a glowing ball (`"yellow*1.5"`) where it is |
| `c.camera(look, wide, around, above, lens)` | `wide` is how much fits from left to right; `above` 8 to 15 feels like being there |

Hills are big squashed balls half under the ground: `c.ball(2.5, "leaf", at=(0, 5, -.5), squash=(1.3, .5, .8))`.

## Props

`c.place("tree", at=(-2, 1, 0), turn=40, size=1.1, name="oak")` puts in any prop, piece or scene, without its stand, in this scene's
colours. Run `CLAY list` for what there is; the top of each file in `props/` gives its options and parts. Repeats are nearly free, so use many, but
turn and size each one differently.

People: `c.place("person", name="dad", top="blue", hair="brown", cap="dark", long_hair=True, mood="calm")`, moods happy, calm, sad.
`size=.65` makes a child. `turn=90` faces right, `-90` left. To raise an arm sideways, `dad["arm_right"].pose(turn=(0, -120, 0))`
(`arm_left`: `+120`); to reach forward, `turn=(-75, 0, 0)`.
People talking should be turned about 60 degrees, not 90, so that we still see both faces.

If you need something that is not there, make it a prop of its own in `props/` in the person's folder, draft it alone until it is right, then place it.
Do not give a scene the same name as a prop it uses.

## Depth

Put something in front (flowers near y = -2), the action around y = 0, and trees and hills behind (y = 2 to 5). Overlap them. Keep the background
paler or duller than the people. Check the view from above in the draft: things standing in a straight row look like a shelf.

## Stories

Three beats are enough for 10 to 15 seconds: how it is, what changes, how it is now. Write the times as a comment, then put them in
`keys(...)`. Show the storyboard and agree it before making the film. In the storyboard check: can you follow it without words? Is anything
inside anything else? Are feet on the ground? Do hands reach what they hold?
