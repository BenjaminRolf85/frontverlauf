"""
D06 (66-69 s): "Der Kult jubelt: das Ende hat begonnen." Pilgerdorf am Abend unter rotem Himmel. Die Glocke im
Turm schwingt von selbst an; rote Kutten mit Knochenmasken knien in Reihen und werfen sich nieder; Prophet Malachar
steht auf der Treppe vor dem Turm und hebt die Arme, ein Umriss vor der sinkenden Sonne, die Augen gluehen. Am Horizont
steht die Rauchsaeule des Wracks. Kamera: halbtotal, von unten zwischen den Knienden, gehalten.
D06 (66-69 s): "The cult rejoices: the end has begun." A pilgrim village at dusk under a red sky. The bell in the tower
starts to swing by itself; red robes with bone masks kneel in rows and throw themselves down; Prophet Malachar stands on
the steps before the tower and raises his arms, a silhouette against the setting sun, his eyes glowing. On the horizon
stands the wreck's smoke column. Camera: medium wide, low between the kneeling, held.
"""
import math
import os

import numpy as np
from mathutils import Vector

from ... import anime as A
from ... import figure as F
from ... import atmo as AT
from ... import leaders as LD
from ... import lib as L
from ... import poses as P
from ... import poses_starfall as PS
from ... import props as PR
from ... import scenery as S
from ... import starfall_figs as SFF
from ... import world as W

DUR = 3.0
SKY_SCALE = float(os.environ.get('FV_SKY', '1.0'))
SUN = (5.0, 10.5)
STAGE = Vector((0.0, 16.0, 2.24))      # Treppenkopf: Malachar / top of the steps: Malachar
TOWER = Vector((11.0, 42.0, 0.0))
# langsame Zufahrt auf Malachar: von unten zwischen den Knienden nach vorn, Brennweite waechst / slow push in on Malachar
CAM0, CAM1 = Vector((-1.2, -0.8, 1.7)), Vector((-0.7, 7.2, 1.9))
AIM0, AIM1 = Vector((1.6, 16.0, 4.4)), Vector((0.25, 16.0, 3.6))
LENS0, LENS1 = 36.0, 52.0
c = A.cmix


def red_sky(s, centre):
    c = A.cmix
    w = int(4608 * SKY_SCALE)
    bands = [
        {'el': 6.0, 'az': (-60, 60), 'n': 12, 'len': (12, 34), 'thick': (0.5, 1.4), 'jitter': 2.0, 'seed': 3,
         'cols': (c('vesperBlood', 'ink800', 0.4), c('red700', 'fire400', 0.4), c('fire400', 'yellow400', 0.5)), 'split': -0.1},
        {'el': 15.0, 'az': (-60, 60), 'n': 10, 'len': (20, 50), 'thick': (1.0, 2.6), 'jitter': 4.0, 'seed': 7,
         'cols': (c('vesperBlood', 'ink900', 0.5), c('red700', 'vesperBlood', 0.4), c('red500', 'fire400', 0.5)), 'split': 0.1},
        {'el': 28.0, 'az': (-60, 60), 'n': 7, 'len': (30, 70), 'thick': (1.6, 3.4), 'jitter': 5.0, 'seed': 11,
         'cols': (c('ink900', 'vesperBlood', 0.5), c('vesperBlood', 'red700', 0.4), c('red700', 'fire400', 0.3)), 'split': 0.2},
    ]

    def post(img, spec):
        # Rauchsaeule des Wracks am Horizont (violett, weit) / the wreck's smoke column on the horizon
        h_, w_ = img.shape[:2]
        yy, xx = np.mgrid[0:h_, 0:w_].astype(np.float32)
        azs = spec.az[0] + (xx + 0.5) / w_ * (spec.az[1] - spec.az[0])
        t0, t1 = math.tan(math.radians(spec.el[1])), math.tan(math.radians(spec.el[0]))
        els = np.degrees(np.arctan(t0 + (yy + 0.5) / h_ * (t1 - t0)))
        n = A.fbm(h_, w_, 24.0 * SKY_SCALE, 51, 3) - 0.5
        x0 = -34.0 - 0.32 * np.clip(els, 0, 30) ** 1.25
        wid = 0.6 + 0.16 * np.clip(els, 0, 30)
        a = np.clip((wid - np.abs(azs - x0 + n * wid)) * 3.0, 0, 1) * (els > 0.2) * (els < 26)
        lit = (azs - x0 + n * wid * 0.6) > wid * 0.2
        cc = np.where(lit[..., None], c('xeno600', 'fire400', 0.45), c('xeno600', 'vesperBlood', 0.5))
        return img + (cc - img) * (a * 0.85)[..., None]
    return AT.sky(s, 'sky_d06', centre, radius=6000.0, bands=bands, w=w, h=int(w * 0.42), az=(-62.0, 62.0), el=(-8.0, 44.0), sun=SUN, post=post,
                  grad=[(-8, c('fire400', 'vesperBlood', 0.4)), (0.0, c('yellow400', 'fire400', 0.4)), (3.0, c('fire400', 'red500', 0.4)), (8.0, c('red500', 'red700', 0.4)),
                        (16.0, c('red700', 'vesperBlood', 0.5)), (28.0, c('vesperBlood', 'ink900', 0.35)), (44.0, c('ink900', 'vesperBlood', 0.3))],
                  glow=(c('yellow400', 'fire400', 0.4), A.hexc('flash100')), rays=0.7, seed=19,
                  clouds=[{'at': (-40, 1.8), 'w': 30, 'h': 4.0, 'size': 1.6, 'tone': -0.3}, {'at': (36, 2.0), 'w': 36, 'h': 5.0, 'size': 1.9, 'tone': -0.2}],
                  cloud_cols=(c('vesperBlood', 'ink900', 0.4), c('red700', 'vesperBlood', 0.3), c('fire400', 'red500', 0.4), c('yellow400', 'fire400', 0.5)),
                  land=[{'el': 0.7, 'amp': 1.6, 'waves': 4, 'seed': 5, 'col': c('vesperBlood', 'ink900', 0.55), 'rim': c('fire400', 'red500', 0.5)},
                        {'el': 0.25, 'amp': 0.8, 'waves': 7, 'seed': 8, 'col': c('ink900', 'vesperBlood', 0.4), 'rim': c('red500', 'fire400', 0.4)}])


