"""
D03 (55-58 s): Fahrt neben dem stuerzenden Schiff. Das Mutterschiff fuellt das Bild, die Vorderkante brennt: ein
Flammenmantel reisst nach hinten ab, Hitzeflimmern liegt ueber den glühenden Platten, Rumpfplatten reissen ab und
wirbeln davon, Wolkenfetzen und Speedlines jagen vorbei, tief unten naehert sich die Wueste. Kamera: halbnah,
Mitfahrt, Wackeln im Fahrtwind; zuletzt ein kurzes Innehalten (0,4 s Stille im Ton).
D03 (55-58 s): travelling beside the falling ship. The mothership fills the frame, the leading edge burns: a flame
sheath tears off backwards, heat shimmer lies over the glowing plates, hull plates tear off and whirl away, scraps of
cloud and speed lines rush past, far below the desert comes closer. Camera: medium, travelling along, buffeting in the
slipstream; at the end a short pause (0.4 s of silence in the sound).

Das Schiff steht still, die Welt bewegt sich: Wolken, Boden und Truemmer haben die Gegengeschwindigkeit.
The ship stands still, the world moves: clouds, ground and debris carry the opposite velocity.
"""
import math
import os

import numpy as np
from mathutils import Euler, Matrix, Vector

from ... import anime as A
from ... import atmo as AT
from ... import lib as L
from ... import scenery as S
from ... import starfall as SF
from ... import starfall_fx as FX
from ... import world as W

DUR = 3.0
SKY_SCALE = float(os.environ.get('FV_SKY', '1.0'))
# Fahrt des Schiffs in seinem Rahmen: nach -x und unten / the ship's travel: towards -x and down
VEL = Vector((-330.0, 40.0, -190.0))
ROT = Euler((math.radians(-14.0), math.radians(-20.0), math.radians(-6.0)))   # Vorderkante (-x) unten, Oberseite zur Kamera / leading edge down, top towards the camera


