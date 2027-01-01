<div align="center">

<img src="examples/banner.webp" width="900" alt="A clay hand pressing the words Clay Studio into place, letter by letter">

### Say what you picture. Get it in clay.

Icons, lettering and whole little worlds, still or moving,<br>built by your AI helper out of soft, thumb-printed clay.

**[See what it makes](#what-it-makes)** · **[Get started](#get-started)** · **[Things to ask for](#things-to-ask-for)** · **[How it works](#how-it-works)** · **[Free to use](#free-to-use)**

</div>

<br>

<div align="center">
<img src="examples/together.webp" width="720" alt="Someone struggles along with a heavy stone. A friend comes, and they carry it together.">
<br><sub><i>“Someone is carrying something heavy. A friend comes, and they carry it together.”</i></sub>
</div>

<br>

Clay Studio is a **skill for Claude Code** and other AI coding helpers. You describe something in ordinary words; your helper models it
from simple clay shapes, lights it, looks at it, puts right what looks wrong, and photographs it. There is no image generator involved, so
you can always say *“the same, but rounder”* and get exactly the same thing, but rounder.

## What it makes

### Icons and small illustrations

<table align="center">
<tr>
<td align="center"><img src="examples/breathe.webp" width="250" alt="A clay flower opening and closing slowly"><br><sub>a breathing guide</sub></td>
<td align="center"><img src="examples/cottage.png" width="250" alt="A crooked clay cottage"><br><sub>a cottage</sub></td>
<td align="center"><img src="examples/plant.png" width="250" alt="A clay plant in a pink pot"><br><sub>a plant</sub></td>
</tr>
</table>

### Matching sets

One camera, one light, one scale, so they belong together. Still or looping.

<table align="center">
<tr>
<td><img src="examples/feelings/calm.webp" width="125" alt="calm"></td>
<td><img src="examples/feelings/happy.webp" width="125" alt="happy"></td>
<td><img src="examples/feelings/sad.webp" width="125" alt="sad"></td>
<td><img src="examples/feelings/worried.webp" width="125" alt="worried"></td>
<td><img src="examples/feelings/angry.webp" width="125" alt="angry"></td>
<td><img src="examples/feelings/loved.webp" width="125" alt="loved"></td>
</tr>
</table>

### Lettering

Three chunky fonts, or your own. Letters can pop, drop, rise, spin, press, wave, wobble, bounce or breathe.

<table align="center">
<tr>
<td rowspan="2"><img src="examples/kind.png" width="430" alt="Be kind to yourself, in clay letters"></td>
<td><img src="examples/hello.webp" width="330" alt="hello, its letters waving"></td>
</tr>
<tr>
<td><img src="examples/gotthis.webp" width="330" alt="you've got this, its letters dropping into place"></td>
</tr>
</table>

### Full scenes

Ground, sky, time of day, lamps that really light things, people who walk and wave, and a moving camera.

<div align="center">
<img src="examples/village.webp" width="720" alt="A clay village at dusk, smoke rising from the chimneys">
</div>

### The making of it

Any piece, word or scene can be shown being **made by hand**: a clay hand brings each part and presses it into place.

<table align="center">
<tr>
<td><img src="examples/bird-handmade.webp" width="290" alt="A clay hand building a bird"></td>
<td><img src="examples/village-handmade.webp" width="500" alt="A clay hand building a village"></td>
</tr>
</table>

## Get started

**1. Add it.** In Claude Code:

```
/plugin install clay-studio --marketplace GoodShabbos/clay-studio
```

Or copy it in as a plain skill:

```bash
git clone https://github.com/GoodShabbos/clay-studio ~/.claude/skills/clay-studio
```

**2. Ask.** Something like *“make me a clay teapot with a heart on it”*. The first time, your helper fetches Blender's engine, a few hundred
megabytes, into a folder of its own (about 1.3 GB once unpacked, shared by all your projects). You don't need Blender, a graphics card or any drawing skill.

<details>
<summary><b>What your computer needs</b></summary>
<br>

Windows, a Mac with an Apple chip, or Linux, with either [uv](https://docs.astral.sh/uv/) (which fetches the right Python by itself) or
**Python 3.13** exactly, the version Blender's engine is built for.

Allow about 1.5 GB of disk space. It all lives in `.clay-studio` in your home folder; delete that folder to remove it.

To set it up yourself, in the studio's folder:

```bash
python run.py setup
```

Then try one. The picture lands in `out/`:

```bash
python run.py render bird
```

</details>

## Things to ask for

> A clay fox reading a book, in the earth colours.

> Six icons for a bedtime routine, all matching, as gentle loops.

> “One day at a time” in clay, with the letters breathing slowly.

> A rainy street at night. Two people share an umbrella. Ten seconds.

> Show that one being made by hand.

Then keep talking to it: *“rounder”*, *“warmer light”*, *“let her wave at the end”*.

| | Still | Moving |
|---|---|---|
| **Icon or illustration** | see-through PNG | looping WebP or GIF |
| **Lettering** | see-through PNG | WebP, GIF or MP4 |
| **Scene** | PNG, any size | MP4 or WebP |

Still pictures take seconds to a minute. An icon loop takes a couple of minutes, and ten seconds of a full scene 20 to 35 minutes on an ordinary
computer. Your helper shows you a storyboard first, so you never wait for the wrong film.

## How it works

1. **Shapes.** Everything is balls, slabs, ropes, pots and leaves, the way you would build it by hand.
2. **Clay.** Each shape is remade out of small even lumps, rubbed smooth, and pushed slightly out of true, with thumb prints, dimples and a fine
   grain on top. The dents belong to the clay, so they stay put when it moves.
3. **Matte.** Shine is switched off completely, because shine is what makes a picture look like plastic.
4. **Light.** One warm lamp and two big soft ones, for morning, day, dusk, night or a cosy room.
5. **Movement.** Twelve poses a second, like real stop-motion.

A whole piece can be this short:

```python
def make(c):
    c.plinth()
    c.turned([(0, 0), (.5, 0), (.6, .8), (.5, .8), (.4, .1), (0, .1)], "hot")     # a cup, as if on a potter's wheel
    c.rope([(.5, 0, .65), (.9, 0, .5), (.5, 0, .2)], .07, "hot")                  # its handle
    c.slab(heart(.4), .1, "cream", at=(0, -.58, .42))                             # a heart pressed on
```

| Folder | What is in it |
|---|---|
| `SKILL.md`, `references/` | what the AI helper reads |
| `pieces/`, `scenes/`, `props/` | the examples above, and things to put in your own scenes |
| `clay/` | the studio: shapes, clay, colours, light, camera, movement |
| `examples/` | finished pictures |

Want to add a prop, a mood or a font? Please do: make it, run `python tests/test_shapes.py`, and open a pull request with a picture.

## Free to use

**The studio, its props and its example pictures are under the [MIT licence](LICENSE)**: use, change, share and sell, for anything. **What you make with it is
yours**, with no credit needed.

Two things it stands on have licences of their own:

- The three fonts in `fonts/` (Fredoka, Lilita One, Caprasimo) are under the open SIL licence. Use them freely, in paid work too; just don't sell
  the font files by themselves.
- Blender's engine, `bpy`, is downloaded separately and is under the GPL. That doesn't touch your pictures. It matters only if you hand out a
  product with `bpy` packed inside it; then the GPL's terms apply to that package.

<div align="center"><br><sub>Made slowly, with thumbs.</sub></div>
