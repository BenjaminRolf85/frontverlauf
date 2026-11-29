"""
D05 (61-66 s): "Kein Meteor, kein Satellit: ein fremdes Raumschiff." Der Morgen danach: der rauchende Krater, die
hintere Haelfte des Mutterschiffs steht wie eine Kathedrale auf ihrem Rand, die Bruchkante oben gluehen violett, Rauch
steigt wie aus Weihrauchfaessern; winzige Spaeher Verdans am Kraterrand geben den Massstab. Kamera: Totale vom Duenenkamm,
langsames Heranfahren.
D05 (61-66 s): "No meteor, no satellite: an alien ship." The morning after: the smoking crater, the rear half of the
mothership stands on its rim like a cathedral, the break on top glows violet, smoke rises as from censers; tiny scouts
of Verdan on the crater rim give the scale. Camera: wide from the dune crest, a slow push in.
"""
import math
import os

import numpy as np
from mathutils import Vector

from ... import anime as A
from ... import atmo as AT
from ... import lib as L
from ... import scenery as S
from ... import starfall as SF
from ... import world as W

DUR = 5.0
SKY_SCALE = float(os.environ.get('FV_SKY', '1.0'))
SUN = (-52.0, 2.2)       # gemalte Sonne / painted sun
LIGHT = (-96.0, 13.0)    # Lichtbaender von links / band light from the left
H = SF.crater_height


def cam_pos(p):
    x, y = -70.0 + 20.0 * p, -1060.0 + 70.0 * p
    return Vector((x, y, H(x, y) + 14.0 - 1.5 * p))


AIM = Vector((10.0, -60.0, 92.0))


def build():
    s = L.Shot(DUR)
    c = A.cmix
    s.cam.data.lens = 36
    s.cam.data.clip_start, s.cam.data.clip_end = 2.0, 16000.0
    cam0 = cam_pos(0.0)
    s.look(cam0, AIM)
    rot, d = A.sun_rot(*LIGHT)
    s.sunlight(rot=tuple(rot))
    s.toon.set_light(A.lin(c(c('zyrrViolet', 'sky800', 0.45), 'alienSky300', 0.15)), A.lin(c('desert300', 'alienSky300', 0.42) * 0.92),
                     tuple(v * 1.12 for v in A.lin(c('sunDawn', 'paper50', 0.45))[:3]) + (1,))
    s.toon.t1.default_value, s.toon.t2.default_value = 0.08, 0.34
    sky, spec = SF.violet_morning(s, (cam0.x, cam0.y, 0.0), scale=SKY_SCALE)
    cols = SF.morning_cols()
    # Boden in drei Schichten: fern (grob), Mitte mit Krater, nah am Kamm (fein) / ground in three layers
    far_area = (-6000.0, -4000.0, 6000.0, 8000.0)
    S.ground(s, lambda x, y: SF.dunes(x, y) * 0.6 - 2.0, (12000.0, 12000.0), (120, 120), SF.paint_desert(far_area, 2048, H, SUN[0], cols, seed=3, ripples=False, crater=False, name='d05_far'),
             far_area, name='d05_far', loc=(0.0, 2000.0, 0.0))
    mid_area = (-1700.0, -1000.0, 1700.0, 1400.0)
    S.ground(s, H, (3400.0, 2400.0), (340, 240), SF.paint_desert(mid_area, 4096, H, SUN[0], cols, seed=5, ripples=False, name='d05_mid'), mid_area, name='d05_mid', loc=(0.0, 200.0, 0.2))
    near_area = (cam0.x - 260.0, cam0.y - 30.0, cam0.x + 260.0, cam0.y + 230.0)
    S.ground(s, lambda x, y: H(x, y) + 0.4, (520.0, 260.0), (260, 130), SF.paint_desert(near_area, 4096, H, SUN[0], cols, seed=7, ripples=True, crater=False, name='d05_near'),
             near_area, name='d05_near', loc=((near_area[0] + near_area[2]) / 2, (near_area[1] + near_area[3]) / 2, 0.0))
    obs, mats = SF.build_wreck(s, cam0, at=(0.0, 180.0, 0.0), flat_at=(60.0, 330.0, 0.0))
    # Rauch aus der Bruchkante / smoke from the break
    sm_d, sm_m, sm_l = c('xeno600', 'ink800', 0.4), c('zyrrViolet', 'smoke700', 0.5), c('alienSky300', 'sunDawn', 0.45)
    cols_ = []
    for k, (x, rise, wd, wind) in enumerate(((-60.0, 520.0, (18.0, 110.0), (-420.0, 60.0)), (70.0, 460.0, (14.0, 90.0), (-380.0, 40.0)), (-150.0, 300.0, (8.0, 50.0), (-240.0, 20.0)))):
        cols_.append(AT.Column(s, 'd05_col%d' % k, (x, 70.0, 175.0), sm_d, sm_m, sm_l, width=wd, rise=rise, wind=wind, speed=0.03, seed=3 + k, keep=0.4))
    W.haze(s, c('alienSky300', 'zyrrViolet', 0.3), start=180.0, dist=1500.0, amount=0.82, hfloor=0.6, hscale=260.0, ink=0.8)

    def update(t):
        p = L.ease_io(L.clamp(t / DUR))
        pos = cam_pos(p)
        s.look(pos, AIM + Vector((0, 0, -4.0 * p)))
        W.clock(t)
        for cc in cols_:
            cc.update(t)
    s.on(update)
    return s
