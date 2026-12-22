"""Gjør ferdige bilder klare for spillet. Krever Pillow. Kjør fra roten av repoet:

    python3 game/build_art.py

- art/renders/hero/ (delene av helten, jebenaen og brettet) lagres som WebP, og
  målene samles i game/art/hero_rig.js.
- art/renders/<rom>/ med layers.json og bilder (PNG eller WebP) lagres som WebP i
  game/art. Navnene må begynne med navnet på rommet.
"""
import json
import shutil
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


def rooms():
    ready, layers = [], {}
    for folder in sorted(d for d in RENDERS.iterdir() if (d / "layers.json").exists()):
        for src in sorted([*folder.glob("*.png"), *folder.glob("*.webp")]):
            out = OUT / f"{src.stem}.webp"
            img = Image.open(src)
            if src.suffix == ".webp" and max(img.size) <= MAX_SIDE:
                shutil.copyfile(src, out)
            else:
                img = img.convert("RGBA")
                img.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
                img.save(out, quality=88, method=4)
            ready.append(src.stem)
        layers[folder.name] = json.loads((folder / "layers.json").read_text(encoding="utf-8"))
        print(folder.name, "er klar")
    (OUT / "manifest.js").write_text(
        "// Laget av build_art.py: bilder som er ferdige, og lagene i hvert rom.\n"
        f"window.READY_ART = {json.dumps(ready)};\n"
        f"window.ROOM_ART = {json.dumps(layers, ensure_ascii=False)};\n", encoding="utf-8")


hero()
rooms()