def build():
    s = L.Shot(DUR)
    c = A.cmix
    R = np.random.default_rng(17)
    s.cam.data.lens = 30
    s.cam.data.clip_start, s.cam.data.clip_end = 4.0, 20000.0
    # von schraeg oben: die Oberschale mit Fugen, Turm und Dornen ist zu sehen, tief unten die Wueste
    # from obliquely above: the upper shell with its seams, tower and spines shows, far below the desert
    cam0 = Vector((-400.0, -560.0, 300.0))
    aim0 = Vector((-40.0, 10.0, -40.0))
    s.look(cam0, aim0)
    # kaltes Mondlicht von oben links gibt der Oberschale Form; das Feuer kommt aus den gluehenden Platten und Zungen
    # cold moonlight from the upper left gives the upper shell form; the fire comes from the glowing plates and tongues
    rot, d = A.sun_rot(-120.0, 38.0)
    s.sunlight(rot=tuple(rot))
    lights = (A.lin(c('sky900', 'xeno600', 0.5)), A.lin(c('xeno600', 'sky900', 0.3)), tuple(v * 0.95 for v in A.lin(c('zyrrViolet', 'alienMoon300', 0.45))[:3]) + (1,))
    s.toon.set_light(*lights)
    s.toon.t1.default_value, s.toon.t2.default_value = 0.12, 0.5
    sky, spec = SF.torn_sky(s, (cam0.x, cam0.y, 0.0), name='sky_d03', scale=SKY_SCALE, az=(-40.0, 110.0), el=(-40.0, 40.0), tear=((110.0, 34.0), (60.0, 18.0)), glow=0.6,
                            low=c('desert500', 'xeno600', 0.6))
    ship, mats = SF.build_ship(s, cam0, ink=1.1, heat=(math.radians(112.0), math.radians(258.0)), wild=True, engines=False, detail=True)
    ship.rotation_euler = ROT
    M = ship.matrix_world.copy()
    M = Matrix.Translation(ship.location) @ ROT.to_matrix().to_4x4()
    # Wurzeln der Flammen auf der Oberkante der Vorderseite: der Fahrtwind reisst sie ueber die Oberschale nach hinten
    # roots of the flames on the upper edge of the front: the slipstream tears them back over the upper shell
    rim = [M @ Vector((math.cos(a) * SF.RADIUS * 0.97, math.sin(a) * SF.RADIUS * 0.97, SF._up(0.97) + 2.0)) for a in np.linspace(math.radians(120), math.radians(250), 36)]
    under = [M @ Vector((math.cos(a) * SF.RADIUS * r, math.sin(a) * SF.RADIUS * r, -SF.H_LO * 0.8)) for a in np.linspace(math.radians(130), math.radians(240), 12) for r in (0.6, 0.8)]
    back = -VEL.normalized()
    # Flammenmantel: kurze breite Flammenstriche, die an der Vorderkante entstehen und nach hinten reissen
    # flame sheath: short wide flame strokes born at the leading edge and torn backwards
    # gezeichnete Flammenzungen in drei Toenen: hinten grosse dunkelrote, vorn kleinere helle / drawn flame tongues in three tones
    fl_cols = (c('red700', 'fire400', 0.3), c('fire400', 'yellow400', 0.3), c('yellow400', 'flash100', 0.5))
    flames2 = FX.FlameTongues(s, 'd03_flames2', [tuple(p) for p in rim], tuple(back), (150.0, 260.0), (60.0, 110.0), (c('red700', 'xeno600', 0.3), c('red700', 'fire400', 0.4), c('fire400', 'yellow400', 0.3)),
                              n=18, seed=5, jitter=0.1)
    flames = FX.FlameTongues(s, 'd03_flames', [tuple(p) for p in rim + under], tuple(back), (70.0, 170.0), (28.0, 60.0), fl_cols, n=34, seed=3, jitter=0.14)
    # Feuerschein am Bauch (additiv) / firelight on the belly (additive)
    gmat = W.sprite_mat('d03_belly', attr_col=True, add=True, shape='disc', keep=1.0)
    gb = W.MeshB()
    for k, p in enumerate(rim[2:-2:3]):
        gb.card(tuple(p + Vector((0, 0, -20.0))), 180.0, 90.0, tuple(cam0), c('fire400', 'red700', 0.3), mat=0, alpha=0.32)
    belly = gb.build(s, 'd03_belly', [gmat], weld=False, shadow=False)
    # Aufprallbild: eine Platte reisst mit einer Explosion ab (zwei Bilder schwarz auf weiss, dann Blitz) / impact frame
    imp = FX.impact_frames(s, sky)
    T_IMP = 34
    burst_p = rim[14]
    bmat = W.sprite_mat('d03_burst', attr_col=True, add=True, shape='disc', keep=1.0)
    bb = W.MeshB()
    for sz, col_, a in ((520.0, c('fire400', 'red700', 0.3), 0.6), (260.0, c('yellow400', 'flash100', 0.4), 0.85), (120.0, A.hexc('flash100'), 1.0)):
        bb.card((0, 0, 0), sz, sz, tuple(cam0), col_, mat=0, alpha=a)
    burst = bb.build(s, 'd03_burst', [bmat], weld=False, shadow=False)
    burst.location = burst_p
    trail = FX.Ribbon(s, 'd03_trail', (c('fire400', 'red700', 0.4), c('fire400', 'yellow400', 0.5), A.hexc('flash100')), kind='fire', add=True, alpha=0.85, seed=4, repeat=3.0, speed=2.6)
    smoke = FX.Ribbon(s, 'd03_smoke', (c('ink900', 'xeno600', 0.3), c('xeno600', 'zyrrViolet', 0.4), c('zyrrViolet', 'alienSky300', 0.35)), kind='smoke', alpha=0.9, seed=6, repeat=4.0, speed=0.9, keep=0.5, fade=0.8)
    # der Rauch als Band wirkt wie gestapelte Muenzen: aus; der Schweif und der gemalte Riss tragen die Bahn
    # the smoke as a band reads like stacked coins: off; the trail and the painted tear carry the path
    L.hide(smoke.ob, True)
    shimmer = FX.Ribbon(s, 'd03_shimmer', (c('alienSky300', 'flash100', 0.6), A.hexc('flash100'), A.hexc('flash100')), kind='shimmer', add=True, alpha=0.22, seed=8, repeat=2.0, speed=3.2, keep=1.0, fade=0.6)
    # abreissende Platten: Kisten im Plattenmaterial, je mit Startzeit, Drall und Flugbahn nach hinten
    # plates tearing off: boxes in the plate material, each with a start time, spin and a path backwards
    plates = []
    for i in range(9):
        mb = W.MeshB()
        w_, d_ = R.uniform(14, 34), R.uniform(8, 20)
        mb.box(-w_ / 2, -d_ / 2, -1.2, w_ / 2, d_ / 2, 1.2, c('zyrrViolet', 'xeno600', 0.25), SF.SH_PLATE, bay=12.0, floor=7.0)
        ob = mb.build(s, 'd03_plate%d' % i, mats, ink=0.9, cam=cam0)
        a = math.radians(R.uniform(60, 200))
        p0 = M @ Vector((math.cos(a) * SF.RADIUS * 0.9, math.sin(a) * SF.RADIUS * 0.9, SF._up(0.9) + 2.0))
        t_tear = R.uniform(0.0, 2.4) if i else (T_IMP + 1) / L.FPS
        if i == 0:
            p0 = burst_p + Vector((0, 0, 6.0))
        plates.append((ob, p0, t_tear, Vector((R.uniform(-60, 60), R.uniform(-80, 40), R.uniform(40, 120))), Vector(R.uniform(-4, 4, 3))))
    # Wolkenfetzen in der Gegenfahrt / scraps of cloud in the counter-motion
    # flache, gestreckte Fetzen in zwei Toenen nahe am Himmel, ohne hellen Saum (keine Zeichentrick-Ballen)
    # flat, stretched scraps in two tones close to the sky, without a light fringe (no cartoon puffs)
    cimg, cuvs = AT.puff_atlas('d03_clouds2', (3, 7, 11, 15), c('sky900', 'xeno600', 0.55), c('xeno600', 'zyrrViolet', 0.45), size=(512, 128), n=14)
    cmat = W.sprite_mat('d03_clouds', tex=cimg, attr_col=True, keep=0.25)
    ncl = 26
    cme, cob = FX._quads(s, 'd03_clouds', ncl, cmat)
    uvl = []
    for i in range(ncl):
        u0, v0, u1, v1 = cuvs[i % len(cuvs)]
        uvl += [u0, v0, u1, v0, u1, v1, u0, v1]
    cme.uv_layers[0].data.foreach_set('uv', np.asarray(uvl, np.float32))
    cl_p = np.stack([R.uniform(-2600, 1800, ncl), R.uniform(200, 3200, ncl), R.uniform(-1600, 900, ncl)], 1)
    cl_s = R.uniform(240, 620, ncl)
    # Wueste tief unten: kommt naeher / the desert far below: coming closer
    cols = SF.night_cols()
    # Nachtwueste tief unten: dunkel und kuehl, nur die Kaemme im Mondlicht / the night desert far below: dark and cool, only the crests moonlit
    cols.update(sand=c('ink900', 'sky900', 0.45), light=c('sky900', 'xeno600', 0.45), dark=A.hexc('ink900'))
    far_area = (-8000.0, -6000.0, 8000.0, 10000.0)
    moon = SF.moonlit_crests(1.5, moon=(-0.6, 0.5), lit=c('xeno600', 'alienMoon300', 0.35), dark=A.hexc('ink900'))
    ground = S.ground(s, lambda x, y: SF.dunes(x, y) * 1.5, (16000.0, 16000.0), (160, 160), SF.paint_desert(far_area, 4096, SF.dunes, 0.0, cols, seed=21, ripples=False, crater=False, name='d03_ground',
                                                                                                            marks=(moon,)),
                      far_area, name='d03_ground', loc=(0.0, 2000.0, 0.0))
    wl_ob, wl = FX.wind_lines(s, 'd03_wind', 60, 0.4, direction=(0.85, 0.52), seed=5, color=c('alienSky300', 'flash100', 0.5), alpha=0.55)
    W.haze(s, c('sky900', 'xeno600', 0.4), start=400.0, dist=6000.0, amount=0.55, hfloor=1.0, hscale=300.0, ink=0.7)

    def update(t):
        # Boden naehert sich: von 3200 m auf 1900 m unter dem Schiff / the ground approaches
        ground.location.z = -3200.0 + 430.0 * t
        sh = L.shake(t, 0.0, 0.0) + Vector((math.sin(t * 31.0) * 1.4 + math.sin(t * 53.0) * 0.8, 0.0, math.cos(t * 27.0) * 1.2))
        k = 1.0 - L.seg(t, 2.6, 3.0) * 0.8
        s.look(cam0 + sh * k + Vector((40.0 * t, 0.0, 0.0)), aim0 + sh * 0.4 * k + Vector((30.0 * t, 0.0, -6.0 * t)))
        sp = Vector((0, 0, 0))
        trail.update(t, lambda u: sp + back * (SF.RADIUS * 0.8 + 3200.0 * u) + Vector((0, -120.0 * u, -60.0 + 80.0 * u)), lambda u: 160.0 + 220.0 * u)
        smoke.update(t, lambda u: sp + back * (SF.RADIUS + 3800.0 * u) + Vector((0, 120.0, 60.0 + 260.0 * u)), lambda u: 150.0 + 360.0 * u)
        shimmer.update(t, lambda u: rim[18] + back * (40.0 + 900.0 * u) + Vector((0, -30.0, 30.0)), lambda u: 90.0 + 80.0 * u)
        flames.update(t)
        flames2.update(t)
        fr = int(round(t * L.FPS))
        bw = fr in (T_IMP, T_IMP + 1)
        imp('bw' if bw else None, lights)
        # im Aufprallbild nur Umrisse: alles Leuchtende aus / in the impact frame only shapes: everything glowing off
        for ob in (flames.ob, flames2.ob, trail.ob, shimmer.ob, belly, cob, wl_ob):
            L.hide(ob, bw)
        kb = L.clamp(1.0 - (fr - T_IMP - 2) / 8.0) if fr >= T_IMP + 2 else 0.0
        L.hide(burst, kb <= 0.0)
        burst.scale = (0.5 + 0.8 * (1 - kb),) * 3
        for ob, p0, t0, v, spin in plates:
            a = max(0.0, t - t0)
            ob.location = p0 + (back * 380.0 + v) * a + Vector((0, 0, 30.0 * a * a))
            ob.rotation_euler = (spin.x * a, spin.y * a, spin.z * a)
            ob.hide_render = t < t0
            ob.scale = (1.0, 1.0, 1.0)
        # Wolken laufen gegen die Fahrt / clouds run against the travel
        pos = cl_p - np.array(VEL) * t
        pos[:, 0] = (pos[:, 0] + 2600.0) % 4400.0 - 2600.0
        pos[:, 2] = (pos[:, 2] + 1600.0) % 2500.0 - 1600.0
        Mc = s.cam.matrix_world
        right, upv = np.array(Mc.col[0][:3]), np.array(Mc.col[1][:3])
        v = np.empty((ncl, 4, 3))
        rv, uv_ = np.outer(cl_s, right), np.outer(cl_s * 0.2, upv)
        v[:, 0] = pos - rv - uv_
        v[:, 1] = pos + rv - uv_
        v[:, 2] = pos + rv + uv_
        v[:, 3] = pos - rv + uv_
        cme.vertices.foreach_set('co', v.ravel())
        cme.update()
        wl(t, 1.0 - 0.7 * L.seg(t, 2.6, 2.75))
        W.clock(t)
    s.on(update)
    return s
