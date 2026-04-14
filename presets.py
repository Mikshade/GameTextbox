"""
Presets fuer verschiedene Videospiel-Textbox-Styles.
Alle Farben als RGBA. Alpha=0 ist komplett transparent.
"""

# Klassischer RPG-Style (Dragon Quest / alte Final Fantasy)
CLASSIC_RPG = {
    "name": "classic_rpg",
    "box": {
        "fill": (20, 40, 120, 240),       # tiefblau
        "border_color": (255, 255, 255, 255),
        "border_width": 4,
        "inner_border_color": (120, 180, 255, 255),
        "inner_border_width": 2,
        "inner_border_offset": 10,
        "corner_radius": 8,
        "padding": 40,
        "shadow": {"offset": (6, 6), "color": (0, 0, 0, 140), "blur": 8},
    },
    "text": {
        "color": (255, 255, 255, 255),
        "shadow_color": (0, 0, 0, 180),
        "shadow_offset": (2, 2),
        "font_size": 48,
        "line_spacing": 1.25,
    },
    "cursor": {
        "enabled": True,
        "char": "v",
        "color": (255, 255, 100, 255),
        "blink_rate": 2.0,  # Hz
    },
    "animation": {
        "box_intro_frames": 8,
        "hold_frames": 60,
        "chars_per_second": 35,
        "per_char_shake": False,
    },
}

# Pokemon-Style (weiss mit blauer Border)
POKEMON = {
    "name": "pokemon",
    "box": {
        "fill": (248, 248, 248, 245),
        "border_color": (40, 80, 168, 255),
        "border_width": 6,
        "inner_border_color": (255, 255, 255, 255),
        "inner_border_width": 3,
        "inner_border_offset": 8,
        "corner_radius": 16,
        "padding": 36,
        "shadow": {"offset": (4, 6), "color": (0, 0, 0, 120), "blur": 6},
    },
    "text": {
        "color": (40, 40, 40, 255),
        "shadow_color": (200, 200, 200, 180),
        "shadow_offset": (1, 1),
        "font_size": 46,
        "line_spacing": 1.3,
    },
    "cursor": {
        "enabled": True,
        "char": "v",
        "color": (40, 80, 168, 255),
        "blink_rate": 2.5,
    },
    "animation": {
        "box_intro_frames": 6,
        "hold_frames": 60,
        "chars_per_second": 40,
        "per_char_shake": False,
    },
}

# Visual Novel Style (dunkel, semi-transparent, elegant)
VISUAL_NOVEL = {
    "name": "visual_novel",
    "box": {
        "fill": (10, 10, 20, 200),
        "border_color": (220, 180, 100, 255),  # gold
        "border_width": 2,
        "inner_border_color": None,
        "inner_border_width": 0,
        "corner_radius": 4,
        "padding": 50,
        "shadow": {"offset": (0, 8), "color": (0, 0, 0, 160), "blur": 16},
        "name_tag": {
            "fill": (30, 30, 50, 230),
            "border_color": (220, 180, 100, 255),
            "border_width": 2,
            "corner_radius": 4,
            "padding_x": 24,
            "padding_y": 10,
            "text_color": (220, 180, 100, 255),
            "font_size": 34,
        },
    },
    "text": {
        "color": (240, 240, 240, 255),
        "shadow_color": (0, 0, 0, 180),
        "shadow_offset": (2, 2),
        "font_size": 42,
        "line_spacing": 1.35,
    },
    "cursor": {
        "enabled": True,
        "char": "▼",
        "color": (220, 180, 100, 255),
        "blink_rate": 1.5,
    },
    "animation": {
        "box_intro_frames": 10,
        "hold_frames": 90,
        "chars_per_second": 28,
        "per_char_shake": False,
    },
}

