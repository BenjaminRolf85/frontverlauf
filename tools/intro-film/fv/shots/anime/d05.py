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


# Probe-Varianten ueber FV_D05 (x0,y0,x1,y1,Hoehe,Spaeher-x,Spaeher-y) / test variants via FV_D05
_V = [float(v) for v in os.environ.get('FV_D05', '-16,-446,-13,-438,9,-8,-421').split(',')]


def cam_pos(p):
    # tief am Hang hinter dem Kraterwall, langsam hinauf: die Spaeher stehen nah vor uns auf dem Wall, dahinter der Krater
    # low on the slope behind the crater rim, slowly up: the scouts stand close in front of us on the rim, the crater beyond
    x, y = _V[0] + (_V[2] - _V[0]) * p, _V[1] + (_V[3] - _V[1]) * p
    return Vector((x, y, H(x, y) + _V[4] + 1.5 * p))


AIM = Vector((-20.0, 60.0, 44.0))
# Spaeher am Hang des Walls, etwa 22 m vor der Kamera (lesbar als Soldaten Verdans) / scouts on the rim's slope, about 22 m ahead
SCOUTS = Vector((_V[5], _V[6], 0.0))
JEEP = (SCOUTS.x + 13.0, SCOUTS.y + 4.0)   # rechts hinter den Spaehern, klein / right behind the scouts, small
STAND_AT = (0.0, 60.0, -44.0)
STAND_YAW = 40.0          # schraeg zur Kamera: wir sehen den Rumpf entlang / oblique: we look along the hull
FLAT_AT = (-120.0, -150.0, -30.0)


def scouts(s, cam):
    """
    Spaeher Verdans: ein Gelaendewagen mit Wimpel, vier Soldaten (einer zeigt, einer kniet mit dem Gewehr, einer ruft,
    einer steht mit dem Fernglas). Im Bild etwa 45 Bildpunkte hoch: gebackene Figuren.
    Verdan's scouts: an off-road car with a pennant, four soldiers. About 45 pixels tall: baked figures.
    """
    from ... import people as PE
    from ... import poses as PO
    from ... import poses_people as PP
    c = A.cmix
    crowd = PE.Crowd(s, cam, near=0.0, mid=400.0, sway=0.0)
    coat, helm = c('olive700', 'smoke700', 0.3), c('olive700', 'ink700', 0.35)
    for dx, dy, rot, pose, key in ((0.0, 0.0, 165.0, {**PO.KORVAT_POINT, 'head': [-4, 0, 10]}, 'POINT'), (2.2, 1.4, 190.0, PP.AIM_KNEEL, 'KNEEL'), (-2.0, 2.6, 150.0, PP.CALL, 'CALL'),
                                   (5.0, -2.4, 175.0, PO.STAND, 'STAND')):
        x, y = SCOUTS.x + dx, SCOUTS.y + dy
        crowd.add('soldier', (x, y, H(x, y)), rot=rot, pose=pose, key=key, colours={'top': coat, 'hat': helm})
    crowd.build()
    jx, jy = JEEP
    jeep = L.unit(s, 'hulk_jeep_korvat', loc=(jx, jy, H(jx, jy)), rot=200.0, scale=0.5, tint=None)
    # Wimpel Verdans an einer in den Sand gesteckten Stange bei den Spaehern / Verdan's pennant on a pole planted in the sand by the scouts
    fx_, fy_ = SCOUTS.x + 3.2, SCOUTS.y + 2.4
    fz = H(fx_, fy_)
    pm = W.MeshB()
    pm.ink = 0.6
    pm.tube((fx_, fy_, fz - 0.3), (fx_, fy_, fz + 3.0), 0.035, c('timber600', 'ink700', 0.3), n=5)
    pm.build(s, 'd05_pole', [W.arch_mat(s, name='d05_pole_mat')], ink=1.0, cam=cam)
    flag = AT.Flag(s, (fx_, fy_, fz + 2.95), 1.1, 0.6, 'verdanRed', stripe=('verdanWhite', lambda u, v: 0.38 < v < 0.62), wind=(-1.0, 0.2), seed=3, amp=0.8, nx=10, ny=3)
    return crowd, flag


