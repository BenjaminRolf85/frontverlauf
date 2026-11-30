"""
C01 (35-41 s): Morgengrauen auf dem Huegel. Fuenf Fahnentraeger der fuenf Voelker (Dravon, Velkar, Korvat, Alvenia,
Meridon) heben ihre Banner von schraeg vorn in die Senkrechte, das Tuch haengt erst schlaff und entfaltet sich im Wind;
in der Mitte ziehen zwei Soldaten Verdans das Reichsbanner Hand ueber Hand am Mast hoch. Lichtfinger von der Sonne
rechts, Voegel. Kamera: Halbtotale aus der Untersicht, langsames Hochfahren; ueber den Kamm hinweg oeffnet sich das
gemeinsame Land darunter (Felder, Fluss, Doerfer, ferne Staedte).
C01 (35-41 s): dawn on the hill. Five standard bearers of the five peoples (Dravon, Velkar, Korvat, Alvenia, Meridon)
raise their banners from a slant to the vertical, the cloth hangs limp at first and unfurls in the wind; in the
middle two soldiers of Verdan haul the realm banner up the mast hand over hand. Light shafts from the sun on the
right, birds. Camera: medium long shot from a low angle, slow crane up; over the crest the shared land below opens
up (fields, river, villages, distant towns).
"""
import math
import os

import numpy as np
from mathutils import Vector

from ... import anime as A
from ... import atmo as AT
from ... import korvat as K
from ... import lib as L
from ... import people as PE
from ... import poses_people as PP
from ... import verdan as V
from ... import verdan_troops as VT
from ... import world as W

DUR = 6.0
SKY_SCALE = float(os.environ.get('FV_SKY', '1.0'))
SUN = (27.0, 4.0)
# Bandlicht von rechts vorn (die gemalte Sonne steht rechts ausserhalb des Bilds) / band light from front right (the painted sun stands right, outside the frame)
KEY = (104.0, 16.0)
MAST = (0.9, 11.6)
MAST_H = 6.6
# Fahnentraeger: (Volk, x, y, Blick, Beginn des Hissens) / bearers: (people, x, y, heading, start of the hoist)
BEARERS = [('dravon', -8.6, 18.6, 16.0, 0.6), ('velkar', -0.9, 15.0, 4.0, 0.95), ('korvat', -2.1, 7.0, 6.0, 0.3), ('alvenia', 4.1, 7.8, -8.0, 0.75), ('meridon', 5.5, 17.0, -10.0, 1.15)]
# Stufe C2: echte Soldaten der fuenf Voelker; je Traeger Koerperbau, Gesicht, Groesse; der Korvat steht als Held nah
# vor der Kamera auf einem Fels / stage C2: real soldiers of the five peoples; per bearer build, face, height; the
# Korvat stands as the hero close before the camera on a rock
LOOK = {'dravon': ('plain', 2, 1.82), 'velkar': ('lean', 1, 1.84), 'korvat': ('plain', 0, 1.8), 'alvenia': ('heavy', 2, 1.82), 'meridon': ('plain', 3, 1.76)}
HERO = (-1.3, 5.0, 0.42)
# Zieher: zwei Voelker gemeinsam am Reichsbanner (verschieden gebaut, eigener Takt) / haulers: two peoples together on the realm banner (built differently, own rhythm)
# zuerst der Schlanke dicht am Mast (zieht nach unten), dann der Schwere weiter draussen (legt sich zurueck) / first the lean one close to the mast (pulls down), then the heavy one further out (leans back)
HAULERS = [('velkar', 'fig_velkar_tech', 'lean', 3, 1.74, (0.72, 0.2), -82.0, 0.83, 0.41), ('meridon', 'fig_meridon_marine', 'heavy', 1, 1.86, (2.05, -0.35), -64.0, 0.62, 0.0)]
# Stufe C2: kleinerer Kranhub, damit der Held vorn ganz im Bild bleibt / stage C2: a smaller crane rise so the hero in front stays in frame
CAM0, CAM1 = Vector((0.6, -1.2, 0.95)), Vector((0.45, -0.6, 2.3))
AIM0, AIM1 = Vector((0.3, 13.0, 4.49)), Vector((0.3, 13.0, 3.53))
WIND = (-1.0, 0.0, 0.1)


