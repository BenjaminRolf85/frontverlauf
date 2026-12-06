"""
Kontrollbogen der Stufe H1: Spielmodelle, die in den Heimaten stehen sollen, neben einem Soldaten (1,80 m) im Tageslicht:
halten sie in der Naehe, wie gross sind sie? FV_SHEET=velkar | dravon.
Check sheet of stage H1: game models meant to stand in the homelands, next to a soldier (1.80 m) in daylight: do they
hold up close, how large are they? FV_SHEET=velkar | dravon.
"""
import os

from ... import anime as A
from ... import leaders as LD
from ... import lib as L
from ... import poses_leaders as PL

SETS = {
    'velkar': [('teslaTank_velkar', 0.66), ('protoWalker_velkar', 1.0), ('octocopter_velkar', 0.5), ('academy_air', 1.0), ('bunker_velkar', 1.0)],
    'dravon': [('tank_dravon', 0.66), ('mineLayer_dravon', 0.66), ('artillery_dravon', 0.66), ('bunker_dravon', 1.0), ('barracks_dravon', 1.0)],
}


def build():
    who = os.environ.get('FV_SHEET', 'velkar')
    s = L.Shot(1.0)
    s.toon.day()
    rot, _d = A.sun_rot(140.0, 42.0)
    s.sunlight(rot=tuple(rot))
    L.sky(s, [(-1, 'paper100'), (1, 'paper50')])
    L.ground(s, 'paper100', size=200, sub=2)
    x = -16.0
    for name, sc in SETS[who]:
        L.model(s, name, loc=(x, 0, 0), rot=-25.0, scale=sc)
        LD.soldier(s, 'fig_%s_%s' % (who, 'trooper' if who == 'velkar' else 'guard'), PL.TROOP_EASE, loc=(x + 4.5, -3.0, 0), rot=10)
        x += 9.0
    s.cam.data.lens = 50
    s.look((2.0, -44.0, 9.0), (2.0, 0, 2.2))
    return s
