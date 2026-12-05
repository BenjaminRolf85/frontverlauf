"""
Akt VI (Wettlauf, Front, Titel): der Ort des Sternfalls am hellen Tag. Dieselbe Wueste und dasselbe Wrack wie in D05
(fv/starfall.py), aber hohe Sonne, harte Schatten und weisslicher Hitzedunst; dazu die fuenf Kolonnen der Voelker mit
Bannern, ihre Staubfahnen als gezeichnete Ballen mit Schatten auf den Duenen, Fahrspuren und die leuchtende Front.
Act VI (race, front, title): the Starfall site in bright daylight. The same desert and wreck as in D05
(fv/starfall.py), but a high sun, hard shadows and a whitish heat haze; plus the five peoples' columns with banners,
their dust plumes as drawn lumps with shadows on the dunes, wheel tracks and the glowing front.

Bausteine / parts:
  day_cols, lights, day_sky, ground, wreck      der Ort / the place
  Column                                        eine Kolonne: Fahrzeuge auf dem Gelaende, Banner / a column
  Dust                                          Staubfahnen aller Kolonnen (ein Netz, je Bild sortiert) / all dust
  Tracks                                        Fahrspuren, die hinter den Fahrzeugen entstehen / tracks growing behind
  Front                                         die Frontlinie in Signalgelb ueber den Duenen / the hazard-yellow front
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from . import anime as A
from . import atmo as AT
from . import figure as F
from . import korvat_tank as KT
from . import lib as L
from . import scenery as S
from . import starfall as SF
from . import starfall_fx as FX
from . import verdan as V
from . import world as W

c = A.cmix
H = SF.crater_height
# Licht kommt von links vorn, hoch / the light comes from the front left, high
SUN = (-58.0, 54.0)
# Wind: treibt den Staub leicht nach rechts hinten / the wind drifts the dust slightly to the back right
WIND = Vector((1.6, 0.5, 0.0))
STAND_AT = (0.0, 60.0, -44.0)
STAND_YAW = 40.0
FLAT_AT = (-120.0, -150.0, -30.0)
PEOPLES = ['korvat', 'dravon', 'velkar', 'alvenia', 'meridon']
TINT = {'korvat': 'korvatRed', 'dravon': 'dravonGold', 'velkar': 'velkarTeal', 'alvenia': 'alveniaBlue', 'meridon': 'meridonTeal'}


def day_cols():
    """Farben der Wueste am Tag / the desert's colours by day"""
    return dict(sand=c('desert300', 'paper100', 0.22), light=c('desert300', 'paper50', 0.6), dark=c('desert500', 'sandBurnt500', 0.3),
                scorch=c('scorch900', 'sandBurnt700', 0.35), ash=c('ash600', 'desert500', 0.4), glow=A.hexc('xenoGlow'), glass=c('basalt700', 'xeno600', 0.3))


def haze_col():
    return c('paper50', 'hazeDay', 0.45)


def lights(shot):
    """Hohe Sonne: helles warmes Licht, klare kuehle Schatten (hart) / high sun: bright warm light, clear cool shadows (hard)"""
    rot, d = A.sun_rot(*SUN)
    shot.sunlight(rot=tuple(rot))
    shot.toon.set_light(A.lin(c(c('sandBurnt700', 'flowerViolet', 0.42), 'desert500', 0.25)), A.lin(c('desert300', 'sunDawn', 0.3) * 0.93),
                        tuple(v * 1.1 for v in A.lin(c('paper50', 'desert300', 0.25))[:3]) + (1,))
    shot.toon.t1.default_value, shot.toon.t2.default_value = 0.1, 0.42
    return Vector(d)


def day_sky(shot, centre, name='sky_f02', scale=1.0, az=(-80.0, 80.0), el=(-8.0, 44.0)):
    """
    Weisslicher Hitzehimmel: am Horizont fast weiss, darueber blasses Blau, wenige duenne helle Wolkenbaender, ferne
    Duenenketten im Dunst. / whitish heat sky: nearly white at the horizon, pale blue above, a few thin bright cloud
    bands, far dune ranges in the haze.
    """
    w = int(4096 * scale)
    hz = haze_col()
    bands = [
        {'el': 8.0, 'az': az, 'n': 7, 'len': (16, 40), 'thick': (0.4, 1.0), 'jitter': 2.0, 'seed': 6,
         'cols': (c('hazeDay', 'smoke300', 0.35), c('white', 'hazeDay', 0.3), A.hexc('white')), 'split': 0.0},
        {'el': 19.0, 'az': az, 'n': 6, 'len': (24, 60), 'thick': (0.8, 1.9), 'jitter': 4.0, 'seed': 11,
         'cols': (c('hazeDay', 'water300', 0.3), c('white', 'hazeDay', 0.4), A.hexc('white')), 'split': 0.1},
    ]
    grad = [(el[0], hz), (0.0, c('white', 'paper50', 0.4)), (3.0, c('paper50', 'hazeDay', 0.6)), (9.0, c('hazeDay', 'water300', 0.22)), (20.0, c('hazeDay', 'water300', 0.5)),
            (34.0, c('water300', 'water500', 0.35)), (el[1], c('water500', 'water300', 0.3))]
    return AT.sky(shot, name, centre, radius=7000.0, bands=bands, w=w, h=int(w * 0.42), az=az, el=el, sun=(SUN[0], 80.0), grad=grad, glow=None, rays=0.0, seed=31,
                  land=[{'el': 0.8, 'amp': 1.2, 'waves': 5, 'seed': 5, 'col': c(hz, 'desert300', 0.25), 'rim': c('white', 'desert300', 0.2)},
                        {'el': 0.3, 'amp': 0.8, 'waves': 9, 'seed': 8, 'col': c(hz, 'desert300', 0.42), 'rim': c('paper50', 'desert300', 0.3)}])


