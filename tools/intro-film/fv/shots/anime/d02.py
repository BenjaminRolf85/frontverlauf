"""
D02 (52-55 s): "Ein greller Blitz zerriss den Himmel." Aufprallbild Weiss (ein Bild), dann Schwarz auf Weiss (ein
Bild), dann der violette Himmel, zerrissen entlang der Bahn des Schiffs, voller Truemmerspuren; das brennende
Mutterschiff faellt schraeg ueber den Himmel, ein Feuerschweif hinter ihm, Speedlines auf das Schiff. Vorn das Lager des
Hirten auf dem Duenenkamm, der Hirte als Umriss. Kamera: Totale von unten, Wackeln nach dem Blitz.
D02 (52-55 s): "A glaring flash tore the sky apart." Impact frame white (one frame), then black on white (one frame),
then the violet sky, torn along the ship's path, full of debris trails; the burning mothership falls slanting across the
sky, a fire trail behind it, speed lines onto the ship. In front the shepherd's camp on the dune crest, the shepherd as
a silhouette. Camera: wide from below, shake after the flash.

Lichtschutz: zwei Blitzbilder in dieser Sekunde, das naechste erst in D04 (drei Sekunden spaeter).
Photosensitivity: two flash frames in this second, the next only in D04 (three seconds later).
"""
import math
import os

import numpy as np
from mathutils import Vector

from ... import anime as A
from ... import atmo as AT
from ... import lib as L
from ... import people as PE
from ... import props as PR
from ... import poses_people as PP
from ... import scenery as S
from ... import starfall as SF
from ... import starfall_fx as FX
from ... import world as W

DUR = 3.0
SKY_SCALE = float(os.environ.get('FV_SKY', '1.0'))
H = SF.dunes
CAM = Vector((0.0, 0.0, 0.0))
SHIP0, SHIP_V = Vector((700.0, 2700.0, 1900.0)), Vector((-300.0, -60.0, -170.0))


