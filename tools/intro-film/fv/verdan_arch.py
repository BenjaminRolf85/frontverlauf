"""
Akt III (Stufe C2): gezeichnete Architektur der Lazarettkirche in C03 statt Kloetzen. Eigene Fassadenfelder im Format
von scenery.py (RGB = Faktor auf die Wandfarbe, Alpha = Scheibe): Spitzbogenfenster mit Masswerk und Bleiruten,
Schallarkaden mit Lamellen, Biberschwanz-Ziegel (zwei versetzte Reihen je Feld), Schiefer fuer den Turmhelm,
Krankensaalfenster mit Laeden und Gesims. Der Baumeister setzt Schiff mit Strebepfeilern, Turm mit Eckstreben,
Gurtgesimsen, Uhr und Helm, Chor, den Krankenfluegel mit Mittelrisalit, Kaminen, Gauben und dem Rotkreuzschild.
Act III (stage C2): drawn architecture of the hospital church in C03 instead of blocks. Own facade cells in the format
of scenery.py (RGB = factor on the wall colour, alpha = pane): lancet windows with tracery and leading, belfry
openings with louvres, plain tiles (two staggered courses per cell), slate for the spire, ward windows with shutters
and a sill course. The builder sets the nave with buttresses, the tower with clasping buttresses, string courses, a
clock and the spire, the apse, the hospital wing with a central pavilion, chimneys, dormers and the red cross sign.
"""
import math

import numpy as np

from . import anime as A
from . import scenery as S
from . import world as W

_GLASS = (0.30, 0.33, 0.40)


def _grid(S_):
    yy, xx = np.mgrid[0:S_, 0:S_].astype(np.float32)
    return (xx + 0.5) / S_, 1.0 - (yy + 0.5) / S_


def _pointed(X, Y, x0, x1, y0, y1, grow=0.0):
    """Spitzbogen: Rechteck bis y1, darueber zwei Kreisboegen (Radius = Breite) / pointed arch: rectangle up to y1, above two arcs (radius = width)"""
    w = x1 - x0 + 2 * grow
    r = w
    a, b = x0 - grow, x1 + grow
    rect = (X >= a) & (X < b) & (Y >= y0 - grow) & (Y < y1)
    top = (Y >= y1) & ((X - a) ** 2 + (Y - y1) ** 2 < r * r) & ((X - b) ** 2 + (Y - y1) ** 2 < r * r)
    return rect | top