def ground(shot, cam0, near=None, near_res=4096, marks=(), tag='f02', mid_res=4096, near_cell=1.5):
    """
    Boden in drei Schichten wie D05: fern (grob), Mitte mit Krater, nah (fein, mit Rippeln und eigenen Marken).
    near = (x0, y0, x1, y1). / ground in three layers as D05: far (coarse), middle with the crater, near (fine, with
    ripples and own marks).
    """
    cols = day_cols()
    far_area = (-6000.0, -4000.0, 6000.0, 8000.0)
    mid_area = (-1700.0, -1400.0, 1700.0, 1000.0)

    def far_h(x, y):
        # die grobe Ferne (100 m je Feld) liegt unter der Mitte: sonst stoesst sie zwischen ihren Stuetzpunkten durch
        # das feine Gelaende / the coarse distance (100 m per cell) lies below the middle: otherwise it pokes through
        # the fine terrain between its samples
        inside = min(x - mid_area[0], mid_area[2] - x, y - mid_area[1], mid_area[3] - y)
        return SF.dunes(x, y) * 0.6 - 2.0 - 40.0 * L.clamp((inside - 60.0) / 120.0)
    S.ground(shot, far_h, (12000.0, 12000.0), (120, 120), SF.paint_desert(far_area, 2048, H, SUN[0], cols, seed=3, ripples=False, crater=False, name=tag + '_far'),
             far_area, name=tag + '_far', loc=(0.0, 2000.0, 0.0))
    S.ground(shot, H, (3400.0, 2400.0), (340, 240), SF.paint_desert(mid_area, mid_res, H, SUN[0], cols, seed=5, ripples=False, name=tag + '_mid', marks=(crests,)), mid_area, name=tag + '_mid',
             loc=(0.0, -200.0, 0.2))
    if near is not None:
        sx, sy = near[2] - near[0], near[3] - near[1]
        S.ground(shot, lambda x, y: H(x, y) + 0.12, (sx, sy), (int(sx / near_cell), int(sy / near_cell)),
                 SF.paint_desert(near, near_res, H, SUN[0], cols, seed=7, ripples=True, crater=False, name=tag + '_near', lam=1.6, marks=(crests,) + tuple(marks)),
                 near, name=tag + '_near', loc=((near[0] + near[2]) / 2, (near[1] + near[3]) / 2, 0.0))


def crests(cv):
    """
    Marke fuer paint_desert: gezeichnete Duenenkaemme. Entlang jedes Kamms eine helle Kante auf der Luvseite und ein
    dunkler, hart begrenzter Schattenhang auf der Leeseite (die Lichtbaender allein lassen die Duenen von oben flach).
    A mark for paint_desert: drawn dune crests. Along each crest a light edge on the windward side and a dark,
    hard-edged shaded slope on the lee side (the light bands alone leave the dunes flat from above).
    """
    x0, y0, x1, y1 = cv.area
    yy, xx = np.mgrid[0:cv.h, 0:cv.w].astype(np.float64)
    wx = x0 + (xx + 0.5) / cv.sx
    wy = y1 - (yy + 0.5) / cv.sy
    w = wx * 0.94 + wy * 0.34
    v = -wx * 0.34 + wy * 0.94
    cols = day_cols()
    lee_c = np.asarray(c(cols['dark'], 'sandBurnt500', 0.35), np.float32)
    lit_c = np.asarray(c(cols['light'], 'white', 0.35), np.float32)
    # nicht im Krater (dort liegt Asche) / not inside the crater (ash lies there)
    r = np.hypot(wx - SF.CRATER[0], wy - SF.CRATER[1])
    keep = np.clip((r - SF.CRATER_R * 0.9) / (SF.CRATER_R * 0.35), 0, 1)
    for k, (lam, amp, ph) in enumerate(((310.0, 16.0, 0.3), (170.0, 7.0, 1.7))):
        s_ = (w + 40.0 * np.sin(v / (260.0 + 90 * k) + ph)) / lam
        f = s_ - np.floor(s_)
        str_ = (0.7 + 0.3 * np.sin(v / (400.0 + 70 * k) + ph * 2)) * (1.0 if k == 0 else 0.6)
        lee = ((f > 0.78) & (f < 0.985)) * str_ * keep
        edge = ((f > 0.74) & (f <= 0.78)) * str_ * keep
        cv.img += (lee_c - cv.img) * (lee * 0.5)[..., None].astype(np.float32)
        cv.img += (lit_c - cv.img) * (edge * 0.7)[..., None].astype(np.float32)
    cv.img = cv.img.astype(np.float32)


