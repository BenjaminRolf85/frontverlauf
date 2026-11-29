"""
Anime-Schnitt E2a (3 s): die Festung der Dravon bei Nacht im Regen, ueber die Schulter des Kommandanten von der Mauer in
den Exerzierhof hinab. Vorn Voss von hinten auf seiner Kanzel (Helm, nasser Mantel, die Haende mit dem Kommandostab auf
dem Ruecken), unter ihm das Faustemblem im Beton und die gelben Kreisboegen, auf denen die Bloecke zur Tribuene gewandt
stehen; eine Kolonne zieht im Gleichschritt vorbei, Banner, Flutlicht, Scheinwerferkegel. Dahinter Kasernen, die
Mauern mit Tuermen und Nebentor, das Bergbaugebirge mit den Lichtern der Gruben. Die Kamera steigt wie an einem Kran
hinter ihm auf und neigt sich in den Hof.
Anime cut E2a (3 s): the Dravon fortress at night in the rain, over the commander's shoulder from the wall down into
the parade yard. In front Voss from behind on his pulpit (helmet, wet coat, the hands with the command baton behind his
back), below him the fist emblem in the concrete and the yellow arcs on which the blocks stand facing the tribune; a
column marches past in step, banners, floodlights, searchlight cones. Behind them barracks, the walls with towers and
the side gate, the mining mountains with the lights of the pits. The camera rises behind him as on a crane and tilts
into the yard.

FV_E2_ARMY=0: ohne Heer (schnelle Probe) / without the army (quick test).
"""
import math
import os

from mathutils import Vector

from ... import dravon as D
from ... import lib as L
from ... import poses as P
from ... import poses_leaders as PL
from . import e2b

DUR = 3.0
LENS = 34.0
# Kamera hinter der linken Schulter des Kommandanten: Ort am Anfang, Hub, Azimut, Neigung Anfang / Ende
# camera behind the commander's left shoulder: start position, rise, azimuth, pitch start / end
CAM = (0.2, 7.5, D.STAND_Z + 2.0)
RISE = 1.3
AZ, PITCH = 208.0, (-4.0, -8.0)
SUN = (236.0, 22.0)


def _arc(r, th, ranks=10, files=14, kit='guard'):
    return D._arc(r, th, ranks, files, kit)


# Bloecke im Suedwesten des Hofs, um das Emblem gestellt / blocks in the yard's south-west, placed around the emblem
PLAN = [
    _arc(50.0, -18, 8, 12, 'rifle'), _arc(54.0, -86, 8, 12, 'guard'),
    _arc(86.0, -24, kit='guard'), _arc(92.0, -8, kit='rifle'),
    _arc(126.0, -84, kit='rifle'), _arc(128.0, -30, kit='guard'), _arc(132.0, -16, kit='rifle'), _arc(136.0, -2, kit='guard'),
    _arc(158.0, -76, kit='guard'), _arc(160.0, -64, kit='rifle'), _arc(162.0, -52, kit='guard'), _arc(166.0, -40, kit='rifle'), _arc(172.0, -27, kit='guard'), _arc(176.0, -14, kit='rifle'),
    _arc(198.0, -80, 10, 16, 'rifle'), _arc(200.0, -70, 10, 16, 'guard'), _arc(202.0, -60, 10, 16, 'rifle'), _arc(206.0, -50, 10, 16, 'guard'), _arc(212.0, -40, 10, 16, 'rifle'),
    _arc(218.0, -30, 10, 16, 'guard'), _arc(224.0, -20, 10, 16, 'rifle'),
    ('march', -20.5, -22.0, 16, 6, 180.0, 0.0), ('march', -20.5, 28.0, 16, 6, 180.0, 0.0),
]
BEAMS = [
    ('south1', D.sweep((-70.0, -96.0), (26.0, 18.0), 13.0, 0.6), dict(alpha=0.17, spread=0.04)),
    ('west0', D.sweep((-176.0, -64.0), (30.0, 30.0), 17.0, 4.0), dict(alpha=0.15, spread=0.04)),
    ('south0', D.sweep((120.0, -700.0), (160.0, 80.0), 23.0, 0.5, z=460.0), dict(alpha=0.13, spread=0.04, spot=False, fade=0.0, reach=0.9)),
    ('south2', D.sweep((-640.0, -560.0), (120.0, 120.0), 27.0, 2.5, z=420.0), dict(alpha=0.12, spread=0.04, spot=False, fade=0.0, reach=0.9)),
]


def aim(pos, az, el, dist=100.0):
    a, e = math.radians(az), math.radians(el)
    return Vector(pos) + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * dist


def build():
    s = L.Shot(DUR)
    s.cam.data.lens = LENS
    s.cam.data.clip_start, s.cam.data.clip_end = 0.8, 12000.0
    cam0 = Vector(CAM)
    s.look(cam0, aim(cam0, AZ, PITCH[0]))
    sdir = D.lights(s, *SUN)
    place = D.Dravon(s, cam0, plan=PLAN, army=os.environ.get('FV_E2_ARMY', '1') == '1', near=(-200.0, -206.0, 0.0, -6.0), beams=BEAMS, rain=1.5)
    # der Kommandant von hinten: dieselbe Haltung und Blickrichtung wie in E2b / the commander from behind: the same stance and facing as in E2b
    fig = e2b.commander(s)
    fig.layer(P.breathe(1.0, phase=0.1))
    fig.layer(P.sway(0.35))
    fig.set_pose(PL.DRAVON_WALL)
    D.sky(s, cam0, turn=AZ + 6.0)   # die Bildmitte (-6 Grad) zeigt in Blickrichtung / the picture's middle (-6 degrees) points along the view
    D.finish(s, sdir, haze=(110.0, 780.0, 0.8))

    @s.on
    def update(t):
        fig.update(t)
        place.update(t)
        # Kranfahrt: steigt hinter der Schulter auf, neigt sich in den Hof / crane move: rises behind the shoulder, tilts into the yard
        p = L.ease_io(L.seg(t, -0.35, DUR + 0.45))
        cam = cam0 + Vector((0, 0, RISE * p)) + Vector((math.sin(math.radians(AZ)), math.cos(math.radians(AZ)), 0)) * (0.5 * p)
        s.look(cam, aim(cam, AZ - 1.0 * p, L.lerp(PITCH[0], PITCH[1], p)))

    update(0.0)
    return s
