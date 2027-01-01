# Clay lettering

For most requests the ready-made `words` piece is enough:

```
CLAY render  words -o "text=Be kind\nto yourself" -o font=storybook --size 1200x800 --name be_kind
CLAY animate words -o "text=hello" -o how=wave --size 900x400 --name hello
CLAY handmade words -o "text=Welcome" -o stand=1 --size 900x400
```

Options: `text` (`\n` starts a new line), `font`, `colours` (names or #RRGGBB with commas; they take turns), `arch` (degrees it bends up, 30 to 90),
`stand=1` (a base under it), `how`.

| `font` | feels |
|---|---|
| `round` | soft, friendly, for children |
| `chunky` | bold, a poster or a title |
| `storybook` | warm, a little old-fashioned |

A path to any `.ttf` or `.otf` works too; choose fat, rounded ones, since thin strokes crumble. The ready fonts have Latin letters.

`how`: letters that **come in and stay**: `pop`, `drop`, `rise`, `spin`, `press`. Letters that **go on for ever** and loop: `wave`, `wobble`,
`bounce`, `breathe`. Calm words should breathe or wave; only cheerful ones bounce.

## Lettering inside your own piece

```python
def make(c):
    c.text("rest", ["green", "mint"], size=.8, at=(0, 0, .2), arch=40, name="title")
    c.place("flower", at=(1.9, 0, 0))

def move(c, t):
    lettering(c.parts("title"), t, "breathe", every=4)       # from clay.motion
```

`size` is the height of a capital. Also: `thick`, `gap` (between letters), `line` (between lines), `crooked` (0 straight, 1 by hand),
`standing=True` (when they stand on something: letters with tails, like y and g, are lifted so the tail is not buried).
Each letter is a part (`title0`, `title1`, ...) standing on its own feet, so it can be posed alone.

## Good lettering

- Short: one to five words, at most about 12 letters to a line. Break lines by meaning.
- Two to four colours. One colour for everything looks grown-up; a rainbow looks like a nursery.
- Use a wide `--size` for a single line; a square wastes most of the picture.
- **Read the finished picture letter by letter.** Check the spelling, and that holes (a, e, o) have not closed up; if they have, use
  `chunky`, or a smaller `thick`.
