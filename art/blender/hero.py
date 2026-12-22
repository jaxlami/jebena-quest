"""Jebena Quest: procedural ink-and-pigment heroine, revision 2.

Blender 4.3.2, CPU, no window, external assets, AI images or add-ons.
blender -b --factory-startup --python-exit-code 1 --python art/blender/hero.py -- --quality test
blender -b --factory-startup --python-exit-code 1 --python art/blender/hero.py -- --quality final
"""
import argparse
import math
import os
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

COLORS = {
    'ink':'#302421','ink_soft':'#564039','hair':'#28282b','hair_mid':'#393638',
    'hair_warm':'#514345','hair_light':'#75605a','skin':'#a46a47','skin_light':'#bd8355',
    'skin_shadow':'#7f4937','skin_gold':'#d39b68','lip':'#754436','rose':'#b77358',
    'paper':'#f5f0df','ivory':'#e9e4d2','white':'#fff9e8','fold':'#cfceb9',
    'fold_deep':'#a8b3a4','red':'#8c3030','red_light':'#b3543b','red_dark':'#602a2a',
    'gold':'#bf8d3b','gold_light':'#e1bd6b','green':'#496859','green_dark':'#324c44',
    'pot':'#29292c','clay':'#413936','clay_light':'#645044','shoe':'#684d3e',
    'sole':'#3a302c','eye':'#eee3c8',
}
MATS = {}
DEPTH = 0.0
RNG = random.Random(73129)


def rgba(key, gain=1):
    raw = COLORS.get(key, key).lstrip('#')
    c = [min(1,int(raw[i:i+2],16)/255*gain) for i in (0,2,4)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)+(1,)


def pigment(key, opacity=1):
    cache = (key,opacity)
    if cache in MATS:
        return MATS[cache]
    mat = bpy.data.materials.new(f'{key} / pigment {opacity:g}')
    mat.use_nodes = True
    n, links = mat.node_tree.nodes, mat.node_tree.links
    n.clear()
    position = n.new('ShaderNodeNewGeometry')
    broad = n.new('ShaderNodeTexNoise')
    broad.inputs['Scale'].default_value=2.3
    broad.inputs['Detail'].default_value=3.4
    broad.inputs['Roughness'].default_value=.72
    links.new(position.outputs['Position'],broad.inputs['Vector'])
    fine = n.new('ShaderNodeTexNoise')
    fine.inputs['Scale'].default_value=235
    fine.inputs['Detail'].default_value=2
    links.new(position.outputs['Position'],fine.inputs['Vector'])
    mix = n.new('ShaderNodeMixRGB')
    mix.inputs[0].default_value=.24
    links.new(broad.outputs['Fac'],mix.inputs[1])
    links.new(fine.outputs['Fac'],mix.inputs[2])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.18
    ramp.color_ramp.elements[0].color=rgba(key,.90)
    ramp.color_ramp.elements[1].position=.82
    ramp.color_ramp.elements[1].color=rgba(key,1.045)
    ramp.color_ramp.elements.new(.52).color=rgba(key,.985)
    links.new(mix.outputs[0],ramp.inputs['Fac'])
    emit = n.new('ShaderNodeEmission')
    links.new(ramp.outputs['Color'],emit.inputs['Color'])
    out = n.new('ShaderNodeOutputMaterial')
    if opacity < 1:
        transparent = n.new('ShaderNodeBsdfTransparent')
        blend = n.new('ShaderNodeMixShader')
        blend.inputs[0].default_value=opacity
        links.new(transparent.outputs[0],blend.inputs[1])
        links.new(emit.outputs[0],blend.inputs[2])
        links.new(blend.outputs[0],out.inputs['Surface'])
    else:
        links.new(emit.outputs[0],out.inputs['Surface'])
    MATS[cache]=mat
    return mat


def layer():
    global DEPTH
    DEPTH += .008
    return DEPTH


def mesh(name, verts, faces, mat):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.update()
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(mat)
    return obj


def path(start,*segments):
    points=[start]
    for p in segments:
        if len(p)==2:
            points.append(p)
            continue
        a=points[-1]
        for i in range(1,25):
            t=i/24
            s=1-t
            points.append((s**3*a[0]+3*s*s*t*p[0]+3*s*t*t*p[2]+t**3*p[4],
                           s**3*a[1]+3*s*s*t*p[1]+3*s*t*t*p[3]+t**3*p[5]))
    return points


