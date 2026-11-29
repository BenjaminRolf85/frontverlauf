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
TOWER = Vector((9.5, 31.0, 0.0))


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


def village(s, cam, pal):
    """
    Pilgerdorf: Glockenturm aus Lehm mit offener Glockenstube, Treppe mit Plattform, flache Lehmhaeuser mit dunklen Tueren,
    Stoffbahnen, Stangen. / pilgrim village: an adobe bell tower with an open belfry, steps with a platform, flat adobe
    houses with dark doors, cloth awnings, poles.
    """
    c = A.cmix
    R = np.random.default_rng(7)
    mats = S.facade_mats(s, glass=c('ink900', 'vesperBlood', 0.3), win_cols=('fire400', 'yellow400', 'fire400', 'sunDusk', 'fire400'))
    mb = W.MeshB()
    adobe, adobe2, dark, wood = pal
    # Treppe und Plattform / steps and platform
    for i in range(8):
        w_ = 8.0 - i * 0.4
        mb.box(STAGE.x - w_ / 2, STAGE.y - 4.6 + i * 0.5, 0.0, STAGE.x + w_ / 2, STAGE.y + 4.0, 0.28 * (i + 1), c(adobe, dark, 0.08 * (i % 2)), S.MAT['plain'], bay=2.0, floor=1.0)
    # Glockenturm: Schaft, Gesims, Glockenstube mit Bogen (Saeulen an den Ecken), Kuppel, Spitze / bell tower
    tx, ty = TOWER.x, TOWER.y
    mb.box(tx - 2.8, ty - 2.8, 0.0, tx + 2.8, ty + 2.8, 6.5, adobe, S.MAT['slit'], bay=2.8, floor=3.2)
    mb.box(tx - 3.1, ty - 3.1, 6.5, tx + 3.1, ty + 3.1, 7.1, adobe2, 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.box(tx + sx * 2.9 - 0.45, ty + sy * 2.9 - 0.45, 7.1, tx + sx * 2.9 + 0.45, ty + sy * 2.9 + 0.45, 12.1, adobe, 0)
    mb.box(tx - 3.1, ty - 3.1, 12.1, tx + 3.1, ty + 3.1, 12.9, adobe2, 0)
    mb.revolve(tx, ty, [(3.0, 12.9), (2.8, 14.1), (2.2, 15.3), (1.2, 16.3), (0.01, 16.9)], c(adobe, 'vesperBlood', 0.25), n=16)
    mb.ink = 0.5
    mb.tube((tx, ty, 16.9), (tx, ty, 20.0), 0.08, c('brass400', 'ink700', 0.3), n=6)
    mb.ink = 1.0
    # Ring mit Zacken (Zeichen der Glut) an der Spitze / ring with points (the ember sign) on the spire
    for k in range(8):
        a = k / 8 * 2 * math.pi
        mb.tube((tx + math.cos(a) * 0.5, ty, 19.4 + math.sin(a) * 0.5), (tx + math.cos(a) * 0.9, ty, 19.4 + math.sin(a) * 0.9), 0.06, c('brass400', 'fire400', 0.3), n=4)
    # Haeuser links und rechts in zwei Reihen / houses left and right in two rows
    for row, (y0, n_) in enumerate(((22.0, 5), (38.0, 7))):
        for i in range(n_):
            for side in (-1, 1):
                x = side * (8.5 + i * (7.5 + 2 * row) + R.uniform(-1, 1))
                y = y0 + R.uniform(-3, 4) + abs(x) * 0.12
                w_, d_, h_ = R.uniform(5, 8), R.uniform(5, 7), R.uniform(3.4, 6.0)
                if abs(x - TOWER.x) < 7.5 and abs(y - TOWER.y) < 7.5:
                    continue
                col = adobe if (i + row) % 2 else adobe2
                mb.box(x - w_ / 2, y - d_ / 2, 0.0, x + w_ / 2, y + d_ / 2, h_, col, S.MAT['res'] if i % 3 else S.MAT['plain'], bay=2.6, floor=3.0, top=c(col, dark, 0.2))
                mb.dens = 0.3
                # Bruestung auf dem Dach, Holzbalken ragen heraus / parapet on the roof, wooden beams stick out
                mb.box(x - w_ / 2, y - d_ / 2, h_, x + w_ / 2, y - d_ / 2 + 0.3, h_ + 0.5, c(col, dark, 0.1), 0)
                mb.ink = 0.4
                for k in range(3):
                    bx = x - w_ / 2 + w_ * (k + 0.5) / 3
                    mb.tube((bx, y - d_ / 2 + 0.2, h_ - 0.5), (bx, y - d_ / 2 - 0.6, h_ - 0.5), 0.12, wood, n=4)
                mb.ink = 1.0
    ob = mb.build(s, 'd06_village', mats, ink=1.2, cam=cam)
    return ob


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
    village(s, cam, pal)
    bell = Bell(s, cam)
    # Malachar auf der Plattform / Malachar on the platform
    mal = SFF.make(s, 'vesper', loc=tuple(STAGE), rot=-4.0, pose=PS.MALACHAR_LIFT, t=0.0)
    mal.layer(P.breathe(0.8, phase=0.1))
    mal.track([(0.0, PS.MALACHAR_LIFT), (0.85, PS.MALACHAR_RAISE, L.ease_out), (3.0, PS.MALACHAR_RAISE)])
    LD.face_keys(mal, SFF.FIGS['vesper'], [(0.0, 'rapture', 0.0), (0.95, 'rapture', 1.0)], step=True)
    # Kniende Glaeubige in Reihen, mit dem Gesicht zum Propheten; nah: grosse Ruecken / kneeling faithful in rows facing the prophet
    cult = []
    rows = ((4.6, 3, 2.3), (6.9, 5, 2.0), (9.1, 6, 1.9), (11.0, 7, 1.8), (12.8, 8, 1.7))
    for r, (y, n, gap) in enumerate(rows):
        for i in range(n):
            x = (i - (n - 1) / 2) * gap + R.uniform(-0.3, 0.3) + (0.6 if r % 2 else 0.0)
            if (abs(x - cam.x) < 1.0 and y < 5.0) or (r == 0 and x > 0.5) or (r == 1 and x > 1.5):
                continue
            ph = R.uniform(0, 1)
            f = SFF.cultist(s, loc=(x, y + R.uniform(-0.3, 0.3), 0.0), rot=math.degrees(math.atan2(-x, -(STAGE.y - y))) + R.uniform(-8, 8), pose=PS.CULT_BOW,
                            crowd=r > 1, height=R.uniform(1.66, 1.8), name='cult%d_%d' % (r, i))
            cult.append((f, ph, r))
    # Kniende an den Seiten der Treppe, zur Mitte gewandt: ihre Knochenmasken im Dreiviertelprofil / kneelers at the sides of the steps facing the middle: their bone masks in three-quarter view
    for i, (x, y) in enumerate(((-4.4, 11.6), (-5.6, 13.2), (4.6, 11.0), (5.8, 12.6), (-3.6, 9.4), (3.9, 9.0))):
        rot_ = (62.0 if x < 0 else -62.0) + (i % 2) * 8.0
        f = SFF.cultist(s, loc=(x, y, 0.0), rot=rot_, pose=PS.CULT_UP if i % 2 else PS.CULT_PRAY, crowd=False, height=1.74, name='side%d' % i)
        cult.append((f, 0.3 * i, 2))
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

    def update(t):
        s.look(cam + Vector((0.0, 0.25 * L.ease_io(t / DUR), 0.04 * L.ease_io(t / DUR))), aim)
        mal.update(t)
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
