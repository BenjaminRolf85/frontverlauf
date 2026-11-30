"""
Anime-Schnitt E3b (4 s): Direktor Kesh auf der Glasbruecke ueber dem Versuchsfeld. Er prueft das Probenglas vor der
Brust, hebt es dann neben den Kopf gegen das Polarlicht und laechelt duenn; die Linke liegt auf dem Handlauf, der
Kittel weht, das Glas und die Brille leuchten gruen auf. Hinter ihm das Versuchsfeld mit den Teslaspulen und ihren
Lichtboegen, Tesla-Panzer, Laeufer, die Bloecke der Soldaten, Oktokopter im Flug; dahinter die Kuppeln, Tuerme und die
schwebende Akademie unter dem Polarlicht. Halbtotale von unten, die Kamera faehrt seitlich.
Anime cut E3b (4 s): Director Kesh on the glass bridge above the test field. He examines the sample vial in front of
his chest, then raises it beside his head against the aurora and smiles thinly; the left hand rests on the handrail,
the coat blows, vial and goggles light up green. Behind him the test field with the Tesla coils and their arcs, Tesla
tanks, walkers, the soldiers' blocks, octocopters in flight; behind them the domes, towers and the floating Academy
under the aurora. Medium long shot from below, the camera tracks sideways.

FV_E3_ARMY=0: ohne Heer (schnelle Probe) / without the army (quick test).
"""
import math
import os

from mathutils import Vector

from ... import leaders as LD
from ... import lib as L
from ... import poses as P
from ... import poses_leaders as PL
from ... import velkar as V

DUR = 4.0
LENS = 62.0
FACING = 16.0
# Kamera: Anfang und Ende der Seitfahrt (vor dem Gelaender, knapp ueber der Lauffläche) / camera: start and end of the lateral track (in front of the rail, just above the deck)
CAM0, CAM1 = (2.35, -7.25, V.BR_H + 0.85), (0.75, -7.15, V.BR_H + 0.85)
SUN = (150.0, 30.0)


def director(s, pose=None, facing=FACING):
    """Kesh auf der Bruecke / Kesh on the bridge"""
    return LD.make(s, 'velkar', loc=(0.0, 0.0, V.BR_H), rot=facing, pose=pose or PL.KESH_BRIDGE)


def vial(fig):
    """Mitte der leuchtenden Probe im Glas der Rechten / centre of the glowing sample in the right hand's vial"""
    return fig.bone_world('handR', (0.04, -0.1, 0.045))


def build():
    s = L.Shot(DUR)
    s.cam.data.lens = LENS
    s.cam.data.clip_start, s.cam.data.clip_end = 0.6, 14000.0
    cam0, cam1 = Vector(CAM0), Vector(CAM1)
    aim0 = Vector((-0.12, 0.0, V.BR_H + 0.99))
    s.look(cam0, aim0)
    sdir = V.lights(s, *SUN)
    place = V.Velkar(s, cam0, army=os.environ.get('FV_E3_ARMY', '1') == '1', near=(-110.0, 40.0, 50.0, 200.0))
    fig = director(s)
    fig.track([(0.0, PL.KESH_STUDY), (0.7, PL.KESH_STUDY), (1.8, PL.KESH_BRIDGE, L.ease_io), (DUR, PL.KESH_BRIDGE)])
    fig.layer(P.breathe(1.0, phase=0.1))
    fig.layer(P.sway(0.5))
    sp = LD.LEADERS['velkar']
    head = sp['head']
    LD.face_keys(fig, sp, LD.blink(0.45) + [(2.2, 'smile', 0.0), (2.5, 'smile', 1.0)])
    fig.update(0.0)
    lenses = V.lens_points(fig, head)
    g_lens = [V.Glow(s, 'vk_lens%d' % i, V.c('velkarGreen', 'velkarFrost', 0.3), 0.11, alpha=0.5, streak=3.2) for i in range(2)]
    g_vial = V.Glow(s, 'vk_vial', V.c('velkarGreen', 'velkarFrost', 0.2), 0.3, alpha=0.5)
    V.sky(s, cam0)
    V.finish(s, sdir)

    @s.on
    def update(t):
        fig.update(t)
        place.update(t)
        p = L.ease_io(L.seg(t, 0, DUR))
        s.look(cam0.lerp(cam1, p), aim0)
        # das Glas pulst, die Brille leuchtet auf, wenn er es hebt / the vial pulses, the goggles light up as he raises it
        k = L.ease_io(L.seg(t, 2.0, 2.8))
        LD.glow(fig, head, 0.25 + 0.75 * k)
        for g, rel in zip(g_lens, lenses):
            g.update(fig.bone_world('head', rel), 0.02 + 0.98 * k)
        g_vial.update(vial(fig), 0.62 + 0.3 * L.ease_io(L.seg(t, 1.0, 2.0)) + 0.08 * math.sin(t * 9.0))

    update(0.0)
    return s