def _cell(style):
    S_ = 512
    rgb = np.full((S_, S_, 3), 0.92, np.float32)
    al = np.zeros((S_, S_), np.float32)
    X, Y = _grid(S_)
    if style == 'lancet':
        # Quaderfugen der Wand, Sockel, Kaffgesims; Fenster mit tiefer Laibung, Mittelpfosten, Dreipass, Bleiruten
        # ashlar joints, plinth, sill course; window with a deep reveal, mullion, trefoil, leading
        rgb[(np.mod(Y * 14, 1.0) < 0.05)] = 0.84
        rgb[(np.mod(X * 4 + np.floor(Y * 14) * 0.5, 1.0) < 0.018)] = 0.86
        rgb[Y < 0.07] = 0.74
        rgb[(Y >= 0.07) & (Y < 0.09)] = 1.0
        rgb[(Y >= 0.2) & (Y < 0.225)] = 1.0
        rgb[(Y >= 0.185) & (Y < 0.2)] = 0.66
        k = _pointed(X, Y, 0.3, 0.7, 0.24, 0.66, grow=0.045)
        rgb[k] = 1.0
        k = _pointed(X, Y, 0.3, 0.7, 0.24, 0.66, grow=0.018)
        rgb[k] = 0.62
        pane = _pointed(X, Y, 0.3, 0.7, 0.24, 0.66)
        rgb[pane] = _GLASS
        al[pane] = 1.0
        # Bleiruten / leading
        lead = pane & ((np.mod((Y - 0.24) * 22, 1.0) < 0.09) | (np.abs(X - 0.4) < 0.006) | (np.abs(X - 0.6) < 0.006))
        rgb[lead] = (0.16, 0.17, 0.2)
        al[lead] = 0.0
        # Mittelpfosten und Masswerk (Dreipass im Bogenfeld) / mullion and tracery (trefoil in the arch head)
        mull = pane & (np.abs(X - 0.5) < 0.014) & (Y < 0.72)
        rgb[mull] = 0.9
        al[mull] = 0.0
        for cx, cy, rr in ((0.5, 0.79, 0.055), (0.44, 0.72, 0.045), (0.56, 0.72, 0.045)):
            ring = pane & (np.abs(np.hypot(X - cx, Y - cy) - rr) < 0.011)
            rgb[ring] = 0.9
            al[ring] = 0.0
        sub = pane & (Y > 0.6) & (Y < 0.7) & (np.abs(X - 0.5) > 0.014)
        for cx in (0.4, 0.6):
            arcm = sub & (np.abs(np.hypot((X - cx) * 1.0, (Y - 0.6) * 0.9) - 0.1) < 0.009)
            rgb[arcm] = 0.9
            al[arcm] = 0.0
    elif style == 'belfry':
        rgb[(np.mod(Y * 10, 1.0) < 0.05)] = 0.84
        k = _pointed(X, Y, 0.22, 0.78, 0.12, 0.6, grow=0.05)
        rgb[k] = 1.0
        k = _pointed(X, Y, 0.22, 0.78, 0.12, 0.6, grow=0.02)
        rgb[k] = 0.6
        op = _pointed(X, Y, 0.22, 0.78, 0.12, 0.6)
        rgb[op] = 0.18
        # Lamellen: schraege Bretter mit Lichtkante / louvres: slanted boards with a lit edge
        lv = op & (np.mod((Y - 0.12) * 16, 1.0) < 0.55)
        rgb[lv] = 0.52
        lv2 = op & (np.mod((Y - 0.12) * 16, 1.0) < 0.12)
        rgb[lv2] = 0.78
        mull = op & (np.abs(X - 0.5) < 0.02)
        rgb[mull] = 0.88
        rgb[(Y >= 0.05) & (Y < 0.08)] = 1.0
        rgb[(Y >= 0.03) & (Y < 0.05)] = 0.64
    elif style == 'tiles':
        # Biberschwanz: zwei Reihen je Feld, die obere um eine halbe Breite versetzt; runder Fuss, Schattenfuge, Lichtkante
        # plain tiles: two courses per cell, the upper offset by half a width; round foot, shadow joint, lit edge
        rgb[:] = 0.9
        for (y0, off) in ((0.0, 0.0), (0.5, 0.5)):
            u = np.mod(X - off, 1.0)
            foot = y0 + 0.07 * (1.0 - np.sin(np.pi * u) ** 0.6)
            band = (Y >= y0) & (Y < y0 + 0.5)
            rgb[band & (Y < foot + 0.035) & (Y >= foot)] = 0.6
            rgb[band & (Y >= foot + 0.035) & (Y < foot + 0.07)] = 1.04
            rgb[band & (Y >= y0 + 0.36)] = rgb[band & (Y >= y0 + 0.36)] * 0.93
            rgb[band & ((u < 0.025) | (u > 0.975)) & (Y > foot)] = 0.66
        al[:] = 0.0
    elif style == 'slate':
        rgb[:] = 0.88
        for (y0, off) in ((0.0, 0.0), (0.5, 0.5)):
            u = np.mod(X * 2 - off, 1.0)
            foot = y0 + 0.1 * np.abs(u - 0.5) * 2
            band = (Y >= y0) & (Y < y0 + 0.5)
            rgb[band & (Y >= foot) & (Y < foot + 0.04)] = 0.58
            rgb[band & (Y >= foot + 0.04) & (Y < foot + 0.07)] = 1.02
            rgb[band & ((u < 0.03) | (u > 0.97)) & (Y > foot)] = 0.7
    elif style == 'ward':
        # Krankensaal: hohes Fenster mit Segmentbogen, Laeden, Sohlbank, Putzfugen / ward: tall window with a segmental arch, shutters, sill, render joints
        rgb[(np.mod(Y * 8, 1.0) < 0.03) & (Y < 0.2)] = 0.82
        rgb[Y < 0.05] = 0.78
        fr = (X >= 0.28) & (X < 0.72) & (Y >= 0.2) & (Y < 0.8) | ((np.hypot((X - 0.5) / 0.6, Y - 0.62) < 0.32) & (Y >= 0.62) & (np.abs(X - 0.5) < 0.22))
        rgb[fr] = 1.0
        pane = (X >= 0.32) & (X < 0.68) & (Y >= 0.24) & (Y < 0.78) | ((np.hypot((X - 0.5) / 0.6, Y - 0.62) < 0.28) & (Y >= 0.62) & (np.abs(X - 0.5) < 0.18))
        rgb[pane] = _GLASS
        al[pane] = 1.0
        bars = pane & ((np.abs(X - 0.5) < 0.008) | (np.abs(Y - 0.42) < 0.008) | (np.abs(Y - 0.6) < 0.008))
        rgb[bars] = 0.95
        al[bars] = 0.0
        rgb[(X >= 0.25) & (X < 0.75) & (Y >= 0.17) & (Y < 0.2)] = 1.04
        rgb[(X >= 0.25) & (X < 0.75) & (Y >= 0.15) & (Y < 0.17)] = 0.62
        for x0, x1 in ((0.14, 0.27), (0.73, 0.86)):
            k = (X >= x0) & (X < x1) & (Y >= 0.23) & (Y < 0.79)
            rgb[k] = (0.5, 0.72, 0.68)
            for j in range(10):
                rgb[k & (Y >= 0.25 + j * 0.054) & (Y < 0.262 + j * 0.054)] = (0.36, 0.55, 0.52)
        rgb[(Y >= 0.93)] = 1.0
        rgb[(Y >= 0.9) & (Y < 0.93)] = 0.7
    return np.concatenate([rgb, al[..., None]], 2)


