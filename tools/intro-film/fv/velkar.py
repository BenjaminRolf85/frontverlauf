"""
Die Heimat der Velkar fuer den Anime-Schnitt (Einstellungen E3a, E3b, E3c): die Forschungsstadt im ewigen Eis unter dem
Polarlicht, in wahrem Massstab (1 Einheit = 1 Meter, Kesh ist 1,80 m gross). Eine Glasbruecke spannt sich zwischen zwei
Labortuermen ueber das Versuchsfeld: ein sechseckiger Platz mit Leuchtfugen, darauf ein Ring aus Teslaspulen, zwischen
denen Lichtboegen springen, Tesla-Panzer in Reihen, Proto-Laeufer, Schwaerme von Oktokoptern, die Bloecke der Soldaten
zur Bruecke gewandt. Dahinter die Stadt: Glaskuppeln, die von innen gruen leuchten, Algentuerme, Labortuerme mit
Antennen, darueber die schwebende Akademie. Der Boden ist blankes Eis, in dem sich Stadt und Polarlicht spiegeln, mit
Schneewehen; am Horizont Eisgebirge.
The Velkar homeland for the anime cut (shots E3a, E3b, E3c): the research city in the eternal ice under the aurora, at
true scale (1 unit = 1 metre, Kesh is 1.80 m tall). A glass bridge spans between two lab towers above the test field:
a hexagonal plaza with glowing joints, on it a ring of Tesla coils with arcs leaping between them, Tesla tanks in rows,
proto walkers, swarms of octocopters, the soldiers' blocks facing the bridge. Behind it the city: glass domes glowing
green from inside, algae towers, lab towers with antennas, above them the floating Academy. The ground is bare ice
mirroring city and aurora, with snow drifts; ice mountains on the horizon.

Schichten fuer die Tiefe / depth layers: Gelaender und Bruecke (scharf) - Kesh - Versuchsfeld mit Heer (klar) - Kuppeln
und Tuerme (kalter Dunst, leuchtend) - Eisgebirge und Polarlicht - Sternhimmel. Farben nur aus Tokens (Eisweiss,
Tuerkis, Leuchtgruen der Velkar, tiefes Nachtblau); alles deterministisch.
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
VV = 4
c = A.cmix
SKY_SCALE = float(os.environ.get('FV_SKY', '1.0'))

# ---------- Lageplan / site plan ----------
BR_H = 8.0                               # Hoehe der Glasbruecke / height of the glass bridge
BR_X = (-46.0, 46.0)                     # Bruecke entlang x, Kesh bei x = 0 / bridge along x, Kesh at x = 0
RAIL_Y, RAIL_Z = -0.34, 1.03             # Handlauf vor Kesh (wie in der Probe der Figur) / handrail in front of Kesh (as in the figure's proof)
PLAZA = (-30.0, 150.0, 124.0)            # Versuchsfeld: Mitte, Umkreisradius des Sechsecks / test field: centre, circumradius of the hexagon
COIL_R = 62.0
# Kuppeln: (x, y, Radius, Hoehenanteil) / domes: (x, y, radius, height share)
DOMES = ((-236.0, 430.0, 82.0, 0.6), (26.0, 540.0, 96.0, 0.62), (-96.0, 760.0, 150.0, 0.55), (250.0, 420.0, 64.0, 0.6), (-420.0, 640.0, 90.0, 0.6), (330.0, 720.0, 110.0, 0.58),
         (-150.0, 330.0, 26.0, 0.7), (120.0, 330.0, 30.0, 0.7), (-330.0, 300.0, 34.0, 0.7))
ACADEMY = (150.0, 900.0, 175.0)


def coils():
    return [(PLAZA[0] + COIL_R * math.cos(math.radians(30 + 60 * i)), PLAZA[1] + COIL_R * math.sin(math.radians(30 + 60 * i))) for i in range(6)]


# ---------- Farben / colours ----------
WHITE = c('velkarFrost', 'paper50', 0.25)
PANEL = c('velkarFrost', 'velkarIce', 0.35)
STEEL = c('velkarLab', 'velkarIce', 0.25)
DARK = c('velkarLab', 'sky800', 0.55)
TEAL = A.hexc('velkarTeal')
GREEN = A.hexc('velkarGreen')
ARC = A.hexc('velkarArc')
GEO_WIN = ('velkarGreen', c('velkarGreen', 'velkarTeal', 0.2), c('velkarGreen', 'paper50', 0.22), c('velkarGreen', 'velkarTealDeep', 0.16), c('velkarGreen', 'paper50', 0.1))
LAB_WIN = ('velkarTeal', c('velkarTeal', 'velkarIce', 0.5), c('velkarTeal', 'velkarArc', 0.4), c('velkarTeal', 'velkarGreen', 0.4), c('velkarTeal', 'velkarTealDeep', 0.3))


def _lt(col, k):
    return np.clip(np.asarray(A.hexc(col) if isinstance(col, str) else col, np.float32) * k, 0, 1)


# ---------- Fassaden / facades ----------
def _cell(kind):
    """
    Fassadenfelder der Stadt (RGB = Faktor auf die Wandfarbe, Alpha = Scheibe): 'geo' ein Feld der Kuppel (Stahlrahmen,
    eine Diagonale, Scheibe), 'lab' ein Glasband zwischen weissen Bruestungen, 'panel' Daemmplatten mit Fugen.
    Facade cells of the city (RGB = factor on the wall colour, alpha = pane): 'geo' one dome panel (steel frame, one
    diagonal, pane), 'lab' a glass band between white spandrels, 'panel' insulated panels with joints.
    """
    n = 512
    rgb = np.full((n, n, 3), 0.92, np.float32)
    al = np.zeros((n, n), np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    X, Y = (xx + 0.5) / n, 1.0 - (yy + 0.5) / n

    def rect(x0, y0, x1, y1, col=None, a=None):
        k = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
        if col is not None:
            rgb[k] = col
        if a is not None:
            al[k] = a
        return k

    if kind == 'geo':
        rgb[:] = (0.3, 0.36, 0.4)
        al[:] = 1.0
        fr = (X < 0.03) | (X > 0.97) | (Y < 0.03) | (Y > 0.97) | (np.abs(X - Y) < 0.018)
        rgb[fr] = 0.8
        al[fr] = 0.0
    elif kind == 'lab':
        rect(0, 0, 1, 0.04, 0.7)
        rect(0, 0.04, 1, 0.07, 1.0)
        rect(0.03, 0.26, 0.97, 0.86, (0.28, 0.34, 0.4), 1.0)
        rect(0.03, 0.8, 0.97, 0.86, (0.2, 0.25, 0.3))
        rect(0.485, 0.26, 0.515, 0.86, 0.7, 0.0)
        rect(0, 0, 0.03, 1, 0.8)
        rect(0.2, 0.13, 0.8, 0.17, 0.78)
    else:
        rect(0, 0, 1, 0.025, 0.74)
        rect(0, 0, 0.02, 1, 0.74)
        rect(0.02, 0.025, 1, 0.045, 1.0)
        for gx, gy in ((0.1, 0.12), (0.9, 0.12), (0.1, 0.9), (0.9, 0.9)):
            rgb[(X - gx) ** 2 + (Y - gy) ** 2 < 0.012 ** 2] = 0.6
        rect(0.3, 0.48, 0.7, 0.52, 0.84)
    out = np.concatenate([rgb, al[..., None]], 2)
    return out.reshape(n // 2, 2, n // 2, 2, 4).mean((1, 3))


MAT = {'flat': 0, 'geo': 1, 'lab': 2, 'panel': 3}


def facade_mats(shot):
    """Materialsatz der Stadt: [0] glatt, Kuppelfeld, Laborglas, Platte / the city's material set: [0] plain, dome panel, lab glass, panel"""
    mats = [W.arch_mat(shot, name='vk_plain')]
    S._SPEC[mats[0].name] = {}
    for kind, win, glass, keep in (('geo', GEO_WIN, c('velkarGreen', 'velkarTealDeep', 0.6), 0.3), ('lab', LAB_WIN, c('sky800', 'velkarTealDeep', 0.4), 0.45),
                                   ('panel', LAB_WIN, c('sky800', 'velkarTealDeep', 0.4), 0.5)):
        kw = dict(tex=W.image('vk_cell_' + kind, _cell(kind)), glass=glass, win_cols=win, keep=keep)
        m = W.arch_mat(shot, name='vk_' + kind, **kw)
        # fuer Spiegelbilder (scenery.mirror) merken / remember for mirror images
        S._SPEC[m.name] = kw
        mats.append(m)
    return mats


