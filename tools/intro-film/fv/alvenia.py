"""
Die Heimat Alvenias fuer den Anime-Schnitt (Einstellungen E4a, E4b, E4c): die Kathedralstadt auf dem Berg am Morgen, in
wahrem Massstab (1 Einheit = 1 Meter, Valen ist 1,80 m gross). Eine lange Pilgertreppe steigt von Sueden aus dem Tal
zum Platz der Wache; an ihrem Kopf steht die Kanzel der Hohepriesterin. Dahinter der Platz aus weissem Stein mit dem
blauen Laeufer und dem goldenen Sonnenkranz im Pflaster, die Bloecke der knienden Paladine zur Kanzel gewandt, eine
Allee von Bannern; drei Terrassen mit Freitreppen steigen zur Kathedrale: zwei Tuerme mit blauen Helmen, die
leuchtende Rose, Strebeboegen, die goldene Vierungskuppel, aus der die Lichtsaeule des Goettlichen Funkens steigt. Links
und rechts die Lazarettfluegel mit Arkaden und die Glockentuerme mit schwingenden Glocken, ringsum Schneegipfel, Nebel
in den Taelern, Lichtfinger aus den Wolken.
The Alvenia homeland for the anime cut (shots E4a, E4b, E4c): the cathedral city on the mountain in the morning, at
true scale (1 unit = 1 metre, Valen is 1.80 m tall). A long pilgrims' stair climbs from the valley in the south to the
square of the vigil; at its head stands the high priestess's pulpit. Behind it the square of white stone with the blue
runner and the golden sunburst in the paving, the blocks of kneeling paladins facing the pulpit, an avenue of banners;
three terraces with flights of steps rise to the cathedral: two towers with blue spires, the glowing rose, flying
buttresses, the golden crossing dome from which the Divine Spark's pillar of light rises. Left and right the hospital
wings with arcades and the bell towers with swinging bells, all around snow peaks, mist in the valleys, light shafts
from the clouds.

Schichten fuer die Tiefe / depth layers: Kanzel und Banner (scharf) - Valen - Platz mit den Bloecken - Terrassen,
Fluegel, Glockentuerme (leichter Dunst) - Kathedrale - gemalte Gipfel im Nebel - Himmel. Farben nur aus Tokens (Weiss,
Gold, Koenigsblau; kuehle blaue Schatten); alles deterministisch.
"""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Vector

from . import anime as A
from . import atmo as AT
from . import figure as F
from . import korvat as K
from . import leaders as LD
from . import lib as L
from . import poses as P
from . import poses_leaders as PL
from . import scenery as S
from . import troops as T
from . import world as W

# Version der gemalten Bilder dieser Welt (erhoehen, wenn sich ein Maler aendert) / version of this world's painted pictures
AV = 3
c = A.cmix
SKY_SCALE = float(os.environ.get('FV_SKY', '1.0'))

# ---------- Lageplan / site plan ----------
M = (0.0, 0.0)                      # Kanzel der Hohepriesterin / the high priestess's pulpit
PULPIT_H = 3.4
STAND_Z = PULPIT_H
HALF = 62.0                         # halbe Breite des Platzes / half width of the square
AISLE = 7.0                         # halbe Breite des Mittelgangs / half width of the central aisle
# Terrassen: (Hoehe, y vorn, y hinten); dazwischen Freitreppen / terraces: (height, front y, back y); flights of steps between
TERR = ((0.0, -6.0, 150.0), (2.4, 162.0, 230.0), (4.8, 242.0, 314.0))
PARVIS = (9.6, 338.0)               # Vorplatz der Kathedrale: Hoehe, y vorn / the cathedral's parvis: height, front y
CATH_Y = 432.0                      # Suedfront der Kathedrale / the cathedral's south front
DOME = (0.0, CATH_Y + 78.0)         # Vierung / crossing
WING_X = (HALF + 2.0, HALF + 26.0)  # Lazarettfluegel (x innen, x aussen) / hospital wings (inner x, outer x)
BELL = ((-HALF - 8.0, 236.0), (HALF + 8.0, 236.0))   # Glockentuerme / bell towers
STAIR_W = 17.0                      # halbe Breite der Pilgertreppe / half width of the pilgrims' stair
RISE, RUN = 0.16, 1.0               # Stufen der Pilgertreppe / steps of the pilgrims' stair
RUNNER_W = 2.6                      # halbe Breite des Laeufers auf der Treppe (wie auf dem Platz) / half width of the runner on the stair (as on the square)
# Laeufe der Pilgertreppe: (y oben, y unten, z oben, z unten), dazwischen Absaetze / flights of the pilgrims' stair with landings between
FLIGHTS = []
TOP_Y = -6.0                        # Kopf der Pilgertreppe (Suedrand des Platzes) / head of the pilgrims' stair (the square's south edge)
_y, _z = TOP_Y, 0.0
for _i in range(4):
    FLIGHTS.append((_y, _y - 36.0, _z, _z - 36.0 * RISE / RUN))
    _y, _z = _y - 48.0, _z - 36.0 * RISE / RUN
_PY = [-1e4] + [v for f in reversed(FLIGHTS) for v in (f[1], f[0])] + [150.0, 162.0, 230.0, 242.0, 314.0, 338.0, 1e4]
_PZ = [_z - 0.07 * (1e4 + _y)] + [v for f in reversed(FLIGHTS) for v in (f[3], f[2])] + [0.0, 2.4, 2.4, 4.8, 4.8, 9.6, 9.6]
# Bannerallee am Mittelgang (y) / banner avenue along the aisle
MASTS = ((AISLE, 14.0), (AISLE + 0.2, 147.0), (AISLE + 0.2, 227.0), (AISLE + 0.2, 311.0), (HALF - 3.0, 30.0), (HALF - 3.0, 70.0), (HALF - 3.0, 110.0))
SKY_AZ = (-38.0, 38.0)


def axis_z(y):
    """Hoehe auf der Achse: Pilgertreppe, Platz, Terrassen, Vorplatz / height on the axis: pilgrims' stair, square, terraces, parvis"""
    return np.interp(y, _PY, _PZ)


def height(x, y):
    """
    Gelaende: auf der Achse die gebaute Stadt (Treppe, Platz, Terrassen); neben der Treppe der Hang mit Almwiesen und
    Fels, jenseits der Fluegel faellt der Berg ab. / terrain: the built city on the axis (stair, square, terraces);
    beside the stair the slope with alpine meadows and rock, beyond the wings the mountain falls away.
    """
    z = axis_z(y)
    ax = np.abs(x)
    # Hang neben der Pilgertreppe / the slope beside the pilgrims' stair
    south = np.clip((TOP_Y - y) / 6.0, 0, 1)
    k = np.clip((ax - STAIR_W - 1.5) / 70.0, 0, 1)
    bumps = 2.2 * (K.wfbm(x, y, 34.0, 5, 3) - 0.5) + 0.8 * (K.wfbm(x, y, 9.0, 9, 2) - 0.5)
    z = z + south * (-(k ** 0.8) * 16.0 + bumps * np.clip((ax - STAIR_W - 1.5) / 6.0, 0, 1) - 0.25 * np.clip((ax - STAIR_W - 0.6) / 0.9, 0, 1))
    # jenseits der Fluegel: Bergflanke / beyond the wings: the mountain's flank
    f = np.clip((ax - WING_X[1] - 8.0) / 110.0, 0, 1)
    z = z - (1 - south) * (f ** 1.3) * 52.0 + (1 - south) * f * 6.0 * (K.wfbm(x, y, 40.0, 13, 3) - 0.5)
    return z


def hz(x, y):
    return float(height(np.float64(x), np.float64(y)))


def on_flight(x, y):
    """1 auf den Laeufen der Pilgertreppe (dort liegen die Stufen als Quader ueber dem Gelaende) / 1 on the flights of the pilgrims' stair (there the steps lie on the terrain as boxes)"""
    if y > TOP_Y or abs(x) > STAIR_W + 1.0:
        return 0.0
    for ya, yb, _za, _zb in FLIGHTS:
        if yb <= y <= ya:
            return 1.0
    return 0.0


def troop_z(x, y):
    """Standhoehe der Truppen: auf der Treppe die Mitte zwischen Stufenkante und Stufe / standing height of the troops: on the stair halfway between a step's nose and its tread"""
    return hz(x, y) - 0.5 * RISE * on_flight(x, y)


def ground_z(x, y, lift=0.0):
    """Hoehe des gemalten Bodens: im Treppenlauf abgesenkt (die Stufen decken ihn) / height of the painted ground: lowered inside the stair (the steps cover it)"""
    drop = 1.2 * min(1.0, max(0.0, (STAIR_W + 0.6 - abs(x)) / 1.0)) if y < TOP_Y + 0.5 else 0.0
    return hz(x, y) + lift - drop


# ---------- gemalter Boden / the painted ground ----------
def paint_ground(area, n):
    """
    Draufsicht fuer area = (x0, y0, x1, y1) in n x n Bildpunkten, an Weltkoordinaten gemalt (jede Schicht bekommt denselben
    Maler in ihrer Aufloesung): weisser Stein in drei Toenen mit Plattenfugen, der blaue Laeufer mit Goldborte und
    Sternen, der Sonnenkranz um die Kanzel, Kniefelder der Bloecke, Goldkanten der Terrassen, der Stern vor dem Portal;
    am Hang Almwiese, Fels und Schneeflecken.
    Top view for area at n x n pixels, painted at world coordinates (every layer gets the same painter at its own
    resolution): white stone in three tones with slab joints, the blue runner with a gold border and stars, the
    sunburst around the pulpit, the blocks' kneeling fields, gold edges of the terraces, the star before the portal; on
    the slope alpine meadow, rock and patches of snow.
    """
    return np.concatenate([_ground_rows(area, n, r, min(n, r + 384)) for r in range(0, n, 384)], 0)


def _star(u, v, r, thin=0.3):
    """Vierzackiger Stern Alvenias (Maske) um den Ursprung / Alvenia's four-point star (mask) about the origin"""
    au, av = np.abs(u) / r, np.abs(v) / r
    return (au + av * (1.0 / thin) < 1.0) | (av + au * (1.0 / thin) < 1.0)