STYLES = ('lancet', 'belfry', 'tiles', 'slate', 'ward')


def mats(shot, glass):
    """Materialsatz: [0..] wie scenery.facade_mats, dahinter die eigenen Stile (Index in IDX) / material set: as scenery.facade_mats, then the own styles"""
    out = S.facade_mats(shot, glass=glass)
    for st in STYLES:
        out.append(W.arch_mat(shot, tex=W.image('verdan_' + st, _cell(st)), glass=glass))
    return out


def idx(style):
    return len(S.FACADES) + 1 + STYLES.index(style)


# ---------- Bauteile / parts ----------
def roof(mb, x0, y0, x1, y1, z, h, color, axis='x', over=0.4, tile=(0.9, 0.8), style='tiles', gable_col=None):
    """Satteldach mit Ziegel-UV (ein Feld = tile Meter breit, zwei Reihen hoch) / gable roof with tile UVs (one cell = tile metres wide, two courses high)"""
    m = idx(style)
    o = over
    if axis == 'x':
        ym = (y0 + y1) / 2
        L_ = x1 - x0 + 2 * o
        sl = math.hypot(ym - y0 + o, h)
        nu, nv = L_ / tile[0], sl / tile[1]
        mb.face([(x0 - o, y0 - o, z), (x1 + o, y0 - o, z), (x1 + o, ym, z + h), (x0 - o, ym, z + h)], color, m, [(0, 0), (nu, 0), (nu, nv), (0, nv)])
        mb.face([(x1 + o, y1 + o, z), (x0 - o, y1 + o, z), (x0 - o, ym, z + h), (x1 + o, ym, z + h)], color, m, [(0, 0), (nu, 0), (nu, nv), (0, nv)])
        if gable_col is not None:
            mb.face([(x0, y1, z), (x0, y0, z), (x0, ym, z + h)], gable_col)
            mb.face([(x1, y0, z), (x1, y1, z), (x1, ym, z + h)], gable_col)
        # First und Ortgang als Tuschekanten (schmale Leisten) / ridge and verges as ink edges (narrow battens)
        mb.box(x0 - o, ym - 0.12, z + h - 0.06, x1 + o, ym + 0.12, z + h + 0.12, color)
    else:
        xm = (x0 + x1) / 2
        L_ = y1 - y0 + 2 * o
        sl = math.hypot(xm - x0 + o, h)
        nu, nv = L_ / tile[0], sl / tile[1]
        mb.face([(x1 + o, y0 - o, z), (x1 + o, y1 + o, z), (xm, y1 + o, z + h), (xm, y0 - o, z + h)], color, m, [(0, 0), (nu, 0), (nu, nv), (0, nv)])
        mb.face([(x0 - o, y1 + o, z), (x0 - o, y0 - o, z), (xm, y0 - o, z + h), (xm, y1 + o, z + h)], color, m, [(0, 0), (nu, 0), (nu, nv), (0, nv)])
        if gable_col is not None:
            mb.face([(x0, y0, z), (x1, y0, z), (xm, y0, z + h)], gable_col)
            mb.face([(x1, y1, z), (x0, y1, z), (xm, y1, z + h)], gable_col)
        mb.box(xm - 0.12, y0 - o, z + h - 0.06, xm + 0.12, y1 + o, z + h + 0.12, color)


