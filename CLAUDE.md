# Clay Studio

This repo is a skill: it turns an idea into pictures and animations that look like hand-pressed clay. How to make a piece, step by step, is in
SKILL.md, and here `CLAY` means `python -m clay`:

@SKILL.md

## Changing the studio itself

| | |
|---|---|
| `clay/studio.py` | the clay, shapes, set, light and camera (all the Blender code) |
| `clay/motion.py` | numbers that change with time |
| `clay/letters.py` | letters as outlines |
| `clay/workshop.py` | finding pieces, frames, films |
| `clay/handmade.py` | the hand timelapse |
| `clay/__main__.py` | the commands |
| `run.py` | setup, and starting from another folder |

After a change there run `python tests/test_shapes.py` and draft two old pieces to see that they still look right. Keep pieces free of Blender code:
if a piece needs a new shape, add it to the studio, and to SKILL.md.
Commit the piece files. `out/` is not committed; copy pictures worth keeping to `examples/`.
