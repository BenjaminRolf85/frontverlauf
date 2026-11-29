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
from mathutils import Matrix, Vector

from ... import anime as A
from ... import atmo as AT
from ... import lib as L
from ... import scenery as S
from ... import starfall as SF
from ... import starfall_fx as FX
from ... import world as W

DUR = 5.0
SKY_SCALE = float(os.environ.get('FV_SKY', '1.0'))
SUN = (-52.0, 2.2)       # gemalte Sonne / painted sun
LIGHT = (-96.0, 13.0)    # Lichtbaender von links / band light from the left
H = SF.crater_height


def cam_pos(p):
    x, y = -44.0 + 8.0 * p, -590.0 + 22.0 * p
    return Vector((x, y, H(x, y) + 13.0 + 0.8 * p))


AIM = Vector((4.0, 60.0, 78.0))
# Spaeher auf dem Kraterwall / scouts on the crater rim
SCOUTS = Vector((-62.0, -488.0, 0.0))


def scouts(s, cam):
    """
    Spaeher Verdans: ein Gelaendewagen mit Wimpel, drei Soldaten (einer zeigt, einer kniet mit dem Gewehr, einer ruft).
    Im Bild 30-40 Bildpunkte hoch: gebackene Figuren. / Verdan's scouts: an off-road car with a pennant, three soldiers.
    """
    from ... import people as PE
    from ... import poses as PO
    from ... import poses_people as PP
    c = A.cmix
    crowd = PE.Crowd(s, cam, near=0.0, mid=400.0, sway=0.0)
    coat, helm = c('olive700', 'smoke700', 0.3), c('olive700', 'ink700', 0.35)
    for dx, dy, rot, pose, key in ((0.0, 0.0, 165.0, {**PO.KORVAT_POINT, 'head': [-4, 0, 10]}, 'POINT'), (2.2, 1.4, 190.0, PP.AIM_KNEEL, 'KNEEL'), (-2.0, 2.6, 150.0, PP.CALL, 'CALL'),
                                   (6.5, -3.0, 175.0, PO.STAND, 'STAND')):
        x, y = SCOUTS.x + dx, SCOUTS.y + dy
        crowd.add('soldier', (x, y, H(x, y)), rot=rot, pose=pose, key=key, colours={'top': coat, 'hat': helm})
    crowd.build()
    jx, jy = SCOUTS.x + 9.0, SCOUTS.y - 6.0
    jeep = L.unit(s, 'hulk_jeep_korvat', loc=(jx, jy, H(jx, jy)), rot=200.0, scale=0.5, tint=None)
    flag = AT.Flag(s, (jx - 0.6, jy + 0.8, H(jx, jy) + 3.4), 1.1, 0.6, 'verdanRed', stripe=('verdanWhite', lambda u, v: 0.38 < v < 0.62), wind=(-1.0, 0.2), seed=3, amp=0.8, nx=10, ny=3)
    return crowd, flag


def debris(s, cam, mats):
    """
    Truemmer im Vordergrund und am Wall: halb begrabene Rumpfplatten, ein abgebrochener Chitin-Dorn ragt schraeg aus dem
    Sand, zwei brennen noch. / debris in the foreground and on the rim: half-buried hull plates, a snapped chitin spine
    sticks out of the sand at a slant, two still burn.
    """
    from ... import props as PR
    c = A.cmix
    R = np.random.default_rng(31)
    mb = W.MeshB()
    hull = SF.Hull.__new__(SF.Hull)
    hull.mb = mb
    fires = []
    for i, (x, y, w_, d_, tilt) in enumerate(((-58.0, -548.0, 9.0, 5.0, 28.0), (-20.0, -540.0, 5.0, 3.0, 18.0), (-90.0, -520.0, 14.0, 7.0, 35.0), (40.0, -515.0, 11.0, 6.0, 22.0),
                                             (-30.0, -505.0, 6.0, 4.0, 40.0), (75.0, -540.0, 7.0, 4.0, 15.0), (-120.0, -560.0, 8.0, 4.0, 25.0))):
        z = H(x, y) - 0.6
        mb.push(x, y, z, rot=R.uniform(0, 360))
        mb.stack[-1] = mb.stack[-1] @ Matrix.Rotation(math.radians(tilt), 4, 'X')
        SF.shard(mb, w_, d_, 0.7, c('zyrrViolet', 'scorch900', 0.3 + 0.1 * (i % 2)), R)
        mb.pop()
        if i in (2, 3):
            fires.append(PR.Fire(s, 'd05_fire%d' % i, (x, y, H(x, y) + 0.8), width=2.2, height=2.8, n=8, seed=i))
    # Chitin-Dorn links vorn / chitin spine at the front left
    base = Vector((-34.0, -556.0, H(-34.0, -556.0) - 1.0))
    hull.cone(base, Vector((0.55, 0.35, 0.75)), 1.6, 14.0, c('rock600', 'xeno600', 0.45), SF.SH_CHITIN, seg=8, curl=Vector((0.3, 0.0, -0.1)))
    ob = mb.build(s, 'd05_debris', mats, ink=1.3, cam=cam)
    return fires


