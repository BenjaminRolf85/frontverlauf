"""
C02 (41-45 s): der Kartentisch aus A01 im Morgenlicht. Durch das Fenster fallen Lichtfelder mit dem Schatten des
Fensterkreuzes auf die Karte; die Kerze ist heruntergebrannt. Die Kreidegrenze zieht sich selbst von der Westkueste zur
Ostkueste quer ueber den Kontinent (die Grenze Verdans gegen die Wueste im Sueden), die Hand der Chronik setzt die
fuenf Figuren der Voelker (gedrechselte Fuesse mit kleinen Bannern) in ihre Reiche noerdlich der Linie. Kamera: von
schraeg oben, Fahrt entlang der Linie.
C02 (41-45 s): the map table from A01 in morning light. Patches of light with the shadow of the window cross fall
through the window onto the map; the candle has burned down. The chalk border draws itself from the west coast to the
east coast across the continent (Verdan's border against the desert in the south), the chronicle's hand sets the
five pieces of the peoples (turned feet with small banners) into their realms north of the line. Camera: from above
at a slant, a track along the line.

Die Kreide ist gezeichnet: Korn des Papiers, gebrochener Rand, Aussetzer, Staub neben dem Strich; sie erscheint ueber
ein zweites Bild (Weg entlang des Strichs je Bildpunkt), das gegen den Fortschritt verglichen wird.
The chalk is drawn: the paper's grain, a broken edge, skips, dust beside the stroke; it appears through a second
picture (distance along the stroke per pixel) compared against the progress.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

from ... import anime as A
from ... import atmo as AT
from ... import figure as F
from ... import lib as L
from ... import scenery as S
from ... import verdan as V
from ... import verdan_troops as VT
from ... import poses_leaders as PL
from ... import world as W
from . import a01

DUR = 4.0
# Kartenblatt wie in A01 / the map sheet as in A01
MAP = (-1.38, -0.74, 0.24, 0.5)
# Kreide: Fortschritt 0..1 zwischen diesen Zeiten / chalk: progress 0..1 between these times
DRAW = (0.2, 3.35)
# Hand: Anflug, Halten, Abflug in Sekunden / hand: approach, hold, departure in seconds
T_APP, T_HOLD, T_LEAVE = 0.24, 0.1, 0.2       # Stufe C2: kuerzer, damit fuenf Fenster vor DUR - 0,45 passen / stage C2: shorter so five windows fit before DUR - 0.45
# die fuenf Figuren von West nach Ost (wie die Fahnentraeger in C01) / the five pieces west to east (as the bearers in C01)
PIECES = ['dravon', 'velkar', 'korvat', 'alvenia', 'meridon']
PIECE_H = 0.13
# Fahnenstange am Rand des Sockels, der Soldat steht daneben / the pole at the plinth's edge, the soldier beside it
POLE = Vector((0.012, 0.006, 0.0))
LW = 0.0078


def chalk_path():
    """Mittellinie der Kreide (Welt, Meter): leicht zitternde Hand, von Kueste zu Kueste / chalk centre line (world, metres): a slightly trembling hand, coast to coast"""
    xs = np.linspace(-1.31, 0.17, 900)
    u = (xs - xs[0]) / (xs[-1] - xs[0])
    ys = -0.33 + 0.07 * np.sin(u * 5.4 + 0.4) + 0.035 * np.sin(u * 13.0 + 1.1) - 0.05 * u + 0.004 * np.sin(u * 61.0)
    return np.stack([xs, ys], 1)


def progress(t):
    """Anteil des gezogenen Strichs zur Zeit t (fast gleichmaessig, weich an den Enden) / share of the stroke drawn at time t (nearly even, soft at the ends)"""
    u = L.seg(t, *DRAW)
    return 0.35 * u + 0.65 * L.ease_io(u)


def tip_x(t, path):
    """x der Kreidespitze zur Zeit t / x of the chalk tip at time t"""
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    return float(np.interp(progress(t) * s[-1], s, path[:, 0]))


def line_y(x):
    p = chalk_path()
    return float(np.interp(x, p[:, 0], p[:, 1]))


def paint_map(res):
    """
    Die Karte: Pergament mit Faltlinien und Flecken; der Kontinent aus A01 (dieselbe Form), noerdlich der Linie die
    fuenf Reiche (zarte Toenung je Volk, gestrichelte Grenzen, Gebirge, Waelder, Fluesse, Staedte mit Siegeln,
    Ortsnamen als Schriftstriche), suedlich die Wueste mit Duenenboegen; das Meer mit Kuestenlinien, Windrose, Schiff.
    The map: parchment with fold lines and stains; the continent from A01 (the same shape), north of the line the five
    realms (light tint per people, dashed borders, mountains, woods, rivers, towns with seals, place names as strokes of
    writing), in the south the desert with dune arcs; the sea with coast lines, a compass rose, a ship.
    """
    c = A.cmix
    mx0, my0, mx1, my1 = MAP
    cv = S.Canvas(MAP, res, c('plansParchment', 'paper200', 0.4))
    cv.wash(c('plansParchment', 'timber', 0.3), 0.45, 0.16, 9, thr=0.58)
    cv.wash(c('paper100', 'plansParchment', 0.2), 0.5, 0.05, 12, thr=0.6)
    # wie A01: Fenster 4 cm innerhalb des Blatts / as A01: window 4 cm inside the sheet
    i0, i1, j0, j1 = cv._win(mx0 + 0.04, my0 + 0.04, mx1 - 0.04, my1 - 0.04)
    hh, ww = j1 - j0, i1 - i0
    # A01 malte das Blatt mit 1204,7 Bildpunkten je Meter: dasselbe Rauschgitter (Zelle ww/5) gibt dieselbe Form
    # A01 painted the sheet at 1204.7 pixels per metre: the same noise grid (cell ww/5) gives the same shape
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    u, v = xx / ww * 2 - 1, yy / hh * 2 - 1
    f = A.fbm(hh, ww, ww / 5.0, 31, 4) + 0.42 - 0.62 * (u * u * 0.9 + v * v * 1.25)
    land = np.clip((f - 0.5) * 60 + 0.5, 0, 1)
    coast = np.clip(1.6 - np.abs(f - 0.5) * 170 * (ww / 1855.0), 0, 1)
    sub = cv.img[j0:j1, i0:i1]
    wx = mx0 + 0.04 + (xx + 0.5) / cv.sx
    wy = my1 - 0.04 - (yy + 0.5) / cv.sy
    # Grenze zwischen Reichen und Wueste: eigene unruhige Linie suedlich der Kreide, weich (die Kreide zieht die Grenze
    # neu; vorher steht dort keine Linie) / border between realms and desert: an own restless line south of the chalk,
    # soft (the chalk draws the border anew; no line stands there before)
    ly = np.interp(wx, chalk_path()[:, 0], chalk_path()[:, 1]) - 0.06 + (A.fbm(hh, ww, ww / 9.0, 52, 3) - 0.5) * 0.12
    north = np.clip((wy - ly) / 0.05 + 0.5, 0, 1).astype(np.float32)
    sub += (np.asarray(c('paper100', 'plansParchment', 0.3)) - sub) * (land * 0.8)[..., None]
    # Reiche: naechste Hauptstadt (Voronoi), Grenzen leicht gewellt / realms: nearest capital (Voronoi), borders slightly waved
    caps = capitals()
    wob = (A.fbm(hh, ww, ww / 18.0, 44, 3) - 0.5) * 0.06
    dist = np.stack([np.hypot(wx - cx + wob, wy - cy - wob) for (cx, cy) in caps], 0)
    near = np.argmin(dist, 0)
    srt = np.sort(dist, 0)
    border = (srt[1] - srt[0]) < 0.0022
    tints = {'dravon': c('dravonGold', 'plansParchment', 0.55), 'velkar': c('velkarGreen', 'plansParchment', 0.6), 'korvat': c('korvatRed', 'plansParchment', 0.62),
             'alvenia': c('alveniaBlue', 'plansParchment', 0.6), 'meridon': c('meridonTeal', 'plansParchment', 0.6)}
    for k, pn in enumerate(PIECES):
        m = land * north * (near == k) * 0.42
        sub += (tints[pn] - sub) * m[..., None]
    ink = c('ink700', 'timber', 0.35)
    dash = (np.sin((wx + wy) * 900.0) > -0.2)
    sub += (np.asarray(ink) - sub) * (border * dash * land * north * 0.8)[..., None]
    # Wueste im Sueden: Sandton / the desert in the south: a sand tone
    sub += (np.asarray(c('desert300', 'plansParchment', 0.5)) - sub) * (land * (1 - north) * 0.5)[..., None]
    sub += (np.asarray(c('ink700', 'timber', 0.4)) - sub) * (coast * 0.92)[..., None]
    # Kuestenlinien im Meer (Wasserlinien parallel zur Kueste) / coast lines in the sea (water lines parallel to the coast)
    for lev, a_ in ((0.47, 0.55), (0.445, 0.4), (0.415, 0.28), (0.38, 0.18)):
        sea = np.clip(1.5 - np.abs(f - lev) * 380 * (ww / 1855.0), 0, 1) * (1 - land)
        sub += (np.asarray(c('ink700', 'teal500', 0.3)) - sub) * (sea * a_)[..., None]
    sub += (np.asarray(c('teal500', 'plansParchment', 0.75)) - sub) * ((1 - land) * 0.35)[..., None]
    R = np.random.default_rng(17)

    def on_land(x, y):
        ii, jj = int((x - mx0 - 0.04) * cv.sx), int((my1 - 0.04 - y) * cv.sy)
        return 0 <= jj < hh and 0 <= ii < ww and f[jj, ii] > 0.53, (f[jj, ii] if 0 <= jj < hh and 0 <= ii < ww else 0.0)
    lw = 0.0016
    # Gebirge: Ketten aus Zacken mit Schattenseite / mountains: chains of peaks with a shade side
    for (ax, ay, bx, by) in ((-1.05, 0.25, -0.75, 0.05), (-0.55, 0.3, -0.25, 0.22), (-0.15, 0.18, 0.05, -0.05), (-0.95, -0.05, -0.7, -0.15)):
        for t in np.linspace(0, 1, 11):
            x, y = ax + (bx - ax) * t + R.uniform(-0.012, 0.012), ay + (by - ay) * t + R.uniform(-0.012, 0.012)
            ok, _ = on_land(x, y)
            if not ok:
                continue
            s_ = R.uniform(0.016, 0.026)
            cv.poly([(x - s_, y), (x - s_ * 0.2, y + s_ * 1.2), (x + s_ * 0.15, y + s_ * 1.05)], 0.0008, ink, 0.0)
            cv.rect(x - s_ * 0.05, y, x + s_ * 0.05, y + 0.0001, ink, 0.0)
            # Schattenseite als Flaeche, Umriss als Strich / shade side as a fill, outline as a stroke
            n_ = 8
            for k in range(n_):
                q = k / n_
                cv.line((x - s_ * 0.2 + (s_ * 1.0) * q * 0.9, y + s_ * 1.2 * (1 - q)), (x + s_ * 0.9 * (0.2 + q * 0.75), y), 0.0012, c('timber', 'plansParchment', 0.35), 0.55)
            cv.line((x - s_, y), (x - s_ * 0.2, y + s_ * 1.2), lw, ink, 0.9)
            cv.line((x - s_ * 0.2, y + s_ * 1.2), (x + s_, y), lw, ink, 0.9)
    # Waelder: Gruppen kleiner Kronen / woods: groups of small crowns
    for _ in range(26):
        x, y = float(R.uniform(mx0 + 0.15, mx1 - 0.15)), float(R.uniform(my0 + 0.12, my1 - 0.12))
        ok, _ = on_land(x, y)
        if not ok or y < line_y(x) + 0.03:
            continue
        for k in range(int(R.integers(5, 11))):
            tx_, ty_ = x + R.uniform(-0.03, 0.03), y + R.uniform(-0.018, 0.018)
            cv.disc((tx_, ty_), 0.0055, c('forest500', 'plansParchment', 0.45), 0.8)
            cv.disc((tx_, ty_), 0.0055, ink, 0.85, ring=0.0009)
            cv.line((tx_, ty_ - 0.0055), (tx_, ty_ - 0.009), 0.0009, ink, 0.85)
    # Fluesse: von den Bergen zur Kueste / rivers: from the mountains to the coast
    for (sx_, sy_, dx_, dy_) in ((-0.9, 0.12, -0.6, 0.4), (-0.4, 0.22, -0.45, 0.48), (-0.05, 0.05, 0.2, 0.25), (-0.8, -0.1, -1.25, 0.05)):
        pts = []
        for t in np.linspace(0, 1, 40):
            pts.append((sx_ + (dx_ - sx_) * t + 0.025 * math.sin(t * 9 + sx_ * 10), sy_ + (dy_ - sy_) * t + 0.02 * math.cos(t * 7 + sy_ * 10)))
        pts = [p for p in pts if on_land(*p)[0]]
        if len(pts) > 2:
            cv.poly(pts, 0.0024, c('teal500', 'ink700', 0.35), 0.85)
    # Duenenboegen in der Wueste / dune arcs in the desert
    for _ in range(70):
        x, y = float(R.uniform(mx0 + 0.1, mx1 - 0.1)), float(R.uniform(my0 + 0.08, -0.32))
        ok, _ = on_land(x, y)
        if not ok or y > line_y(x) - 0.025:
            continue
        w_ = R.uniform(0.012, 0.024)
        pts = [(x + w_ * math.cos(a_), y + w_ * 0.45 * math.sin(a_)) for a_ in np.linspace(0.3, math.pi - 0.3, 8)]
        cv.poly(pts, 0.0012, c('timber', 'desert300', 0.3), 0.75)
    # Staedte: Kreise, Hauptstaedte mit rotem Siegel; Ortsnamen als Schriftstriche / towns: circles, capitals with a red seal; names as strokes of writing
    for k, (cx, cy) in enumerate(caps):
        cv.disc((cx, cy), 0.014, c('stampRed', 'red700', 0.3), 0.92)
        cv.disc((cx, cy), 0.014, ink, 0.9, ring=0.0014)
        cv.disc((cx, cy), 0.008, c('paper100', 'stampRed', 0.3), 0.9, ring=0.0012)
        label(cv, R, cx + 0.022, cy + 0.006, 0.06, ink)
    for _ in range(40):
        x, y = float(R.uniform(mx0 + 0.1, mx1 - 0.1)), float(R.uniform(my0 + 0.1, my1 - 0.1))
        ok, _ = on_land(x, y)
        if not ok or y < line_y(x) + 0.02 or min(math.hypot(x - a_, y - b_) for a_, b_ in caps) < 0.05:
            continue
        cv.disc((x, y), 0.0042, ink, 0.9, ring=0.0012)
        label(cv, R, x + 0.009, y + 0.004, R.uniform(0.022, 0.036), ink)
    # Windrose und Schiff im Meer / compass rose and a ship in the sea
    rx, ry = mx1 - 0.16, my0 + 0.17
    for k in range(16):
        a_ = k * math.pi / 8
        rr = 0.085 if k % 4 == 0 else (0.05 if k % 2 == 0 else 0.03)
        cv.line((rx, ry), (rx + rr * math.cos(a_), ry + rr * math.sin(a_)), 0.0035 if k % 4 == 0 else 0.002, ink, 0.9)
    cv.disc((rx, ry), 0.06, ink, 0.8, ring=0.002)
    cv.disc((rx, ry), 0.012, c('stampRed', 'ink700', 0.3), 0.9)
    sx, sy = mx0 + 0.18, 0.33
    cv.poly([(sx - 0.03, sy), (sx + 0.03, sy), (sx + 0.022, sy - 0.012), (sx - 0.022, sy - 0.012), (sx - 0.03, sy)], 0.0016, ink, 0.9)
    cv.line((sx, sy), (sx, sy + 0.04), 0.0014, ink, 0.9)
    cv.poly([(sx + 0.002, sy + 0.038), (sx + 0.024, sy + 0.02), (sx + 0.002, sy + 0.008)], 0.0012, ink, 0.9)
    # Rahmen, Massstab, Kartusche / border, scale bar, cartouche
    for (a_, b_) in (((mx0 + 0.03, my0 + 0.03), (mx1 - 0.03, my0 + 0.03)), ((mx1 - 0.03, my0 + 0.03), (mx1 - 0.03, my1 - 0.03)), ((mx1 - 0.03, my1 - 0.03), (mx0 + 0.03, my1 - 0.03)),
                     ((mx0 + 0.03, my1 - 0.03), (mx0 + 0.03, my0 + 0.03))):
        cv.line(a_, b_, 0.004, ink, 0.85)
    for (a_, b_) in (((mx0 + 0.022, my0 + 0.022), (mx1 - 0.022, my0 + 0.022)), ((mx1 - 0.022, my0 + 0.022), (mx1 - 0.022, my1 - 0.022)), ((mx1 - 0.022, my1 - 0.022), (mx0 + 0.022, my1 - 0.022)),
                     ((mx0 + 0.022, my1 - 0.022), (mx0 + 0.022, my0 + 0.022))):
        cv.line(a_, b_, 0.0015, ink, 0.8)
    for k in range(6):
        cv.rect(mx0 + 0.1 + k * 0.04, my0 + 0.07, mx0 + 0.14 + k * 0.04, my0 + 0.08, ink, 0.9 if k % 2 == 0 else 0.25)
    cv.rect(mx0 + 0.08, my1 - 0.14, mx0 + 0.36, my1 - 0.06, c('paper100', 'plansParchment', 0.3), 0.9)
    cv.line((mx0 + 0.08, my1 - 0.14), (mx0 + 0.36, my1 - 0.14), 0.002, ink, 0.9)
    cv.line((mx0 + 0.08, my1 - 0.06), (mx0 + 0.36, my1 - 0.06), 0.002, ink, 0.9)
    label(cv, R, mx0 + 0.11, my1 - 0.09, 0.22, ink, size=0.011)
    # Faltlinien und Flecken / fold lines and stains
    for x_ in (mx0 + (mx1 - mx0) / 3, mx0 + (mx1 - mx0) * 2 / 3):
        cv.line((x_, my0), (x_, my1), 0.004, c('timber', 'plansParchment', 0.5), 0.25, soft=0.004)
        cv.line((x_ + 0.002, my0), (x_ + 0.002, my1), 0.0015, c('paper50', 'plansParchment', 0.4), 0.5)
    cv.line((mx0, (my0 + my1) / 2), (mx1, (my0 + my1) / 2), 0.004, c('timber', 'plansParchment', 0.5), 0.22, soft=0.004)
    cv.flecks(14, (0.01, 0.03), c('timber', 'plansParchment', 0.55), 4, alpha=0.25)
    # Rand dunkler / darker edge
    yy2, xx2 = np.mgrid[0:cv.h, 0:cv.w].astype(np.float32)
    e = np.minimum(np.minimum(xx2, cv.w - 1 - xx2) / cv.sx, np.minimum(yy2, cv.h - 1 - yy2) / cv.sy)
    k_ = np.clip(1 - e / 0.03, 0, 1) ** 2 * 0.45
    cv.img += (np.asarray(c('timber', 'plansParchment', 0.4)) - cv.img) * k_[..., None]
    return np.clip(cv.img, 0, 1)


def label(cv, R, x, y, length, ink, size=0.0045):
    """Ortsname als Schriftstriche (keine Buchstaben) / a place name as strokes of writing (no letters)"""
    x0 = x
    while x < x0 + length:
        w = float(R.uniform(size * 0.6, size * 1.6))
        cv.rect(x, y, min(x + w, x0 + length), y + size * 0.55, ink, 0.8)
        x += w + size * 0.45


def capitals():
    """Hauptstaedte der fuenf Reiche (dort stehen die Figuren) / capitals of the five realms (the pieces stand there)"""
    return [(-1.04, -0.1), (-0.78, -0.02), (-0.5, -0.12), (-0.22, -0.04), (0.03, -0.14)]


def paint_chalk(res):
    """
    Kreidestrich und Weg: RGBA-Bild des Strichs (Korn, gebrochener Rand, Aussetzer, Staub) und ein zweites Bild mit dem
    Anteil des Wegs je Bildpunkt (fuer das Aufziehen). / chalk stroke and path: an RGBA picture of the stroke (grain,
    broken edge, skips, dust) and a second picture with the share of the path per pixel (for drawing it on).
    """
    p = chalk_path()
    area = (MAP[0], -0.62, MAP[2], -0.02)
    w = res
    h = int(res * (area[3] - area[1]) / (area[2] - area[0]))
    sx = w / (area[2] - area[0])
    cover = np.zeros((h, w), np.float32)
    param = np.full((h, w), 2.0, np.float32)
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    s /= s[-1]
    R = np.random.default_rng(3)
    rpx = LW * sx
    # Druck der Hand: breiter, schmaler, kurze Aussetzer / the hand's pressure: wider, narrower, short skips
    press = 0.8 + 0.25 * np.sin(s * 23.0) + 0.12 * np.sin(s * 71.0 + 1.0)
    for i in range(0, len(p), 1):
        cx, cy = (p[i, 0] - area[0]) * sx, (area[3] - p[i, 1]) * sx
        r = rpx * press[i]
        x0, x1, y0, y1 = int(cx - r - 3), int(cx + r + 4), int(cy - r - 3), int(cy + r + 4)
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d = np.hypot(xx - cx, yy - cy) / r
        m = np.clip(1.2 - d, 0, 1)
        cover[y0:y1, x0:x1] = np.maximum(cover[y0:y1, x0:x1], m)
        sub = param[y0:y1, x0:x1]
        np.minimum(sub, np.where(d < 1.6, s[i], 2.0), out=sub)
    # Papierkorn: die Kreide sitzt nur auf den Hoehen / paper grain: the chalk sits on the high points only
    grain = A.fbm(h, w, 2.2, 5, 2) * 0.6 + A.fbm(h, w, 9.0, 6, 2) * 0.4
    streak = A.fbm(h, w, 40.0, 8, 2)
    a = np.clip((cover - 0.35 - (grain - 0.5) * 1.1 - (streak - 0.5) * 0.5) * 3.2, 0, 1)
    a = np.where(a > 0.5, np.clip(a * 1.4, 0, 1), a * 0.7)
    # Staub neben dem Strich / dust beside the stroke
    halo = np.clip(1.0 - np.abs(cover - 0.15) * 0, 0, 1) * (cover > 0.0)
    dust = (A.fbm(h, w, 1.3, 9, 1) > 0.78) & (param < 1.5) & (cover < 0.2)
    a = np.maximum(a, dust * 0.55)
    a = np.maximum(a, (param < 1.5) * (cover < 0.3) * 0.07 * halo)
    col = np.empty((h, w, 4), np.float32)
    # Stufe C2: etwas heller (der gebrochene Strich las grau) / stage C2: slightly brighter (the broken stroke read grey)
    ch = A.cmix('chalk', 'white', 0.8)
    col[..., :3] = np.minimum(ch[None, None, :] * (0.97 + 0.08 * grain[..., None]), 1.0)
    col[..., 3] = a
    pimg = np.zeros((h, w, 4), np.float32)
    pimg[..., 0] = np.clip(param, 0, 1.0)
    pimg[..., 3] = 1.0
    return col, pimg, area


def chalk_mat(shot, col_img, par_img):
    """Kreide: Farbe im Licht der Szene (Lichtbaender), Deckung = Bild-Alpha x (Weg < Fortschritt) / chalk: colour in the scene's light, alpha = picture alpha x (path < progress)"""
    m = bpy.data.materials.new('c02_chalk')
    nt, n, Lk = L._nodes(m)
    tc = n.new('ShaderNodeTexCoord')
    t1 = n.new('ShaderNodeTexImage')
    t1.image = col_img
    t1.interpolation = 'Linear'
    t2 = n.new('ShaderNodeTexImage')
    t2.image = par_img
    t2.interpolation = 'Closest'
    for t in (t1, t2):
        Lk.new(tc.outputs['UV'], t.inputs['Vector'])
        t.extension = 'CLIP'
    sep = n.new('ShaderNodeSeparateColor')
    Lk.new(t2.outputs['Color'], sep.inputs[0])
    prog = n.new('ShaderNodeValue')
    prog.name = 'progress'
    lt = n.new('ShaderNodeMath')
    lt.operation = 'LESS_THAN'
    Lk.new(sep.outputs[0], lt.inputs[0])
    Lk.new(prog.outputs[0], lt.inputs[1])
    mul = n.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    Lk.new(t1.outputs['Alpha'], mul.inputs[0])
    Lk.new(lt.outputs[0], mul.inputs[1])
    tg = n.new('ShaderNodeGroup')
    tg.node_tree = shot.toon.g
    Lk.new(t1.outputs['Color'], tg.inputs['Base'])
    # Kreide bleibt hell: zur Haelfte ungeschattete Farbe / chalk stays bright: half of it unshaded colour
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.inputs[0].default_value = 0.55
    Lk.new(tg.outputs[0], mx.inputs[6])
    Lk.new(t1.outputs['Color'], mx.inputs[7])
    W._finish(m, mx.outputs[2], alpha=mul.outputs[0])
    return m