# ---------- Bauteile / parts ----------
def dome(mb, lights, cam, cx, cy, r, share=0.6, n=24, rings=7, seed=1, glow=0.3):
    """
    Glaskuppel: weisser Sockelring, darueber Felder aus Stahlrahmen und Glas, die von innen gruen leuchten (unten fast
    alle, zum Scheitel hin weniger), Lichthof. / glass dome: a white base ring, above it panels of steel frame and
    glass glowing green from inside (nearly all near the base, fewer towards the crown), a halo.
    """
    R = np.random.default_rng(seed)
    h = r * share
    base = max(3.0, r * 0.06)
    mb.revolve(cx, cy, [(r * 1.03, 0.0), (r * 1.03, base), (r, base)], PANEL, n=n, smooth=False, cap=False)
    mb.revolve(cx, cy, [(r * 1.035, base * 0.55), (r * 1.035, base * 0.72)], TEAL, n=n, smooth=False, cap=False, emit=1.0)
    uo = int(R.integers(0, 50)) * 2
    tint = c('velkarGreen', 'velkarFrost', 0.25)
    prof = [(r * math.cos(t), base + h * math.sin(t)) for t in np.linspace(0, math.pi / 2 * 0.93, rings + 1)]
    for j in range(rings):
        (r0, z0), (r1, z1) = prof[j], prof[j + 1]
        dens = 0.92 - 0.5 * (j / max(1, rings - 1)) ** 1.2
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p = [(cx + math.cos(a0) * r0, cy + math.sin(a0) * r0, z0), (cx + math.cos(a1) * r0, cy + math.sin(a1) * r0, z0),
                 (cx + math.cos(a1) * r1, cy + math.sin(a1) * r1, z1), (cx + math.cos(a0) * r1, cy + math.sin(a0) * r1, z1)]
            mb.face(p, tint, MAT['geo'], [(uo + i, j), (uo + i + 1, j), (uo + i + 1, j + 1), (uo + i, j + 1)], (0.3 + 0.7 * j / rings,) * 4, dens=dens)
    rt, zt = prof[-1]
    mb.revolve(cx, cy, [(rt, zt), (rt * 0.55, zt + r * 0.02), (rt * 0.5, zt + r * 0.07), (0.0, zt + r * 0.09)], STEEL, n=n, smooth=False, cap=False)
    mb.ink = 0.4
    mb.tube((cx, cy, zt + r * 0.09), (cx, cy, zt + r * 0.09 + r * 0.22), max(0.25, r * 0.006), DARK, n=4, r2=0.08)
    mb.ink = 1.0
    lights.cbox(cx, cy, zt + r * 0.31, 0.9, 0.9, 0.9, TEAL, emit=1.0)
    # Lichthof: die Kuppel strahlt in die kalte Luft / halo: the dome shines into the cold air
    lights.card((cx, cy, base + h * 0.5), r * 3.4, h * 3.2, cam, c('velkarGreen', 'velkarTeal', 0.25), mat=1, alpha=glow)
    return base + h


def lab_tower(mb, lights, cam, cx, cy, w, h, seed=1, lit=0.4, crown='mast'):
    """Labor-Turm: Glasbaender zwischen weissen Platten, zurueckgesetzter Kopf, Antennenmast mit Schuessel / lab tower: glass bands between white panels, a set-back head, an aerial mast with a dish"""
    R = np.random.default_rng(seed)
    uo = int(R.integers(0, 80)) * 2
    a = w / 2
    mb.box(cx - a - 1.2, cy - a - 1.2, 0, cx + a + 1.2, cy + a + 1.2, 5.0, PANEL, mat=MAT['panel'], bay=4.0, floor=5.0, uo=uo, top=WHITE)
    mb.box(cx - a, cy - a, 5.0, cx + a, cy + a, h * 0.8, PANEL, mat=MAT['lab'], bay=4.0, floor=4.0, uo=uo + 3, g0=0.2, g1=1.0, dens=lit, cap=False)
    mb.box(cx - a - 0.5, cy - a - 0.5, h * 0.8, cx + a + 0.5, cy + a + 0.5, h * 0.8 + 0.8, WHITE, bottom=True)
    mb.revolve(cx, cy, [((a + 0.55) * 1.4142, h * 0.8 + 0.25), ((a + 0.55) * 1.4142, h * 0.8 + 0.55)], TEAL, n=4, smooth=False, a0=45, a1=405, cap=False, emit=1.0)
    b = a * 0.62
    mb.box(cx - b, cy - b, h * 0.8 + 0.8, cx + b, cy + b, h, PANEL, mat=MAT['lab'], bay=4.0, floor=4.0, uo=uo + 9, dens=min(1.0, lit * 1.3), top=WHITE)
    top = h
    if crown == 'mast':
        mb.ink = 0.4
        mh = h * 0.42
        mb.tube((cx, cy, top), (cx, cy, top + mh), 0.3, DARK, n=5, r2=0.06)
        for k in (0.3, 0.5, 0.68):
            mb.tube((cx - b * 0.5, cy, top + mh * k), (cx + b * 0.5, cy, top + mh * k), 0.07, DARK, n=4)
        mb.ink = 1.0
        lights.cbox(cx, cy, top + mh, 0.6, 0.6, 0.6, TEAL, emit=1.0)
        lights.card((cx, cy, top + mh + 0.3), 7.0, 7.0, cam, TEAL, mat=1, alpha=0.55)
        # Schuessel / dish
        mb.revolve(cx + b * 0.6, cy - b * 0.6, [(0.0, top + 1.2), (1.6, top + 1.6), (2.4, top + 2.6)], WHITE, n=10, cap=False)
        top += mh
    elif crown == 'pod':
        mb.revolve(cx, cy, [(b * 1.5, top), (b * 1.7, top + 2.0), (b * 1.5, top + 4.0), (0.0, top + 5.2)], WHITE, n=12)
        mb.revolve(cx, cy, [(b * 1.72, top + 1.8), (b * 1.72, top + 2.3)], TEAL, n=12, cap=False, emit=1.0)
        top += 5.2
    return top


def algae_tower(mb, lights, cam, cx, cy, r, h, seed=1):
    """Algenturm: Glasroehre voll leuchtend gruener Kultur zwischen Stahlringen / algae tower: a glass tube full of glowing green culture between steel rings"""
    R = np.random.default_rng(seed)
    mb.cyl(cx, cy, 0, r * 1.25, 2.6, PANEL, n=12)
    n = max(3, int(h / (r * 2.2)))
    seg = (h - 2.6) / n
    for k in range(n):
        z0 = 2.6 + k * seg
        tone = c('velkarGreen', 'velkarTeal' if k % 2 else 'paper50', float(R.uniform(0.05, 0.3)))
        mb.revolve(cx, cy, [(r, z0 + 0.5), (r, z0 + seg)], tone, n=12, cap=False, emit=1.0)
        mb.revolve(cx, cy, [(r * 1.1, z0), (r * 1.1, z0 + 0.5)], STEEL, n=12, cap=False)
    mb.revolve(cx, cy, [(r * 1.12, h), (r * 1.12, h + 0.6), (r * 0.5, h + 1.8), (0.0, h + 2.0)], STEEL, n=12)
    lights.card((cx, cy, h * 0.55), r * 9.0, h * 1.5, cam, c('velkarGreen', 'paper50', 0.2), mat=1, alpha=0.34)


