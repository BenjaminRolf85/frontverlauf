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
# Standort auf dem Sand vor dem Rand der liegenden Haelfte (Welt wie D05) / standing point on the sand before the rim of the lying half (world as D05)
HER = Vector((-150.0, -60.0, 0.0))
T_REACH, T_SPREAD = 0.8, 1.1


def build():
    s = L.Shot(DUR)
    c = A.cmix
    s.cam.data.lens = 30
    s.cam.data.clip_start, s.cam.data.clip_end = 0.1, 16000.0
    H = SF.crater_height
    her = Vector((HER.x, HER.y, H(HER.x, HER.y)))
    rot, d = A.sun_rot(-96.0, 13.0)
    s.sunlight(rot=tuple(rot))
    s.toon.set_light(A.lin(c(c('zyrrViolet', 'sky800', 0.45), 'alienSky300', 0.15)), A.lin(c('desert300', 'alienSky300', 0.42) * 0.92),
                     tuple(v * 1.12 for v in A.lin(c('sunDawn', 'paper50', 0.45))[:3]) + (1,))
    s.toon.t1.default_value, s.toon.t2.default_value = 0.1, 0.4
    cam0 = her + Vector((3.2, -6.4, 0.35))
    sky, spec = SF.violet_morning(s, (cam0.x, cam0.y, 0.0), name='sky_d08', scale=SKY_SCALE, az=(-50.0, 90.0), el=(-6.0, 62.0))
    cols = SF.morning_cols()
    near = (her.x - 60.0, her.y - 40.0, her.x + 60.0, her.y + 80.0)
    S.ground(s, lambda x, y: H(x, y) + 0.02, (120.0, 120.0), (240, 240), SF.paint_desert(near, 4096, H, -52.0, cols, seed=41, ripples=True, crater=False, name='d08_near'),
             near, name='d08_near', loc=((near[0] + near[2]) / 2, (near[1] + near[3]) / 2, 0.0))
    mid_area = (-1700.0, -1000.0, 1700.0, 1400.0)
    S.ground(s, H, (3400.0, 2400.0), (340, 240), SF.paint_desert(mid_area, 4096, H, -52.0, cols, seed=5, ripples=False, name='d05_mid'), mid_area, name='d08_mid', loc=(0.0, 200.0, -0.3))
    obs, mats = SF.build_wreck(s, cam0, at=(0.0, 180.0, 0.0), flat_at=(60.0, 330.0, 0.0))
    # Ueberlebende: Graue der Zyrr kriechen aus einem Bruch hinter ihr / survivors: Zyrr greys crawl out of a breach behind her
    greys = []
    for i, (dx, dy, r) in enumerate(((-4.0, 9.0, 200.0), (-1.5, 12.0, 185.0), (2.5, 10.5, 170.0), (5.0, 14.0, 195.0), (-6.5, 15.0, 210.0), (1.0, 17.0, 180.0))):
        p = her + Vector((dx, dy, 0.0))
        greys.append(L.unit(s, 'grey_zyrr', loc=(p.x, p.y, H(p.x, p.y)), rot=r, scale=0.16))
    # Bruch: liegende Rumpfplatten um eine dunkle Oeffnung / breach: lying hull plates around a dark opening
    mb = W.MeshB()
    R = np.random.default_rng(9)
    for i in range(14):
        a = i / 14 * 2 * math.pi
        x, y = her.x + 1.0 + math.cos(a) * 7.0, her.y + 14.0 + math.sin(a) * 4.0
        w_, d_ = R.uniform(3, 6), R.uniform(2, 4)
        mb.push(x, y, H(x, y) - 0.4, rot=math.degrees(a) + R.uniform(-20, 20))
        mb.push(0, 0, 0)
        mb.stack[-1] = mb.stack[-1] @ Matrix.Rotation(math.radians(R.uniform(10, 35)), 4, 'X')
        mb.box(-w_ / 2, -d_ / 2, 0.0, w_ / 2, d_ / 2, 0.5, c('zyrrViolet', 'xeno600', 0.3 + 0.1 * (i % 2)), SF.SH_PLATE, bay=6.0, floor=3.5)
        mb.pop()
        mb.pop()
    mb.build(s, 'd08_breach', mats, ink=1.1, cam=cam0)
    # Xyl'Tharra / Xyl'Tharra
    fig = SFF.make(s, 'zyrr', loc=tuple(her), rot=-14.0, pose=PS.XYL_STAND, t=0.0)
    fig.layer(P.breathe(0.7, phase=0.3))
    fig.layer(P.sway(0.4))
    fig.track([(0.0, PS.XYL_STAND), (T_REACH, PS.XYL_STAND), (T_REACH + 1.0, PS.XYL_REACH, L.ease_io), (DUR, PS.XYL_REACH)])
    LD.face_keys(fig, SFF.FIGS['zyrr'], [(0.0, 'resolve', 0.0), (T_REACH + 0.6, 'resolve', 1.0)], step=True)
    # Xeno-Boden: Scheibe am Boden um ihre Fuesse, Ausbreitung ueber die Zeitkarte / xeno ground: a disc on the ground around her feet
    size = 40.0
    gmap = W.image('d08_growth', FX.growth_map(1024, 13, tendrils=11), srgb=False)
    ink = FX.ink_spread_mat(s, 'd08_xeno', gmap, (c('xeno600', 'zyrrViolet', 0.3), c('xeno400', 'zyrrViolet', 0.4), A.hexc('xenoGlow'), c('ink900', 'xeno600', 0.3)))
    me = bpy.data.meshes.new('d08_xeno')
    n = 96
    verts, faces, uvs = [], [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = her.x + (i / n - 0.5) * size, her.y + (j / n - 0.5) * size
            verts.append((x, y, H(x, y) + 0.05))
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
    sm_d, sm_m, sm_l = c('xeno600', 'ink800', 0.4), c('zyrrViolet', 'smoke700', 0.5), c('alienSky300', 'sunDawn', 0.45)
    cols_ = [AT.Column(s, 'd08_col%d' % k, (x, 70.0, 175.0), sm_d, sm_m, sm_l, width=wd, rise=rise, wind=wind, speed=0.03, seed=3 + k, keep=0.4)
             for k, (x, rise, wd, wind) in enumerate(((-60.0, 520.0, (18.0, 110.0), (-420.0, 60.0)), (70.0, 460.0, (14.0, 90.0), (-380.0, 40.0))))]
    spores = AT.Particles(s, 'd08_spores', 120, ((her.x - 8, her.y - 6, her.z), (her.x + 8, her.y + 10, her.z + 5)), (0.2, 0.1, 0.35), (0.012, 0.03), c('xenoGlow', 'alienMoon100', 0.4), mode='ember', seed=4, sway=0.3)
    ash = AT.Particles(s, 'd08_ash', 160, ((her.x - 10, her.y - 8, her.z), (her.x + 10, her.y + 12, her.z + 7)), (-0.8, 0.1, -0.2), (0.012, 0.03), c('ash600', 'xeno600', 0.4), mode='flake', seed=6, sway=0.4, shape='disc')
    LD.finish(s, d, LD.lin('alienSky300', 'zyrrViolet', 0.3), LD.lin('sunDawn', 'alienSky300', 0.3), LD.lin('xeno600', 'desert300', 0.3), haze_range=(30.0, 900.0, 0.75), rim_width=0.4, bounce_amount=0.24)
    W.haze(s, c('alienSky300', 'zyrrViolet', 0.3), start=60.0, dist=1500.0, amount=0.82, hfloor=0.6, hscale=260.0, ink=0.8)

    def update(t):
        fig.update(t)
        p = L.ease_io(L.clamp(t / DUR))
        # langsames Hochfahren: von Fusshoehe auf Brusthoehe, leicht heran / slow crane up
        pos = cam0 + Vector((-0.4 * p, 0.8 * p, 1.9 * p))
        tgt = her + Vector((0.0, 0.0, 1.05 + 0.6 * p))
        s.look(pos, tgt)
        grow.default_value = 0.02 + 0.8 * L.ease_out(L.seg(t, T_SPREAD, DUR)) ** 0.9
        for cc in cols_:
            cc.update(t)
        spores.update(t)
        ash.update(t)
        W.clock(t)
    s.on(update)
    return s
