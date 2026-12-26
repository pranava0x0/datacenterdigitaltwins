#!/usr/bin/env python3
"""Frozen 2024 proposed design; all quantities/assumptions live in site/noise/evidence JSON.

This local builder preserves the filed two-level generator arrangement visually.
The acoustic solver's effective source heights are separately disclosed in noise.json.
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from twinlib import Twin

S = json.loads((HERE / 'site.json').read_text())
G = json.loads((HERE / 'osm_geom.json').read_text())
N = json.loads((HERE / 'noise.json').read_text())
t = Twin(HERE.name, S['title'], meta=dict(subtitle=S['subtitle'], config=S['config'],
    flythrough=['site', 'roof', 'generators', 'plan']))
d = t.deftype
for key, name, role, color, spec in [
    ('ground', 'Ground', 'site', (.60,.65,.57), 'Flat-ground screening assumption'),
    ('wall', 'Proposed four-story hall', 'structure', (.83,.87,.91), 'Approximate plan rectangle; filed roof elevation'),
    ('fence', 'Approximate parcel envelope', 'site', (.3,.35,.4), 'Bounding rectangle, not surveyed boundary'),
    ('chiller', 'York YVFA0459 design chiller', 'liquid', (.22,.45,.54), '48 proposed; position and drawn enclosure size approximate'),
    ('gen', 'CAT 3516E design generator', 'power', (.88,.70,.19), '44 proposed in 22 stacked pairs; approximate placement'),
    ('xfmr', '100 MVA substation transformer', 'power', (.40,.55,.43), 'Two units in 2-to-make-1 design; drawn envelope approximate'),
    ('roofscreen', 'Filed roof equipment screen', 'structure', (.55,.59,.64), 'Visual only: no acoustic insertion loss credited'),
    ('genframe', 'Stacked generator support frame', 'structure', (.5,.5,.53), 'Schematic structure; not structural engineering'),
    ('home', 'OSM-tagged apartment', 'site', (.84,.66,.42), 'OSM residential tag; incomplete receiver inventory'),
    ('road', 'OpenStreetMap road', 'site', (.43,.45,.47), 'Frozen OSM geometry; approximate width'),
]:
    d(key, name, role, color, confidence='estimate', spec=spec,
      **({'nopick': 1} if key in ('ground','road') else {}))
t.box0('ground', -1100,-.3,-1100,2200,.28,2200)
P=S['buildings'][0]['poly']; x0=min(p[0] for p in P); x1=max(p[0] for p in P)
z0=min(p[1] for p in P); z1=max(p[1] for p in P); h=S['height_m']
for x,z,sx,sz in [(x0,z0,x1-x0,.3),(x0,z1-.3,x1-x0,.3),(x0,z0,.3,z1-z0),(x1-.3,z0,.3,z1-z0)]:
    t.box0('wall',x,0,z,sx,h,sz)
    t.box0('roofscreen',x,h,z,sx,S['roof_screen_top_m']-h,sz)
t.box0('wall',x0,h-.3,z0,x1-x0,.3,z1-z0)
fx0,fz0,fx1,fz1=S['fence']
for x,z,sx,sz in [(fx0,fz0,fx1-fx0,.15),(fx0,fz1,fx1-fx0,.15),(fx0,fz0,.15,fz1-fz0),(fx1,fz0,.15,fz1-fz0)]:
    t.box0('fence',x,0,z,sx,1.7,sz)
# 4 columns x 12 rows approximates the distributed roof array; exact as-built positions unknown.
for i in range(S['roof_units']['count']):
    row,col=divmod(i,4)
    t.box0('chiller',x0+5+col*18,28.7274,z0+5+row*11,14,2.8,3,
           group=f'Proposed chiller {i+1}')
# 10 ft wide x 30 ft long; 29 ft combined pair enclosure height, per final EIR §3.3.2.
for i in range(S['gens'][0]['count']//2):
    z=-73+i*5.8
    t.box0('genframe',37,4.25,z,10,.25,3.2)
    for level in range(2):
        t.box0('gen',37,level*4.4196,z,9.144,4.2,3.048,
               group=f'Proposed generator pair {i+1}, level {level+1}')
for i,p in enumerate(S['transformers']):
    t.box0('xfmr',p['x']-4,0,p['z']-5,8,6,10,group=f'Substation transformer {i+1}')
for road in G['roads']:
    for (ax,az),(bx,bz) in zip(road['pts'],road['pts'][1:]):
        length=math.hypot(bx-ax,bz-az)
        if length>.5 and max(abs(ax),abs(az),abs(bx),abs(bz))<1050:
            t.box('road',(ax+bx)/2,.02,(az+bz)/2,length,.04,6,
                  rot=-math.degrees(math.atan2(bz-az,bx-ax)))
for _,kind,x,z in G['homes']:
    distance=round(math.hypot(max(x0-x,0,x-x1),max(z0-z,0,z-z1)))
    t.box0('home',x-5,0,z-5,10,7,10,group=f'Home 1 ({kind}, {distance} m from the building; tag only)')
t.camera('site',(210,175,-240),(-8,10,0),'Proposed site')
t.camera('roof',(-135,105,-110),(-8,27,0),'Rooftop cooling')
t.camera('generators',(140,55,-50),(42,5,-10),'Two-level backup generator yard')
t.camera('plan',(-5,480,0),(-5,0,1),'Approximate plan')
t.write_all(str(HERE/'out'))
