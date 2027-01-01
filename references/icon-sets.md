# Matching icons

Put the whole set in one piece. `SET` lists the members; each gives options to `make`. See `pieces/feelings.py`.

```python
"""Four seasons"""
SET = {"spring": dict(kind="spring"), "summer": dict(kind="summer"), "autumn": dict(kind="autumn"), "winter": dict(kind="winter")}

def make(c, kind="spring"):      # needs a default, so that `draft` works
    c.plinth(1.2)
    c.place("tree", colour=dict(spring="pink", summer="leaf", autumn="hot", winter="cream")[kind])
```

`CLAY draft seasons -o kind=winter` looks at one. `CLAY set seasons --size 512x512` makes them all in `out/seasons/`, with the same camera, light and
scale, and a sheet of them side by side in `out/seasons-set.png`. Add a `move(c, t, options)` and use `--moving` for loops (`--to gif`).

What makes a set feel like one family:
- **the same base** in every one: a shape, a stand, or a way of standing;
- **the same size on the page**, and the same few colours, with one that changes;
- **one idea each**, readable at 64 pixels. Shrink the sheet and look;
- loops of the same length, and equally lively.