def clean(points,closed=False):
    result=[]
    for p in points:
        if not result or math.dist(result[-1],p)>1e-6:
            result.append(p)
    if closed and math.dist(result[0],result[-1])<1e-6:
        result.pop()
    return result


def brush(name,points,color='ink',width=.025,closed=False,opacity=1,z=None):
    """Flat mesh ribbons: varied pressure, tapered tips, and dry-brush edges."""
    points=clean(points,closed)
    if len(points)<2:
        return
    z=layer() if z is None else z
    count=len(points)
    verts=[]
    phase=RNG.random()*math.tau
    for i,(x,y) in enumerate(points):
        a=points[(i-1)%count] if closed or i else points[0]
        b=points[(i+1)%count] if closed or i+1<count else points[-1]
        dx,dy=b[0]-a[0],b[1]-a[1]
        length=max(math.hypot(dx,dy),1e-8)
        nx,ny=-dy/length,dx/length
        t=i/max(1,count-1)
        pressure=.86+.14*math.sin(phase+t*19)+.07*math.sin(t*81+phase)
        if not closed:
            pressure*=min(1,(.12+math.sin(math.pi*t))**.45)
        half=width*pressure/2
        jitter=width*.055*math.sin(i*2.399+phase)
        verts.extend([(x+nx*(half+jitter),y+ny*(half+jitter),z),
                      (x-nx*(half-jitter),y-ny*(half-jitter),z)])
    faces=[]
    for i in range(count if closed else count-1):
        j=(i+1)%count
        faces.extend([(2*i,2*i+1,2*j+1),(2*i,2*j+1,2*j)])
    return mesh(name,verts,faces,pigment(color,opacity))


def shape(name,points,color,outline=.035,opacity=1):
    points=clean(points,True)
    z=layer()
    verts=[Vector((x,y,z)) for x,y in points]
    tris=tessellate_polygon([verts])
    lookup={tuple(v):i for i,v in enumerate(verts)}
    faces=[list(t) if isinstance(t[0],int) else [lookup[tuple(v)] for v in t] for t in tris]
    obj=mesh(name,verts,faces,pigment(color,opacity))
    if outline:
        brush(name+' / bleed',points,'ink_soft',outline*1.7,True,.20,z+.0005)
        brush(name+' / ink',points,'ink',outline,True,1,z+.001)
    return obj


def oval(name,x,y,rx,ry,color,outline=0,angle=0,opacity=1):
    c,s=math.cos(angle),math.sin(angle)
    return shape(name,[(x+rx*math.cos(t)*c-ry*math.sin(t)*s,
                        y+rx*math.cos(t)*s+ry*math.sin(t)*c)
                       for t in [i*math.tau/64 for i in range(64)]],color,outline,opacity)


def diamond(name,x,y,w,h,color):
    shape(name,[(x,y+h),(x+w,y),(x,y-h),(x-w,y)],color,0)


def wash(name,points,color,opacity=.35):
    shape(name,points,color,0,opacity)


def glow(x,y,radius=.82):
    z=layer()
    mat=bpy.data.materials.new('jebena / transparent golden warmth')
    mat.use_nodes=True
    n,links=mat.node_tree.nodes,mat.node_tree.links
    n.clear()
    pos=n.new('ShaderNodeNewGeometry')
    delta=n.new('ShaderNodeVectorMath')
    delta.operation='SUBTRACT'
    delta.inputs[1].default_value=(x,y,z)
    links.new(pos.outputs['Position'],delta.inputs[0])
    length=n.new('ShaderNodeVectorMath')
    length.operation='LENGTH'
    links.new(delta.outputs['Vector'],length.inputs[0])
    fade=n.new('ShaderNodeMapRange')
    fade.interpolation_type='SMOOTHSTEP'
    fade.inputs['From Max'].default_value=radius
    fade.inputs['To Min'].default_value=.24
    fade.inputs['To Max'].default_value=0
    links.new(length.outputs['Value'],fade.inputs['Value'])
    emit=n.new('ShaderNodeEmission')
    emit.inputs['Color'].default_value=rgba('gold_light')
    transparent=n.new('ShaderNodeBsdfTransparent')
    mix=n.new('ShaderNodeMixShader')
    links.new(fade.outputs['Result'],mix.inputs[0])
    links.new(transparent.outputs[0],mix.inputs[1])
    links.new(emit.outputs[0],mix.inputs[2])
    out=n.new('ShaderNodeOutputMaterial')
    links.new(mix.outputs[0],out.inputs['Surface'])
    mesh('jebena / local aura',[(x-radius,y-radius,z),(x+radius,y-radius,z),
         (x+radius,y+radius,z),(x-radius,y+radius,z)],[(0,1,2),(0,2,3)],mat)