def build():
    s = L.Shot(DUR)
    c = A.cmix
    s.cam.data.lens = 30
    s.cam.data.clip_start, s.cam.data.clip_end = 1.0, 16000.0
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
    near_area = (cam0.x - 200.0, cam0.y - 20.0, cam0.x + 200.0, cam0.y + 180.0)
    S.ground(s, lambda x, y: H(x, y) + 0.15, (400.0, 200.0), (320, 160), SF.paint_desert(near_area, 4096, H, SUN[0], cols, seed=7, ripples=True, crater=False, name='d05_near', lam=1.0),
             near_area, name='d05_near', loc=((near_area[0] + near_area[2]) / 2, (near_area[1] + near_area[3]) / 2, 0.0))
    obs, mats = SF.build_wreck(s, cam0, at=(0.0, 60.0, -44.0), flat_at=(-120.0, -150.0, -30.0))
    crowd, flag = scouts(s, cam0)
    fires = debris(s, cam0, mats)
    vultures = AT.Birds(s, 'd05_birds', 7, (-40.0, -40.0, 240.0), 90.0, c('ink800', 'xeno600', 0.3), size=(2.2, 3.0), speed=12.0, seed=5, spread_z=30.0)
    sand = AT.Particles(s, 'd05_sand', 160, ((cam0.x - 30, cam0.y + 8, cam0.z - 6), (cam0.x + 40, cam0.y + 60, cam0.z + 2)), (-3.0, 0.6, 0.3), (0.02, 0.06),
                        c('desert300', 'alienSky300', 0.4), mode='flake', seed=9, sway=0.5, alpha=0.7, shape='disc')
    embers = AT.Particles(s, 'd05_embers', 50, ((-100, -530, 0), (60, -500, 14)), (0.8, 0.4, 1.6), (0.08, 0.18), c('fire400', 'xenoGlow', 0.3), mode='ember', seed=3, sway=0.6)
    # Rauch aus der Bruchkante / smoke from the break
    sm_d, sm_m, sm_l = c('ink800', 'xeno600', 0.45), c('xeno600', 'ink800', 0.25), c('zyrrViolet', 'alienSky300', 0.25)
    cols_ = []
    for k, (x, rise, wd, wind) in enumerate(((-60.0, 640.0, (16.0, 80.0), (-420.0, 60.0)), (90.0, 580.0, (12.0, 64.0), (-380.0, 40.0)), (-170.0, 380.0, (8.0, 44.0), (-260.0, 20.0)))):
        cols_.append(FX.Plume(s, 'd05_col%d' % k, (x, 70.0, -10.0), sm_d, sm_l, rim=c('alienSky300', 'sunDawn', 0.5), n=18, rise=rise, wind=wind, size=(wd[0] * 2.2, wd[1] * 2.4), seed=3 + 5 * k))
    # violette Glut am Fuss des Rumpfs hinter dem Wall (additiv) / violet glow at the hull's foot behind the rim (additive)
    gm = W.sprite_mat('d05_glow', attr_col=True, add=True, shape='disc', keep=0.9)
    gl = W.MeshB()
    for x, w_, h_, col_, a in ((0.0, 900.0, 260.0, c('zyrrViolet', 'xenoGlow', 0.5), 0.55), (-40.0, 420.0, 120.0, c('xenoGlow', 'alienMoon100', 0.4), 0.6), (120.0, 300.0, 90.0, A.hexc('xenoGlow'), 0.5)):
        gl.card((x, 55.0, -10.0), w_, h_, tuple(cam0), col_, mat=0, alpha=a)
    gl.build(s, 'd05_glow', [gm], weld=False, shadow=False)
    W.haze(s, c('alienSky300', 'zyrrViolet', 0.3), start=260.0, dist=2600.0, amount=0.8, hfloor=0.6, hscale=260.0, ink=0.8)

    def update(t):
        p = L.ease_io(L.clamp(t / DUR))
        pos = cam_pos(p)
        s.look(pos, AIM + Vector((0, 0, -4.0 * p)))
        W.clock(t)
        for cc in cols_:
            cc.update(t)
        flag.update(t)
        for f in fires:
            f.update(t)
        vultures.update(t)
        sand.update(t)
        embers.update(t)
    s.on(update)
    return s