def dawn_sky(s, centre, name='sky_c01'):
    c = A.cmix
    w = int(4096 * SKY_SCALE)
    bands = [
        {'el': 9.0, 'az': (-60, 70), 'n': 7, 'len': (20, 46), 'thick': (0.8, 2.0), 'jitter': 3.0, 'seed': 6, 'rim': 1.6,
         'cols': (c('skyDawn', 'flowerViolet', 0.35), c('sunDawn', 'skyDawn', 0.4), c('paper50', 'sunDawn', 0.3)), 'split': 0.15},
        {'el': 19.0, 'az': (-60, 70), 'n': 6, 'len': (30, 70), 'thick': (1.4, 3.0), 'jitter': 4.0, 'seed': 13, 'rim': 1.2,
         'cols': (c('hazeDay', 'flowerViolet', 0.3), c('skyDawn', 'hazeDay', 0.5), c('paper50', 'skyDawn', 0.4)), 'split': 0.2},
    ]
    return AT.sky(s, name, centre, radius=6000.0, bands=bands, w=w, h=int(w * 0.46), az=(-55.0, 75.0), el=(-9.0, 44.0), sun=SUN,
                  grad=[(-9, c('hazeDay', 'grass500', 0.15)), (0, c('sunDawn', 'yellow400', 0.25)), (3, c('sunDawn', 'skyDawn', 0.3)), (8, 'skyDawn'),
                        (16, c('skyDawn', 'hazeDay', 0.55)), (26, c('hazeDay', 'water300', 0.35)), (44, c('water500', 'sky700', 0.3))],
                  glow=(c('sunDawn', 'yellow400', 0.45), A.hexc('flash100')), rays=0.75, seed=23,
                  clouds=[{'at': (-38, 3.5), 'w': 30, 'h': 9.0, 'n': 50, 'size': 2.4, 'tone': 0.3, 'peak': 1.2}, {'at': (52, 3.0), 'w': 34, 'h': 12.0, 'n': 60, 'size': 2.8, 'tone': 1.0, 'peak': 1.3},
                          {'at': (10, 2.0), 'w': 60, 'h': 3.0, 'n': 40, 'size': 2.0, 'tone': -0.4, 'peak': 2.0}],
                  cloud_cols=(c('flowerViolet', 'skyDawn', 0.55), c('sunDawn', 'skyDawn', 0.35), c('paper50', 'sunDawn', 0.4), A.hexc('flash100')),
                  land=[{'el': 0.35, 'amp': 1.4, 'waves': 5, 'seed': 7, 'col': c('hazeDay', 'skyDawn', 0.35), 'rim': c('paper50', 'sunDawn', 0.3)},
                        {'el': -0.25, 'amp': 0.9, 'waves': 9, 'seed': 8, 'col': c('hazeDay', 'grass500', 0.22), 'rim': c('sunDawn', 'paper50', 0.4)}])