def near_marks(cv):
    """
    Spuren im nahen Sand: Reifenspuren des Wagens (zwei Rillen mit hellem Wulst), Fussspuren der Spaeher, Ascheschlieren
    im Wind. / tracks in the near sand: the car's tyre tracks, the scouts' footprints, ash streaks in the wind.
    """
    c = A.cmix
    R = np.random.default_rng(17)
    dark, lip, ash = c('desert500', 'xeno600', 0.55), c('desert300', 'sunDawn', 0.5), c('ash600', 'xeno600', 0.4)
    jx, jy = JEEP
    # Bahn des Wagens: von hinten links hinter der Kamera herauf zum Wagen / the car's path up to the car
    path = [(jx + 60.0 - 60.0 * t + 10.0 * math.sin(t * 2.6), jy - 70.0 + 70.0 * t) for t in np.linspace(0, 1, 60)]
    for off in (-0.85, 0.85):
        pts = []
        for (x0, y0), (x1, y1) in zip(path[:-1], path[1:]):
            d = Vector((x1 - x0, y1 - y0, 0)).normalized()
            n = Vector((-d.y, d.x, 0))
            pts.append(((x0 + n.x * off, y0 + n.y * off), (x1 + n.x * off, y1 + n.y * off), n))
        for a, b, n in pts:
            cv.line((a[0] + n.x * 0.32, a[1] + n.y * 0.32), (b[0] + n.x * 0.32, b[1] + n.y * 0.32), 0.18, lip, 0.7)
            cv.line(a, b, 0.32, dark, 0.75)
        # Profil: kurze Querstriche / tread: short cross marks
        for a, b, n in pts[::1]:
            for t in np.linspace(0, 1, 4)[:-1]:
                p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                cv.line((p[0] - n.x * 0.18, p[1] - n.y * 0.18), (p[0] + n.x * 0.18, p[1] + n.y * 0.18), 0.08, c(dark, 'ink800', 0.3), 0.6)
    # Fussspuren vom Wagen zu den Soldaten und vor zum Rand / footprints from the car to the soldiers and on to the rim
    for (x0, y0), (x1, y1) in (((jx, jy), (SCOUTS.x, SCOUTS.y)), ((jx - 1, jy), (SCOUTS.x + 2.2, SCOUTS.y + 1.4)), ((SCOUTS.x, SCOUTS.y), (SCOUTS.x - 6, SCOUTS.y + 24))):
        ln = math.hypot(x1 - x0, y1 - y0)
        d = ((x1 - x0) / ln, (y1 - y0) / ln)
        for i in range(int(ln / 0.75)):
            sd = 0.14 if i % 2 else -0.14
            p = (x0 + d[0] * i * 0.75 - d[1] * sd, y0 + d[1] * i * 0.75 + d[0] * sd)
            cv.disc(p, 0.085, dark, 0.8, squash=1.9)
            cv.disc((p[0] + 0.05, p[1] + d[1] * 0.2), 0.06, lip, 0.45, squash=1.6)
    # Ascheschlieren im Wind (von rechts nach links) / ash streaks in the wind
    x0, y0, x1, y1 = cv.area if hasattr(cv, 'area') else (jx - 150, jy - 80, jx + 250, jy + 120)
    for i in range(70):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        ln = R.uniform(4, 22)
        cv.line((x, y), (x - ln * 0.94, y - ln * 0.34 + R.uniform(-1, 1)), R.uniform(0.15, 0.9), ash, R.uniform(0.25, 0.55))


