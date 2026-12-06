"""
Anime-Schnitt E4a (3 s): die heiligen Berge im Morgenlicht. Die Kamera steht auf der Pilgertreppe unter dem Platz und
steigt wie an einem Kran: neben ihr zieht der Zug der Lichtwaechter mit Bannern die Stufen hinauf, an den Wangen
steht das Spalier der Paladine; ueber der Treppenkante erscheint die Kanzel mit der Hohepriesterin, dahinter der Platz mit den knienden
Bloecken, die Terrassen und die Kathedrale mit der Lichtsaeule des Goettlichen Funkens, die Glockentuerme mit
schwingenden Glocken, Lazarettfluegel, Schneegipfel und Lichtfinger.
Anime cut E4a (3 s): the holy mountains in the morning light. The camera stands on the pilgrims' stair below the square
and rises as on a crane: beside it the procession of light wardens with banners climbs the steps, paladins line the
cheeks; above the stair's crest the pulpit with the high priestess appears, behind it the square with the kneeling
blocks, the terraces and the cathedral with the Divine Spark's pillar of light, the bell towers with swinging bells,
hospital wings, snow peaks and light shafts.

FV_E4_ARMY=0: ohne Heer (schnelle Probe) / without the army (quick test).
"""
import math
import os

from mathutils import Vector

from ... import alvenia as AV
from ... import lib as L
from ... import poses as P
from ... import poses_leaders as PL
from . import e4b

DUR = 3.0
LENS = 30.0
# Kamera: Ort am Anfang, Ort am Ende, Azimut, Neigung Anfang / Ende / camera: start place, end place, azimuth, pitch start / end
CAM0, CAM1 = (5.2, -51.0, -5.2), (7.5, -33.0, 12.5)
AZ, PITCH = -8.0, (7.5, -5.5)
SUN = (118.0, 32.0)
# Entfernungsklassen: nur die naechsten Marschierer in voller Feinheit / distance classes: only the nearest marchers at full fineness
CLASSES = ((11.0, 6.0, None, True), (40.0, 24.0, 0.5, True), (105.0, 76.0, 0.1, True), (1e9, 200.0, 0.035, False))
# Zug auf der Treppe: (x, y der Spitze, Glieder, Rotten) / the procession on the stair: (x, y of the head, ranks, files)
MARCH = [(-2.0, -13.0, 8, 5), (-2.0, -36.5, 9, 5), (-2.0, -63.0, 8, 5)]
# kniende Gruppen auf der Treppe: (x, y des ersten Glieds, Glieder, Rotten, Fahne) / kneeling groups on the stair: (x, y of the first rank, ranks, files, banner)
KNEEL = [(9.4, -30.5, 3, 3, True), (10.2, -16.5, 3, 4, False), (8.6, -44.0, 2, 3, False), (5.4, -37.0, 2, 3, False)]


def aim(pos, az, el, dist=100.0):
    a, e = math.radians(az), math.radians(el)
    return Vector(pos) + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * dist


def build():
    s = L.Shot(DUR)
    s.cam.data.lens = LENS
    s.cam.data.clip_start, s.cam.data.clip_end = 0.8, 14000.0
    cam0, cam1 = Vector(CAM0), Vector(CAM1)
    s.look(cam0, aim(cam0, AZ, PITCH[0]))
    sdir = AV.lights(s, *SUN)
    army = os.environ.get('FV_E4_ARMY', '1') == '1'
    plan = AV.plan(e4b.in_view(cam1, AZ, half=38.0), terraces=(176.0, 256.0))
    plan += [('march', x, y, ranks, files, 0.0, 0.0, 'walk') for x, y, ranks, files in MARCH]
    # kniende Paladine auf der rechten Haelfte der Treppe, zur Kanzel gewandt, mit Fahnentraeger (Stufe H3: die Stufen
    # fuellten die erste Sekunde leer und weiss) / kneeling paladins on the right half of the stair, facing the pulpit,
    # with a standard bearer (stage H3: the steps filled the first second bare and white)
    plan += [('kneelat', x, y, ranks, files, 0.0, AV.M[0], AV.M[1], bn) for x, y, ranks, files, bn in KNEEL]
    # Spalier der Paladine an beiden Wangen der Treppe / paladins lining both cheeks of the stair
    for ya, yb, _za, _zb in AV.FLIGHTS[:3]:
        for sx in (-1, 1):
            plan.append(('line', sx * (AV.STAIR_W - 2.4), (ya + yb) / 2, 17, -90.0 * sx, 'paladin'))
    place = AV.Alvenia(s, cam1, plan=plan, army=army, near=(-44.0, -92.0, 44.0, -4.0), slope=True, classes=CLASSES)
    # die Hohepriesterin auf der Kanzel: dieselbe Haltung wie am Anfang von E4b / the high priestess on the pulpit: the same stance as at the start of E4b
    fig = e4b.priestess(s, pose=PL.VALEN_PRAY)
    fig.layer(P.breathe(1.0, phase=0.1))
    AV.sky(s, cam0)
    AV.finish(s, sdir)

    @s.on
    def update(t):
        fig.update(t)
        place.update(t)
        # Kranfahrt: steigt ueber die Treppenkante und neigt sich zum Platz / crane move: rises above the stair's crest and tilts towards the square
        p = L.ease_io(L.seg(t, -0.35, DUR + 0.45))
        cam = cam0.lerp(cam1, p)
        s.look(cam, aim(cam, AZ + 1.5 * p, L.lerp(PITCH[0], PITCH[1], p)))

    update(0.0)
    return s
