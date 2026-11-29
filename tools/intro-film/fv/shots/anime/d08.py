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
    rot, d = A.sun_rot(-96.0, 13.0)
    s.sunlight(rot=tuple(rot))
    s.toon.set_light(A.lin(c(c('zyrrViolet', 'sky800', 0.45), 'alienSky300', 0.15)), A.lin(c('desert300', 'alienSky300', 0.42) * 0.92),
                     tuple(v * 1.12 for v in A.lin(c('sunDawn', 'paper50', 0.45))[:3]) + (1,))
    s.toon.t1.default_value, s.toon.t2.default_value = 0.1, 0.4
    # Kamera tiefer auf der Schale, zur Kante hin, mit Blick hinauf zu ihr und zur Kathedrale / camera lower on the shell, looking up at her and the cathedral
    cam0 = hull_point(M, HER_L[0] + 2.4, HER_L[1] + 6.2, 0.4)
    sky, spec = SF.violet_morning(s, (cam0.x, cam0.y, 0.0), name='sky_d08', scale=SKY_SCALE, az=(-80.0, 100.0), el=(-6.0, 70.0))
    cols = SF.morning_cols()
    mid_area = (-1700.0, -1000.0, 1700.0, 1400.0)
    S.ground(s, H, (3400.0, 2400.0), (340, 240), SF.paint_desert(mid_area, 4096, H, -52.0, cols, seed=5, ripples=False, name='d05_mid'), mid_area, name='d08_mid', loc=(0.0, 200.0, -0.3))
    obs, mats = SF.build_wreck(s, cam0, at=STAND_AT, flat_at=FLAT_AT)

    # Ueberlebende: Graue der Zyrr kriechen hinter ihr aus einem Bruch in der Schale / survivors: Zyrr greys crawl out of a breach in the shell behind her
    greys = []
    for i, (dx, dy, r) in enumerate(((-4.0, -9.0, 20.0), (-1.5, -12.0, 5.0), (2.5, -10.5, -10.0), (5.0, -14.0, 15.0), (-6.5, -15.0, 30.0), (1.0, -17.0, 0.0))):
        p = hull_point(M, HER_L[0] + dx, HER_L[1] + dy)
        greys.append(L.unit(s, 'grey_zyrr', loc=tuple(p), rot=r + 180.0, scale=0.16))
    # Bruch: abgehobene Schalenplatten um eine dunkle Oeffnung / breach: lifted shell plates around a dark opening
    mb = W.MeshB()
    R = np.random.default_rng(9)
    bc = hull_point(M, HER_L[0] + 1.0, HER_L[1] - 15.0, 0.2)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        p = hull_point(M, HER_L[0] + 1.0 + math.cos(a) * 7.0, HER_L[1] - 15.0 + math.sin(a) * 4.5, 0.1)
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
    fig = SFF.make(s, 'zyrr', loc=tuple(her), rot=face_rot - 14.0, pose=PS.XYL_STAND, t=0.0)
    fig.layer(P.breathe(0.7, phase=0.3))
    fig.layer(P.sway(0.4))
    fig.track([(0.0, PS.XYL_STAND), (T_REACH, PS.XYL_STAND), (T_REACH + 1.0, PS.XYL_REACH, L.ease_io), (DUR, PS.XYL_REACH)])
    LD.face_keys(fig, SFF.FIGS['zyrr'], [(0.0, 'resolve', 0.0), (T_REACH + 0.6, 'resolve', 1.0)], step=True)
    # Xeno-Boden: Scheibe am Boden um ihre Fuesse, Ausbreitung ueber die Zeitkarte / xeno ground: a disc on the ground around her feet
    size = 30.0
    gmap = W.image('d08_growth', FX.growth_map(2048, 13, tendrils=11), srgb=False)
    ink = FX.ink_spread_mat(s, 'd08_xeno', gmap, (c('xeno600', 'zyrrViolet', 0.3), c('xeno400', 'zyrrViolet', 0.4), A.hexc('xenoGlow'), c('ink900', 'xeno600', 0.3)))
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
    cols_ = [FX.Plume(s, 'd08_col%d' % k, (x, 70.0, -10.0), sm_d, sm_l, rim=c('alienSky300', 'sunDawn', 0.5), n=18, rise=rise, wind=wind, size=(wd[0] * 2.2, wd[1] * 2.4), seed=3 + 5 * k)
             for k, (x, rise, wd, wind) in enumerate(((-60.0, 640.0, (22.0, 120.0), (-420.0, 60.0)), (90.0, 580.0, (18.0, 100.0), (-380.0, 40.0))))]
    spores = AT.Particles(s, 'd08_spores', 120, ((her.x - 8, her.y - 10, her.z), (her.x + 8, her.y + 6, her.z + 5)), (0.2, 0.1, 0.35), (0.012, 0.03), c('xenoGlow', 'alienMoon100', 0.4), mode='ember', seed=4, sway=0.3)
    ash = AT.Particles(s, 'd08_ash', 160, ((her.x - 10, her.y - 12, her.z), (her.x + 10, her.y + 8, her.z + 7)), (-0.8, 0.1, -0.2), (0.012, 0.03), c('ash600', 'xeno600', 0.4), mode='flake', seed=6, sway=0.4, shape='disc')
    LD.finish(s, d, LD.lin('alienSky300', 'sunDawn', 0.25), LD.lin('sunDawn', 'flash100', 0.4), LD.lin('xeno600', 'desert300', 0.3), haze_range=(30.0, 420.0, 0.75), rim_width=0.6, bounce_amount=0.24)
    W.haze(s, c('alienSky300', 'sunDawn', 0.25), start=30.0, dist=420.0, amount=0.78, hfloor=0.7, hscale=260.0, ink=0.85)

    def update(t):
        fig.update(t)
        p = L.ease_io(L.clamp(t / DUR))
        # langsames Hochfahren: von Fusshoehe auf Brusthoehe, leicht heran / slow crane up
        pos = cam0 + Vector((-0.3 * p, 0.0, 1.7 * p))
        tgt = her + Vector((0.0, 0.0, 1.0 + 0.55 * p))
        s.look(pos, tgt)
        grow.default_value = 0.02 + 0.8 * L.ease_out(L.seg(t, T_SPREAD, DUR)) ** 0.9
        for cc in cols_:
            cc.update(t)
        spores.update(t)
        ash.update(t)
        W.clock(t)
    s.on(update)
    return s
