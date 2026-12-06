"""
Anime-Schnitt E2b (4 s): Kommandant Voss auf der Tribuene der Kommandomauer, Nacht, Regen. Er steht breitbeinig, die
Haende auf dem Ruecken, den Blick ueber den Hof; dann senkt und dreht er den Kopf zur Kamera. Hinter ihm der Exerzierhof mit den Bloecken in den Lichtkreisen, eine Kolonne im Vorbeimarsch, Mauern, Tor und
das Gebirge; die Scheinwerfer im Ruecken zeichnen seinen Umriss. Halbtotale von unten, gehalten (kaum merkliches
Heranfahren), der Regen faellt.
Anime cut E2b (4 s): Commander Voss on the tribune of the command wall, night, rain. He stands legs apart, hands behind
his back, looking across the yard; then he lowers and turns his head to the camera. Behind him the
parade yard with the blocks in the pools of light, a column marching past, walls, gate and the mountains; the
searchlights behind draw his outline. Medium long shot from below, held (a barely noticeable push), the rain falls.

FV_E2_ARMY=0: ohne Heer (schnelle Probe) / without the army (quick test).
"""
import os

from mathutils import Vector

from ... import dravon as D
from ... import leaders as LD
from ... import lib as L
from ... import poses as P
from ... import poses_leaders as PL

DUR = 4.0
LENS = 62.0
CAM = (-1.75, -6.9, D.STAND_Z + 0.62)
# Blickrichtung der Figur (wie rot der Figur: 0 = nach -y) / the figure's facing (as the figure's rot: 0 = towards -y)
FACING = -20.0
SUN = (22.0, 24.0)
# Kopf zur Kamera: wie DRAVON_WATCH, staerker gesenkt / head to the camera: as DRAVON_WATCH, lowered further
DOWN = {**PL.DRAVON_WALL, 'spine': [-2, 0, 2], 'chest': [-6, 0, 4], 'neck': [8, 0, 13], 'head': [9, -2, 21]}
PLAN = [
    D._arc(70.0, 67, 10, 14, kit='guard'), D._arc(74.0, 47, 10, 14, kit='rifle'),
    D._arc(104.0, 78, 10, 14, kit='rifle'), D._arc(106.0, 63, 10, 14, kit='guard'), D._arc(112.0, 48, 10, 14, kit='rifle'),
    D._arc(142.0, 80, 10, 14, kit='guard'), D._arc(144.0, 69, 10, 14, kit='rifle'), D._arc(148.0, 58, 10, 14, kit='guard'), D._arc(154.0, 47, 10, 14, kit='rifle'),
    D._arc(186.0, 78, 10, 16, kit='rifle'), D._arc(188.0, 69, 10, 16, kit='guard'), D._arc(192.0, 60, 10, 16, kit='rifle'), D._arc(198.0, 51, 10, 16, kit='guard'),
    D._arc(232.0, 76, 10, 16, kit='guard'), D._arc(234.0, 68, 10, 16, kit='rifle'), D._arc(238.0, 60, 10, 16, kit='guard'),
    ('march', -20.5, 128.0, 18, 6, 180.0, 0.0), ('march', -20.5, 190.0, 18, 6, 180.0, 0.0),
]


# Scheinwerfer: ein Kegel steigt hinter dem Helm in die Wolken (Gegenlicht), ein zweiter gegenlaeufig; zwei streichen fern ueber den Hof
# searchlights: one cone climbs into the clouds behind the helmet (back light), a second the other way; two sweep the yard far off
BEAMS = [
    ('north0', D.sweep((-420.0, 262.0), (46.0, 30.0), 21.0, 0.6, z=222.0), dict(alpha=0.2, spread=0.04, spot=False, fade=0.0, reach=0.92)),
    ('gate1', D.sweep((240.0, 520.0), (120.0, 60.0), 27.0, 2.2, z=420.0), dict(alpha=0.13, spread=0.04, spot=False, fade=0.0, reach=0.9)),
    ('gate0', D.sweep((-150.0, 236.0), (36.0, 26.0), 15.0, 4.0), dict(alpha=0.15, spread=0.04)),
    ('west1', D.sweep((-224.0, 150.0), (30.0, 40.0), 19.0, 1.0), dict(alpha=0.14, spread=0.04)),
]


def commander(s, pose=None, facing=FACING):
    """Voss auf der Tribuene / Voss on the tribune"""
    return LD.make(s, 'dravon', loc=(D.M[0], D.M[1], D.STAND_Z), rot=facing, pose=pose or PL.DRAVON_WALL)


def build():
    s = L.Shot(DUR)
    s.cam.data.lens = LENS
    s.cam.data.clip_start, s.cam.data.clip_end = 0.6, 12000.0
    cam0 = Vector(CAM)
    aim0 = Vector((D.M[0] + 0.1, D.M[1], D.STAND_Z + 0.95))
    s.look(cam0, aim0)
    sdir = D.lights(s, *SUN)
    place = D.Dravon(s, cam0, plan=PLAN, army=os.environ.get('FV_E2_ARMY', '1') == '1', near=(-196.0, 60.0, -6.0, 250.0), beams=BEAMS)
    fig = commander(s)
    fig.track([(0.0, PL.DRAVON_WALL), (1.3, PL.DRAVON_WALL), (2.5, DOWN, L.ease_io), (DUR, DOWN)])
    fig.layer(P.breathe(1.0, phase=0.1))
    fig.layer(P.sway(0.35))
    sp = LD.LEADERS['dravon']
    LD.face_keys(fig, sp, LD.blink(0.7))
    fig.update(0.0)
    puffs = D.Breath(s, fig)
    D.sky(s, cam0)
    D.finish(s, sdir)

    @s.on
    def update(t):
        fig.update(t)
        puffs.update(t)
        place.update(t)
        p = L.ease_io(L.seg(t, 0, DUR))
        s.look(cam0 + (aim0 - cam0).normalized() * (0.45 * p), aim0 + Vector((0, 0, 0.03 * p)))

    update(0.0)
    return s
