"""
Beispiele fuer GameTextbox. Einfach starten mit:  python example.py
"""
from gametextbox import render

# 1. Klassischer RPG-Style
render(
    text="Hallo Welt!\nDas ist deine neue Textbox-Software.",
    preset="classic_rpg",
    output="output/01_classic_rpg.mov",
    speed=35,
)

# 2. Pokemon-Style
render(
    text="Ein wildes PIKACHU erscheint!",
    preset="pokemon",
    output="output/02_pokemon.mov",
    speed=40,
)

# 3. Visual Novel mit Sprecher-Namen
render(
    text="Hm... Willkommen zurueck. Ich habe auf dich gewartet.",
    preset="visual_novel",
    output="output/03_vn.mov",
    speaker_name="Mikshade",
    speed=25,
)

# 4. Undertale
render(
    text="* You feel like you're going to have a bad time.",
    preset="undertale",
    output="output/04_undertale.mov",
    speed=28,
)

# 5. Modern AAA Style
render(
    text="QUEST UPDATED: Defeat the ancient dragon.",
    preset="modern_game",
    output="output/05_modern.mov",
    speed=50,
)

# 6. Final Fantasy
render(
    text="The warrior of light has arrived.\nThe fate of the world rests in your hands.",
    preset="final_fantasy",
    output="output/06_ff.mov",
    speed=38,
)

print("\nAlle Beispiele gerendert in ./output/")
