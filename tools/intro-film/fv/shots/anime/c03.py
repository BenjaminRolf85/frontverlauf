"""
C03 (45-49 s): stilles Land. Ein reifes Kornfeld, dahinter auf einer Anhoehe die Lazarettkirche (Kirche mit
Krankenfluegel, weisse Fahne mit rotem Kreuz), rechts auf dem Fluss ein Frachter, vorn rechts ein Grenzposten Verdans:
Schilderhaus, Schranke offen, auf dem Stuhl schlaeft die Wache. Ueber das ganze Bild laeuft die Stromleitung: Masten
quer durch das Tal, Holzmasten bis zum Posten, Abzweige zur Kirche, zur Lampe des Postens, zum Kran am Fluss; Voegel
sitzen auf dem Draht. Alles haengt an dieser einen Leitung. Kamera: Totale in Augenhoehe, gehalten, leichter Schwenk.
C03 (45-49 s): quiet land. A ripe grain field, behind it on a rise the hospital church (a church with a hospital
wing, a white flag with a red cross), on the river at the right a freighter, at the front right a border post of
Verdan: sentry box, the boom open, the guard asleep on his chair. The power line runs across the whole picture:
pylons across the valley, wooden poles up to the post, branches to the church, to the post's lamp, to the crane on the
river; birds sit on the wire. Everything hangs on this one line. Camera: wide at eye level, held, a slight pan.
"""
import math
import os

import numpy as np
from mathutils import Vector

from ... import anime as A
from ... import arch as AR
from ... import atmo as AT
from ... import korvat as K
from ... import lib as L
from ... import people as PE
from ... import scenery as S
from ... import verdan as V
from ... import verdan_field as VF
from ... import verdan_arch as VA
from ... import world as W

DUR = 4.0
SKY_SCALE = float(os.environ.get('FV_SKY', '1.0'))
SUN = (-48.0, 9.0)
KEY = (128.0, 28.0)
CAM = Vector((0.0, 0.0, 1.65))
BOOTH = (5.0, 13.0)
CHURCH = (-46.0, 150.0)
# Flusslauf: der Maler des gemeinsamen Lands, um 160 m verschoben / river course: the shared land's painter, shifted by 160 m
SHIFT = 500.0
SHIP_X = (46.0, 18.0)


def h3(x, y):
    """Ebene mit sanften Wellen, die Anhoehe der Kirche, die Flussrinne / a plain with gentle waves, the church's rise, the river trough"""
    x, y = np.asarray(x, np.float64), np.asarray(y, np.float64)
    wave = 0.5 * np.sin(x / 60.0) * np.cos(y / 85.0) * np.clip((y - 15.0) / 60.0, 0, 1)
    rise = 7.0 * np.exp(-(((x - CHURCH[0]) / 120.0) ** 2 + ((y - CHURCH[1]) / 90.0) ** 2))
    ry = V.river_y(x) - SHIFT
    trough = -2.2 * np.exp(-((y - ry) / 40.0) ** 2)
    return wave + rise + trough


def hz3(x, y):
    return float(h3(x, y))


