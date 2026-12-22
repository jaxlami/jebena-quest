"""Jebena Quest: original, code-built paper-cut heroine. No external artwork.

Blender 4.3.2, CPU, no window or GPU required:
  blender -b --factory-startup --python-exit-code 1 --python art/blender/hero.py -- --quality test
  blender -b --factory-startup --python-exit-code 1 --python art/blender/hero.py -- --quality final
"""

import argparse
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon


INK = "#292127"
PALETTE = {
    "ink": INK, "hair": "#30262d", "hair_light": "#544049",
    "skin": "#a9633e", "skin_light": "#bd7a4c", "skin_shadow": "#86482f",
    "cheek": "#b15b43", "linen": "#f7edda", "white": "#fff8e9",
    "fold": "#ded6c2", "fold_dark": "#b9b9aa", "red": "#983e36",
    "red_light": "#b7543a", "gold": "#cf9a40", "gold_light": "#edc977",
    "green": "#47695b", "pot": "#322c30", "pot_light": "#53403b",
    "eye": "#fff1d4", "shoe": "#623e37",
}
MATERIALS = {}
DEPTH = 0.0


def linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def material(key):
    if key in MATERIALS:
        return MATERIALS[key]
    color = PALETTE.get(key, key).lstrip("#")
    rgb = tuple(linear(int(color[i:i + 2], 16) / 255) for i in (0, 2, 4))
    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    emission = nodes.new("ShaderNodeEmission")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 95
    noise.inputs["Detail"].default_value = 2
    coord = nodes.new("ShaderNodeTexCoord")
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (*[c * 0.91 for c in rgb], 1)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (*rgb, 1)
    links = mat.node_tree.links
    links.new(coord.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], emission.inputs["Color"])
    links.new(emission.outputs[0], out.inputs["Surface"])
    MATERIALS[key] = mat
    return mat


def path(start, *segments):
    """Lines use (x,y); cubic Bezier segments use (c1x,c1y,c2x,c2y,x,y)."""
    points = [start]
    for seg in segments:
        if len(seg) == 2:
            points.append(seg)
        else:
            p0 = points[-1]
            for step in range(1, 19):
                t = step / 18
                u = 1 - t
                points.append((u**3 * p0[0] + 3*u*u*t*seg[0] + 3*u*t*t*seg[2] + t**3*seg[4],
                               u**3 * p0[1] + 3*u*u*t*seg[1] + 3*u*t*t*seg[3] + t**3*seg[5]))
    return points


def layer():
    global DEPTH
    DEPTH += 0.025
    return DEPTH


def stroke(name, points, color="ink", width=0.028, closed=False, z=None):
    z = layer() if z is None else z
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = width / 2
    data.bevel_resolution = 2
    spline = data.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for p, (x, y) in zip(spline.points, points):
        p.co = (x, y, z, 1)
    spline.use_cyclic_u = closed
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(material(color))
    return obj


def shape(name, points, color, outline=0.04):
    z = layer()
    verts = [Vector((x, y, z)) for x, y in points]
    triangles = tessellate_polygon([verts])
    lookup = {tuple(v): i for i, v in enumerate(verts)}
    # Blender builds expose tessellation as indices or Vector triplets.
    faces = [list(tri) if isinstance(tri[0], int) else [lookup[tuple(v)] for v in tri]
             for tri in triangles]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(material(color))
    if outline:
        stroke(name + " / ink", points, width=outline, closed=True, z=z + 0.005)
    return obj


def oval(name, x, y, rx, ry, color, outline=0.025, angle=0):
    co, si = math.cos(angle), math.sin(angle)
    points = []
    for i in range(64):
        a = i * 2 * math.pi / 64
        px, py = rx * math.cos(a), ry * math.sin(a)
        points.append((x + co*px - si*py, y + si*px + co*py))
    return shape(name, points, color, outline)


def diamond(name, x, y, rx, ry, color, outline=0):
    return shape(name, [(x, y + ry), (x + rx, y), (x, y - ry), (x - rx, y)], color, outline)


