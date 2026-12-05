"""
D04 (58-61 s): "Etwas Riesiges schlug in der Wueste ein." Schwarz-Weiss-Aufprallbild (zwei Bilder), dann der Feuerball
hinter den Duenen: ein Pilz aus gemalten Ballen, Glut im Kern, violetter Rauch oben; der Druckring laeuft ueber die
Duenen auf die Kamera zu und hebt eine Staubwand; Truemmer fliegen in Boegen; das Lager des Hirten im Vordergrund
duckt sich in den Sturm. Kamera: Totale, Wackeln, als der Ring ankommt. (KAWUMM ist eine Einblendung im Spiel.)
D04 (58-61 s): "Something huge struck the desert." Black-and-white impact frame (two frames), then the fireball behind
the dunes: a mushroom of painted lumps, embers in the core, violet smoke on top; the pressure ring runs across the dunes
towards the camera and raises a wall of dust; debris flies in arcs; the shepherd's camp in the foreground braces in the
storm. Camera: wide, shake as the ring arrives. (KABOOM is an overlay in the game.)
"""
import math
import os

import numpy as np
from mathutils import Vector

from ... import anime as A
from ... import atmo as AT
from ... import lib as L
from ... import props as PR
from ... import scenery as S
from ... import starfall as SF
from ... import starfall_fx as FX
from ... import world as W

DUR = 3.0
SKY_SCALE = float(os.environ.get('FV_SKY', '1.0'))
H = SF.dunes
HIT = Vector((-300.0, 5200.0, 0.0))
T_HIT = 0.0
RING_V = 2200.0
# Lager des Hirten auf der nahen Duene (vorn links), Hirte und Tiere / the shepherd's camp on the near dune (front left)
CAMP = (2.0, -4.0)
# Hirte: erst zum Blitz gewandt, dann dreht er sich weg und schuetzt den Kopf mit dem Arm
# shepherd: first turned to the flash, then he turns away and shields his head with his arm
WATCH = {'root': [0, 180, 0], 'spine': [-4, 0, 0], 'chest': [-6, 0, 0], 'neck': [-6, 0, 0], 'head': [-10, 0, 0],
         'armL': [30, 20, -10], 'elbowL': [60], 'fingersL': 'open', 'armR': [10, 10, -8], 'elbowR': [30], 'fingersR': 'grip',
         'legL': [4, 6, 8], 'kneeL': [6], 'footL': 'flat', 'legR': [-6, 6, 8], 'kneeR': [4], 'footR': 'flat'}
SHIELD = {'root': [8, 20, 0], 'spine': [16, 6, 14], 'chest': [12, 4, 16], 'neck': [14, 0, 10], 'head': [18, 0, 14],
          'clavL': [20, 10], 'armL': [120, 40, 30], 'elbowL': [118], 'handL': [10, 0, 20], 'fingersL': 'open',
          'armR': [20, 14, -10], 'elbowR': [40], 'fingersR': 'grip',
          'legL': [26, 8, 8], 'kneeL': [34], 'footL': 'flat', 'legR': [-12, 8, 10], 'kneeR': [16], 'footR': 'flat'}