def wreck(shot, cam0, smoke=True):
    """Das Wrack am Tag mit Rauchsaeulen und violetter Glut / the wreck by day with smoke columns and a violet glow"""
    obs, mats = SF.build_wreck(shot, cam0, at=STAND_AT, flat_at=FLAT_AT, stand_yaw=STAND_YAW, wild=True)
    hull = obs['stand_hull']
    M = SF.pose_matrix('stand', STAND_AT, STAND_YAW)

    def hw(x, y, f=1.0, lift=0.0):
        p = hull.pt(x, y)
        return M @ Vector((p[0], p[1], p[2] * f + lift))
    ups = []
    if smoke:
        sm_d, sm_l = c('smoke700', 'xeno600', 0.3), c('smoke400', 'paper200', 0.35)
        for k, (o, rise, wd, wind) in enumerate(((hw(-80.0, 150.0, 1.0, 6.0), 620.0, (16.0, 80.0), (420.0, 120.0)), (hw(112.0, 160.0, 1.0, 4.0), 460.0, (10.0, 52.0), (360.0, 90.0)))):
            ups.append(FX.Plume(shot, 'race_col%d' % k, tuple(o), sm_d, sm_l, rim=c('paper50', 'white', 0.5), n=52, rise=rise, wind=wind, size=(wd[0] * 3.4, wd[1] * 3.0), seed=3 + 5 * k, alpha=0.95))
    gm = W.sprite_mat('race_glow', attr_col=True, add=True, shape='disc', keep=0.9)
    gl = W.MeshB()
    for p, w_, h_, col_, a in ((hw(-80.0, 95.0, 0.5), 230.0, 200.0, c('xenoGlow', 'zyrrViolet', 0.3), 0.5), (hw(-80.0, 95.0, 0.3), 90.0, 80.0, c('xenoGlow', 'alienMoon100', 0.4), 0.55),
                               (hw(112.0, 138.0, 0.5), 110.0, 90.0, c('xenoGlow', 'zyrrViolet', 0.3), 0.45)):
        gl.card(tuple(p), w_, h_, tuple(cam0), col_, mat=0, alpha=a)
    gl.build(shot, 'race_glow', [gm], weld=False, shadow=False)
    return obs, ups


def haze(shot, start=160.0, dist=2100.0, amount=0.86):
    """Hitzedunst: hell, dicht am Boden / heat haze: bright, dense near the ground"""
    W.haze(shot, haze_col(), start=start, dist=dist, amount=amount, hfloor=0.5, hscale=240.0, ink=0.8)


def _frame(x, y, heading, length=5.0, width=2.6):
    """Lage eines Fahrzeugs auf dem Gelaende: Ort und Drehung aus der Hangneigung / a vehicle's placement on the terrain"""
    fx, fy = math.cos(heading), math.sin(heading)
    hl, hw_ = length * 0.5, width * 0.5
    z0 = H(x, y)
    dzf = (H(x + fx * hl, y + fy * hl) - H(x - fx * hl, y - fy * hl)) / length
    dzs = (H(x - fy * hw_, y + fx * hw_) - H(x + fy * hw_, y - fx * hw_)) / width
    f = Vector((fx, fy, dzf)).normalized()
    left = Vector((-fy, fx, dzs)).normalized()
    up = f.cross(left).normalized()
    left = up.cross(f).normalized()
    return Vector((x, y, z0)), Matrix((f, left, up)).transposed()


# Fahrzeuge je Volk: (Modell, Laenge fuer die Hanglage) / vehicles per people: (model, length for the slope fit)
UNITS = {
    'korvat': ['film', 'film', 'film', 'jeep_korvat', 'film', 'artillery_korvat', 'jeep_korvat', 'film'],
    'dravon': ['tank_dravon', 'tank_dravon', 'jeep_dravon', 'tank_dravon', 'mineLayer_dravon', 'artillery_dravon', 'jeep_dravon', 'tank_dravon', 'tank_dravon', 'jeep_dravon'],
    'velkar': ['teslaTank_velkar', 'tank_velkar', 'tank_velkar', 'jeep_velkar', 'teslaTank_velkar', 'artillery_velkar', 'jeep_velkar', 'tank_velkar', 'tank_velkar', 'jeep_velkar'],
    'alvenia': ['tank_alvenia', 'tank_alvenia', 'jeep_alvenia', 'sunLance_alvenia', 'tank_alvenia', 'reliquary_alvenia', 'jeep_alvenia', 'tank_alvenia', 'artillery_alvenia', 'tank_alvenia'],
    'meridon': ['tank_meridon', 'tank_meridon', 'jeep_meridon', 'tank_meridon', 'artillery_meridon', 'jeep_meridon', 'tank_meridon', 'tank_meridon', 'jeep_meridon', 'tank_meridon'],
}
# Drehung der Spielmodelle, damit vorn +x ist (Grad) / rotation of the game models so that the front is +x (degrees)
UNIT_YAW = 90.0
UNIT_SCALE = 0.66


