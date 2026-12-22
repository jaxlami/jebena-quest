"""Lager rommene (godot/rooms/*.tscn) fra lagene i art/renders/<rom>/layers.json.

    python3 godot/tools/build_rooms.py hallway      ett rom
    python3 godot/tools/build_rooms.py              alle

NB: Skriver over scenen. Har du flyttet på ting i Godot, så ikke kjør dette for det rommet.
Bildene hentes fra game/art, som lages av game/build_art.py.
"""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "godot/rooms"
ART = ROOT / "godot/art"

# Rekkefølgen lagene males i, bakerst til forrest. Helten har 10 til 60.
FAR, WALL, FLOOR, BACK, MID, FRONT, NEAR = -100, -90, -89, -80, 0, 70, 110


def order(d, play_z):
    if d.get("flat"):
        return FLOOR + round(d["y"] * 100)
    if d.get("foreground"):
        return NEAR
    if d["z"] < -7:
        return FAR + round((d["z"] + 24) / 3)
    if d["z"] == -7:
        return WALL
    if d["z"] > play_z:
        return FRONT + round(d["z"])
    return BACK + round((d["z"] + 7) * 3)


# Det som hører til gåtene: bilde, x, y, bredde, høyde, z, rekkefølge og valg
P = lambda name, x, y, w, h, z, prio=MID, **o: dict(name=name, x=x, y=y, w=w, h=h, z=z, order=prio, **o)
B = lambda name, x, y, w, h, back, front, top, side: dict(block=name, x=x, y=y, w=w, h=h, back=back, front=front, top=top, side=side)
L = lambda name, x, y, z, d, o, color="#ffc873", energy=1.0, reach=16.0, flicker=.08: dict(light=name, x=x, y=y, z=z, d=d, o=o, color=color, energy=energy, reach=reach, flicker=flicker)

ROOMS = {
    "kitchen": dict(play_z=5.5, extra=[
        P("kitchen_background", -10, 0, 100, 46, -7, WALL),
        P("kitchen_floor", -10, 0, 100, 33, -7, FLOOR, flat=True, solid=True),
        P("kitchen_mitad", 59, 9, 6.4, 6.4, -5.4, -75, shadow=True),
        B("counter_box", 26, 0, 52, 9, -6.9, -.02, "#f0ddb0", "#2c4f45"),
        P("kitchen_counter_top", 26, 9.01, 52, 6.9, -6.9, -88, flat=True, solid=True),
        P("kitchen_counter", 26, 0, 52, 9, 0, -30),
        B("cupboard_box", 42, 14, 15, 10, -6.9, -.02, "#b0533f", "#5a211c"),
        P("kitchen_cupboard", 42, 14, 15, 10, 0, shadow=True),
        B("shelf_box", 72, 17.2, 7, .8, -6.9, -.42, "#9a6440", "#4a2a19"),
        P("kitchen_shelf", 72, 17.2, 7, .8, -.4, shadow=True),
        B("spice_box", 61, 20.2, 8, .8, -4, -.42, "#c08a52", "#6d3f25"),
        P("kitchen_spice_rack", 61, 18.9, 8, 2.1, -.4, shadow=True),
        P("kitchen_berbere_jar", 46.4, 9, 1.7, 1.8, -2.4, shadow=True),
        P("kitchen_cup", 51.2, 9, 1.7, 1.3, -2.4, shadow=True),
        P("kitchen_injera", 66, 9, 5, 1.6, -2.5, -1),
        P("kitchen_mesob_lid", 65.6, 9, 5.8, 5, -2.4, shadow=True),
        P("kitchen_beans", 43.5, 24, 2.2, 2.3, -2.4),
        P("kitchen_drawer", 28, .6, 5.4, 2.4, .1, -20, node="drawer_1"),
        P("kitchen_drawer", 33.7, 3.6, 5.4, 2.4, .1, -20, node="drawer_2"),
        B("drawer_box_1", 28, .6, 5.4, 2.4, 0, 1, "#c98e58", "#6d3f25"),
        B("drawer_box_2", 33.7, 3.6, 5.4, 2.4, 0, 1, "#c98e58", "#6d3f25"),
        P("kitchen_foreground_left", 3, 0, 12, 4, 11, NEAR, foreground=True),
        P("kitchen_foreground_right", 66, 0, 7, 6.5, 11, NEAR, foreground=True),
    ], lights=[
        L("lamp_light", 34, 32.2, -2.2, 18, .4, "#ffc873", .95, 27),
        L("window_light", 64.6, 20.6, -4.5, 11, .4, "#ffb864", .7, 13),
        L("moon_light", 66, 30, -3, .1, 0, "#6fa0e6", .75, 20, 0),
        L("stove_light", 37.6, 12, -3.4, 7, .22, "#ff8f45", .6, 10, .2),
    ]),
    "livingroom": dict(play_z=1.6, extra=[], lights=[
        L("star_light", 45.5, 16.6, -5.2, 12, .42, "#ffb55a", .7, 18, .04),
        L("floor_lamp_light", 11.2, 16.4, -3.6, 18, .45, "#ffc56b", .8, 24),
        L("roast_light", 39.2, 1.6, .7, 5.2, .45, "#ff7a2e", 1.0, 8, .3),
        L("incense_light", 45, 2.6, .9, 3.6, .45, "#ff8a3a", .7, 6, .25),
        L("window_light", 45.5, 14, -3, .1, 0, "#6f9fe8", .5, 15, 0),
    ]),
    "hallway": dict(play_z=5.5, extra=[
        B("dresser_box", 17.6, .9, 11.6, 7.65, -6.9, -3.85, "#d29a5e", "#5a2c1c"),
        B("hatshelf_box", 31.05, 21, 25.9, .75, -6.9, -3.65, "#cf9258", "#5b3020"),
    ], lights=[
        L("lamp_light", 17.6, 19.6, -1.2, 17, .34, "#ffc873", .8, 26),
        L("lantern_light", 27.1, 10.6, -3.4, 9, .42, "#ffae55", .8, 13, .2),
        L("door_light", 74, 12, -2, .1, 0, "#7db0f0", 1.1, 22, 0),
        L("water_light", 44.5, 5, 1, .1, 0, "#7f9fd0", .35, 14, 0),
    ]),
    "veranda": dict(play_z=5.5, extra=[], lights=[
        L("door_light", 4, 10, -2.6, .1, 0, "#ffc56b", .9, 17, 0),
        L("wall_lamp_light", 1.4, 1.6, -5, 9, .5, "#ffc56b", .5, 10),
        L("lantern_light", 26.6, 6, .4, 8, .5, "#ffbe5a", 1.1, 14, .2),
        L("snowlamp_light", 47.5, 1.4, 4.6, 8, .5, "#ffc05e", .8, 9, .2),
        L("string_light", 30, 21, -3, .1, 0, "#ffcf86", .45, 16, .02),
        L("string_light", 58, 21, -3, .1, 0, "#ffcf86", .45, 16, .02),
    ]),
}
CLASS = {"kitchen": "kitchen", "livingroom": "living_room", "hallway": "hallway", "veranda": "veranda"}