def coil(mb, lights, cam, cx, cy, h=17.0):
    """Teslaspule: Dreibein, Saeule aus Isolatorscheiben, Ringwulst, leuchtende Kugel; Rueckgabe: Ort der Kugel / Tesla coil: a tripod, a column of insulator discs, a toroid, a glowing ball; returns the ball's place"""
    mb.cyl(cx, cy, 0, 3.0, 0.7, PANEL, n=12)
    mb.ink = 0.5
    for a in (90, 210, 330):
        mb.tube((cx + 2.5 * math.cos(math.radians(a)), cy + 2.5 * math.sin(math.radians(a)), 0.7), (cx + 0.5 * math.cos(math.radians(a)), cy + 0.5 * math.sin(math.radians(a)), h * 0.42), 0.16, STEEL, n=5)
    mb.ink = 1.0
    z = h * 0.34
    k = 0
    while z < h * 0.8:
        mb.cyl(cx, cy, z, 1.25 - 0.03 * k, 0.5, WHITE, n=12)
        mb.cyl(cx, cy, z + 0.5, 0.6, 0.35, DARK, n=8)
        z += 0.85
        k += 1
    rr, tt = 2.5, 0.85
    mb.revolve(cx, cy, [(rr + tt * math.cos(t), h * 0.86 + tt * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)], STEEL, n=14, cap=False)
    top = Vector((cx, cy, h))
    lights.revolve(cx, cy, [(0.0, h - 0.85), (0.75, h - 0.5), (0.95, h), (0.75, h + 0.5), (0.0, h + 0.85)], ARC, n=10, emit=1.0, cap=False)
    lights.card((cx, cy, h), 9.0, 9.0, cam, c('velkarArc', 'velkarTeal', 0.4), mat=1, alpha=0.5)
    return top


def snow_drift(mb, R, cx, cy, r, rot=0.0):
    """Schneewehe: flacher, langgezogener Buckel / snow drift: a low, drawn-out hump"""
    mb.push(cx, cy, 0.0, rot=rot, scale=(1.0, float(R.uniform(0.35, 0.6)), 1.0))
    h = r * float(R.uniform(0.07, 0.12))
    mb.revolve(0, 0, [(r, 0.02), (r * 0.82, h * 0.45), (r * 0.5, h * 0.85), (0.0, h)], c('snow100', 'velkarFrost', 0.4), n=12)
    mb.pop()


# ---------- Polarlicht / aurora ----------
def _curtain_image(name, seed):
    """Vorhang des Polarlichts als Bild: senkrechte Strahlen verschiedener Laenge, unten helle Kante, nach oben verblassend; gruen -> tuerkis -> blauviolett / an aurora curtain as a picture: vertical rays of varying length, a bright lower edge fading upwards; green -> teal -> blue violet"""
    w, h = 2048, 256
    u = np.arange(w, dtype=np.float32)
    f1 = A.fbm(2, w, 5.0, seed, 3)[0]
    f2 = A.fbm(2, w, 34.0, seed + 5, 3)[0]
    f3 = A.fbm(2, w, 160.0, seed + 9, 2)[0]
    ray = np.clip((f1 - 0.3) * 2.2, 0, 1) * (0.2 + 0.8 * f2) * np.clip((f3 - 0.3) * 2.6, 0.12, 1)
    length = 0.35 + 0.65 * f2 * (0.5 + 0.5 * f3)
    ends = np.clip(np.minimum(u, w - 1 - u) / (w * 0.08), 0, 1)
    v = (1.0 - (np.arange(h, dtype=np.float32)[:, None] + 0.5) / h)
    low = 0.07
    prof = np.where(v < low, (v / low) ** 2, np.exp(-(v - low) / (0.28 * length[None, :])))
    a = np.clip(prof * (0.25 + 0.75 * ray[None, :]) * ends[None, :], 0, 1)
    g, t, b = A.hexc('velkarGreen'), A.hexc('velkarTeal'), c('skyNight', 'zyrrViolet', 0.35)
    k = np.clip(v / (0.7 * length[None, :] + 0.15), 0, 1)[..., None]
    col = np.where(k < 0.5, g + (t - g) * (k * 2), t + (b - t) * ((k - 0.5) * 2))
    return W.image(name, np.concatenate([col.astype(np.float32), a[..., None]], 2))


class Aurora:
    """
    Polarlicht als bewegte Vorhaenge: je Vorhang ein Band entlang eines Bogens am Himmel (Azimut a0..a1, Entfernung,
    Hoehe der Unterkante, Vorhanghoehe), additiv, mit gemalten Strahlen; das Band schlaengelt und die Strahlen wandern.
    Aurora as moving curtains: per curtain a ribbon along an arc in the sky (azimuth a0..a1, distance, height of the
    lower edge, curtain height), additive, with painted rays; the ribbon snakes and the rays drift.
    """
    N = 120

    def __init__(self, shot, centre, bands, seed=3, turn=0.0):
        self.items = []
        bands = [(b[0] + turn, b[1] + turn) + tuple(b[2:]) for b in bands]
        R = np.random.default_rng(seed)
        for i, (a0, a1, dist, z0, hgt, alpha) in enumerate(bands):
            img = _curtain_image('vk_curtain_%d' % (i % 3), 11 + (i % 3) * 7)
            m = W.sprite_mat('vk_aurora_%d' % i, tex=img, add=True, alpha=alpha, keep=1.0)
            n = self.N
            me = bpy.data.meshes.new('aurora')
            me.from_pydata([(0, 0, 0)] * (2 * (n + 1)), [], [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n)])
            uv = me.uv_layers.new(name='UVMap')
            uvs = []
            for k in range(n):
                u0, u1 = 0.02 + 0.9 * k / n, 0.02 + 0.9 * (k + 1) / n
                uvs += [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)]
            uv.data.foreach_set('uv', np.asarray(uvs, np.float32).ravel())
            me.materials.append(m)
            ob = bpy.data.objects.new('aurora', me)
            shot.sc.collection.objects.link(ob)
            ob.visible_shadow = False
            self.items.append((ob, m, Vector(centre), a0, a1, dist, z0, hgt, float(R.uniform(0, 6.28))))
        self.update(0.0)

    def update(self, t):
        for ob, m, cen, a0, a1, dist, z0, hgt, ph in self.items:
            n = self.N
            u = np.linspace(0, 1, n + 1)
            az = np.radians(a0 + (a1 - a0) * u)
            # Schlaengeln: die Entfernung des Bandes schwingt entlang des Bogens / snaking: the ribbon's distance waves along the arc
            d = dist * (1.0 + 0.1 * np.sin(u * 9.0 + ph + t * 0.22) + 0.05 * np.sin(u * 23.0 + ph * 2.0 - t * 0.31))
            x, y = cen.x + np.sin(az) * d, cen.y + np.cos(az) * d
            lo = z0 + dist * 0.04 * np.sin(u * 5.0 + ph * 1.3 + t * 0.17)
            hi = lo + hgt * (0.85 + 0.15 * np.sin(u * 7.0 + ph + t * 0.2))
            v = np.stack([np.stack([x, y, lo], 1), np.stack([x, y, hi], 1)], 1).reshape(-1, 3)
            ob.data.vertices.foreach_set('co', v.astype(np.float32).ravel())
            ob.data.update()
            # Strahlen wandern / the rays drift
            m.node_tree.nodes['map'].inputs['Location'].default_value = (0.012 * t + 0.01 * math.sin(t * 0.4 + ph), 0.0, 0.0)


