"""Gjør ferdige bilder klare for spillet. Krever Pillow. Kjør fra roten av repoet:

    python3 game/build_art.py

- art/renders/hero/ (delene av helten, rig.json og jebenaen) beskjæres til det
  som er tegnet, og målene lagres i game/art/hero_rig.js.
- art/renders/kitchen/<navn>.png krympes ved behov og tas i bruk i stedet for
  den midlertidige formen med samme navn (se tabellen i game/README.md).
"""
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RENDERS, OUT = ROOT / "art/renders", ROOT / "game/art"
MAX_SIDE = 4096
OUT.mkdir(exist_ok=True)


def hero():
    src = RENDERS / "hero"
    if not (src / "rig.json").exists():
        print("Fant ikke", src, "- beholder helten som ligger i game/art")
        return
    rig = json.loads((src / "rig.json").read_text(encoding="utf-8"))
    width, height = rig["canvas"]
    for part in rig["parts"]:
        img = Image.open(src / part["file"]).convert("RGBA")
        x0, y0, x1, y1 = img.getchannel("A").getbbox()
        box = [max(0, x0 - 2), max(0, y0 - 2), min(width, x1 + 2), min(height, y1 + 2)]
        img.crop(box).save(OUT / part["file"])
        part["box"] = box
    for name in ("jebena.png", "jebena_glow.png"):
        Image.open(src / name).convert("RGBA").save(OUT / name)
    rig["jebena"] = json.loads((src / "jebena.json").read_text(encoding="utf-8"))
    (OUT / "hero_rig.js").write_text(
        "// Laget av build_art.py: delene av helten, bakerst til forrest.\n"
        f"window.HERO_RIG = {json.dumps(rig, ensure_ascii=False, indent=1)};\n", encoding="utf-8")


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