# Undertale Style (schwarz + weisse Border + pixelig)
UNDERTALE = {
    "name": "undertale",
    "box": {
        "fill": (0, 0, 0, 255),
        "border_color": (255, 255, 255, 255),
        "border_width": 6,
        "inner_border_color": None,
        "inner_border_width": 0,
        "corner_radius": 0,  # hard pixel edges
        "padding": 32,
        "shadow": None,
    },
    "text": {
        "color": (255, 255, 255, 255),
        "shadow_color": None,
        "shadow_offset": (0, 0),
        "font_size": 40,
        "line_spacing": 1.4,
    },
    "cursor": {
        "enabled": False,
        "char": "",
        "color": (255, 255, 255, 255),
        "blink_rate": 0,
    },
    "animation": {
        "box_intro_frames": 0,
        "hold_frames": 45,
        "chars_per_second": 30,
        "per_char_shake": True,  # leichtes Wackeln wie in Undertale
    },
}

# Modern AAA-Style (sauberer Gradient, modern)
MODERN_GAME = {
    "name": "modern_game",
    "box": {
        "fill": (15, 25, 40, 220),
        "border_color": (100, 180, 255, 220),
        "border_width": 2,
        "inner_border_color": None,
        "inner_border_width": 0,
        "corner_radius": 12,
        "padding": 44,
        "shadow": {"offset": (0, 12), "color": (0, 0, 0, 180), "blur": 20},
        "accent_line": {
            "color": (100, 180, 255, 255),
            "height": 3,
            "position": "top",  # top / bottom
        },
    },
    "text": {
        "color": (235, 245, 255, 255),
        "shadow_color": (0, 0, 0, 160),
        "shadow_offset": (1, 2),
        "font_size": 44,
        "line_spacing": 1.3,
    },
    "cursor": {
        "enabled": True,
        "char": ">",
        "color": (100, 180, 255, 255),
        "blink_rate": 2.0,
    },
    "animation": {
        "box_intro_frames": 12,
        "hold_frames": 75,
        "chars_per_second": 45,
        "per_char_shake": False,
    },
}

# Final Fantasy Style (blauer Verlauf, weisser doppelter Rand)
FINAL_FANTASY = {
    "name": "final_fantasy",
    "box": {
        "fill": (20, 30, 90, 235),
        "gradient": {
            "start": (40, 70, 180, 235),
            "end": (10, 20, 80, 235),
            "direction": "vertical",
        },
        "border_color": (255, 255, 255, 255),
        "border_width": 3,
        "inner_border_color": (180, 200, 255, 255),
        "inner_border_width": 1,
        "inner_border_offset": 6,
        "corner_radius": 6,
        "padding": 42,
        "shadow": {"offset": (4, 8), "color": (0, 0, 0, 150), "blur": 12},
    },
    "text": {
        "color": (255, 255, 255, 255),
        "shadow_color": (0, 0, 40, 200),
        "shadow_offset": (2, 2),
        "font_size": 46,
        "line_spacing": 1.3,
    },
    "cursor": {
        "enabled": True,
        "char": "▼",
        "color": (255, 255, 120, 255),
        "blink_rate": 2.0,
    },
    "animation": {
        "box_intro_frames": 10,
        "hold_frames": 75,
        "chars_per_second": 38,
        "per_char_shake": False,
    },
}

PRESETS = {
    "classic_rpg": CLASSIC_RPG,
    "pokemon": POKEMON,
    "visual_novel": VISUAL_NOVEL,
    "undertale": UNDERTALE,
    "modern_game": MODERN_GAME,
    "final_fantasy": FINAL_FANTASY,
}


def get_preset(name: str) -> dict:
    if name not in PRESETS:
        raise ValueError(
            f"Unbekannter Preset '{name}'. Verfuegbar: {list(PRESETS.keys())}"
        )
    # Deep copy damit Aenderungen nicht das Original betreffen
    import copy
    return copy.deepcopy(PRESETS[name])


def list_presets() -> list:
    return list(PRESETS.keys())