# ---------- Lichtboegen / arcs ----------
class Arc:
    """
    Lichtbogen zwischen zwei Punkten: gezackte helle Linie mit Lichthof, die in kurzen Stoessen zuendet. Waehrend eines
    Stosses behaelt der Bogen seine Gestalt und zittert nur leicht (alle zwei Bilder): voellig neue Zacken je Bild
    liessen das ganze Bild flackern.
    An arc between two points: a jagged bright line with a halo firing in short bursts. During a burst the arc keeps its
    shape and only trembles slightly (every two frames): entirely new jags per frame made the whole picture flicker.
    """

    def __init__(self, shot, a, b, seed=1, n=9, width=0.1, jitter=0.075, period=1.3, duty=0.3, phase=0.0):
        self.a, self.b, self.n, self.seed, self.width, self.jitter = a, b, n, seed, width, jitter
        self.period, self.duty, self.phase = period, duty, phase
        self.shot = shot
        me = bpy.data.meshes.new('arc')
        me.from_pydata([(0, 0, 0)] * (4 * n * 2), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(2 * n)])
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        core, halo = W.col(c('velkarArc', 'white', 0.5)), W.col(c('velkarTeal', 'velkarArc', 0.5))
        cols = [(core[0], core[1], core[2], 1.0)] * (4 * n) + [(halo[0], halo[1], halo[2], 0.2)] * (4 * n)
        ca.data.foreach_set('color', np.asarray(cols, np.float32).ravel())
        me.uv_layers.new(name='UVMap')
        me.materials.append(W.sprite_mat('vk_arc', attr_col=True, add=True, keep=1.0))
        self.me = me
        self.ob = bpy.data.objects.new('arc', me)
        shot.sc.collection.objects.link(self.ob)
        self.ob.visible_shadow = False

    def update(self, t):
        a = Vector(self.a() if callable(self.a) else self.a)
        b = Vector(self.b() if callable(self.b) else self.b)
        on = ((t + self.phase) % self.period) < self.period * self.duty
        n = self.n
        co = np.zeros((8 * n, 3), np.float32)
        if on:
            # Gestalt je Stoss, Zittern alle zwei Bilder / shape per burst, tremble every two frames
            R = random.Random(self.seed * 1000 + int((t + self.phase) / self.period))
            R2 = random.Random(self.seed * 77 + int((t + self.phase) * 12))
            ln = (b - a).length
            pts = [a]
            for i in range(1, n):
                k = i / n
                amp = ln * self.jitter * math.sin(math.pi * k) ** 0.6
                p = a.lerp(b, k) + Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-0.6, 1.0))) * amp + Vector((R2.uniform(-1, 1), R2.uniform(-1, 1), R2.uniform(-1, 1))) * (amp * 0.14)
                pts.append(p)
            pts.append(b)
            cam = self.shot.cam.location
            for i in range(n):
                p, q = pts[i], pts[i + 1]
                side = (q - p).cross((p + q) / 2 - cam)
                side = side.normalized() if side.length > 1e-6 else Vector((0, 0, 1))
                for j, wd in enumerate((self.width, self.width * 3.2)):
                    o = (j * n + i) * 4
                    s2 = side * wd
                    co[o], co[o + 1], co[o + 2], co[o + 3] = p - s2, q - s2, q + s2, p + s2
        self.me.vertices.foreach_set('co', co.ravel())
        self.me.update()


# ---------- Leuchten an der Figur / glows on the figure ----------
class Glow:
    """
    Lichthof an einem Punkt (Probenglas, Brillenglas): weiche additive Scheibe zur Kamera, dazu ein heller Kern und auf
    Wunsch ein waagerechter Lichtstreif (wie ein Linsenreflex im Zeichentrick). update(Ort, Staerke 0..1).
    A halo at a point (sample vial, goggle lens): a soft additive disc facing the camera, plus a bright core and
    optionally a horizontal streak of light (like a drawn lens flare). update(place, strength 0..1).
    """

    def __init__(self, shot, name, color, radius, alpha=0.5, streak=0.0, core=0.34):
        self.shot, self.r, self.streak, self.core = shot, radius, streak, core
        col = W.col(color)
        hot = W.col(c('white', 'velkarGreen', 0.25))
        n = 3 if streak else 2
        me = bpy.data.meshes.new(name)
        me.from_pydata([(0, 0, 0)] * (4 * n), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)])
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        cols = [(col[0], col[1], col[2], alpha)] * 4 + [(hot[0], hot[1], hot[2], min(1.0, alpha * 1.5))] * 4 + ([(col[0], col[1], col[2], alpha * 0.9)] * 4 if streak else [])
        ca.data.foreach_set('color', np.asarray(cols, np.float32).ravel())
        uv = me.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv', np.tile(np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32), n))
        me.materials.append(W.sprite_mat('vk_glow', attr_col=True, add=True, shape='disc', keep=1.0))
        self.me = me
        self.ob = bpy.data.objects.new(name, me)
        shot.sc.collection.objects.link(self.ob)
        self.ob.visible_shadow = False

    def update(self, pos, k=1.0):
        M = self.shot.cam.rotation_euler.to_matrix()
        right, up, back = M @ Vector((1, 0, 0)), M @ Vector((0, 1, 0)), M @ Vector((0, 0, 1))
        p = Vector(pos) + back * 0.02
        co = []
        for (rx, ry) in ((self.r, self.r), (self.r * self.core, self.r * self.core)) + (((self.r * self.streak, self.r * 0.16),) if self.streak else ()):
            rx, ry = rx * k, ry * max(k, 1e-4)
            co += [p - right * rx - up * ry, p + right * rx - up * ry, p + right * rx + up * ry, p - right * rx + up * ry]
        self.me.vertices.foreach_set('co', np.asarray([tuple(v) for v in co], np.float32).ravel())
        self.me.update()


def lens_points(fig, piece, ymin=0.75):
    """Orte der leuchtenden Brillenglaeser relativ zum Kopfknochen (Schwerpunkte der Leuchtfarbe je Seite) / places of the glowing goggle lenses relative to the head bone (centroids of the glow colour per side)"""
    d = L.unit_data(piece)
    part = d['parts'][0]
    keys = d['figure'].get('meta', {}).get('glow') or []
    pos, col = part['pos'].astype(np.float64), part['col']
    m = (np.abs(col - np.asarray(keys[0], np.float32)[None, :]).sum(1) < 0.012) & (pos[:, 1] > ymin)
    head = fig.rig.head[fig.rig.index['head']]
    out = []
    for side in (-1, 1):
        k = m & (pos[:, 0] * side > 0.02)
        cc = pos[k].mean(0)
        nrm = cc - np.array([0.0, cc[1] - 0.12, 0.0])
        out.append(cc - head + nrm / np.linalg.norm(nrm) * 0.035 + np.array([0.0, -0.022, 0.0]))
    return out


# ---------- gemaltes Versuchsfeld / the painted test field ----------
def _hex(X, Y, cx, cy):
    """Abstand zum Rand eines Sechsecks um (cx, cy) mit Inkreisradius 1 (Spitzen bei 30, 90 ... Grad) / distance to the edge of a hexagon about (cx, cy) with inradius 1"""
    dx, dy = X - cx, Y - cy
    return np.maximum(np.abs(dx), np.maximum(np.abs(0.5 * dx + 0.8660254 * dy), np.abs(0.5 * dx - 0.8660254 * dy)))


def paint_plaza(area, n):
    """
    Draufsicht des Versuchsfelds, an Weltkoordinaten gemalt: helle Platten im Sechseckraster, leuchtende tuerkise Fugen
    (Ringe und Strahlen), Schneeverwehungen, Spuren der Laeufer und Ketten, gruene und tuerkise Lichtkreise um Spulen;
    Alpha = 0 ausserhalb des Sechsecks (dort liegt das Eis).
    Top view of the test field, painted at world coordinates: light slabs in a hexagon grid, glowing teal joints (rings
    and rays), drifted snow, tracks of walkers and treads, green and teal pools of light around the coils; alpha = 0
    outside the hexagon (the ice lies there).
    """
    return np.concatenate([_plaza_rows(area, n, r, min(n, r + 384)) for r in range(0, n, 384)], 0)


