"""
Kontrollbogen der Stufe H2 (Alvenia, Meridon): FV_SHEET=<volk> zeigt die Spielmodelle, die in der Heimat stehen sollen,
neben einem Soldaten (1,80 m) im Tageslicht (halten sie in der Naehe, wie gross sind sie?); FV_SHEET=<volk>-troops die
'_crowd'-Soldaten in ihren Haltungen im Glied aus der Naehe (Gewehre, Schwerter, Gesichter).
Check sheet of stage H2 (Alvenia, Meridon): FV_SHEET=<people> shows the game models meant to stand in the homeland next
to a soldier (1.80 m) in daylight (do they hold up close, how large are they?); FV_SHEET=<people>-troops the '_crowd'
soldiers in their rank stances close up (rifles, swords, faces).
"""
import os

from ... import anime as A
from ... import leaders as LD
from ... import lib as L
from ... import poses_leaders as PL

SETS = {
    'alvenia': [('tank_alvenia', 0.66), ('reliquary_alvenia', 0.66), ('sunLance_alvenia', 0.66), ('lightWarden_alvenia', 0.66), ('divineSpark_alvenia', 1.0), ('heli_alvenia', 0.66)],
    'meridon': [('destroyer_meridon', 1.0), ('privateer_meridon', 1.0), ('landingBoat_meridon_marine', 1.0), ('submarine_meridon', 1.0), ('battleship_meridon', 1.0)],
}
TROOPS = {
    'alvenia': [('fig_alvenia_paladin_crowd', PL.TROOP_KNEEL), ('fig_alvenia_paladin_crowd', PL.TROOP_SWORD), ('fig_alvenia_warden_crowd', PL.TROOP_ORDER), ('fig_alvenia_warden_crowd', PL.TROOP_EASE)],
    'meridon': [('fig_meridon_sailor_crowd', PL.TROOP_EASE), ('fig_meridon_marine_crowd', PL.TROOP_ORDER), ('fig_meridon_sailor_crowd', PL.TROOP_ORDER), ('fig_meridon_marine_crowd', PL.TROOP_EASE)],
}


def build():
    key = os.environ.get('FV_SHEET', 'alvenia')
    who = key.split('-')[0]
    s = L.Shot(1.0)
    s.toon.day()
    rot, _d = A.sun_rot(140.0, 42.0)
    s.sunlight(rot=tuple(rot))
    L.sky(s, [(-1, 'paper100'), (1, 'paper50')])
    L.ground(s, 'paper100', size=400, sub=2)
    if key.endswith('-troops'):
        for i, (kit, pose) in enumerate(TROOPS[who]):
            LD.soldier(s, kit, pose, loc=(-2.1 + i * 1.4, 0, 0), rot=18 - 10 * i, t=0.3)
        s.cam.data.lens = 60
        s.look((0.0, -8.6, 1.3), (0.0, 0, 0.95))
        return s
    step = 9.0 if who == 'alvenia' else 24.0
    x = -step * (len(SETS[who]) - 1) / 2
    for name, sc in SETS[who]:
        L.model(s, name, loc=(x, 0, 0), rot=-25.0, scale=sc)
        LD.soldier(s, 'fig_%s_%s' % (who, 'paladin' if who == 'alvenia' else 'marine'), PL.TROOP_SWORD if who == 'alvenia' else PL.TROOP_ORDER, loc=(x + step * 0.42, -step * 0.4, 0), rot=10)
        x += step
    s.cam.data.lens = 50
    d = 44.0 if who == 'alvenia' else 120.0
    s.look((2.0, -d, d * 0.2), (2.0, 0, 2.2))
    return s