def _ground_rows(area, n, r0, r1):
    x0, y0, x1, y1 = area
    px = (x1 - x0) / n
    X, Y = np.meshgrid(np.linspace(x0, x1, n, dtype=np.float64), np.linspace(y1, y0, n, dtype=np.float64)[r0:r1])
    AX = np.abs(X)

    def show(period):
        return float(np.clip((period / px - 1.5) / 2.5, 0, 1))

    def line(dist, width):
        return np.clip((width / 2 + px / 2 - np.abs(dist)) / px, 0, 1) * min(1.0, width / px + 0.25)

    def put(img, col, m):
        img += (np.asarray(col, np.float32)[None, None, :] - img) * m[..., None].astype(np.float32)

    stone = c('alveniaPlate', 'paper50', 0.42)
    stone_d = c(stone, 'alveniaBlue', 0.13)
    stone_l = c('white', 'paper50', 0.2)
    gold = c('alveniaGold', 'alveniaGoldLight', 0.35)
    royal = c('alveniaRoyal', 'alveniaBlue', 0.25)
    f1 = K.wfbm(X, Y, 38.0, 3, 3)
    img = np.where((f1 > 0.57)[..., None], stone_l, np.where((f1 < 0.42)[..., None], stone_d, stone)).astype(np.float32)
    # Platten: grosse Felder mit dunkleren Friesen, feine Fugen / slabs: large fields with darker friezes, fine joints
    a = show(8.0)
    if a > 0:
        fr = np.maximum(line(np.mod(X + 4.0, 8.0) - 4.0, 0.5), line(np.mod(Y + 4.0, 8.0) - 4.0, 0.5)) * a
        put(img, stone_d * 0.97, fr * 0.6)
    a = show(2.0)
    if a > 0:
        j = np.maximum(line(np.mod(X + 1.0, 2.0) - 1.0, 0.06), line(np.mod(Y + 1.0, 2.0) - 1.0, 0.06)) * a
        img *= (1 - 0.22 * j)[..., None].astype(np.float32)
    built = (Y > TOP_Y) & (AX < WING_X[1] + 6.0)
    # Sonnenkranz um die Kanzel: Ringe und Strahlen in Gold, blaues Feld / sunburst around the pulpit: rings and rays in gold, a blue field
    rr = np.hypot(X - M[0], Y - M[1])
    th = np.degrees(np.arctan2(X - M[0], Y - M[1]))
    sun = (rr < 34.0) & (Y > TOP_Y + 0.4)
    gold_p = c(gold, stone, 0.35)
    put(img, c(royal, stone, 0.6), ((rr < 9.0) & sun).astype(np.float32) * 0.9)
    ray = np.abs(np.mod(th + 7.5, 15.0) - 7.5)
    wedge = (np.radians(ray) * rr < 0.12 + 0.016 * rr) & (rr > 9.0) & (rr < 32.0)
    put(img, gold_p, (wedge & sun).astype(np.float32) * 0.9)
    for r, wd in ((9.0, 0.5), (20.0, 0.25), (32.4, 0.6)):
        put(img, gold_p, line(rr - r, wd) * sun)
    # Laeufer im Mittelgang: Koenigsblau, Goldborte, Sterne / the runner in the aisle: royal blue, a gold border, stars
    run = (AX < 2.6) & (Y > 9.5) & (Y < CATH_Y)
    put(img, royal, run.astype(np.float32))
    put(img, gold, (line(AX - 2.6, 0.28) + line(AX - 2.05, 0.1)) * (Y > 9.5) * (Y < CATH_Y))
    sy = np.mod(Y - 14.0, 8.0) - 4.0
    put(img, gold, (_star(X, sy, 1.25) & run).astype(np.float32))
    # Gangkanten und Mastfuesse / aisle edges and mast bases
    put(img, gold, line(AX - AISLE, 0.22) * (Y > 40.0) * (Y < 150.0) * 0.9)
    # Kniefelder der Bloecke auf dem Platz: blaugraue Felder mit Goldrand / the blocks' kneeling fields on the square: blue-grey fields with a gold rim
    for bx, by, bw, bd in FIELDS:
        dx, dy = np.abs(AX - bx) - bw / 2, np.abs(Y - by) - bd / 2
        inside = (dx < 0) & (dy < 0)
        put(img, c(stone, 'alveniaBlue', 0.24), inside.astype(np.float32) * 0.85)
        put(img, gold, line(np.maximum(dx, dy), 0.2) * (np.maximum(dx, dy) > -0.4) * 0.9)
    # Terrassenkanten: blaues Band, Goldlinie / terrace edges: a blue band, a gold line
    for _z, ya, yb in TERR[1:] + ((PARVIS[0], PARVIS[1], 1e4),):
        put(img, royal, line(Y - ya - 1.2, 1.0) * (AX < HALF) * 0.85)
        put(img, gold, line(Y - ya - 0.4, 0.3) * (AX < HALF))
    put(img, gold, line(Y - 148.6, 0.3) * (AX < HALF))
    # Stern vor dem Portal / the star before the portal
    pv = np.hypot(X, Y - (CATH_Y - 44.0))
    put(img, c(royal, stone, 0.3), ((pv < 26.0) & (AX > 2.6)).astype(np.float32) * 0.8)
    put(img, gold, line(pv - 26.0, 0.8) + line(pv - 20.0, 0.3))
    put(img, gold, (_star(X, Y - (CATH_Y - 44.0), 19.0, 0.22) & (AX > 2.6)).astype(np.float32) * 0.95)
    # Pilgertreppe: Absaetze mit Stern / the pilgrims' stair: landings with a star
    for fl in FLIGHTS:
        ly = fl[1] - 6.0
        put(img, gold, (_star(X, Y - ly, 4.2) & (AX < STAIR_W)).astype(np.float32) * 0.9)
        put(img, royal, line(np.hypot(X, Y - ly) - 5.2, 0.5) * (AX < STAIR_W) * 0.8)
    # Hang: Almwiese, Fels, Schnee / the slope: alpine meadow, rock, snow
    wild = ~built & ((AX > STAIR_W + 1.2) | (Y < FLIGHTS[-1][1] - 12.0)) | (AX > WING_X[1] + 6.0)
    if wild.any():
        g1 = K.wfbm(X, Y, 24.0, 21, 3)
        g2 = K.wfbm(X * 0.6 + Y * 0.3, Y, 5.0, 23, 2)
        grass_l, grass_m, grass_d = c('grass400', 'tundra300', 0.42), c('olive400', 'grass500', 0.42), c('forest700', 'olive600', 0.5)
        gc = np.where((g2 > 0.6)[..., None], grass_l, np.where((g2 > 0.42)[..., None], grass_m, c(grass_m, grass_d, 0.6))).astype(np.float32)
        rock_l, rock_d = c('rock400', 'tundra100', 0.45), c('rock600', 'alveniaBlue', 0.3)
        rk = K.wfbm(X, Y, 15.0, 27, 3) + 0.25 * (K.wfbm(X, Y, 3.0, 29, 2) - 0.5)
        rock = np.where((K.wfbm(X + Y * 0.4, Y, 4.0, 31, 2) > 0.5)[..., None], rock_l, rock_d).astype(np.float32)
        gc = np.where((rk > 0.6)[..., None], rock, gc)
        snow = (g1 + 0.3 * (K.wfbm(X, Y, 6.0, 33, 2) - 0.5)) > 0.66
        gc = np.where(snow[..., None], np.where((K.wfbm(X, Y, 9.0, 35, 2) > 0.5)[..., None], c('snow100', 'white', 0.5), c('tundra100', 'alveniaBlue', 0.16)), gc).astype(np.float32)
        img = np.where(wild[..., None], gc, img)
    return np.clip(img, 0, 1)


# Kniefelder: (|x| Mitte, y Mitte, Breite, Tiefe) der Bloecke auf dem Platz / kneeling fields of the blocks on the square
BLOCK_W, BLOCK_D = 12.4, 11.2
COLS = tuple(AISLE + 1.6 + BLOCK_W / 2 + i * (BLOCK_W + 2.4) for i in range(3))
ROWS = tuple(52.0 + i * (BLOCK_D + 3.0) for i in range(7))
FIELDS = tuple((bx, by + BLOCK_D / 2 - 0.9, BLOCK_W, BLOCK_D) for bx in COLS for by in ROWS)


def ground(shot, near=None, near_res=4096):
    """Boden in zwei Schichten mit demselben Maler: ganz (0,22 m je Bildpunkt) und nah (near = Bereich) / the ground in two layers with the same painter: whole and near"""
    out = []
    layers = [('all', (-450.0, -330.0, 450.0, 570.0), 4096, (225, 225), -0.2 if near else -0.03)]
    if near:
        layers.append(('near', near, near_res, (80, 80), 0.0))
    for name, area, res, sub, lift in layers:
        if abs((area[2] - area[0]) - (area[3] - area[1])) > 1e-6:
            raise ValueError('area must be square')
        tex = A.painted('av_ground_%s_%d_%d_%d_k%d' % (name, int(area[0]), int(area[1]), res, AV), paint_ground, area, res)
        ob = S.ground(shot, lambda x, y, lift=lift: ground_z(x, y, lift), (area[2] - area[0], area[3] - area[1]), sub, tex, area, name='av_ground_' + name,
                      loc=((area[0] + area[2]) / 2, (area[1] + area[3]) / 2), smooth=False)
        out.append(ob)
    return out