def _plaza_rows(area, n, r0, r1):
    x0, y0, x1, y1 = area
    px = (x1 - x0) / n
    X, Y = np.meshgrid(np.linspace(x0, x1, n, dtype=np.float64), np.linspace(y1, y0, n, dtype=np.float64)[r0:r1])

    def show(period):
        return float(np.clip((period / px - 1.5) / 2.5, 0, 1))

    def line(dist, width):
        return np.clip((width / 2 + px / 2 - np.abs(dist)) / px, 0, 1) * min(1.0, width / px + 0.25)

    cx, cy, cr = PLAZA
    inr = cr * 0.8660254
    base = c('velkarIce', 'velkarLab', 0.3)
    lite = c('velkarIce', 'velkarFrost', 0.35)
    dark = c('velkarLab', 'velkarIce', 0.4)
    f1 = K.wfbm(X, Y, 30.0, 4, 3)
    img = np.where((f1 > 0.56)[..., None], lite, np.where((f1 < 0.42)[..., None], dark, base)).astype(np.float32)
    # Platten: drei Scharen paralleler Fugen / slabs: three families of parallel joints
    a = show(6.0)
    if a > 0:
        j = np.zeros(X.shape, np.float32)
        for ang in (0.0, 60.0, 120.0):
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            j = np.maximum(j, line(np.mod((X - cx) * ca + (Y - cy) * sa + 3.0, 6.0) - 3.0, 0.14))
        img *= (1 - 0.3 * j * a)[..., None].astype(np.float32)
    # Leuchtfugen: Sechseckringe und Strahlen zu den Ecken / glowing joints: hexagon rings and rays to the corners
    hd = _hex(X, Y, cx, cy)
    glow = np.zeros(X.shape, np.float32)
    for r in (0.2, 0.5, 0.86):
        glow = np.maximum(glow, line(hd - inr * r, 0.9))
    ang = np.degrees(np.arctan2(Y - cy, X - cx))
    rad = np.hypot(X - cx, Y - cy)
    ray = np.mod(ang + 30.0, 60.0) - 30.0
    glow = np.maximum(glow, line(np.radians(ray) * rad, 0.7) * (hd > inr * 0.2) * (hd < inr * 0.97))
    teal = c('velkarTeal', 'velkarArc', 0.3)
    soft = np.clip(1 - np.abs(hd - inr * 0.5) / 5.0, 0, 1) * 0.0
    img += (teal[None, None, :] - img) * np.clip(glow + soft, 0, 1)[..., None]
    # Lichtkreise um die Spulen und die Mitte / pools of light around the coils and the centre
    lit = np.exp(-(rad / 20.0) ** 2).astype(np.float32) * 0.7
    for (qx, qy) in coils():
        lit += np.exp(-((X - qx) ** 2 + (Y - qy) ** 2) / (14.0 ** 2)).astype(np.float32) * 0.6
    lit = np.clip(lit, 0, 1)
    img += (c('velkarArc', 'velkarTeal', 0.45)[None, None, :] - img) * (lit * 0.45)[..., None]
    # Spuren / tracks
    a = show(2.4)
    if a > 0:
        tx = X - cx + 40.0 + 8.0 * np.sin(Y * 0.02)
        tr = np.maximum(line(np.abs(tx) - 1.4, 0.5), line(np.abs(tx - 76.0) - 1.4, 0.5)) * a
        img *= (1 - 0.22 * tr)[..., None].astype(np.float32)
    # Schnee: Verwehungen in Windrichtung, harte Kante, zwei Toene / snow: drifts along the wind, a hard edge, two tones
    sn = K.wfbm(X * 0.35 + Y * 0.1, Y - X * 0.1, 9.0, 13, 3) + 0.3 * K.wfbm(X, Y, 1.9, 15, 2)
    sk = np.clip((sn - 0.82) * 26.0 * min(1.0, 2.0 / px + 0.3) + 0.5, 0, 1) * (1 - np.clip(glow * 2, 0, 1))
    snow = c('snow100', 'velkarFrost', 0.3)
    img += (snow[None, None, :] - img) * (sk * 0.92)[..., None]
    edge = np.clip((hd - inr * 0.9) / (inr * 0.1), 0, 1)
    img += (snow[None, None, :] - img) * (edge * (K.wfbm(X, Y, 7.0, 19, 3) > 0.45) * 0.9)[..., None]
    alpha = np.clip((inr - hd) / px + 0.5, 0, 1).astype(np.float32)
    return np.concatenate([np.clip(img, 0, 1), alpha[..., None]], 2)


def plaza(shot, near=None, near_res=4096):
    """Versuchsfeld als Sechseck in zwei Schichten (ganz, nah) mit demselben Maler / the test field as a hexagon in two layers (whole, near) with the same painter"""
    cx, cy, cr = PLAZA
    out = []
    layers = [('all', (cx - cr, cy - cr, cx + cr, cy + cr), 4096, 0.05)]
    if near:
        layers.append(('near', near, near_res, 0.09))
    for name, area, res, lift in layers:
        key = 'vk_plaza_%s_%d_%d_%d_k%d' % (name, int(area[0]), int(area[1]), res, VV)
        img = W.image(key, _cached(key, paint_plaza, area, res))
        ob = S.ground(shot, lambda x, y: lift, (area[2] - area[0], area[3] - area[1]), (1, 1), img, area, name='vk_plaza_' + name, loc=((area[0] + area[2]) / 2, (area[1] + area[3]) / 2))
        # Sechseck statt Rechteck: Netz ersetzen (das Material liest die Weltkoordinaten) / hexagon instead of rectangle: replace the mesh (the material reads world coordinates)
        if name == 'all':
            me = bpy.data.meshes.new('vk_plaza')
            pts = [(cx + cr * math.cos(math.radians(60 * i)), cy + cr * math.sin(math.radians(60 * i)), lift) for i in range(6)]
            me.from_pydata(pts, [], [(0, 1, 2, 3, 4, 5)])
            me.update()
            me.materials.append(ob.data.materials[0])
            ob.data = me
            ob.location = (0, 0, 0)
        else:
            # die nahe Schicht deckt nur innerhalb des Sechsecks (Alpha des Bildes) / the near layer only covers inside the hexagon (the picture's alpha)
            _alpha_from_texture(ob.data.materials[0])
        out.append(ob)
    return out


def _cached(key, painter, *args):
    """Gemaltes RGBA-Bild als .npz im Malcache (anime.painted kennt nur RGB) / a painted RGBA picture as .npz in the paint cache (anime.painted only knows RGB)"""
    path = os.path.join(A.PAINT, '%s_v%d.npz' % (key, A.PAINT_VERSION))
    if os.path.exists(path):
        return np.load(path)['a'].astype(np.float32) / 255.0
    os.makedirs(A.PAINT, exist_ok=True)
    img = painter(*args)
    np.savez_compressed(path, a=np.round(np.clip(img, 0, 1) * 255.0).astype(np.uint8))
    return img


