"""
Die Heimat der Dravon fuer den Anime-Schnitt (Einstellungen E2a, E2b, E2c): der Festungsstaat bei Nacht im Regen, in
wahrem Massstab (1 Einheit = 1 Meter, Voss ist 1,90 m gross). Eine Kommandomauer mit Wehrgang laeuft entlang +y; aus
ihr ragt die Tribuene des Kommandanten in den Exerzierhof (x < 0). Der Hof ist auf die Tribuene ausgerichtet: gelbe
Kreisboegen und Strahlen im Beton, das Faustemblem im Boden, Bloecke von Soldaten, die zur Tribuene stehen, Kolonnen im
Gleichschritt. Ringsum hohe Mauern mit Tuermen und dem Haupttor, Kasernen, Bunker, Geschuetze auf der Mauer,
Flutlichtmasten, Scheinwerfer, die ueber Hof und Wolken streichen, dahinter das Bergbaugebirge mit den Lichtern der Gruben.
The Dravon homeland for the anime cut (shots E2a, E2b, E2c): the fortress state at night in the rain, at true scale (1
unit = 1 metre, Voss is 1.90 m tall). A command wall with a wall walk runs along +y; the commander's tribune juts out
of it into the parade yard (x < 0). The yard is laid out towards the tribune: yellow arcs and rays in the concrete, the
fist emblem in the ground, blocks of soldiers facing the tribune, columns marching in step. All around tall walls with
towers and the main gate, barracks, bunkers, guns on the wall, floodlight masts, searchlights sweeping yard and clouds,
behind them the mining mountains with the lights of the pits.

Schichten fuer die Tiefe / depth layers: Bruestung, Posten oder Tribuene (dunkel, scharf) - Voss - Hof mit den Bloecken
in Lichtkreisen (leichter Dunst) - Mauern, Tor, Kasernen (starker Dunst, Fenster leuchten) - gemaltes Gebirge - Himmel.
Farben nur aus Tokens (Schwarz-Gold der Dravon, kaltes Nachtblau als Gegenfarbe); alles deterministisch.
"""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Vector

from . import anime as A
from . import atmo as AT
from . import korvat as K
from . import lib as L
from . import scenery as S
from . import troops as T
from . import world as W

# Version der gemalten Bilder dieser Welt (erhoehen, wenn sich ein Maler aendert) / version of this world's painted pictures
DV = 7
c = A.cmix
SKY_SCALE = float(os.environ.get('FV_SKY', '1.0'))

# ---------- Lageplan / site plan ----------
WALL_H = 7.0                              # Hoehe des Wehrgangs / height of the wall walk
PULPIT_H = 0.7                            # Kanzel des Kommandanten auf der Tribuene / the commander's pulpit on the tribune
WALL_X = (0.0, 9.0)                       # Kommandomauer: Hofseite bei x = 0 / command wall: yard side at x = 0
YARD = (-330.0, -250.0, 0.0, 330.0)       # Exerzierhof (x0, y0, x1, y1) / parade yard
TRIB = (-5.6, -2.7, 0.0, 2.7)             # Tribuene / tribune
M = (-3.9, 0.6)                           # Standort des Kommandanten / the commander's place
STAND_Z = WALL_H + PULPIT_H
# Faustemblem im Boden: Mitte, Halbachse quer, Halbachse in Blickrichtung von der Tribuene (gestreckt: aus der flachen
# Sicht der Tribuene erscheint es rund) / fist emblem in the ground: centre, half axis across, half axis along the view
# from the tribune (stretched: from the tribune's shallow view it appears round)
EMBLEM = (-52.0, -74.0, 30.0, 54.0)
NORTH_H, WEST_H = 27.0, 22.0
GATE_X = -150.0
# Flutlichtmasten im Hof (x, y) / floodlight masts in the yard
# Bildbereich des gemalten Himmels (Azimut): schmal, damit er bei 62 mm scharf bleibt; Einstellungen drehen ihn (turn)
# picture range of the painted sky (azimuth): narrow so it stays sharp at 62 mm; shots turn it (turn)
SKY_AZ = (-44.0, 32.0)
FLAG_ARC = (-64, -38, -13, 13, 38, 64)
FLOODS = ((-34.0, 118.0), (-150.0, 96.0), (-250.0, 150.0), (-62.0, 236.0), (-196.0, 250.0), (-120.0, -60.0), (-262.0, -20.0), (-40.0, -140.0), (-200.0, -170.0), (-292.0, 262.0))
# Tuerme der Kommandomauer: (y, Breite, Hoehe) / towers of the command wall: (y, width, height)
TOWERS = ((-62.0, 14.0, 30.0), (66.0, 14.0, 37.0), (196.0, 13.0, 31.0))


def yard_height(x, y):
    return 0.0


# ---------- Faust / fist ----------
# Die Blockfaust des Emblems als Rechtecke im Einheitsfeld (x nach rechts, z nach oben): (x0, z0, x1, z1, Gold?)
# the emblem's block fist as rectangles in the unit field (x right, z up): (x0, z0, x1, z1, gold?)
FIST = (
    (-0.30, -0.47, 0.30, -0.25, True),                                                  # Handgelenk / wrist
    (-0.42, -0.21, 0.42, 0.06, True),                                                   # Handflaeche / palm
    (-0.42, 0.10, -0.23, 0.38, True), (-0.20, 0.10, -0.01, 0.44, True), (0.02, 0.10, 0.21, 0.42, True), (0.24, 0.10, 0.42, 0.35, True),   # Finger / fingers
    (-0.12, -0.14, 0.56, 0.035, False), (-0.09, -0.11, 0.53, 0.005, True),              # Daumen mit dunklem Rand / thumb with a dark edge
)


def fist_faces(mb, size, gold, dark, y=0.0, emit=0.0):
    """Faust als Flaechen in der xz-Ebene der aktuellen Matrix (Blick nach -y) / the fist as faces in the xz plane of the current matrix (facing -y)"""
    for i, (x0, z0, x1, z1, g) in enumerate(FIST):
        yy = y - 0.01 * (i + 1)
        mb.face([(x0 * size, yy, z0 * size), (x1 * size, yy, z0 * size), (x1 * size, yy, z1 * size), (x0 * size, yy, z1 * size)], gold if g else dark, emit=emit if g else 0.0)


def _fist_mask(U, V):
    """Masken der Faust im Einheitsfeld: (Gold, dunkler Rand) / masks of the fist in the unit field: (gold, dark edge)"""
    g = np.zeros(U.shape, bool)
    d = np.zeros(U.shape, bool)
    for x0, z0, x1, z1, gold in FIST:
        k = (U >= x0) & (U < x1) & (V >= z0) & (V < z1)
        if gold:
            g |= k
            d &= ~k
        else:
            d |= k
            g &= ~k
    return g, d


# ---------- gemalter Hof / the painted yard ----------
def paint_yard(area, n):
    """
    Draufsicht des Hofs fuer area = (x0, y0, x1, y1) in n x n Bildpunkten, an Weltkoordinaten gemalt (jede Schicht bekommt
    denselben Maler in ihrer Aufloesung): nasser Beton in drei Toenen, Plattenfugen, Pfuetzen, gelbe Kreisboegen und
    Strahlen um die Tribuene, Marschbahnen, das Faustemblem, Lichtkreise der Flutlichtmasten, Kettenspuren.
    Top view of the yard for area at n x n pixels, painted at world coordinates (every layer gets the same painter at
    its own resolution): wet concrete in three tones, slab joints, puddles, yellow arcs and rays around the tribune,
    marching lanes, the fist emblem, the floodlight masts' pools of light, track marks.
    """
    return np.concatenate([_yard_rows(area, n, r, min(n, r + 384)) for r in range(0, n, 384)], 0)