def golden_glow(x, y, radius=.86):
    """Soft local warmth with real transparency, rather than an opaque backdrop."""
    mat = bpy.data.materials.new("jebena / faint golden glow")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    geo = nodes.new("ShaderNodeNewGeometry")
    offset = nodes.new("ShaderNodeVectorMath")
    offset.operation = "SUBTRACT"
    offset.inputs[1].default_value = (x, y, DEPTH + .025)
    links.new(geo.outputs["Position"], offset.inputs[0])
    distance = nodes.new("ShaderNodeVectorMath")
    distance.operation = "LENGTH"
    links.new(offset.outputs["Vector"], distance.inputs[0])
    falloff = nodes.new("ShaderNodeMapRange")
    falloff.inputs["From Max"].default_value = radius
    falloff.inputs["To Min"].default_value = .24
    falloff.inputs["To Max"].default_value = 0
    falloff.clamp = True
    links.new(distance.outputs["Value"], falloff.inputs["Value"])
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (1, .55, .12, 1)
    transparent = nodes.new("ShaderNodeBsdfTransparent")
    mix = nodes.new("ShaderNodeMixShader")
    links.new(falloff.outputs["Result"], mix.inputs[0])
    links.new(transparent.outputs[0], mix.inputs[1])
    links.new(emission.outputs[0], mix.inputs[2])
    out = nodes.new("ShaderNodeOutputMaterial")
    links.new(mix.outputs[0], out.inputs["Surface"])
    MATERIALS["glow"] = mat
    shape("jebena / soft aura", [(x-radius, y-radius), (x+radius, y-radius),
          (x+radius, y+radius), (x-radius, y+radius)], "glow", 0)