def rprism(mb, x, y, w, d, z0, h, r, batter, color, mat, cap=None, seg=3, bay=2.6, floor=3.0):
    """
    Lehmkoerper: Grundriss als Rechteck mit runden Ecken, Waende leicht geboescht (oben um batter eingerueckt), Deckel.
    An adobe body: footprint a rectangle with round corners, walls slightly battered (inset by batter at the top), a lid.
    """
    def ring(inset, z):
        pts = []
        hw, hd, rr = w / 2 - inset, d / 2 - inset, max(0.05, r - inset * 0.5)
        for cx, cy, a0 in ((hw - rr, -hd + rr, -90.0), (hw - rr, hd - rr, 0.0), (-hw + rr, hd - rr, 90.0), (-hw + rr, -hd + rr, 180.0)):
            for k in range(seg + 1):
                a = math.radians(a0 + 90.0 * k / seg)
                pts.append((x + cx + math.cos(a) * rr, y + cy + math.sin(a) * rr, z))
        return pts
    lo, hi = ring(0.0, z0), ring(batter, z0 + h)
    n = len(lo)
    u = 0.0
    for k in range(n):
        a, b, c_, d_ = lo[k], lo[(k + 1) % n], hi[(k + 1) % n], hi[k]
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        mb.face([a, b, c_, d_], color, mat, [(u / bay, z0 / floor), ((u + ln) / bay, z0 / floor), ((u + ln) / bay, (z0 + h) / floor), (u / bay, (z0 + h) / floor)])
        u += ln
    if cap is not False:
        mb.face(hi, cap if cap is not None else color, 0)
    return hi


