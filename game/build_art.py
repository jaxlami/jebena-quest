"""Gjør ferdige bilder klare for spillet. Krever Pillow. Kjør fra roten av repoet:

    python3 game/build_art.py

- art/renders/hero_final.png deles i kropp og to føtter, så hun kan gå.
- art/renders/kitchen/<navn>.png krympes ved behov og tas i bruk i stedet for
  den midlertidige formen med samme navn (se tabellen i game/README.md).
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
RENDERS, OUT = ROOT / "art/renders", ROOT / "game/art"
MAX_SIDE = 4096
OUT.mkdir(exist_ok=True)


def hero():
    src = RENDERS / "hero_final.png"
    if not src.exists():
        print("Fant ikke", src, "- beholder helten som ligger i game/art")
        return
    img = Image.open(src).convert("RGBA").resize((1024, 1536), Image.LANCZOS)
    # Kjolekanten i 1024 x 1536. Alt under linjen er bein og sko.
    hem = [(0, 1322), (165, 1325), (240, 1347), (330, 1356), (450, 1357), (560, 1346), (680, 1313), (1024, 1310)]
    below = Image.new("L", img.size, 0)
    ImageDraw.Draw(below).polygon(hem + [(1024, 1536), (0, 1536)], fill=255)
    empty = Image.new("RGBA", img.size)
    Image.composite(empty, img, below).save(OUT / "hero_body.png")
    legs = Image.composite(img, empty, below)
    for name, box in (("hero_foot_back", (230, 1300, 410, 1500)), ("hero_foot_front", (430, 1300, 640, 1500))):
        foot = legs.crop(box)
        # Forleng leggen oppover, så det ikke blir et hull under kjolen når foten svinger.
        row = foot.crop((0, 74, foot.width, 75))
        foot.paste(row.resize((foot.width, 74)), (0, 0))
        foot.save(OUT / f"{name}.png")


def kitchen():
    ready = []
    for src in sorted((RENDERS / "kitchen").glob("*.png")):
        img = Image.open(src).convert("RGBA")
        img.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
        img.save(OUT / f"{src.stem}.webp", quality=88, method=4)
        ready.append(src.stem)
    layers = RENDERS / "kitchen/layers.json"
    room = json.loads(layers.read_text(encoding="utf-8")) if layers.exists() else None
    (OUT / "manifest.js").write_text(
        "// Laget av build_art.py: kjøkkenbilder som er ferdige.\n"
        f"window.READY_ART = {json.dumps(ready)};\n"
        f"window.ROOM_ART = {json.dumps(room)};\n", encoding="utf-8")
    print("Kjøkkenbilder i bruk:", ready or "ingen ennå")


hero()
kitchen()
