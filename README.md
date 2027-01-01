# Clay Studio

Clay artwork made with AI. Say what you want ("a fox reading a book"), and your AI helper builds it out of simple clay shapes
and photographs it.

![Five clay pieces](examples/sheet.png)

## Asking for a piece

Open this folder in Claude Code (or another AI coding helper) and just ask:

> Make me a clay teapot with a heart on it, in the earth colours.

The helper reads [CLAUDE.md](CLAUDE.md), writes a short description of the piece in `pieces/`, looks at a quick draft, puts right
what looks wrong, and then makes the finished picture in `out/`. After that you can ask for changes in plain words: "make it
rounder", "turn it a little to the left", "in softer pinks".

## Setting up (once)

You need **Python 3.13** exactly, because Blender's engine is built for that version. You don't need Blender itself.

Windows:

```
py -3.13 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Mac (Apple chip) or Linux:

```
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The download is a few hundred megabytes. Then try one:

```
python -m clay render bird
```

The picture lands in `out/bird.png`. It takes about half a minute and needs no special graphics card.

## How it works

1. **Shapes.** A piece is made of balls, slabs, ropes, pots and leaves, the way you would build it by hand.
2. **Clay.** Each shape is remade out of small even lumps, rubbed smooth, and pushed slightly out of true. Three layers of
   dents go on top: thumb prints, small dimples and a fine grain. The colour is never quite even.
3. **Matte.** Shine is switched off completely, because shine is what makes a picture look like plastic.
4. **Light.** One warm lamp from the upper left, and two big soft ones so the shadows stay gentle.

| Folder | What is in it |
|---|---|
| `pieces/` | one short file for each piece |
| `clay/` | the studio: shapes, clay, colours, light and camera |
| `examples/` | finished pictures |
| `out/` | everything you make (not kept in Git) |

## Using the pictures

Pictures have a see-through background, so they sit on any page or slide. The pictures are yours. The code uses Blender's
`bpy` package, which has the GPL licence, so check that licence before sharing the code itself.