def build():
    s = L.Shot(DUR)
    c = A.cmix
    s.cam.data.lens = 28
    s.cam.data.clip_start, s.cam.data.clip_end = 0.5, 20000.0
    # naeher am Lager und flacher: der Hirte steht gross im dunklen Vordergrund, der Feuerball hinter den Duenen
    # closer to the camp and flatter: the shepherd stands large in the dark foreground, the fireball behind the dunes
    cam = Vector((9.0, -25.0, H(9.0, -25.0) + 1.6))
    aim = Vector((-140.0, 2000.0, cam.z + 190.0))
    s.look(cam, aim)
    hit = Vector((HIT.x, HIT.y, H(HIT.x, HIT.y)))
    d0 = (hit - cam)
    az = math.degrees(math.atan2(d0.x, d0.y))
    rot, d = A.sun_rot(az, 6.0)
    s.sunlight(rot=tuple(rot))
    # Schatten nicht schwarz: der Vordergrund liegt im violetten Gegenlicht / shadows not black: the foreground lies in violet backlight
    lights = (A.lin(c('sky900', 'xeno600', 0.78)), A.lin(c('xeno600', 'fire400', 0.35)), tuple(v * 1.15 for v in A.lin(c('fire400', 'yellow400', 0.55))[:3]) + (1,))
    s.toon.set_light(*lights)
    s.toon.t1.default_value, s.toon.t2.default_value = 0.05, 0.4
    sky, spec = SF.torn_sky(s, (cam.x, cam.y, 0.0), name='sky_d04', scale=SKY_SCALE, az=(-70.0, 60.0), el=(-6.0, 48.0), tear=((50.0, 46.0), (az, 2.0)), glow=0.8,
                            low=c('fire400', 'xeno600', 0.3))
    cols = SF.night_cols()
    # der Feuerball beleuchtet die Duenen: hellerer Sand / the fireball lights the dunes: lighter sand
    cols.update(sand=c('desert500', 'xeno600', 0.3), light=c('desert300', 'fire400', 0.3), dark=c('desert500', 'sky900', 0.5))
    area = (-900.0, -150.0, 900.0, 2400.0)
    S.ground(s, H, (1800.0, 2550.0), (300, 300), SF.paint_desert(area, 4096, H, 0.0, cols, seed=31, ripples=True, crater=False, name='d04_ground'), area, name='d04_ground', loc=(0.0, 1125.0, 0.0))
    far_area = (-7000.0, 2400.0, 7000.0, 14000.0)
    S.ground(s, lambda x, y: H(x, y) * 1.2 - 1.0, (14000.0, 11600.0), (140, 120), SF.paint_desert(far_area, 2048, H, 0.0, cols, seed=33, ripples=False, crater=False, name='d04_far'),
             far_area, name='d04_far', loc=(0.0, 8200.0, 0.0))
    camp, fire_at = SF.camp(s, CAMP, H, cam, rot=150.0)
    fire = PR.Fire(s, 'd04_fire', tuple(fire_at), width=0.9, height=1.1, n=7, seed=4)
    # Feuerschein des Lagers (additiv) / the camp's firelight (additive)
    hm = W.sprite_mat('d04_camphalo', attr_col=True, add=True, shape='disc', keep=1.0)
    hb = W.MeshB()
    hb.card(tuple(fire_at + Vector((0, 0, 0.6))), 7.0, 4.0, tuple(cam), c('fire400', 'sunDusk', 0.4), mat=0, alpha=0.5)
    # Feuerschein auf Zelt und Boden: ein grosser warmer Hof / firelight on tent and ground: a large warm halo
    hb.card(tuple(fire_at + Vector((0, 0, 1.2))), 15.0, 8.0, tuple(cam), c('fire400', 'yellow400', 0.3), mat=0, alpha=0.4)
    hb.build(s, 'd04_camphalo', [hm], weld=False, shadow=False)
    # Ziegen und ein Esel, die sich vor dem Blitz ducken / goats and a donkey cowering before the flash
    R = np.random.default_rng(41)
    mb = W.MeshB()
    goat_c, dark_c = c('ink800', 'desert500', 0.35), c('ink900', 'xeno600', 0.2)
    for kind, x, y, rot_ in (('goat', -3.0, -9.0, 40.0), ('goat', 12.0, -6.0, 70.0), ('goat', 15.5, -10.0, 10.0), ('goat', 18.0, -4.0, 120.0), ('goat', 9.0, -1.0, 200.0), ('donkey', -1.0, -13.5, 160.0)):
        SF.beast(mb, kind, x, y, H(x, y) - 0.05, rot_, c(goat_c, 'rust600', 0.2 * R.random()), dark_c, R)
    mb.build(s, 'd04_herd', [W.arch_mat(s, name='herd_mat')], ink=1.3, cam=cam)
    from ... import people as PE
    from ... import figure as F
    # der Hirte steht nah vor der Kamera (gross im Bild) / the shepherd stands close before the camera (large in frame)
    sx, sy = CAMP[0] + 4.4, CAMP[1] - 16.4
    shep = PE.person(s, 'oldman', loc=(sx, sy, H(sx, sy)), rot=0.0, pose=WATCH)
    shep.track([(0.0, WATCH), (0.3, WATCH), (1.0, SHIELD, L.ease_io), (DUR, SHIELD)])
    shep.update(0.0)
    ball = FX.Fireball(s, 'd04_ball', hit + Vector((0, 0, 60.0)), T_HIT + 0.06, radius=520.0, n=48, seed=5, rise=700.0, core=True)
    # Lichtglocke des Einschlags (additiv) / light dome of the impact (additive)
    gm = W.sprite_mat('d04_dome', attr_col=True, add=True, shape='disc', keep=1.0)
    gl = W.MeshB()
    for sz, col_, a in ((5200.0, c('fire400', 'zyrrViolet', 0.4), 0.5), (2600.0, c('yellow400', 'flash100', 0.4), 0.7), (1100.0, A.hexc('flash100'), 0.9)):
        gl.card((0, 0, 0), sz, sz * 0.6, tuple(cam), col_, mat=0, alpha=a)
    dome = gl.build(s, 'd04_dome', [gm], weld=False, shadow=False)
    dome.location = hit + Vector((0, 0, 80.0))
    ring = FX.ShockRing(s, 'd04_ring', hit, H, T_HIT + 0.1, speed=RING_V, n=140, seed=7, size=(60.0, 180.0), dark=c('desert500', 'xeno600', 0.45), light=c('desert300', 'fire400', 0.35))
    debris = FX.Streaks(s, 'd04_debris', 50, ((hit.x - 300, hit.y - 300, 100.0), (hit.x + 300, hit.y + 300, 500.0)), (0.2, -0.4, 0.9), (500.0, 900.0), (80.0, 260.0), (5.0, 14.0),
                        c('fire400', 'red700', 0.4), c('flash100', 'yellow400', 0.4), seed=9, t0=T_HIT + 0.15, life=(1.6, 2.8))
    dimg, duv = AT.puff_atlas('d04_dust', (5, 9, 13), c('desert500', 'xeno600', 0.4), c('desert300', 'fire400', 0.3), size=(384, 128), n=10, soft=14.0)
    gust = AT.Particles(s, 'd04_sand', 260, ((cam.x - 40, cam.y + 2, cam.z - 3), (cam.x + 60, cam.y + 80, cam.z + 6)), (-14.0, -30.0, 1.0), (0.03, 0.09),
                        c('desert300', 'fire400', 0.25), mode='flake', seed=11, sway=0.4, alpha=0.9, shape='disc')
    imp = FX.impact_frames(s, sky)
    W.haze(s, c('xeno600', 'fire400', 0.25), start=80.0, dist=3600.0, amount=0.85, hfloor=0.7, hscale=400.0, ink=0.6)
    # trockene Bueschel auf der nahen Duene / dry tufts on the near dune
    A.grass(s, H, (10.0, -14.0), 20.0, 46, (tuple(c('ink800', 'desert500', 0.25)) + (1.0,), tuple(c('desert500', 'fire400', 0.2)) + (1.0,)), seed=13, blade=(0.25, 0.55),
            keep=lambda x, y: math.hypot(x - sx, y - sy) > 2.5 and math.hypot(x - CAMP[0], y - CAMP[1]) > 4.0)
    # Lichtsaum vom Feuerball auf Hirte und Lager / rim light from the fireball on the shepherd and the camp
    A.rim_units(s, d, A.lin(c('fire400', 'yellow400', 0.55)), width=1.25)

    def update(t):
        fr = int(round(t * L.FPS))
        # Druckring: Ankunft beim Lager, dann Wackeln / pressure ring: arrival at the camp, then shake
        t_arr = T_HIT + 0.1 + (hit - cam).length / RING_V * 1.0
        sh = L.shake(t, T_HIT + 0.02, 1.2, decay=5.0) + L.shake(t, t_arr, 3.0, decay=3.0)
        s.look(cam + sh * 0.12, aim + sh * 8.0)
        imp('bw' if fr in (0, 1) else None, lights)
        k = L.clamp(1.0 - (t - T_HIT) / 2.2)
        dome.scale = (0.4 + 0.8 * L.ease_out(L.clamp((t - T_HIT) / 0.4)),) * 3
        for i, slot in enumerate(dome.data.materials):
            W.set_alpha(slot, 0.35 + 0.65 * k)
        # das Licht des Feuerballs wird schwaecher / the fireball's light weakens
        f = 0.75 + 0.35 * k
        s.toon.set_light(lights[0], tuple(v * f for v in lights[1][:3]) + (1,), tuple(v * f for v in lights[2][:3]) + (1,)) if fr > 1 else None
        ball.update(t)
        ring.update(t)
        debris.update(t)
        gust.update(t * (1.0 + 3.0 * L.seg(t, t_arr - 0.2, t_arr + 0.3)))
        fire.update(t)
        shep.update(t)
        W.clock(t)
    s.on(update)
    return s