def _yard_rows(area, n, r0, r1):
    x0, y0, x1, y1 = area
    px = (x1 - x0) / n
    X, Y = np.meshgrid(np.linspace(x0, x1, n, dtype=np.float64), np.linspace(y1, y0, n, dtype=np.float64)[r0:r1])
    rows = r1 - r0

    def show(period):
        return float(np.clip((period / px - 1.5) / 2.5, 0, 1))

    def line(dist, width):
        """Deckung einer Linie der Breite width bei Abstand dist (geglaettet auf einen Bildpunkt) / coverage of a line of width at distance dist (smoothed to one pixel)"""
        return np.clip((width / 2 + px / 2 - np.abs(dist)) / px, 0, 1) * min(1.0, width / px + 0.25)

    base = c('dravonAnthracite', 'rock600', 0.22)
    dark = c('dravonAnthracite', 'dravonBlack', 0.5)
    lite = c('dravonAnthracite', 'rock600', 0.5)
    f1 = K.wfbm(X, Y, 46.0, 3, 3)
    f2 = K.wfbm(X * 0.6, Y, 9.0, 8, 3)
    img = np.where((f1 > 0.56)[..., None], lite, np.where((f1 < 0.43)[..., None], dark, base)).astype(np.float32)
    img *= np.where(f2 > 0.6, 1.06, np.where(f2 < 0.36, 0.93, 1.0))[..., None].astype(np.float32)
    # Plattenfugen / slab joints
    a = show(8.0)
    if a > 0:
        j = np.maximum(line(np.mod(X + 4.0, 8.0) - 4.0, 0.16), line(np.mod(Y + 4.0, 8.0) - 4.0, 0.16)) * a
        img *= (1 - 0.42 * j)[..., None].astype(np.float32)
    # Kreisboegen und Strahlen um die Tribuene (gelbe Farbe, abgetreten) / arcs and rays around the tribune (yellow paint, worn)
    dx, dy = X - TRIB[0], Y - 0.0
    rr = np.hypot(dx, dy)
    th = np.degrees(np.arctan2(dy, -dx))          # 0 = nach Westen in den Hof / 0 = west into the yard
    yel = c('yellow500', 'dravonGold', 0.5) * 0.92
    wear = 0.55 + 0.45 * (K.wfbm(X, Y, 3.2, 21, 2) > 0.42)
    m = np.zeros(X.shape, np.float32)
    for r in (42.0, 84.0, 126.0, 168.0, 210.0, 252.0, 294.0):
        m = np.maximum(m, line(rr - r, 0.7))
    ray = np.mod(th + 7.5, 15.0) - 7.5
    m = np.maximum(m, line(np.radians(ray) * rr, 0.5) * (rr > 42.0) * (rr < 300.0))
    # Marschbahn entlang der Mauer / marching lane along the wall
    m = np.maximum(m, np.maximum(line(X + 11.0, 0.6), line(X + 30.0, 0.6)) * (np.mod(Y, 12.0) < 7.5))
    m *= wear * (np.abs(th) < 97.0) * (X < -0.5)
    img += (yel[None, None, :] - img) * (m * 0.78)[..., None]
    # Faustemblem / fist emblem
    ex, ey, et, er = EMBLEM
    rd = np.array([ex - TRIB[0], ey - 0.0])
    rd /= np.linalg.norm(rd)
    # Koordinaten des Emblems: v von der Tribuene weg (oben), u quer / emblem coordinates: v away from the tribune (up), u across
    ev = (X - ex) * rd[0] + (Y - ey) * rd[1]
    eu = (X - ex) * rd[1] - (Y - ey) * rd[0]
    ed = np.hypot(eu / et, ev / er)
    if float(ed.min()) < 1.3:
        edge = px / et
        k = np.clip((1.0 - ed) / edge + 0.5, 0, 1)
        img += (c('dravonBlack', 'dravonAnthracite', 0.35)[None, None, :] - img) * k[..., None]
        gold = c('dravonGold', 'yellow500', 0.3)
        ring = np.maximum(line((ed - 0.955) * et, 1.6), line((ed - 0.8) * et, 0.5))
        g, d = _fist_mask(eu / (et * 1.3), ev / (er * 1.3))
        ang = np.degrees(np.arctan2(ev / er, eu / et))
        rays = (np.abs(np.mod(ang + 11.25, 22.5) - 11.25) < 2.0) & (ed > 0.83) & (ed < 0.93)
        gm = np.maximum(ring, np.maximum(g, rays).astype(np.float32)) * (0.7 + 0.3 * wear) * (ed < 1.02)
        img += (gold[None, None, :] - img) * gm[..., None]
        img[d & (ed < 1.0)] = c('dravonBlack', 'dravonAnthracite', 0.2)
    # Kettenspuren vom Fahrzeugpark zum Tor / track marks from the vehicle park to the gate
    a = show(3.0)
    if a > 0:
        tx = X + 268.0 + 14.0 * np.sin(Y * 0.011)
        tr = np.maximum(line(np.abs(tx) - 1.5, 0.55), line(np.abs(tx - 9.0) - 1.5, 0.55)) * (Y > -200) * a
        img *= (1 - 0.3 * tr)[..., None].astype(np.float32)
    # Pfuetzen: spiegeln den Himmel, nah an den Masten das Licht / puddles: mirror the sky, near the masts the light
    pud = K.wfbm(X, Y, 13.0, 31, 3) + 0.25 * K.wfbm(X, Y, 2.8, 33, 2)
    pk = np.clip((pud - 0.74) * 30.0 * min(1.0, 2.2 / px + 0.3) + 0.5, 0, 1)
    glow = np.zeros(X.shape, np.float32)
    for fx, fy in FLOODS:
        glow += np.exp(-((X - fx) ** 2 + (Y - fy) ** 2) / (30.0 ** 2)).astype(np.float32)
    glow = np.clip(glow, 0, 1)
    warm = c('dravonGold', 'paper100', 0.45)
    sky = c('sky700', 'rock400', 0.3)
    pc = sky[None, None, :] + (warm - sky)[None, None, :] * glow[..., None]
    img += (pc - img) * (pk * 0.7)[..., None]
    # Lichtkreise: der nasse Beton wird heller und waermer / pools of light: the wet concrete turns brighter and warmer
    lit = c('rock400', 'dravonGold', 0.3)
    img += (lit[None, None, :] - img) * (glow * 0.62)[..., None]
    img *= (1.0 + 0.6 * glow)[..., None]
    # Fuss der Mauern dunkler / darker at the foot of the walls
    foot = np.clip(1 - (-X) / 5.0, 0, 1) + np.clip(1 - (YARD[3] - Y) / 6.0, 0, 1) + np.clip(1 - (X - YARD[0]) / 6.0, 0, 1)
    img *= (1 - 0.3 * np.clip(foot, 0, 1))[..., None].astype(np.float32)
    return np.clip(img, 0, 1)


def ground(shot, near=None, near_res=4096):
    """Hof in zwei Schichten mit demselben Maler: ganz (0,2 m je Bildpunkt) und nah (near = Bereich) / the yard in two layers with the same painter: whole and near"""
    out = []
    layers = [('all', (-560.0, -420.0, 260.0, 400.0), 4096, 0.0)]
    if near:
        layers.append(('near', near, near_res, 0.03))
    for name, area, res, lift in layers:
        if area[2] - area[0] != area[3] - area[1]:
            raise ValueError('area must be square')
        tex = A.painted('dv_yard_%s_%d_%d_%d_k%d' % (name, int(area[0]), int(area[1]), res, DV), paint_yard, area, res)
        ob = S.ground(shot, lambda x, y: lift, (area[2] - area[0], area[3] - area[1]), (2, 2), tex, area, name='dv_yard_' + name,
                      loc=((area[0] + area[2]) / 2, (area[1] + area[3]) / 2))
        out.append(ob)
    return out