def build():
    s = L.Shot(DUR)
    c = A.cmix
    s.cam.data.lens = 24
    s.cam.data.clip_start, s.cam.data.clip_end = 0.2, 16000.0
    cam = Vector((0.0, 0.0, H(0.0, 0.0) + 1.3))
    aim = Vector((90.0, 600.0, cam.z + 210.0))
    s.look(cam, aim)
    # Licht: violettes Weiss vom Schiff (rechts oben) / light: violet white from the ship (upper right)
    rot, d = A.sun_rot(18.0, 24.0)
    s.sunlight(rot=tuple(rot))
    lights = (A.lin(c('sky900', 'xeno600', 0.35)), A.lin(c('xeno600', 'zyrrViolet', 0.4)), tuple(v * 1.1 for v in A.lin(c('alienSky300', 'flash100', 0.4))[:3]) + (1,))
    s.toon.set_light(*lights)
    s.toon.t1.default_value, s.toon.t2.default_value = 0.1, 0.42
    # der Riss folgt der Bahn des Schiffs (von hinten oben bis zum Horizont) / the tear follows the ship's path
    def azel(p):
        d_ = p - cam
        return (math.degrees(math.atan2(d_.x, d_.y)), math.degrees(math.atan2(d_.z, math.hypot(d_.x, d_.y))))
    sky, spec = SF.torn_sky(s, (cam.x, cam.y, 0.0), scale=SKY_SCALE, az=(-60.0, 80.0), el=(-6.0, 62.0), tear=(azel(SHIP0 - SHIP_V * 9.0), azel(SHIP0 + SHIP_V * 6.0)))
    cols = SF.night_cols()
    area = (-700.0, -200.0, 700.0, 1800.0)
    S.ground(s, H, (1400.0, 2000.0), (280, 300), SF.paint_desert(area, 4096, H, 0.0, cols, seed=11, ripples=True, crater=False, name='d02_ground'), area, name='d02_ground', loc=(0.0, 800.0, 0.0))
    far_area = (-6000.0, -2000.0, 6000.0, 9000.0)
    S.ground(s, lambda x, y: H(x, y) * 0.5 - 3.0, (12000.0, 11000.0), (100, 100), SF.paint_desert(far_area, 1024, H, 0.0, cols, seed=13, ripples=False, crater=False, name='d02_far'),
             far_area, name='d02_far', loc=(0.0, 3500.0, 0.0))
    camp, fire_at = SF.camp(s, (-7.0, 15.0), H, cam, rot=-25.0)
    # der Hirte steht neben dem Zelt und sieht hinauf (Umriss gegen den hellen Himmel) / the shepherd stands beside the tent looking up
    crowd = PE.Crowd(s, cam, near=0.0, mid=400.0, sway=0.0)
    crowd.add('oldman', (-2.5, 11.0, H(-2.5, 11.0)), rot=200.0, pose={**PP.STICK, 'neck': [-16, 0, 0], 'head': [-18, 0, 0]}, key='SHEP',
              colours={'top': c('desert500', 'rust600', 0.4), 'bottom': c('timber600', 'ink700', 0.4)})
    crowd.build()
    fire = PR.Fire(s, 'd02_fire', tuple(fire_at), width=0.9, height=1.1, n=7, seed=3)
    # Schiff: ganz, brennend, faellt schraeg / ship: whole, burning, falling at a slant
    ship, mats = SF.build_ship(s, cam, ink=0.9)
    ship.scale = (1.0, 1.0, 1.0)
    trail = FX.Ribbon(s, 'd02_trail', (c('fire400', 'red700', 0.4), c('fire400', 'yellow400', 0.5), A.hexc('flash100')), kind='fire', add=True, alpha=0.95, seed=3, repeat=1.2, speed=0.6)
    smoke = FX.Ribbon(s, 'd02_smoke', (c('ink900', 'xeno600', 0.3), c('xeno600', 'zyrrViolet', 0.4), c('zyrrViolet', 'alienSky300', 0.4)), kind='smoke', add=False, alpha=0.9, seed=5, repeat=1.6, speed=0.15, keep=0.5, fade=1.0)
    # der Rauch als Band wirkt wie gestapelte Muenzen: aus; der Schweif und der gemalte Riss tragen die Bahn
    # the smoke as a band reads like stacked coins: off; the trail and the painted tear carry the path
    L.hide(smoke.ob, True)
    sheath = W.sprite_mat('d02_sheath', attr_col=True, add=True, shape='disc', keep=1.0)
    gl = W.MeshB()
    for k, (sz, col_, a) in enumerate(((1500.0, c('fire400', 'zyrrViolet', 0.3), 0.5), (800.0, c('yellow400', 'flash100', 0.4), 0.75), (380.0, A.hexc('flash100'), 0.95))):
        gl.card((0, 0, 0), sz, sz, tuple(cam), col_, mat=0, alpha=a)
    glow = gl.build(s, 'd02_glow', [sheath], weld=False, shadow=False)
    dirn = SHIP_V.normalized()
    debris = FX.Streaks(s, 'd02_debris', 70, ((-1800.0, 1500.0, 300.0), (2600.0, 5200.0, 2600.0)), tuple(dirn), (260.0, 420.0), (120.0, 420.0), (3.0, 10.0),
                        c('xeno600', 'zyrrViolet', 0.5), c('flash100', 'fire400', 0.3), seed=7, t0=0.0, life=(2.5, 4.0))
    sparks = FX.Streaks(s, 'd02_sparks', 40, ((-600.0, 300.0, 60.0), (900.0, 1600.0, 700.0)), tuple(dirn), (120.0, 220.0), (30.0, 90.0), (0.6, 1.6),
                        c('fire400', 'red700', 0.5), c('flash100', 'yellow400', 0.4), seed=9, t0=0.15, life=(1.5, 3.0))
    lines = L.speed_lines(s, n=90, dist=0.32, seed=5, inner=0.14, color='flash100')
    lines.visible_shadow = False
    lines.data.materials[0] = W.sprite_mat('d02_lines', color=c('alienSky300', 'flash100', 0.5), add=True, alpha=0.32, keep=1.0)
    imp = FX.impact_frames(s, sky)
    W.haze(s, c('xeno600', 'zyrrViolet', 0.35), start=60.0, dist=2200.0, amount=0.85, hfloor=0.7, hscale=300.0, ink=0.6)

    def ship_at(t):
        return SHIP0 + SHIP_V * t

    def update(t):
        fr = int(round(t * L.FPS))
        sp = ship_at(t)
        ship.location = sp
        ship.rotation_euler = (math.radians(-24.0), math.radians(14.0), math.radians(-80.0))
        glow.location = sp + dirn * 160.0
        back = -dirn
        trail.update(t, lambda u: sp + back * (60.0 + 2600.0 * u) + Vector((0, 0, 30.0 * u * u)), lambda u: 260.0 * (0.45 + 0.9 * u) * (1 - 0.3 * u))
        smoke.update(t, lambda u: sp + back * (300.0 + 3400.0 * u) + Vector((0, 0, 120.0 * u)), lambda u: 220.0 + 420.0 * u)
        sh = L.shake(t, 0.06, 0.6, decay=3.5)
        s.look(cam + sh * 0.3, aim + sh * 6.0)
        # Speedlines auf das Schiff zentriert / speed lines centred on the ship
        q = s.cam.matrix_world.inverted() @ sp
        k = 0.32 / max(1.0, -q.z)
        lines.location = (q.x * k, q.y * k, -0.32)
        L.hide(lines, not (2 <= fr <= 30) or fr % 2 == 1 and fr > 12)
        imp('white' if fr == 0 else 'bw' if fr == 1 else None, lights)
        W.clock(t)
        fire.update(t)
        debris.update(t + 0.8)
        sparks.update(t)
    s.on(update)
    return s
