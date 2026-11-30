"""
Kontrollboegen der Figuren des Sternfalls (Stufe D1). FV_FIG waehlt die Figur (vesper, zyrr, nexus, cult), FV_SHEET
den Bogen: turn (vier Seiten), one (ganze Figur, FV_POSE, FV_ROT), face, hands (FV_SIDE), sil (Umrisse in Schwarz).
Check sheets of the Starfall figures (stage D1). FV_FIG picks the figure, FV_SHEET the sheet: turn (four sides), one
(full figure), face, hands, sil (black shapes).
"""
import os

import bpy
from mathutils import Vector

from ... import anime as A
from ... import leaders as LD
from ... import lib as L
from ... import poses_starfall as PS
from ... import starfall_figs as SFF

KIND = os.environ.get('FV_SHEET', 'turn')
WHO = os.environ.get('FV_FIG', 'vesper')


def stage(dur=1.0):
    s = L.Shot(dur)
    s.toon.day()
    rot, _sdir = A.sun_rot(140.0, 42.0)
    s.sunlight(rot=tuple(rot))
    L.sky(s, [(-1, 'paper100'), (1, 'paper50')])
    L.ground(s, 'paper100', size=60, sub=2)
    return s


def black(s):
    m = L.flat('ink900', name='sil_black')
    for ob in list(s.sc.objects):
        if ob.type != 'MESH':
            continue
        if ob.name.startswith('ground'):
            bpy.data.objects.remove(ob)
            continue
        for slot in ob.material_slots:
            slot.material = m
    L.sky(s, [(-1, 'white'), (1, 'white')])


def build():
    s = stage()
    pose = os.environ.get('FV_POSE', '')
    pose = getattr(PS, pose) if pose else None
    if WHO == 'cult':
        for i, (rot, ps) in enumerate(((0, PS.CULT_PRAY), (90, PS.CULT_BOW), (180, PS.CULT_UP), (30, PS.CULT_UP))):
            SFF.cultist(s, loc=((i - 1.5) * 1.6, 0, 0), rot=rot, pose=ps, crowd=False)
        s.cam.data.lens = 70
        s.look((0, -12.0, 1.1), (0, 0, 0.75))
        return s
    sp = SFF.FIGS[WHO]
    if KIND in ('turn', 'sil'):
        for i, rot in enumerate((0, 50, 90, 180)):
            SFF.make(s, WHO, loc=((i - 1.5) * 1.6, 0, 0), rot=rot, pose=pose or sp['stand'], t=0.3)
        s.cam.data.lens = 70
        s.look((0, -14.5, 1.15), (0, 0, 1.02))
        if KIND == 'sil':
            black(s)
        return s
    f = SFF.make(s, WHO, rot=float(os.environ.get('FV_ROT', str(sp.get('hero_rot', 0)))), pose=pose or sp['hero'], t=0.3)
    s.cam.data.lens = 85
    if KIND == 'hands':
        tip = f.world('grip' + os.environ.get('FV_SIDE', 'L'))
        s.look(tip + Vector((0.5, -1.9, 0.25)), tip)
    elif KIND == 'face':
        # FV_FACE: Mimik voll eingeblendet, um den Wechsel der Zeichnung zu pruefen / expression fully on, to check the drawing swap
        fc = os.environ.get('FV_FACE', '')
        if fc:
            LD.face_keys(f, sp, [(0.0, fc, 1.0)], step=True)
            f.update(0.3)
        e = f.world('eyes')
        s.look(e + Vector((0.15, -1.9, 0.0)), e + Vector((0, 0, -0.02)))
    else:
        s.cam.data.lens = 60
        s.look((0.4, -8.4, 1.2), (0, 0, 1.2))
    return s