def braid(name,start,end,count,width):
    dx,dy=end[0]-start[0],end[1]-start[1]
    for i in range(count):
        t=i/count
        x,y=start[0]+dx*t+.045*math.sin(t*math.pi),start[1]+dy*t
        w=width*(1-.35*t)
        for sign in (-1,1):
            oval(name+' / interlock',x+sign*w*.21,y-sign*.025,w*.60,abs(dy/count)*.65,
                 'hair_mid' if (i+sign)%3 else 'hair_warm',.019,sign*.53)
            brush(name+' / strand',path((x+sign*w*.57,y+.045),
                  (x+sign*w*.34,y+.035,x-sign*w*.2,y-.01,x-sign*w*.24,y-.055)),
                  'hair_light',.012,opacity=.53)
    x,y=end
    shape(name+' / red tie',[(x-.11,y+.065),(x+.1,y+.05),(x+.08,y-.065),(x-.10,y-.05)],'red',.022)
    brush(name+' / gold stitch',[(x-.07,y+.005),(x+.065,y-.005)],'gold_light',.016)
    shape(name+' / tail',path((x-.06,y-.065),(x-.12,y-.22,x-.03,y-.29,x+.03,y-.23),
          (x+.09,y-.17,x+.03,y-.11,x+.05,y-.06)),'hair',.018)


def hem_y(x):
    t=(x+1.58)/2.43
    return 1.31-.12*math.sin(math.pi*t)+.05*t


def tibeb():
    left,right=-1.58,.85
    xs=[left+(right-left)*i/80 for i in range(81)]
    shape('tibeb / woven band',[(x,hem_y(x)+.19) for x in xs]+
          [(x,hem_y(x)-.19) for x in reversed(xs)],'red',.018)
    for offset,col,width in [(-.17,'gold_light',.029),(.17,'gold_light',.029),
                            (-.12,'red_dark',.015),(.12,'red_dark',.015),
                            (-.218,'green_dark',.031),(.218,'green_dark',.031),
                            (-.258,'gold',.018),(.258,'gold',.018)]:
        brush('tibeb / selvedge',[(x,hem_y(x)+offset) for x in xs],col,width)
    for i in range(12):
        x=left+.105+i*.202
        y=hem_y(x)
        for w,h,col in [(.090,.131,'gold_light'),(.062,.097,'paper'),(.039,.064,'green'),(.015,.027,'red')]:
            diamond('tibeb / woven lozenge',x,y,w,h,col)
        for sign in (-1,1):
            brush('tibeb / steps',[(x+sign*.065,y-.057),(x+sign*.093,y-.057),
                  (x+sign*.093,y+.057),(x+sign*.065,y+.057)],'gold',.010)
        for k in (-1,0,1):
            brush('tibeb / warp',[(x+k*.045-.01,y+.195),(x+k*.045-.007,y+.234)],'paper',.008,opacity=.68)
    for i in range(24):
        x=left+.05+i*.10
        y=hem_y(x)+.35
        diamond('kemis / whitework',x,y,.022,.038,'fold')
        diamond('kemis / whitework light',x-.007,y+.009,.009,.019,'white')