def paint_near(area, n):
    """
    Vorn: Kornfeld (Gold in drei Toenen, Saatreihen zum Fluchtpunkt, Windwellen), Feldweg mit Fahrspuren, Grasrand,
    Kies am Posten. / The front: grain field (gold in three tones, seed rows towards the vanishing point, wind waves),
    a field track with ruts, a grass verge, gravel at the post.
    """
    c = A.cmix
    x0, y0, x1, y1 = area
    X, Y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y1, y0, int(n * (y1 - y0) / (x1 - x0))))
    gold, light, dark = c('steppe300', 'sunDawn', 0.3), c('yellow400', 'paper50', 0.35), c('khaki500', 'soil500', 0.3)
    img = np.empty(X.shape + (3,), np.float32)
    img[:] = gold
    rows = np.sin(X * 2 * math.pi / 0.42) > 0.55
    img[rows] = c('khaki500', 'steppe300', 0.5)
    wv = K.wfbm(X * 0.6 + Y * 0.2, Y, 7.0, 3)
    img[wv > 0.6] = light
    img[wv < 0.37] = dark
    # Weg vom Posten ins Tal / the track from the post into the valley
    rx = 4.2 - 0.012 * Y - 3.0 * np.sin(Y / 55.0)
    road = np.abs(X - rx) < 1.6 + Y * 0.004
    img[road] = c('sand300', 'khaki500', 0.35)
    for off in (-0.7, 0.7):
        img[np.abs(X - rx - off) < 0.18] = c('soil500', 'khaki500', 0.4)
    verge = (np.abs(X - rx) >= 1.6 + Y * 0.004) & (np.abs(X - rx) < 3.2 + Y * 0.006)
    gv = K.wnoise(X, Y, 0.8, 7)
    img[verge] = c('grass500', 'olive500', 0.3)
    img[verge & (gv > 0.7)] = c('grass400', 'flowerYellow', 0.2)
    img[verge & (gv < 0.22)] = c('grass600', 'forest700', 0.3)
    # rechts vom Weg Wiese bis zum Posten / right of the track a meadow up to the post
    right = X > rx + 3.2 + Y * 0.006
    mw = K.wfbm(X, Y, 3.0, 9)
    img[right] = c('grass500', 'steppe300', 0.25)
    img[right & (mw > 0.6)] = c('grass400', 'steppe300', 0.4)
    img[right & (mw < 0.38)] = c('grass600', 'olive500', 0.3)
    fl = K.wnoise(X, Y, 0.35, 12)
    img[right & (fl > 0.86)] = c('flowerWhite', 'paper50', 0.3)
    img[right & (fl < 0.05)] = c('flowerRed', 'red500', 0.2)
    grav = np.hypot(X - BOOTH[0], (Y - BOOTH[1]) * 1.2) < 3.6
    img[grav] = c('sand300', 'smoke400', 0.35)
    img[grav & (K.wnoise(X, Y, 0.25, 13) > 0.7)] = c('smoke400', 'sand300', 0.4)
    # Schatten des Schilderhauses und des Mastes / shadows of the sentry box and the pole
    return np.clip(img, 0, 1)


