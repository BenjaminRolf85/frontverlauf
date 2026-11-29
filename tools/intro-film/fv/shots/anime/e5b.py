"""
Anime-Schnitt E5b (4 s): Admiralin Nerezza auf der Signalplattform der Brueckennock ihres Flaggschiffs, goldener
Spaetnachmittag im Passat. Die Kamera steht vor der Nock ueber dem Wasser und blickt achteraus: links zieht die
Bordwand des Schlachtschiffs in die Tiefe (Brueckenturm, Schornsteine mit Rauchfahnen, Matrosen an der Reling, die
achteren Tuerme, die Flagge an der Gaffel), rechts das Hafenbecken mit Zerstoerern, einem Kaperschiff und Landungsbooten,
dahinter Meridon mit der Bank: die Admiralin verlaesst ihre Stadt. Sie hat das Fernrohr am Auge, setzt es ab und stemmt
die Faust in die Huefte, ein duennes Laecheln; Mantel, Zopf und Hutfeder wehen. Halbtotale, leicht von unten, die
Kamera faehrt langsam seitlich.
Anime cut E5b (4 s): Admiral Nerezza on the signal platform of her flagship's bridge wing, a golden late afternoon in
the trade wind. The camera stands forward of the wing above the water and looks aft: on the left the battleship's side
recedes into the depth (bridge tower, funnels with smoke trails, sailors manning the rail, the after turrets, the
ensign at the gaff), on the right the harbour basin with destroyers, a privateer and landing boats, behind them Meridon
with the bank: the admiral leaves her city. She has the telescope at her eye, lowers it and plants her fist on her
hip, a thin smile; coat, braid and hat feather blow. Medium long shot, slightly from below, the camera tracks slowly
sideways.
"""
import math
import os

import numpy as np
from mathutils import Matrix, Vector

from ... import leaders as LD
from ... import lib as L
from ... import meridon_now as MN
from ... import poses as P
from ... import poses_leaders as PL
from ... import troops as T

DUR = 4.0
LENS = 58.0
# Kurs des Flaggschiffs (Azimut, 0 = +y): es laeuft aus, das Heck zur Stadt / the flagship's course: it sails out, its stern towards the city
COURSE = float(os.environ.get('FV_E5_COURSE', '189'))
WING = 1                                   # Backbordnock / port wing
# Kamera im Schiffsrahmen (Bug +x, Backbord +y): vor der Nock, aussenbords, knapp ueber Augenhoehe der Fuesse
# camera in the ship's frame (bow +x, port +y): forward of the wing, outboard, just above the soles
# Stufe H3: einen Meter ueber der Plattform und sieben Grad nach innen gedreht, damit Schornstein, Luefter, Grossmast und
# die Mannschaft an der Reling ins Bild kommen; der Kurs dreht mit, damit die Bank hinter ihr bleibt
# stage H3: one metre above the platform and turned seven degrees inboard so that funnel, ventilators, mainmast and the
# crew at the rail come into the picture; the course turns with it so the bank stays behind her
_CAM = [float(v) for v in os.environ.get('FV_E5_CAM', '29.0,18.2,1.0').split(',')]
CAM_S = (_CAM[0], _CAM[1], MN.WING_Z + _CAM[2])
# Blickrichtung: so viele Grad von achteraus nach innen (die Bordwand fluchtet zur Bildmitte) / view: this many degrees inboard of dead astern
VIEW_IN = float(os.environ.get('FV_E5_VIEW', '7.0'))
AIM_Z = float(os.environ.get('FV_E5_AIMZ', '1.2'))
CAM_W = (2.0, -556.0)                      # wo die Kamera in der Welt steht / where the camera stands in the world
STAND_S = (20.7, MN.WING_END - 1.25, MN.WING_Z)
SUN = (-128.0, 24.0)
# Blickrichtung der Figur gegen die Kamera (0 = zur Kamera) / the figure's facing against the camera (0 = towards the camera)
FACING_OFF = -14.0


def frame():
    """Schiffsrahmen -> Welt: (Matrix, Ort des Schiffs) / ship frame -> world: (matrix, the ship's place)"""
    a = math.radians(COURSE)
    th = math.atan2(math.cos(a), math.sin(a))
    R = Matrix.Rotation(th, 3, 'Z')
    cw = R @ Vector(CAM_S)
    ship = Vector((CAM_W[0] - cw.x, CAM_W[1] - cw.y, 0.0))
    return R, ship


def to_world(p):
    R, ship = frame()
    return ship + R @ Vector(p)


def stand():
    """Standort der Admiralin auf der Plattform (Welt) / the admiral's place on the platform (world)"""
    return to_world(STAND_S)


def facing():
    """Drehung der Figur (0 = Blick nach -y), zur Kamera gewandt / the figure's rotation (0 = facing -y), turned to the camera"""
    st, cam = stand(), to_world(CAM_S)
    d = cam - st
    # rot 0 blickt nach -y; Azimut der Kamera vom Stand aus / rot 0 faces -y; azimuth of the camera seen from the stand
    return math.degrees(math.atan2(d.x, -d.y)) + FACING_OFF