def build():
    s = L.Shot(DUR)
    c = A.cmix
    s.cam.data.lens = 40
    s.cam.data.clip_start, s.cam.data.clip_end = 0.03, 60.0
    path = chalk_path()
    # Licht: Morgensonne flach durchs Fenster von links oben / light: the morning sun low through the window from the upper left
    rot, d = A.sun_rot(-118.0, 34.0)
    s.sunlight(rot=tuple(rot))
    s.sun.data.shadow_maximum_resolution = 0.002
    # feine, leicht weiche Schatten: die langen Schatten der Figuren und des Fensterkreuzes zeigen sonst Treppen
    # fine, slightly soft shadows: the long shadows of the pieces and the window cross show stair steps otherwise
    s.sc.eevee.shadow_resolution_scale = 1.0
    s.sun.data.shadow_filter_radius = 1.5
    s.toon.set_light(A.lin(c(c('sunDawn', 'timber', 0.55), 'flowerViolet', 0.35)), A.lin(c('sunDawn', 'timber', 0.38)), A.lin(c('paper50', 'sunDawn', 0.35)))
    s.toon.t1.default_value, s.toon.t2.default_value = 0.12, 0.4
    s.sc.world = bpy.data.worlds.new('dark')
    s.sc.world.use_nodes = True
    s.sc.world.node_tree.nodes['Background'].inputs[0].default_value = L.rgb('ink900')
    tex, area = a01.paint_table()
    S.ground(s, lambda x, y: 0.0, (3.4, 2.4), (1, 1), tex, area, name='c02_table', loc=(0.0, 0.0, 0.0), unit=True)
    mtex = A.painted('c02_map_v2', paint_map, 4096)
    S.ground(s, lambda x, y: 0.0012, (MAP[2] - MAP[0], MAP[3] - MAP[1]), (1, 1), mtex, MAP, name='c02_map', loc=((MAP[0] + MAP[2]) / 2, (MAP[1] + MAP[3]) / 2))
    col, par, carea = chalk_cached(6144)
    ci = W.image('c02_chalk_col', col)
    pi = W.image('c02_chalk_par', par, srgb=False)
    cm = chalk_mat(s, ci, pi)
    me = bpy.data.meshes.new('chalk')
    me.from_pydata([(carea[0], carea[1], 0.0022), (carea[2], carea[1], 0.0022), (carea[2], carea[3], 0.0022), (carea[0], carea[3], 0.0022)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='UVMap')
    for i, t in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = t
    me.materials.append(cm)
    chalk = bpy.data.objects.new('chalk', me)
    s.sc.collection.objects.link(chalk)
    chalk.visible_shadow = False
    prog = cm.node_tree.nodes['progress'].outputs[0]

    # ----- Fensterkreuz: wirft die Lichtfelder (unsichtbar fuer die Kamera) / window cross: throws the light patches (invisible to the camera) -----
    sun_dir = Vector(d).normalized()
    wb = W.MeshB()
    # Wand mit zwei Fenstern, Kreuz und Sprossen, 1,6 m ueber dem Tisch zur Sonne hin / a wall with two windows, cross and bars, 1.6 m above the table towards the sun
    ctr = Vector((-0.55, -0.1, 0.0)) + sun_dir * (1.6 / max(0.2, sun_dir.z))
    wb.push(ctr.x, ctr.y, ctr.z, rot=math.degrees(math.atan2(sun_dir.y, sun_dir.x)) + 90)
    # Wand mit zwei hohen Fensteroeffnungen (x -1.1..-0.06 und 0.06..1.1, z -0.9..0.9); in jeder ein Kreuz aus Pfosten
    # und Kaempfer / a wall with two tall window openings, each with a cross of mullion and transom
    for (x0, x1) in ((-5.0, -1.5), (-0.035, 0.035), (1.5, 5.0)):
        wb.box(x0, -0.04, -5.0, x1, 0.04, 5.0, 'ink800')
    for (z0, z1) in ((-5.0, -1.3), (1.3, 5.0)):
        wb.box(-1.5, -0.04, z0, 1.5, 0.04, z1, 'ink800')
    for cx in (-0.76, 0.76):
        wb.box(cx - 0.014, -0.04, -1.3, cx + 0.014, 0.04, 1.3, 'ink800')
    for cz in (0.2,):
        wb.box(-1.5, -0.04, cz - 0.014, 1.5, 0.04, cz + 0.014, 'ink800')
    wb.pop()
    win = wb.build(s, 'c02_window', [W.flat_mat('c02_win', 'ink800', shadow=True)], weld=False)
    win.visible_camera = False

    # ----- Requisiten: heruntergebrannte Kerze, Buch zu, Tintenfass, Kreideschachtel / props -----
    mb = W.MeshB()
    kx, ky = a01.CANDLE
    brass = c('brass400', 'timber', 0.25)
    mb.revolve(kx, ky, [(0.075, 0.0), (0.08, 0.008), (0.03, 0.016), (0.026, 0.05), (0.034, 0.056)], brass, n=14)
    mb.cyl(kx, ky, 0.05, 0.02, 0.03, c('paper50', 'window300', 0.25), n=10)
    mb.revolve(kx, ky, [(0.03, 0.052), (0.036, 0.058), (0.028, 0.064)], c('paper50', 'window300', 0.3), n=10)
    bx, by = a01.BOOK
    leather, gold = c('plansCase', 'ink700', 0.3), c('goldDark', 'timber', 0.3)
    mb.box(bx - 0.17, by - 0.225, 0.0, bx + 0.17, by + 0.225, 0.06, leather)
    mb.box(bx - 0.165, by - 0.215, 0.012, bx + 0.165, by + 0.215, 0.05, c('paper200', 'timber', 0.25))
    mb.box(bx - 0.13, by - 0.1, 0.06, bx + 0.13, by + 0.1, 0.0615, gold)
    mb.push(0.78, 0.36, 0.0)
    mb.revolve(0, 0, [(0.036, 0.0), (0.042, 0.03), (0.03, 0.05), (0.02, 0.056), (0.022, 0.066)], c('ink800', 'sky800', 0.3), n=12)
    mb.pop()
    # Kreideschachtel und ein Kreidestueck / chalk box and a stick of chalk
    mb.push(0.33, -0.58, 0.0, rot=-12)
    mb.box(-0.07, -0.04, 0.0, 0.07, 0.04, 0.035, c('timber', 'paper200', 0.2))
    mb.box(-0.06, -0.03, 0.03, 0.06, 0.03, 0.036, c('paper50', 'chalk', 0.5))
    mb.pop()
    # Sockel der fuenf Figuren: gedrechseltes Holz mit Band in der Volksfarbe / bases of the five pieces: turned wood with a band in the people's colour
    bands = {'dravon': c('dravonGold', 'ink700', 0.2), 'velkar': 'velkarGreen', 'korvat': 'korvatRed', 'alvenia': 'alveniaBlue', 'meridon': 'meridonTeal'}
    base_mb = []
    minis = []
    for k, pn in enumerate(PIECES):
        b = W.MeshB()
        # Stufe C2: Spielfigur statt Knauf: runder Sockel mit Fase, Band in der Volksfarbe, Deckel heller; darauf ein
        # Soldat des Volkes in klein, daneben die Fahnenstange / stage C2: a game piece instead of a knob: a round plinth
        # with a chamfer, a band in the people's colour, a lighter lid; on it a small soldier of the people, beside him the pole
        b.revolve(0, 0, [(0.001, 0.0), (0.026, 0.0), (0.0275, 0.0015), (0.0275, 0.0075), (0.026, 0.0092), (0.001, 0.0092)], c('timber', 'paper200', 0.25), n=28)
        b.revolve(0, 0, [(0.0278, 0.0028), (0.0278, 0.0062)], bands[pn], n=28, cap=False)
        b.revolve(0, 0, [(0.001, 0.0093), (0.022, 0.0093), (0.022, 0.0096), (0.001, 0.0096)], c('paper100', 'timber', 0.3), n=28)
        base_mb.append(b.build(s, 'piece_base_%s' % pn, [W.arch_mat(s, unit=True, name='c02_pieces')], ink=1.1, cam=(0.0, -0.6, 0.8)))
        mini = VT.troop(s, pn, (0.0, 0.0, -5.0), 196.0 + k * 9.0, height=0.074, face=0, name='mini_%s' % pn, wind=F.Wind((-0.8, 0, -0.5), 0.0, 0.0))
        mini.set_pose(PL.TROOP_EASE)
        mini.update(0.0)
        minis.append(mini)
    mb.build(s, 'c02_props', [W.arch_mat(s, unit=True, name='c02_props')], ink=1.2, cam=(0.0, -0.6, 0.8))
    # kleine Banner auf den Sockeln (dasselbe Modell wie in C01, steif) / small banners on the bases (the same model as C01, stiff)
    flags = []
    for k, pn in enumerate(PIECES):
        wm = V.WindMix((-1, 0, 0.0), 2.25, phase=k * 1.3, strength=0.04, wave=0.05)
        fig = F.Figure(s, ['fig_verdan_banner_%s' % pn], height=PIECE_H, wind=wm, ground=(), crease_k=1.0, name='pin_%s' % pn)
        fig.no_rim('fig_verdan_banner_%s' % pn)
        flags.append((fig, wm))

    # Kreidestaub an der Spitze: feine helle Koernchen, die steigen und vergehen; Staub im Lichtstrahl ueber dem Tisch
    # chalk dust at the tip: fine bright grains that rise and fade; dust in the beam above the table
    tipdust = AT.Particles(s, 'tipdust', 40, ((-0.025, -0.02, 0.003), (0.025, 0.02, 0.04)), (0.004, 0.002, 0.012), (0.0012, 0.003), A.cmix('chalk', 'white', 0.5), mode='ember', seed=4,
                           sway=0.01)
    motes = AT.Particles(s, 'motes', 80, ((-1.3, -0.6, 0.05), (0.3, 0.3, 0.6)), (0.01, 0.004, 0.008), (0.001, 0.0025), A.cmix('paper50', 'sunDawn', 0.4), mode='ember', seed=6, sway=0.02)

    # ----- Hand der Chronik (ohne Feder) / the chronicle's hand (without the quill) -----
    from ... import poses_people as PP
    hand = F.Figure(s, ['fig_civil_hand'], loc=(0, 0, 0), rot=-8, height=1.74, ground=(), crease_k=1.5, name='hand')
    HOLD = {**PP.WRITE, 'handR': [-6, 0, -70], 'fingersR': {'thumb1': [-30, 62, 16], 'thumb2': [22], 'thumb3': [20], 'index1': [40, 4], 'index2': [44], 'index3': [20],
                                                            'middle1': [56, 0], 'middle2': [70], 'middle3': [40], 'ring1': [74, -2], 'ring2': [90], 'ring3': [56], 'pinky1': [80, -6], 'pinky2': [92], 'pinky3': [58]}}
    OPEN = {**HOLD, 'fingersR': 'open', 'handR': [-14, 0, -70]}
    hand.set_pose(HOLD)
    hand.update(0.0)
    caps = capitals()
    # Ablauf je Figur: (Ziel, Ankunft, Abflug) / sequence per piece: (target, arrival, departure)
    # jede Figur wird gesetzt, kurz nachdem die Kreide unter ihr vorbeigezogen ist / every piece is set shortly after the chalk has passed below it
    ts = np.linspace(DRAW[0], DRAW[1], 400)
    tipx = np.array([tip_x(t, path) for t in ts])
    seq = []
    # Stufe C2: die Fenster der Figuren ueberlappen nicht mehr (sonst sprang die Hand vom Abflug der einen zum Anflug der
    # naechsten, Bild 60-61): Ankunft mindestens GAP nach der vorigen / stage C2: the pieces' windows no longer overlap
    # (otherwise the hand jumped from one piece's departure to the next one's approach, frames 60-61): arrival at least
    # GAP after the previous one
    GAP = T_APP + T_HOLD + T_LEAVE + 0.02
    prev = -1.0
    for k, (cx, cy) in enumerate(caps):
        t_arr = float(np.clip(max(np.interp(cx + 0.02, tipx, ts), prev + GAP), 0.42 + k * 0.5, DUR - 0.45))
        prev = t_arr
        seq.append((Vector((cx + 0.012, cy - 0.006, 0.0012)), t_arr, t_arr + T_HOLD))
    win = [(round(ta - T_APP, 3), round(td + T_LEAVE, 3)) for _, ta, td in seq]
    print('C2 c02 hand windows', win, 'OVERLAP' if any(b[0] < a[1] for a, b in zip(win, win[1:])) else 'ok')

    def hand_state(t):
        """Ort des Griffs und offen / zu; die Hand kommt von oben (Norden) und geht wieder / the grip's place and open / closed; the hand comes from the top (north) and goes"""
        best = None
        for k, (tg, ta, td) in enumerate(seq):
            if t < ta - T_APP or t > td + T_LEAVE:
                continue
            best = (k, tg, ta, td)
        if best is None:
            return None
        k, tg, ta, td = best
        # Stufe C2: weiter Anflug und Abflug, damit die Hand ganz aus dem Bild ist, bevor sie ein- oder ausgeblendet wird
        # (sonst sprang sie am oberen Rand, Bild 79-80) / stage C2: longer approach and departure so the hand is fully out
        # of the picture before it is shown or hidden (otherwise it popped at the top edge, frames 79-80)
        lift = Vector((0.05, 0.3, 0.22))
        top = tg + POLE + Vector((0, 0, PIECE_H * 0.62))
        if t < ta:
            a = L.ease_out(L.clamp((t - (ta - T_APP)) / T_APP))
            return k, top + lift * (1 - a) + Vector((0, 0, 0.02 * math.sin(a * math.pi))), True, a
        if t < td:
            return k, top - Vector((0, 0, 0.004 * math.sin((t - ta) / (td - ta) * math.pi))), True, 1.0
        a = L.ease_in(L.clamp((t - td) / T_LEAVE))
        return k, top + lift * a, False, 1.0 - a

    def update(t):
        # Kamera folgt der Spitze der Kreide, von schraeg unten-sued / the camera follows the chalk tip, slanted from the south
        q = progress(t)
        prog.default_value = 0.002 + q * 1.0
        tx_ = tip_x(t, path)
        tipdust.ob.location = (tx_, float(np.interp(tx_, path[:, 0], path[:, 1])), 0.0)
        L.hide(tipdust.ob, not (DRAW[0] < t < DRAW[1] + 0.15))
        tipdust.update(t)
        motes.update(t)
        cx = min(-0.1, max(-0.96, tip_x(t, path) + 0.12))
        cy = float(np.interp(cx, path[:, 0], path[:, 1])) + 0.14
        aim = Vector((cx, cy, 0.0))
        s.look(aim + Vector((0.03, -0.56, 0.98)), aim)
        W.clock(t)
        st = hand_state(t)
        for k, (fig, wm) in enumerate(flags):
            tg, ta, td = seq[k]
            if st is not None and st[0] == k and st[2]:
                g = st[1]
                pos = Vector((g.x, g.y, g.z - PIECE_H * 0.62)) - POLE
            elif t >= ta:
                pos = tg
            else:
                pos = None
            L.hide(fig.root, pos is None)
            L.hide(base_mb[k], pos is None)
            L.hide(minis[k].root, pos is None)
            if pos is not None:
                fig.root.location = pos + POLE + Vector((0, 0, 0.0092))
                base_mb[k].location = pos
                minis[k].root.location = pos + Vector((-0.007, -0.004, 0.0094))
                minis[k].update(t)
                fig.root.rotation_euler = (0, 0, 0)
                wm.orient(V.frame_from_axis((0, 0, 1)))
                wm.k = 1.0
            fig.update(t)
        L.hide(hand.root, st is None)
        if st is not None:
            k, g, closed, a = st
            # Finger oeffnen sich in 0,14 s statt in einem Bild (kein Springen beim Loslassen)
            # the fingers open over 0.14 s instead of in one frame (no pop on release)
            opn = 0.0 if closed else L.ease_io(L.clamp((t - seq[k][2]) / 0.12))
            hand.set_pose(F.blend(hand.rig, HOLD, OPEN, opn))
            hand.update(t)
            off = hand.world('gripR') - hand.root.location
            hand.root.location = g - off
            hand.update(t)
    s.on(update)
    return s



def chalk_cached(res, version=3):
    """paint_chalk mit Ablage im Malcache (RGBA und Weg brauchen mehr als ein 8-Bit-PNG) / paint_chalk kept in the paint cache (RGBA and path need more than an 8-bit PNG)"""
    import os
    path = os.path.join(A.PAINT, 'c02_chalk_%d_v%d.npz' % (res, version))
    if os.path.exists(path):
        z = np.load(path)
        return z['col'].astype(np.float32), z['par'].astype(np.float32), tuple(z['area'])
    col, par, area = paint_chalk(res)
    os.makedirs(A.PAINT, exist_ok=True)
    np.savez_compressed(path, col=col.astype(np.float16), par=par.astype(np.float32), area=np.asarray(area))
    return col, par, area
