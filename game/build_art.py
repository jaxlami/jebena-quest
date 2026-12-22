"""Gjør ferdige bilder klare for spillet. Krever Pillow. Kjør fra roten av repoet:

    python3 game/build_art.py

- art/renders/hero/ (delene av helten, jebenaen og brettet) lagres som WebP, og
  målene samles i game/art/hero_rig.js.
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

    def pack(name):
        out = f"{Path(name).stem}.webp"
        Image.open(src / name).convert("RGBA").save(OUT / out, quality=90, method=4)
        return out
    for old in OUT.glob("hero_*.png"):
        old.unlink()
    for part in rig["parts"] + rig["marks"]:
        part["file"] = pack(part["file"])
    for name in ("jebena", "jebena_glow", "tray", "coffee"):
        pack(f"{name}.png")
    for name in ("jebena", "tray"):
        rig[name] = json.loads((src / f"{name}.json").read_text(encoding="utf-8"))
    (OUT / "hero_rig.js").write_text(
        "// Laget av build_art.py: delene av helten, bakerst til forrest.\n"
        f"window.HERO_RIG = {json.dumps(rig, ensure_ascii=False)};\n", encoding="utf-8")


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