def debris(s, cam, mats):
    """
    Truemmerfeld: halb begrabene Rumpfplatten vom Vordergrund bis zum Wall, abgebrochene Chitin-Dornen liegen im Sand,
    eine grosse Platte ganz nah vor der Kamera; einige brennen noch. / debris field: half-buried hull plates from the
    foreground to the rim, snapped chitin spines lie in the sand, a big plate right in front of the camera; some still burn.
    """
    from ... import props as PR
    c = A.cmix
    R = np.random.default_rng(31)
    mb = W.MeshB()
    hull = SF.Hull.__new__(SF.Hull)
    hull.mb = mb
    fires = []
    items = [(-58.0, -408.0, 9.0, 5.0, 28.0), (-4.0, -398.0, 5.0, 3.0, 18.0), (-110.0, -392.0, 14.0, 7.0, 35.0), (40.0, -385.0, 11.0, 6.0, 22.0),
             (-30.0, -372.0, 6.0, 4.0, 40.0), (75.0, -402.0, 7.0, 4.0, 15.0), (-140.0, -410.0, 8.0, 4.0, 25.0)]
    # Truemmerfeld im Krater bis zum Rumpf (zufaellig, nach hinten groesser) / the debris field in the crater up to the hull
    for i in range(70):
        y = float(R.uniform(-380.0, -40.0))
        x = float(R.uniform(-340.0, 320.0)) * (0.55 + 0.45 * (y + 380.0) / 340.0)
        w_ = float(R.uniform(3.0, 14.0)) * (1.0 + (y + 380.0) / 220.0)
        items.append((x, y, w_, w_ * float(R.uniform(0.4, 0.7)), float(R.uniform(8.0, 60.0))))
    for i, (x, y, w_, d_, tilt) in enumerate(items):
        z = H(x, y) - 0.6
        mb.push(x, y, z, rot=R.uniform(0, 360))
        mb.stack[-1] = mb.stack[-1] @ Matrix.Rotation(math.radians(tilt), 4, 'X')
        SF.shard(mb, w_, d_, 0.7 if w_ < 12 else 1.4, c('zyrrViolet', 'scorch900', 0.3 + 0.1 * (i % 2)), R)
        mb.pop()
        if i in (2, 3, 12, 21, 33):
            fires.append(PR.Fire(s, 'd05_fire%d' % i, (x, y, H(x, y) + 0.8), width=2.2 if i < 7 else 5.0, height=2.8 if i < 7 else 7.0, n=8, seed=i))
    # Chitin-Dorn links vorn / chitin spine at the front left
    base = Vector((-50.0, -424.0, H(-50.0, -424.0) - 1.0))
    hull.cone(base, Vector((0.55, 0.35, 0.75)), 1.2, 9.0, c('rock600', 'xeno600', 0.45), SF.SH_CHITIN, seg=8, curl=Vector((0.3, 0.0, -0.1)), cut=0.7)
    # abgebrochene grosse Dornen liegen im Sand (halb begraben) / snapped big spines lie in the sand (half buried)
    for x, y, ang, ln, r0, cut in ((-250.0, -80.0, 160.0, 70.0, 6.0, 0.6), (170.0, -160.0, 30.0, 58.0, 5.5, 0.7), (-110.0, -330.0, 200.0, 44.0, 4.5, 0.55),
                                   (70.0, -404.0, -20.0, 22.0, 3.0, 0.8), (-200.0, -380.0, 120.0, 28.0, 3.2, 0.5), (130.0, -300.0, 75.0, 40.0, 4.2, 0.6)):
        a = math.radians(ang)
        ax = Vector((math.cos(a), math.sin(a), 0.12))
        hull.cone(Vector((x, y, H(x, y) - r0 * 0.35)), ax, r0, ln, c('rock600', 'xeno600', 0.45), SF.SH_CHITIN, seg=8, curl=Vector((0, 0, -0.05)), cut=cut)
    ob = mb.build(s, 'd05_debris', mats, ink=1.3, cam=cam)
    # die grosse Platte ganz vorn rechts: eigene Linie, dicker / the big plate right at the front: its own mesh
    mb = W.MeshB()
    for x, y, w_, d_, tilt, rot, th in ((SCOUTS.x - 5.0, SCOUTS.y - 8.0, 4.2, 2.6, 52.0, 20.0, 0.3), (SCOUTS.x - 20.0, SCOUTS.y - 6.0, 2.6, 1.4, 24.0, 10.0, 0.2),
                                         (SCOUTS.x + 3.0, SCOUTS.y - 12.0, 1.6, 0.9, 30.0, 140.0, 0.15)):
        mb.push(x, y, H(x, y) - 0.3, rot=rot)
        mb.stack[-1] = mb.stack[-1] @ Matrix.Rotation(math.radians(tilt), 4, 'X')
        SF.shard(mb, w_, d_, th, c('zyrrViolet', 'scorch900', 0.35), R)
        # Spant am Plattenrand (abgerissen) / a frame at the plate's edge (torn off)
        mb.tube((-w_ * 0.4, -d_ * 0.1, th), (w_ * 0.5, d_ * 0.2, th + 0.1), 0.08, c('ink500', 'xeno400', 0.35), n=6)
        mb.pop()
    mb.build(s, 'd05_near_plate', mats, ink=1.6, cam=cam)
    return fires