def build_character():
    # A relaxed, asymmetric stance, leaning a little toward the weight of the pot.
    shape('back hair',path((-.83,7.68),(-1.25,7.37,-1.23,6.58,-1.01,6.12),
          (-.89,6.00,-.73,6.04,-.66,6.20),
          (-.36,6.58,-.43,7.38,-.83,7.68)),'hair',.047)
    braid('far plait',(-.98,6.25),(-1.13,5.03),10,.17)
    shape('far ankle',path((-1.12,1.24),(-1.19,.64),(-.87,.55),(-.72,1.16)),'skin',.032)
    shape('far slipper',path((-1.2,.70),(-1.10,.61,-.93,.58,-.85,.63),
          (-.70,.59,-.54,.50,-.58,.42),(-.71,.33,-1.23,.35,-1.32,.43),
          (-1.37,.53,-1.28,.67,-1.2,.70)),'shoe',.038)
    wash('far slipper toe',path((-1.28,.48),(-1.1,.42,-.82,.4,-.62,.44),
         (-.69,.36,-1.2,.35,-1.28,.48)),'sole',.6)
    shape('near ankle',path((-.08,1.22),(-.13,.60),(.24,.53),(.38,1.26)),'skin_light',.035)
    wash('ankle shade',path((-.08,1.18),(-.13,.67),(.00,.63),(.15,1.22)),'skin_shadow',.25)
    shape('near slipper',path((-.15,.67),(-.01,.57,.17,.55,.29,.61),
          (.47,.58,.74,.43,.71,.34),(.59,.22,-.04,.26,-.21,.34),
          (-.25,.43,-.21,.61,-.15,.67)),'shoe',.040)
    wash('slipper top light',path((-.08,.57),(.06,.49,.26,.49,.34,.54),
         (.51,.49,.59,.44,.59,.41),(.31,.39,.06,.4,-.08,.46)),'skin_gold',.22)
    brush('slipper sole',path((-.20,.36),(.04,.28,.55,.27,.70,.35)),'sole',.052)
    brush('slipper welt',path((-.15,.38),(.07,.33,.46,.32,.63,.36)),'gold',.017)
    for i in range(12):
        x=-.1+i*.058
        brush('slipper stitch',[(x,.35),(x+.009,.375)],'gold_light',.008,opacity=.7)
    shape('neck',path((-.5,6.52),(-.49,6.09),(-.70,5.91),(-.05,5.54),
          (.22,5.94),(.19,6.16),(.22,6.58)),'skin',.033)
    wash('chin cast wash',path((-.48,6.48),(.23,6.54),(.18,6.14),
         (-.02,6.06,-.33,6.23,-.48,6.48)),'skin_shadow',.42)
    shape('kemis silhouette',path((-.63,5.98),(-1.10,5.91,-1.24,5.43,-1.01,4.91),
          (-.72,4.53),(-.79,3.85,-1.15,2.62,-1.79,1.09),
          (-1.15,.78,.14,.84,1.01,1.17),(.83,2.19,.37,3.94,.32,4.51),
          (.67,4.88),(.78,5.37,.53,5.75,.23,5.89),
          (-.04,5.60,-.33,5.67,-.63,5.98)),'paper',.050)
    wash('kemis / left wash',path((-.69,4.51),(-.51,3.55,-.93,2.11,-1.49,1.19),
         (-1.69,1.14),(-1.07,2.69,-.89,3.86,-.69,4.51)),'fold',.72)
    wash('kemis / right wash',path((.20,4.48),(.49,3.44,.78,1.97,.82,1.2),
         (.55,1.15),(.37,2.18,.29,3.61,.20,4.48)),'fold_deep',.36)
    wash('kemis / middle light',path((-.18,4.17),(-.08,3.42,-.13,2.09,-.08,1.15),
         (-.63,1.11),(-.30,2.34,-.47,3.22,-.18,4.17)),'white',.80)
    for start,seg,width in [((-.56,3.77),(-.62,3.10,-.94,2.27,-1.17,1.84),.023),
                             ((-.24,3.99),(-.14,3.31,-.38,2.32,-.42,1.74),.018),
                             ((.05,4.01),(.14,3.24,.19,2.51,.16,1.78),.016),
                             ((.32,3.4),(.41,2.95,.56,2.05,.61,1.76),.019)]:
        brush('kemis / long fold',path(start,seg),'fold_deep',width,opacity=.60)
    for i in range(72):
        x,y=RNG.uniform(-.78,.36),RNG.uniform(1.8,3.83)
        brush('kemis / cotton fiber',[(x,y),(x+.006,y+RNG.uniform(.025,.11))],
              'fold',RNG.uniform(.003,.007),opacity=.34)
    tibeb()
    brush('kemis / hem turn',path((-1.72,1.09),(-.96,.87,.19,.91,.94,1.16)),'ink_soft',.017)
    shape('bodice / facing',path((-.59,5.91),(-.30,5.59,-.02,5.56,.25,5.87),
          (.33,5.76),(.02,5.43),(-.02,4.68),(-.24,4.65),(-.23,5.42),(-.68,5.81)),'red',.016)
    brush('bodice / gold neck binding',path((-.57,5.85),(-.27,5.52,-.04,5.50,.25,5.80)),'gold_light',.028)
    for i in range(5):
        y=5.34-i*.126
        diamond('bodice / gold',-.132,y,.064,.051,'gold_light')
        diamond('bodice / green',-.132,y,.025,.025,'green')
    shape('far sleeve',path((.23,5.77),(.60,5.69,.79,5.23,.69,4.91),
          (.45,4.71),(.20,4.98),(.12,5.43,.15,5.63,.23,5.77)),'ivory',.032)
    shape('far cuff',[(.47,4.77),(.73,4.95),(.66,5.10),(.39,4.92)],'red',.018)
    brush('far cuff / thread',[(.45,4.86),(.68,5.01)],'gold_light',.026)
    shape('supporting forearm',path((.54,4.85),(.65,4.57,.67,4.18,.87,4.05),
          (1.20,3.96),(1.43,3.98,1.54,3.95,1.57,3.88),
          (1.41,3.74,1.08,3.72,.91,3.80),(.48,3.96,.37,4.41,.33,4.69),
          (.54,4.85)),'skin',.034)
    # Fine white gauze, with a light border and a naturally drifting free end.
    shape('netela / trailing end',path((-.83,5.95),(-1.18,5.84,-1.40,5.47,-1.39,5.02),
          (-1.35,4.37,-1.36,3.74,-1.69,3.02),(-1.36,3.09),
          (-1.04,3.65,-1.02,4.67,-.76,5.43),(-.83,5.95)),'ivory',.025,.96)
    wash('netela / long fold',path((-1.16,5.60),(-1.27,4.86,-1.07,3.83,-1.54,3.11),
         (-1.36,3.14),(-1.06,3.80,-1.09,4.92,-1.16,5.6)),'fold_deep',.27)
    for dx,col,w in [(0,'red',.025),(-.052,'gold',.016),(.052,'gold',.011)]:
        brush('netela / fine border',path((-1.22+dx,5.53),(-1.42+dx,4.81,-1.10+dx,3.95,-1.56+dx,3.10)),col,w)
    for i in range(10):
        x=-1.57+i*.023
        brush('netela / fringe',[(x,3.08+(x+1.57)*.18),(x-.055,2.99+(x+1.57)*.18)],'paper',.009)
    shape('near sleeve',path((-.88,5.71),(-1.17,5.43,-1.14,4.96,-.96,4.56),
          (-.48,4.55),(-.41,4.99,-.52,5.49,-.69,5.68),(-.88,5.71)),'white',.035)
    wash('sleeve / hollow',path((-1.03,5.29),(-.99,4.97,-.91,4.82,-.67,4.72),
         (-.49,4.64),(-.91,4.59),(-1.05,4.84,-1.09,5.10,-1.03,5.29)),'fold',.6)
    shape('near cuff', [(-1.00,4.75),(-.46,4.81),(-.47,4.55),(-.94,4.49)],'red',.022)
    for dy in (0,.19):
        brush('cuff / selvedge',[(-.94,4.53+dy),(-.48,4.59+dy)],'gold_light',.02)
    for i in range(5):
        x,y=-.91+i*.092,4.625+i*.010
        diamond('cuff / gold weave',x,y,.032,.062,'gold_light')
        diamond('cuff / green weave',x,y,.013,.031,'green')
    shape('netela / shoulder fold',path((-.65,5.97),(-.94,5.98,-1.23,5.77,-1.28,5.51),
          (-1.03,5.32,-.65,5.34,-.35,5.25),(-.05,5.15,.14,4.99,.35,4.86),
          (.55,5.04),(.31,5.36,-.04,5.53,-.27,5.56),
          (-.49,5.63,-.56,5.80,-.65,5.97)),'white',.030)
    wash('netela / folded gauze',path((-1.14,5.49),(-.63,5.36,-.10,5.34,.35,4.94),
         (.46,5.03),(.08,5.50,-.70,5.47,-1.14,5.49)),'fold',.5)
    brush('netela / gold edge',path((-1.23,5.51),(-.74,5.29,-.12,5.44,.39,4.93)),'gold',.017)
    brush('netela / red edge',path((-1.20,5.54),(-.71,5.32,-.10,5.47,.42,4.96)),'red',.009)
    for i in range(17):
        t=i/17
        x,y=-1.12+1.45*t,5.51-.12*t-.35*t*t
        brush('netela / gauze warp',[(x,y),(x-.01,y+.065)],'fold',.006,opacity=.42)
    # A round clay belly, a long neck, a narrow rising spout and an open loop.
    glow(1.21,4.33)
    handle=[(.89+.30*math.cos(t),4.52+.36*math.sin(t))
            for t in [i*math.tau/96 for i in range(96)]]
    brush('jebena / handle',handle,'ink',.105,closed=True)
    brush('jebena / handle rim',path((.88,4.84),(.60,4.89,.53,4.36,.87,4.23)),'clay_light',.021)
    shape('jebena / silhouette',path((1.04,5.30),(1.27,5.30),(1.24,4.91),
          (1.40,4.81),(1.68,4.94,1.78,5.22,1.91,5.28),(1.99,5.22),
          (1.91,4.97,1.75,4.69,1.66,4.49),(1.84,4.17,1.58,3.85,1.24,3.84),
          (.83,3.80,.64,4.16,.79,4.52),(.87,4.74,1.06,4.79,1.06,4.98),
          (1.04,5.30)),'pot',.040)
    wash('jebena / clay wash',path((.98,4.72),(.78,4.42,.84,4.05,1.18,3.95),
         (1.45,3.88,1.64,4.05,1.63,4.22),(1.48,4.03,1.02,4.03,.99,4.39),(.98,4.72)),'clay_light',.49)
    wash('jebena / shoulder wash',path((1.24,4.85),(1.35,4.70,1.56,4.68,1.64,4.49),
         (1.52,4.62,1.34,4.64,1.19,4.65),(1.24,4.85)),'clay',.75)
    oval('jebena / open lip',1.155,5.30,.135,.041,'clay_light',.018)
    oval('jebena / opening',1.155,5.306,.094,.023,'ink')
    brush('jebena / neck rim light',[(1.066,5.13),(1.237,5.13)],'gold',.014,opacity=.6)
    brush('jebena / gold warmth',path((1.49,4.64),(1.76,4.42,1.65,4.11,1.43,4.03)),'gold',.018,opacity=.8)
    brush('jebena / reflected light',path((1.54,4.44),(1.59,4.34,1.57,4.21,1.52,4.16)),'gold_light',.012)
    for i in range(23):
        x,y=RNG.uniform(.93,1.5),RNG.uniform(4.08,4.48)
        brush('jebena / fired clay grain',[(x,y),(x+.01,y+.017)],'clay_light',.008,opacity=.35)
    # The fingers grip the handle; the other hand supports the heavy base.
    shape('near arm',path((-.94,4.51),(-.96,4.23,-.75,3.93,-.43,3.96),
          (-.10,3.95,.24,4.18,.46,4.40),(.53,4.46),(.60,4.49,.67,4.56,.66,4.63),
          (.61,4.67),(.73,4.76,.68,4.87,.61,4.84),(.48,4.77),
          (.37,4.62,.13,4.42,-.10,4.33),(-.31,4.26,-.45,4.32,-.48,4.58),
          (-.94,4.51)),'skin_light',.036)
    wash('near arm / underside',path((-.89,4.42),(-.77,4.09,-.55,4.01,-.35,4.08),
         (.03,4.20,.22,4.33,.41,4.51),(.18,4.20,-.16,3.99,-.43,3.99),
         (-.69,3.95,-.92,4.18,-.89,4.42)),'skin_shadow',.24)
    brush('hand / thumb fold',path((.45,4.49),(.48,4.59,.57,4.70,.63,4.72)),'skin_shadow',.021)
    brush('hand / forefinger',path((.55,4.57),(.59,4.58,.64,4.61,.64,4.64)),'lip',.014)
    brush('hand / knuckle light',path((.51,4.75),(.55,4.77,.58,4.79,.61,4.79)),'skin_gold',.016)
    shape('supporting fingers',path((1.10,3.91),(1.29,3.91,1.49,3.95,1.59,4.02),
          (1.65,4.00,1.59,3.91,1.56,3.89),(1.38,3.80,1.20,3.79,1.11,3.83),
          (1.10,3.91)),'skin_light',.021)
    for i in range(3):
        x=1.21+i*.11
        brush('finger joints',[(x,3.84),(x+.035,3.90)],'skin_shadow',.011)
    # A three-quarter face: an alert, gentle gaze and warm ochre modeling.
    head_objects_before=set(bpy.data.objects)
    shape('face / silhouette',path((-.90,7.52),(-.75,7.96,-.26,8.01,.12,7.88),
          (.47,7.77,.68,7.51,.66,7.23),(.62,7.08,.70,6.98,.77,6.89),
          (.79,6.82,.66,6.78,.61,6.77),(.59,6.53,.34,6.32,.10,6.30),
          (-.23,6.25,-.63,6.40,-.73,6.69),(-.98,6.87,-1.02,7.23,-.90,7.52)),'skin_light',.043)
    wash('face / side plane',path((-.85,7.48),(-.80,7.11,-.67,6.82,-.48,6.64),
         (-.27,6.42,-.03,6.38,.15,6.35),(-.23,6.26,-.62,6.4,-.73,6.69),
         (-.99,6.88,-1.01,7.26,-.85,7.48)),'skin_shadow',.29)
    wash('face / cheek wash',path((-.25,6.91),(-.04,7.00,.27,6.95,.43,6.83),
         (.46,6.72,.34,6.63,.18,6.67),(-.05,6.68,-.20,6.76,-.25,6.91)),'rose',.28)
    wash('face / nose plane',path((.43,7.18),(.41,6.98,.48,6.86,.60,6.80),
         (.70,6.81,.77,6.86,.76,6.89),(.57,6.99,.54,7.12,.53,7.22)),'skin_gold',.38)
    brush('face / jaw warm bounce',path((-.41,6.48),(-.15,6.31,.15,6.30,.37,6.45)),'skin_gold',.024,opacity=.42)
    shape('hair / crown',path((-.98,6.81),(-1.20,7.09,-1.17,7.64,-.91,7.94),
          (-.62,8.27,-.05,8.30,.30,8.10),(.57,7.98,.64,7.74,.57,7.56),
          (.31,7.58,.03,7.82,-.19,7.83),(-.49,7.76,-.64,7.52,-.71,7.25),
          (-.79,7.08),(-.77,6.81),(-.98,6.81)),'hair',.046)
    wash('hair / crown light',path((-.98,7.48),(-.83,7.92,-.33,8.13,.10,8.10),
         (-.08,8.24,-.64,8.23,-.90,7.95),(-1.10,7.71,-1.15,7.23,-.98,7.48)),'hair_warm',.55)
    for i in range(7):
        x=-.53+i*.118
        points=path((x,8.07-.026*i),(x-.25,8.02,-.96+.024*i,7.66,-.98+.026*i,7.15+.054*i))
        brush('hair / cornrow',points,'hair_warm',.026,opacity=.9)
        brush('hair / cornrow edge',[(px-.018,py+.009) for px,py in points],'hair_light',.009,opacity=.47)
        for j in range(8,22,3):
            px,py=points[j]
            brush('hair / cornrow weave',[(px-.013,py+.013),(px+.012,py-.013)],'hair_light',.008,opacity=.55)
    for i in range(5):
        brush('hair / swept forelock',path((-.23+i*.035,7.99+i*.017),
              (-.01,7.98,.28,7.71+i*.025,.50,7.70+i*.022)),'hair_warm',.012+i*.002,opacity=.8)
    brush('hair / flyaway one',path((-.96,7.9),(-1.13,7.98,-1.21,7.77,-1.22,7.66)),'ink_soft',.015)
    brush('hair / flyaway two',path((-.58,8.17),(-.65,8.30,-.45,8.35,-.34,8.27)),'hair_warm',.012)
    oval('ear',-.73,6.94,.162,.223,'skin',.025,angle=.21)
    brush('ear / inner fold',path((-.78,7.055),(-.59,7.13,-.56,6.87,-.72,6.86)),'skin_shadow',.025)
    brush('ear / lower light',path((-.78,6.87),(-.75,6.78,-.65,6.76,-.61,6.84)),'skin_gold',.015)
    oval('earring / hoop',-.66,6.73,.054,.069,'gold',.017)
    oval('earring / center',-.66,6.738,.027,.043,'skin_shadow')
    brush('earring / light',path((-.70,6.75),(-.71,6.69,-.66,6.67,-.63,6.69)),'gold_light',.016)
    # Ecclesiastical almond construction: dark lids, warm whites, restrained glints.
    shape('eye / near almond',path((-.47,7.13),(-.29,7.32,.02,7.34,.23,7.16),
          (.03,6.97,-.27,6.96,-.47,7.13)),'eye',.023)
    oval('eye / near iris',.025,7.145,.100,.139,'ink_soft')
    oval('eye / near pupil',.057,7.143,.061,.105,'ink')
    brush('eye / iris ochre rim',path((-.025,7.06),(.01,7.00,.09,7.02,.11,7.07)),'skin_gold',.013,opacity=.6)
    oval('eye / tiny light',.067,7.201,.018,.021,'paper')
    brush('eye / upper lid',path((-.49,7.13),(-.29,7.35,.03,7.36,.25,7.16)),'ink',.046)
    brush('eye / lid dry brush',path((-.44,7.21),(-.27,7.37,-.05,7.38,.08,7.30)),'lip',.015,opacity=.65)
    shape('eye / far almond',path((.33,7.17),(.42,7.31,.57,7.29,.63,7.19),
          (.57,7.04,.42,7.05,.33,7.17)),'eye',.020)
    oval('eye / far iris',.548,7.177,.049,.097,'ink')
    brush('eye / far upper lid',path((.32,7.17),(.42,7.32,.57,7.31,.64,7.19)),'ink',.031)
    brush('brow / near',path((-.49,7.51),(-.28,7.61,-.04,7.59,.15,7.47)),'ink',.043)
    brush('brow / far',path((.38,7.48),(.45,7.52,.53,7.46,.56,7.42)),'ink',.028)
    brush('nose / nostril',path((.56,6.82),(.60,6.79,.65,6.80,.67,6.83)),'skin_shadow',.019)
    brush('mouth / quiet smile',path((.17,6.64),(.28,6.59,.42,6.60,.50,6.67)),'lip',.027)
    brush('mouth / lower light',path((.26,6.55),(.33,6.53,.39,6.55,.42,6.57)),'skin_gold',.018,opacity=.62)
    brush('face / cheek crease',path((.46,6.72),(.50,6.73,.53,6.72,.54,6.70)),'skin_shadow',.012,opacity=.6)
    braid('near plait',(-.76,6.65),(-.64,5.58),9,.145)
    # A short, childlike neck, with the braids resting against the netela.
    for obj in set(bpy.data.objects)-head_objects_before:
        for vertex in obj.data.vertices:
            vertex.co.y -= .34
    for x,y,r in [(1.87,5.53,.017),(1.67,5.72,.011),(2.00,5.87,.008)]:
        diamond('jebena / drifting gold',x,y,r,r*1.6,'gold_light')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--quality',choices=('test','final'),default='test')
    parser.add_argument('--output-dir',type=Path,default=Path(__file__).resolve().parents[1]/'renders')
    parser.add_argument('--save-blend',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=12 if args.quality=='test' else 32
    scene.cycles.seed=73129
    scene.cycles.use_denoising=False
    scene.cycles.transparent_max_bounces=32
    scene.render.threads_mode='FIXED'
    scene.render.threads=min(4,os.cpu_count() or 1)
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.image_settings.color_depth='8'
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.view_settings.exposure=0
    scene.view_settings.gamma=1
    build_character()
    data=bpy.data.cameras.new('Hero / orthographic side view')
    camera=bpy.data.objects.new(data.name,data)
    bpy.context.collection.objects.link(camera)
    camera.location=(.12,4.12,DEPTH+30)
    camera.rotation_euler=(0,0,0)
    data.type='ORTHO'
    data.ortho_scale=8.40
    scene.camera=camera
    scene.render.resolution_x,scene.render.resolution_y=(384,576) if args.quality=='test' else (2048,3072)
    scene.render.resolution_percentage=100
    args.output_dir.mkdir(parents=True,exist_ok=True)
    destination=args.output_dir/f'hero_{args.quality}.png'
    scene.render.filepath=str(destination)
    if args.save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=str(args.output_dir/'hero.blend'))
    bpy.ops.render.render(write_still=True)
    print(f'JEBENA_RENDER_OK: {destination}')


if __name__=='__main__':
    main()
