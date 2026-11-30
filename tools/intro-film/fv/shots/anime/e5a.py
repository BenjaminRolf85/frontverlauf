"""
Anime-Schnitt E5a (3 s): Meridon heute, die Flotte laeuft aus. Die Kamera faehrt tief ueber das Hafenbecken: das
Flaggschiff zieht mit Bugwelle und Rauchfahne an ihr vorbei nach links zum offenen Meer, hinter ihm die Zerstoerer in
Kiellinie, Kaperschiffe unter Segeln, Landungsboote; dahinter die Stadt des Filmanfangs im goldenen Nachmittagslicht:
die Bank mit der Kuppel und den Bannern der Liga, die Werft mit dem Portalkran, Kraene mit Geschuetzrohren, Sperrballone,
Moewen.
Anime cut E5a (3 s): Meridon today, the fleet sails out. The camera travels low across the harbour basin: the flagship
passes it with a bow wave and a smoke trail to the left towards the open sea, behind it the destroyers in line ahead,
privateers under sail, landing boats; behind them the city of the film's opening in the golden afternoon light: the
bank with its dome and the League's banners, the shipyard with the gantry crane, cranes with gun barrels, barrage
balloons, gulls.
"""
import math
import os

import bpy
from mathutils import Vector

from ... import lib as L
from ... import meridon_now as MN
from ... import scenery as S
from ... import world as W

DUR = 3.0
LENS = 34.0
# Kamera: Ort Anfang / Ende, Azimut Anfang / Ende, Neigung / camera: place start / end, azimuth start / end, pitch
CAM0, CAM1 = (-150.0, -520.0, 2.2), (-146.0, -512.0, 3.8)
AZ, PITCH = (34.0, 31.0), (4.6, 4.0)
SUN = (-128.0, 26.0)
BUOY = (-146.7, -498.2, 0.0)
FLEET = [
    ('flagship', 'flagship', (40.0, -370.0, 0.0), -98.0, 6.5, {'bob': 0.08}),
    ('destroyer', 'dd1', (268.0, -292.0, 0.0), -98.0, 6.5),
    ('destroyer', 'dd2', (430.0, -270.0, 0.0), -98.0, 6.5),
    ('destroyer', 'dd3', (30.0, -150.0, 0.0), -94.0, 6.0),
    ('destroyer', 'dd4', (190.0, -130.0, 0.0), -94.0, 6.0),
    ('privateer', 'pv1', (40.0, -120.0, 0.0), -100.0, 3.2),
    ('privateer', 'pv2', (-40.0, -70.0, 0.0), -90.0, 2.6, {'length': 46.0}),
    ('privateer', 'pv3', (330.0, -110.0, 0.0), -92.0, 2.8),
    ('boat', 'lb1', (-60.0, -402.0, 0.0), -100.0, 5.0),
    ('boat', 'lb2', (-96.0, -408.0, 0.0), -100.0, 5.0),
    ('boat', 'lb3', (-74.0, -384.0, 0.0), -100.0, 5.0),
]


def aim(pos, az, el, dist=100.0):
    a, e = math.radians(az), math.radians(el)
    return Vector(pos) + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * dist


def build():
    s = L.Shot(DUR)
    s.cam.data.lens = LENS
    s.cam.data.clip_start, s.cam.data.clip_end = 2.0, 16000.0
    cam0, cam1 = Vector(CAM0), Vector(CAM1)
    s.look(cam0, aim(cam0, AZ[0], PITCH[0]))
    sdir = MN.lights(s, *SUN)
    # Mitte der Fahrt als Bezug fuer Wasser und Tusche (sonst zeigen die Wellenstriche Kreise um den Endpunkt)
    # the middle of the move as reference for water and ink (otherwise the ripple dashes show circles around the end point)
    place = MN.MeridonNow(s, cam0.lerp(cam1, 0.5), fleet=FLEET, wing=1)
    # Fahrwassertonne im Vordergrund links, schaukelt / a channel buoy in the left foreground, rocking
    bm = W.MeshB()
    MN.buoy(bm, 0.0, 0.0)
    buoy = bm.build(s, 'now_buoy', place.mats, ink=None)
    buoy.location = BUOY
    bpy.context.view_layer.update()
    W.add_ink(s, buoy, 1.4, tuple(cam0))
    place.pairs += S.mirror(s, [buoy], stretch=1.35)
    # gezeichnetes Wasser im Vordergrund: Wellenkaemme mit Tal, Ringe um die Tonne (Stufe H3; das untere Drittel war leer)
    # drawn water in the foreground: wave crests with troughs, rings around the buoy (stage H3; the lower third was bare)
    # Kielwellen der Landungsboote, des Flaggschiffs und der Zerstoerer gezeichnet (nach dem Wasser gezeichnet, also sichtbar)
    # drawn wakes of the landing boats, the flagship and the destroyers (drawn after the water, so visible)
    wk = [(sh.ob, sh.info['length'], sh.info['beam']) for sh in place.ships if sh.speed > 0.5 and not sh.ob.name.startswith('pv')]
    drawn = MN.DrawnWater(s, cam0.lerp(cam1, 0.5), (AZ[0] + AZ[1]) / 2, near=4.0, far=90.0, n=int(os.environ.get('FV_E5A_WAVES', '520')), half=36.0, buoy=BUOY, wakes=wk)
    MN.sky(s, cam0, turn=14.0)
    MN.finish(s, sdir)

    @s.on
    def update(t):
        buoy.rotation_euler = (math.sin(t * 1.3) * 0.06, math.sin(t * 0.9 + 1.0) * 0.05, 0.4)
        buoy.location.z = math.sin(t * 1.3 + 0.6) * 0.18
        place.update(t)
        p = L.ease_io(L.seg(t, -0.35, DUR + 0.45))
        cam = cam0.lerp(cam1, p)
        s.look(cam, aim(cam, L.lerp(AZ[0], AZ[1], p), L.lerp(PITCH[0], PITCH[1], p)))
        drawn.update(t, cam)

    update(0.0)
    s.drawn = drawn
    return s