def adobe_house(mb, x, y, w, d, h, cols, R, stairs=0, awning=True, niche=True, mat=0):
    """
    Lehmhaus: runde Kanten, geboeschte Waende, Bruestung mit gerundeter Krone, Deckenbalken ragen aus der Front, dunkle
    Tuer mit Bogen und Sturz, eine Nische mit Kerzen, ein Sonnensegel auf zwei Stangen, eine Aussentreppe aufs Dach.
    Die Front zeigt nach -y. Rueckgabe: Kerzenorte. / an adobe house: round edges, battered walls, a parapet with a
    rounded crown, ceiling beams sticking out of the front, a dark door with an arch and a lintel, a niche with candles,
    a sun sail on two poles, an outside stair onto the roof. The front faces -y. Returns candle places.
    """
    adobe, dark, wood, cloth, cloth2 = cols
    rprism(mb, x, y, w, d, 0.0, h, 0.6, 0.16, adobe, mat, cap=c(adobe, dark, 0.25))
    # Bruestung mit gerundeter Krone / parapet with a rounded crown
    rprism(mb, x, y, w - 0.3, d - 0.3, h, 0.45, 0.5, 0.04, c(adobe, dark, 0.06), mat, cap=False)
    rprism(mb, x, y, w - 0.38, d - 0.38, h + 0.45, 0.14, 0.46, 0.12, c(adobe, 'paper50', 0.08), 0, cap=c(adobe, dark, 0.3))
    y0 = y - d / 2
    mb.ink = 0.45
    for k in range(int(w / 1.3)):
        bx = x - w / 2 + 0.7 + k * 1.3
        mb.tube((bx, y0 + 0.4, h - 0.45), (bx, y0 - 0.65 - 0.15 * (k % 2), h - 0.5), 0.11, wood, n=5)
    mb.ink = 1.0
    # Tuer: dunkle Flaeche mit Bogen, Holzsturz / door: a dark face with an arch, a wooden lintel
    dx = x + R.uniform(-0.25, 0.25) * w
    door = [(dx - 0.55, y0 - 0.03, 0.0), (dx + 0.55, y0 - 0.03, 0.0)] + [(dx + 0.55 * math.cos(math.radians(a)), y0 - 0.03, 1.75 + 0.45 * math.sin(math.radians(a))) for a in range(0, 181, 30)]
    mb.face(door, dark, 0)
    mb.box(dx - 0.8, y0 - 0.16, 2.25, dx + 0.8, y0 + 0.05, 2.42, wood, 0)
    candles = []
    if niche:
        nx = dx + (1.3 if dx < x else -1.3)
        if abs(nx - x) < w / 2 - 0.6:
            pts = [(nx - 0.28, y0 - 0.03, 1.25), (nx + 0.28, y0 - 0.03, 1.25)] + [(nx + 0.28 * math.cos(math.radians(a)), y0 - 0.03, 1.7 + 0.28 * math.sin(math.radians(a))) for a in range(0, 181, 45)]
            mb.face(pts, c(dark, 'vesperBlood', 0.2), 0)
            for k, cxo in enumerate((-0.13, 0.0, 0.13)):
                hgt = 0.1 + 0.05 * (k % 2)
                mb.box(nx + cxo - 0.025, y0 - 0.1, 1.25, nx + cxo + 0.025, y0 - 0.05, 1.25 + hgt, c('paper200', 'desert300', 0.3), 0)
                candles.append((nx + cxo, y0 - 0.075, 1.25 + hgt + 0.04))
    if awning:
        # Sonnensegel: Bahnen in zwei Farben, durchhaengend / sun sail: lanes in two colours, sagging
        ax = x + (R.uniform(0.1, 0.3) if dx < x else -R.uniform(0.1, 0.3)) * w
        aw, out = R.uniform(2.2, 3.2), R.uniform(1.4, 2.0)
        n = 6
        for k in range(n):
            u0, u1 = k / n, (k + 1) / n
            sag = lambda u: -0.14 * math.sin(math.pi * u)
            pts = [(ax - aw / 2 + aw * u0, y0 - 0.05, 2.6), (ax - aw / 2 + aw * u1, y0 - 0.05, 2.6), (ax - aw / 2 + aw * u1, y0 - out, 2.15 + sag(u1)), (ax - aw / 2 + aw * u0, y0 - out, 2.15 + sag(u0))]
            mb.face(pts, cloth if k % 2 else cloth2, 0)
        mb.ink = 0.4
        for sx in (-1, 1):
            mb.tube((ax + sx * aw / 2, y0 - out, 0.0), (ax + sx * aw / 2, y0 - out, 2.25), 0.04, wood, n=4)
        mb.ink = 1.0
    if stairs:
        # Aussentreppe an der Seitenwand aufs Dach / outside stair on the side wall onto the roof
        sx = x + stairs * (w / 2 + 0.45)
        nst = int(h / 0.32)
        for k in range(nst):
            yy = y + d / 2 - 0.6 - k * 0.34
            mb.box(sx - 0.45, yy - 0.34, 0.0, sx + 0.45, yy, (k + 1) * 0.32, c(adobe, dark, 0.12 * (k % 2)), 0)
    return candles