def build():
    s = L.Shot(DUR)
    c = A.cmix
    s.cam.data.lens = float(os.environ.get('FV_D05LENS', '22'))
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
    # Boden in drei Schichten: fern (grob), Mitte mit Krater, nah am Kamm (fein, mit Spuren) / ground in three layers
    far_area = (-6000.0, -4000.0, 6000.0, 8000.0)
    S.ground(s, lambda x, y: SF.dunes(x, y) * 0.6 - 2.0, (12000.0, 12000.0), (120, 120), SF.paint_desert(far_area, 2048, H, SUN[0], cols, seed=3, ripples=False, crater=False, name='d05_far'),
             far_area, name='d05_far', loc=(0.0, 2000.0, 0.0))
    mid_area = (-1700.0, -1000.0, 1700.0, 1400.0)
    S.ground(s, H, (3400.0, 2400.0), (340, 240), SF.paint_desert(mid_area, 4096, H, SUN[0], cols, seed=5, ripples=False, name='d05_mid'), mid_area, name='d05_mid', loc=(0.0, 200.0, 0.2))
    # nah: 120 x 60 m bei 4096 Bildpunkten (etwa 34 je Meter, Fussspuren lesbar) / near: about 34 px per metre, footprints readable
    near_area = (cam0.x - 60.0, cam0.y - 10.0, cam0.x + 60.0, cam0.y + 50.0)
    S.ground(s, lambda x, y: H(x, y) + 0.12, (120.0, 60.0), (240, 120), SF.paint_desert(near_area, 4096, H, SUN[0], cols, seed=7, ripples=True, crater=False, name='d05_near', lam=1.0,
                                                                                      marks=(near_marks,)),
             near_area, name='d05_near', loc=((near_area[0] + near_area[2]) / 2, (near_area[1] + near_area[3]) / 2, 0.0))
    obs, mats = SF.build_wreck(s, cam0, at=STAND_AT, flat_at=FLAT_AT, stand_yaw=STAND_YAW, wild=True)
    hull = obs['stand_hull']
    M = SF.pose_matrix('stand', STAND_AT, STAND_YAW)

    def hw(x, y, f=1.0, lift=0.0):
        p = hull.pt(x, y)
        return M @ Vector((p[0], p[1], p[2] * f + lift))
    crowd, flag = scouts(s, cam0)
    fires = debris(s, cam0, mats)
    vultures = AT.Birds(s, 'd05_birds', 7, (-40.0, -40.0, 240.0), 90.0, c('ink800', 'xeno600', 0.3), size=(2.2, 3.0), speed=12.0, seed=5, spread_z=30.0)
    sand = AT.Particles(s, 'd05_sand', 160, ((cam0.x - 30, cam0.y + 8, cam0.z - 6), (cam0.x + 40, cam0.y + 60, cam0.z + 2)), (-3.0, 0.6, 0.3), (0.02, 0.06),
                        c('desert300', 'alienSky300', 0.4), mode='flake', seed=9, sway=0.5, alpha=0.7, shape='disc')
    embers = AT.Particles(s, 'd05_embers', 50, ((-100, -400, 10), (60, -360, 30)), (0.8, 0.4, 1.6), (0.08, 0.18), c('fire400', 'xenoGlow', 0.3), mode='ember', seed=3, sway=0.6)
    # Rauch aus den Breschen und der Bruchkante (dichte Saeulen, keine Ballenkette) / smoke from the breaches and the break
    sm_d, sm_m, sm_l = c('ink800', 'xeno600', 0.45), c('xeno600', 'zyrrViolet', 0.4), c('xeno600', 'zyrrViolet', 0.55)
    cols_ = []
    for k, (o, rise, wd, wind) in enumerate(((hw(-80.0, 150.0, 1.0, 6.0), 560.0, (14.0, 70.0), (-380.0, 60.0)), (hw(112.0, 160.0, 1.0, 4.0), 420.0, (9.0, 46.0), (-330.0, 40.0)),
                                             )):
        cols_.append(FX.Plume(s, 'd05_col%d' % k, tuple(o), sm_d, sm_l, rim=c('alienSky300', 'sunDawn', 0.5), n=52, rise=rise, wind=wind, size=(wd[0] * 3.4, wd[1] * 3.0), seed=3 + 5 * k, alpha=0.9))
    # violette Glut aus den Breschen und am Fuss des Rumpfs (additiv) / violet glow from the breaches and at the hull's foot (additive)
    gm = W.sprite_mat('d05_glow', attr_col=True, add=True, shape='disc', keep=0.9)
    gl = W.MeshB()
    for p, w_, h_, col_, a in ((Vector((0.0, 55.0, -10.0)), 900.0, 200.0, c('zyrrViolet', 'xenoGlow', 0.5), 0.45), (hw(-80.0, 95.0, 0.5), 230.0, 200.0, c('xenoGlow', 'zyrrViolet', 0.3), 0.55),
                               (hw(-80.0, 95.0, 0.3), 90.0, 80.0, c('xenoGlow', 'alienMoon100', 0.4), 0.6), (hw(112.0, 138.0, 0.5), 110.0, 90.0, c('xenoGlow', 'zyrrViolet', 0.3), 0.5)):
        gl.card(tuple(p), w_, h_, tuple(cam0), col_, mat=0, alpha=a)
    gl.build(s, 'd05_glow', [gm], weld=False, shadow=False)
    # Staubschichten zwischen den Tiefenebenen und treibende Staubbaenke am Wall / dust layers between the depth planes
    dust_c = c('alienSky300', 'sunDawn', 0.35)
    for y, z0, z1, a in ((-250.0, -90.0, 40.0, 0.14), (-60.0, -90.0, 70.0, 0.12), (300.0, -90.0, 130.0, 0.18)):
        AT.haze_bank(s, (-1600.0, y), (1600.0, y), z0, z1, dust_c, alpha=a, name='d05_bank')
    R = np.random.default_rng(23)
    dimg, duv = AT.puff_atlas('d05_dust', (5, 9, 13), c('desert300', 'alienSky300', 0.35), c('sunDawn', 'flash100', 0.3), size=(384, 128), n=10, soft=20.0)
    dust = []
    for k, (y, n, wd, a, v) in enumerate(((-330.0, 7, 90.0, 0.45, -3.0), (-180.0, 7, 140.0, 0.4, -2.2), (-40.0, 6, 220.0, 0.36, -1.6))):
        items = [(((i + 0.5 - n / 2) * wd * 0.9 + float(R.uniform(-0.3, 0.3)) * wd, y, H(0.0, y) + (2.0 if y < -400 else 0.0)), wd * float(R.uniform(0.8, 1.3)), wd * 0.2, a * float(R.uniform(0.6, 1.0)),
                  None, duv[i % 3]) for i in range(n)]
        dust.append(AT.Cards(s, 'd05_dust%d' % k, dimg, items, cam=tuple(cam0), drift=(v, 0, 0)))
    W.haze(s, c('alienSky300', 'zyrrViolet', 0.3), start=260.0, dist=2600.0, amount=0.8, hfloor=0.6, hscale=260.0, ink=0.8)

    def update(t):
        p = L.ease_io(L.clamp(t / DUR))
        pos = cam_pos(p)
        s.look(pos, AIM + Vector((0, 0, -4.0 * p)))
        W.clock(t)
        for cc in cols_:
            cc.update(t)
        for dd in dust:
            dd.update(t)
        flag.update(t)
        for f in fires:
            f.update(t)
        vultures.update(t)
        sand.update(t)
        embers.update(t)
    s.on(update)
    return s