# ---------- Fassaden / facades ----------
def _cell(kind):
    """
    Fassadenfeld des weissen Steins (wie scenery._facade_cell: RGB = Faktor auf die Wandfarbe, Alpha = Scheibe): 'ashlar'
    Quader mit Fugen; 'lancet' dazu ein hohes Spitzbogenfenster mit Mittelpfosten und Masswerk; 'arcade' ein Rundbogen
    auf Saeulen mit tiefem blauem Schatten; 'slate' Schieferdeckung in Reihen.
    Facade cell of the white stone (as scenery._facade_cell: RGB = factor on the wall colour, alpha = pane): 'ashlar'
    blocks with joints; 'lancet' plus a tall pointed window with a mullion and tracery; 'arcade' a round arch on columns
    with a deep blue shade; 'slate' slate roofing in rows.
    """
    n = 512
    rgb = np.full((n, n, 3), 0.96, np.float32)
    al = np.zeros((n, n), np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    X, Y = (xx + 0.5) / n, 1.0 - (yy + 0.5) / n
    R = np.random.default_rng({'ashlar': 3, 'lancet': 5, 'arcade': 7, 'slate': 9}[kind])
    gold = np.array([1.0, 0.8, 0.36], np.float32)
    shade = np.array([0.74, 0.8, 0.95], np.float32)

    if kind == 'slate':
        rgb[:] = 1.0
        rows = 10
        for i in range(rows):
            y0 = i / rows
            off = 0.5 * (i % 2) / 8
            k = (Y >= y0) & (Y < y0 + 1.0 / rows)
            col_i = np.floor((X + off) * 8)
            tone = 0.9 + 0.16 * np.abs(np.modf(np.sin(col_i * 12.9898 + i * 78.233) * 43758.5453)[0])
            rgb[k] = tone[k][:, None]
            rgb[k & (np.abs(np.mod((X + off) * 8, 1.0)) < 0.06)] *= 0.8
            rgb[(Y >= y0) & (Y < y0 + 0.014)] *= 0.72
    else:
        # Quader: Lagerfugen und versetzte Stossfugen, leichte Tonwechsel / blocks: bed joints and offset head joints, slight tone changes
        rows = 6
        for i in range(rows):
            y0 = i / rows
            k = (Y >= y0) & (Y < y0 + 1.0 / rows)
            col_i = np.floor((X + 0.25 * (i % 2)) * 2)
            tone = 0.955 + 0.045 * np.abs(np.modf(np.sin(col_i * 12.9898 + i * 78.233) * 43758.5453)[0])
            rgb[k] = tone[k][:, None]
            rgb[k & (np.abs(np.mod((X + 0.25 * (i % 2)) * 2, 1.0)) < 0.014)] = shade * 0.98
            rgb[(Y >= y0) & (Y < y0 + 0.01)] = shade * 0.98
        if kind == 'lancet':
            cx, hw, z0, zs, zt = 0.5, 0.2, 0.1, 0.62, 0.92
            # Spitzbogen aus zwei Kreisboegen / a pointed arch from two circular arcs
            rad = (hw * hw + (zt - zs) ** 2) / (2 * hw)
            inside = ((np.abs(X - cx) < hw) & (Y >= z0) & (Y < zs)) | ((Y >= zs) & (np.hypot(X - (cx - hw + rad), Y - zs) < rad) & (np.hypot(X - (cx + hw - rad), Y - zs) < rad))
            frame = ((np.abs(X - cx) < hw + 0.035) & (Y >= z0 - 0.03) & (Y < zs)) | ((Y >= zs) & (np.hypot(X - (cx - hw + rad), Y - zs) < rad + 0.035) & (np.hypot(X - (cx + hw - rad), Y - zs) < rad + 0.035))
            rgb[frame] = 1.0
            rgb[frame & (X > cx + hw)] = shade
            rgb[(np.abs(X - cx) < hw + 0.06) & (Y >= z0 - 0.055) & (Y < z0 - 0.03)] = gold
            rgb[inside] = (0.34, 0.5, 0.86)
            al[inside] = 1.0
            # Mittelpfosten, Kaempfer, Masswerkkreis / mullion, transom, a tracery circle
            bar = inside & ((np.abs(X - cx) < 0.014) & (Y < zs + 0.04) | (np.abs(Y - 0.38) < 0.01) | (np.abs(np.hypot(X - cx, Y - (zs + 0.11)) - 0.075) < 0.012))
            rgb[bar] = 1.0
            al[bar] = 0.0
        elif kind == 'arcade':
            cx, hw, z0, zs = 0.5, 0.33, 0.0, 0.52
            inside = ((np.abs(X - cx) < hw) & (Y >= z0) & (Y < zs)) | ((Y >= zs) & (np.hypot(X - cx, Y - zs) < hw))
            ring = ((Y >= zs) & (np.hypot(X - cx, Y - zs) < hw + 0.045)) & ~inside
            rgb[ring] = 1.0
            rgb[inside] = (0.4, 0.5, 0.78)
            rgb[inside & (Y < 0.3) & (X > cx - hw + 0.1)] = (0.52, 0.62, 0.88)
            # Saeulen mit Kapitell / columns with a capital
            for sx in (cx - hw - 0.035, cx + hw + 0.035):
                k = (np.abs(X - sx) < 0.04) & (Y < zs)
                rgb[k] = 1.0
                rgb[k & (X > sx + 0.012)] = shade
                rgb[(np.abs(X - sx) < 0.06) & (np.abs(Y - zs) < 0.022)] = gold
            rgb[(Y > 0.93) & (Y < 0.965)] = gold
    out = np.concatenate([rgb, al[..., None]], 2)
    return out.reshape(n // 2, 2, n // 2, 2, 4).mean((1, 3))


MAT = {'flat': 0, 'ashlar': 1, 'lancet': 2, 'arcade': 3, 'slate': 4}
WIN = ('alveniaGlassBlue', 'alveniaGlassGold', 'alveniaTech', 'alveniaGoldLight', 'alveniaGlassBlue')


def facade_mats(shot):
    """Materialsatz der Kathedralstadt: [0] glatt, dann Quader, Spitzbogenfenster, Arkade, Schiefer / the cathedral city's material set"""
    mats = [W.arch_mat(shot, name='av_plain')]
    glass = c('alveniaRoyal', 'alveniaGlassBlue', 0.45)
    for kind in ('ashlar', 'lancet', 'arcade', 'slate'):
        mats.append(W.arch_mat(shot, tex=W.image('av_cell_%s_k%d' % (kind, AV), _cell(kind)), glass=glass, win_cols=WIN, name='av_' + kind, keep=0.5))
    return mats


STONE = [c('alveniaPlate', 'paper50', 0.3), c('white', 'paper50', 0.35), c('alveniaPlate', 'paper100', 0.3)]
STONE_D = c('alveniaPlate', 'alveniaBlue', 0.22)
GOLD = c('alveniaGold', 'alveniaGoldLight', 0.4)
GOLD_L = c('alveniaGoldLight', 'alveniaBeam', 0.3)
ROOF = c('alveniaRoyal', 'alveniaBlue', 0.35)
ROOF_D = c('alveniaRoyalDeep', 'alveniaRoyal', 0.4)
BEAM = c('alveniaBeam', 'white', 0.35)
DARK = c('alveniaRoyalDeep', 'ink800', 0.35)


def _lt(col, k):
    return np.clip(np.asarray(A.hexc(col) if isinstance(col, str) else col, np.float32) * k, 0, 1)


# ---------- Bauteile / parts ----------
def arch_pts(x0, x1, y, z0, zs, zt, n=7):
    """Spitzbogen in der xz-Ebene bei y (Blick nach -y) / a pointed arch in the xz plane at y (facing -y)"""
    xm = (x0 + x1) / 2
    pts = [(x0, y, z0), (x1, y, z0), (x1, y, zs)]
    for i in range(1, n):
        u = i / n
        pts.append((x1 + (xm - x1) * (1 - math.cos(u * math.pi / 2)) ** 0.9, y, zs + (zt - zs) * math.sin(u * math.pi / 2)))
    pts.append((xm, y, zt))
    for i in range(n - 1, 0, -1):
        u = i / n
        pts.append((x0 + (xm - x0) * (1 - math.cos(u * math.pi / 2)) ** 0.9, y, zs + (zt - zs) * math.sin(u * math.pi / 2)))
    pts.append((x0, y, zs))
    return pts


def portal(mb, cx, y, w, h, deep=3):
    """Gestuftes Spitzbogenportal: Gewaende in Weiss und Gold, dunkle Tuer mit goldenem Stern / a stepped pointed portal: jambs in white and gold, a dark door with a gold star"""
    cols = [STONE[1], GOLD, STONE[0], GOLD_L, DARK]
    for i in range(deep + 2):
        k = 1.0 - 0.11 * i
        col = cols[min(i, len(cols) - 1)] if i < deep + 1 else DARK
        mb.face(arch_pts(cx - w / 2 * k, cx + w / 2 * k, y - 0.06 * (i + 1), 0.0, h * 0.52 * k, h * k), col)
    kk = 1.0 - 0.11 * (deep + 1)
    mb.push(cx, y - 0.06 * (deep + 3), h * 0.4 * kk)
    star_faces(mb, w * 0.16, GOLD_L, emit=0.0)
    mb.pop()


def star_faces(mb, r, col, emit=0.0, thin=0.26, y=0.0):
    """Vierzackiger Stern als Flaechen in der xz-Ebene der aktuellen Matrix (Blick nach -y) / the four-point star as faces in the xz plane (facing -y)"""
    t = r * thin
    for a, b in (((0, r), (t, t)), ((t, t), (r, 0)), ((r, 0), (t, -t)), ((t, -t), (0, -r)), ((0, -r), (-t, -t)), ((-t, -t), (-r, 0)), ((-r, 0), (-t, t)), ((-t, t), (0, r))):
        mb.face([(0, y, 0), (b[0], y, b[1]), (a[0], y, a[1])], col, emit=emit)


def rose(mb, lights, cam, cx, y, cz, r, n=12):
    """
    Rosenfenster: Kranz aus leuchtenden Scheiben in Blau und Gold zwischen goldenem Masswerk, in der Mitte der Stern im
    Lichtkreis; davor ein weicher Lichthof. / rose window: a wreath of glowing panes in blue and gold between golden
    tracery, the star in a disc of light at the centre; a soft halo in front.
    """
    glass = [A.hexc('alveniaGlassBlue'), A.hexc('alveniaGlassGold'), c('alveniaTech', 'alveniaGlassBlue', 0.4), c('alveniaGlassBlue', 'alveniaRoyal', 0.4)]

    def pt(a, rr, dy=0.0):
        return (cx + math.sin(a) * rr, y + dy, cz + math.cos(a) * rr)

    seg = 4
    # Steinring und Goldring / stone ring and gold ring
    for i in range(n * seg):
        a0, a1 = 2 * math.pi * i / (n * seg), 2 * math.pi * (i + 1) / (n * seg)
        mb.face([pt(a0, r * 1.2), pt(a1, r * 1.2), pt(a1, r * 1.06), pt(a0, r * 1.06)][::-1], STONE[1])
        mb.face([pt(a0, r * 1.07, -0.1), pt(a1, r * 1.07, -0.1), pt(a1, r, -0.1), pt(a0, r, -0.1)][::-1], GOLD)
    for k in range(n):
        for j in range(seg):
            a0 = 2 * math.pi * (k + j / seg) / n
            a1 = 2 * math.pi * (k + (j + 1) / seg) / n
            # aeusserer Kranz, innerer Kranz / outer wreath, inner wreath
            mb.face([pt(a0, r * 0.99, -0.05), pt(a1, r * 0.99, -0.05), pt(a1, r * 0.62, -0.05), pt(a0, r * 0.62, -0.05)][::-1], glass[(1 if k % 2 else 0) if j in (1, 2) else (2 if k % 2 else 3)], emit=1.0)
            mb.face([pt(a0, r * 0.6, -0.05), pt(a1, r * 0.6, -0.05), pt(a1, r * 0.3, -0.05), pt(a0, r * 0.3, -0.05)][::-1], glass[1 if k % 2 else 0], emit=1.0)
        # Speichen und Ringe aus Gold / spokes and rings of gold
        a = 2 * math.pi * k / n
        da = 0.018
        mb.face([pt(a - da, r * 0.3, -0.12), pt(a + da, r * 0.3, -0.12), pt(a + da * 0.5, r, -0.12), pt(a - da * 0.5, r, -0.12)][::-1], GOLD_L)
    for i in range(n * seg):
        a0, a1 = 2 * math.pi * i / (n * seg), 2 * math.pi * (i + 1) / (n * seg)
        mb.face([pt(a0, r * 0.63, -0.12), pt(a1, r * 0.63, -0.12), pt(a1, r * 0.59, -0.12), pt(a0, r * 0.59, -0.12)][::-1], GOLD_L)
        mb.face([pt(a0, r * 0.3, -0.12), pt(a1, r * 0.3, -0.12), (cx, y - 0.12, cz)][::-1], BEAM, emit=1.0)
    mb.push(cx, y - 0.16, cz)
    star_faces(mb, r * 0.27, GOLD, emit=0.0)
    mb.pop()
    lights.card((cx, y - 1.5, cz), r * 4.2, r * 4.2, cam, BEAM, mat=1, alpha=0.5)


def spire(mb, cx, cy, z, r, h, n=8):
    """Turmhelm: achteckig, blauer Schiefer, Goldgrate, Kugel und Stern / spire: octagonal, blue slate, gold ridges, orb and star"""
    mb.revolve(cx, cy, [(r, z), (r * 0.5, z + h * 0.42), (0.0, z + h)], ROOF, n=n, smooth=False, a0=22.5, a1=382.5, colors=[ROOF, ROOF_D])
    mb.ink = 0.4
    for i in range(n):
        a = math.radians(22.5 + 360.0 * i / n)
        mb.tube((cx + math.cos(a) * r, cy + math.sin(a) * r, z), (cx + math.cos(a) * r * 0.5, cy + math.sin(a) * r * 0.5, z + h * 0.42), r * 0.035, GOLD, n=4)
        mb.tube((cx + math.cos(a) * r * 0.5, cy + math.sin(a) * r * 0.5, z + h * 0.42), (cx, cy, z + h), r * 0.03, GOLD, n=4, r2=r * 0.012)
    mb.ink = 1.0
    mb.revolve(cx, cy, [(r * 1.06, z - 0.5), (r * 1.06, z + 0.3), (r, z + 0.3)], GOLD, n=n, smooth=False, a0=22.5, a1=382.5, cap=False)
    mb.revolve(cx, cy, [(0.0, z + h - 0.2), (r * 0.12, z + h + r * 0.1), (0.0, z + h + r * 0.26)], GOLD_L, n=8, emit=0.6)
    mb.push(cx, cy, z + h + r * 0.62)
    star_faces(mb, r * 0.34, GOLD_L, emit=0.7)
    mb.pop()


def pinnacle(mb, cx, cy, z, w, h):
    """Fiale: schlanker Pfeiler mit Helm / pinnacle: a slender pier with a spirelet"""
    mb.cbox(cx, cy, z, w, w, h * 0.5, STONE[1], cap=False)
    mb.revolve(cx, cy, [(w * 0.75, z + h * 0.5), (w * 0.75, z + h * 0.54), (w * 0.55, z + h * 0.54), (0.0, z + h)], GOLD, n=4, smooth=False, a0=45.0, a1=405.0)


def star_faces_flat(mb, x, y, z, r, col, thin=0.3):
    """Liegender vierzackiger Stern (Laeufer der Treppe) / a lying four-pointed star (the stair's runner)"""
    pts = []
    for k in range(8):
        a = math.pi / 2 + k * math.pi / 4
        rr = r if k % 2 == 0 else r * thin
        pts.append((x + math.cos(a) * rr * 0.8, y + math.sin(a) * rr * 0.5, z))
    mb.face(pts, col)


def tower(mb, cx, cy, w, h, belfry=10.0, helm=24.0, lit=1.0, seed=1):
    """Kathedralturm: Schaft mit Spitzbogenfenstern in Geschossen, Gesimse in Gold, offene Glockenstube, Fialen, Helm / cathedral tower"""
    col = STONE[seed % len(STONE)]
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - w / 2, cy + w / 2
    stages = max(2, int(round((h - belfry) / 14.0)))
    sh = (h - belfry) / stages
    for i in range(stages):
        z0 = i * sh
        mb.box(x0, y0, z0, x1, y1, z0 + sh, col, mat=MAT['lancet'] if i else MAT['ashlar'], bay=w / 3.0, floor=sh if i else sh / 4.0, uo=seed * 13 + i * 3, g0=0.25 if i == 0 else 1.0, g1=1.0, dens=lit, cap=False)
        mb.box(x0 - 0.5, y0 - 0.5, z0 + sh - 0.5, x1 + 0.5, y1 + 0.5, z0 + sh, GOLD if i % 2 else STONE[1], bottom=True)
    # Strebepfeiler an den Ecken / buttresses at the corners
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.cbox(cx + sx * (w / 2 + 0.3), cy + sy * (w / 2 + 0.3), 0, 2.2, 2.2, h - belfry, _lt(col, 0.97), cap=False)
            pinnacle(mb, cx + sx * (w / 2 + 0.3), cy + sy * (w / 2 + 0.3), h - belfry, 1.7, belfry + 5.0)
    # Glockenstube: Pfeiler und Bogen, dunkles Inneres / belfry: piers and an arch, dark inside
    zb = h - belfry
    mb.box(x0, y0, zb, x1, y1, h, col, cap=False)
    # Schalloeffnungen: je Seite zwei Spitzbogen mit Goldrand, dunkelblaues Inneres, Lamellen
    # sound openings: two pointed arches per side with a gold rim, a dark blue inside, louvres
    deep = c('alveniaRoyalDeep', 'alveniaRoyal', 0.3)
    for k, (ox, oy, rot) in enumerate(((cx, y0, 0.0), (x1, cy, 90.0), (cx, y1, 180.0), (x0, cy, 270.0))):
        mb.push(ox, oy, zb, rot=rot)
        for sx in (-1, 1):
            xc = sx * w * 0.22
            mb.face(arch_pts(xc - w * 0.15, xc + w * 0.15, -0.04, 0.9, belfry * 0.52, belfry * 0.9), GOLD)
            mb.face(arch_pts(xc - w * 0.125, xc + w * 0.125, -0.08, 1.15, belfry * 0.5, belfry * 0.85), deep)
            for j in range(4):
                zz = 1.6 + j * belfry * 0.11
                mb.face([(xc - w * 0.12, -0.1, zz), (xc + w * 0.12, -0.1, zz), (xc + w * 0.12, -0.1, zz + 0.3), (xc - w * 0.12, -0.1, zz + 0.3)], _lt(deep, 1.7))
        mb.pop()
    mb.box(x0 - 0.6, y0 - 0.6, h, x1 + 0.6, y1 + 0.6, h + 0.6, GOLD, bottom=True)
    spire(mb, cx, cy, h + 0.6, w * 0.56, helm)
    return h + 0.6 + helm


def flying(mb, a, b, w=1.1, sag=0.34, n=7):
    """Strebebogen von a (Pfeiler, oben) nach b (Wand, hoeher): geschwungener Balken, Unterseite als Bogen / a flying buttress from a (pier top) to b (wall, higher)"""
    a, b = Vector(a), Vector(b)
    d = b - a
    side = Vector((-d.y, d.x, 0)).normalized() * (w / 2) if abs(d.x) + abs(d.y) > 1e-6 else Vector((w / 2, 0, 0))
    top, bot = [], []
    for i in range(n + 1):
        u = i / n
        p = a + d * u
        top.append(p + Vector((0, 0, 1.1)))
        bot.append(p + Vector((0, 0, -1.3 + 4.0 * sag * (d.length * 0.18) * u * (1 - u))))
    for i in range(n):
        for s in (-1, 1):
            q = [top[i] + side * s, top[i + 1] + side * s, bot[i + 1] + side * s, bot[i] + side * s]
            mb.face(q if s > 0 else q[::-1], STONE[0])
        mb.face([top[i] - side, top[i + 1] - side, top[i + 1] + side, top[i] + side], STONE[1])
        mb.face([bot[i] + side, bot[i + 1] + side, bot[i + 1] - side, bot[i] - side], STONE_D)


def cathedral(mb, lights, cam, lit=1.0):
    """
    Die Kathedrale, Suedfront bei y = 0 der aktuellen Matrix, Schiff nach +y: Mittelbau mit drei Portalen, Galerie und
    Rose, Giebel mit Stern; zwei Tuerme; Strebepfeiler und Boegen an den Flanken; Langhaus mit Seitenschiffen, Querhaus,
    Vierungskuppel mit Laterne. Rueckgabe: Ort der Laterne (fuer die Lichtsaeule).
    The cathedral, south front at y = 0 of the current matrix, nave towards +y: a centre with three portals, gallery
    and rose, a gable with the star; two towers; buttress piers and arches at the flanks; nave with aisles, transept,
    crossing dome with a lantern. Returns the lantern's place (for the pillar of light).
    """
    col = STONE[1]
    nave_h, nave_w, tw, th = 42.0, 15.0, 15.0, 54.0
    tx = nave_w + tw / 2 - 0.5
    # Mittelbau / centre
    mb.box(-nave_w, 0.0, 0.0, nave_w, 6.0, nave_h, col, mat=MAT['ashlar'], bay=5.0, floor=5.0, uo=7, g0=0.3, g1=1.0, sides='s', cap=False)
    portal(mb, 0.0, 0.0, 11.0, 17.0)
    for sx in (-1, 1):
        portal(mb, sx * 10.2, 0.0, 6.2, 11.0, deep=2)
    # Galerie: Reihe schmaler Spitzbogen, Goldgesims / gallery: a row of narrow pointed arches, a gold cornice
    mb.box(-nave_w, -0.35, 19.0, nave_w, 0.0, 26.0, _lt(col, 1.0), mat=MAT['lancet'], bay=3.0, floor=7.0, uo=21, dens=lit, sides='s', cap=False)
    for z in (18.4, 26.0):
        mb.box(-nave_w - 0.3, -0.7, z, nave_w + 0.3, 0.0, z + 0.6, GOLD, bottom=True)
    rose(mb, lights, cam, 0.0, -0.3, 34.2, 6.6)
    # Giebel mit Stern / gable with the star
    mb.face([(-nave_w, -0.2, nave_h), (nave_w, -0.2, nave_h), (0, -0.2, nave_h + 12.0)], col)
    for sx in (-1, 1):
        mb.face([(sx * nave_w, -0.5, nave_h - 0.3), (sx * nave_w, -0.5, nave_h + 0.7), (0, -0.5, nave_h + 12.9), (0, -0.5, nave_h + 11.9)][::sx], GOLD)
    mb.push(0, -0.5, nave_h + 5.0)
    star_faces(mb, 2.6, GOLD_L, emit=0.5)
    mb.pop()
    pinnacle(mb, 0.0, 0.4, nave_h + 11.6, 1.8, 9.0)
    # Tuerme / towers
    top = 0.0
    for i, sx in enumerate((-1, 1)):
        top = tower(mb, sx * tx, tw / 2, tw, th, lit=lit, seed=3 + i)
    # Strebepfeiler der Flanken mit zwei Bogenreihen zu den Tuermen / flank piers with two tiers of arches to the towers
    for sx in (-1, 1):
        for k, (px_, ph) in enumerate(((tx + tw / 2 + 12.0, 27.0), (tx + tw / 2 + 23.0, 17.0))):
            x = sx * px_
            mb.cbox(x, 5.0, 0, 4.0, 5.0, ph, STONE[2], mat=MAT['ashlar'], bay=4.0, floor=5.0, uo=40 + k, g0=0.3, g1=1.0, cap=False)
            mb.cbox(x, 5.0, ph, 4.8, 5.8, 0.6, GOLD, bottom=True)
            pinnacle(mb, x, 5.0, ph + 0.6, 2.6, 10.0 - 2.0 * k)
            inner = sx * (tx + tw / 2 + (0.0 if k == 0 else 12.0))
            flying(mb, (x - sx * 2.0, 5.0, ph - 1.0), (inner + sx * (0.2 if k == 0 else 2.0), 5.0, ph + (13.0 if k == 0 else 7.0)))
        # niedrige Kapellen zwischen den Pfeilern / low chapels between the piers
        mb.box(min(sx * (tx + tw / 2), sx * (tx + tw / 2 + 23.0)), 1.5, 0, max(sx * (tx + tw / 2), sx * (tx + tw / 2 + 23.0)), 12.0, 10.0, STONE[0], mat=MAT['lancet'], bay=3.8, floor=10.0, uo=60, g0=0.3, g1=1.0, dens=lit, cap=False)
        mb.gable(min(sx * (tx + tw / 2), sx * (tx + tw / 2 + 23.0)), 1.5, max(sx * (tx + tw / 2), sx * (tx + tw / 2 + 23.0)), 12.0, 10.0, 3.6, ROOF, wall=STONE[0], axis='x', over=0.4)
    # Langhaus, Seitenschiffe, Querhaus / nave, aisles, transept
    ln = 150.0
    mb.box(-nave_w, 6.0, 0, nave_w, ln, nave_h, col, mat=MAT['lancet'], bay=7.0, floor=14.0, uo=11, g0=0.5, g1=1.0, dens=lit, sides='ewn', cap=False)
    mb.gable(-nave_w, 0.0, nave_w, ln, nave_h, 12.0, ROOF, wall=col, axis='y', over=0.6, mat=MAT['slate'])
    for sx in (-1, 1):
        mb.box(min(sx * nave_w, sx * (nave_w + 13.0)), tw, 0, max(sx * nave_w, sx * (nave_w + 13.0)), ln, 19.0, STONE[0], mat=MAT['lancet'], bay=6.0, floor=19.0, uo=17, g0=0.3, g1=1.0, dens=lit, cap=False)
        mb.face([(sx * nave_w, tw, 27.0), (sx * nave_w, ln, 27.0), (sx * (nave_w + 13.6), ln, 18.8), (sx * (nave_w + 13.6), tw, 18.8)][::-sx], ROOF, mat=MAT['slate'], uvs=[(0, 3), (30, 3), (30, 0), (0, 0)][::-sx])
    ty0, ty1, txw = 66.0, 92.0, 42.0
    mb.box(-txw, ty0, 0, txw, ty1, nave_h, col, mat=MAT['lancet'], bay=6.5, floor=14.0, uo=31, g0=0.5, g1=1.0, dens=lit, cap=False)
    mb.gable(-txw, ty0, txw, ty1, nave_h, 11.0, ROOF, wall=col, axis='x', over=0.6, mat=MAT['slate'])
    for sx in (-1, 1):
        pinnacle(mb, sx * txw, ty0, nave_h, 2.4, 13.0)
    # Vierung: achteckige Trommel, goldene Rippenkuppel, Laterne / crossing: an octagonal drum, a golden ribbed dome, a lantern
    cy = (ty0 + ty1) / 2
    mb.revolve(0, cy, [(13.0, nave_h - 2.0), (13.0, nave_h + 12.0)], STONE[1], n=8, smooth=False, a0=22.5, a1=382.5, cap=False)
    mb.revolve(0, cy, [(13.6, nave_h + 12.0), (13.6, nave_h + 13.2), (12.6, nave_h + 13.2)], GOLD, n=8, smooth=False, a0=22.5, a1=382.5, cap=False)
    prof = [(12.6 * math.cos(math.radians(a)), nave_h + 13.2 + 13.0 * math.sin(math.radians(a))) for a in (0, 18, 36, 54, 70, 82)]
    mb.revolve(0, cy, prof, GOLD, n=16, smooth=False, colors=[GOLD, GOLD_L] * 3, cap=False)
    zl = nave_h + 13.2 + 13.0 * math.sin(math.radians(82))
    mb.revolve(0, cy, [(2.4, zl - 0.4), (2.4, zl + 4.0), (3.0, zl + 4.0), (0.0, zl + 7.5)], BEAM, n=8, smooth=False, emit=1.0)
    return Vector((0.0, cy, zl + 5.0)), top


def wing(mb, R, x0, x1, y0, y1, z, floors=3, lit=0.5, seed=0):
    """Lazarettfluegel: Arkadengang im Erdgeschoss, Fenstergeschosse, Goldgesims, blaues Walmdach mit Gauben / hospital wing: an arcade on the ground floor, window storeys, a gold cornice, a blue hip roof with dormers"""
    col = STONE[seed % len(STONE)]
    fh = 4.6
    mb.box(x0, y0, z - 6.0, x1, y1, z, STONE_D, cap=False)
    mb.box(x0, y0, z, x1, y1, z + fh, col, mat=MAT['arcade'], bay=4.6, floor=fh, uo=seed * 7, g0=0.5, g1=1.0, cap=False)
    mb.box(x0, y0, z + fh, x1, y1, z + fh * floors, col, mat=MAT['lancet'], bay=4.6, floor=fh, uo=seed * 7 + 3, g0=1.0, g1=1.0, dens=lit, cap=False)
    mb.box(x0 - 0.4, y0 - 0.4, z + fh * floors, x1 + 0.4, y1 + 0.4, z + fh * floors + 0.6, GOLD, bottom=True)
    mb.frustum(x0 - 0.4, y0 - 0.4, x1 + 0.4, y1 + 0.4, z + fh * floors + 0.6, 6.0, min(x1 - x0, y1 - y0) * 0.36, ROOF, top=ROOF_D, mat=MAT['slate'])


def bell_tower(mb, cx, cy, z, w=10.0, h=34.0):
    """Glockenturm: schlanker Schaft, offene Glockenstube (die Glocke haengt als eigenes Objekt darin), Zeltdach / bell tower: a slender shaft, an open belfry (the bell hangs in it as an object of its own), a tent roof"""
    col = STONE[1]
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - w / 2, cy + w / 2
    mb.box(x0, y0, z - 8.0, x1, y1, z + h - 9.0, col, mat=MAT['ashlar'], bay=w / 2, floor=5.0, uo=5, g0=0.4, g1=1.0, cap=False)
    mb.box(x0 + 2.4, y0 - 0.05, z + 8.0, x1 - 2.4, y0, z + h - 12.0, col, mat=MAT['lancet'], bay=w - 4.8, floor=h - 20.0, uo=9, dens=1.0, sides='s', cap=False)
    mb.box(x0 - 0.5, y0 - 0.5, z + h - 9.0, x1 + 0.5, y1 + 0.5, z + h - 8.2, GOLD, bottom=True)
    zb = z + h - 8.2
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.cbox(cx + sx * (w / 2 - 0.9), cy + sy * (w / 2 - 0.9), zb, 1.8, 1.8, 8.2, col, cap=False)
    mb.box(x0 + 1.0, y0 + 1.0, zb, x1 - 1.0, y1 - 1.0, zb + 0.3, DARK)
    mb.box(x0, y0, zb + 6.6, x1, y1, zb + 8.2, col, bottom=True)
    # Bogen ueber den Oeffnungen / arches above the openings
    for (ax0, ax1, yy) in ((x0 + 1.8, x1 - 1.8, y0 + 0.02),):
        pts = [(ax0, yy, zb + 6.6), (ax0, yy, zb + 4.6)]
        for i in range(1, 6):
            u = i / 6
            pts.append((ax0 + (ax1 - ax0) * u, yy, zb + 4.6 + 2.0 * math.sin(u * math.pi)))
        pts += [(ax1, yy, zb + 4.6), (ax1, yy, zb + 6.6)]
        mb.face(pts, col)
    mb.box(x0 - 0.6, y0 - 0.6, zb + 8.2, x1 + 0.6, y1 + 0.6, zb + 8.9, GOLD, bottom=True)
    mb.revolve(cx, cy, [(w * 0.74, zb + 8.9), (w * 0.3, zb + 14.0), (0.0, zb + 24.0)], ROOF, n=4, smooth=False, a0=45.0, a1=405.0, colors=[ROOF, ROOF_D], mat=MAT['flat'])
    mb.push(cx, cy, zb + 25.6)
    star_faces(mb, 1.5, GOLD_L, emit=0.7)
    mb.pop()
    return Vector((cx, cy, zb + 5.9))


def conifer(mb, R, x, y, z, h):
    """Bergfichte: Stamm, drei Kegel in zwei Toenen / mountain spruce: a trunk, three cones in two tones"""
    g1 = c(R.choice(['forest700', 'jungle600', 'forest700']), 'alveniaRoyalDeep', R.uniform(0.45, 0.62))
    g2 = c(g1, 'alveniaBlue', 0.22)
    mb.cyl(x, y, z - 0.5, h * 0.035, h * 0.3, c('timber600', 'ink700', 0.4), n=5)
    for k in range(3):
        z0 = z + h * (0.16 + 0.24 * k)
        r = h * (0.24 - 0.055 * k)
        mb.revolve(x, y, [(r, z0), (0.0, z0 + h * (0.42 - 0.03 * k))], g1 if k % 2 else g2, n=7, smooth=False)


class Bell:
    """Glocke als eigenes Objekt: schwingt um ihr Joch, der Kloeppel haengt nach / a bell as an object of its own: it swings about its yoke, the clapper lags behind"""

    def __init__(self, shot, at, cam, size=1.0, period=2.6, phase=0.0, amp=34.0, ink=1.0):
        mb = W.MeshB()
        s = size
        mb.revolve(0, 0, [(0.25 * s, -0.2 * s), (0.5 * s, -0.5 * s), (0.72 * s, -1.6 * s), (1.05 * s, -2.3 * s), (1.12 * s, -2.5 * s)], c('alveniaGold', 'brass400', 0.4), n=14, cap=False,
                   colors=[GOLD, c('alveniaGold', 'brass400', 0.4), c('alveniaGold', 'brass400', 0.4), GOLD_L])
        mb.box(-1.5 * s, -0.22 * s, -0.25 * s, 1.5 * s, 0.22 * s, 0.25 * s, c('timber600', 'ink700', 0.3), bottom=True)
        self.ob = mb.build(shot, 'av_bell', [W.arch_mat(shot, name='av_plain')], ink=None)
        self.ob.location = Vector(at)
        bpy.context.view_layer.update()
        W.add_ink(shot, self.ob, ink, tuple(cam))
        cm = W.MeshB()
        cm.tube((0, 0, -0.3 * s), (0, 0, -2.2 * s), 0.07 * s, DARK, n=5)
        cm.revolve(0, 0, [(0.0, -2.5 * s), (0.2 * s, -2.3 * s), (0.0, -2.1 * s)], DARK, n=6)
        self.clap = cm.build(shot, 'av_clapper', [W.arch_mat(shot, name='av_plain')], ink=None, cam=tuple(cam))
        self.clap.location = Vector(at)
        self.period, self.phase, self.amp = period, phase, math.radians(amp)

    def update(self, t):
        a = math.sin(2 * math.pi * (t / self.period) + self.phase)
        b = math.sin(2 * math.pi * (t / self.period) + self.phase - 0.9)
        self.ob.rotation_euler = (0, self.amp * a, 0)
        self.clap.rotation_euler = (0, self.amp * 0.8 * b, 0)


# ---------- Lichtsaeule, Lichtfinger / pillar of light, light shafts ----------
class Pillar:
    """
    Die Lichtsaeule des Goettlichen Funkens: additiver Kern und Mantel aus der Laterne der Kuppel in die Wolken, ein
    Lichthof an ihrem Fuss, Funken, die an ihr aufsteigen; sie atmet langsam.
    The Divine Spark's pillar of light: an additive core and sheath from the dome's lantern into the clouds, a halo at
    its foot, sparks rising along it; it breathes slowly.
    """

    def __init__(self, shot, at, cam, height=900.0, width=11.0, alpha=1.0):
        self.at = Vector(at)
        mb = W.MeshB()
        mats = [W.sprite_mat('av_pillar', attr_col=True, add=True, shape='hfade', keep=1.0), W.sprite_mat('av_pillar_halo', attr_col=True, add=True, shape='disc', keep=1.0)]
        up = (0, 0, 1)
        for wd, al, col in ((width * 4.2, 0.2 * alpha, c('alveniaBeam', 'alveniaGoldLight', 0.35)), (width * 1.7, 0.42 * alpha, BEAM), (width * 0.55, alpha, c('white', 'alveniaBeam', 0.3))):
            p = (at[0], at[1], at[2] + height / 2)
            P_ = Vector(p)
            d = (Vector((cam[0], cam[1], P_.z)) - P_).normalized()
            r = Vector((0, 0, 1)).cross(d).normalized()
            k = len(mb.v)
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                mb.v.append(tuple(P_ + r * sx * wd / 2 + Vector(up) * sy * height / 2))
                mb.iw.append(0.0)
            mb.f.append((k, k + 1, k + 2, k + 3))
            cc = W.col(col)
            for uvp in ((0, 0), (1, 0), (1, 1), (0, 1)):
                mb.c.append((cc[0], cc[1], cc[2], al))
                mb.uv.append(uvp)
                mb.a.append((W.NEVER, 0.5, 1.0))
            mb.mi.append(0)
            mb.sm.append(False)
        mb.card(tuple(at), width * 9.0, width * 9.0, cam, BEAM, mat=1, alpha=0.55 * alpha)
        mb.card(tuple(at), width * 26.0, width * 14.0, cam, c('alveniaBeam', 'alveniaGoldLight', 0.4), mat=1, alpha=0.2 * alpha)
        self.ob = mb.build(shot, 'av_pillar', mats, weld=False, shadow=False)
        self.mats = mats
        self.sparks = AT.Particles(shot, 'av_sparks', 70, ((at[0] - width * 1.6, at[1] - 2.0, at[2] - 6.0), (at[0] + width * 1.6, at[1] + 2.0, at[2] + 130.0)), (0.0, 0.0, 16.0), (width * 0.06, width * 0.14), BEAM,
                                   mode='ember', seed=4, alpha=0.85, sway=0.8, keep=1.0)

    def update(self, t):
        k = 0.9 + 0.1 * math.sin(t * 1.7) + 0.04 * math.sin(t * 5.3 + 1.0)
        W.set_alpha(self.mats[0], k)
        W.set_alpha(self.mats[1], 0.85 + 0.15 * math.sin(t * 1.7 + 0.6))
        self.sparks.update(t)


class Shafts:
    """
    Lichtfinger aus den Wolken: breite additive Baender, die schraeg auf Stadt und Tal fallen und langsam wandern
    (jedes Band wird je Bild neu quer zur Blickrichtung gestellt). items = [(Fusspunkt, Breite oben, Breite unten,
    Deckung, Drift m/s)]. / light shafts from the clouds: broad additive ribbons falling at a slant on city and valley
    and drifting slowly (every ribbon is rebuilt per frame across the view). items = [(foot point, width top, width
    bottom, alpha, drift m/s)].
    """

    def __init__(self, shot, items, src=(0.52, -0.3, 0.8), length=520.0, color=None, name='av_shafts'):
        self.shot, self.items, self.len = shot, items, length
        self.dir = Vector(src).normalized()
        n = len(items)
        me = bpy.data.meshes.new(name)
        me.from_pydata([(0, 0, 0)] * (4 * n), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)])
        col = W.col(color if color is not None else BEAM)
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        cols = []
        for it in items:
            cols += [(col[0], col[1], col[2], it[3])] * 4
        ca.data.foreach_set('color', np.asarray(cols, np.float32).ravel())
        uv = me.uv_layers.new(name='UVMap')
        # v = 0 am Boden (hell), v = 1 oben: 'hfade' laeuft nach oben aus / v = 0 at the ground (bright), v = 1 at the top: 'hfade' fades upward
        uv.data.foreach_set('uv', np.tile(np.array([0, 0, 1, 0, 1, 0.82, 0, 0.82], np.float32), n))
        me.materials.append(W.sprite_mat(name, attr_col=True, add=True, shape='hfade', keep=1.0))
        self.me = me
        self.ob = bpy.data.objects.new(name, me)
        shot.sc.collection.objects.link(self.ob)
        self.ob.visible_shadow = False
        self.update(0.0)

    def update(self, t):
        cam = Vector(self.shot.cam.location)
        co = np.empty((len(self.items) * 4, 3), np.float32)
        for i, (foot, w0, w1, _a, drift) in enumerate(self.items):
            bot = Vector(foot) + Vector((drift * t, 0.3 * drift * t, 0.0))
            top = bot + self.dir * self.len
            side = self.dir.cross((top + bot) / 2 - cam).normalized()
            co[4 * i] = bot - side * w1 / 2
            co[4 * i + 1] = bot + side * w1 / 2
            co[4 * i + 2] = top + side * w0 / 2
            co[4 * i + 3] = top - side * w0 / 2
        self.me.vertices.foreach_set('co', co.ravel())
        self.me.update()


