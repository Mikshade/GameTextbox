"""
Rendert pro Liedzeile von "Final Form" eine classic_rpg Textbox als ProRes-Video.

- Sprecher: Mikshade (auf eigener Zeile drueber, JRPG-Style)
- Schneller Typewriter (60 chars/sec) damit der Text fix da steht
- Jede Box ist mind. 15 Sekunden lang (60 fps -> 900 frames total)
- Dateiname: NN_section_lineNN.mov (sortierbar im Explorer)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from gametextbox import render

# --- Konfig ---------------------------------------------------------------
FPS = 60
TARGET_TOTAL_FRAMES = 15 * FPS          # 900 frames = 15 sec minimum
CHARS_PER_SECOND = 60                   # schneller Text
INTRO_FRAMES = 8                        # box_intro_frames default classic_rpg
SPEAKER_PREFIX = "Mikshade: "           # JRPG-Stil: Name daneben, alles in einer Zeile
BOX_HEIGHT = 160                        # kompakte Box, eine Textzeile + Cursor unten rechts
OUTPUT_DIR = Path("output/final_form_lyrics")

# --- Liedzeilen ----------------------------------------------------------
# (section_slug, line_text)
LINES: list[tuple[str, str]] = [
    # Intro
    ("intro",        "You should have run when you had the chance"),

    # Verse 1
    ("verse1",       "You drew the sword and said the prayer"),
    ("verse1",       "Lit the candle on the stair"),
    ("verse1",       "Read the prophecy out loud"),
    ("verse1",       "Now you're standing in my shroud"),
    ("verse1",       "Showed up with your party gear"),
    ("verse1",       "Sharpened blades and holy fear"),
    ("verse1",       "Hero's journey, classic curve"),
    ("verse1",       "Pity that I never swerve"),

    # Pre-Chorus 1
    ("prechorus1",   "You leveled up to find me"),
    ("prechorus1",   "But you skipped the part that warned"),
    ("prechorus1",   "The boss fight has a phase two"),
    ("prechorus1",   "And I've barely even formed"),

    # Chorus 1
    ("chorus1",      "Welcome to the final form"),
    ("chorus1",      "Bigger than the legends warned"),
    ("chorus1",      "Crown of static, throne of glass"),
    ("chorus1",      "Watch the credits run too fast"),
    ("chorus1",      "Final form"),
    ("chorus1",      "Final form"),
    ("chorus1",      "Pretty little hero"),
    ("chorus1",      "This is where the story falls"),

    # Verse 2
    ("verse2",       "You spent the night in candlelight"),
    ("verse2",       "Praying to a softer god"),
    ("verse2",       "I was carving out the ending"),
    ("verse2",       "While you slept on holy sod"),
    ("verse2",       "Save points were the setups"),
    ("verse2",       "Villages dropped clues like rain"),
    ("verse2",       "The whole sweet little story"),
    ("verse2",       "Was the bait inside my chain"),

    # Pre-Chorus 2
    ("prechorus2",   "You leveled up to find me"),
    ("prechorus2",   "But you skipped the part that warned"),
    ("prechorus2",   "The boss fight has a phase two"),
    ("prechorus2",   "And I've barely even formed"),

    # Chorus 2
    ("chorus2",      "Welcome to the final form"),
    ("chorus2",      "Bigger than the legends warned"),
    ("chorus2",      "Crown of static, throne of glass"),
    ("chorus2",      "Watch the credits run too fast"),
    ("chorus2",      "Final form"),
    ("chorus2",      "Final form"),
    ("chorus2",      "Pretty little hero"),
    ("chorus2",      "This is where the story falls"),

    # Bridge
    ("bridge",       "You wanted a reason"),
    ("bridge",       "I am not a reason"),
    ("bridge",       "You wanted a meaning"),
    ("bridge",       "I'm just the thing that wins"),
    ("bridge",       "Three"),
    ("bridge",       "Two"),
    ("bridge",       "One"),
    ("bridge",       "Begin"),

    # Final Chorus
    ("finalchorus",  "Welcome to the final form"),
    ("finalchorus",  "Bigger than the legends warned"),
    ("finalchorus",  "Crown of static, throne of glass"),
    ("finalchorus",  "Watch the credits run too fast"),
    ("finalchorus",  "Final form"),
    ("finalchorus",  "Final form"),
    ("finalchorus",  "Pretty little hero"),
    ("finalchorus",  "Take a bow before you fall"),
    ("finalchorus",  "Final form"),
    ("finalchorus",  "Final form"),

    # Outro
    ("outro",        "Game over, sweetheart"),
]


def calc_hold_frames(text: str) -> int:
    """Berechnet hold_frames so, dass Gesamtlaenge mindestens 15s ist."""
    full_text = SPEAKER_PREFIX + text
    n_chars = len(full_text)
    typewriter_frames = math.ceil(n_chars * FPS / CHARS_PER_SECOND)
    needed = TARGET_TOTAL_FRAMES - INTRO_FRAMES - typewriter_frames
    return max(60, needed)


def render_one(idx: int, section: str, line_idx_in_section: int, line: str):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    full_text = SPEAKER_PREFIX + line
    hold = calc_hold_frames(line)

    fname = f"{idx:02d}_{section}_l{line_idx_in_section:02d}.mov"
    out_path = OUTPUT_DIR / fname

    print(f"\n=== [{idx:02d}/{len(LINES):02d}] {section} l{line_idx_in_section:02d} ===")
    print(f"  text:   {line!r}")
    print(f"  hold:   {hold} frames  ->  total ~{(INTRO_FRAMES + math.ceil(len(full_text) * FPS / CHARS_PER_SECOND) + hold) / FPS:.2f} sec")
    print(f"  output: {out_path}")

    # Wichtig: speed/hold muessen unter "animation" gemerged werden, sonst landen sie
    # als Top-Level-Keys im Preset und greifen nicht (siehe _apply_overrides).
    render(
        text=full_text,
        preset="classic_rpg",
        output=str(out_path),
        fps=FPS,
        box_height=BOX_HEIGHT,
        animation={
            "chars_per_second": CHARS_PER_SECOND,
            "hold_frames": hold,
        },
        format="prores",
    )


def main():
    # CLI: optional Index zum Test rendern (nur ein einzelnes), z.B. "python render_final_form_lyrics.py 1"
    if len(sys.argv) > 1:
        try:
            target_idx = int(sys.argv[1])
        except ValueError:
            print(f"Ungueltiger Index: {sys.argv[1]}")
            sys.exit(1)
        # Section-internen Index mitberechnen
        section_counts: dict[str, int] = {}
        for global_i, (section, line) in enumerate(LINES, start=1):
            section_counts[section] = section_counts.get(section, 0) + 1
            if global_i == target_idx:
                render_one(global_i, section, section_counts[section], line)
                return
        print(f"Index {target_idx} ausserhalb 1..{len(LINES)}")
        sys.exit(1)

    # Komplett-Render
    section_counts: dict[str, int] = {}
    for global_i, (section, line) in enumerate(LINES, start=1):
        section_counts[section] = section_counts.get(section, 0) + 1
        render_one(global_i, section, section_counts[section], line)

    print(f"\nFertig. {len(LINES)} Boxen in {OUTPUT_DIR.resolve()}")


if __name__ == "__main__":
    main()