def fleet():
    R, ship = frame()
    # die Flotte rechts der Bordwand ueber dem offenen Becken (Azimut 5 bis 18 Grad von der Kamera) / the fleet right of the ship's side over the open basin
    out = 200.0
    return [
        ('flagship', 'flagship', tuple(ship), COURSE, 0.0, {'bob': 0.0, 'wake': False, 'flag': 0, 'wind': tuple((R @ Vector((-90.0, 6.0, 0.0)))[:2]), 'rise': 12.0, 'smoke_k': 0.55}),
        ('destroyer', 'dd1', (55.0, -180.0, 0.0), 252.0, 6.0),
        ('destroyer', 'dd2', (84.0, -404.0, 0.0), out, 6.0),
        ('privateer', 'pv1', (54.0, -311.0, 0.0), out + 6.0, 3.2),
        ('privateer', 'pv2', (145.0, -56.0, 0.0), out + 4.0, 2.8, {'length': 46.0}),
        # keine Landungsboote: hinter der Plattform ragten nur ihre Flaggen ins Bild / no landing boats: behind the platform only their flags showed
    ]


def admiral(s, pose=None, rot=None):
    """Nerezza auf der Signalplattform / Nerezza on the signal platform"""
    return LD.make(s, 'meridon', loc=tuple(stand()), rot=facing() if rot is None else rot, pose=pose or PL.NEREZZA_DECK)


def crew(s, cam, place):
    """
    Matrosen und Marineinfanterie an der Backbordreling des Flaggschiffs (eine Reihe, Blick nach aussen) und ein Block
    Marineinfanterie auf dem Achterdeck. Boden = Deckshoehe aus den Spanten des Rumpfs.
    Sailors and marines manning the flagship's port rail (one row, facing outboard) and a block of marines on the
    quarterdeck. Ground = deck height from the hull's stations.
    """
    R, ship = frame()
    st = place.ships[0].info['st']
    xs = np.array([p[0] for p in st])
    zs = np.array([p[2] for p in st])
    Ri = R.transposed()

    def deck(x, y):
        q = Ri @ (Vector((x, y, 0.0)) - ship)
        return float(np.interp(q.x, xs, zs))
    ranks = T.Ranks(s, cam, ground=deck, seed=21, atlas='fig-meridon-army', banner='fig_meridon_banner', banner_h=3.2)
    # Reling auf dem Gang neben dem Schutzdeck: von achtern des Brueckenturms bis zu den achteren Tuermen
    # the rail on the gangway beside the shelter deck: from abaft the bridge tower to the after turrets
    for x0, x1, kit in ((10.0, -28.0, 'fig_meridon_sailor_crowd'), (-36.0, -80.0, 'fig_meridon_marine_crowd')):
        mid = to_world(((x0 + x1) / 2, WING * 11.3, 0.0))
        n = int(abs(x1 - x0) / 1.25)
        ranks.block(kit, (mid.x, mid.y), (COURSE - 90.0 * WING) % 360.0, 1, n, gap=(1.3, 1.25), jitter=0.03,
                    mix=('fig_meridon_marine_crowd', 0.15) if 'sailor' in kit else None)
    # Block Marineinfanterie achtern, Blick zur Seite / a block of marines aft, facing the side
    q = to_world((-70.0, WING * 4.0, 0.0))
    ranks.block('fig_meridon_marine_crowd', (q.x, q.y), (COURSE - 90.0 * WING) % 360.0, 4, 9, gap=(1.4, 1.2), officer='fig_meridon_sailor_crowd', banner=True)
    return ranks


def build():
    s = L.Shot(DUR)
    s.cam.data.lens = LENS
    s.cam.data.clip_start, s.cam.data.clip_end = 0.6, 16000.0
    st = stand()
    cam0 = to_world(CAM_S)
    R, _ship = frame()
    side = R @ Vector((-0.55, 0.62, 0.0))
    cam1 = cam0 + side * 0.45
    v = math.radians(VIEW_IN)
    aim0 = to_world((CAM_S[0] - 9.0 * math.cos(v), CAM_S[1] - 9.0 * math.sin(v), st.z + AIM_Z))
    s.look(cam0, aim0)
    sdir = MN.lights(s, *SUN)
    place = MN.MeridonNow(s, cam0, fleet=fleet(), wing=WING)
    # die Matrosen an der Reling: aus der hoeheren Kamera (Stufe H3) neben ihr in der Tiefe sichtbar / the sailors at the rail: from the higher camera (stage H3) visible in depth beside her
    army = crew(s, cam0, place) if os.environ.get('FV_E5_CREW', '1') == '1' else None
    fig = admiral(s)
    fig.track([(0.0, PL.NEREZZA_SPY), (0.8, PL.NEREZZA_SPY), (2.0, PL.NEREZZA_DECK, L.ease_io), (DUR, PL.NEREZZA_DECK)])
    fig.layer(P.breathe(1.0, phase=0.1))
    fig.layer(P.sway(0.5))
    sp = LD.LEADERS['meridon']
    LD.face_keys(fig, sp, LD.blink(1.55) + [(2.5, 'smirk', 0.0), (2.8, 'smirk', 1.0)])
    fig.update(0.0)
    view = math.degrees(math.atan2(aim0.x - cam0.x, aim0.y - cam0.y))
    MN.sky(s, cam0, az=(view - 40.0, view + 40.0))
    MN.finish(s, sdir)

    @s.on
    def update(t):
        fig.update(t)
        place.update(t)
        if army is not None:
            army.update(t)
        p = L.ease_io(L.seg(t, 0, DUR))
        s.look(cam0.lerp(cam1, p), aim0)

    update(0.0)
    return s