def spire(mb, cx, cy, z, r, h, color, n=8, tile=(0.6, 0.5)):
    """Achteckiger Helm mit Schiefer-UV / octagonal spire with slate UVs"""
    m = idx('slate')
    side = 2 * r * math.sin(math.pi / n)
    sl = math.hypot(h, r * math.cos(math.pi / n))
    nu, nv = side / tile[0], sl / tile[1]
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n + math.pi / n, 2 * math.pi * (i + 1) / n + math.pi / n
        p0 = (cx + math.cos(a0) * r, cy + math.sin(a0) * r, z)
        p1 = (cx + math.cos(a1) * r, cy + math.sin(a1) * r, z)
        mb.face([p0, p1, (cx, cy, z + h)], color, m, [(0, 0), (nu, 0), (nu * 0.5, nv)])


def buttress(mb, x, y0, y1, out, z, h, color, steps=2):
    """Strebepfeiler an der Wand bei x, nach aussen (out = +1/-1), abgetreppt mit Wasserschlaegen / buttress at the wall x, stepped with weatherings"""
    for k in range(steps):
        d = 1.3 * (1 - k * 0.42)
        zz0, zz1 = z + h * k / steps, z + h * (k + 1) / steps * (0.92 if k == steps - 1 else 1.0)
        xa, xb = (x, x + out * d) if out > 0 else (x + out * d, x)
        mb.box(xa, y0, zz0, xb, y1, zz1, color)
        # Wasserschlag: schraege Abdeckung / weathering: a slanted cap
        d2 = d * 0.58 if k < steps - 1 else 0.0
        xo, xi = x + out * d, x + out * d2
        mb.face([(xo, y0, zz1), (xo, y1, zz1), (xi, y1, zz1 + d * 0.55), (xi, y0, zz1 + d * 0.55)][::(1 if out > 0 else -1)], color)


def clock(mb, cx, cy, z, r, face, ink, rot_face=0.0):
    """Turmuhr auf der Wand y = cy (zeigt nach -y): Scheibe, Ring, Stundenstriche, Zeiger / tower clock on the wall y = cy (facing -y)"""
    def P(a, rr, dy=0.0):
        return (cx + math.cos(a) * rr, cy - dy, z + math.sin(a) * rr)
    pts = [P(2 * math.pi * i / 24, r * 1.12, 0.05) for i in range(24)]
    mb.face(pts, ink)
    pts = [P(2 * math.pi * i / 24, r, 0.08) for i in range(24)]
    mb.face(pts, face)
    for i in range(12):
        a = 2 * math.pi * i / 12
        w = 0.03 * r
        p0, p1 = P(a, r * 0.78, 0.1), P(a, r * 0.92, 0.1)
        nx, nz = -math.sin(a) * w, math.cos(a) * w
        mb.face([(p0[0] - nx, p0[1], p0[2] - nz), (p0[0] + nx, p0[1], p0[2] + nz), (p1[0] + nx, p1[1], p1[2] + nz), (p1[0] - nx, p1[1], p1[2] - nz)], ink)
    for a, ln, w in ((math.radians(90 - 10 * 30 - 6), 0.55, 0.06), (math.radians(90 - 2 * 6 * 6), 0.82, 0.04)):
        p1 = P(a, r * ln, 0.12)
        p0 = P(a + math.pi, r * 0.1, 0.12)
        nx, nz = -math.sin(a) * w * r, math.cos(a) * w * r
        mb.face([(p0[0] - nx, p0[1], p0[2] - nz), (p0[0] + nx, p0[1], p0[2] + nz), (p1[0], p1[1], p1[2])], ink)


