"""
Boegen und Proben der vier weiteren Anfuehrer (Anime-Schnitt, Stufe B1). FV_LEADER waehlt die Figur, FV_SHEET den Bogen:
  turn      von vier Seiten (Grundstellung)
  one       ganze Figur (FV_POSE = Name aus fv/poses_leaders.py oder fv/poses.py, FV_ROT = Drehung)
  half, face, hands (FV_SIDE = L / R): Nahansichten fuer die 1:1-Kontrolle
  hero      Heldenpose im Licht des Films vor einfachem Hintergrund in den Farben der Fraktion
  close     Nahaufnahme nach dem Drehbuch (FV_CLOSE = face erzwingt das Gesicht)
  motion    Bewegungsprobe (3,5 s): Geste, Kopfdrehung, Atmen, Tuch, Mimik
  soldiers  die Soldaten des Volkes, Banner, daneben der Anfuehrer (Massstab)
  lineup    alle fuenf Anfuehrer in wahrem Massstab; sil = dieselben als schwarze Umrisse
  ref       Modelle des Spiels zum Vergleich (FV_REF = Namen)
Sheets and proofs of the four further leaders (anime cut, stage B1). FV_LEADER picks the figure, FV_SHEET the sheet:
  turn      from four sides (at ease)
  one       full figure (FV_POSE = name from fv/poses_leaders.py or fv/poses.py, FV_ROT = rotation)
  half, face, hands (FV_SIDE = L / R): close views for the 1:1 check
  hero      hero pose in the film's light on a simple backdrop in the faction's colours
  close     close-up as in the script (FV_CLOSE = face forces the face)
  motion    motion proof (3.5 s): gesture, head turn, breathing, cloth, expression
  soldiers  the people's soldiers, banner, the leader beside them (scale)
  lineup    all five leaders at true scale; sil = the same as black shapes
  ref       the game's models for comparison (FV_REF = names)
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

from ... import anime as A
from ... import figure as F
from ... import korvat as K
from ... import leaders as LD
from ... import lib as L
from ... import poses as P
from ... import poses_leaders as PL

KIND = os.environ.get('FV_SHEET', 'turn')
WHO = os.environ.get('FV_LEADER', 'dravon')
DUR = 3.5


def pose_named(name):
    return getattr(PL, name, None) or getattr(P, name)


def stage(dur=1.0):
    s = L.Shot(dur)
    s.toon.day()
    rot, _sdir = A.sun_rot(140.0, 42.0)
    s.sunlight(rot=tuple(rot))
    L.sky(s, [(-1, 'paper100'), (1, 'paper50')])
    L.ground(s, 'paper100', size=60, sub=2)
    return s


def blocks(s, fig, seed=3):
    """Fels unter einem hoeher stehenden Fuss / rock under a foot standing higher"""
    for side in 'LR':
        p = fig.world('ball' + side)
        if p.z > 0.12:
            c = (p + fig.world('heel' + side)) * 0.5
            K.facet_rock(s, (c.x, c.y, c.z - 0.78 * (c.z / 0.78 + 0.1)), (0.5, 0.42, c.z / 0.78 + 0.1), A.lin(A.cmix('rock400', 'khaki500', 0.3)), seed=seed, px=2.0)


def build():
    if KIND == 'ref':
        s = stage()
        names = [n for n in os.environ.get('FV_REF', 'infantry_dravon').split(',') if n]
        gap = float(os.environ.get('FV_GAP', '5'))
        for i, n in enumerate(names):
            L.unit(s, n, loc=((i - (len(names) - 1) / 2) * gap, 0, 0), rot=float(os.environ.get('FV_ROT', '20')), scale=1.6)
        s.cam.data.lens = 60
        d = float(os.environ.get('FV_DIST', '30'))
        s.look((0, -d, d * 0.22), (0, 0, float(os.environ.get('FV_AIM', '1.6'))))
        return s
    if KIND in ('lineup', 'sil'):
        return lineup(KIND == 'sil')
    if KIND in ('hero', 'close', 'motion'):
        return LD.STAGES[WHO](KIND)
    if KIND == 'soldiers':
        return LD.SOLDIERS[WHO]()
    sp = LD.LEADERS[WHO]
    if KIND == 'turn':
        s = stage()
        for i, rot in enumerate((0, 50, 90, 180)):
            LD.make(s, WHO, loc=((i - 1.5) * 1.5, 0, 0), rot=rot, pose=sp['stand'], t=0.3)
        s.cam.data.lens = 70
        s.look((0, -13.5, 1.15), (0, 0, 1.02))
        return s
    s = stage()
    name = os.environ.get('FV_POSE', '')
    f = LD.make(s, WHO, rot=float(os.environ.get('FV_ROT', str(sp.get('hero_rot', 12)))), pose=pose_named(name) if name else sp['hero'], t=float(os.environ.get('FV_T', '0.3')))
    blocks(s, f)
    s.cam.data.lens = 85
    if KIND == 'hands':
        tip = f.world('grip' + os.environ.get('FV_SIDE', 'L'))
        s.look(tip + Vector((0.5, -1.9, 0.25)), tip)
    elif KIND == 'face':
        e = f.world('eyes')
        s.look(e + Vector((0.15, -1.9, 0.0)), e + Vector((0, 0, -0.02)))
    elif KIND == 'one':
        s.cam.data.lens = 70
        s.look((0.4, -7.6, 1.2), (0, 0, 1.04))
    else:
        e = f.world('eyes')
        s.look(e + Vector((0.6, -5.2, -0.3)), e + Vector((0, 0, -0.55)))
    return s


def lineup(black):
    """Alle fuenf Anfuehrer nebeneinander in wahrem Massstab; black: als schwarze Umrisse / all five leaders side by side at true scale; black: as black shapes"""
    s = stage()
    order = [k for k in ('korvat', 'dravon', 'velkar', 'alvenia', 'meridon') if k in LD.LEADERS and all(os.path.exists(L.cache_file('units', p + '.json')) for p in LD.LEADERS[k]['pieces'])]
    n = len(order)
    for i, k in enumerate(order):
        sp = LD.LEADERS[k]
        f = LD.make(s, k, loc=((i - (n - 1) / 2) * 1.75, 0, 0), rot=sp.get('hero_rot', 12), pose=sp['hero'], t=0.3 + i)
        blocks(s, f, seed=3 + i)
    s.cam.data.lens = 70
    s.look((0, -16.8, 1.25), (0, 0, 1.08))
    if black:
        # schwarze Umrisse auf weiss: alle Flaechen schwarz, kein Boden / black shapes on white: every surface black, no ground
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
    return s