def village(s, cam, pal):
    """
    Pilgerdorf: Glockenturm aus Lehm (Sockel, geboeschter Schaft mit Strebepfeilern, Balkenkranz, Glockenstube mit
    Boegen auf vier Pfeilern, Glockenbalken, Rippenkuppel, Laterne, Spitze mit dem Glutzeichen), Treppe mit Plattform,
    Lehmhaeuser mit runden Kanten, Balken, Tueren, Nischen mit Kerzen, Sonnensegeln und Aussentreppen.
    Pilgrim village: an adobe bell tower (plinth, battered shaft with buttresses, a ring of beams, a belfry with arches
    on four piers, a bell beam, a ribbed dome, a lantern, a spire with the ember sign), steps with a platform, adobe
    houses with round edges, beams, doors, niches with candles, sun sails and outside stairs.
    """
    c = A.cmix
    R = np.random.default_rng(7)
    mats = S.facade_mats(s, glass=c('ink900', 'vesperBlood', 0.3), win_cols=('fire400', 'yellow400', 'fire400', 'sunDusk', 'fire400'))
    mb = W.MeshB()
    adobe, adobe2, dark, wood = pal
    plain = S.MAT['plain']
    # Treppe und Plattform / steps and platform
    for i in range(8):
        w_ = 8.0 - i * 0.4
        mb.box(STAGE.x - w_ / 2, STAGE.y - 4.6 + i * 0.5, 0.0, STAGE.x + w_ / 2, STAGE.y + 4.0, 0.28 * (i + 1), c(adobe, dark, 0.08 * (i % 2)), plain, bay=2.0, floor=1.0)
    tx, ty = TOWER.x, TOWER.y
    # Sockel, Schaft, Strebepfeiler / plinth, shaft, buttresses
    rprism(mb, tx, ty, 7.4, 7.4, 0.0, 1.0, 0.5, 0.1, c(adobe2, dark, 0.15), plain)
    rprism(mb, tx, ty, 5.8, 5.8, 1.0, 5.5, 0.5, 0.3, adobe, S.MAT['slit'], bay=2.8, floor=3.2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.push(tx + sx * 2.7, ty + sy * 2.7, 1.0)
            mb.frustum(-0.7, -0.7, 0.7, 0.7, 0.0, 4.6, 0.45, c(adobe, dark, 0.1))
            mb.pop()
    # Balkenkranz und Gesims / ring of beams and cornice
    rprism(mb, tx, ty, 6.4, 6.4, 6.5, 0.6, 0.4, -0.12, adobe2, plain)
    mb.ink = 0.45
    for k in range(5):
        for sx, sy, ax_ in ((0, -1, 'x'), (0, 1, 'x'), (-1, 0, 'y'), (1, 0, 'y')):
            o = -2.4 + k * 1.2
            px, py = (tx + o, ty + sy * 3.2) if ax_ == 'x' else (tx + sx * 3.2, ty + o)
            dx_, dy_ = (0, sy * 0.8) if ax_ == 'x' else (sx * 0.8, 0)
            mb.tube((px - dx_ * 0.6, py - dy_ * 0.6, 6.75), (px + dx_, py + dy_, 6.75), 0.11, wood, n=5)
    mb.ink = 1.0
    # Glockenstube: vier Pfeiler, Boegen aus Keilsteinen / belfry: four piers, arches of voussoirs
    for sx in (-1, 1):
        for sy in (-1, 1):
            rprism(mb, tx + sx * 2.55, ty + sy * 2.55, 1.1, 1.1, 7.1, 5.0, 0.3, 0.05, adobe, plain)
    # Boegen als runde Wulst aus kurzen Rohrstuecken (kein Treppenrand), darueber ein Scheitelstein
    # arches as a round moulding of short tube pieces (no stepped edge), a keystone on top
    mb.ink = 0.8
    for side in range(4):
        rr = 1.95
        pts = []
        for k in range(19):
            a = math.pi * k / 18
            u, zc = -math.cos(a) * rr, 10.1 + math.sin(a) * rr
            if side in (0, 1):
                pts.append(Vector((tx + u, ty + (-2.62 if side == 0 else 2.62), zc)))
            else:
                pts.append(Vector((tx + (-2.62 if side == 2 else 2.62), ty + u, zc)))
        for k, (p0, p1) in enumerate(zip(pts[:-1], pts[1:])):
            mb.tube(p0, p1, 0.26, c(adobe2, dark, 0.08 * (k % 2)), n=6)
        kp = pts[9]
        if side in (0, 1):
            mb.box(kp.x - 0.22, kp.y - 0.36, kp.z - 0.1, kp.x + 0.22, kp.y + 0.36, kp.z + 0.42, c(adobe2, 'paper50', 0.08), 0)
        else:
            mb.box(kp.x - 0.36, kp.y - 0.22, kp.z - 0.1, kp.x + 0.36, kp.y + 0.22, kp.z + 0.42, c(adobe2, 'paper50', 0.08), 0)
    mb.ink = 1.0
    # Glockenbalken quer durch die Stube / bell beam across the belfry
    mb.box(tx - 3.0, ty - 0.22, 11.95, tx + 3.0, ty + 0.22, 12.35, wood, 0)
    rprism(mb, tx, ty, 6.6, 6.6, 12.1, 0.8, 0.4, -0.14, adobe2, plain)
    # Rippenkuppel, Laterne, Spitze / ribbed dome, lantern, spire
    dome = [(3.0, 12.9), (2.85, 13.9), (2.4, 14.9), (1.6, 15.8), (0.7, 16.4), (0.01, 16.6)]
    mb.revolve(tx, ty, dome, c(adobe, 'vesperBlood', 0.25), n=24)
    mb.ink = 0.5
    for k in range(8):
        a = k / 8 * 2 * math.pi
        pts = [Vector((tx + math.cos(a) * (r_ + 0.06), ty + math.sin(a) * (r_ + 0.06), z_)) for r_, z_ in dome[:-1]]
        for p0, p1 in zip(pts[:-1], pts[1:]):
            mb.tube(p0, p1, 0.1, c(adobe2, 'fire400', 0.15), n=4)
    mb.ink = 1.0
    for k in range(6):
        a = k / 6 * 2 * math.pi
        mb.tube((tx + math.cos(a) * 0.55, ty + math.sin(a) * 0.55, 16.4), (tx + math.cos(a) * 0.55, ty + math.sin(a) * 0.55, 17.4), 0.07, adobe2, n=4)
    mb.revolve(tx, ty, [(0.75, 17.4), (0.6, 17.8), (0.01, 18.1)], c(adobe, 'vesperBlood', 0.35), n=12)
    mb.ink = 0.5
    mb.tube((tx, ty, 18.0), (tx, ty, 20.0), 0.08, c('brass400', 'ink700', 0.3), n=6)
    mb.ink = 1.0
    # Ring mit Zacken (Zeichen der Glut) an der Spitze / ring with points (the ember sign) on the spire
    for k in range(8):
        a = k / 8 * 2 * math.pi
        mb.tube((tx + math.cos(a) * 0.5, ty, 19.4 + math.sin(a) * 0.5), (tx + math.cos(a) * 0.9, ty, 19.4 + math.sin(a) * 0.9), 0.06, c('brass400', 'fire400', 0.3), n=4)
    # Haeuser links und rechts in zwei Reihen / houses left and right in two rows
    cloth = (c('red700', 'vesperBlood', 0.2), c('desert300', 'fire400', 0.25))
    candles = []
    for row, (y0, n_) in enumerate(((22.0, 5), (38.0, 7))):
        for i in range(n_):
            for side in (-1, 1):
                x = side * (8.5 + i * (7.5 + 2 * row) + R.uniform(-1, 1))
                y = y0 + R.uniform(-3, 4) + abs(x) * 0.12
                w_, d_, h_ = R.uniform(5, 8), R.uniform(5, 7), R.uniform(3.4, 6.0)
                if abs(x - TOWER.x) < 7.5 and abs(y - TOWER.y) < 7.5:
                    continue
                col = adobe if (i + row) % 2 else adobe2
                candles += adobe_house(mb, x, y, w_, d_, h_, (col, dark, wood, cloth[(i + side) % 2], cloth[(i + side + 1) % 2]), R, stairs=(side if (i + row) % 2 == 0 else 0), mat=plain,
                                       awning=row == 0 or i < 2)
    ob = mb.build(s, 'd06_village', mats, ink=1.2, cam=cam)
    # Kerzenflammen in den Nischen (leuchtend, eigenes Netz ohne Tusche) / candle flames in the niches
    fm = W.MeshB()
    for p in candles:
        fm.revolve(p[0], p[1], [(0.01, p[2] - 0.03), (0.03, p[2] + 0.02), (0.01, p[2] + 0.09)], c('yellow400', 'flash100', 0.4), n=6, emit=1.0)
    fm.build(s, 'd06_candles', [W.arch_mat(s, name='candle_mat')], ink=None)
    return ob, candles


class Bell:
    """Glocke an einer Achse in der Glockenstube; schwingt mit wachsendem Ausschlag / bell on an axle in the belfry, swinging with a growing amplitude"""

    def __init__(self, s, cam):
        c = A.cmix
        mb = W.MeshB()
        prof = [(0.05, 0.0), (0.9, -0.15), (1.15, -0.8), (1.25, -1.6), (1.6, -2.3), (1.62, -2.45), (1.3, -2.4)]
        mb.revolve(0, 0, [(r, z) for r, z in prof], c('brass400', 'rust600', 0.35), n=24, smooth=True)
        mb.cbox(0, 0, -0.05, 0.5, 0.5, 0.35, c('ink700', 'timber600', 0.4))
        mb.tube((0, 0, -0.6), (0, 0, -2.6), 0.1, c('ink700', 'brass400', 0.3), n=6)
        self.ob = mb.build(s, 'd06_bell', [W.arch_mat(s, name='bell_mat')], ink=1.0, cam=cam)
        self.ob.location = (TOWER.x, TOWER.y, 11.9)

    def update(self, t):
        amp = 34.0 * L.ease_in(L.clamp(t / 2.4)) + 3.0
        self.ob.rotation_euler = (math.radians(amp * math.sin(t * 2.6 * math.pi / 1.6)), 0.0, 0.0)


def build():
    s = L.Shot(DUR)
    c = A.cmix
    R = np.random.default_rng(23)
    s.cam.data.lens = 44
    s.cam.data.clip_start, s.cam.data.clip_end = 0.3, 14000.0
    cam = Vector((-1.3, 2.4, 0.75))
    aim = Vector((1.4, 16.0, 5.0))
    s.look(cam, aim)
    # Sonne hinter dem Turm: Gegenlicht, die Figuren werden Umrisse mit Lichtsaum / sun behind the tower: back light
    sdir = LD.light(s, LD.lin('vesperBlood', 'ink900', 0.55), LD.lin('red700', 'vesperBlood', 0.35), LD.lin('fire400', 'sunDusk', 0.35), 182.0, 7.0)
    s.toon.t1.default_value, s.toon.t2.default_value = 0.2, 0.62
    sky, spec = red_sky(s, (cam.x, cam.y, 0.0))
    pal = (c('desert500', 'rust600', 0.45), c('desert300', 'rust600', 0.4), c('ink800', 'vesperBlood', 0.5), c('timber600', 'ink700', 0.3))
    # Boden: gestampfter Lehm, Pfade, Fussspuren, Asche aus Feuerstellen / ground: packed clay, paths, footprints, ash
    area = (-80.0, -12.0, 80.0, 120.0)
    cv = S.Canvas(area, 4096, c('desert500', 'vesperBlood', 0.35))
    cv.wash(c('desert300', 'rust600', 0.5), 0.8, 6.0, 3, thr=0.55)
    cv.wash(c('vesperBlood', 'ink800', 0.4), 0.7, 4.0, 5, thr=0.62)
    cv.line((0.0, -12.0), (0.0, 12.0), 6.0, c('desert300', 'rust600', 0.35), 0.6, soft=1.5)
    cv.flecks(900, (0.03, 0.12), c('vesperBlood', 'ink900', 0.5), 7, alpha=0.8, area=(-12, -12, 12, 16))
    for x, y in ((-7.0, 6.0), (6.5, 9.0)):
        cv.disc((x, y), 1.4, c('ash600', 'ink800', 0.4), 0.9, soft=0.5)
    S.ground(s, lambda x, y: 0.0, (160.0, 132.0), (4, 4), cv.image('d06_ground'), area, name='d06_ground', loc=(0.0, 54.0, 0.0))
    village_ob, candles = village(s, cam, pal)
    bell = Bell(s, cam)
    # Malachar auf der Plattform / Malachar on the platform
    mal = SFF.make(s, 'vesper', loc=tuple(STAGE), rot=-4.0, pose=PS.MALACHAR_LIFT, t=0.0)
    # kein Randlicht im Gesicht: sonst wird es im Gegenlicht eine goldene Scheibe und die Augen verschwinden
    # no rim light on the face: against the light it otherwise becomes a gold disc and the eyes vanish
    mal.no_rim('fig_vesper_head')
    mal.layer(P.breathe(0.8, phase=0.1))
    mal.track([(0.0, PS.MALACHAR_LIFT), (0.85, PS.MALACHAR_RAISE, L.ease_out), (3.0, PS.MALACHAR_RAISE)])
    LD.face_keys(mal, SFF.FIGS['vesper'], [(0.0, 'rapture', 0.0), (0.95, 'rapture', 1.0)], step=True)
    # Kniende Glaeubige in Reihen, mit dem Gesicht zum Propheten; nah: grosse Ruecken / kneeling faithful in rows facing the prophet
    cult = []
    rows = ((4.6, 3, 2.3), (6.9, 5, 2.0), (9.1, 6, 1.9), (11.0, 7, 1.8), (12.8, 8, 1.7))
    for r, (y, n, gap) in enumerate(rows):
        for i in range(n):
            x = (i - (n - 1) / 2) * gap + R.uniform(-0.3, 0.3) + (0.6 if r % 2 else 0.0)
            # frei fuer die Zufahrt: niemand nahe der Kamerabahn / clear for the push: nobody near the camera path
            cx_ = CAM0.x + (CAM1.x - CAM0.x) * L.clamp((y - CAM0.y) / (CAM1.y - CAM0.y))
            if (abs(x - cx_) < 1.7 and y < CAM1.y + 1.6) or (r == 0 and x > -0.8) or (r == 1 and x > 0.8):
                continue
            ph = R.uniform(0, 1)
            f = SFF.cultist(s, loc=(x, y + R.uniform(-0.3, 0.3), 0.0), rot=math.degrees(math.atan2(-x, -(STAGE.y - y))) + R.uniform(-8, 8), pose=PS.CULT_BOW,
                            crowd=r > 1, height=R.uniform(1.66, 1.8), name='cult%d_%d' % (r, i))
            cult.append((f, ph, r))
    # Kniende an den Seiten der Treppe, zur Mitte gewandt: ihre Knochenmasken im Dreiviertelprofil / kneelers at the sides of the steps facing the middle: their bone masks in three-quarter view
    for i, (x, y) in enumerate(((-4.4, 12.6), (-5.6, 14.0), (-3.4, 10.6))):
        rot_ = (62.0 if x < 0 else -62.0) + (i % 2) * 8.0
        f = SFF.cultist(s, loc=(x, y, 0.0), rot=rot_, pose=PS.CULT_UP if i % 2 else PS.CULT_PRAY, crowd=False, height=1.74, name='side%d' % i)
        cult.append((f, 0.3 * i, 2))
    # zwei Akolythen knien auf den Stufen zu beiden Seiten, der Menge (und der Kamera) zugewandt: die Knochenmasken im
    # Fackellicht / two acolytes kneel on the steps at both sides, facing the crowd (and the camera): the bone masks
    for i, (x, y, dr) in enumerate(((-2.7, 12.95, 18.0), (2.6, 12.95, -18.0))):
        z = 0.28 * 4
        rot_ = math.degrees(math.atan2(CAM1.x - x, -(CAM1.y - y))) + dr
        f = SFF.cultist(s, loc=(x, y, z), rot=rot_, pose=PS.CULT_UP, crowd=False, height=1.74, name='turn%d' % i)
        cult.append((f, 0.55 + 0.3 * i, 1))
    # Fackeln an Stangen beiderseits der Treppe / torches on poles on both sides of the steps
    torches = []
    tm = W.MeshB()
    for x, y in ((-5.2, 12.5), (5.4, 12.8), (-9.0, 9.0), (9.5, 9.5)):
        tm.ink = 0.5
        tm.tube((x, y, 0.0), (x, y, 2.8), 0.06, pal[3], n=5)
        tm.ink = 1.0
        tm.cbox(x, y, 2.7, 0.3, 0.3, 0.35, c('ink700', 'brass400', 0.3))
        torches.append(PR.Fire(s, 'd06_torch%d' % len(torches), (x, y, 3.05), width=0.5, height=0.9, n=6, seed=len(torches) + 2))
    tm.build(s, 'd06_torch_poles', [W.arch_mat(s, name='torch_mat')], ink=1.0, cam=cam)
    embers = AT.Particles(s, 'd06_embers', 60, ((-10, 8, 2.5), (10, 14, 9)), (0.4, 0.2, 1.2), (0.02, 0.05), c('fire400', 'yellow400', 0.4), mode='ember', seed=5, sway=0.3)
    ash = AT.Particles(s, 'd06_ash', 140, ((-8, -4, 0), (10, 20, 8)), (0.7, 0.1, -0.3), (0.01, 0.03), c('ink900', 'vesperBlood', 0.4), mode='flake', seed=7, sway=0.4, shape='disc')
    LD.finish(s, sdir, LD.lin('red700', 'fire400', 0.3), LD.lin('fire400', 'yellow400', 0.4), LD.lin('vesperBlood', 'fire400', 0.3), haze_range=(20.0, 260.0, 0.6), rim_width=0.45, bounce_amount=0.2)
    W.haze(s, c('red700', 'fire400', 0.35), start=30.0, dist=420.0, amount=0.8, hfloor=0.6, hscale=40.0, ink=0.7)

    # gluehende Augen: zwei additive Punkte, die dem Kopf folgen / glowing eyes: two additive dots following the head
    em = W.sprite_mat('d06_eyes', attr_col=True, add=True, shape='disc', keep=1.0)
    eb = W.MeshB()
    for sx in (-1, 1):
        eb.card((sx * 0.036, 0.0, 0.0), 0.09, 0.05, (0.0, -10.0, 0.0), A.hexc('flash100'), mat=0, alpha=1.0)
        eb.card((sx * 0.036, -0.002, 0.0), 0.24, 0.13, (0.0, -10.0, 0.0), c('vesperEmber', 'yellow400', 0.35), mat=0, alpha=0.9)
    eyes_ob = eb.build(s, 'd06_eyes', [em], weld=False, shadow=False)
    # Schatten der Kapuze ueber den Augen: auf dem hellen Gesicht gluehen sie sonst nicht (Hell auf Hell)
    # the hood's shadow across the eyes: on the bright face they otherwise do not glow (light on light)
    sm_ = W.sprite_mat('d06_eyeshade', attr_col=True, shape='disc', keep=1.0)
    sb = W.MeshB()
    sb.card((0.0, 0.0, 0.012), 0.34, 0.2, (0.0, -10.0, 0.0), c('ink900', 'vesperBlood', 0.35), mat=0, alpha=0.85)
    shade_ob = sb.build(s, 'd06_eyeshade', [sm_], weld=False, shadow=False)

    def update(t):
        p = L.ease_io(L.clamp(t / DUR))
        s.cam.data.lens = LENS0 + (LENS1 - LENS0) * p
        cpos = CAM0.lerp(CAM1, p)
        s.look(cpos, AIM0.lerp(AIM1, p))
        mal.update(t)
        e = mal.world('eyes')
        # zur Kamera hin versetzt (sie steht tief): sonst liegen die Punkte im Bild auf der Kapuze statt auf den Augen
        # offset towards the camera (it stands low): otherwise the dots land on the hood instead of on the eyes in frame
        to_cam = (cpos - e).normalized()
        eyes_ob.location = e + to_cam * 0.2
        eyes_ob.rotation_euler = (0.0, 0.0, math.radians(-4.0))
        k_eye = L.clamp((t - 0.95) / 0.2)
        L.hide(eyes_ob, k_eye <= 0.0)
        shade_ob.location = e + to_cam * 0.17
        shade_ob.rotation_euler = eyes_ob.rotation_euler
        L.hide(shade_ob, k_eye <= 0.0)
        bell.update(t)
        for f, ph, r in cult:
            # Wellen des Jubels: niederwerfen und Arme heben, versetzt je Reihe / waves of rejoicing: prostrate and raise the arms, offset per row
            k = 0.5 - 0.5 * math.cos(2 * math.pi * (t / 1.5 + ph * 0.35 + r * 0.12))
            f.base = F.blend(f.rig, F.expand(PS.CULT_BOW), F.expand(PS.CULT_UP), L.ease_io(k))
            f.update(t)
        for tc in torches:
            tc.update(t)
        embers.update(t)
        ash.update(t)
        W.clock(t)
    s.on(update)
    return s