def build():
    s = L.Shot(DUR)
    c = A.cmix
    R = np.random.default_rng(41)
    s.cam.data.lens = 32
    s.cam.data.clip_start, s.cam.data.clip_end = 0.3, 14000.0
    aim0, aim1 = Vector((-1.6, 40.0, 3.0)), Vector((1.8, 40.0, 3.2))
    s.look(CAM, aim0)
    rot, d = A.sun_rot(*KEY)
    s.sunlight(rot=tuple(rot))
    s.sun.data.shadow_maximum_resolution = 0.03
    s.toon.set_light(A.lin(c('flowerViolet', 'skyDawn', 0.45) * 0.5 + c('olive600', 'sky700', 0.3) * 0.5), A.lin(c('sunDawn', 'paper100', 0.55)), A.lin(c('paper50', 'sunDawn', 0.3)))
    s.toon.t1.default_value, s.toon.t2.default_value = 0.1, 0.42
    mats = VA.mats(s, c('sky700', 'skyDawn', 0.35))

    # ----- Boden: nah gemalt, fern das gemeinsame Land (Felder, Fluss) / ground: painted near, far the shared land -----
    near_area = (-60.0, -4.0, 60.0, 96.0)
    tex = A.painted('c03_near_v1', paint_near, near_area, 4096)
    S.ground(s, h3, (120.0, 100.0), (120, 100), tex, near_area, name='c03_near', loc=(0.0, 46.0, 0.0))
    far_area = (-1800.0, 60.0, 1800.0, 3660.0)
    ftex = A.painted('c03_far_v2', lambda: V.paint_land((far_area[0], far_area[1] + SHIFT, far_area[2], far_area[3] + SHIFT), 4096))
    S.ground(s, lambda x, y: h3(x, y) - 0.25, (3600.0, 3600.0), (180, 180), ftex, far_area, name='c03_far', loc=(0.0, 1860.0, 0.0))
    # Wasserflaeche des Flusses mit Himmelsspiegel liegt im Bild; Kornfeld: Halme und Aehren vor der Kamera
    # the river's water with the sky mirror lies in the picture; grain field: stalks and ears before the camera
    wheat_cols = [A.lin(c('khaki500', 'soil500', 0.35)), A.lin(c('steppe300', 'khaki500', 0.4)), A.lin(c('steppe300', 'sunDawn', 0.3)), A.lin(c('yellow400', 'paper50', 0.4))]

    def in_field(x, y):
        rx = 4.2 - 0.012 * y - 3.0 * math.sin(y / 55.0)
        return x < rx - 1.7
    # Stufe C2: gemalte Aehrenbueschel statt spitzer Halme (nah grob, fern dicht; kein Flimmern)
    # stage C2: painted ear tufts instead of spiky blades (coarse near, dense far; no flicker)
    wheat = VF.Field(s, 'c03_wheat', in_field, tuple(CAM), (0.0, 40.0), hz3, n=int(os.environ.get('FV_WHEAT', '2000')), d=(2.2, 46.0), fov=38.0, seed=7, height=(0.82, 1.2), coarse_until=3.4, mass_from=(3.4, 4.8))

    def on_verge(x, y):
        rx = 4.2 - 0.012 * y - 3.0 * math.sin(y / 55.0)
        return abs(x - rx) > 1.7 and math.hypot(x - BOOTH[0], y - BOOTH[1]) > 2.4 and math.hypot(x - CAM.x, y - CAM.y) > 2.0
    gcols = [A.lin(c('forest700', 'grass600', 0.4)), A.lin(c('grass600', 'grass500', 0.5)), A.lin(c('grass500', 'grass400', 0.5)), A.lin(c('grass400', 'sunDawn', 0.35))]
    grass = K.Grass(s, (6.0, 10.0), 9.0, 3500, seed=9, keep=on_verge, dense=1.4, flowers=0.06, tall=0.02, size=0.7, height=hz3, cols=gcols, bloom=A.lin(c('flowerWhite', 'paper50', 0.2)))

    # ----- Grenzposten: Schilderhaus, Schranke, Stuhl, Gewehr, Lampe / border post: sentry box, boom, chair, rifle, lamp -----
    mb = W.MeshB()
    bx, by = BOOTH
    bz = hz3(bx, by) - 0.05
    red, white, wood = c('verdanRed', 'red700', 0.2), c('verdanWhite', 'paper100', 0.3), c('timber600', 'paper200', 0.15)
    mb.push(bx, by, bz, rot=-24)
    # Schilderhaus: Bretterwand mit Streifen an den Kanten, Fenster, Satteldach, Wappen / sentry box: boards with striped corners, window, gable roof, crest
    mb.box(-0.8, -0.7, 0.0, 0.8, 0.7, 2.3, white)
    for k in range(6):
        col_ = red if k % 2 == 0 else white
        for (cx, cy) in ((-0.8, -0.7), (0.8, -0.7), (-0.8, 0.7), (0.8, 0.7)):
            mb.box(cx - 0.07, cy - 0.07, k * 0.38, cx + 0.07, cy + 0.07, (k + 1) * 0.38, col_)
    for k in range(9):
        mb.box(-0.79, -0.705, 0.05 + k * 0.25, 0.79, -0.7, 0.06 + k * 0.25, c('paper300', 'timber600', 0.3))
    mb.box(-0.42, -0.72, 1.25, 0.42, -0.7, 1.85, c('sky800', 'skyDawn', 0.3))
    mb.box(-0.48, -0.74, 1.2, 0.48, -0.7, 1.25, wood)
    mb.box(-0.48, -0.74, 1.85, 0.48, -0.7, 1.9, wood)
    mb.gable(-0.95, -0.85, 0.95, 0.85, 2.3, 0.6, c('verdanStoneDark', 'ink700', 0.2), wall=white, over=0.1)
    mb.revolve(0, -0.74, [(0.001, 2.42), (0.18, 2.42), (0.18, 2.43)], red, n=12)
    # Lampe ueber der Tuer / lamp above the door
    mb.tube((0.5, -0.72, 2.2), (0.5, -1.0, 2.25), 0.02, 'ink700', n=4)
    mb.cbox(0.5, -1.02, 2.0, 0.16, 0.16, 0.22, c('window300', 'paper50', 0.3))
    mb.pop()
    # Schranke offen, Pfosten, Gegengewicht / boom open, post, counterweight
    px_, py_ = bx - 2.2, by + 1.0
    pz = hz3(px_, py_)
    mb.box(px_ - 0.15, py_ - 0.15, pz, px_ + 0.15, py_ + 0.15, pz + 1.1, c('verdanStone', 'paper200', 0.3))
    a = math.radians(74)
    piv = Vector((px_, py_, pz + 1.15))
    bdir = Vector((-math.cos(a), 0.0, math.sin(a)))
    mb.cbox(px_ + 0.42 * math.cos(a), py_, pz + 1.15 - 0.42 * math.sin(a) - 0.2, 0.36, 0.3, 0.4, c('verdanStoneDark', 'ink700', 0.3))
    for k in range(8):
        r0, r1 = -0.6 + k * 0.65, -0.6 + (k + 1) * 0.65
        mb.tube(tuple(piv + bdir * r0), tuple(piv + bdir * r1), 0.07, red if k % 2 else white, n=8)
    # Stuhl, an die Wand gelehnt / the chair, leaning against the wall
    cx_, cy_ = bx - 0.9, by - 1.35
    cz = hz3(cx_, cy_)
    mb.push(cx_, cy_, cz, rot=-40)
    mb.ink = 0.6
    for (lx, ly) in ((-0.22, -0.2), (0.22, -0.2), (-0.22, 0.2), (0.22, 0.2)):
        mb.tube((lx, ly, 0.0), (lx, ly + 0.06, 0.46), 0.022, wood, n=5)
    mb.box(-0.25, -0.22, 0.44, 0.25, 0.25, 0.48, wood)
    mb.tube((-0.22, 0.24, 0.46), (-0.2, 0.36, 1.0), 0.02, wood, n=5)
    mb.tube((0.22, 0.24, 0.46), (0.2, 0.36, 1.0), 0.02, wood, n=5)
    mb.box(-0.22, 0.3, 0.75, 0.22, 0.36, 0.95, wood)
    # Gewehr an der Wand / rifle against the wall
    mb.tube((0.65, 0.4, 0.0), (0.72, 0.62, 1.15), 0.025, c('timber600', 'ink700', 0.3), n=5)
    mb.tube((0.72, 0.62, 1.15), (0.74, 0.67, 1.32), 0.012, 'smoke700', n=4)
    mb.ink = 1.0
    mb.pop()
    mb.build(s, 'c03_post', [W.arch_mat(s, unit=True, name='c03_post')], ink=1.3, cam=tuple(CAM))
    guard = PE.person(s, 'soldier_plain', loc=(cx_, cy_, cz), rot=-25, colours=V.uniform('verdan'), name='guard', ground=())
    guard.set_pose(V.SLEEP_SIT)
    guard.update(0.0)
    hip = guard.bone_world('root')
    guard.root.location = guard.root.location + Vector((cx_, cy_, cz + 0.55)) - hip + Vector((0.0, 0.06, 0.0))
    guard.layer(V.snore(0.26, 1.0))

    # ----- Lazarettkirche auf der Anhoehe / hospital church on the rise -----
    ch = W.MeshB()
    # am Tag sind die Fenster dunkel (nur wenige Scheiben spiegeln) / by day the windows are dark (only a few panes mirror)
    ch.dens = 0.06
    gx, gy = CHURCH
    gz = hz3(gx, gy) - 0.4
    wall, roof = c('paper50', 'paper200', 0.35), c('red700', 'soil500', 0.35)
    ch.push(gx, gy, gz, rot=-14, scale=1.15)
    # Stufe C2: gezeichnete Architektur (Strebepfeiler, Spitzbogenfenster, Ziegel, Turm mit Uhr und Helm, Krankenfluegel)
    # stage C2: drawn architecture (buttresses, lancets, tiles, tower with clock and spire, hospital wing)
    VA.hospital_church(ch, c, wall, c('paper100', 'skyDawn', 0.25), roof, c('smoke700', 'teal500', 0.3), c('verdanRed', 'red700', 0.2), c('ink700', 'smoke700', 0.2))
    ch.pop()
    # Baeume um die Kirche, Hecken / trees round the church, hedges
    pts = [(gx + R.uniform(-70, 70), gy + R.uniform(-40, 60)) for _ in range(30)]
    # rechts der Kirche frei: dort sieht man ueber das Feld auf den Fluss und den Frachter / clear right of the church: there one sees across the field to the river and the freighter
    pts = [p for p in pts if math.hypot(p[0] - gx, p[1] - gy) > 30 and p[0] < gx + 34.0]
    V.trees(ch, R, pts, size=(6.0, 11.0), height=hz3)
    # Baumreihen am Feldrand, ferne Hoefe / tree rows at the field's edge, far farmsteads
    row = [(x, 105.0 + R.uniform(-4, 4)) for x in np.arange(-200.0, -80.0, 9.0)] + [(x, 118.0 + R.uniform(-4, 4)) for x in np.arange(95.0, 160.0, 10.0)]
    row += [(x, 260.0 + R.uniform(-6, 6)) for x in np.arange(-500.0, 600.0, 16.0) if R.random() < 0.6 and not -20.0 < x < 120.0]
    V.trees(ch, R, [(x, y) for x, y in row], size=(6.0, 10.0), height=hz3)
    ch.build(s, 'c03_church', mats, ink=1.2, cam=tuple(CAM), ink_max=1500)
    farm = W.MeshB()
    farm.dens = 0.05
    for (x, y, n_, sp) in ((180.0, 420.0, 6, 30.0), (-320.0, 520.0, 9, 50.0), (700.0, 900.0, 18, 110.0), (-900.0, 1200.0, 22, 140.0)):
        V.village(farm, R, x, y, n_, sp, church=n_ > 10, scale=1.0 + y / 2000.0, height=hz3)
    farm.build(s, 'c03_farms', mats, ink=1.0, cam=tuple(CAM), ink_max=1500)
    # Rotkreuzfahne an einem Mast auf dem Risalit des Krankenfluegels (nah genug, dass das Kreuz liest)
    # the red cross flag on a pole on the hospital wing's pavilion (close enough for the cross to read)
    fa = math.radians(-14.0)
    fx, fy = 23.0 * 1.15, -6.0 * 1.15
    fpx, fpy = gx + fx * math.cos(fa) - fy * math.sin(fa), gy + fx * math.sin(fa) + fy * math.cos(fa)
    fz = gz + 13.7 * 1.15
    pole = W.MeshB()
    pole.ink = 0.5
    pole.cyl(fpx, fpy, fz - 0.5, 0.12, 9.0, c('paper50', 'smoke400', 0.3), n=6, r2=0.08)
    pole.revolve(fpx, fpy, [(0.001, fz + 8.5), (0.22, fz + 8.6), (0.001, fz + 8.9)], c('brass400', 'yellow400', 0.2), n=8)
    pole.build(s, 'c03_flagpole', mats, ink=1.0, cam=tuple(CAM))
    flag = AT.Flag(s, (fpx - 0.1, fpy, fz + 8.3), 5.4, 3.6, c('paper50', 'white', 0.4), stripe=('verdanRed', lambda u, v: (0.38 < u < 0.6) or (0.36 < v < 0.64)), wind=(1.0, 0.25), seed=3, amp=0.8, nx=20, ny=12)

    # ----- Frachter auf dem Fluss, Kran am Anleger / freighter on the river, crane at the landing -----
    sx0 = SHIP_X[0]
    ship = W.MeshB()
    ship_y = float(V.river_y(np.float64(sx0))) - SHIFT
    ship.push(sx0, ship_y, -0.6, rot=180.0 + math.degrees(math.atan(0.06)))
    AR.freighter(ship, R, AR.meridon_palette(), length=62.0, beam=10.5, lit=0.2, hull=c('rust600', 'ink800', 0.45))
    ship.pop()
    ship_ob = ship.build(s, 'c03_ship', mats, ink=1.0, cam=tuple(CAM))
    crane = W.MeshB()
    kx, ky = 70.0, float(V.river_y(np.float64(70.0))) - SHIFT + 32.0
    kz = hz3(kx, ky)
    pal = AR.meridon_palette()
    crane.push(kx, ky, kz, rot=200)
    AR.crane_base(crane, pal, h=16.0, w=7.0, color=c('meridonOrange', 'rust600', 0.4))
    crane.push(0, 0, 16.0)
    AR.crane_top(crane, pal, jib=24.0, color=c('meridonOrange', 'rust600', 0.4), lit=False)
    crane.pop()
    crane.pop()
    crane.build(s, 'c03_crane', mats, ink=1.0, cam=tuple(CAM))
    smoke = AT.Column(s, 'c03_smoke', (sx0 - 18.0, ship_y, 14.0), c('smoke400', 'skyDawn', 0.3), c('cloud300', 'skyDawn', 0.4), c('paper50', 'cloud100', 0.4), width=(1.0, 9.0),
                      rise=40.0, wind=(-30.0, 0.0), speed=0.05, seed=3, keep=0.5, alpha=0.8)

    # ----- Stromleitung: Gittermasten quer, Holzmasten bis zum Posten, Abzweige / the power line: pylons across, wooden poles to the post, branches -----
    pw = W.MeshB()
    steel, pole_c = c('smoke700', 'sky700', 0.35), c('timber600', 'ink700', 0.25)
    pylons = [(-420.0, 300.0), (-230.0, 250.0), (-70.0, 205.0), (90.0, 215.0), (250.0, 245.0), (430.0, 290.0)]
    arms = []
    for (x, y) in pylons:
        z = hz3(x, y)
        hgt = 30.0
        pw.ink = 0.35
        for (ax, ay) in ((-3.0, -3.0), (3.0, -3.0), (3.0, 3.0), (-3.0, 3.0)):
            pw.tube((x + ax, y + ay, z), (x + ax * 0.22, y + ay * 0.22, z + hgt), 0.35, steel, n=4)
        for k in range(6):
            zz = z + k * 4.6
            f0, f1 = 1 - zz / (z + hgt) * 0.0 - (k / 6) * 0.78, 1 - ((k + 1) / 6) * 0.78
            for (a1, a2) in (((-3, -3), (3, -3)), ((3, -3), (3, 3)), ((3, 3), (-3, 3)), ((-3, 3), (-3, -3))):
                pw.tube((x + a1[0] * f0, y + a1[1] * f0, zz), (x + a2[0] * f1, y + a2[1] * f1, zz + 4.6), 0.18, steel, n=3)
        for (zz, w_) in ((hgt - 1.0, 9.0), (hgt - 6.0, 12.0)):
            pw.tube((x - w_, y, z + zz), (x + w_, y, z + zz), 0.3, steel, n=4)
            arms.append([(x - w_, y, z + zz - 1.5), (x + w_, y, z + zz - 1.5)])
        pw.ink = 1.0
    poles = [(9.6, 15.5), (-2.0, 44.0), (-16.0, 82.0), (-34.0, 128.0), (-52.0, 170.0)]
    tops = []
    for (x, y) in poles:
        z = hz3(x, y) - 0.3
        pw.ink = 0.5
        pw.cyl(x, y, z, 0.16, 9.5, pole_c, n=8, r2=0.12)
        pw.box(x - 1.1, y - 0.07, z + 8.7, x + 1.1, y + 0.07, z + 8.85, pole_c)
        for dx in (-0.9, 0.0, 0.9):
            pw.cyl(x + dx, y, z + 8.85, 0.05, 0.22, c('paper50', 'sky700', 0.2), n=6)
        pw.ink = 1.0
        tops.append([(x + dx, y, z + 9.05) for dx in (-0.9, 0.0, 0.9)])
    pw.build(s, 'c03_power', mats, ink=1.0, cam=tuple(CAM), ink_max=900)

    # Draehte: je Spannfeld ein Durchhang, Dicke je Entfernung mindestens ein halber Bildpunkt / wires: a sag per span, thickness at least half a pixel by distance
    wires = W.MeshB()
    wire_c = c('ink800', 'sky800', 0.3)

    def wire(a, b, drop):
        pts = V.sag(a, b, drop, n=16)
        for p, q in zip(pts[:-1], pts[1:]):
            dp = (Vector(p) - CAM).length
            dq = (Vector(q) - CAM).length
            wires.tube(tuple(p), tuple(q), max(0.008, s.px(dp) * 0.55 * 1.5), wire_c, n=4, r2=max(0.008, s.px(dq) * 0.55 * 1.5))
    for i in range(len(pylons) - 1):
        for j in range(2):
            for side in (0, 1):
                wire(arms[i * 2 + j][side], arms[(i + 1) * 2 + j][side], 4.5)
    for i in range(len(poles) - 1):
        for k in range(3):
            wire(tops[i][k], tops[i + 1][k], 0.5 + 0.15 * (i + 1))
    # vom letzten Holzmast zum Gittermast, zum Schilderhaus, zur Kirche, zum Kran / from the last pole to the pylon, to the sentry box, to the church, to the crane
    for k in range(3):
        wire(tops[-1][k], arms[4][0], 3.0)
    wire(tops[0][1], (bx + 0.3, by - 0.4, bz + 2.5), 0.25)
    wire(tops[0][0], (bx - 0.5, by - 0.2, bz + 2.6), 0.3)
    wire(arms[4][0], (gx + 30.0, gy - 2.0, hz3(gx, gy) + 10.0), 2.5)
    wire(arms[7][1], (kx, ky, kz + 15.0), 3.0)
    wires.build(s, 'c03_wires', [W.flat_mat('c03_wire', wire_c, shadow=True)], weld=False)
    # Voegel auf dem Draht (zwischen Mast 1 und 2) / birds on the wire (between pole 1 and 2)
    birds_on = W.MeshB()
    bird_c = c('ink700', 'sky800', 0.3)
    span = V.sag(tops[0][2], tops[1][2], 0.65, n=40)
    perch = []
    for k, i in enumerate((6, 8, 9, 13, 17, 18, 24)):
        p = Vector(span[i])
        perch.append(p)
        birds_on.push(p.x, p.y, p.z + 0.015, rot=float(R.uniform(-30, 30)) + 90)
        birds_on.revolve(0, 0, [(0.001, 0.0), (0.035, 0.03), (0.04, 0.07), (0.028, 0.11), (0.03, 0.14), (0.02, 0.17), (0.001, 0.18)], bird_c, n=8)
        birds_on.face([(0, 0.02, 0.04), (0, 0.11, -0.01), (0.01, 0.11, 0.01)], bird_c)
        birds_on.pop()
    birds_on.build(s, 'c03_perched', [W.arch_mat(s, unit=True, name='c03_birds')], ink=0.8, cam=tuple(CAM))
    flock = AT.Birds(s, 'c03_birds_fly', 5, (-120.0, 380.0, 60.0), 70.0, c('ink700', 'sky800', 0.3), size=(1.2, 1.8), speed=6.0, seed=12, spread_z=10.0)

    # ----- Himmel, Licht, Dunst / sky, light, haze -----
    bands = [{'el': 14.0, 'az': (-60, 70), 'n': 5, 'len': (24, 50), 'thick': (0.8, 1.8), 'jitter': 3.0, 'seed': 21, 'rim': 1.2,
              'cols': (c('hazeDay', 'flowerViolet', 0.25), c('cloud300', 'skyDawn', 0.4), c('paper50', 'cloud100', 0.4)), 'split': 0.15}]
    AT.sky(s, 'sky_c03', (0.0, 0.0, 0.0), radius=6000.0, bands=bands, w=int(4096 * SKY_SCALE), h=int(4096 * SKY_SCALE * 0.42), az=(-60.0, 60.0), el=(-8.0, 40.0), sun=SUN,
           grad=[(-8, c('hazeDay', 'grass500', 0.15)), (0, c('skyDawn', 'sunDawn', 0.35)), (4, 'skyDawn'), (12, c('skyDawn', 'hazeDay', 0.6)), (24, c('hazeDay', 'water300', 0.4)),
                 (40, c('water500', 'sky700', 0.35))],
           glow=(c('sunDawn', 'skyDawn', 0.4), A.hexc('paper50')), rays=0.25, seed=31,
           clouds=[{'at': (-36, 4.0), 'w': 26, 'h': 9.0, 'n': 50, 'size': 2.4, 'tone': 0.6, 'peak': 1.3}, {'at': (34, 3.5), 'w': 30, 'h': 11.0, 'n': 55, 'size': 2.6, 'tone': 0.8, 'peak': 1.2},
                   {'at': (5, 2.5), 'w': 50, 'h': 3.0, 'n': 30, 'size': 2.0, 'tone': 0.0, 'peak': 2.0}],
           cloud_cols=(c('flowerViolet', 'cloud300', 0.6), c('cloud300', 'skyDawn', 0.4), c('cloud100', 'paper50', 0.4), A.hexc('cloud100')),
           land=[{'el': 0.4, 'amp': 1.2, 'waves': 6, 'seed': 4, 'col': c('hazeDay', 'skyDawn', 0.4), 'rim': c('paper50', 'sunDawn', 0.3)},
                 {'el': -0.1, 'amp': 0.8, 'waves': 10, 'seed': 6, 'col': c('hazeDay', 'grass500', 0.25), 'rim': c('sunDawn', 'paper50', 0.4)}])
    A.rim_units(s, d, c('paper50', 'sunDawn', 0.3), width=0.3, amount=0.8)
    W.haze(s, c('hazeDay', 'skyDawn', 0.4), start=90.0, dist=1500.0, amount=0.8, hfloor=0.6, hscale=220.0, ink=0.8)
    perched_ob = [o for o in s.sc.objects if o.name.startswith('c03_perched')][0]

    def update(t):
        p = L.ease_io(L.seg(t, 0.0, DUR))
        s.look(CAM + Vector((0.4 * p, 0.0, 0.0)), aim0.lerp(aim1, p))
        W.clock(t)
        wheat.update(t, 1.0)
        grass.update(t, 0.6)
        guard.update(t)
        flag.update(t)
        x = sx0 + (SHIP_X[1] - sx0) * (t / DUR)
        ship_ob.location = (x - sx0, float(V.river_y(np.float64(x))) - SHIFT - ship_y, 0.0)
        smoke.update(t)
        flock.update(t)
        # ein Vogel hebt kurz die Fluegel (ganzer Satz wippt leicht) / the perched birds bob slightly
        perched_ob.location.z = 0.006 * math.sin(t * 5.0)
    s.on(update)
    return s