# ---------- Fassaden / facades ----------
def _cell(kind):
    """
    Fassadenfeld des Festungsbetons (wie scenery._facade_cell: RGB = Faktor auf die Wandfarbe, Alpha = Scheibe):
    'conc' Schalbretter, Fuge, Ankerloecher, Regenstreifen; 'slit' dazu eine liegende Scharte; 'barr' zwei schmale
    Kasernenfenster; 'steel' genietete Torplatten.
    Facade cell of the fortress concrete (as scenery._facade_cell: RGB = factor on the wall colour, alpha = pane):
    'conc' board marks, joint, tie holes, rain streaks; 'slit' plus a lying embrasure; 'barr' two narrow barracks
    windows; 'steel' riveted gate plates.
    """
    n = 512
    rgb = np.full((n, n, 3), 0.9, np.float32)
    al = np.zeros((n, n), np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    X, Y = (xx + 0.5) / n, 1.0 - (yy + 0.5) / n
    R = np.random.default_rng({'conc': 3, 'slit': 5, 'barr': 7, 'steel': 9}[kind])

    def rect(x0, y0, x1, y1, col=None, a=None):
        k = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
        if col is not None:
            rgb[k] = col
        if a is not None:
            al[k] = a
        return k

    if kind == 'steel':
        rgb[:] = 0.86
        for i in range(4):
            rect(0, i * 0.25, 1, i * 0.25 + 0.02, 0.6)
            rect(0, i * 0.25 + 0.02, 1, i * 0.25 + 0.035, 1.0)
        rect(0, 0, 0.03, 1, 0.6)
        rect(0.47, 0, 0.5, 1, 0.66)
        rect(0.5, 0, 0.515, 1, 1.0)
        for gx in np.arange(0.09, 1.0, 0.12):
            for gy in np.arange(0.085, 1.0, 0.25):
                k = (X - gx) ** 2 + (Y - gy) ** 2 < 0.012 ** 2
                rgb[k] = 0.58
                rgb[(X - gx + 0.004) ** 2 + (Y - gy - 0.004) ** 2 < 0.006 ** 2] = 1.0
    else:
        # Schalbretter / board marks
        for i in range(8):
            rect(0, i * 0.125, 1, i * 0.125 + 0.008, 0.8)
            rgb[(Y >= i * 0.125 + 0.008) & (Y < i * 0.125 + 0.125)] *= float(R.uniform(0.95, 1.02))
        rect(0, 0, 0.012, 1, 0.66)
        rect(0.012, 0, 0.02, 1, 0.98)
        for gx in (0.25, 0.75):
            for gy in (0.2, 0.7):
                rgb[(X - gx) ** 2 + (Y - gy) ** 2 < 0.011 ** 2] = 0.55
        # Regenstreifen von oben / rain streaks from the top
        for _ in range(7):
            sx, sw, sl = R.uniform(0.04, 0.96), R.uniform(0.006, 0.022), R.uniform(0.25, 0.8)
            k = (np.abs(X - sx) < sw * (0.4 + 0.6 * (Y - (1 - sl)) / sl)) & (Y > 1 - sl)
            rgb[k] *= 0.84
        if kind == 'slit':
            # schmale stehende Scharte mit Betonrahmen und Sturz / a narrow upright slit with a concrete frame and lintel
            rect(0.4, 0.22, 0.6, 0.8, 1.0)
            rect(0.38, 0.8, 0.62, 0.84, 1.0)
            rect(0.4, 0.2, 0.6, 0.22, 0.66)
            rect(0.455, 0.27, 0.545, 0.75, (0.24, 0.25, 0.29), 1.0)
            rect(0.455, 0.7, 0.545, 0.75, (0.16, 0.17, 0.2))
            for sx in (0.43, 0.5, 0.57):
                k = (np.abs(X - sx) < 0.012) & (Y < 0.37) & (Y > 0.37 - R.uniform(0.12, 0.3))
                rgb[k] *= 0.8
        elif kind == 'barr':
            rect(0, 0.0, 1, 0.045, 1.0)
            rect(0, 0.045, 1, 0.065, 0.66)
            for wx in (0.24, 0.62):
                rect(wx - 0.025, 0.3, wx + 0.165, 0.72, 1.0)
                rect(wx - 0.025, 0.28, wx + 0.165, 0.3, 0.68)
                rect(wx, 0.325, wx + 0.14, 0.695, (0.26, 0.27, 0.31), 1.0)
                rect(wx, 0.5, wx + 0.14, 0.515, 0.8, 0.0)
    out = np.concatenate([rgb, al[..., None]], 2)
    return out.reshape(n // 2, 2, n // 2, 2, 4).mean((1, 3))


MAT = {'flat': 0, 'conc': 1, 'slit': 2, 'barr': 3, 'steel': 4}
WIN = ('dravonGold', 'yellow500', 'window300', 'dravonGold', 'yellow400')


def facade_mats(shot):
    """Materialsatz der Festung: [0] glatt, dann Beton, Scharte, Kaserne, Stahl / the fortress's material set: [0] plain, then concrete, embrasure, barracks, steel"""
    mats = [W.arch_mat(shot, name='dv_plain')]
    glass = c('dravonBlack', 'sky800', 0.5)
    for kind in ('conc', 'slit', 'barr', 'steel'):
        mats.append(W.arch_mat(shot, tex=W.image('dv_cell_' + kind, _cell(kind)), glass=glass, win_cols=WIN, name='dv_' + kind, keep=0.55))
    return mats


CONC = [c('dravonAnthracite', 'rock600', 0.42), c('dravonAnthracite', 'rock600', 0.3), c('dravonAnthracite', 'rock400', 0.36), c('rock600', 'dravonAnthracite', 0.45)]
DARK = c('dravonBlack', 'dravonAnthracite', 0.4)
STEEL = c('dravonAnthracite', 'smoke700', 0.5)
GOLD = c('dravonGold', 'yellow500', 0.2)
LAMP = c('dravonGold', 'paper50', 0.55)


# ---------- Bauteile / parts ----------
def merlons(mb, a, b, z, col, n=None, w=2.4, t=0.9, h=1.5, gap=1.7):
    """Zinnen entlang der Strecke a-b (xy) auf Hoehe z / merlons along the segment a-b (xy) at height z"""
    a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
    d = b - a
    ln = d.length
    n = n or max(1, int((ln + gap) / (w + gap)))
    rot = math.degrees(math.atan2(d.y, d.x))
    step = ln / n
    for i in range(n):
        p = a + d * ((i + 0.5) / n)
        mb.push(p.x, p.y, z, rot=rot)
        ww = min(w, step - 0.6)
        mb.box(-ww / 2, -t / 2, 0, ww / 2, t / 2, h, col, top=_lt(col, 1.08))
        mb.pop()
    # durchlaufender Sockel / continuous plinth
    mb.push(a.x, a.y, z, rot=rot)
    mb.box(0, -t / 2, 0, ln, t / 2, 0.55, col, top=_lt(col, 1.08))
    mb.pop()


def _lt(col, k):
    return np.clip(np.asarray(A.hexc(col) if isinstance(col, str) else col, np.float32) * k, 0, 1)


def gun(mb, x, y, z, rot, size=1.0, elev=18.0):
    """Geschuetz auf der Mauer: Sockel, kantiger Turm, Zwillingsrohre / gun on the wall: base, angular turret, twin barrels"""
    mb.push(x, y, z, rot=rot, scale=size)
    mb.cyl(0, 0, 0, 2.1, 0.7, DARK, n=10)
    mb.box(-1.5, -1.9, 0.7, 1.5, 1.6, 2.2, STEEL, top=_lt(STEEL, 1.15))
    mb.frustum(-1.5, -1.9, 1.5, 1.6, 2.2, 0.5, 0.45, STEEL, top=_lt(STEEL, 1.2))
    e = math.radians(elev)
    for sx in (-0.55, 0.55):
        a = Vector((sx, -1.8, 1.55))
        b = a + Vector((0, -math.cos(e), math.sin(e))) * 5.4
        mb.ink = 0.5
        mb.tube(a, b, 0.17, DARK, n=6)
        mb.tube(b, b + Vector((0, -math.cos(e), math.sin(e))) * 0.5, 0.24, DARK, n=6)
        mb.ink = 1.0
    mb.box(-0.9, -2.1, 1.1, 0.9, -1.8, 2.0, DARK)
    mb.pop()


def tower(mb, lights, cam, cx, cy, w, d, h, z0=0.0, lit=0.3, crown=True, seed=1, lamp=True):
    """
    Festungsturm: geboeschter Fuss, Schaft mit Scharten, auskragende Plattform mit Zinnen, Aufbau mit Mast. Rueckgabe:
    Ort des Scheinwerfers auf dem Aufbau. / fortress tower: battered foot, shaft with embrasures, a cantilevered
    platform with merlons, a hut with a mast. Returns the searchlight's place on the hut.
    """
    R = np.random.default_rng(seed)
    col = CONC[int(R.integers(0, len(CONC)))]
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    uo = int(R.integers(0, 200)) * 2
    foot = h * 0.42
    if z0 == 0.0:
        # geboeschter Fuss bis fast zur halben Hoehe: der Turm steht schwer / a battered foot up to almost half the height: the tower stands heavy
        mb.frustum(x0 - 3.2, y0 - 3.2, x1 + 3.2, y1 + 3.2, 0.0, foot, 3.2, _lt(col, 0.92), top=_lt(col, 0.92))
        for k in range(1, 4):
            zz, ins = foot * k / 4.0, 3.2 * k / 4.0
            mb.box(x0 - 3.25 + ins, y0 - 3.25 + ins, zz, x1 + 3.25 - ins, y1 + 3.25 - ins, zz + 0.22, _lt(col, 0.74), cap=False)
    mb.box(x0, y0, z0, x1, y1, h, col, mat=MAT['slit'], bay=4.6, floor=4.6, uo=uo, g0=1.0, g1=0.25, dens=lit, cap=False)
    mb.box(x0 - 1.3, y0 - 1.3, h, x1 + 1.3, y1 + 1.3, h + 1.1, _lt(col, 1.06), bottom=True)
    top = h + 1.1
    if crown:
        for a, b in (((x0 - 0.9, y0 - 0.9), (x1 + 0.9, y0 - 0.9)), ((x1 + 0.9, y0 - 0.9), (x1 + 0.9, y1 + 0.9)), ((x1 + 0.9, y1 + 0.9), (x0 - 0.9, y1 + 0.9)), ((x0 - 0.9, y1 + 0.9), (x0 - 0.9, y0 - 0.9))):
            merlons(mb, a, b, top, col)
    hw = w * 0.26
    mb.box(cx - hw, cy - hw, top, cx + hw, cy + hw, top + 3.4, _lt(col, 0.92), mat=MAT['slit'], bay=hw * 2, floor=3.4, uo=uo + 5, dens=1.0, top=DARK)
    mb.ink = 0.4
    mb.tube((cx + hw * 0.5, cy, top + 3.4), (cx + hw * 0.5, cy, top + 3.4 + h * 0.3), 0.16, DARK, n=4, r2=0.05)
    mb.ink = 1.0
    old = lights.off
    lights.cbox(cx + hw * 0.5, cy, top + 3.4 + h * 0.3, 0.5, 0.5, 0.5, 'red500', emit=1.0)
    lights.card((cx + hw * 0.5, cy, top + 3.6 + h * 0.3), 5.0, 5.0, cam, 'red500', mat=1, alpha=0.5)
    lights.off = old
    return Vector((cx - hw * 0.4, cy, top + 3.4 + 0.9))


def hanging_banner(mb, x, y, z, rot, w=5.0, h=16.0):
    """Senkrechtes Banner an einer Wand: schwarzes Tuch, Goldrand, die Faust / a vertical banner on a wall: black cloth, a gold border, the fist"""
    mb.push(x, y, z, rot=rot)
    black = c('dravonBlack', 'dravonAnthracite', 0.3)
    mb.face([(-w / 2, -0.25, -h), (w / 2, -0.25, -h), (w / 2, -0.25, 0), (-w / 2, -0.25, 0)], black)
    b = 0.3
    for (a0, a1, b0, b1) in ((-w / 2, w / 2, -b, 0), (-w / 2, w / 2, -h, -h + b * 2.2), (-w / 2, -w / 2 + b, -h, 0), (w / 2 - b, w / 2, -h, 0)):
        mb.face([(a0, -0.27, b0), (a1, -0.27, b0), (a1, -0.27, b1), (a0, -0.27, b1)], GOLD)
    mb.push(0, -0.28, -h * 0.36)
    fist_faces(mb, w * 0.78, GOLD, black)
    mb.pop()
    mb.ink = 0.5
    mb.tube((-w / 2 - 0.3, -0.3, 0.1), (w / 2 + 0.3, -0.3, 0.1), 0.12, DARK, n=5)
    mb.ink = 1.0
    mb.pop()


def floodlight(mb, lights, cam, x, y, h=24.0):
    """Flutlichtmast: Gittermast, Querjoch mit vier Leuchten, Lichthof / floodlight mast: a pole, a yoke with four lamps, a halo"""
    mb.ink = 0.5
    mb.tube((x, y, 0), (x, y, h), 0.42, DARK, n=5, r2=0.22)
    mb.box(x - 0.9, y - 0.9, 0, x + 0.9, y + 0.9, 1.4, CONC[1])
    mb.tube((x - 3.0, y, h), (x + 3.0, y, h), 0.14, DARK, n=4)
    mb.ink = 1.0
    for dx in (-2.6, -0.9, 0.9, 2.6):
        lights.cbox(x + dx, y, h - 0.75, 1.1, 0.7, 0.8, LAMP, emit=1.0)
    lights.card((x, y, h - 0.3), 15.0, 15.0, cam, LAMP, mat=1, alpha=0.5)
    S.flat_disc(lights, (x, y, 0.09), 26.0, LAMP, 2, alpha=0.22)


def barracks(mb, R, cx, cy, w, d, floors, rot=0.0, lit=0.3):
    """Kaserne: langer Riegel mit schmalen Fenstern, Flachdach mit Lueftern, Tor / barracks: a long block with narrow windows, a flat roof with vents, a door"""
    col = CONC[int(R.integers(0, len(CONC)))]
    h = floors * 3.7
    mb.push(cx, cy, 0, rot=rot)
    mb.box(-w / 2, -d / 2, 0, w / 2, d / 2, h, col, mat=MAT['barr'], bay=3.7, floor=3.7, uo=int(R.integers(0, 200)) * 2, g0=0.0, g1=1.0, dens=lit, cap=False)
    mb.box(-w / 2 - 0.5, -d / 2 - 0.5, h, w / 2 + 0.5, d / 2 + 0.5, h + 0.8, _lt(col, 1.05), top=DARK, bottom=True)
    for i in range(int(w / 16)):
        x = -w / 2 + 8 + i * 16 + float(R.uniform(-2, 2))
        mb.cbox(x, 0, h + 0.8, 2.4, 2.4, 1.4, STEEL, top=DARK)
    mb.pop()


def bunker(mb, cx, cy, rot=0.0, size=1.0, lit=0.8):
    """Bunker: flacher Betonklotz mit Scharten und abgeschraegter Decke / bunker: a low concrete block with embrasures and a chamfered roof"""
    mb.push(cx, cy, 0, rot=rot, scale=size)
    col = CONC[2]
    mb.box(-7, -5, 0, 7, 5, 3.2, col, mat=MAT['slit'], bay=4.6, floor=3.2, g0=0.0, g1=1.0, dens=lit, cap=False)
    mb.frustum(-7.4, -5.4, 7.4, 5.4, 3.2, 1.3, 1.6, _lt(col, 0.95), top=_lt(col, 1.08))
    mb.pop()


# ---------- Atemdampf / breath vapour ----------
class Breath:
    """
    Atemdampf am Ventil der Maske: weiche, halb durchsichtige Scheiben (atmo.Particles 'puff'), die vom Ventil weg nach
    vorn und oben treiben, wachsen und vergehen; die Quelle folgt dem Kopf.
    Breath vapour at the mask's valve: soft translucent discs (atmo.Particles 'puff') drifting away from the valve
    forward and up, growing and fading; the source follows the head.
    """
    VALVE = (0, 0.03, 0.27)

    def __init__(self, shot, fig, n=12, life=1.15, speed=0.26, size=(0.028, 0.06), alpha=0.6, side=1.0):
        self.fig = fig
        o = fig.bone_world('head', self.VALVE)
        # der Dampf zieht im Bild zur Seite und nach oben (nicht auf die Kamera zu, dort bliebe er vor dem Ventil stehen)
        # the vapour drifts sideways and up in the picture (not towards the camera, where it would hang in front of the valve)
        M = shot.cam.rotation_euler.to_matrix()
        right, back = M @ Vector((1, 0, 0)), M @ Vector((0, 0, 1))
        v = right * (speed * side) + Vector((0, 0, speed * 0.3)) + back * (speed * 0.2)
        self.p = AT.Particles(shot, 'dv_breath', n, ((0, 0, 0), (1, 1, 1)), tuple(v), size, c('paper50', 'dravonGold', 0.1), mode='puff', seed=3, alpha=alpha, sway=0.015, life=life, origins=[tuple(o)])

    def update(self, t):
        self.p.origins[:] = np.array(self.fig.bone_world('head', self.VALVE))
        self.p.update(t)


# ---------- Scheinwerfer / searchlights ----------
class Searchlight:
    """
    Lichtkegel eines Scheinwerfers als additiver flacher Kegel (wie gezeichnet: eine helle Flaeche, zum Ende hin
    auslaufend) mit Lichtfleck am Boden. aim(t) liefert das Ziel; der Kegel wird je Bild neu gesetzt.
    The light cone of a searchlight as an additive flat cone (as drawn: one bright shape fading towards its end) with a
    spot on the ground. aim(t) returns the target; the cone is rebuilt per frame.
    """
    SEG = 20

    def __init__(self, shot, name, origin, aim, color, r0=0.5, spread=0.055, alpha=0.3, spot=True, fade=0.25, reach=1.0):
        self.o, self.aim, self.r0, self.spread, self.reach = Vector(origin), aim, r0, spread, reach
        n = self.SEG
        me = bpy.data.meshes.new(name)
        me.from_pydata([(0, 0, 0)] * (2 * n), [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
        col = W.col(color)
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        cols = []
        for _ in range(n):
            cols += [(col[0], col[1], col[2], alpha), (col[0], col[1], col[2], alpha), (col[0], col[1], col[2], alpha * fade), (col[0], col[1], col[2], alpha * fade)]
        ca.data.foreach_set('color', np.asarray(cols, np.float32).ravel())
        me.uv_layers.new(name='UVMap')
        me.materials.append(W.sprite_mat('dv_beam', attr_col=True, add=True, keep=1.0))
        self.me = me
        self.ob = bpy.data.objects.new(name, me)
        shot.sc.collection.objects.link(self.ob)
        self.ob.visible_shadow = False
        self.spot = None
        if spot:
            sm = bpy.data.meshes.new(name + '_spot')
            sm.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
            sa = sm.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
            sa.data.foreach_set('color', np.tile(np.array([col[0], col[1], col[2], min(1.0, alpha * 1.5)], np.float32), 4))
            uv = sm.uv_layers.new(name='UVMap')
            uv.data.foreach_set('uv', np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32))
            sm.materials.append(W.sprite_mat('dv_spot', attr_col=True, add=True, shape='disc', keep=1.0))
            self.spot = bpy.data.objects.new(name + '_spot', sm)
            shot.sc.collection.objects.link(self.spot)
            self.spot.visible_shadow = False
        self.update(0.0)

    def update(self, t):
        tg = Vector(self.aim(t))
        d = tg - self.o
        ln = d.length * self.reach
        ax = d.normalized()
        u = ax.cross(Vector((0, 0, 1)))
        u = u.normalized() if u.length > 1e-5 else Vector((1, 0, 0))
        v = ax.cross(u)
        r1 = self.r0 + ln * self.spread
        n = self.SEG
        co = np.empty((2 * n, 3), np.float32)
        end = self.o + ax * ln
        for i in range(n):
            a = 2 * math.pi * i / n
            k = u * math.cos(a) + v * math.sin(a)
            co[i] = self.o + k * self.r0
            co[n + i] = end + k * r1
        self.me.vertices.foreach_set('co', co.ravel())
        self.me.update()
        if self.spot is not None:
            # Lichtfleck: Ellipse in Strahlrichtung gestreckt / spot: an ellipse stretched along the beam
            sn = max(0.12, -ax.z)
            self.spot.location = (tg.x, tg.y, 0.12)
            self.spot.rotation_euler = (0, 0, math.atan2(ax.y, ax.x))
            self.spot.scale = (min(r1 / sn, r1 * 7.0) * 1.5, r1 * 1.5, 1.0)


def tripod_light(shot, at, cam, ink=1.3):
    """Scheinwerfer auf einem Dreibein (Vordergrund): Trommel mit leuchtender Scheibe / a searchlight on a tripod (foreground): a drum with a glowing lens"""
    mb = W.MeshB()
    x, y, z = at
    for a in (20, 140, 260):
        mb.ink = 0.5
        mb.tube((x + 0.7 * math.cos(math.radians(a)), y + 0.7 * math.sin(math.radians(a)), z), (x, y, z + 1.45), 0.05, DARK, n=5)
    mb.ink = 1.0
    mb.cyl(x, y, z + 1.35, 0.16, 0.25, DARK, n=8)
    mb.push(x, y, z + 1.75, rot=30.0)
    mb.box(-0.42, -0.5, -0.38, 0.42, 0.5, 0.38, STEEL, top=_lt(STEEL, 1.2), bottom=True)
    mb.face([(-0.36, -0.52, -0.32), (0.36, -0.52, -0.32), (0.36, -0.52, 0.32), (-0.36, -0.52, 0.32)], LAMP, emit=1.0)
    mb.pop()
    return mb.build(shot, 'dv_tripod', [W.arch_mat(shot, name='dv_plain')], ink=ink, cam=tuple(cam))


def sweep(base, amp, period, phase=0.0, z=0.0):
    """Ziel, das auf einer Ellipse wandert / a target wandering on an ellipse"""
    def aim(t):
        a = 2 * math.pi * (t / period) + phase
        return (base[0] + amp[0] * math.cos(a), base[1] + amp[1] * math.sin(a), z)
    return aim


# ---------- Himmel / sky ----------
def _mountains(img, spec):
    """
    Bergbaugebirge in den Nachthimmel malen: zwei gezackte Kaemme (fern heller, nah fast schwarz), im nahen die Stufen
    der Tagebaue als helle Baender, Lichterketten der Gruben und Foerderbaender, Foerdertuerme mit roten Warnlichtern,
    Schlote mit Rauch im Widerschein.
    Paint the mining mountains into the night sky: two jagged ridges (far lighter, near almost black), in the near one
    the benches of the open pits as light bands, strings of lights of pits and conveyors, head frames with red beacons,
    chimneys with smoke in the glow.
    """
    h, w = spec.h, spec.w
    R = np.random.default_rng(41)
    az = np.linspace(spec.az[0], spec.az[1], w, dtype=np.float32)
    px_az = (spec.az[1] - spec.az[0]) / w

    def ridge(seed, base, amp, cell):
        f = A.fbm(2, w, cell / px_az, seed, 4)[0]
        g = A.fbm(2, w, cell * 0.22 / px_az, seed + 7, 3)[0]
        p = np.clip((1.0 - np.abs(2.0 * f - 1.0) - 0.12) / 0.88, 0, 1)
        q = 1.0 - np.abs(2.0 * g - 1.0)
        return base + amp * (0.66 * p ** 1.15 + 0.34 * q * (0.35 + 0.65 * p))

    yy = np.arange(h, dtype=np.float32)[:, None]

    def rows(el):
        return np.interp(np.tan(np.radians(el)), [math.tan(math.radians(spec.el[0])), math.tan(math.radians(spec.el[1]))], [h - 1, 0])

    far = ridge(3, 3.6, 6.4, 20.0)
    near = ridge(11, 2.0, 4.4, 13.0)
    tf, tn = rows(far), rows(near)
    cf = c('dravonAnthracite', 'sky700', 0.5) * 0.9
    cn = c('dravonBlack', 'dravonAnthracite', 0.5)
    rim = c('dravonGold', 'dravonAnthracite', 0.55)
    mf = np.clip(yy - tf[None, :] + 0.5, 0, 1)
    img = img * (1 - mf[..., None]) + cf[None, None, :] * mf[..., None]
    # Schneefelder der fernen Gipfel als blasse Flecken / snow fields of the far peaks as pale patches
    line = 6.6 + 1.4 * (A.fbm(2, w, 9.0 / px_az, 23, 3)[0] - 0.5) + 0.7 * (1.0 - np.abs(2.0 * A.fbm(2, w, 1.6 / px_az, 29, 2)[0] - 1.0))
    ts = rows(line.astype(np.float32))
    snow = (yy > tf[None, :] + 0.5) & (yy < ts[None, :]) & (far[None, :] > line[None, :])
    img[snow] = c('rock400', 'sky700', 0.5)
    # Lichtkante der fernen Gipfel / light edge of the far peaks
    fe = (yy - tf[None, :] > -0.5) & (yy - tf[None, :] < 1.3)
    img[fe] = img[fe] * 0.5 + c('rock400', 'sky700', 0.35) * 0.5
    mn = np.clip(yy - tn[None, :] + 0.5, 0, 1)
    img = img * (1 - mn[..., None]) + cn[None, None, :] * mn[..., None]
    edge = (yy - tn[None, :] > -0.5) & (yy - tn[None, :] < 1.6)
    img[edge] = img[edge] * 0.45 + rim * 0.55
    # Tagebaustufen: Baender gleicher Hoehe im nahen Kamm / open-pit benches: bands of equal height in the near ridge
    el_px = np.abs(rows(2.0) - rows(1.0))
    inside = yy - tn[None, :]
    for k in range(1, 9):
        e = 0.62 * k + 1.6
        ty = rows(np.full(w, e, np.float32))
        band = (np.abs(yy - ty[None, :]) < 0.7) & (inside > 3) & (A.fbm(2, w, 60, 50 + k, 2)[0] > 0.56)[None, :]
        img[band] = img[band] * 0.74 + c('rock600', 'dravonGold', 0.3) * 0.26
    # Lichter / lights
    lamp = c('dravonGold', 'paper50', 0.4)
    for _ in range(int(520 * SKY_SCALE)):
        x = int(R.integers(2, w - 2))
        k = int(R.integers(1, 9))
        e = 0.62 * k + 1.6 + float(R.normal(0, 0.03))
        if e > near[x] - 0.25:
            continue
        y = int(rows(e))
        if 1 < y < h - 2:
            b = float(R.uniform(0.5, 1.0))
            img[y, x] += (lamp - img[y, x]) * b
            if b > 0.8:
                img[y, x - 1:x + 2] += (lamp - img[y, x - 1:x + 2]) * 0.4
                img[y - 1:y + 2, x] += (lamp - img[y - 1:y + 2, x]) * 0.4
    # Foerdertuerme und Schlote auf dem nahen Kamm / head frames and chimneys on the near ridge
    red = A.hexc('red500')
    for i in range(11):
        x = int(R.integers(30, w - 30))
        y = int(tn[x])
        s = float(R.uniform(0.8, 1.6)) * el_px * 0.42
        if R.random() < 0.55:
            # Foerderturm: A-Bock mit Seilscheibe / head frame: an A-frame with a sheave
            for dy in range(int(s * 2.2)):
                wd = int(s * 0.5 * (1 - dy / (s * 2.2)) + 1)
                img[max(0, y - dy), max(0, x - wd):x + wd + 1] = cn * 0.8
                if dy % 3 == 0:
                    img[max(0, y - dy), max(0, x - wd):x + wd + 1] = cn * 1.6
            yy0 = max(1, y - int(s * 2.2) - 1)
            img[yy0 - 1:yy0 + 2, x - 1:x + 2] = red
        else:
            hh = int(s * 3.0)
            img[max(0, y - hh):y, x:x + max(2, int(s * 0.3))] = cn * 0.8
            img[max(1, y - hh - 2):max(2, y - hh), x:x + 2] = red
    return img


def sky(shot, cam, name='sky_dravon', turn=0.0):
    """Nachthimmel der Dravon: goldener Widerschein am Horizont, schwere Wolkenbaenke, von unten angeleuchtet / the Dravon night sky: a golden glow on the horizon, heavy cloud banks lit from below"""
    w = int(5120 * SKY_SCALE)
    glow = c('dravonGold', 'dravonAnthracite', 0.56)
    lo = (c('dravonBlack', 'sky900', 0.45), c('dravonAnthracite', 'dravonGold', 0.2), c('dravonAnthracite', 'dravonGold', 0.34))
    mid = (c('dravonBlack', 'ink900', 0.35), c('dravonAnthracite', 'sky800', 0.5), c('dravonAnthracite', 'sky700', 0.3))
    hi = (c('ink900', 'dravonBlack', 0.4), c('dravonBlack', 'sky800', 0.5), c('dravonBlack', 'sky800', 0.5))
    # lange, flache Schichtwolken in drei Hoehen: unten vom Lager angeleuchtet, oben fast schwarz
    # long, flat stratus at three heights: lit by the camp below, almost black above
    bands = [
        {'el': 12.5, 'az': (-60, 50), 'n': 9, 'len': (30, 70), 'thick': (1.4, 3.0), 'jitter': 2.2, 'seed': 4, 'rim': 1.2, 'cols': lo, 'split': 0.1},
        {'el': 21.0, 'az': (-60, 50), 'n': 8, 'len': (40, 80), 'thick': (2.6, 5.0), 'jitter': 3.0, 'seed': 9, 'rim': 0.0, 'cols': mid, 'split': 0.15},
        {'el': 33.0, 'az': (-60, 50), 'n': 7, 'len': (40, 90), 'thick': (4.0, 8.0), 'jitter': 4.0, 'seed': 14, 'rim': 0.0, 'cols': hi, 'split': 0.2},
        {'el': 45.0, 'az': (-60, 50), 'n': 6, 'len': (50, 90), 'thick': (5.0, 9.0), 'jitter': 4.0, 'seed': 19, 'rim': 0.0, 'cols': hi, 'split': 0.3},
    ]
    out = AT.sky(shot, '%s_k%d' % (name, DV), (cam[0], cam[1], 0.0), radius=5200.0, bands=bands, post=_mountains, w=w, h=int(w * 0.6), az=SKY_AZ, el=(-8.0, 46.0),
                  sun=(0.0, 80.0), glow=None, seed=6,
                  grad=[(-8, c('dravonBlack', 'dravonAnthracite', 0.5)), (0.0, glow), (2.5, c('dravonGold', 'dravonAnthracite', 0.68)), (7.0, c('dravonAnthracite', 'sky800', 0.35)),
                        (15, c('dravonAnthracite', 'sky900', 0.55)), (28, c('sky900', 'dravonBlack', 0.45)), (52, c('ink900', 'dravonBlack', 0.4))],
                  clouds=[],
                  cloud_cols=(c('ink900', 'dravonBlack', 0.5), c('dravonBlack', 'sky800', 0.4), c('dravonAnthracite', 'dravonGold', 0.2), c('dravonGold', 'dravonAnthracite', 0.45)))
    # turn: das Bild um die Hochachse drehen (Azimut 0 des Bildes zeigt dann nach turn): fuer Blicke nach Sueden
    # turn: rotate the picture about the vertical axis (the picture's azimuth 0 then points to turn): for views south
    out[0].rotation_euler = (0, 0, -math.radians(turn))
    return out


# ---------- Licht / light ----------
def lights(shot, az, el=24.0):
    """
    Nachtlicht: drei Baender (Schatten kaltes Anthrazitblau, Mitte gebrochenes Grau, Licht blasses Gold); das Hauptlicht
    kommt von den Scheinwerfern im Ruecken (az = Azimut der Lichtquelle, Grad von +y nach +x).
    Night light: three bands (shadow cold anthracite blue, mid a broken grey, light pale gold); the key comes from the
    searchlights behind (az = azimuth of the light source, degrees from +y towards +x).
    """
    def lin(*p):
        k = p[-1] if len(p) in (2, 4) else 1.0
        col = A.hexc(p[0]) if len(p) < 3 else c(p[0], p[1], p[2])
        return A.lin(np.clip(col * k, 0, 1))
    shot.toon.set_light(lin('dravonAnthracite', 'sky700', 0.35, 1.75), lin('rock400', 'dravonGold', 0.2, 0.98), lin('paper50', 'dravonGold', 0.3))
    rot, sdir = A.sun_rot(az, el)
    shot.sunlight(rot=tuple(rot))
    L.sky(shot, [(-1, 'dravonBlack'), (1, 'ink900')])
    return sdir


def finish(shot, sdir, haze=(110.0, 760.0, 0.8), rim_width=0.5, ink=0.6):
    """Nach dem Aufbau: Dunst, Randlicht der Scheinwerfer, Bodenlicht vom nassen Beton / after the build: haze, the searchlights' rim light, bounce from the wet concrete"""
    W.haze(shot, c(c('dravonAnthracite', 'sky800', 0.35), 'dravonGold', 0.2), start=haze[0], dist=haze[1], amount=haze[2], hfloor=0.75, hscale=60.0, ink=ink)
    # Randlicht in zwei Gaengen: das Heer bekommt einen schmalen Saum (kleine Gestalten wuerden sonst ganz hell), der
    # Kommandant und nahe Figuren den breiten / rim light in two passes: the army gets a narrow fringe (small figures
    # would turn all bright otherwise), the commander and near figures the broad one
    rc = c('paper50', 'dravonGold', 0.35)
    held = [m for m in bpy.data.materials if m.name.startswith('inked_') and 'army' not in m.name and not m.get('fv_rim')]
    for m in held:
        m['fv_rim'] = 1
    A.rim_units(shot, sdir, rc, width=0.2, amount=0.7)
    for m in held:
        del m['fv_rim']
    A.rim_units(shot, sdir, rc, width=rim_width)
    K.bounce_units(shot, c('dravonGold', 'dravonAnthracite', 0.4), 0.24)


# ---------- der Ort / the place ----------
class Dravon:
    """
    Die Festung, fuer eine Kamera gebaut: cam = Standpunkt (Linienbreiten, Karten, Entfernungsklassen des Heers).
    plan = Bloecke des Heers (siehe PLAN), army=False laesst das Heer weg (schnelle Probe). update(t) bewegt Scheinwerfer,
    Regen, Heer, Fahnen.
    The fortress, built for one camera: cam = position (line widths, cards, the army's distance classes). plan = the
    army's blocks (see PLAN), army=False leaves the army out (quick test). update(t) moves searchlights, rain, army, flags.
    """

    def __init__(self, shot, cam, plan=None, army=True, near=None, ink=1.3, rain=True, beams=None, vehicles=True, seed=7):
        self.s, self.cam = shot, tuple(cam)
        # Schalter fuer Zeitmessungen / switches for timing tests
        rain = rain and os.environ.get('FV_DV_RAIN', '1') == '1'
        if os.environ.get('FV_DV_BEAMS', '1') != '1':
            beams = []
        self.mats = facade_mats(shot)
        self.halo = W.sprite_mat('dv_halo', attr_col=True, add=True, shape='disc', switch=True, keep=0.8)
        self.pool = W.sprite_mat('dv_pool', attr_col=True, add=True, shape='disc', switch=True, keep=0.3)
        self.lights = W.MeshB()
        self.live = []
        self.spots = {}
        R = np.random.default_rng(seed)
        ground(shot, near)
        self._command_wall(R, ink)
        self._enclosure(R, ink)
        self._yard(R, ink, vehicles)
        self.ob_lights = self.lights.build(shot, 'dv_lights', [self.mats[0], self.halo, self.pool], weld=False, shadow=False)
        self.ranks = None
        if army:
            self.ranks = T.Ranks(shot, self.cam, seed=11, atlas='fig-dravon-army', banner='fig_dravon_banner', banner_h=4.6, tint=('dravonBlack', 0.42), faces=3)
            for blk in (plan if plan is not None else PLAN):
                self._block(blk)
            self.live.append(self.ranks)
        for b in (beams if beams is not None else BEAMS):
            self.live.append(Searchlight(shot, 'dv_beam%d' % len(self.live), (self.spots[b[0]] if isinstance(b[0], str) else b[0]), b[1], LAMP, **b[2]))
        if rain:
            self._rain(rain if isinstance(rain, float) else 1.0)

    # --- Kommandomauer mit Tribuene und Tuermen / command wall with tribune and towers ---
    def _command_wall(self, R, ink):
        mb = W.MeshB()
        x0, x1 = WALL_X
        col = CONC[0]
        y0, y1 = YARD[1], YARD[3]
        # Mauerkoerper: Hofseite mit Scharten in der unteren Reihe / wall body: yard side with embrasures in the lower row
        mb.box(x0, y0, 0, x1, y1, WALL_H, col, mat=MAT['slit'], bay=5.2, floor=4.5, uo=10, g0=0.0, g1=1.0, dens=0.22, top=_lt(col, 1.12), sides='ew')
        # Kante des Wehrgangs zum Hof: niedrige Schwelle / the walk's edge towards the yard: a low kerb
        mb.box(x0 - 0.35, y0, WALL_H - 0.5, x0 + 0.55, TRIB[1], WALL_H + 0.28, _lt(col, 1.05), bottom=True)
        mb.box(x0 - 0.35, TRIB[3], WALL_H - 0.5, x0 + 0.55, y1, WALL_H + 0.28, _lt(col, 1.05), bottom=True)
        merlons(mb, (x1 - 0.5, y0), (x1 - 0.5, y1), WALL_H, col)
        # Tribuene: Platte auf Konsolen, niedrige Bruestung mit Goldkante, Faust an der Stirn / tribune: a slab on corbels, a low parapet with a gold edge, the fist on its front
        tx0, ty0, tx1, ty1 = TRIB
        mb.box(tx0, ty0, WALL_H - 0.7, tx1, ty1, WALL_H, _lt(col, 1.06), top=_lt(col, 1.16), bottom=True)
        for yy in (ty0 + 0.6, 0.0, ty1 - 0.6):
            mb.face([(tx1, yy - 0.35, WALL_H - 0.7), (tx0 + 0.6, yy - 0.35, WALL_H - 0.7), (tx1, yy - 0.35, WALL_H - 4.6)], _lt(col, 0.9))
            mb.face([(tx0 + 0.6, yy + 0.35, WALL_H - 0.7), (tx1, yy + 0.35, WALL_H - 0.7), (tx1, yy + 0.35, WALL_H - 4.6)], _lt(col, 0.9))
            mb.face([(tx0 + 0.6, yy - 0.35, WALL_H - 0.7), (tx0 + 0.6, yy + 0.35, WALL_H - 0.7), (tx1, yy + 0.35, WALL_H - 4.6), (tx1, yy - 0.35, WALL_H - 4.6)], _lt(col, 0.8))
        # Bruestung nur an der Stirn; seitlich eine niedrige Schwelle (die Kamera sieht die Stiefel) / a parapet at the front only; a low kerb at the sides (the camera sees the boots)
        for (a0, b0, a1, b1, par) in ((tx0, ty0, tx0 + 0.4, ty1, 0.46), (tx0 + 0.4, ty0, tx1, ty0 + 0.3, 0.12), (tx0 + 0.4, ty1 - 0.3, tx1, ty1, 0.12)):
            mb.box(a0, b0, WALL_H, a1, b1, WALL_H + par, _lt(col, 0.98), top=_lt(col, 1.14))
            mb.box(a0 - 0.03, b0 - 0.03, WALL_H + par, a1 + 0.03, b1 + 0.03, WALL_H + par + 0.06, GOLD)
        mb.push(tx0 - 0.02, 0.0, WALL_H - 0.02, rot=-90.0)
        fist_faces(mb, 1.3, GOLD, DARK)
        mb.pop()
        # Kanzel: achteckiger Block mit Goldband, darauf steht der Kommandant frei gegen Hof und Himmel
        # pulpit: an octagonal block with a gold band, on it the commander stands free against yard and sky
        pr = 1.12
        mb.revolve(M[0], M[1], [(pr * 1.08, WALL_H), (pr * 1.08, WALL_H + 0.16), (pr, WALL_H + 0.16), (pr, WALL_H + PULPIT_H - 0.14)], _lt(col, 1.0), n=8, smooth=False, a0=22.5, a1=382.5, cap=False)
        mb.revolve(M[0], M[1], [(pr + 0.03, WALL_H + PULPIT_H - 0.14), (pr + 0.03, WALL_H + PULPIT_H - 0.05)], GOLD, n=8, smooth=False, a0=22.5, a1=382.5, cap=False)
        mb.revolve(M[0], M[1], [(pr, WALL_H + PULPIT_H - 0.05), (pr, WALL_H + PULPIT_H)], _lt(col, 1.16), n=8, smooth=False, a0=22.5, a1=382.5)
        # Tuerme auf der Mauer / towers on the wall
        for i, (ty, tw, th) in enumerate(TOWERS):
            p = tower(mb, self.lights, self.cam, (x0 + x1) / 2 + 1.5, ty, tw, tw, th, lit=0.16, seed=20 + i)
            self.spots['tower%d' % i] = p
            hanging_banner(mb, (x0 + x1) / 2 + 1.5 - tw / 2 - 0.05, ty, th - 2.0, rot=-90.0, w=5.4, h=min(17.0, th - WALL_H - 3.0))
        # Geschuetze auf dem Wehrgang, Rohre nach aussen / guns on the wall walk, barrels pointing out
        for gy in (22.0, 112.0, 150.0, 244.0, -20.0, -110.0, -160.0):
            gun(mb, x1 - 3.4, gy, WALL_H, rot=90.0)
        # Scheinwerfer auf dem Wehrgang: Dreibein und Trommel / searchlight on the walk: a tripod and a drum
        for name, (sx, sy) in (('walk0', (1.2, 30.0)), ('walk1', (1.2, -34.0))):
            mb.ink = 0.5
            for a in (0, 120, 240):
                mb.tube((sx + 0.6 * math.cos(math.radians(a)), sy + 0.6 * math.sin(math.radians(a)), WALL_H), (sx, sy, WALL_H + 1.5), 0.05, DARK, n=4)
            mb.ink = 1.0
            mb.cyl(sx, sy, WALL_H + 1.45, 0.55, 0.7, STEEL, n=10)
            self.spots[name] = Vector((sx - 0.3, sy, WALL_H + 1.8))
        self.ob_wall = mb.build(self.s, 'dv_wall', self.mats, ink=ink, cam=self.cam)

    # --- Aussenmauern, Tor, Eckbastionen / outer walls, gate, corner bastions ---
    def _enclosure(self, R, ink):
        mb = W.MeshB()
        x0, y0, x1, y1 = YARD
        col = CONC[1]
        # Nordmauer mit Haupttor / north wall with the main gate
        mb.box(x0 - 14, y1, 0, WALL_X[1], y1 + 14, NORTH_H, col, mat=MAT['conc'], bay=7.0, floor=4.5, uo=40, g0=1.0, g1=0.3, top=_lt(col, 1.1), sides='sn')
        mb.box(x0 - 14, y1 - 1.2, NORTH_H * 0.36, WALL_X[1], y1, NORTH_H * 0.36 + 1.4, _lt(col, 1.08), bottom=True)
        mb.box(x0, y1 - 0.4, NORTH_H * 0.36 + 1.4, WALL_X[1], y1, NORTH_H * 0.36 + 5.9, _lt(col, 0.92), mat=MAT['slit'], bay=4.6, floor=4.5, uo=3, dens=0.4, sides='s', cap=False)
        merlons(mb, (x0, y1 + 1.0), (WALL_X[1], y1 + 1.0), NORTH_H, col, w=3.0, gap=2.2, h=1.8)
        for lx in np.arange(x0 + 14.0, WALL_X[1], 26.0):
            self.lights.cbox(float(lx), y1 + 0.2, NORTH_H + 2.2, 0.7, 0.7, 0.7, LAMP, emit=1.0)
            self.lights.card((float(lx), y1 - 0.3, NORTH_H + 2.4), 7.0, 7.0, self.cam, LAMP, mat=1, alpha=0.5)
        for ly in np.arange(y0 + 12.0, y1, 26.0):
            self.lights.cbox(x0 - 0.2, float(ly), WEST_H + 2.2, 0.7, 0.7, 0.7, LAMP, emit=1.0)
            self.lights.card((x0 + 0.3, float(ly), WEST_H + 2.4), 7.0, 7.0, self.cam, LAMP, mat=1, alpha=0.5)
        # Westmauer / west wall
        mb.box(x0 - 14, y0, 0, x0, y1, WEST_H, col, mat=MAT['conc'], bay=7.0, floor=4.5, uo=60, g0=1.0, g1=0.3, top=_lt(col, 1.1), sides='ew')
        mb.box(x0 - 0.4, y0, WEST_H * 0.4, x0 + 0.02, y1, WEST_H * 0.4 + 4.5, _lt(col, 0.92), mat=MAT['slit'], bay=4.6, floor=4.5, uo=9, dens=0.35, sides='e', cap=False)
        merlons(mb, (x0 - 1.0, y0), (x0 - 1.0, y1), WEST_H, col, w=3.0, gap=2.2, h=1.8)
        # Suedmauer / south wall
        mb.box(x0 - 14, y0 - 14, 0, WALL_X[1], y0, WEST_H, col, mat=MAT['conc'], bay=7.0, floor=4.5, uo=80, g0=0.0, g1=1.0, top=_lt(col, 1.1), sides='sn')
        merlons(mb, (x0, y0 - 1.0), (WALL_X[1], y0 - 1.0), WEST_H, col, w=3.0, gap=2.2, h=1.8)
        mb.box(x0, y0 - 0.02, WEST_H * 0.4, WALL_X[1], y0 + 0.4, WEST_H * 0.4 + 4.5, _lt(col, 0.92), mat=MAT['slit'], bay=4.6, floor=4.5, uo=13, dens=0.35, sides='n', cap=False)
        for lx in np.arange(x0 + 14.0, WALL_X[1], 26.0):
            self.lights.cbox(float(lx), y0 - 0.2, WEST_H + 2.2, 0.7, 0.7, 0.7, LAMP, emit=1.0)
            self.lights.card((float(lx), y0 + 0.3, WEST_H + 2.4), 7.0, 7.0, self.cam, LAMP, mat=1, alpha=0.5)
        for i, tx in enumerate((-58.0, -150.0, -246.0)):
            p = tower(mb, self.lights, self.cam, tx, y0 - 5.0, 16.0, 18.0, WEST_H + (16.0 if i == 1 else 10.0), lit=0.35, seed=60 + i)
            self.spots['south%d' % i] = p
        # Nebentor in der Suedmauer unter dem mittleren Turm / a side gate in the south wall below the middle tower
        sgx, sgy = -150.0, y0 + 0.06
        mb.face([(sgx + 5.5, sgy + 3.3, 0), (sgx - 5.5, sgy + 3.3, 0), (sgx - 5.5, sgy + 3.3, 11.0), (sgx + 5.5, sgy + 3.3, 11.0)], STEEL, mat=MAT['steel'], uvs=[(0, 0), (2, 0), (2, 2), (0, 2)])
        mb.push(sgx, sgy + 3.34, 6.4, rot=180.0)
        fist_faces(mb, 5.0, GOLD, DARK)
        mb.pop()
        # Tuerme der Nord- und Westmauer / towers of the north and west walls
        k = 0
        for tx in (-36.0, -262.0):
            p = tower(mb, self.lights, self.cam, tx, y1 + 5.0, 16.0, 18.0, NORTH_H + 12.0, lit=0.35, seed=40 + k)
            self.spots['north%d' % k] = p
            k += 1
        for i, ty in enumerate((-120.0, 30.0, 180.0)):
            p = tower(mb, self.lights, self.cam, x0 - 5.0, ty, 18.0, 16.0, WEST_H + 11.0, lit=0.35, seed=50 + i)
            self.spots['west%d' % i] = p
        # Eckbastionen: breite Rundtuerme / corner bastions: broad round towers
        for bi, (bx, by) in enumerate(((x0 - 6.0, y1 + 6.0), (WALL_X[1] - 2.0, y1 + 6.0), (x0 - 6.0, y0 - 6.0))):
            h = NORTH_H + 8.0
            mb.revolve(bx, by, [(21.0, 0.0), (18.0, 7.0), (18.0, h), (19.6, h + 0.6), (19.6, h + 2.4), (18.6, h + 2.4)], _lt(col, 0.96), n=20, smooth=False)
            mb.revolve(bx, by, [(18.05, h * 0.55), (18.05, h * 0.55 + 1.0)], GOLD, n=20, smooth=False, cap=False)
            gun(mb, bx, by, h + 0.6, rot=45.0 + 90 * bi, size=1.5)
            self.spots['bastion%d' % bi] = Vector((bx, by, h + 5.0))
        # Torhaus: zwei Tuerme, dazwischen das Stahltor mit der Faust / gate house: two towers, between them the steel gate with the fist
        gx = GATE_X
        gh = NORTH_H + 15.0
        for sx in (-1, 1):
            p = tower(mb, self.lights, self.cam, gx + sx * 21.0, y1 + 3.0, 16.0, 20.0, gh, lit=0.45, seed=70 + sx)
            self.spots['gate%d' % (0 if sx < 0 else 1)] = p
        mb.box(gx - 13.0, y1 - 3.0, 0, gx + 13.0, y1 + 12.0, NORTH_H + 5.0, _lt(col, 0.94), mat=MAT['conc'], bay=6.5, floor=4.5, uo=17, top=_lt(col, 1.1))
        merlons(mb, (gx - 13.0, y1 - 2.4), (gx + 13.0, y1 - 2.4), NORTH_H + 5.0, col)
        dw, dh = 9.5, 19.0
        gy = y1 - 3.06
        mb.face([(gx - dw, gy, 0), (gx + dw, gy, 0), (gx + dw, gy, dh), (gx - dw, gy, dh)], STEEL, mat=MAT['steel'], uvs=[(0, 0), (4, 0), (4, 4), (0, 4)])
        mb.box(gx - dw - 1.2, gy - 0.5, 0, gx - dw, gy + 0.3, dh + 1.2, DARK)
        mb.box(gx + dw, gy - 0.5, 0, gx + dw + 1.2, gy + 0.3, dh + 1.2, DARK)
        mb.box(gx - dw - 1.2, gy - 0.5, dh, gx + dw + 1.2, gy + 0.3, dh + 1.4, DARK)
        mb.push(gx, gy - 0.02, dh * 0.56)
        fist_faces(mb, 9.0, GOLD, DARK, emit=0.0)
        mb.pop()
        # Warnstreifen am Torfuss / hazard stripes at the foot of the gate
        for i in range(12):
            xa = gx - dw + i * (2 * dw / 12)
            mb.face([(xa, gy - 0.03, 0), (xa + dw / 12, gy - 0.03, 0), (xa + dw / 6, gy - 0.03, 1.6), (xa + dw / 12, gy - 0.03, 1.6)], 'yellow500')
        for sx in (-1, 1):
            self.lights.cbox(gx + sx * (dw + 3.2), gy - 0.4, dh + 3.2, 1.6, 0.6, 1.0, LAMP, emit=1.0)
            self.lights.card((gx + sx * (dw + 3.2), gy - 0.8, dh + 3.2), 12.0, 12.0, self.cam, LAMP, mat=1, alpha=0.5)
        self.ob_far = mb.build(self.s, 'dv_enclosure', self.mats, ink=ink * 0.8, cam=self.cam)

    # --- Hof: Kasernen, Bunker, Masten, Fahrzeuge / yard: barracks, bunkers, masts, vehicles ---
    def _yard(self, R, ink, vehicles):
        mb = W.MeshB()
        x0, y0, x1, y1 = YARD
        for i, bx in enumerate((-78.0, -232.0, -300.0)):
            barracks(mb, R, bx, y1 - 22.0 - (6.0 if i == 2 else 0.0), 74.0 if i < 2 else 40.0, 14.0, 3 if i != 1 else 2)
        for i, by in enumerate((-190.0, -96.0, 96.0, 228.0)):
            barracks(mb, R, x0 + 24.0, by, 58.0, 14.0, 3 + (i % 2), rot=90.0)
        for (bx, by, rot) in ((-16.0, 300.0, 0.0), (-196.0, 304.0, 0.0), (-298.0, 300.0, 20.0), (-292.0, 162.0, 90.0), (-294.0, -44.0, 90.0), (-18.0, -214.0, 0.0), (-150.0, -224.0, 0.0)):
            bunker(mb, bx, by, rot)
        for fx, fy in FLOODS:
            floodlight(mb, self.lights, self.cam, fx, fy)
        # Fahnenmasten vor der Tribuene im Bogen: grosse Banner mit der Faust (Filmfigur, Tuch im Wind)
        # flag masts in an arc in front of the tribune: large banners with the fist (film figure, cloth in the wind)
        from . import leaders as LD
        self.flags = []
        for i, a in enumerate(FLAG_ARC):
            r = 56.0
            fx, fy = TRIB[0] - r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
            mb.cbox(fx, fy, 0, 1.3, 1.3, 0.8, CONC[2])
            self.flags.append(LD.flag(self.s, 'dravon', loc=(fx, fy, 0.6), rot=200.0 + 6 * i, height=15.0, wind=LD.F.Wind((-1, 0, 0.1), 0.22, 0.13, speed=1.2, phase=1.7 * i)))
        self.ob_yard = mb.build(self.s, 'dv_yard_parts', self.mats, ink=ink, cam=self.cam)
        if vehicles:
            RR = random.Random(5)
            rows = [('tank_dravon', -276.0, 60.0, 9, 0.66), ('tank_dravon', -262.0, 60.0, 9, 0.66), ('mineLayer_dravon', -246.0, 60.0, 7, 0.66), ('artillery_dravon', -276.0, -150.0, 8, 0.66),
                    ('tank_dravon', -262.0, -150.0, 8, 0.66)]
            for name, vx, vy, n, sc in rows:
                for i in range(n):
                    L.model(self.s, name, loc=(vx + RR.uniform(-0.2, 0.2), vy + i * 7.4, 0.0), rot=-90.0 + RR.uniform(-1.5, 1.5), scale=sc)

    def _block(self, blk):
        kind, x, y = blk[0], blk[1], blk[2]
        if kind == 'stand':
            _k, x, y, ranks, files, kit, heading = blk[:7]
            self.ranks.block('fig_dravon_%s_crowd' % kit, (x, y), heading, ranks, files, officer='fig_dravon_officer_crowd', banner=True)
        elif kind == 'march':
            _k, x, y, ranks, files, heading, lead = blk[:7]
            self.ranks.block('fig_dravon_rifle_crowd', (x, y), heading, ranks, files, gap=(1.5, 1.1), march=lead, officer='fig_dravon_officer_crowd', banner=True)

    def _rain(self, k=1.0):
        """
        Regen in drei Tiefen (Kaesten vor der Kamera in Blickrichtung): nah duenne lange Striche, fern breitere, damit
        jeder Strich im Bild etwa gleich breit ist (k = Faktor der Strichbreite fuer kurze Brennweiten).
        Rain at three depths (boxes in front of the camera along the view): thin long strokes near, wider ones far, so
        that every stroke is about equally wide in the picture (k = stroke width factor for short lenses).
        """
        s, cam = self.s, Vector(self.cam)
        col = c('paper50', 'dravonGold', 0.25)
        v = (1.6, -1.1, -9.5)
        f = self.s.cam.rotation_euler.to_matrix() @ Vector((0, 0, -1))
        f = Vector((f.x, f.y, 0)).normalized()
        r = Vector((f.y, -f.x, 0))

        def box(d0, d1, half, zlo, zhi):
            pts = [cam + f * d + r * q for d in (d0, d1) for q in (-half, half)]
            return ((min(p.x for p in pts), min(p.y for p in pts), cam.z + zlo), (max(p.x for p in pts), max(p.y for p in pts), cam.z + zhi))
        self.live.append(AT.Particles(s, 'dv_rain_near', 240, box(2.5, 15.0, 7.0, -6, 6), v, (0.0014 * k, 0.003 * k), col, mode='streak', seed=3, alpha=0.3, sway=0.0, length=0.24))
        self.live.append(AT.Particles(s, 'dv_rain_mid', 1100, box(15.0, 85.0, 34.0, -24, 24), v, (0.009 * k, 0.017 * k), col, mode='streak', seed=5, alpha=0.2, sway=0.0, length=0.55))
        self.live.append(AT.Particles(s, 'dv_rain_far', 1200, box(80.0, 320.0, 120.0, -44, 70), v, (0.04 * k, 0.065 * k), col, mode='streak', seed=8, alpha=0.13, sway=0.0, length=1.2))

    def update(self, t):
        W.clock(t)
        for x in self.live:
            x.update(t)
        for f in self.flags:
            f.update(t)


def block_facing(x, y):
    """Blickrichtung eines Blocks zur Tribuene (Azimut) / a block's facing towards the tribune (azimuth)"""
    return math.degrees(math.atan2(TRIB[0] - x, 0.0 - y))


def _stand(x, y, ranks, files, kit):
    return ('stand', x, y, ranks, files, kit, block_facing(x, y))


# Das Heer im Hof: Bloecke auf den Kreisboegen, zur Tribuene gewandt; zwei Kolonnen im Vorbeimarsch auf der Bahn entlang
# der Mauer / the army in the yard: blocks on the arcs facing the tribune; two columns marching past on the lane along the wall
def _arc(r, a, ranks=8, files=10, kit='guard'):
    x, y = TRIB[0] - r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
    return _stand(x, y, ranks, files, kit)


PLAN = [
    _arc(88.0, 62, kit='guard'), _arc(88.0, 36, kit='rifle'), _arc(88.0, 84, kit='rifle'),
    _arc(130.0, 74, kit='guard'), _arc(130.0, 56, kit='rifle'), _arc(130.0, 38, kit='guard'), _arc(130.0, 20, kit='rifle'),
    _arc(172.0, 82, kit='rifle'), _arc(172.0, 68, kit='guard'), _arc(172.0, 54, kit='rifle'), _arc(172.0, 40, kit='guard'), _arc(172.0, 26, kit='rifle'),
    _arc(214.0, 76, kit='guard'), _arc(214.0, 64, kit='rifle'), _arc(214.0, 52, kit='guard'), _arc(214.0, 40, kit='rifle'),
    ('march', -20.5, 250.0, 14, 6, 180.0, 0.0), ('march', -20.5, 210.0, 14, 6, 180.0, 0.0),
]

# Scheinwerfer: (Ort oder Name eines Turms, Ziel(t), Angaben) / searchlights: (place or tower name, aim(t), settings)
BEAMS = [
    ('north0', sweep((-60.0, 150.0), (40.0, 46.0), 17.0, 2.0), dict(alpha=0.16, spread=0.032)),
    ('gate1', sweep((-150.0, 150.0), (50.0, 60.0), 15.0, 4.0), dict(alpha=0.16, spread=0.045)),
    ('west1', sweep((-200.0, 60.0), (50.0, 50.0), 19.0, 1.0), dict(alpha=0.14, spread=0.045)),
    ('gate0', sweep((-260.0, 700.0), (300.0, 120.0), 23.0, 0.5, z=520.0), dict(alpha=0.1, spread=0.04, spot=False, fade=0.0, reach=0.8)),
    ('bastion0', sweep((-520.0, 520.0), (200.0, 200.0), 31.0, 1.5, z=480.0), dict(alpha=0.08, spread=0.04, spot=False, fade=0.0, reach=0.8)),
]