def _alpha_from_texture(m):
    """Material von scenery.ground: Deckung aus dem Alpha des Bildes / material of scenery.ground: coverage from the picture's alpha"""
    nt = m.node_tree
    tx = [x for x in nt.nodes if x.type == 'TEX_IMAGE'][0]
    out = [x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'][0]
    src = out.inputs[0].links[0].from_socket
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(tx.outputs['Alpha'], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(src, mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    m.surface_render_method = 'DITHERED'


# ---------- Himmel / sky ----------
def _ice_range(img, spec):
    """
    Eisgebirge und Polarlichtschein in den Himmel malen: zwei Kaemme aus kantigen Eisbergen (fern blass, nah blauer)
    mit hellen Lichtflanken und einem gruenen Saum vom Polarlicht, darueber ein weicher gruener Schein.
    Paint the ice mountains and the aurora glow into the sky: two ridges of angular ice peaks (far pale, near bluer)
    with bright lit flanks and a green fringe from the aurora, above them a soft green glow.
    """
    h, w = spec.h, spec.w
    px_az = (spec.az[1] - spec.az[0]) / w
    yy = np.arange(h, dtype=np.float32)[:, None]

    def rows(el):
        return np.interp(np.tan(np.radians(el)), [math.tan(math.radians(spec.el[0])), math.tan(math.radians(spec.el[1]))], [h - 1, 0])

    # weicher Schein des Polarlichts / the aurora's soft glow
    az = np.linspace(spec.az[0], spec.az[1], w, dtype=np.float32)[None, :]
    el = np.degrees(np.arctan(np.linspace(math.tan(math.radians(spec.el[1])), math.tan(math.radians(spec.el[0])), h, dtype=np.float32)))[:, None]
    band = 17.0 + 7.0 * np.sin(np.radians(az * 2.2 + 40.0)) + 3.0 * np.sin(np.radians(az * 5.0))
    gl = np.exp(-((el - band) / 9.0) ** 2) * (0.55 + 0.45 * A.fbm(h, w, 220 * SKY_SCALE + 8, 31, 2))
    img += (c('velkarGreen', 'velkarTeal', 0.45)[None, None, :] - img) * (gl * 0.16)[..., None]

    def ridge(seed, base, amp, cell):
        f = A.fbm(2, w, cell / px_az, seed, 4)[0]
        g = A.fbm(2, w, cell * 0.18 / px_az, seed + 7, 3)[0]
        p = np.clip((1.0 - np.abs(2.0 * f - 1.0) - 0.08) / 0.92, 0, 1)
        return base + amp * (0.62 * p + 0.38 * (1.0 - np.abs(2.0 * g - 1.0)) * (0.45 + 0.55 * p))

    for seed, base, amp, cell, body, flank, rim in ((5, 1.0, 5.2, 30.0, c('velkarIce', 'sky700', 0.5), c('velkarFrost', 'velkarIce', 0.45), c('velkarGreen', 'velkarFrost', 0.5)),
                                                    (17, 0.2, 3.0, 17.0, c('velkarTealDeep', 'sky700', 0.5), c('velkarIce', 'velkarTealDeep', 0.35), c('velkarTeal', 'velkarFrost', 0.4))):
        prof = ridge(seed, base, amp, cell)
        ty = rows(prof)
        m = np.clip(yy - ty[None, :] + 0.5, 0, 1)
        # Lichtflanke: wo der Kamm nach rechts faellt, ist die Flaeche hell (Licht von links) / lit flank: where the ridge falls to the right the face is bright (light from the left)
        slope = np.gradient(A._blur(prof[None, :].repeat(2, 0), max(2, int(0.25 / px_az)), 2)[0])
        # helle Flanke oben am Hang, der Fuss bleibt im Dunst / a bright flank high on the slope, the foot stays in the haze
        depth = (yy - ty[None, :]) / max(1.0, abs(rows(1.0) - rows(0.0)))
        lit = (slope < 0.0)[None, :] & (depth < 0.5 * (prof[None, :] - base + 0.3))
        # Flanke nur wenig heller als der Koerper: Facetten, keine Streifen / the flank only a little lighter than the body: facets, not stripes
        col = np.where(lit[..., None], body * 0.55 + flank * 0.45, body).astype(np.float32)
        img = img * (1 - m[..., None]) + col * m[..., None]
        edge = (yy - ty[None, :] > -0.5) & (yy - ty[None, :] < 1.5)
        img[edge] = img[edge] * 0.4 + rim * 0.6
    return img


def sky(shot, cam, name='sky_velkar', turn=0.0):
    """Polarnacht: tiefes Blau mit blassem Horizont, Sterne, Eisgebirge, gruener Schein / polar night: deep blue with a pale horizon, stars, ice mountains, a green glow"""
    w = int(5120 * SKY_SCALE)
    out = AT.sky(shot, '%s_k%d' % (name, VV), (cam[0], cam[1], 0.0), radius=5200.0, post=_ice_range, w=w, h=int(w * 0.44), az=(-92.0, 82.0), el=(-8.0, 52.0),
                 sun=(0.0, 80.0), glow=None, seed=8, stars=(int(2600 * SKY_SCALE * SKY_SCALE), c('velkarFrost', 'white', 0.5), 7, 5.0),
                 grad=[(-8, c('velkarTealDeep', 'sky800', 0.5)), (0.0, c('velkarIce', 'velkarTeal', 0.35)), (1.6, c('velkarTealDeep', 'velkarIce', 0.3)), (5.0, c('velkarTealDeep', 'sky800', 0.55)),
                       (12, c('sky800', 'velkarTealDeep', 0.22)), (24, c('sky900', 'sky800', 0.5)), (52, c('sky900', 'ink900', 0.5))],
                 clouds=[], cloud_cols=(c('sky800', 'sky900', 0.5), c('sky700', 'sky800', 0.5), c('velkarTealDeep', 'sky700', 0.5), c('velkarIce', 'sky700', 0.5)))
    out[0].rotation_euler = (0, 0, -math.radians(turn))
    return out


# ---------- Licht / light ----------
def lights(shot, az, el=30.0):
    """
    Licht der Polarnacht: Schatten tiefes Tuerkisblau, Mitte Eisgrau, Licht Frostweiss (wie in der Probe der Figur);
    az = Azimut des Hauptlichts (Grad von +y nach +x).
    Light of the polar night: shadow a deep teal blue, mid an ice grey, light a frost white (as in the figure's proof);
    az = azimuth of the key (degrees from +y towards +x).
    """
    def lin(*p):
        k = p[-1] if len(p) in (2, 4) else 1.0
        col = A.hexc(p[0]) if len(p) < 3 else c(p[0], p[1], p[2])
        return A.lin(np.clip(col * k, 0, 1))
    shot.toon.set_light(lin('sky700', 'velkarTealDeep', 0.4, 1.35), lin('velkarIce', 'paper100', 0.3, 0.96), lin('velkarFrost', 'paper50', 0.35))
    rot, sdir = A.sun_rot(az, el)
    shot.sunlight(rot=tuple(rot))
    L.sky(shot, [(-1, 'sky800'), (1, 'ink900')])
    return sdir


def finish(shot, sdir, haze=(110.0, 560.0, 0.84), rim_width=0.34, ink=0.75):
    """Nach dem Aufbau: kalter Dunst, Randlicht vom Polarlicht (Heer schmal, Figur breit), Bodenlicht vom Eis / after the build: cold haze, rim light from the aurora (army narrow, figure broad), bounce from the ice"""
    W.haze(shot, c('velkarTealDeep', 'velkarIce', 0.3), start=haze[0], dist=haze[1], amount=haze[2], hfloor=0.7, hscale=90.0, ink=ink)
    rc = c('velkarFrost', 'velkarGreen', 0.3)
    held = [m for m in bpy.data.materials if m.name.startswith('inked_') and 'army' not in m.name and not m.get('fv_rim')]
    for m in held:
        m['fv_rim'] = 1
    A.rim_units(shot, sdir, rc, width=0.2, amount=0.7)
    for m in held:
        del m['fv_rim']
    A.rim_units(shot, sdir, rc, width=rim_width)
    K.bounce_units(shot, c('velkarTeal', 'velkarFrost', 0.4), 0.3)


# ---------- Bruecke / bridge ----------
def bridge(shot, cam, ink=1.3):
    """
    Die Glasbruecke: Lauffläche aus Mattglas auf Stahltraegern, beidseits Glasfelder zwischen Pfosten, Messinghandlauf;
    Kesh steht bei x = 0, das vordere Gelaender bei y = RAIL_Y. / the glass bridge: a frosted glass deck on steel
    girders, glass panels between posts on both sides, a brass handrail; Kesh stands at x = 0, the front rail at y = RAIL_Y.
    """
    def lin(*p):
        k = p[-1] if len(p) in (2, 4) else 1.0
        col = A.hexc(p[0]) if len(p) < 3 else c(p[0], p[1], p[2])
        return A.lin(np.clip(col * k, 0, 1))
    z = BR_H
    x0, x1 = BR_X
    ln, mx = x1 - x0, (x0 + x1) / 2
    brass = L.toon(shot, lin('brass400', 'velkarIce', 0.2))
    steel = L.toon(shot, lin('velkarLab', 'velkarIce', 0.3))
    deck = L.toon(shot, lin('velkarIce', 'velkarTealDeep', 0.35))
    back_y = 1.2
    L.prim(shot, 'cube', deck, loc=(mx, (RAIL_Y - 0.36 + back_y + 0.02) / 2, z - 0.08), size=(ln, back_y + 0.02 - (RAIL_Y - 0.36), 0.16), px=2.2)
    glass = L.flat(lin('velkarTeal', 'velkarFrost', 0.5), name='bridge_glass', alpha=0.13)
    for ry in (RAIL_Y, back_y - 0.1):
        ey = ry - 0.32 if ry < 0 else ry + 0.12
        L.prim(shot, 'cube', steel, loc=(mx, ey, z - 0.2), size=(ln, 0.1, 0.42), px=2.2)
        L.beam(shot, brass, (x0, ry, z + RAIL_Z), (x1, ry, z + RAIL_Z), radius=0.024, segments=12, px=2.0)
        for i in range(int(ln / 1.9) + 1):
            px_ = x0 + 0.95 + i * 1.9
            if px_ < x1:
                L.beam(shot, steel, (px_, ry, z), (px_, ry, z + RAIL_Z), radius=0.02, segments=8, px=1.8)
        L.mesh_obj(shot, 'glass', [(x0, ry, z + 0.02), (x1, ry, z + 0.02), (x1, ry, z + RAIL_Z), (x0, ry, z + RAIL_Z)], [(0, 1, 2, 3)], glass).visible_shadow = False
    # Quertraeger unter der Lauffläche / cross girders below the deck
    for i in range(int(ln / 3.8) + 1):
        gx = x0 + 1.9 + i * 3.8
        if gx < x1:
            L.prim(shot, 'cube', steel, loc=(gx, 0.4, z - 0.26), size=(0.12, 1.9, 0.2), px=1.8)


# ---------- der Ort / the place ----------
class Velkar:
    """
    Die Forschungsstadt, fuer eine Kamera gebaut: cam = Standpunkt. army=False laesst Heer und Geraet weg (schnelle
    Probe). update(t) bewegt Polarlicht, Lichtboegen, Drohnen, Schnee, Banner.
    The research city, built for one camera: cam = position. army=False leaves out army and machines (quick test).
    update(t) moves aurora, arcs, drones, snow, banners.
    """

    def __init__(self, shot, cam, army=True, plan=None, near=None, ink=1.2, snow=1.0, aurora=None, mirror=True, with_bridge=True, drones=None, seed=5, turn=0.0):
        self.s, self.cam = shot, tuple(cam)
        self.mats = facade_mats(shot)
        self.halo = W.sprite_mat('vk_halo', attr_col=True, add=True, shape='disc', switch=True, keep=0.85)
        self.lights = W.MeshB()
        self.live = []
        R = np.random.default_rng(seed)
        self._city(R, ink)
        self.tops = self._field(R, ink)
        self.ob_lights = self.lights.build(shot, 'vk_lights', [self.mats[0], self.halo], weld=False, shadow=False)
        self._ice(mirror)
        plaza(shot, near)
        if with_bridge:
            bridge(shot, cam, ink)
        self._arcs()
        self.ranks = None
        self.units = []
        if army:
            self._army(plan)
        self.drones = Drones(shot, drones if drones is not None else DRONES) if army else None
        if self.drones:
            self.live.append(self.drones)
        if aurora is not False:
            self.live.append(Aurora(shot, (cam[0], cam[1], 0.0), aurora or AURORA, turn=turn))
        if snow:
            self._snow(snow)

    def _city(self, R, ink):
        mb = W.MeshB()
        for i, (dx, dy, dr, sh) in enumerate(DOMES):
            dome(mb, self.lights, self.cam, dx, dy, dr, sh, n=28 if dr > 60 else 18, rings=8 if dr > 60 else 5, seed=10 + i, glow=0.26 if dr > 60 else 0.2)
        # Labortuerme: zwei tragen die Bruecke, die uebrigen stehen zwischen den Kuppeln / lab towers: two carry the bridge, the rest stand between the domes
        self.tower_tops = []
        for i, (tx, ty, tw, th, crown) in enumerate(TOWERS):
            self.tower_tops.append(lab_tower(mb, self.lights, self.cam, tx, ty, tw, th, seed=30 + i, crown=crown))
        # Algentuerme in Gruppen bei den Kuppeln / algae towers in groups by the domes
        for i, (ax, ay, n) in enumerate(ALGAE):
            for k in range(n):
                a = 2 * math.pi * k / n + i
                rr = 0.0 if n == 1 else 13.0 + 3.0 * (k % 2)
                algae_tower(mb, self.lights, self.cam, ax + rr * math.cos(a), ay + rr * math.sin(a), float(R.uniform(3.6, 5.2)), float(R.uniform(38.0, 72.0)), seed=50 + i * 7 + k)
        # Schneewehen auf dem Eis / snow drifts on the ice
        for i in range(70):
            a, d = float(R.uniform(0, 6.28)), float(R.uniform(150.0, 900.0))
            x, y = PLAZA[0] + d * math.cos(a), PLAZA[1] + 60 + abs(d * math.sin(a)) * 0.9 - 120.0
            if _hexdist(x, y) < PLAZA[2] + 14.0:
                continue
            snow_drift(mb, R, x, y, float(R.uniform(10.0, 44.0)), rot=float(R.uniform(-14, 14)))
        self.ob_city = mb.build(self.s, 'vk_city', self.mats, ink=ink, cam=self.cam)
        # die schwebende Akademie ueber der Stadt, darunter ihr Lichtschacht / the floating Academy above the city, below it its shaft of light
        if ACADEMY_SCALE:
            self.academy = L.model(self.s, 'academy_air', loc=ACADEMY, rot=24.0, scale=ACADEMY_SCALE)
            AT.shafts(self.s, [((ACADEMY[0], ACADEMY[1], ACADEMY[2]), (ACADEMY[0], ACADEMY[1], 0.0), 26.0, 60.0)], c('velkarTeal', 'velkarFrost', 0.4), alpha=0.22, name='vk_shaft')

    def _field(self, R, ink):
        """Teslaspulen im Ring, in der Mitte der Sammelmast / Tesla coils in a ring, the collector mast in the middle"""
        mb = W.MeshB()
        tops = [coil(mb, self.lights, self.cam, qx, qy) for qx, qy in coils()]
        tops.append(coil(mb, self.lights, self.cam, PLAZA[0], PLAZA[1], h=26.0))
        self.ob_field = mb.build(self.s, 'vk_field', self.mats, ink=ink, cam=self.cam)
        return tops

    def _ice(self, mirror):
        s = self.s
        if mirror:
            S.mirror(s, [self.ob_city, self.ob_lights], z=0.0, stretch=1.25)
        cx, cy = self.cam[0], self.cam[1]
        self.ice = S.Water(s, (cx - 5000, cy - 3000, cx + 5000, cy + 5200), self.cam, near=c('velkarTealDeep', 'sky800', 0.45), mid=c('velkarTealDeep', 'velkarLab', 0.35),
                           far=c('velkarIce', 'velkarTeal', 0.3), hi=c('velkarFrost', 'velkarGreen', 0.25), lo=c('sky800', 'velkarTealDeep', 0.3), far_dist=1400.0, alpha=(0.78, 0.42),
                           dash=(0.5, 0.6), speed=0.012, hi_thr=(0.7, 0.6), calm=0.34, calm_col=c('velkarIce', 'velkarTealDeep', 0.35), name='vk_ice')

    def _arcs(self):
        t = self.tops
        # die Spulen entladen sich reihum zum Sammelmast: je Bogen ein kurzer Stoss / the coils discharge to the collector mast in turn: one short burst per arc
        for i in range(6):
            self.live.append(Arc(self.s, t[i], t[6], seed=3 + i, period=1.5, duty=0.26, phase=0.25 * ((i * 5) % 6)))

    def _army(self, plan):
        s = self.s
        self.ranks = T.Ranks(s, self.cam, seed=17, atlas='fig-velkar-army', banner='fig_velkar_banner', banner_h=4.4)
        for blk in (plan if plan is not None else PLAN):
            if blk[0] == 'stand':
                _k, x, y, ranks, files, kit, heading = blk
                self.ranks.block('fig_velkar_%s_crowd' % kit, (x, y), heading, ranks, files, gap=(1.5, 1.25), banner=True, mix=('fig_velkar_tech_crowd', 0.12) if kit == 'trooper' else None)
            elif blk[0] == 'tanks':
                _k, x, y, n, step, rot = blk
                for i in range(n):
                    ob = L.model(s, 'teslaTank_velkar', loc=(x + step[0] * i, y + step[1] * i, 0.05), rot=rot, scale=0.66)
                    self.units.append(ob)
            elif blk[0] == 'walkers':
                _k, x, y, n, step, rot = blk
                for i in range(n):
                    ob = L.model(s, 'protoWalker_velkar', loc=(x + step[0] * i, y + step[1] * i, 0.05), rot=rot, scale=WALKER_SCALE)
                    self.units.append(ob)
                    if _hexdist(ob.location.x, ob.location.y) > PLAZA[2] * 0.9:
                        # steht auf dem blanken Eis: Spiegelbild / stands on the bare ice: a mirror image
                        S.mirror(s, [ob], z=0.0, stretch=1.25)
        self.live.append(self.ranks)

    def _snow(self, k):
        s, cam = self.s, Vector(self.cam)
        col = c('snow100', 'velkarFrost', 0.4)
        f = self.s.cam.rotation_euler.to_matrix() @ Vector((0, 0, -1))
        f = Vector((f.x, f.y, 0)).normalized()
        r = Vector((f.y, -f.x, 0))

        def box(d0, d1, half, zlo, zhi):
            pts = [cam + f * d + r * q for d in (d0, d1) for q in (-half, half)]
            return ((min(p.x for p in pts), min(p.y for p in pts), cam.z + zlo), (max(p.x for p in pts), max(p.y for p in pts), cam.z + zhi))
        v = (-2.6, 0.6, -0.5)
        flake = W.sprite_mat('vk_flake', attr_col=True, shape='disc')
        for name, n, bx, size, al, sway, seed in (('vk_snow_near', 150, box(2.0, 14.0, 6.0, -5, 5), (0.006 * k, 0.014 * k), 0.9, 0.25, 3),
                                                  ('vk_snow_mid', 480, box(14.0, 70.0, 28.0, -18, 22), (0.03 * k, 0.06 * k), 0.7, 0.5, 5)):
            p = AT.Particles(s, name, n, bx, v, size, col, mode='flake', seed=seed, alpha=al, sway=sway)
            # runde Flocken statt Quadrate / round flakes instead of squares
            p.me.materials[0] = flake
            self.live.append(p)

    def update(self, t):
        W.clock(t)
        for x in self.live:
            x.update(t)


def _hexdist(x, y):
    return float(_hex(np.float64(x), np.float64(y), PLAZA[0], PLAZA[1]) / 0.8660254)


class Drones:
    """
    Oktokopter-Schwaerme: jede Staffel fliegt in Keilform eine gerade Bahn, die Maschinen wippen leicht; die Rotoren
    dreht lib.units_refresh. items = [(Start, Geschwindigkeit, Anzahl, Abstand, Massstab)].
    Octocopter swarms: every flight flies a straight course in a wedge, the machines bob slightly; lib.units_refresh
    spins the rotors. items = [(start, velocity, count, spacing, scale)].
    """

    def __init__(self, shot, items, seed=9):
        R = random.Random(seed)
        self.items = []
        for start, vel, n, gap, sc in items:
            v = Vector(vel)
            fwd = Vector((v.x, v.y, 0)).normalized() if (v.x or v.y) else Vector((0, 1, 0))
            side = Vector((fwd.y, -fwd.x, 0))
            rot = 180.0 - math.degrees(math.atan2(fwd.x, fwd.y))
            for i in range(n):
                k = (i + 1) // 2
                off = -fwd * (k * gap * 0.8) + side * (k * gap * (1 if i % 2 else -1)) + Vector((0, 0, R.uniform(-0.4, 0.4)))
                ob = L.model(shot, 'octocopter_velkar', loc=Vector(start) + off, rot=rot, scale=sc)
                self.items.append((ob, Vector(start) + off, v, R.uniform(0, 6.28)))

    def update(self, t):
        for ob, p0, v, ph in self.items:
            ob.location = p0 + v * t + Vector((0, 0, 0.25 * math.sin(t * 2.3 + ph)))
            ob.rotation_euler.x = 0.05 * math.sin(t * 1.7 + ph)


WALKER_SCALE = 1.0
ACADEMY_SCALE = 13.0
# Labortuerme: (x, y, Breite, Hoehe, Krone) / lab towers: (x, y, width, height, crown)
TOWERS = (
    (BR_X[0] - 9.0, 0.6, 18.0, 44.0, 'mast'), (BR_X[1] + 9.0, 0.6, 18.0, 52.0, 'pod'),
    (-196.0, 395.0, 20.0, 96.0, 'mast'), (-6.0, 500.0, 16.0, 128.0, 'pod'), (150.0, 470.0, 22.0, 104.0, 'mast'), (-330.0, 440.0, 18.0, 74.0, 'pod'),
    (190.0, 610.0, 24.0, 150.0, 'mast'), (-250.0, 620.0, 24.0, 170.0, 'mast'), (60.0, 700.0, 20.0, 190.0, 'pod'), (-520.0, 520.0, 22.0, 110.0, 'mast'), (420.0, 520.0, 22.0, 120.0, 'pod'),
    (-176.0, 250.0, 12.0, 40.0, 'pod'), (126.0, 262.0, 12.0, 46.0, 'mast'),
)
# Algentuerme: (x, y, Anzahl) / algae towers: (x, y, count)
ALGAE = ((-178.0, 366.0, 4), (146.0, 392.0, 3), (-306.0, 372.0, 3), (88.0, 300.0, 1), (-208.0, 300.0, 1), (300.0, 560.0, 5), (-360.0, 560.0, 4))
# Heer auf dem Versuchsfeld, zur Bruecke gewandt / the army on the test field, facing the bridge
PLAN = [
    ('stand', -78.0, 88.0, 8, 10, 'trooper', 174.0), ('stand', -52.0, 84.0, 8, 10, 'trooper', 178.0), ('stand', -26.0, 84.0, 8, 10, 'trooper', 182.0), ('stand', 0.0, 86.0, 8, 10, 'trooper', 186.0),
    ('stand', 26.0, 92.0, 8, 10, 'trooper', 190.0), ('stand', -104.0, 96.0, 8, 10, 'trooper', 170.0),
    ('tanks', -84.0, 128.0, 6, (9.5, -1.0), 4.0), ('tanks', -18.0, 124.0, 6, (9.5, 1.0), -4.0),
    ('walkers', -70.0, 190.0, 7, (12.0, 0.0), 0.0),
]
DRONES = [((-150.0, 150.0, 34.0), (11.0, -1.5, 0.3), 7, 6.0, 0.5), ((90.0, 260.0, 52.0), (-9.0, -2.0, 0.0), 9, 7.0, 0.5), ((-260.0, 330.0, 70.0), (8.0, 1.0, 0.0), 9, 8.0, 0.55)]
# Polarlicht: (Azimut von, bis, Entfernung, Unterkante, Hoehe, Staerke) / aurora: (azimuth from, to, distance, lower edge, height, strength)
AURORA = [(-78.0, -6.0, 2600.0, 250.0, 520.0, 1.0), (-40.0, 62.0, 3400.0, 760.0, 700.0, 0.8), (-96.0, -30.0, 4200.0, 1500.0, 900.0, 0.6)]
