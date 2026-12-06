"""
Anime-Schnitt E4b (4 s): Hohepriesterin Valen auf der Kanzel am Kopf der Pilgertreppe, Morgen. Sie steht mit beiden
Haenden auf dem aufgestuetzten Schwert, den Kopf im Gebet gesenkt; dann hebt sie den Blick zum Himmel. Hinter ihr der
Platz mit den Bloecken der knienden Paladine, die Bannerallee, die Terrassen mit den Lichtwaechtern und die Kathedrale
mit der leuchtenden Rose und der Lichtsaeule des Goettlichen Funkens; links der Lazarettfluegel und ein Glockenturm,
dahinter Schneegipfel und Lichtfinger. Halbtotale von unten, gehalten (kaum merkliches Heranfahren).
Anime cut E4b (4 s): High Priestess Valen on the pulpit at the head of the pilgrims' stair, morning. She stands with
both hands on the planted sword, her head bowed in prayer; then she raises her eyes to the sky. Behind her the square
with the blocks of kneeling paladins, the banner avenue, the terraces with the light wardens and the cathedral with the
glowing rose and the Divine Spark's pillar of light; on the left the hospital wing and a bell tower, behind them snow
peaks and light shafts. Medium long shot from below, held (a barely noticeable push).

FV_E4_ARMY=0: ohne Heer (schnelle Probe) / without the army (quick test).
"""
import math
import os

from mathutils import Vector

from ... import alvenia as AV
from ... import leaders as LD
from ... import lib as L
from ... import poses as P
from ... import poses_leaders as PL

DUR = 4.0
LENS = 62.0
CAM = (1.3, -7.4, AV.STAND_Z + 0.8)
# Blickrichtung der Kamera (Azimut): die Kathedrale steht rechts von der Figur / the camera's view azimuth: the cathedral stands to the figure's right
VIEW_AZ = -6.0
# Drehung der Figur (0 = Blick nach -y): der Kamera zugewandt, die Brust leicht zur Bildmitte
# the figure's rotation (0 = facing -y): turned to the camera, the chest slightly towards the picture's middle
FACING = 24.0
SUN = (118.0, 32.0)


def in_view(cam, az, half=19.5, near=0.0):
    """Filter fuer plan(): nur Bloecke im Bildwinkel / filter for plan(): only blocks inside the field of view"""
    def view(x, y):
        d = math.hypot(x - cam[0], y - cam[1])
        a = math.degrees(math.atan2(x - cam[0], y - cam[1])) - az
        return d > near and abs((a + 180.0) % 360.0 - 180.0) < half + math.degrees(math.atan2(9.0, d))
    return view


def priestess(s, pose=None, facing=FACING):
    """Valen auf der Kanzel / Valen on the pulpit"""
    return LD.make(s, 'alvenia', loc=(AV.M[0], AV.M[1], AV.STAND_Z), rot=facing, pose=pose or PL.VALEN_VIGIL)


def build():
    s = L.Shot(DUR)
    s.cam.data.lens = LENS
    s.cam.data.clip_start, s.cam.data.clip_end = 0.6, 14000.0
    cam0 = Vector(CAM)
    a = math.radians(VIEW_AZ)
    aim0 = cam0 + Vector((math.sin(a), math.cos(a), 0.0)) * 7.5
    aim0.z = AV.STAND_Z + 1.02
    s.look(cam0, aim0)
    sdir = AV.lights(s, *SUN)
    army = os.environ.get('FV_E4_ARMY', '1') == '1'
    place = AV.Alvenia(s, cam0, plan=AV.plan(in_view(cam0, VIEW_AZ)), army=army, near=(-70.0, 30.0, 50.0, 150.0))
    fig = priestess(s)
    fig.track([(0.0, PL.VALEN_PRAY), (1.0, PL.VALEN_PRAY), (2.3, PL.VALEN_VIGIL, L.ease_io), (DUR, PL.VALEN_VIGIL)])
    fig.layer(P.breathe(1.0, phase=0.1))
    sp = LD.LEADERS['alvenia']
    # die Augen sind im Gebet geschlossen und oeffnen sich mit dem Aufblick / the eyes are closed in prayer and open as she looks up
    LD.face_keys(fig, sp, [(0.0, 'blink', 1.0), (1.45, 'blink', 1.0), (1.6, 'blink', 0.0)])
    fig.update(0.0)
    AV.sky(s, cam0)
    AV.finish(s, sdir)

    # Heranfahren (Stufe H3): 0,9 m statt 0,4 m, die Neigung so nachgefuehrt, dass die Fuesse (und die Schwertspitze) auf
    # derselben Bildzeile bleiben: die Figur und ihr Gesicht wachsen um gut zehn Prozent nach oben
    # push-in (stage H3): 0.9 m instead of 0.4 m, the tilt followed so that the feet (and the sword tip) stay on the same
    # picture row: the figure and her face grow by a good ten percent upwards
    feet = Vector((AV.M[0], AV.M[1], AV.STAND_Z))
    flat = (aim0 - cam0)
    flat.z = 0.0
    fdir = flat.normalized()
    th0 = math.atan2(aim0.z - cam0.z, flat.length)

    def feet_angle(c):
        d = feet - c
        return math.atan2(d.z, math.hypot(d.x, d.y))
    off = feet_angle(cam0) - th0
    PUSH = float(os.environ.get('FV_E4B_PUSH', '0.9'))

    @s.on
    def update(t):
        fig.update(t)
        place.update(t)
        p = L.ease_io(L.seg(t, 0, DUR))
        c = cam0 + fdir * (PUSH * p)
        th = feet_angle(c) - off
        s.look(c, c + fdir * (7.5 * math.cos(th)) + Vector((0, 0, 7.5 * math.sin(th))))

    update(0.0)
    return s