def hospital_church(mb, c, wall, wing_wall, roof_col, slate_col, red, ink):
    """
    Die Lazarettkirche im Ort des MeshB (Schiff entlang y, Turm bei y = -22 vorn, Krankenfluegel nach +x).
    The hospital church in the MeshB's frame (nave along y, the tower at y = -22 in front, the hospital wing to +x).
    """
    trim = c('paper50', 'white', 0.4)
    lancet, belfry, ward = idx('lancet'), idx('belfry'), idx('ward')
    # Schiff: Wand mit Spitzbogenfenstern je Joch, Sockel, Traufgesims, Strebepfeiler / nave: lancets per bay, plinth, eaves cornice, buttresses
    mb.box(-7.0, -16.0, 0.0, 7.0, 16.0, 11.0, wall, mat=lancet, bay=4.0, floor=11.0)
    mb.box(-7.3, -16.3, 0.0, 7.3, 16.3, 0.9, c('verdanStone', 'paper200', 0.3))
    mb.box(-7.35, -16.35, 10.6, 7.35, 16.35, 11.15, trim)
    for k in range(9):
        y = -16.0 + k * 4.0
        for side in (-1, 1):
            buttress(mb, 7.0 * side, y - 0.45, y + 0.45, side, 0.0, 9.6, wall)
    roof(mb, -7.0, -16.0, 7.0, 16.0, 11.0, 7.0, roof_col, axis='y', over=0.55, gable_col=wall)
    # Chor: halbes Zehneck mit Fenstern, Kegeldach / apse: half decagon with windows, conical roof
    n = 5
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        p0 = (math.cos(a0) * 6.0, 16.0 + math.sin(a0) * 6.0)
        p1 = (math.cos(a1) * 6.0, 16.0 + math.sin(a1) * 6.0)
        mb.face([(p0[0], p0[1], 0.0), (p1[0], p1[1], 0.0), (p1[0], p1[1], 9.0), (p0[0], p0[1], 9.0)], wall, lancet, [(0, 0), (1, 0), (1, 1), (0, 1)])
        mb.face([(p0[0], p0[1], 9.0), (p1[0], p1[1], 9.0), (0.0, 16.0, 14.0)], roof_col, idx('tiles'), [(0, 0), (4, 0), (2, 6)])
    # Turm: Schaft mit Eckstreben und Gurtgesimsen, Fensterstufe, Glockenstube, Uhr, Helm, Kreuz
    # tower: shaft with clasping buttresses and string courses, window stage, belfry, clock, spire, cross
    tz = [0.0, 9.0, 17.0, 25.0]
    mb.box(-3.6, -22.0, 0.0, 3.6, -15.0, 9.0, wall, mat=lancet, bay=7.2, floor=9.0)
    mb.box(-3.4, -21.8, 9.0, 3.4, -15.2, 17.0, wall, mat=lancet, bay=3.4, floor=8.0)
    mb.box(-3.2, -21.6, 17.0, 3.2, -15.4, 25.0, wall, mat=belfry, bay=3.2, floor=8.0)
    for z0 in tz[1:]:
        mb.box(-3.75, -22.15, z0 - 0.35, 3.75, -14.85, z0 + 0.15, trim)
    for (sx, sy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        x = 3.6 * sx
        y = -22.0 if sy < 0 else -15.0
        mb.box(min(x, x + sx * 0.9), min(y, y + sy * 0.9), 0.0, max(x, x + sx * 0.9), max(y, y + sy * 0.9), 15.0, wall)
        mb.box(min(x, x + sx * 0.55), min(y, y + sy * 0.55), 15.0, max(x, x + sx * 0.55), max(y, y + sy * 0.55), 22.0, wall)
        # Fiale / pinnacle
        px, py = x + sx * 0.25, y + sy * 0.25
        mb.revolve(px, py, [(0.42, 25.0), (0.42, 26.4), (0.05, 28.6)], slate_col, n=4)
    mb.box(-3.9, -22.3, 25.0, 3.9, -14.7, 25.8, trim)
    clock(mb, 0.0, -22.25, 21.0, 1.25, c('paper50', 'white', 0.3), ink)
    spire(mb, 0.0, -18.5, 25.8, 3.3, 14.0, slate_col)
    mb.tube((0.0, -18.5, 39.6), (0.0, -18.5, 42.2), 0.09, ink, n=5)
    mb.tube((-0.7, -18.5, 41.4), (0.7, -18.5, 41.4), 0.08, ink, n=5)
    # Portal: Spitzbogen mit Stufen, Tuer / portal: pointed arch with steps, door
    mb.box(-1.8, -22.35, 0.0, 1.8, -22.0, 4.2, trim)
    mb.face([(-1.3, -22.4, 0.0), (1.3, -22.4, 0.0), (1.3, -22.4, 2.8), (0.0, -22.4, 4.0), (-1.3, -22.4, 2.8)], c('timber600', 'ink700', 0.4))
    mb.box(-2.2, -23.4, 0.0, 2.2, -22.0, 0.25, c('verdanStone', 'paper200', 0.3))
    # Krankenfluegel: Saalfenster, Gesimse, Mittelrisalit mit Giebel und Rotkreuzschild, Kamine, Gauben
    # hospital wing: ward windows, cornices, a central pavilion with gable and the red cross sign, chimneys, dormers
    mb.box(7.0, -8.0, 0.0, 38.0, 6.0, 9.0, wing_wall, mat=ward, bay=3.1, floor=4.5)
    mb.box(7.0, -8.3, 0.0, 38.3, 6.3, 0.8, c('verdanStone', 'paper200', 0.35))
    mb.box(7.0, -8.35, 4.35, 38.35, 6.35, 4.6, trim)
    mb.box(7.0, -8.45, 8.7, 38.45, 6.45, 9.2, trim)
    roof(mb, 7.0, -8.0, 38.0, 6.0, 9.0, 4.2, roof_col, axis='x', over=0.45, gable_col=wing_wall)
    mb.box(19.5, -9.6, 0.0, 26.5, -8.0, 10.5, wing_wall, mat=ward, bay=3.5, floor=5.25)
    mb.box(19.3, -9.9, 10.3, 26.7, -7.9, 10.8, trim)
    roof(mb, 19.5, -9.6, 26.5, -2.0, 10.5, 3.2, roof_col, axis='y', over=0.3, gable_col=wing_wall)
    # Rotkreuzschild im Giebel: weisse Scheibe mit rotem Kreuz und Ring / red cross sign in the gable: a white disc with a red cross and a ring
    gc = (23.0, -9.75, 11.9)

    def disc(r, dy, color):
        mb.face([(gc[0] + math.cos(2 * math.pi * i / 20) * r, gc[1] - dy, gc[2] + math.sin(2 * math.pi * i / 20) * r) for i in range(20)], color)
    disc(1.2, 0.02, red)
    disc(1.05, 0.04, c('paper50', 'white', 0.5))
    for (w, h) in ((0.3, 0.8), (0.8, 0.3)):
        mb.face([(gc[0] - w, gc[1] - 0.06, gc[2] - h), (gc[0] + w, gc[1] - 0.06, gc[2] - h), (gc[0] + w, gc[1] - 0.06, gc[2] + h), (gc[0] - w, gc[1] - 0.06, gc[2] + h)], red)
    # Eingang mit Vordach / entrance with a canopy
    mb.face([(21.6, -9.65, 0.0), (24.4, -9.65, 0.0), (24.4, -9.65, 3.0), (21.6, -9.65, 3.0)], c('timber600', 'ink700', 0.35))
    mb.box(21.0, -11.2, 3.0, 25.0, -9.6, 3.25, roof_col)
    for x in (21.2, 24.8):
        mb.tube((x, -11.0, 0.0), (x, -11.0, 3.0), 0.08, trim, n=6)
    for x in (11.0, 16.0, 30.0, 35.0):
        mb.box(x - 0.5, -1.4, 11.0, x + 0.5, -0.4, 14.4, c('verdanStoneDark', 'soil500', 0.3))
        mb.box(x - 0.65, -1.55, 14.2, x + 0.65, -0.25, 14.55, trim)
    for x in (9.6, 13.8, 31.8, 36.0):
        mb.box(x - 0.8, -5.5, 9.2, x + 0.8, -3.6, 11.0, wing_wall)
        mb.face([(x - 0.8, -5.5, 11.0), (x + 0.8, -5.5, 11.0), (x, -5.5, 11.9)], wing_wall)
        mb.face([(x - 0.45, -5.52, 9.5), (x + 0.45, -5.52, 9.5), (x + 0.45, -5.52, 10.7), (x - 0.45, -5.52, 10.7)], (0.30, 0.33, 0.40))
        mb.face([(x, -5.7, 12.1), (x, -3.6, 12.1), (x - 1.0, -3.6, 10.9), (x - 1.0, -5.7, 10.9)], roof_col)
        mb.face([(x + 1.0, -5.7, 10.9), (x + 1.0, -3.6, 10.9), (x, -3.6, 12.1), (x, -5.7, 12.1)], roof_col)
