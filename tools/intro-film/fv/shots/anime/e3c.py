"""
Anime-Schnitt E3c (1 s): Gross. Kesh blickt am Probenglas vorbei auf uns: die Glaeser der Schutzbrille auf seiner Stirn
leuchten gruen auf (Lichthof und Lichtstreif), ein duennes Laecheln zieht ueber das Gesicht (ueber ein gezeichnetes
Zwischenbild). Hinter den wirren weissen Haaren das Polarlicht und die Sterne; dazu ein kaum merkliches Heranfahren.
Anime cut E3c (1 s): close-up. Kesh looks past the sample vial at us: the lenses of the goggles on his forehead light
up green (halo and streak), a thin smile crosses his face (through a drawn in-between). Behind the wild white hair the
aurora and the stars; with a barely noticeable push-in.
"""
import math

from mathutils import Vector

from ... import leaders as LD
from ... import lib as L
from ... import poses as P
from ... import velkar as V
from . import e3b

DUR = 1.0
# Kamera: Abstand von den Augen, Azimut gegen die Figur (0 = von vorn), Hoehe gegen die Augen
# camera: distance from the eyes, azimuth against the figure (0 = from the front), height against the eyes
CAM = (1.5, -10.0, -0.2)
AURORA = [(-70.0, 40.0, 2400.0, 620.0, 1000.0, 0.8), (-20.0, 85.0, 3200.0, 1300.0, 1200.0, 0.6)]


def build():
    s = L.Shot(DUR)
    s.cam.data.lens = 85
    s.cam.data.clip_start, s.cam.data.clip_end = 0.05, 14000.0
    sdir = V.lights(s, 140.0, 22.0)
    fig = e3b.director(s)
    fig.layer(P.breathe(0.6, phase=0.3))
    sp = LD.LEADERS['velkar']
    head = sp['head']
    LD.face_keys(fig, sp, [(0.0, 'smilehalf', 0.0), (0.42, 'smilehalf', 1.0), (0.54, 'smile', 1.0)], step=True)
    fig.update(0.0)
    eyes = fig.world('eyes')
    a = math.radians(CAM[1])
    cam0 = eyes + Vector((math.sin(a) * CAM[0], -math.cos(a) * CAM[0], CAM[2] - 0.035))
    s.look(cam0, eyes + Vector((0, 0, 0.025)))
    place = V.Velkar(s, cam0, army=False, near=None, aurora=AURORA, snow=0.5)
    lenses = V.lens_points(fig, head)
    g_lens = [V.Glow(s, 'vk_lens%d' % i, V.c('velkarGreen', 'velkarFrost', 0.3), 0.115, alpha=0.6, streak=3.4) for i in range(2)]
    g_vial = V.Glow(s, 'vk_vial', V.c('velkarGreen', 'velkarFrost', 0.2), 0.3, alpha=0.5)
    V.sky(s, cam0)
    V.finish(s, sdir)

    @s.on
    def update(t):
        fig.update(t)
        place.update(t)
        k = L.ease_io(L.seg(t, 0.1, 0.5))
        LD.glow(fig, head, k)
        for g, rel in zip(g_lens, lenses):
            g.update(fig.bone_world('head', rel), 0.02 + 0.98 * k + 0.05 * math.sin(t * 40.0) * k)
        g_vial.update(e3b.vial(fig), 0.9 + 0.08 * math.sin(t * 9.0))
        e = fig.world('eyes')
        p = L.ease_out(L.seg(t, 0, DUR))
        s.look(cam0 + (e - cam0).normalized() * (0.05 * p), e + Vector((0, 0, 0.025)))

    update(0.0)
    return s
