"""
D08 (72-76 s): "Die gestrandeten Zyrr suchen eine zweite Heimat." Auf dem Rumpf: Schwarmmutter Xyl'Tharra steht auf
der liegenden Haelfte des Wracks, wo die Platten in den Sand tauchen; hinter ihr ragt die stehende Haelfte wie eine
Kathedrale in den violetten Morgen, Ueberlebende kriechen aus einem Bruch. Sie senkt eine Hand zum Boden, und von ihren
Fuessen breitet sich violetter Xeno-Boden aus wie Tinte, mit leuchtenden Adern. Kamera: halbtotal, von unten,
langsames Hochfahren.
D08 (72-76 s): "The stranded Zyrr seek a second home." On the hull: Swarm Mother Xyl'Tharra stands on the lying half of
the wreck where the plates dip into the sand; behind her the standing half rises like a cathedral into the violet
morning, survivors crawl out of a breach. She lowers a hand to the ground, and from her feet violet xeno ground spreads
like ink, with glowing veins. Camera: medium wide, low, a slow crane up.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

from ... import anime as A
from ... import atmo as AT
from ... import korvat as K
from ... import leaders as LD
from ... import lib as L
from ... import poses as P
from ... import poses_starfall as PS
from ... import scenery as S
from ... import starfall as SF
from ... import starfall_figs as SFF
from ... import starfall_fx as FX
from ... import world as W

DUR = 4.0
SKY_SCALE = float(os.environ.get('FV_SKY', '1.0'))
# Lage der Haelften wie in D05 (die liegende Haelfte vor der stehenden) / pose of the halves as in D05 (the lying half before the standing one)
FLAT_AT = (-120.0, -150.0, -30.0)
STAND_AT = (0.0, 60.0, -44.0)
# Standort auf der Oberschale der liegenden Haelfte, nahe der Bruchkante (Rumpfkoordinaten) / standing point on the lying half's upper shell
HER_L = (40.0, 52.0)
T_REACH, T_SPREAD = 0.8, 1.1
# Blick von ihr aus gesehen nach hinten (Rumpfrahmen): die Kamera steht westlich, die Sonne dahinter / view frame
CAM_L = (3.77, 2.64)       # Kamera relativ zu ihr (Rumpfrahmen) / camera relative to her (hull frame)
ROT_OFF = math.radians(-34.6)


def off(dx, dy):
    """Versatz hinter ihr (alte Blickrichtung) in die neue Blickrichtung gedreht / an offset behind her turned into the new view"""
    return (HER_L[0] + dx * math.cos(ROT_OFF) - dy * math.sin(ROT_OFF), HER_L[1] + dx * math.sin(ROT_OFF) + dy * math.cos(ROT_OFF))


def hull_point(M, x, y, lift=0.0):
    """Punkt der Oberschale in Weltkoordinaten (x, y im Rahmen der Haelfte) / point of the upper shell in world coordinates"""
    r = min(1.0, math.hypot(x, y) / SF.RADIUS)
    return M @ Vector((x, y, SF._up(r) + lift))


def build():
    s = L.Shot(DUR)
    c = A.cmix
    s.cam.data.lens = 38
    s.cam.data.clip_start, s.cam.data.clip_end = 0.1, 16000.0
    H = SF.crater_height
    M = SF.pose_matrix('flat', FLAT_AT)
    her = hull_point(M, *HER_L)
    # tiefe warme Morgensonne von der Seite hinter ihr: goldener Saum an Krone, Dornen und Schultern; Schatten kuehl violett
    # a low warm morning sun from the side behind her: a gold rim on crown, spikes and shoulders; shadows cool violet
    # Werte getrennt: Schatten kuehl und dunkel, Mitte gedaempft violett, Licht warm golden von der tiefen Seitensonne
    # values apart: shadow cool and dark, mid muted violet, light warm gold from the low side sun
    _az = float(os.environ.get('FV_D08AZ', '125'))
    d = LD.light(s, A.lin(c('sky800', 'xeno600', 0.4)), A.lin(c('xeno400', 'alienSky300', 0.2)), tuple(v * 1.3 for v in A.lin(c('sunDawn', 'yellow400', 0.45))[:3]) + (1,), _az, 9.0)
    # hohe Schwellen: das Gold liegt als wenige grosse Flaechen auf der Sonnenseite statt als Streifen auf jeder Platte
    # high thresholds: the gold lies as a few large shapes on the sun side instead of as stripes on every plate
    s.toon.t1.default_value, s.toon.t2.default_value = 0.2, 0.68
    # Kamera tiefer auf der Schale, zur Kante hin, mit Blick hinauf zu ihr und zur Kathedrale / camera lower on the shell, looking up at her and the cathedral
    cam0 = hull_point(M, HER_L[0] + CAM_L[0], HER_L[1] + CAM_L[1], 0.3)
    sky, spec = SF.violet_morning(s, (cam0.x, cam0.y, 0.0), name='sky_d08', scale=SKY_SCALE, az=(-40.0, 140.0), el=(-6.0, 70.0), dawn=True, sun=(72.0, 3.0))
    cols = SF.morning_cols()
    mid_area = (-1700.0, -1000.0, 1700.0, 1400.0)
    S.ground(s, H, (3400.0, 2400.0), (340, 240), SF.paint_desert(mid_area, 4096, H, -52.0, cols, seed=5, ripples=False, name='d05_mid'), mid_area, name='d08_mid', loc=(0.0, 200.0, -0.3))
    obs, mats = SF.build_wreck(s, cam0, at=STAND_AT, flat_at=FLAT_AT, tone=float(os.environ.get('FV_D08TONE', '0.75')))

    # Ueberlebende in drei Gruppen in die Tiefe: nah links am Bruch, auf dem Rumpf rechts, ganz hinten am Grat ein
    # Dreibeiner der Zyrr; alle mit Lichtsaum / survivors in three groups in depth: near left at the breach, on the hull
    # right, far back on the ridge a Zyrr tripod; all with a rim of light
    greys = []
    for i, (dx, dy, r, sc) in enumerate(((-3.4, -5.6, 20.0, 0.2), (-1.3, -7.4, 5.0, 0.19), (2.5, -6.4, -10.0, 0.19), (-5.4, -8.0, 30.0, 0.18),
                                         (9.0, -22.0, -20.0, 0.16), (11.5, -24.0, -5.0, 0.15), (7.0, -25.5, 10.0, 0.15),
                                         (-14.0, -40.0, 15.0, 0.16), (-11.0, -43.0, 0.0, 0.16), (-16.5, -44.0, 25.0, 0.15), (-12.5, -47.0, 5.0, 0.15))):
        p = hull_point(M, *off(dx, dy))
        greys.append(L.unit(s, 'grey_zyrr', loc=tuple(p), rot=r + 180.0, scale=sc * 1.6))   # groesser: als Gruppen lesbar / larger: readable as groups
    tp = hull_point(M, *off(26.0, -70.0))
    L.unit(s, 'tripod_zyrr', loc=tuple(tp), rot=200.0, scale=0.9)
    # Bruch: abgehobene Schalenplatten um eine dunkle Oeffnung / breach: lifted shell plates around a dark opening
    mb = W.MeshB()
    R = np.random.default_rng(9)
    bcl = off(1.0, -15.0)
    bc = hull_point(M, bcl[0], bcl[1], 0.2)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        p = hull_point(M, bcl[0] + math.cos(a) * 7.0, bcl[1] + math.sin(a) * 4.5, 0.1)
        mb.push(p.x, p.y, p.z, rot=math.degrees(a) + R.uniform(-20, 20))
        mb.stack[-1] = mb.stack[-1] @ Matrix.Rotation(math.radians(R.uniform(15, 40)), 4, 'X')
        SF.shard(mb, R.uniform(3, 6), R.uniform(2, 4), 0.5, c('zyrrViolet', 'xeno600', 0.3 + 0.1 * (i % 2)), R)
        mb.pop()
    mb.push(bc.x, bc.y, bc.z)
    mb.revolve(0, 0, [(6.0, 0.0), (5.2, -0.1), (0.01, -0.2)], c('ink900', 'xeno600', 0.25), n=20)
    mb.pop()
    mb.build(s, 'd08_breach', mats, ink=1.1, cam=cam0)
    # Xyl'Tharra / Xyl'Tharra
    face_rot = math.degrees(math.atan2(-(cam0.x - her.x), (cam0.y - her.y))) + 180.0
    # Haltung mit Gewicht: das Standbein gebeugt, die Huefte gesenkt, der Oberkoerper tief ueber der Hand
    # a pose with weight: the standing leg bent, the hip lowered, the upper body low over the hand
    stand = {**PS.XYL_STAND, 'root': [-2, 8, 8], 'spine': [-4, -5, -5], 'chest': [-6, -8, -7], 'head': [6, 6, 8], 'legL': [-4, 2, 6], 'kneeL': [6],
             'legR': [18, 16, 22], 'kneeR': [30], 'footR': 'flat:24'}
    reach = {**PS.XYL_REACH, 'root': [10, 8, 8], 'spine': [12, -5, -6], 'chest': [16, -6, -12], 'legL': [-16, 2, 6], 'kneeL': [26], 'legR': [30, 16, 22], 'kneeR': [46],
             'footR': 'flat:24', 'armR': [66, 12, -20]}
    fig = SFF.make(s, 'zyrr', loc=tuple(her), rot=face_rot - 14.0, pose=stand, t=0.0)
    fig.layer(P.breathe(0.7, phase=0.3))
    fig.layer(P.sway(0.4))
    fig.track([(0.0, stand), (T_REACH, stand), (T_REACH + 1.0, reach, L.ease_io), (DUR, reach)])
    LD.face_keys(fig, SFF.FIGS['zyrr'], [(0.0, 'resolve', 0.0), (T_REACH + 0.6, 'resolve', 1.0)], step=True)
    # Xeno-Boden: Scheibe am Boden um ihre Fuesse, Ausbreitung ueber die Zeitkarte / xeno ground: a disc on the ground around her feet
    size = 30.0
    gmap = W.image('d08_growth', FX.growth_map(2048, 13, tendrils=11), srgb=False)
    ink = FX.ink_spread_mat(s, 'd08_xeno', gmap, (c('zyrrViolet', 'xenoGlow', 0.2), c('xeno400', 'xenoGlow', 0.35), c('xenoGlow', 'alienMoon100', 0.35), c('ink900', 'xeno600', 0.3)))
    me = bpy.data.meshes.new('d08_xeno')
    n = 96
    verts, faces, uvs = [], [], []
    for j in range(n + 1):
        for i in range(n + 1):
            verts.append(tuple(hull_point(M, HER_L[0] + (i / n - 0.5) * size, HER_L[1] + (j / n - 0.5) * size, 0.06)))
    for j in range(n):
        for i in range(n):
            faces.append((j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i))
    me.from_pydata(verts, [], faces)
    uvl = []
    for f in faces:
        for vi in f:
            i, j = vi % (n + 1), vi // (n + 1)
            uvl += [i / n, j / n]
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(uvl, np.float32))
    me.materials.append(ink)
    xeno = bpy.data.objects.new('d08_xeno', me)
    s.sc.collection.objects.link(xeno)
    xeno.visible_shadow = False
    grow = ink.node_tree.nodes['grow'].outputs[0]
    sm_d, sm_m, sm_l = c('xeno600', 'ink800', 0.35), c('xeno600', 'zyrrViolet', 0.45), c('zyrrViolet', 'alienSky300', 0.45)
    cols_ = [FX.Plume(s, 'd08_col%d' % k, (x, 70.0, -10.0), sm_d, sm_l, rim=c('alienSky300', 'sunDawn', 0.5), n=34, rise=rise, wind=wind, size=(wd[0] * 2.2, wd[1] * 2.4), seed=3 + 5 * k)
             for k, (x, rise, wd, wind) in enumerate(((-60.0, 640.0, (22.0, 120.0), (-420.0, 60.0)), (90.0, 580.0, (18.0, 100.0), (-380.0, 40.0))))]
    # Leuchthof um ihre Fuesse, waechst mit dem Xeno-Boden (additiv, Ursprung hinter ihr) / glow halo around her feet, grows with the xeno ground
    hm = W.sprite_mat('d08_halo', attr_col=True, add=True, shape='disc', keep=1.0)
    hb = W.MeshB()
    for k, (sz, col_, a) in enumerate(((9.0, c('xenoGlow', 'zyrrViolet', 0.4), 0.45), (4.5, c('xenoGlow', 'alienMoon100', 0.3), 0.5))):
        hb.card((0.0, 0.0, 0.0), sz, sz * 0.32, tuple(cam0), col_, mat=0, alpha=a)
    halo = hb.build(s, 'd08_halo', [hm], weld=False, shadow=False)
    halo.location = her + (her - cam0).normalized() * 0.6 + Vector((0, 0, 0.15))
    spores = AT.Particles(s, 'd08_spores', 120, ((her.x - 8, her.y - 10, her.z), (her.x + 8, her.y + 6, her.z + 5)), (0.2, 0.1, 0.35), (0.012, 0.03), c('xenoGlow', 'alienMoon100', 0.4), mode='ember', seed=4, sway=0.3)
    ash = AT.Particles(s, 'd08_ash', 160, ((her.x - 10, her.y - 12, her.z), (her.x + 10, her.y + 8, her.z + 7)), (-0.8, 0.1, -0.2), (0.012, 0.03), c('ash600', 'xeno600', 0.4), mode='flake', seed=6, sway=0.4, shape='disc')
    # Gegenlicht: breiter goldener Saum, dazu Licht vom leuchtenden Boden von unten / back light: a wide gold rim, plus light from the glowing ground below
    A.haze_all(s, LD.lin('alienSky300', 'sunDawn', 0.25), start=30.0, dist=420.0, amount=0.75)
    A.rim_units(s, d, LD.lin('sunDawn', 'yellow400', 0.35), width=0.6, amount=1.3)
    K.bounce_units(s, LD.lin('xenoGlow', 'zyrrViolet', 0.35), 0.5)
    W.haze(s, c('xeno600', 'alienSky300', 0.4), start=30.0, dist=520.0, amount=0.6, hfloor=0.7, hscale=260.0, ink=0.85)

    def update(t):
        fig.update(t)
        p = L.ease_io(L.clamp(t / DUR))
        # langsames Hochfahren: von Fusshoehe auf Brusthoehe, leicht heran / slow crane up
        pos = cam0 + Vector((-0.25 * p, 0.0, 1.2 * p))
        tgt = her + Vector((0.0, 0.0, 1.15 + 0.4 * p))
        s.look(pos, tgt)
        g = 0.02 + 0.8 * L.ease_out(L.seg(t, T_SPREAD, DUR)) ** 0.9
        grow.default_value = g
        halo.scale = (0.35 + 1.0 * g,) * 3
        for cc in cols_:
            cc.update(t)
        spores.update(t)
        ash.update(t)
        W.clock(t)
    s.on(update)
    return s