class Column:
    """
    Eine Kolonne: Fuehrungsfahrzeug an der Spitze, dahinter die anderen versetzt in zwei Reihen (jedes mit freier Sicht
    und eigener Staubfahne), Banner des Volkes auf dem Fuehrungsfahrzeug und auf jedem vierten. start = Ort der Spitze
    bei t = 0, heading in Grad (0 = +x, 90 = +y), speed in m/s. t0 verschiebt den Start (negativ: schon unterwegs).
    A column: the lead vehicle at the head, the others staggered behind in two files (each with a clear view and its own
    dust plume), the people's banner on the lead vehicle and on every fourth. start = the head's place at t = 0, heading
    in degrees (0 = +x, 90 = +y), speed in m/s.
    """

    def __init__(self, shot, people, start, heading, speed, cam, n=None, gap=(17.0, 8.5), seed=1, banner_h=5.2, ink=1.2, film_tank=None, banners=(0, 3, 6), units=None):
        self.shot, self.people, self.speed = shot, people, speed
        self.h = math.radians(heading)
        self.d = Vector((math.cos(self.h), math.sin(self.h), 0.0))
        self.side = Vector((-self.d.y, self.d.x, 0.0))
        self.start = Vector((start[0], start[1], 0.0))
        # warp(t) -> Zeit der Kolonne (fuer Kolonnen, die schneller ins Bild kommen und dann das Tempo der Kamera halten)
        # warp(t) -> the column's own time (for columns that enter fast and then hold the camera's pace)
        self.warp = None
        R = np.random.default_rng(seed)
        names = list(units or UNITS[people])[:n]
        self.items = []
        film_tank = (people == 'korvat') if film_tank is None else film_tank
        tmats = [W.arch_mat(shot, unit=True, name='race_tank')] if film_tank else None
        for i, nm in enumerate(names):
            row = (i + 1) // 2
            back = row * gap[0] + (float(R.uniform(-2.0, 2.0)) if i else 0.0)
            lat = 0.0 if i == 0 else (gap[1] * (0.5 + 0.5 * ((i - 1) // 2 % 2 + (row > 1))) * (1 if i % 2 else -1) + float(R.uniform(-1.2, 1.2)))
            p0 = self.start - self.d * back + self.side * lat
            if nm == 'film' and film_tank:
                ob = KT.build(shot, 'race_%s_%d' % (people, i), (p0.x, p0.y, H(p0.x, p0.y)), self.h, tmats, cam, number=11 + 7 * i, ink=ink, seed=seed * 13 + i)
                rot0, length, width, dust = Matrix.Identity(3), 6.8, 3.0, 1.0
            else:
                if nm == 'film':
                    nm = 'tank_' + people
                ob = L.unit(shot, nm, loc=(p0.x, p0.y, H(p0.x, p0.y)), rot=0.0, scale=UNIT_SCALE, tint=None)
                rot0 = Matrix.Rotation(math.radians(UNIT_YAW), 3, 'Z')
                length, width = (4.4, 2.4) if 'jeep' not in nm else (3.2, 1.8)
                dust = 0.7 if 'jeep' in nm else 0.9
            self.items.append(dict(ob=ob, back=back, lat=lat, rot0=rot0, length=length, width=width, dust=dust, bob=float(R.uniform(0, 6.28)), name=nm))
        self.flags = []
        for i in banners:
            if i >= len(self.items):
                continue
            wm = V.WindMix(tuple(-self.d + Vector((0, 0, 0.06))), 2.25, phase=i * 1.3 + seed, strength=0.5, wave=0.22)
            fig = F.Figure(shot, ['fig_verdan_banner_%s' % people], height=banner_h, wind=wm, ground=(), crease_k=1.0, name='race_banner_%s_%d' % (people, i))
            fig.no_rim('fig_verdan_banner_%s' % people)
            self.flags.append((i, fig, wm))
        self.update(0.0)

    def pos(self, i, t):
        """Ort des Fahrzeugs i zur Zeit t (xy) / place of vehicle i at time t (xy)"""
        it = self.items[i]
        return self.start + self.d * (self.dist(t) - it['back']) + self.side * it['lat']

    def dist(self, t):
        """Weg der Spitze bis zur Zeit t / the head's travel up to time t"""
        return self.speed * (self.warp(t) if self.warp else t)

    def update(self, t):
        for i, it in enumerate(self.items):
            p = self.pos(i, t)
            loc, rot = _frame(p.x, p.y, self.h, it['length'], it['width'])
            # leichtes Nicken im Sand (zwei Bilder gehalten wirkt wie gezeichnet) / a slight pitching in the sand
            nod = Matrix.Rotation(math.radians(0.9) * math.sin(t * 7.0 + it['bob']), 3, 'Y')
            ob = it['ob']
            ob.location = loc
            ob.rotation_euler = (rot @ nod @ it['rot0']).to_euler()
            it['rot'], it['loc'] = rot, loc
        for i, fig, wm in self.flags:
            it = self.items[i]
            # Stange hinten am Fahrzeug, leicht nach hinten geneigt / the pole at the vehicle's rear, leaning back a little
            base = it['loc'] + it['rot'] @ Vector((-it['length'] * 0.3, 0.0, 1.4 if it['name'] == 'film' else 1.0))
            fr = it['rot'] @ Matrix.Rotation(math.radians(-7.0), 3, 'Y')
            fig.root.location = base
            fig.root.rotation_euler = fr.to_euler()
            wm.orient(fr)
            wm.k = 1.0
            fig.update(t)

    def emitters(self):
        """Staubquellen: (Funktion Ort(t), Staerke) je Fahrzeug / dust sources: (place function, strength) per vehicle"""
        out = []
        for i, it in enumerate(self.items):
            out.append((lambda t, i=i, it=it: self.pos(i, t) - self.d * (it['length'] * 0.45), it['dust'], self.d))
        return out


def dust_tiles(name, seeds, shade, body, lit, line, size=384):
    """
    Staubballen als gezeichnete Koerper: ein Haufen Kugeln, daraus eine Hoehe und eine Flaechenrichtung, beleuchtet von
    links oben in drei harten Stufen (Schatten, Koerper, Licht) mit unruhigen Grenzen und duenner Umrisslinie. Ein Bild
    mit allen Ballen nebeneinander, dazu die UV-Felder.
    Dust lumps as drawn bodies: a heap of spheres, from it a height and a surface direction, lit from the upper left in
    three hard steps (shade, body, light) with restless borders and a thin outline. One picture with all lumps side by
    side, plus the UV rectangles.
    """
    tiles = []
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    lx, ly, lz = -0.52, -0.62, 0.59
    for sd in seeds:
        R = np.random.default_rng(sd)
        hz = np.zeros((size, size), np.float32)
        n = 8
        for i in range(n):
            a = R.uniform(0, 2 * math.pi)
            d = size * R.uniform(0.0, 0.2)
            r = size * R.uniform(0.13, 0.22) * (1.25 if i == 0 else 1.0)
            cx, cy = size * 0.5 + math.cos(a) * d * 1.15, size * 0.52 + math.sin(a) * d * 0.8
            q = r * r - (xx - cx) ** 2 - (yy - cy) ** 2
            np.maximum(hz, np.sqrt(np.maximum(q, 0.0)), out=hz)
        ks = size / 384.0
        wob = (A.fbm(size, size, 20 * ks, sd + 3, 3) - 0.5)
        mask = np.where(hz > 0.0, hz - 5.0 * ks + wob * 12.0 * ks, -1.0)
        alpha = np.clip(mask / 1.5, 0, 1)
        hs = A._blur(hz, size * 0.012, 2)
        gy, gx = np.gradient(hs)
        nz = 1.0 / np.sqrt(gx * gx + gy * gy + 1.0)
        dot = (-gx * lx - gy * ly + lz) * nz + wob * 0.22
        col = np.where((dot > 0.8)[..., None], np.asarray(lit, np.float32), np.where((dot > 0.42)[..., None], np.asarray(body, np.float32), np.asarray(shade, np.float32)))
        edge = (mask > 0.0) & (mask < size * 0.02)
        col = np.where(edge[..., None], np.asarray(line, np.float32), col)
        tiles.append(np.concatenate([col, alpha[..., None]], 2))
    img = np.concatenate(tiles, 1)
    k = len(seeds)
    return W.image(name, img), [(i / k + 0.002, 0.0, (i + 1) / k - 0.002, 1.0) for i in range(k)]


# Ursprung der Bodenzeichnungen (Schatten, Spuren): weit weg, damit sie vor Staub und Front gezeichnet werden
# origin of the ground drawings (shadows, tracks): far away so they are drawn before dust and front
FAR_ORIGIN = (0.0, 9000.0, 0.0)


class Dust:
    """
    Staubfahnen als gezeichnete Ballen: je Quelle eine Kette von Karten, die am Heck entstehen, im Wind liegen bleiben,
    wachsen, steigen und am Ende schrumpfen (keine weichen Schleier: feste Formen in zwei Sandtoenen mit hellem Saum).
    Alle Karten liegen in einem Netz und werden je Bild von hinten nach vorn sortiert. Unter jeder Karte liegt ein
    Schattenfleck auf dem Boden, in Sonnenrichtung versetzt.
    Dust plumes as drawn lumps: per source a chain of cards born at the rear, staying in the wind, growing, rising and
    shrinking at the end (no soft veils: solid shapes in two sand tones with a light fringe). All cards live in one mesh
    and are sorted back to front per frame. Below each card a shadow patch lies on the ground, offset along the sun.
    """

    def __init__(self, shot, name, sources, life=7.5, step=0.26, size=(1.6, 9.5), seed=5, dur=8.0, far=None, shadow=0.36, t_min=None, hard=False, near=(7.0, 16.0), tile=384):
        self.shot = shot
        R = np.random.default_rng(seed)
        # heller als der Sand (Staub im Mittagslicht), Schattenseite sandig dunkel, Umriss als warme Linie
        # lighter than the sand (dust in noon light), the shade side a sandy dark, the outline a warm line
        shade, body, lit, line = c('desert500', 'sandBurnt500', 0.3), c('desert300', 'paper100', 0.55), c('paper50', 'white', 0.35), c('sandBurnt700', 'desert500', 0.35)
        img, uvs = dust_tiles(name, tuple(seed + 4 * k for k in range(8)), shade, body, lit, line, size=tile)
        self.near = near
        self.uvs = np.asarray(uvs, np.float32)
        mat = W.sprite_mat(name, tex=img, attr_col=True, keep=0.35)
        cards = []
        for k, (fn, strength, d) in enumerate(sources):
            # ferne Quellen: weniger, groessere Karten mit laengerem Leben (lange Fahne) / far sources: fewer, larger cards living longer
            f = far[k] if far is not None else 1.0
            lf, st = life * (1.0 + 1.6 * (f - 1.0)), step * f
            b = -lf + float(R.uniform(0, st))
            while b < dur:
                cards.append(dict(fn=fn, b=b, life=lf * float(R.uniform(0.8, 1.15)), s0=size[0] * strength * f, s1=size[1] * strength * f * float(R.uniform(0.75, 1.25)),
                                  off=Vector((float(R.uniform(-0.6, 0.6)), float(R.uniform(-0.6, 0.6)), 0.0)) * strength, uv=int(R.integers(0, len(uvs))), flip=False,
                                  ph=float(R.uniform(0, 6.28)), lift=float(R.uniform(0.35, 0.6))))
                b += st * float(R.uniform(0.8, 1.2))
        for cd in cards:
            p = cd['fn'](cd['b'])
            cd['p0'] = Vector((p.x, p.y, 0.0)) + cd['off']
            cd['z0'] = H(cd['p0'].x, cd['p0'].y)
        self.cards = cards
        n = len(cards)
        self.n = n
        self.me, self.ob = FX._quads(shot, name, n, mat)
        sm = W.sprite_mat(name + '_sh', attr_col=True, shape='hdisc' if hard else 'disc', keep=0.0)
        self.sme, self.sob = FX._quads(shot, name + '_sh', n, sm)
        # Reihenfolge der durchscheinenden Netze (nach Abstand des Ursprungs zur Kamera): Schatten zuerst, Ballen zuletzt
        # draw order of the blended meshes (by the origin's distance to the camera): shadows first, lumps last
        self.sob.location = FAR_ORIGIN
        self.ob.location = shot.cam.location.copy()
        self.org = np.array(self.ob.location)
        self.shadow = shadow
        rot, sd = A.sun_rot(*SUN)
        self.sun = Vector(sd)
        self.sh_col = np.asarray(W.col(c(c('sandBurnt700', 'flowerViolet', 0.4), 'desert500', 0.2))[:3], np.float32)
        self.t_min = t_min

    def update(self, t):
        cam = self.shot.cam.matrix_world
        cp = np.array(cam.translation)
        right, upv, fwd = np.array(cam.col[0][:3]), np.array(cam.col[1][:3]), -np.array(cam.col[2][:3])
        n = self.n
        P = np.zeros((n, 3))
        SZ = np.zeros(n)
        AL = np.zeros(n)
        for i, cd in enumerate(self.cards):
            a = t - cd['b']
            if a <= 0.0 or a >= cd['life']:
                continue
            u = a / cd['life']
            sz = cd['s0'] + (cd['s1'] - cd['s0']) * (1.0 - (1.0 - u) ** 2.2)
            # am Ende schrumpfen (der Ballen loest sich auf, statt durchsichtig zu werden) / shrink at the end
            k = 1.0 if u < 0.72 else 1.0 - ((u - 0.72) / 0.28) ** 1.6
            sz *= k * (1.0 + 0.05 * math.sin(t * 1.3 + cd['ph']))
            w = WIND * (a ** 0.8) * 1.0
            P[i] = (cd['p0'].x + w.x, cd['p0'].y + w.y, cd['z0'] + sz * cd['lift'] + 0.25 * a)
            SZ[i] = sz
            AL[i] = min(1.0, a / 0.12) * (1.0 if u < 0.8 else max(0.0, 1.0 - (u - 0.8) / 0.2) ** 0.5)
        depth = (P - cp) @ fwd
        # Ballen dicht vor der Kamera schrumpfen weg (sonst fuellt eine einzige Karte das Bild) / lumps right before the camera shrink away
        SZ = SZ * np.clip((depth - self.near[0]) / self.near[1], 0.0, 1.0)
        order = np.argsort(-depth)
        P, SZ, AL = P[order], SZ[order], AL[order]
        hs = SZ * 0.62
        v = np.empty((n, 4, 3))
        rv, uv_ = np.outer(hs, right), np.outer(hs, upv)
        Pl = P - self.org
        v[:, 0] = Pl - rv - uv_
        v[:, 1] = Pl + rv - uv_
        v[:, 2] = Pl + rv + uv_
        v[:, 3] = Pl - rv + uv_
        self.me.vertices.foreach_set('co', v.ravel())
        uvl = np.empty((n, 8), np.float32)
        for j, i in enumerate(order):
            cd = self.cards[i]
            u0, v0, u1, v1 = self.uvs[cd['uv']]
            if cd['flip']:
                u0, u1 = u1, u0
            uvl[j] = (u0, v0, u1, v0, u1, v1, u0, v1)
        self.me.uv_layers[0].data.foreach_set('uv', uvl.ravel())
        col = np.ones((n, 4, 4), np.float32)
        col[:, :, 3] = AL[:, None]
        self.me.color_attributes['Col'].data.foreach_set('color', col.ravel())
        self.me.update()
        # Schatten auf dem Boden: Fleck dort, wo der Sonnenstrahl durch die Ballenmitte den Boden trifft
        # shadows on the ground: a patch where the sun ray through the lump's centre meets the ground
        s = self.sun
        sv = np.zeros((n, 4, 3))
        scol = np.zeros((n, 4, 4), np.float32)
        scol[:, :, :3] = self.sh_col
        for j in range(n):
            if AL[j] <= 0.0 or SZ[j] <= 0.05:
                continue
            p, sz = P[j], SZ[j]
            gx, gy = p[0], p[1]
            hz = max(0.0, p[2] - H(gx, gy))
            gx -= s.x / s.z * hz
            gy -= s.y / s.z * hz
            # etwas weiter zur Schattenseite geschoben, sonst deckt der Ballen seinen eigenen Schatten zu
            # pushed a little further to the shade side, otherwise the lump covers its own shadow
            sh = math.hypot(s.x, s.y) or 1.0
            gx -= s.x / sh * sz * 0.55
            gy -= s.y / sh * sz * 0.55
            r = sz * 0.62
            for q, (ax, ay) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
                x, y = gx + ax * r * 1.25, gy + ay * r
                sv[j, q] = (x - FAR_ORIGIN[0], y - FAR_ORIGIN[1], H(x, y) + 0.22 - FAR_ORIGIN[2])
            scol[j, :, 3] = self.shadow * AL[j]
        self.sme.vertices.foreach_set('co', sv.ravel())
        self.sme.color_attributes['Col'].data.foreach_set('color', scol.ravel())
        self.sme.update()


class Tracks:
    """
    Fahrspuren: je Fahrzeug zwei dunkle Rillen mit hellem Wulst, die mit dem Fahrzeug wachsen (das Netz liegt auf dem
    ganzen Weg, noch nicht befahrene Punkte fallen auf den Ort des Fahrzeugs zusammen).
    Tracks: two dark grooves with a light lip per vehicle, growing with the vehicle (the mesh covers the whole path,
    points not yet driven collapse onto the vehicle's place).
    """

    def __init__(self, shot, name, columns, dur, back=260.0, step=3.0, alpha=0.5):
        self.rows = []
        verts, faces, cols = [], [], []
        dark = W.col(c('desert500', 'sandBurnt700', 0.45))
        lip = W.col(c('desert300', 'paper50', 0.5))
        for col_ in columns:
            for i, it in enumerate(col_.items):
                w2 = it['width'] * 0.36
                tw = 0.42 if it['name'] != 'film' and 'tank' not in it['name'].lower() else 0.62
                s_end = col_.dist(dur) + 2.0
                ss = np.arange(-back, s_end, step)
                for off, wd, cc, a in ((-w2, tw, dark, alpha), (w2, tw, dark, alpha), (-w2 - tw * 0.8, tw * 0.35, lip, alpha * 0.8), (w2 + tw * 0.8, tw * 0.35, lip, alpha * 0.8)):
                    base = len(verts)
                    pts = []
                    for s_ in ss:
                        p = col_.start + col_.d * (s_ - it['back']) + col_.side * (it['lat'] + off)
                        for sg in (-1, 1):
                            q = p + col_.side * (sg * wd * 0.5)
                            pts.append((q.x, q.y, H(q.x, q.y) + 0.2))
                    verts += pts
                    for k in range(len(ss) - 1):
                        faces.append((base + 2 * k, base + 2 * k + 1, base + 2 * k + 3, base + 2 * k + 2))
                        cols += [(cc[0], cc[1], cc[2], a)] * 4
                    self.rows.append((col_, it, base, ss, np.asarray(pts, np.float64)))
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        ca.data.foreach_set('color', np.asarray(cols, np.float32).ravel())
        me.materials.append(W.sprite_mat(name, attr_col=True, keep=0.0))
        self.me = me
        self.co = np.asarray(verts, np.float64) - np.array(FAR_ORIGIN)
        self.ob = bpy.data.objects.new(name, me)
        self.ob.location = FAR_ORIGIN
        shot.sc.collection.objects.link(self.ob)
        self.ob.visible_shadow = False

    def update(self, t):
        co = self.co.copy()
        for col_, it, base, ss, pts in self.rows:
            s_now = col_.dist(t) - it['length'] * 0.3
            m = np.repeat(ss > s_now, 2)
            if m.any():
                k = int(np.searchsorted(ss, s_now))
                k = max(1, min(len(ss) - 1, k))
                f = (s_now - ss[k - 1]) / (ss[k] - ss[k - 1])
                for sg in (0, 1):
                    edge = pts[2 * (k - 1) + sg] * (1 - f) + pts[2 * k + sg] * f - np.array(FAR_ORIGIN)
                    idx = base + np.nonzero(m)[0]
                    idx = idx[(idx - base) % 2 == sg]
                    co[idx] = edge
        self.me.vertices.foreach_set('co', co.ravel())
        self.me.update()


def front_path(n=400, x0=-900.0, x1=900.0, y=-600.0, amp=1.0):
    """Verlauf der Front ueber die Duenen (Welt, xy): eine unruhige Linie quer vor dem Krater / the front's course across the dunes"""
    xs = np.linspace(x0, x1, n)
    u = (xs - xs[0]) / (xs[-1] - xs[0])
    ys = y + amp * (46.0 * np.sin(u * 5.4 + 0.4) + 22.0 * np.sin(u * 13.0 + 1.1) - 30.0 * (u - 0.5) + 3.0 * np.sin(u * 61.0))
    return np.stack([xs, ys], 1)


class Front:
    """
    Die Frontlinie: ein Band in Signalgelb, das dem Gelaende folgt und sich selbst zieht (progress 0..1), mit hellem Kern
    und additivem Schein; kleine Funken laufen an der Spitze.
    The front line: a hazard-yellow band following the terrain and drawing itself (progress 0..1), with a bright core
    and an additive glow; the line is broken like chalk (gaps from a fixed pattern).
    """

    def __init__(self, shot, name, path, width=5.0, glow=22.0, lift=0.6):
        self.path = np.asarray(path, np.float64)
        seg = np.linalg.norm(np.diff(self.path, axis=0), axis=1)
        self.s = np.concatenate([[0], np.cumsum(seg)])
        self.s /= self.s[-1]
        n = len(self.path)
        tang = np.gradient(self.path, axis=0)
        tang /= np.linalg.norm(tang, axis=1)[:, None]
        nrm = np.stack([-tang[:, 1], tang[:, 0]], 1)
        R = np.random.default_rng(7)
        # Druck der Kreide: Breite schwankt / the chalk's pressure: the width varies
        press = 0.82 + 0.25 * np.sin(self.s * 61.0) + 0.1 * np.sin(self.s * 173.0 + 1.0)
        self.layers = []
        # auf hellem Sand liest sich Gelb nur gegen Dunkel: erst ein dunkler Hof (der Sand um die Linie liegt im Schatten
        # ihres Lichts), dann der Schein, ein Tuscherand, das Band und der helle Kern
        # on bright sand yellow only reads against dark: first a dark halo (the sand around the line lies in the shadow
        # of its light), then the glow, an ink edge, the band and the bright core
        for nm, wd, col_, a, add, shape in ((name + '_shade', glow, c('sandBurnt700', 'ink800', 0.35), 0.6, False, 'hfade'), (name + '_glow', glow * 0.6, c('hazard', 'fire400', 0.25), 0.6, True, 'hfade'),
                                            (name + '_ink', width * 1.5, A.hexc('ink900'), 1.0, False, None), (name + '_line', width, A.hexc('hazard'), 1.0, False, None),
                                            (name + '_core', width * 0.34, c('flash100', 'white', 0.4), 1.0, False, None)):
            # Querschnitt: Baender mit festem Rand (zwei Reihen) oder mit auslaufendem Rand (fuenf Reihen, Deckung je Ecke)
            # cross-section: bands with a hard edge (two rows) or with a fading edge (five rows, alpha per corner)
            rows = ((-1.0, 1.0), (1.0, 1.0)) if shape is None else ((-1.0, 0.0), (-0.45, 0.55), (0.0, 1.0), (0.45, 0.55), (1.0, 0.0))
            k = len(rows)
            verts, faces, cols = [], [], []
            cc = W.col(col_)
            for i in range(n):
                p, q = self.path[i], nrm[i] * wd * 0.5 * (press[i] if shape is None else 1.0)
                for sg, _ in rows:
                    x, y = p[0] + q[0] * sg, p[1] + q[1] * sg
                    verts.append((x, y, H(x, y) + lift + 0.08 * len(self.layers)))
            for i in range(n - 1):
                for j in range(k - 1):
                    faces.append((k * i + j, k * (i + 1) + j, k * (i + 1) + j + 1, k * i + j + 1))
                    cols += [(cc[0], cc[1], cc[2], a * rows[j][1])] * 2 + [(cc[0], cc[1], cc[2], a * rows[j + 1][1])] * 2
            me = bpy.data.meshes.new(nm)
            me.from_pydata(verts, [], faces)
            ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
            ca.data.foreach_set('color', np.asarray(cols, np.float32).ravel())
            me.materials.append(W.sprite_mat(nm, attr_col=True, add=add, keep=0.4 if 'shade' in nm else 1.0))
            ob = bpy.data.objects.new(nm, me)
            shot.sc.collection.objects.link(ob)
            ob.visible_shadow = False
            self.layers.append((me, np.asarray(cols, np.float32).reshape(-1, 4, 4), k - 1))
        self.set(1.0)

    def tip(self, progress):
        """Ort der Spitze (xy) / the tip's place (xy)"""
        return np.array([np.interp(progress, self.s, self.path[:, 0]), np.interp(progress, self.s, self.path[:, 1])])

    def set(self, progress, pulse=1.0):
        sm = (self.s[:-1] + self.s[1:]) * 0.5
        vis = (sm <= progress).astype(np.float32) * pulse
        for me, cols, per in self.layers:
            cc = cols.copy()
            cc[:, :, 3] *= np.repeat(vis, per)[:, None]
            me.color_attributes['Col'].data.foreach_set('color', cc.ravel())
            me.update()
