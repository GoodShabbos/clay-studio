"""Colours. A piece asks for a colour by name ("green") or by hex ("#86BFA8").

Clay looks real when colours are slightly muted: no pure white, no pure black, no neon.
"""
PALETTES = {
    "garden": {  # the soft greens and pinks of the first clay pieces
        "green": "#86BFA8", "dark": "#3E7F6C", "mint": "#C4E1D3", "leaf": "#5E9F87",
        "pink": "#F2A2AE", "pale": "#F6CBD1", "hot": "#E9828F",
        "cream": "#FBF3EA", "sand": "#EBCBA8", "brown": "#A9795A", "yellow": "#F2CF83", "blue": "#A9C9DE",
        "base": "#F5C6CC", "sky": "#FFF1EE",
    },
    "earth": {
        "green": "#9BA77C", "dark": "#5B5A45", "mint": "#D5D8BE", "leaf": "#7B8A5C",
        "pink": "#DDA48C", "pale": "#EBCDBB", "hot": "#C8704F",
        "cream": "#F6EEDF", "sand": "#DDBE94", "brown": "#8C5F43", "yellow": "#E0B65F", "blue": "#9DB3B5",
        "base": "#E3C7A8", "sky": "#FFF4E6",
    },
    "sea": {
        "green": "#8CC4BE", "dark": "#35637A", "mint": "#CBE5E3", "leaf": "#5D9F9C",
        "pink": "#F3B49F", "pale": "#F8D9CC", "hot": "#E88A70",
        "cream": "#FAF4EA", "sand": "#EAD3AC", "brown": "#A57F63", "yellow": "#F3D38A", "blue": "#8DB9D8",
        "base": "#C6DFE8", "sky": "#F1F7FF",
    },
}

# The time of day. Each lamp: (where it stands, how big and soft it is, how strong, its colour). soft: light from all around.
# sky None means the palette's own.
MOODS = {
    "day": {"sky": None, "soft": .6, "lamps": [((-6, -4, 6), 3.2, 760, "#FFF8EE"), ((7, -6, 2), 7, 170, "#FFDDE3"), ((2, 7, 5), 5, 240, "#FFEFEA")]},
    "morning": {"sky": "#FFEFE2", "soft": .6, "lamps": [((-8, -3, 3.4), 3, 800, "#FFE3B8"), ((7, -6, 2), 7, 170, "#DCE6FF"), ((2, 7, 5), 5, 260, "#FFE9D2")]},
    "dusk": {"sky": "#CDBBE6", "soft": .55, "lamps": [((-8, -2.5, 2.6), 2.6, 760, "#FFBE8C"), ((7, -6, 3), 7, 150, "#B7A6F0"), ((3, 7, 4), 5, 240, "#FF9E8A")]},
    "night": {"sky": "#6F86C9", "soft": .22, "lamps": [((-5, -4, 7), 3, 230, "#A9C0FF"), ((7, -6, 2), 7, 40, "#8C8FE0"), ((2, 7, 5), 5, 130, "#9DB4FF")]},
    "cosy": {"sky": "#FFD9B0", "soft": .32, "lamps": [((-5, -5, 5), 3.6, 520, "#FFCF94"), ((7, -5, 2), 7, 90, "#FFB7A0"), ((2, 7, 5), 5, 130, "#FFD9B5")]},
}