def build():
    s = L.Shot(DUR)
    c = A.cmix
    R = np.random.default_rng(31)
    s.cam.data.lens = 27
    s.cam.data.clip_start, s.cam.data.clip_end = 0.3, 14000.0
    s.look(CAM0, AIM0)
    rot, d = A.sun_rot(*KEY)
    s.sunlight(rot=tuple(rot))
    s.sun.data.shadow_maximum_resolution = 0.03
    s.toon.set_light(A.lin(c('flowerViolet', 'skyDawn', 0.45) * 0.55 + c('grass600', 'sky700', 0.3) * 0.45), A.lin(c('sunDawn', 'skyDawn', 0.5)), A.lin(c('paper50', 'sunDawn', 0.4)))
    s.toon.t1.default_value, s.toon.t2.default_value = 0.1, 0.42

    # ----- Gelaende: Kuppe, Hang, Tal / terrain: crown, slope, valley -----
    V.land(s, ((-40.0, -12.0, 40.0, 60.0), (160, 144), 4096, 0.0), ((-420.0, 20.0, 420.0, 640.0), (168, 124), 4096, 0.15),
           ((-3600.0, 300.0, 3600.0, 6000.0), (120, 95), 4096, 0.4))
    # Gras vor der Kamera und um die Fuesse / grass before the camera and round the feet
    gcols = [A.lin(c('forest700', 'grass600', 0.4)), A.lin(c('grass600', 'grass500', 0.5)), A.lin(c('grass500', 'grass400', 0.5)), A.lin(c('grass400', 'sunDawn', 0.35))]

    def keep(x, y):
        return math.hypot(x - CAM0.x, y - CAM0.y) > 2.6 and not (abs(x - MAST[0]) < 0.6 and abs(y - MAST[1]) < 0.6) and math.hypot((x - HERO[0]) / 1.1, (y - HERO[1]) / 0.9) > 0.95
    grass = K.Grass(s, (0.6, 7.0), 12.0, int(os.environ.get('FV_GRASS', '11000')), seed=5, keep=keep, dense=1.3, flowers=0.05, tall=0.008, size=0.9, height=V.hz, cols=gcols,
                    bloom=A.lin(c('flowerYellow', 'paper50', 0.2)))

    # ----- Mast mit Rolle, Leinen / the mast with its pulley, lines -----
    mb = W.MeshB()
    mx, my = MAST
    mz = V.hz(mx, my) - 0.2
    wood = c('timber600', 'paper200', 0.15)
    mb.cyl(mx, my, mz - 0.3, 0.11, MAST_H + 0.3, wood, n=12, r2=0.07)
    mb.push(mx, my, mz + MAST_H)
    mb.revolve(0, 0, [(0.001, 0.0), (0.12, 0.05), (0.14, 0.16), (0.1, 0.27), (0.001, 0.32)], c('brass400', 'yellow400', 0.2), n=12)
    mb.pop()
    mb.ink = 0.5
    mb.tube((mx - 0.05, my, mz + MAST_H - 0.2), (mx - 0.05, my, mz + MAST_H - 0.02), 0.07, c('brass400', 'ink700', 0.3), n=8)
    mb.ink = 1.0
    # Fuss: Steinsockel, Klampe / foot: stone base, cleat
    mb.revolve(mx, my, [(0.55, mz - 0.3), (0.5, mz + 0.25), (0.34, mz + 0.32), (0.16, mz + 0.4)], c('verdanStone', 'paper200', 0.35), n=12)
    # Steine um den Platz / stones around the place
    for i in range(26):
        a = R.uniform(0, 2 * math.pi)
        r = R.uniform(2.0, 13.0)
        x, y = mx + math.cos(a) * r * 1.3, my - 3.0 + math.sin(a) * r * 0.5
        if math.hypot(x - CAM0.x, y - CAM0.y) < 3.0:
            continue
        sz = R.uniform(0.12, 0.4)
        mb.push(x, y, V.hz(x, y) - sz * 0.35, rot=float(R.uniform(0, 360)))
        mb.revolve(0, 0, [(0.001, 0.0), (sz, 0.02), (sz * 0.85, sz * 0.45), (0.001, sz * 0.62)], c('verdanStone', 'grass600', 0.25), n=6)
        mb.pop()
    mb.build(s, 'c01_props', [W.arch_mat(s, unit=True, name='c01_props')], ink=1.3, cam=tuple(CAM0))

    # ----- Das Land unten: Doerfer, Baeume, Hecken / the land below: villages, trees, hedges -----
    far = W.MeshB()
    for (x, y, n_, sp, ch) in ((-420.0, 640.0, 14, 70.0, True), (380.0, 900.0, 18, 90.0, True), (-60.0, 1150.0, 10, 60.0, False), (950.0, 1500.0, 22, 120.0, True),
                               (-1100.0, 1300.0, 16, 100.0, True), (-1900.0, 2300.0, 30, 180.0, True), (1700.0, 2600.0, 34, 220.0, True), (300.0, 2200.0, 12, 80.0, False)):
        V.village(far, R, x, y, n_, sp, church=ch, scale=1.0 + y / 2500.0)
    pts = []
    for i in range(260):
        x, y = float(R.uniform(-1600, 1600)), float(R.uniform(140, 1700))
        if abs(y - V.river_y(x)) < 45:
            continue
        pts.append((x, y))
    # Baumreihen am Fluss / rows of trees along the river
    for x in np.arange(-1500.0, 1500.0, 38.0):
        if R.random() < 0.7:
            pts.append((float(x + R.uniform(-8, 8)), float(V.river_y(x) + R.choice([-1, 1]) * R.uniform(34, 44))))
    V.trees(far, R, pts, size=(7.0, 13.0))
    # einzelne Baeume am Hang / single trees on the slope
    near_trees = [(-22.0, 60.0), (-31.0, 74.0), (18.0, 66.0), (27.0, 92.0), (-12.0, 120.0), (40.0, 140.0), (-48.0, 150.0)]
    V.trees(far, R, near_trees, size=(5.0, 7.5))
    far.build(s, 'c01_far', [W.arch_mat(s, unit=True, name='c01_far')], ink=1.0, cam=tuple(CAM1), ink_max=900)

    # ----- Figuren / figures -----
    figs, stds = [], []
    HP = {}
    # Fels unter dem Helden (wie der Marschall in E1b) / the rock under the hero (like the marshal in E1b)
    hx, hy, hlift = HERO
    hz0 = V.hz(hx, hy)
    K.facet_rock(s, (hx + 0.05, hy + 0.1, hz0 - 0.62 + hlift), (1.15, 0.95, 0.62), A.lin(c('verdanStone', 'soil500', 0.3)), seed=17, top=A.lin(c('verdanStone', 'paper200', 0.25)), rot=24.0)
    for k, (f, x, y, head, t0) in enumerate(BEARERS):
        build, face, hgt = LOOK[f]
        z = V.hz(x, y)
        if f == 'korvat':
            x, y, z, head = hx, hy, hz0 + hlift, 16.0
        fig = VT.troop(s, f, (x, y, z), head, height=hgt, build=build, face=face, name='bearer_%s' % f)
        key = (fig.piece, build)
        if key not in HP:
            HP[key] = VT.cached('c01_hoist_%s_%s' % key, (V.HOIST_LOW, V.HOIST_HEAVE, V.HOIST_HIGH, V.HOIST_POLE, VT.BUILDS[build], hgt), lambda: V.hoist_poses(fig))
        hp = HP[key]
        t1, t2 = t0 + 0.75, t0 + 1.45
        if f == 'korvat':
            # Held: nach dem Hissen dreht er den Kopf ueber die Schulter zum Tuch, das Kinn hoch / hero: after the hoist he turns his head over the shoulder to the cloth, chin up
            proud = dict(hp['high'], head=[-18, 4, 14], neck=[-6, 0, 6])
            fig.track([(0.0, hp['low']), (t0, hp['low']), (t1, hp['heave'], L.ease_in), (t2, hp['high'], L.ease_out), (t2 + 0.9, proud), (DUR, proud)])
        else:
            fig.track([(0.0, hp['low']), (t0, hp['low']), (t1, hp['heave'], L.ease_in), (t2, hp['high'], L.ease_out), (DUR, hp['high'])])
        fig.layer(PP.idle(seed=k * 1.3 + 0.2, breath=0.8, sway=0.5, look=0.4))
        figs.append(fig)
        un = (lambda a, b: (lambda t: L.ease_io(L.seg(t, a, b)) * 0.9 + 0.1 * L.seg(t, a - 0.4, a)))(t0 + 0.5, t2 + 0.7)
        stds.append(V.Standard(s, f, fig, height=3.1 if f == 'korvat' else 3.5, foot_below=0.95, wind=WIND, unfurl=un, phase=k * 1.7))
    # zwei Soldaten verschiedener Voelker ziehen das Reichsbanner hoch / two soldiers of different peoples haul up the realm banner
    haulers = []
    for k, (f, piece, build, face, hgt, (dx, dy), head, rate, ph) in enumerate(HAULERS):
        x, y = mx + dx, my + dy
        fig = VT.troop(s, f, (x, y, V.hz(x, y)), head, height=hgt, build=build, face=face, piece=piece, name='hauler%d' % k)
        pp = VT.cached('c01_pull_%s_%s' % (piece, build), (VT.HEAVY_GRAB, VT.HEAVY_PULL, VT.LEAN_GRAB, VT.LEAN_PULL, VT.HANDS, VT.BUILDS[build], hgt), lambda: VT.pull_poses(fig, build))
        fig.set_pose(pp[0])
        fig.layer(PP.idle(seed=k * 2.1 + 0.7, breath=0.9, sway=0.0, look=0.25))
        haulers.append((fig, VT.pull(pp, rate=rate, phase=ph)))
    rz0, rz1 = mz + 1.1, mz + MAST_H - 2.05
    realm = V.Realm(s, (mx - 0.12, my, rz0), height=1.75, wind=WIND,
                    z=lambda t: rz0 + (rz1 - rz0) * (0.85 * L.ease_io(L.seg(t, 0.25, 5.2)) + 0.15 * L.seg(t, 0.25, 5.2)),
                    unfurl=lambda t: 0.25 + 0.75 * L.ease_io(L.seg(t, 0.6, 3.6)), phase=0.6)
    rope_a = V.Rope(s, 'halyard_a', 40, 0.016, c('paper200', 'timber600', 0.35))
    rope_b = V.Rope(s, 'halyard_b', 24, 0.016, c('paper200', 'timber600', 0.35))
    A.rim_units(s, d, c('paper50', 'sunDawn', 0.35), width=0.3, amount=0.9)
    K.bounce_units(s, c('grass400', 'sunDawn', 0.5), 0.22)

    # ----- Himmel, Licht, Dunst, Voegel / sky, light, haze, birds -----
    dawn_sky(s, (0.0, 0.0, 0.0))
    sa = math.radians(SUN[0])
    sp = Vector((math.sin(sa) * 700.0, math.cos(sa) * 700.0, 52.0))
    sh = [(tuple(sp + Vector((0, 0, dz))), (bx, by, -40.0), w0, w1) for (dz, bx, by, w0, w1) in ((14.0, -260.0, 430.0, 18.0, 95.0), (4.0, -150.0, 330.0, 14.0, 70.0),
                                                                                                    (-6.0, -60.0, 280.0, 12.0, 52.0), (20.0, 40.0, 260.0, 10.0, 40.0))]
    AT.shafts(s, sh, c('paper50', 'sunDawn', 0.5), alpha=0.16)
    birds = AT.Birds(s, 'birds', 7, (-40.0, 220.0, 70.0), 60.0, c('ink700', 'flowerViolet', 0.3), size=(1.4, 2.0), speed=7.0, seed=8, spread_z=14.0)
    W.haze(s, c('hazeDay', 'sunDawn', 0.3), start=140.0, dist=1900.0, amount=0.8, hfloor=0.6, hscale=260.0, ink=0.8)

    def update(t):
        p = L.ease_io(L.seg(t, 0.0, DUR))
        s.look(CAM0.lerp(CAM1, p), AIM0.lerp(AIM1, p))
        W.clock(t)
        for fig, hf in haulers:
            fig.set_pose(hf(t))
        for fig in figs + [h_[0] for h_ in haulers]:
            fig.update(t)
        for st in stds:
            st.update(t)
        realm.update(t)
        # Leine: Rolle -> Haende der Zieher -> Bucht am Boden; zweiter Strang: Rolle -> Kopf des Banners, Fuss -> Klampe
        # halyard: pulley -> the haulers' hands -> a coil on the ground; second strand: pulley -> banner head, foot -> cleat
        top = Vector((mx + 0.02, my, mz + MAST_H - 0.12))
        h0, h1 = haulers[0][0], haulers[1][0]
        hands = sorted([h0.world('gripL'), h0.world('gripR')], key=lambda v: -v.z) + sorted([h1.world('gripL'), h1.world('gripR')], key=lambda v: -v.z)
        tail = hands[-1] + Vector((0.6, 0.15, -0.6))
        coil = Vector((h1.root.location.x + 0.9, my + 0.3, V.hz(h1.root.location.x + 0.9, my + 0.3) + 0.03))
        rope_a.set([top] + hands + [tail, coil])
        head = realm.fig.world('head')
        foot = realm.fig.world('foot')
        rope_b.set([top + Vector((-0.12, 0, 0)), head, foot, Vector((mx - 0.13, my, mz + 0.45))])
        grass.update(t, 0.8)
        birds.update(t)
    s.on(update)
    return s