# ---------- Himmel / sky ----------
def _peaks(img, spec):
    """
    Schneegipfel in den Morgenhimmel malen: drei Kaemme (fern blass und hoch, nah dunkler), jeder mit Licht- und
    Schattenflanken (das Licht kommt von rechts), Schnee oben, Fels darunter, Nebelbaenken an den Fuessen; darueber
    breite Lichtfinger aus einer Wolkenluecke rechts oben.
    Paint snow peaks into the morning sky: three ridges (far pale and high, near darker), each with lit and shaded
    flanks (the light comes from the right), snow above, rock below, banks of mist at their feet; above them broad
    light shafts from a gap in the clouds at the upper right.
    """
    h, w = spec.h, spec.w
    px_az = (spec.az[1] - spec.az[0]) / w
    t0, t1 = math.tan(math.radians(spec.el[0])), math.tan(math.radians(spec.el[1]))

    def rows(el):
        return np.interp(np.tan(np.radians(el)), [t0, t1], [h - 1, 0])

    px_el = float(abs(rows(1.0) - rows(0.0)))
    yy = np.arange(h, dtype=np.float32)[:, None]
    AZ = np.linspace(spec.az[0], spec.az[1], w, dtype=np.float32)

    def ridge(seed, base, amp, cell, sharp=1.2):
        f = A.fbm(2, w, cell / px_az, seed, 4)[0]
        g = A.fbm(2, w, cell * 0.2 / px_az, seed + 7, 3)[0]
        p = np.clip((1.0 - np.abs(2.0 * f - 1.0) - 0.1) / 0.9, 0, 1)
        q = 1.0 - np.abs(2.0 * g - 1.0)
        return base + amp * (0.7 * p ** sharp + 0.3 * q * (0.3 + 0.7 * p))

    haze = c('hazeDay', 'alveniaBeam', 0.3)
    layers = [
        # (Kamm, Schnee hell, Schnee Schatten, Fels hell, Fels Schatten, Schneegrenze, Nebel)
        (ridge(5, 3.4, 9.6, 26.0, 1.5) + 1.8 * np.exp(-((AZ + 15.0) / 7.0) ** 2), c('white', 'alveniaBeam', 0.25), c('hazeDay', 'alveniaBlue', 0.5), c('tundra300', 'alveniaBlue', 0.36), c('alveniaBlue', 'hazeDay', 0.3), 0.42, 0.6),
        (ridge(17, 1.6, 5.6, 17.0, 1.3), c('white', 'alveniaBeam', 0.4), c('tundra300', 'alveniaBlue', 0.6), c('rock400', 'alveniaBlue', 0.55), c('alveniaBlue', 'alveniaRoyal', 0.45), 0.34, 0.5),
        (ridge(31, 0.3, 3.2, 10.0, 1.1), c('snow100', 'alveniaBeam', 0.3), c('tundra300', 'alveniaBlue', 0.5), c('alveniaBlue', 'forest700', 0.4), c('alveniaRoyalDeep', 'forest700', 0.3), 0.12, 0.4),
    ]
    R = np.random.default_rng(23)
    for li, (rd, snow_l, snow_d, rock_l, rock_d, snowline, mist) in enumerate(layers):
        top = rows(rd)
        m = np.clip(yy - top[None, :] + 0.5, 0, 1)
        if float(m.max()) <= 0:
            continue
        depth = (yy - top[None, :]) / px_el                      # Grad unter dem Kamm / degrees below the ridge
        # Flanken: das Licht kommt von rechts; die Grenze laeuft vom Gipfel schraeg nach links unten und franst aus
        # flanks: the light comes from the right; the border runs from the peak slanting down to the left and frays
        sm = A._blur(rd[None, :].astype(np.float32), max(2, int(0.22 / px_az)), 2)[0]
        slope = np.gradient(sm) / px_az
        shift = (depth * 0.9 / px_az).astype(np.int64)
        xi = np.clip(np.arange(w)[None, :] + shift, 0, w - 1)
        n1 = A.fbm(h, w, 5.0 / px_az, 40 + li, 3) - 0.5
        lit = (slope[xi] + 0.55 * n1 * (0.5 + depth * 0.15)) < -0.02
        height_rel = (rd[None, :] - spec.el[0]) - depth
        peak = rd[None, :] - depth
        sn = A.fbm(h, w, 2.2 / px_az, 60 + li, 3) - 0.5
        is_snow = (depth < (rd[None, :] - rd.min()) * snowline + 0.9 * sn + 0.25)
        col = np.where(is_snow[..., None], np.where(lit[..., None], snow_l, snow_d), np.where(lit[..., None], rock_l, rock_d)).astype(np.float32)
        # Schneerinnen im Fels / snow gullies in the rock
        gul = (A.fbm(h, w // 6 + 2, 1.2 / px_az, 80 + li, 2).repeat(6, 1)[:, :w] > 0.62) & ~is_snow & (depth < (rd[None, :] - rd.min()) * snowline + 2.2)
        col[gul] = snow_d if li else snow_l * 0.97
        # Nebel am Fuss: nach unten in die Dunstfarbe, dazu Baenke / mist at the foot: towards the haze colour downward, plus banks
        base_el = float(np.percentile(rd, 8))
        el_here = peak
        fog = np.clip((base_el + 0.8 - el_here) / 2.4, 0, 1) * mist + np.clip((-0.5 - el_here) / 1.5, 0, 1)
        bank = (A.fbm(h, w // 10 + 2, 7.0 / px_az, 90 + li, 3).repeat(10, 1)[:, :w] > 0.6) & (el_here < base_el + 1.0 + 0.3 * li) & (el_here > base_el - 0.8)
        fog = np.clip(fog + 0.75 * bank, 0, 0.94)
        col = col + (haze[None, None, :] - col) * fog[..., None]
        # Kammlinie: schmaler heller Saum / ridge line: a narrow light fringe
        edge = (yy - top[None, :] > -0.5) & (yy - top[None, :] < 1.6)
        col[edge] = col[edge] * 0.55 + c('white', 'alveniaBeam', 0.3) * 0.45
        img = img * (1 - m[..., None]) + col * m[..., None]
        del col, lit, is_snow, gul, fog, bank, xi, shift, depth, n1, sn, height_rel, peak, el_here
    # Lichtfinger: Keile aus der Wolkenluecke / light shafts: wedges from the gap in the clouds
    sa, se = 44.0, 43.0
    E = np.degrees(np.arctan(np.interp(yy, [0, h - 1], [t1, t0])))
    ang = np.degrees(np.arctan2(se - E, (sa - AZ[None, :]) * math.cos(math.radians(20.0))))
    dist = np.hypot(se - E, (sa - AZ[None, :]) * math.cos(math.radians(20.0)))
    ray = np.zeros((h, w), np.float32)
    for a0, wd, k in ((24.0, 2.4, 0.9), (31.0, 1.5, 0.7), (37.5, 3.0, 1.0), (45.0, 1.2, 0.6), (51.0, 2.6, 0.85), (60.0, 1.6, 0.6), (68.0, 2.2, 0.7)):
        ray += np.clip(1.0 - np.abs(ang - a0) / wd, 0, 1) ** 0.7 * k
    ray = np.clip(ray, 0, 1) * np.clip((dist - 6.0) / 10.0, 0, 1) * np.clip(1.25 - dist / 78.0, 0, 1) * (E > -3.0)
    img += (c('alveniaBeam', 'white', 0.4)[None, None, :] - img) * (ray * 0.46)[..., None]
    return img


def sky(shot, cam, name='sky_alvenia', turn=0.0):
    """Morgenhimmel Alvenias: unten heller Dunst, darueber klares Blau bis Koenigsblau, Kumulusbaenke mit Goldsaum, Schneegipfel / Alvenia's morning sky"""
    w = int(5632 * SKY_SCALE)
    cl = (c('alveniaBlue', 'hazeDay', 0.45), c('hazeDay', 'white', 0.45), A.hexc('white'), c('alveniaBeam', 'alveniaGoldLight', 0.35))
    bands = [
        {'el': 15.0, 'az': (-45, 45), 'n': 7, 'len': (12, 30), 'thick': (0.5, 1.2), 'jitter': 2.0, 'seed': 4, 'rim': 1.6,
         'cols': (c('hazeDay', 'alveniaBlue', 0.35), c('white', 'alveniaBeam', 0.3), c('alveniaBeam', 'alveniaGoldLight', 0.4)), 'split': -0.1},
        {'el': 26.0, 'az': (-45, 45), 'n': 6, 'len': (20, 44), 'thick': (0.8, 1.9), 'jitter': 3.0, 'seed': 9, 'rim': 1.6,
         'cols': (c('alveniaBlue', 'hazeDay', 0.5), c('white', 'hazeDay', 0.3), c('alveniaBeam', 'white', 0.3)), 'split': 0.0},
    ]
    out = AT.sky(shot, '%s_k%d' % (name, AV), (cam[0], cam[1], 0.0), radius=5600.0, bands=bands, post=_peaks, w=w, h=int(w * 0.615), az=SKY_AZ, el=(-8.0, 34.0),
                 sun=(44.0, 43.0), glow=None, seed=8,
                 grad=[(-8, c('hazeDay', 'alveniaBeam', 0.35)), (0.0, c('hazeDay', 'alveniaBeam', 0.2)), (3.0, c('hazeDay', 'alveniaBlue', 0.42)), (8.0, c('alveniaBlue', 'hazeDay', 0.2)),
                       (16.0, c('alveniaBlue', 'alveniaRoyal', 0.3)), (26.0, c('alveniaBlue', 'alveniaRoyal', 0.65)), (36.0, c('alveniaRoyal', 'alveniaRoyalDeep', 0.4))],
                 clouds=[{'at': (30, 21.0), 'w': 26, 'h': 9.0, 'size': 2.6, 'tone': 0.6, 'peak': 1.3}, {'at': (-30, 15.0), 'w': 22, 'h': 5.0, 'size': 2.0, 'tone': 0.2, 'peak': 1.5},
                         {'at': (-4, 30.0), 'w': 30, 'h': 5.0, 'size': 2.4, 'tone': 0.4, 'peak': 1.2}],
                 cloud_cols=cl)
    out[0].rotation_euler = (0, 0, -math.radians(turn))
    return out


# ---------- Licht / light ----------
def lights(shot, az=118.0, el=32.0):
    """
    Morgenlicht: drei Baender wie in der Probe der Figur (Schatten kuehles Blau, Mitte warmes Weiss, Licht fast weiss);
    az = Azimut der Sonne (Grad von +y nach +x): von Suedosten, vorn rechts im Bild.
    Morning light: three bands as in the figure's proof (shadow a cool blue, mid a warm white, light almost white); az
    = the sun's azimuth (degrees from +y towards +x): from the south-east, front right in the picture.
    """
    shot.toon.set_light(LD.lin('alveniaBlue', 'paper50', 0.5, 0.86), LD.lin('paper50', 'alveniaGoldLight', 0.16, 0.96), LD.lin('white', 'alveniaBeam', 0.3))
    rot, sdir = A.sun_rot(az, el)
    shot.sunlight(rot=tuple(rot))
    L.sky(shot, [(-1, 'hazeDay'), (1, 'alveniaBlue')])
    return sdir


def finish(shot, sdir, haze=(90.0, 760.0, 0.8), rim_width=0.3):
    """Nach dem Aufbau: heller Morgendunst, Randlicht der Sonne, Bodenlicht vom weissen Stein / after the build: light morning haze, the sun's rim light, bounce from the white stone"""
    W.haze(shot, c('hazeDay', 'alveniaBeam', 0.25), start=haze[0], dist=haze[1], amount=haze[2], hfloor=0.6, hscale=90.0)
    rc = c('white', 'alveniaBeam', 0.4)
    held = [m for m in bpy.data.materials if m.name.startswith('inked_') and 'army' not in m.name and not m.get('fv_rim')]
    for m in held:
        m['fv_rim'] = 1
    A.rim_units(shot, sdir, rc, width=0.16, amount=0.6)
    for m in held:
        del m['fv_rim']
    A.rim_units(shot, sdir, rc, width=rim_width)
    K.bounce_units(shot, c('alveniaGoldLight', 'white', 0.4), 0.22)


# ---------- der Ort / the place ----------
class Alvenia:
    """
    Die Kathedralstadt, fuer eine Kamera gebaut: cam = Standpunkt (Linienbreiten, Karten, Entfernungsklassen des Heers).
    plan = Bloecke des Heers (siehe plan()), army=False laesst das Heer weg (schnelle Probe), slope=True baut den
    Suedhang mit der Pilgertreppe aus (E4a). update(t) bewegt Banner, Glocken, Lichtsaeule, Lichtfinger, Voegel, Heer.
    The cathedral city, built for one camera: cam = position (line widths, cards, the army's distance classes). plan =
    the army's blocks (see plan()), army=False leaves the army out (quick test), slope=True builds out the south slope
    with the pilgrims' stair (E4a). update(t) moves banners, bells, pillar of light, light shafts, birds, army.
    """

    def __init__(self, shot, cam, plan=None, army=True, near=None, ink=1.3, slope=False, shafts=None, vehicles=True, seed=7, banners=None, birds=True, classes=None):
        self.s, self.cam = shot, tuple(cam)
        # gemalte Boeden werden sehr flach gesehen: anisotrope Filterung haelt Laeufer und Goldlinien in der Tiefe scharf
        # painted grounds are seen at a very shallow angle: anisotropic filtering keeps runner and gold lines sharp in depth
        try:
            bpy.context.preferences.system.anisotropic_filter = os.environ.get('FV_ANISO', 'FILTER_16')
        except Exception:
            pass
        self.mats = facade_mats(shot)
        self.halo = W.sprite_mat('av_halo', attr_col=True, add=True, shape='disc', keep=0.9)
        self.lights = W.MeshB()
        self.live = []
        R = np.random.default_rng(seed)
        ground(shot, near)
        self._square(ink)
        self._city(R, ink)
        self._stair(R, ink, slope)
        self.ob_lights = self.lights.build(shot, 'av_lights', [self.mats[0], self.halo], weld=False, shadow=False)
        self.pillar = Pillar(shot, self.lantern, self.cam)
        self.live.append(self.pillar)
        self._banners(banners)
        if vehicles:
            self._vehicles()
        self.ranks = None
        if army:
            self.ranks = T.Ranks(shot, self.cam, ground=troop_z, seed=11, atlas='fig-alvenia-army', banner='fig_alvenia_banner', banner_h=3.6, classes=classes or CLASSES, faces=3)
            for blk in (plan if plan is not None else PLAN):
                self._block(blk)
            n = self.ranks.merge() if os.environ.get('FV_MERGE', '1') == '1' else 0
            print('ALVENIA army: %d figures, classes %s, %d objects joined' % (self.ranks.count, self.ranks.per_class, n), flush=True)
            self.live.append(self.ranks)
        if shafts is None:
            shafts = SHAFTS
        if shafts:
            self.live.append(Shafts(shot, shafts))
        if birds:
            dove = c('white', 'alveniaBeam', 0.2)
            self.live.append(AT.Birds(shot, 'av_doves', 16, (-40.0, 150.0, 40.0), 70.0, dove, size=(0.7, 1.1), speed=13.0, seed=3, spread_z=18.0))
            self.live.append(AT.Birds(shot, 'av_doves2', 22, (60.0, 320.0, 70.0), 90.0, dove, size=(1.0, 1.6), speed=12.0, seed=5, spread_z=24.0))

    # --- Kanzel, Platz, Freitreppen der Terrassen / pulpit, square, the terraces' flights of steps ---
    def _square(self, ink):
        mb = W.MeshB()
        col = STONE[1]
        # Kanzel: achteckiger Schaft auf gestuftem Fuss, blaues Band mit Goldkanten, auskragende Platte mit Goldrand
        # pulpit: an octagonal shaft on a stepped foot, a blue band with gold edges, a cantilevered slab with a gold rim
        x, y, hh = M[0], M[1], PULPIT_H
        kw = dict(n=8, smooth=False, a0=22.5, a1=382.5)
        mb.revolve(x, y, [(3.0, 0.0), (3.0, 0.3), (2.5, 0.3), (2.5, 0.6), (1.6, 0.9), (1.25, hh - 1.1)], col, cap=False, **kw)
        mb.revolve(x, y, [(1.3, hh - 1.75), (1.3, hh - 1.2)], c('alveniaRoyal', 'alveniaBlue', 0.25), cap=False, **kw)
        for z in (hh - 1.82, hh - 1.2):
            mb.revolve(x, y, [(1.34, z), (1.34, z + 0.08)], GOLD, cap=False, **kw)
        mb.revolve(x, y, [(1.25, hh - 1.1), (1.62, hh - 0.34), (1.62, hh - 0.14)], _lt(col, 0.97), cap=False, **kw)
        mb.revolve(x, y, [(1.66, hh - 0.14), (1.66, hh - 0.05)], GOLD, cap=False, **kw)
        mb.revolve(x, y, [(1.62, hh - 0.05), (1.62, hh)], _lt(col, 1.03), **kw)
        # Einlage auf der Platte: Goldring, blaues Feld / inlay on the slab: a gold ring, a blue field
        for r0, r1, cc, dz in ((1.5, 1.38, GOLD, 0.004), (1.3, 0.0, c(c('alveniaRoyal', 'alveniaBlue', 0.25), col, 0.5), 0.003), (1.02, 0.96, GOLD_L, 0.005)):
            for i in range(24):
                a0, a1 = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24
                q = [(x + math.cos(a0) * r0, y + math.sin(a0) * r0, hh + dz), (x + math.cos(a1) * r0, y + math.sin(a1) * r0, hh + dz), (x + math.cos(a1) * r1, y + math.sin(a1) * r1, hh + dz), (x + math.cos(a0) * r1, y + math.sin(a0) * r1, hh + dz)]
                mb.face(q if r1 > 0 else q[:3], cc)
        # Stern an der Stirn der Kanzel / the star on the pulpit's front
        mb.push(x, y - 1.3 * math.cos(math.radians(22.5)) - 0.012, hh - 1.48)
        star_faces(mb, 0.22, GOLD_L)
        mb.pop()
        # Bruestung am Suedrand des Platzes mit Pfosten und Goldkugeln; Oeffnung an der Treppe
        # balustrade along the square's south edge with posts and gold orbs; an opening at the stair
        for sx in (-1, 1):
            xa, xb = sx * (STAIR_W + 0.6), sx * HALF
            mb.box(min(xa, xb), TOP_Y - 0.3, 0, max(xa, xb), TOP_Y + 0.3, 0.95, col, top=_lt(col, 1.04))
            for px_ in np.arange(STAIR_W + 0.6, HALF, 7.6):
                mb.cbox(sx * float(px_), TOP_Y, 0, 1.0, 1.0, 1.45, _lt(col, 0.98))
                mb.revolve(sx * float(px_), TOP_Y, [(0.0, 1.45), (0.36, 1.75), (0.0, 2.1)], GOLD, n=8)
        # Freitreppen zwischen den Terrassen (ganze Breite), Stufen mit Goldkante an jeder vierten
        # flights of steps between the terraces (full width), every fourth step with a gold edge
        steps = ((150.0, 162.0, 0.0, 2.4), (230.0, 242.0, 2.4, 4.8), (314.0, 338.0, 4.8, 9.6))
        for ya, yb, za, zb in steps:
            n = int(round((zb - za) / 0.16))
            run = (yb - ya) / n
            for i in range(n):
                z1 = za + (i + 1) * (zb - za) / n
                yy0 = ya + i * run
                tone = _lt(col, 1.03 if i % 2 else 0.97)
                mb.box(-HALF, yy0, z1 - 0.5, HALF, yy0 + run + 0.02, z1, tone, top=_lt(col, 1.05), sides='s')
                if i % 4 == 3:
                    mb.box(-HALF, yy0 - 0.03, z1 - 0.06, HALF, yy0, z1, GOLD, sides='s', cap=False)
            # Wangen mit Leuchtern / cheeks with lamps
            for sx in (-1, 1):
                for cx in (sx * HALF, sx * (AISLE + 0.2)):
                    mb.box(cx - 0.7, ya - 0.4, za, cx + 0.7, yb + 0.4, zb + 0.9, _lt(col, 0.98), top=_lt(col, 1.05))
                    mb.cbox(cx, ya, za, 1.9, 1.9, zb - za + 1.6, col)
                    mb.revolve(cx, ya, [(0.0, zb + 1.6), (0.55, zb + 2.1), (0.0, zb + 2.7)], BEAM, n=8, emit=0.9)
                    self.lights.card((cx, ya - 0.3, zb + 2.1), 5.0, 5.0, self.cam, BEAM, mat=1, alpha=0.45)
        # Stuetzmauern der Terrassen seitlich des Platzes / the terraces' retaining walls beside the square
        self.ob_square = mb.build(self.s, 'av_square', self.mats, ink=ink, cam=self.cam)

    # --- Kathedrale, Fluegel, Glockentuerme / cathedral, wings, bell towers ---
    def _city(self, R, ink):
        mb = W.MeshB()
        mb.push(0.0, CATH_Y, PARVIS[0])
        self.lights.push(0.0, CATH_Y, PARVIS[0])
        lantern, _top = cathedral(mb, self.lights, self.cam)
        mb.pop()
        self.lights.pop()
        self.lantern = Vector((lantern.x, CATH_Y + lantern.y, PARVIS[0] + lantern.z))
        self.ob_cath = mb.build(self.s, 'av_cathedral', self.mats, ink=ink * 0.9, cam=self.cam)
        mb = W.MeshB()
        # Lazarettfluegel entlang der Terrassen, je Terrasse ein Bau; Pavillons an den Enden
        # hospital wings along the terraces, one building per terrace; pavilions at the ends
        segs = ((4.0, 150.0, 0.0, 3), (158.0, 228.0, 2.4, 3), (246.0, 322.0, 4.8, 4), (340.0, 400.0, 9.6, 3))
        for sx in (-1, 1):
            for i, (ya, yb, z, fl) in enumerate(segs):
                x0, x1 = (WING_X[0], WING_X[1]) if sx > 0 else (-WING_X[1], -WING_X[0])
                wing(mb, R, x0, x1, ya, yb, z, floors=fl, lit=0.22, seed=i + (0 if sx < 0 else 2))
                # Pavillon mit Zeltdach / a pavilion with a tent roof
                px_ = sx * (WING_X[0] + 12.0)
                mb.cbox(px_, ya + 9.0, z, 16.0, 16.0, 4.6 * fl + 5.0, STONE[2], mat=MAT['lancet'], bay=5.3, floor=(4.6 * fl + 5.0) / 2, uo=50 + i, g0=0.5, g1=1.0, dens=0.3, cap=False)
                mb.cbox(px_, ya + 9.0, z + 4.6 * fl + 5.0, 17.0, 17.0, 0.6, GOLD, bottom=True)
                mb.revolve(px_, ya + 9.0, [(11.6, z + 4.6 * fl + 5.6), (4.6, z + 4.6 * fl + 12.0), (0.0, z + 4.6 * fl + 22.0)], ROOF, n=4, smooth=False, a0=45.0, a1=405.0, colors=[ROOF, ROOF_D])
        # Glockentuerme / bell towers
        self.bells = []
        for i, (bx, by) in enumerate(BELL):
            z = float(axis_z(by))
            p = bell_tower(mb, bx, by, z)
            self.bells.append(Bell(self.s, p, self.cam, size=1.25, period=2.4 + 0.5 * i, phase=1.3 * i))
        # Haeuser der Stadt an den Flanken, Fichten / the city's houses on the flanks, spruces
        for _ in range(70):
            sx = -1 if R.random() < 0.5 else 1
            x, y = sx * float(R.uniform(WING_X[1] + 10.0, WING_X[1] + 130.0)), float(R.uniform(40.0, 520.0))
            z = hz(x, y)
            w, d, fl = float(R.uniform(9, 16)), float(R.uniform(8, 13)), int(R.integers(2, 5))
            mb.push(x, y, z, rot=float(R.uniform(-8, 8)))
            mb.box(-w / 2, -d / 2, -6.0, w / 2, d / 2, fl * 3.6, STONE[int(R.integers(0, 3))], mat=MAT['lancet'], bay=3.6, floor=3.6, uo=int(R.integers(0, 90)) * 2, g0=0.3, g1=1.0, dens=0.5, cap=False)
            mb.gable(-w / 2, -d / 2, w / 2, d / 2, fl * 3.6, 3.4, ROOF if R.random() < 0.7 else ROOF_D, wall=STONE[1], axis='x', over=0.5)
            mb.pop()
        for _ in range(260):
            sx = -1 if R.random() < 0.5 else 1
            x, y = sx * float(R.uniform(WING_X[1] + 8.0, 420.0)), float(R.uniform(-20.0, 560.0))
            conifer(mb, R, x, y, hz(x, y), float(R.uniform(9, 20)))
        self.ob_city = mb.build(self.s, 'av_city', self.mats, ink=ink * 0.85, cam=self.cam, ink_max=900)
        self.live += self.bells

    # --- Pilgertreppe und Suedhang / pilgrims' stair and south slope ---
    def _step_detail(self, mb, R, y1, zn, i):
        """
        Gezeichnete Stufe (Stufe H3): dunkle Kante unter der Nase, Schattenband auf der Setzstufe, abgetretene Laufbahn
        in der Mitte der Trittflaeche, Flecken; der blaue Laeufer mit Goldborte und Sternen ueber Tritt und Setzstufe.
        A drawn step (stage H3): a dark line below the nose, a shadow band on the riser, a worn track in the middle of the
        tread, blotches; the blue runner with a gold border and stars over tread and riser.
        """
        W_, yn = STAIR_W, y1 - RUN
        dark = _lt(STONE_D, 0.8)
        band = _lt(STONE_D, 1.02)
        worn = _lt(c('alveniaPlate', 'paper300', 0.45), 0.9)
        # Kante und Schattenband auf der Setzstufe / line and shadow band on the riser
        mb.face([(-W_, yn - 0.006, zn - 0.035), (W_, yn - 0.006, zn - 0.035), (W_, yn - 0.006, zn), (-W_, yn - 0.006, zn)], dark)
        mb.face([(-W_, yn - 0.004, zn - RISE * 0.62), (W_, yn - 0.004, zn - RISE * 0.62), (W_, yn - 0.004, zn - 0.035), (-W_, yn - 0.004, zn - 0.035)], band)
        # abgetretene Laufbahn: zwei Spuren neben dem Laeufer, unregelmaessige Raender / worn track: two tracks beside the runner, irregular edges
        for sx in (-1, 1):
            xa = sx * (RUNNER_W + 0.3)
            xb = sx * (RUNNER_W + 4.5 + 0.6 * math.sin(i * 1.7 + sx))
            ya_ = yn + 0.12 + 0.05 * math.sin(i * 2.3)
            yb_ = y1 - 0.2 - 0.06 * math.cos(i * 1.1 + sx)
            pts = [(xa, ya_, zn + 0.004), (xb, ya_ + 0.05, zn + 0.004), (xb, yb_ - 0.04, zn + 0.004), (xa, yb_, zn + 0.004)]
            mb.face(pts if sx > 0 else pts[::-1], worn)
        # Flecken und Risse in den Platten / blotches and cracks in the slabs
        if R.random() < 0.5:
            cx = float(R.uniform(RUNNER_W + 1.0, W_ - 1.0)) * (1 if R.random() < 0.5 else -1)
            cw = float(R.uniform(0.4, 1.4))
            mb.face([(cx - cw, yn + 0.3, zn + 0.005), (cx + cw, yn + 0.25, zn + 0.005), (cx + cw * 0.7, y1 - 0.25, zn + 0.005), (cx - cw * 0.8, y1 - 0.3, zn + 0.005)], _lt(STONE[1], 0.95))
        if i % 3 == 0:
            for k in range(3):
                x = (k - 1) * 5.2 + float(R.uniform(-0.8, 0.8))
                if abs(x) < RUNNER_W + 0.3:
                    continue
                mb.face([(x - 0.012, yn - 0.008, zn - RISE + 0.02), (x + 0.012, yn - 0.008, zn - RISE + 0.02), (x + 0.012, yn - 0.008, zn - 0.04), (x - 0.012, yn - 0.008, zn - 0.04)], dark)
        # Kerzen der Pilger an den Raendern jeder dritten Stufe / the pilgrims' candles at the edges of every third step
        if i % 3 == 1:
            for sx in (-1, 1):
                for k in range(int(R.uniform(2, 5))):
                    x = sx * float(R.uniform(W_ - 3.2, W_ - 0.5))
                    yy = float(R.uniform(yn + 0.2, y1 - 0.2))
                    h = float(R.uniform(0.3, 0.62))
                    mb.cyl(x, yy, zn, 0.075, h, _lt(STONE[1], 1.02), n=6)
                    mb.revolve(x, yy, [(0.035, zn + h + 0.01), (0.05, zn + h + 0.08), (0.0, zn + h + 0.2)], BEAM, n=6, emit=1.0)
        # Laeufer / runner
        royal = c('alveniaRoyal', 'alveniaBlue', 0.18)
        royal_d = _lt(royal, 0.78)
        rw = RUNNER_W
        mb.face([(-rw, yn + 0.0, zn + 0.012), (rw, yn + 0.0, zn + 0.012), (rw, y1, zn + 0.012), (-rw, y1, zn + 0.012)], royal)
        mb.face([(-rw, yn - 0.012, zn - RISE), (rw, yn - 0.012, zn - RISE), (rw, yn - 0.012, zn + 0.012), (-rw, yn - 0.012, zn + 0.012)], royal_d)
        for sx in (-1, 1):
            for x0_, x1_ in ((rw * 0.97, rw), (rw * 0.84, rw * 0.88)):
                xa, xb = sorted((sx * x0_, sx * x1_))
                mb.face([(xa, yn, zn + 0.016), (xb, yn, zn + 0.016), (xb, y1, zn + 0.016), (xa, y1, zn + 0.016)], GOLD)
                mb.face([(xa, yn - 0.016, zn - RISE), (xb, yn - 0.016, zn - RISE), (xb, yn - 0.016, zn + 0.012), (xa, yn - 0.016, zn + 0.012)], _lt(GOLD, 0.8))
        # goldene Stange am Fuss der Setzstufe, Stern auf jeder vierten Stufe / a golden rod at the riser's foot, a star on every fourth step
        mb.ink = 0.3
        mb.tube((-rw - 0.1, yn - 0.03, zn - RISE + 0.03), (rw + 0.1, yn - 0.03, zn - RISE + 0.03), 0.022, GOLD_L, n=5)
        mb.ink = 1.0
        if i % 4 == 2:
            star_faces_flat(mb, 0.0, (yn + y1) / 2, zn + 0.018, 0.42, GOLD)

    def _stair(self, R, ink, slope):
        mb = W.MeshB()
        col = STONE[0]
        flights = FLIGHTS if slope else FLIGHTS[:1]
        for fi, (ya, yb, za, zb) in enumerate(flights):
            n = int(round((za - zb) / RISE))
            for i in range(n):
                zt = za - i * RISE
                y1 = ya - i * RUN
                tone = _lt(col, 1.03 if i % 2 else 0.97)
                mb.box(-STAIR_W, y1 - RUN, zt - RISE - 0.6, STAIR_W, y1, zt - RISE, tone, top=_lt(col, 1.05), sides='s')
                if i % 6 == 5:
                    mb.box(-STAIR_W, y1 - RUN - 0.03, zt - RISE - 0.05, STAIR_W, y1 - RUN, zt - RISE, GOLD, sides='s', cap=False)
                self._step_detail(mb, R, y1, zt - RISE, i)
            # Wangen: gestufte Mauern mit Pfosten und Leuchtkugeln / cheeks: stepped walls with posts and glowing orbs
            for sx in (-1, 1):
                for k in range(6):
                    y1 = ya - k * 6.0
                    zt = za - k * 6.0 * RISE / RUN
                    mb.box(min(sx * STAIR_W, sx * (STAIR_W + 1.2)), y1 - 6.0, zt - 3.0, max(sx * STAIR_W, sx * (STAIR_W + 1.2)), y1, zt + 0.25, _lt(col, 0.98), top=_lt(col, 1.05))
                px_ = sx * (STAIR_W + 0.6)
                for (yy_, zz_) in ((ya, za), (yb, zb)):
                    mb.cbox(px_, yy_, zz_ - 3.0, 1.9, 1.9, 5.2, STONE[1])
                    mb.revolve(px_, yy_, [(0.0, zz_ + 2.2), (0.55, zz_ + 2.7), (0.0, zz_ + 3.3)], BEAM, n=8, emit=0.9)
                    self.lights.card((px_, yy_ - 0.3, zz_ + 2.7), 5.0, 5.0, self.cam, BEAM, mat=1, alpha=0.45)
        # der Laeufer laeuft ueber die Absaetze weiter (Stufe H3) / the runner continues across the landings (stage H3)
        royal = c('alveniaRoyal', 'alveniaBlue', 0.18)
        for fi in range(len(flights) - 1):
            ya_, yb_ = flights[fi][1], flights[fi + 1][0]
            zb_ = flights[fi][3]
            # der Absatz als Steinplatte auf Hoehe der letzten Stufe (der gemalte Boden liegt im Treppenlauf 1,2 m tiefer),
            # mit Plattenfugen / the landing as a stone slab at the height of the last step (the painted ground lies 1.2 m
            # lower inside the stair), with slab joints
            mb.box(-STAIR_W, yb_, zb_ - 0.6, STAIR_W, ya_, zb_, _lt(col, 0.97), top=_lt(STONE_D, 1.1), sides='s')
            joint = _lt(STONE_D, 0.8)
            # Goldkante an beiden Enden des Absatzes, helle Platten im Wechsel / a gold edge at both ends of the landing, light slabs alternating
            for y0_, y1_ in ((yb_, yb_ + 0.12), (ya_ - 0.12, ya_)):
                mb.face([(-STAIR_W, y0_, zb_ + 0.005), (STAIR_W, y0_, zb_ + 0.005), (STAIR_W, y1_, zb_ + 0.005), (-STAIR_W, y1_, zb_ + 0.005)], GOLD)
            for ky, yy in enumerate(np.arange(yb_, ya_ - 0.1, 2.4)):
                for kx, xx in enumerate(np.arange(-STAIR_W, STAIR_W - 0.1, 3.4)):
                    if (kx + ky) % 2 == 0 and abs(xx + 1.7) > RUNNER_W + 1.7:
                        mb.face([(xx, yy, zb_ + 0.003), (xx + 3.4, yy, zb_ + 0.003), (xx + 3.4, min(yy + 2.4, ya_), zb_ + 0.003), (xx, min(yy + 2.4, ya_), zb_ + 0.003)], _lt(STONE_D, 1.2))
            for yy in np.arange(yb_ + 2.4, ya_ - 0.1, 2.4):
                mb.face([(-STAIR_W, yy - 0.02, zb_ + 0.004), (STAIR_W, yy - 0.02, zb_ + 0.004), (STAIR_W, yy + 0.02, zb_ + 0.004), (-STAIR_W, yy + 0.02, zb_ + 0.004)], joint)
            for xx in np.arange(-STAIR_W + 3.4, STAIR_W, 3.4):
                mb.face([(xx - 0.02, yb_, zb_ + 0.004), (xx + 0.02, yb_, zb_ + 0.004), (xx + 0.02, ya_, zb_ + 0.004), (xx - 0.02, ya_, zb_ + 0.004)], joint)
            zl = zb_ + 0.012
            mb.face([(-RUNNER_W, yb_, zl), (RUNNER_W, yb_, zl), (RUNNER_W, ya_, zl), (-RUNNER_W, ya_, zl)], royal)
            for sx in (-1, 1):
                for x0_, x1_ in ((RUNNER_W * 0.97, RUNNER_W), (RUNNER_W * 0.84, RUNNER_W * 0.88)):
                    xa, xb = sorted((sx * x0_, sx * x1_))
                    mb.face([(xa, yb_, zl + 0.004), (xb, yb_, zl + 0.004), (xb, ya_, zl + 0.004), (xa, ya_, zl + 0.004)], GOLD)
            for yy in np.arange(yb_ + 2.0, ya_ - 1.0, 4.0):
                star_faces_flat(mb, 0.0, float(yy), zl + 0.006, 0.9, GOLD)
        if slope:
            # Absaetze: Brunnenschalen und Pilgerkapellen am Rand / landings: fountain bowls and pilgrim chapels at the edge
            for fi, (ya, yb, za, zb) in enumerate(FLIGHTS):
                for sx in (-1, 1):
                    x, y = sx * (STAIR_W + 9.0 + 3.0 * (fi % 2)), yb - 6.0
                    z = hz(x, y)
                    mb.push(x, y, z, rot=sx * 12.0)
                    mb.box(-4.0, -5.0, -5.0, 4.0, 5.0, 6.5, STONE[fi % 3], mat=MAT['lancet'], bay=4.0, floor=6.5, uo=70 + fi, g0=0.3, g1=1.0, dens=0.9, cap=False)
                    mb.gable(-4.0, -5.0, 4.0, 5.0, 6.5, 4.2, ROOF, wall=STONE[1], axis='y', over=0.5)
                    pinnacle(mb, 0.0, -4.6, 9.4, 1.2, 5.0)
                    mb.pop()
            for _ in range(150):
                sx = -1 if R.random() < 0.5 else 1
                x, y = sx * float(R.uniform(STAIR_W + 16.0, 170.0)), float(R.uniform(-300.0, -8.0))
                conifer(mb, R, x, y, hz(x, y), float(R.uniform(7, 16)))
        self.ob_stair = mb.build(self.s, 'av_stair', self.mats, ink=ink, cam=self.cam)

    # --- Bannerallee / banner avenue ---
    def _banners(self, places=None):
        """
        Banner an hohen Masten am Mittelgang: die nahen bewegen ihr Tuch selbst, die fernen teilen deren Netze.
        Banners on tall masts along the aisle: the near ones move their own cloth, the far ones share those meshes.
        """
        mb = W.MeshB()
        places = places if places is not None else [(sx * x, y) for x, y in MASTS for sx in (-1, 1)]
        cam = Vector(self.cam)
        order = sorted(places, key=lambda p: (p[0] - cam.x) ** 2 + (p[1] - cam.y) ** 2)
        live = []
        self.flags = []
        for i, (x, y) in enumerate(order):
            z = hz(x, y)
            mb.cbox(x, y, z, 1.1, 1.1, 0.5, STONE[1])
            mb.revolve(x, y, [(0.5, z + 0.5), (0.2, z + 0.9)], GOLD, n=8)
            hgt = 6.4
            if i < 4:
                f = LD.flag(self.s, 'alvenia', loc=(x, y, z + 0.6), rot=196.0 + 7.0 * i, height=hgt, wind=F.Wind((-1, 0, 0.1), 0.26, 0.14, speed=1.15, phase=1.7 * i))
                live.append(f)
                self.flags.append(f)
            else:
                src = live[i % len(live)]
                b = F.Baked(self.s, [src.bake_shared()], loc=(x, y, z + 0.6), rot=196.0 + 7.0 * (i % 4), scale=src.scale, name='av_banner')
                del b
        self.ob_masts = mb.build(self.s, 'av_masts', self.mats, ink=1.0, cam=self.cam)

    def _vehicles(self):
        """Kapellenpanzer in Reihen auf der dritten Terrasse, die Funken-Geschuetze am Fuss der grossen Treppe / chapel tanks in rows on the third terrace, the Spark guns at the foot of the great stair"""
        RR = random.Random(5)
        for sx in (-1, 1):
            for i in range(5):
                L.model(self.s, 'tank_alvenia', loc=(sx * (22.0 + i * 8.0) + RR.uniform(-0.2, 0.2), 306.0, 4.8), rot=180.0 + RR.uniform(-1.5, 1.5), scale=0.66)
            L.model(self.s, 'divineSpark_alvenia', loc=(sx * 50.0, 352.0, PARVIS[0]), rot=180.0 - sx * 8.0, scale=1.0)

    def _block(self, blk):
        kind = blk[0]
        if kind == 'kneel':
            _k, x, y, ranks, files = blk[:5]
            self.ranks.block('fig_alvenia_paladin_crowd', (x, y), 180.0, ranks, files, gap=(1.5, 1.3), banner=len(blk) > 5 and blk[5], stance=PL.TROOP_KNEEL, face=(M[0], M[1] - 30.0), jitter=0.04)
        elif kind == 'kneelat':
            # kniender Block mit eigener Richtung und eigenem Blickpunkt (Stufe H3: Ehrenwache im Profil, Pilger auf der Treppe)
            # a kneeling block with its own heading and point of view (stage H3: guard of honour in profile, pilgrims on the stair)
            _k, x, y, ranks, files, heading, fx, fy = blk[:8]
            self.ranks.block('fig_alvenia_paladin_crowd', (x, y), heading, ranks, files, gap=(1.5, 1.3), banner=len(blk) > 8 and blk[8], stance=PL.TROOP_KNEEL, face=(fx, fy) if fx is not None else None, jitter=0.04)
        elif kind == 'stand':
            _k, x, y, ranks, files, kit = blk[:6]
            self.ranks.block('fig_alvenia_%s_crowd' % kit, (x, y), 180.0, ranks, files, gap=(1.4, 1.15), banner=True, officer='fig_alvenia_paladin_crowd' if kit == 'warden' else None)
        elif kind == 'line':
            # Spalier: eine Reihe entlang einer Treppenwange, zur Mitte gewandt / a guard of honour: one row along a stair cheek, facing the middle
            _k, x, y, files, heading, kit = blk[:6]
            self.ranks.block('fig_alvenia_%s_crowd' % kit, (x, y), heading, 1, files, gap=(1.4, 2.0))
        elif kind == 'march':
            _k, x, y, ranks, files, heading, lead = blk[:7]
            self.ranks.block('fig_alvenia_warden_crowd', (x, y), heading, ranks, files, gap=(1.6, 1.25), march=lead, banner=True, gait=P.march if len(blk) > 7 and blk[7] == 'walk' else T.drill)

    def update(self, t):
        W.clock(t)
        for x in self.live:
            x.update(t)
        for f in self.flags:
            f.update(t)


def plan(view=None, rows=ROWS, cols=COLS, terraces=(174.0, 196.0, 254.0, 276.0), guard=True):
    """
    Das Heer auf dem Platz: kniende Paladine in Bloecken beiderseits des Mittelgangs, eine Ehrenwache im Bogen vor der
    Kanzel, auf den oberen Terrassen stehende Lichtwaechter mit Gewehr bei Fuss. view(x, y) -> bool laesst Bloecke
    ausserhalb des Bildes weg. / the army on the square: kneeling paladins in blocks on both sides of the aisle, a guard
    of honour in an arc before the pulpit, standing light wardens at order arms on the upper terraces. view(x, y) ->
    bool drops blocks outside the picture.
    """
    out = []
    ranks, files = int(BLOCK_D // 1.5), int(BLOCK_W // 1.3)
    for by in rows:
        for bx in cols:
            for sx in (-1, 1):
                if view is None or view(sx * bx, by + BLOCK_D / 2):
                    out.append(('kneel', sx * bx, by, ranks, files, (int(by) + int(bx)) % 2 == 0))
    if guard:
        # Ehrenwache beiderseits des Laeufers, zum Laeufer gewandt: im Profil liest sich das Knien (Stufe H3; von vorn
        # wirkten die naechsten Bloecke stehend) / guard of honour on both sides of the runner, facing it: kneeling reads
        # in profile (stage H3; seen from the front the nearest blocks looked as if standing)
        for sx in (-1, 1):
            if view is None or view(sx * 6.6, 44.0):
                out.append(('kneelat', sx * 4.4, 45.5, 3, 6, (-90.0 * sx) % 360.0, None, None, False))
    if terraces:
        for ty in terraces:
            for i in range(4):
                for sx in (-1, 1):
                    bx = sx * (AISLE + 8.0 + i * 13.6)
                    if view is None or view(bx, ty):
                        out.append(('stand', bx, ty, 6, 9, 'warden' if (i + int(ty)) % 3 else 'paladin'))
    return out


PLAN = plan()
# Entfernungsklassen des Heers: kleine kniende Gestalten brauchen in der Mitte weniger Dreiecke als die Vorgabe
# the army's distance classes: small kneeling figures need fewer triangles at mid range than the default
CLASSES = ((22.0, 12.0, None, True), (50.0, 34.0, 0.5, True), (105.0, 76.0, 0.1, True), (1e9, 200.0, 0.035, False))
# Lichtfinger: (Fusspunkt, Breite oben, Breite unten, Deckung, Drift) / light shafts: (foot point, width top, width bottom, alpha, drift)
SHAFTS = [((-120.0, 330.0, 0.0), 64.0, 40.0, 0.3, 2.2), ((-30.0, 640.0, 40.0), 120.0, 76.0, 0.24, -1.6), ((190.0, 300.0, 0.0), 60.0, 38.0, 0.2, 1.4), ((-380.0, 700.0, 0.0), 160.0, 96.0, 0.22, 1.0)]