def color(c):
    return "Color(%s, 1)" % ", ".join(f"{int(c[i:i + 2], 16) / 255:.4g}" for i in (1, 3, 5))


def build(room):
    spec, scene = ROOMS[room], CLASS[room]
    art = json.loads((ROOT / f"art/renders/{room}/layers.json").read_text(encoding="utf-8"))
    layers = [d for d in art["layers"] if d.get("role") != "løs"] + spec["extra"]
    res, nodes, used = {}, [], {}

    def ext(kind, path):
        return res.setdefault((kind, path), f"{len(res) + 1}")

    def node(name, kind, script, pos, props):
        used[name] = used.get(name, 0) + 1
        if used[name] > 1 or name.startswith("grass"):
            name = f"{name}_{used[name]}"
        nodes.append("\n".join([f'[node name="{name}" type="{kind}" parent="."]',
                                "transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s)" % ", ".join(f"{v:.5g}" for v in pos),
                                f'script = ExtResource("{script}")', *props]))

    root = ext("Script", f"res://rooms/{scene}.gd")
    paint, block, halo = (ext("Script", f"res://scripts/{s}.gd") for s in ("paint", "block", "halo"))
    for d in layers:
        x, y, w, h, z = (d.get(k) for k in "xywhz")
        if "block" in d:
            node(d["block"], "MeshInstance3D", block, (x + w / 2, y + h / 2, (d["back"] + d["front"]) / 2),
                 [f"size = Vector3({w}, {h}, {round(d['front'] - d['back'], 3)})", "top_color = " + color(d["top"]), "side_color = " + color(d["side"])])
            continue
        pic = ext("Texture2D", f"res://art/{d['name']}.webp")
        prio = d.get("order", order(d, spec["play_z"]))
        pos = (x + w / 2, y, z + h / 2) if d.get("flat") else (x + w / 2, y + (h if d.get("swing") else 0 if d.get("sway") else h / 2), z)
        props = [f'picture = ExtResource("{pic}")', f"size = Vector2({w}, {h})", f"order = {prio}"]
        props += [f"{k} = true" for k in ("flat", "solid", "swing", "sway", "foreground") if d.get(k)]
        # Ting som står i rommet, kaster skygge på veggen bak
        thing = not d.get("flat") and not d.get("foreground") and -6.8 < z < 9 and "grass" not in d["name"] and "window_light" not in d["name"]
        if d.get("shadow", thing and "order" not in d):
            props.append("casts_shadow = true")
        if prio < WALL:
            props.append("self_light = 0.3")
        node(d.get("node") or d["name"].removeprefix(room + "_"), "MeshInstance3D", paint, pos, props)
    for g in spec["lights"]:
        node(g["light"], "OmniLight3D", halo, (g["x"], g["y"], g["z"]),
             ["light_color = " + color(g["color"]), f"light_energy = {round(g['energy'] * .36, 3)}", f"omni_range = {g['reach']}", "omni_attenuation = 0.8",
              f"glow_size = {g['d']}", f"glow = {g['o']}", f"flicker = {g['flicker']}"])
    head = "[gd_scene format=3]\n\n" + "\n".join(f'[ext_resource type="{k}" path="{p}" id="{i}"]' for (k, p), i in res.items())
    top = f'[node name="{"".join(w.title() for w in scene.split("_"))}" type="Node3D"]\nscript = ExtResource("{root}")'
    OUT.mkdir(exist_ok=True)
    (OUT / f"{scene}.tscn").write_text("\n\n".join([head, top, *nodes]) + "\n", encoding="utf-8")
    print(f"{scene}.tscn: {len(nodes)} ting")


def copy_art():
    for f in (ROOT / "game/art").glob("*.webp"):
        shutil.copyfile(f, ART / f.name)
    rig = re.search(r"HERO_RIG = (.*);", (ROOT / "game/art/hero_rig.js").read_text(encoding="utf-8")).group(1)
    (ART / "hero_rig.json").write_text(json.dumps(json.loads(rig), ensure_ascii=False, indent=1), encoding="utf-8")


copy_art()
for name in sys.argv[1:] or ROOMS:
    build(name)