def build_hero():
    # Back braids and the two feet precede the dress, as physical paper layers would.
    shape("hair silhouette", path((-.72, 7.57), (-1.35, 7.3, -1.15, 6.39, -1.08, 5.76),
          (-1.2, 5.15, -.86, 4.97, -.64, 5.12), (-.43, 5.43, -.5, 6.5, -.14, 6.69),
          (.15, 7.22, -.3, 7.65, -.72, 7.57)), "hair", .06)
    for n in range(9):
        y = 6.52 - n * .154
        x = -.92 + .10 * math.sin(n * .5)
        oval("back braid", x, y, .18, .125, "hair_light", .026, (-1)**n * .4)
        stroke("braid weave", path((x-.12, y+.035), (x, y-.08, x+.09, y-.07, x+.13, y-.015)), "hair", .035)
    oval("red braid tie", -.83, 5.16, .13, .08, "red", .025)
    shape("rear leg", path((-.79, 1.42), (-.76, .67), (-.4, .62), (-.38, 1.44)), "skin", .04)
    shape("rear shoe", path((-.78, .75), (-.67, .68, -.48, .68, -.38, .71),
          (-.24, .67, -.11, .6, -.09, .5), (-.14, .36, -.73, .37, -.87, .45),
          (-.88, .55, -.83, .67, -.78, .75)), "shoe", .045)
    shape("front leg", path((.2, 1.38), (.17, .58), (.55, .57), (.68, 1.39)), "skin_light", .04)
    shape("front shoe", path((.17, .7), (.31, .61, .47, .62, .56, .68),
          (.75, .64, .96, .55, .96, .44), (.81, .3, .24, .32, .12, .39),
          (.07, .47, .12, .62, .17, .7)), "shoe", .05)
    stroke("shoe stitched edge", path((.19, .43), (.43, .39, .77, .39, .88, .45)), "gold", .018)
    shape("neck", path((-.36, 6.6), (-.38, 5.91), (-.7, 5.73), (.13, 5.39),
          (.69, 5.83), (.3, 6.01), (.35, 6.57)), "skin", .045)
    shape("neck shade", path((-.35, 6.38), (.31, 6.48), (.3, 6.06),
          (.02, 5.96, -.24, 6.14, -.35, 6.38)), "skin_shadow", 0)
    shape("kemis", path((-.46, 5.93), (-.96, 5.95, -1.16, 5.55, -1.1, 5.06),
          (-.87, 4.61), (-.84, 4.14, -.86, 3.78, -.98, 3.29),
          (-1.15, 2.6, -1.43, 1.75, -1.53, 1.22),
          (-.99, .98, .49, .99, 1.16, 1.25), (1.01, 2.18, .75, 3.48, .52, 4.17),
          (.57, 4.64), (.98, 5.17), (.8, 5.58, .52, 5.83, .3, 5.87),
          (.08, 5.52, -.18, 5.55, -.46, 5.93)), "linen", .058)
    shape("skirt left wash", path((-.67, 4.08), (-.59, 3.1, -.85, 1.92, -1.17, 1.28),
          (-1.43, 1.23), (-1.12, 2.23, -.92, 3.34, -.67, 4.08)), "fold", 0)
    shape("skirt right wash", path((.24, 4.19), (.62, 3.52, .81, 2.1, .91, 1.29),
          (.54, 1.22), (.46, 2.14, .51, 3.3, .24, 4.19)), "fold", 0)
    stroke("long dry brush fold", path((-.27, 3.81), (-.19, 3.01, -.53, 2.03, -.56, 1.95)), "fold_dark", .018)
    stroke("light skirt fold", path((.12, 3.84), (.04, 3.14, .11, 2.38, .22, 2.02)), "white", .048)
    # Tibeb: a woven hem with repeating stepped diamonds and fine gold selvedges.
    shape("tibeb hem", [(-1.46, 1.52), (-1.34, 1.99), (.99, 1.99), (1.09, 1.53),
          (.64, 1.42), (-.71, 1.4)], "red", .023)
    for y in (1.53, 1.91):
        stroke("gold selvedge", [(-1.35, y), (1.01, y)], "gold_light", .033)
    for n in range(11):
        x = -1.24 + .211*n
        diamond("woven ochre diamond", x, 1.72, .093, .14, "gold_light")
        diamond("woven green diamond", x, 1.72, .053, .092, "green")
        diamond("woven white heart", x, 1.72, .021, .035, "linen")
        stroke("thread", [(x-.065, 1.51), (x-.065, 1.57)], "linen", .013)
    stroke("hem ink", path((-1.5, 1.25), (-.75, 1.06, .45, 1.06, 1.12, 1.29)), "ink", .022)
    shape("neckline red facing", path((-.43, 5.88), (-.14, 5.58, .09, 5.58, .33, 5.85),
          (.41, 5.75), (.14, 5.36), (.13, 4.68), (-.08, 4.68), (-.11, 5.36),
          (-.54, 5.78)), "red", .018)
    stroke("neckline gold", path((-.43, 5.81), (-.12, 5.45, .13, 5.46, .32, 5.77)), "gold_light", .032)
    for n in range(4):
        diamond("front embroidery", .025, 5.27 - .15*n, .06, .06, "gold_light")
    # The far arm supports the clay pot; the near hand reaches its handle.
    shape("far sleeve", path((.5, 5.64), (.89, 5.61, 1.02, 5.22, 1.0, 4.93),
          (.77, 4.59), (.39, 4.88), (.5, 5.64)), "white", .04)
    stroke("far cuff tibeb", [(.78, 4.69), (.97, 4.94)], "red", .09)
    shape("supporting arm", path((.92, 4.77), (.99, 4.52, 1.13, 4.24, 1.36, 4.17),
          (1.73, 4.19), (1.81, 4.05, 1.56, 3.9, 1.31, 3.96),
          (.97, 3.98, .68, 4.4, .66, 4.61), (.92, 4.77)), "skin", .04)
    # Netela stays opaque enough to remain readable as a small game sprite.
    shape("netela back drape", path((-.58, 5.91), (-1.03, 5.94, -1.33, 5.57, -1.3, 5.05),
          (-1.43, 4.41, -1.19, 3.68, -1.03, 3.34), (-.73, 3.43),
          (-.8, 4.08, -.87, 4.84, -.58, 5.91)), "fold", .035)
    stroke("netela edge red", path((-1.12, 5.5), (-1.29, 4.72, -1.09, 3.86, -.94, 3.45)), "red", .042)
    stroke("netela edge gold", path((-1.19, 5.46), (-1.36, 4.71, -1.16, 3.85, -1.01, 3.43)), "gold", .025)
    shape("near sleeve", path((-.74, 5.67), (-1.12, 5.4, -.98, 4.8, -.77, 4.44),
          (-.38, 4.47), (-.34, 5.11), (-.33, 5.53), (-.74, 5.67)), "white", .042)
    shape("near cuff", [(-.8, 4.69), (-.33, 4.77), (-.32, 4.48), (-.73, 4.4)], "red", .025)
    stroke("cuff gold upper", [(-.76, 4.65), (-.35, 4.72)], "gold_light", .025)
    for i in range(4):
        diamond("cuff embroidery", -.70 + .1*i, 4.54 + .016*i, .033, .055, "gold_light")
    shape("netela shoulder wrap", path((-.52, 5.94), (-.83, 5.93, -1.09, 5.72, -1.12, 5.49),
          (-.79, 5.36, -.36, 5.39, -.13, 5.31), (.15, 5.17, .31, 4.99, .47, 4.84),
          (.64, 5.07), (.48, 5.34, .18, 5.52, -.03, 5.55),
          (-.3, 5.56, -.44, 5.76, -.52, 5.94)), "white", .032)
    stroke("netela soft fold", path((-.94, 5.58), (-.51, 5.48, .02, 5.5, .41, 5.08)), "fold_dark", .017)
    stroke("netela thin gold edge", path((-1.07, 5.48), (-.61, 5.37, -.13, 5.44, .47, 4.91)), "gold", .02)
    # Small black jebena: round belly, tall neck, long rising spout, loop handle.
    golden_glow(1.30, 4.48)
    stroke("jebena handle outer", path((.96, 4.92), (.43, 5.15, .39, 4.28, .95, 4.32)), "ink", .16)
    stroke("jebena handle warm edge", path((.9, 4.92), (.53, 5.02, .52, 4.4, .89, 4.35)), "pot_light", .045)
    shape("jebena silhouette", path((1.02, 5.29), (1.29, 5.29), (1.27, 4.97),
          (1.42, 4.85), (1.69, 5.08, 1.78, 5.39, 1.92, 5.43),
          (1.99, 5.36), (1.89, 5.03, 1.78, 4.84, 1.61, 4.62),
          (1.87, 4.12, 1.55, 3.96, 1.21, 3.99), (.77, 3.99, .64, 4.38, .86, 4.67),
          (1.05, 4.91), (1.02, 5.29)), "pot", .045)
    shape("clay wash", path((.93, 4.64), (.76, 4.36, .96, 4.12, 1.23, 4.13),
          (1.1, 4.27, 1.04, 4.5, 1.09, 4.75), (.93, 4.64)), "pot_light", 0)
    oval("neck rim", 1.155, 5.29, .155, .04, "pot_light", .025)
    stroke("neck gold line", [(1.04, 5.14), (1.27, 5.14)], "gold", .018)
    stroke("quiet golden warmth", path((1.41, 4.73), (1.71, 4.54, 1.68, 4.21, 1.42, 4.13)), "gold", .029)
    diamond("jebena light", 1.38, 4.41, .062, .10, "gold_light")
    stroke("jebena cross horizontal", [(1.29, 4.41), (1.47, 4.41)], "gold", .016)
    for x, y, r in [(1.91, 5.64, .022), (1.68, 5.78, .014), (2.05, 5.87, .013)]:
        oval("gold mote", x, y, r, r, "gold_light", 0)
    # A relaxed forearm and fingers over the handle, with the belly still visible.
    shape("near forearm and hand", path((-.66, 4.45), (-.6, 4.14, -.23, 4.01, .07, 4.15),
          (.52, 4.43), (.65, 4.62), (.79, 4.66, .82, 4.77, .71, 4.82),
          (.78, 4.95, .67, 5.01, .6, 4.93), (.43, 4.75),
          (.05, 4.54, -.24, 4.29, -.35, 4.54), (-.66, 4.45)), "skin_light", .042)
    stroke("thumb crease", path((.49, 4.63), (.54, 4.77, .61, 4.83, .68, 4.84)), "skin_shadow", .023)
    stroke("supporting fingers", path((1.35, 4.08), (1.49, 4.05, 1.61, 4.07, 1.67, 4.11)), "skin_light", .06)
    # Face: a quiet three-quarter profile, directed to screen right.
    shape("face", path((-.73, 7.68), (-.43, 8.06, .2, 8.15, .62, 7.8),
          (.86, 7.59, .77, 7.28, .82, 7.15), (.86, 7.07, .99, 6.98, 1.04, 6.95),
          (1.03, 6.88, .9, 6.85, .86, 6.84), (.88, 6.62, .69, 6.38, .46, 6.29),
          (.12, 6.16, -.35, 6.28, -.55, 6.58), (-.86, 6.8, -.91, 7.37, -.73, 7.68)), "skin_light", .05)
    shape("face warm shade", path((-.7, 7.57), (-.64, 7.1, -.55, 6.76, -.34, 6.56),
          (-.12, 6.36, .13, 6.33, .45, 6.3), (.08, 6.16, -.35, 6.28, -.55, 6.58),
          (-.86, 6.8, -.91, 7.37, -.7, 7.57)), "skin", 0)
    oval("soft cheek wash", .55, 6.78, .16, .095, "cheek", 0, -.2)
    shape("hair cap", path((-.83, 6.82), (-1.13, 7.25, -.99, 7.91, -.57, 8.11),
          (-.15, 8.36, .45, 8.18, .66, 7.98), (.82, 7.86, .85, 7.68, .76, 7.52),
          (.41, 7.53, .17, 7.83, -.07, 7.87), (-.22, 7.75, -.4, 7.52, -.49, 7.25),
          (-.59, 7.05), (-.6, 6.75), (-.83, 6.82)), "hair", .055)
    # Curved cornrows lead from the hairline to the back braid.
    for n in range(6):
        x = -.48 + n * .185
        stroke("braided crown ridge", path((x, 8.09 - .045*n),
               (x-.28, 8.01, -.67-.045*n, 7.63, -.77-.024*n, 7.19+.035*n)), "hair_light", .045)
    stroke("front hair sweep", path((-.11, 7.94), (.12, 7.92, .42, 7.65, .69, 7.65)), "hair_light", .036)
    oval("ear", -.55, 6.91, .19, .25, "skin_light", .032, .2)
    stroke("ear inner", path((-.61, 7.03), (-.4, 7.08, -.45, 6.8, -.56, 6.85)), "skin_shadow", .027)
    oval("small gold earring", -.49, 6.69, .05, .062, "gold_light", .018)
    # Almond eyes avoid an anime construction: ink lid, warm sclera, dark iris.
    shape("near almond eye", path((-.10, 7.14), (.07, 7.36, .37, 7.36, .56, 7.2),
          (.38, 6.99, .09, 6.99, -.10, 7.14)), "eye", .032)
    oval("near iris", .34, 7.167, .091, .123, "ink", 0)
    oval("near eye glint", .369, 7.214, .023, .028, "white", 0)
    stroke("strong upper eyelid", path((-.12, 7.14), (.07, 7.37, .37, 7.37, .57, 7.2)), "ink", .049)
    shape("far almond eye", path((.67, 7.2), (.72, 7.31, .78, 7.31, .81, 7.23),
          (.8, 7.14, .72, 7.13, .67, 7.2)), "eye", .023)
    oval("far iris", .775, 7.221, .027, .064, "ink", 0)
    stroke("near eyebrow", path((-.13, 7.48), (.06, 7.56, .34, 7.53, .47, 7.45)), "ink", .045)
    stroke("far eyebrow", path((.67, 7.47), (.72, 7.48, .77, 7.44, .79, 7.4)), "ink", .03)
    stroke("nose ink hint", path((.8, 6.88), (.85, 6.85, .9, 6.86, .92, 6.89)), "skin_shadow", .023)
    stroke("quiet smile", path((.54, 6.64), (.63, 6.61, .74, 6.62, .8, 6.67)), "ink", .025)
    stroke("lower lip wash", path((.59, 6.56), (.65, 6.54, .69, 6.55, .71, 6.56)), "cheek", .032)
    # Short near braid returns over the shoulder, finished with woven red ties.
    for n in range(7):
        y = 6.48 - n * .133
        x = -.62 - .075 * math.sin(n*.45)
        oval("near braid segment", x, y, .119, .112, "hair", .025, (-1)**n * .46)
        stroke("near braid slash", [(x-.067, y+.025), (x+.052, y-.04)], "hair_light", .024)
    shape("braid red ribbon", [(-.84, 5.7), (-.59, 5.72), (-.58, 5.63), (-.81, 5.6)], "red", .018)
    stroke("ribbon gold thread", [(-.79, 5.65), (-.61, 5.67)], "gold", .016)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quality", choices=("test", "final"), default="test")
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parents[1] / "renders")
    parser.add_argument("--save-blend", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8 if args.quality == "test" else 24
    scene.cycles.use_denoising = False
    scene.render.threads_mode = "FIXED"
    scene.render.threads = min(4, os.cpu_count() or 1)
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0
    scene.view_settings.gamma = 1
    build_hero()
    camera_data = bpy.data.cameras.new("Side / orthographic")
    camera = bpy.data.objects.new("Side / orthographic", camera_data)
    bpy.context.collection.objects.link(camera)
    camera.location = (.2, 4.35, DEPTH + 20)
    camera.rotation_euler = (0, 0, 0)
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = 9.0
    scene.camera = camera
    scene.render.resolution_x, scene.render.resolution_y = (384, 576) if args.quality == "test" else (1024, 1536)
    scene.render.resolution_percentage = 100
    args.output_dir.mkdir(parents=True, exist_ok=True)
    destination = args.output_dir / f"hero_{args.quality}.png"
    scene.render.filepath = str(destination)
    if args.save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=str(args.output_dir / "hero.blend"))
    bpy.ops.render.render(write_still=True)
    print(f"JEBENA_RENDER_OK: {destination}")


if __name__ == "__main__":
    main()
