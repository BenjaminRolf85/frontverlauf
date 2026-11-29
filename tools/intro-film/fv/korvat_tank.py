"""
Filmfassung des Korvat-Panzers fuer die Kolonne in E1a und E1b: das Spielmodell wirkt aus der Naehe wie Spielzeug
(dicke Formen, zu grosser Turm). Hier ein mittlerer Panzer in wahrem Massstab (6,8 m lang, 3 m breit, 2,45 m hoch):
schraeger Bugpanzer, Laufwerk mit fuenf grossen Laufrollen, Kette mit Gliedern, Kotfluegel, gegossener Turm mit
Kommandantenkuppel und offener Luke, langes Rohr mit Maske und Muendung, Zusatztanks und Seil am Heck, roter Stern und
rotes Band am Turm, Turmnummer. Farben aus den Tokens (Oliv-Khaki der Steppe, Rot der Korvat). Vorn ist +x.
Film version of the Korvat tank for the column in E1a and E1b: the game model looks like a toy from close by (thick
shapes, a turret too large). Here a medium tank at true scale (6.8 m long, 3 m wide, 2.45 m tall): a sloped glacis,
running gear with five large road wheels, a track with links, fenders, a cast turret with a commander's cupola and an
open hatch, a long barrel with mantlet and muzzle, extra tanks and a cable at the rear, a red star and a red band on the
turret, a turret number. Colours from the tokens (olive-khaki of the steppe, the Korvat red). Front is +x.
"""
import math

import numpy as np
from mathutils import Vector

from . import anime as A
from . import world as W

c = A.cmix
BODY = c('olive600', 'khaki500', 0.42)
BODY_D = c('olive600', 'ink700', 0.3)
BODY_L = c('khaki500', 'paper300', 0.3)
TRACK = c('char800', 'rock400', 0.3)
TRACK_L = c('rock400', 'char800', 0.35)
RED = c('red700', 'red500', 0.5)
METAL = c('smoke700', 'olive600', 0.3)


def _f(mb, pts, col, centre):
    """Flaeche mit der Normalen nach aussen (weg von centre) / a face with its normal pointing out (away from centre)"""
    P = [Vector(p) for p in pts]
    n = Vector((0, 0, 0))
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
    m = sum(P, Vector((0, 0, 0))) / len(P)
    if n.dot(m - Vector(centre)) < 0:
        P = P[::-1]
    mb.face([tuple(p) for p in P], col)


def prism(mb, prof, y0, y1, col, cols=None):
    """Prisma aus einem Profil [(x, z)] zwischen y0 und y1; cols = Farbe je Kante / a prism from a profile between y0 and y1; cols = colour per edge"""
    cx = sum(p[0] for p in prof) / len(prof)
    cz = sum(p[1] for p in prof) / len(prof)
    ctr = (cx, (y0 + y1) / 2, cz)
    _f(mb, [(x, y0, z) for x, z in prof], col, ctr)
    _f(mb, [(x, y1, z) for x, z in prof], col, ctr)
    for i in range(len(prof)):
        (xa, za), (xb, zb) = prof[i], prof[(i + 1) % len(prof)]
        _f(mb, [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], cols[i] if cols else col, ctr)


def disc(mb, x, y, z, r, col, n=12, side=1):
    """Scheibe quer zur y-Achse, zur Seite side gewandt / a disc across the y axis, facing side"""
    pts = [(x + r * math.cos(t), y, z + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    _f(mb, pts, col, (x, y - side, z))


def star(mb, x, y, z, r, col, side=1):
    """Fuenfzackiger Stern auf einer Flaeche quer zu y / a five-pointed star on a face across y"""
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((x + rr * math.cos(a), y, z + rr * math.sin(a)))
    ctr = (x, y - side, z)
    for i in range(10):
        _f(mb, [(x, y, z), pts[i], pts[(i + 1) % 10]], col, ctr)


def tank(mb, R, number=0):
    """Ein Panzer, vorn +x, Boden z = 0 / one tank, front +x, ground z = 0"""
    hw = 1.5
    tw = 0.56
    # Kette: Stadionform, Glieder als Querstriche oben und vorn / track: a stadium shape, links as cross bars on top and front
    prof = [(-3.05, 0.0), (2.95, 0.0), (3.32, 0.32), (3.38, 0.72), (3.12, 0.98), (-3.12, 0.98), (-3.4, 0.68), (-3.32, 0.3)]
    for sy in (-1, 1):
        y0, y1 = sy * (hw - tw), sy * hw
        prism(mb, prof, min(y0, y1), max(y0, y1), TRACK)
        mb.ink = 0.25
        for x in np.arange(-2.95, 3.0, 0.33):
            q = [(x, min(y0, y1) - 0.01, 0.99), (x + 0.12, min(y0, y1) - 0.01, 0.99), (x + 0.12, max(y0, y1) + 0.01, 0.99), (x, max(y0, y1) + 0.01, 0.99)]
            _f(mb, [(p[0], p[1], p[2] + 0.012) for p in q], TRACK_L, (x, 0, 0))
        mb.ink = 1.0
        # Laufrollen, Treibrad, Leitrad / road wheels, sprocket, idler
        yo = sy * (hw + 0.012)
        for wx in np.linspace(-2.45, 2.45, 5):
            disc(mb, wx, yo, 0.42, 0.4, BODY_D, n=14, side=sy)
            disc(mb, wx, yo + sy * 0.015, 0.42, 0.29, BODY, n=12, side=sy)
            disc(mb, wx, yo + sy * 0.03, 0.42, 0.09, METAL, n=8, side=sy)
        for wx, r in ((3.05, 0.3), (-3.08, 0.32)):
            disc(mb, wx, yo, 0.66, r, METAL, n=10, side=sy)
            disc(mb, wx, yo + sy * 0.015, 0.66, r * 0.45, BODY_D, n=8, side=sy)
    # Wanne: schraeger Bug, schraege Seiten oben, abfallendes Heck / hull: sloped glacis, sloped upper sides, sloping rear
    hull = [(-3.28, 0.45), (2.6, 0.45), (3.42, 0.86), (1.65, 1.58), (-3.0, 1.58), (-3.36, 1.2)]
    prism(mb, hull, -(hw - tw + 0.02), hw - tw + 0.02, BODY, cols=[BODY_D, BODY_D, BODY_L, BODY, BODY_D, BODY_D])
    # obere Wanne ueber den Ketten (Kotfluegel) / upper hull over the tracks (fenders)
    for sy in (-1, 1):
        ya, yb = sorted((sy * (hw - tw), sy * (hw + 0.08)))
        prism(mb, [(-3.3, 0.98), (3.18, 0.98), (3.3, 1.06), (1.65, 1.6), (-3.0, 1.6), (-3.32, 1.1)], ya, yb, BODY, cols=[BODY_D, BODY_D, BODY_L, BODY, BODY_D, BODY_D])
    # Fahrerluke, Bugleuchte, Bug-MG / driver's hatch, headlight, bow machine gun
    mb.push(2.35, 0.55, 1.18)
    mb.cbox(0, 0, 0, 0.5, 0.55, 0.1, BODY_L)
    mb.pop()
    mb.ink = 0.5
    mb.tube((2.75, -0.62, 1.03), (3.15, -0.62, 0.95), 0.05, METAL, n=5)
    mb.ink = 1.0
    mb.cyl(2.95, 1.1, 1.08, 0.11, 0.1, c('paper100', 'yellow400', 0.3), n=8)
    # Heck: Zusatztanks liegend, Abschleppseil / rear: lying extra tanks, tow cable
    for sy in (-0.85, 0.85):
        mb.ink = 0.6
        mb.tube((-3.38, sy, 1.15), (-2.6, sy, 1.15), 0.26, BODY_D, n=10)
        mb.ink = 1.0
    mb.ink = 0.3
    for sy in (-1, 1):
        mb.tube((-2.4, sy * (hw + 0.1), 1.25), (1.4, sy * (hw + 0.1), 1.28), 0.035, METAL, n=4)
    mb.ink = 1.0
    # Turm: gegossen, sechskantig, nach oben verjuengt, Heckbuerzel / turret: cast, hexagonal, tapering, rear bustle
    tx, tz = 0.35, 1.58
    lo = [(1.32, 0.0), (0.62, 1.02), (-0.95, 1.08), (-1.45, 0.62), (-1.45, -0.62), (-0.95, -1.08), (0.62, -1.02)]
    hi = [(1.0, 0.0), (0.46, 0.8), (-0.85, 0.86), (-1.28, 0.5), (-1.28, -0.5), (-0.85, -0.86), (0.46, -0.8)]
    h = 0.78
    ctr = (tx, 0, tz + h * 0.5)
    for i in range(len(lo)):
        j = (i + 1) % len(lo)
        q = [(tx + lo[i][0], lo[i][1], tz), (tx + lo[j][0], lo[j][1], tz), (tx + hi[j][0], hi[j][1], tz + h), (tx + hi[i][0], hi[i][1], tz + h)]
        _f(mb, q, BODY if i not in (0, 6) else BODY_L, ctr)
        # rotes Band ringsum / red band around
        bl = 0.36
        q2 = [(tx + lo[i][0] + (hi[i][0] - lo[i][0]) * bl, lo[i][1] + (hi[i][1] - lo[i][1]) * bl, tz + h * bl),
              (tx + lo[j][0] + (hi[j][0] - lo[j][0]) * bl, lo[j][1] + (hi[j][1] - lo[j][1]) * bl, tz + h * bl),
              (tx + lo[j][0] + (hi[j][0] - lo[j][0]) * (bl + 0.16), lo[j][1] + (hi[j][1] - lo[j][1]) * (bl + 0.16), tz + h * (bl + 0.16)),
              (tx + lo[i][0] + (hi[i][0] - lo[i][0]) * (bl + 0.16), lo[i][1] + (hi[i][1] - lo[i][1]) * (bl + 0.16), tz + h * (bl + 0.16))]
        cq = Vector((0, 0, 0))
        for p in q2:
            cq += Vector(p)
        cq /= 4
        out = (cq - Vector(ctr)).normalized() * 0.012
        mb.ink = 0.0
        _f(mb, [tuple(Vector(p) + out) for p in q2], RED, ctr)
        mb.ink = 1.0
    _f(mb, [(tx + p[0], p[1], tz + h) for p in hi], BODY_L, ctr)
    # roter Stern auf beiden Turmseiten / a red star on both turret sides
    for sy in (-1, 1):
        star(mb, tx - 0.35, sy * 1.0, tz + 0.58, 0.17, RED, side=sy)
    # Kommandantenkuppel mit offener Luke, Kommandant in Lederhaube / commander's cupola with an open hatch, the commander in a leather helmet
    kx, ky = tx - 0.45, 0.42
    mb.cyl(kx, ky, tz + h, 0.32, 0.2, BODY_D, n=10)
    mb.push(kx - 0.36, ky, tz + h + 0.2, rot=0)
    _f(mb, [(0.0, -0.3, 0.0), (0.0, 0.3, 0.0), (-0.05, 0.3, 0.55), (-0.05, -0.3, 0.55)], BODY, (0.3, 0, 0.2))
    mb.pop()
    mb.revolve(kx, ky, [(0.2, tz + h + 0.2), (0.21, tz + h + 0.42), (0.17, tz + h + 0.58), (0.0, tz + h + 0.64)], c('char800', 'rust600', 0.35), n=8)
    mb.revolve(kx, ky, [(0.24, tz + h + 0.15), (0.26, tz + h + 0.3)], c('olive600', 'khaki500', 0.2), n=8)
    # Maske, Rohr, Muendung / mantlet, barrel, muzzle
    mx = tx + 1.12
    mb.push(mx, 0, tz + 0.42)
    mb.cbox(0.12, 0, -0.26, 0.42, 0.66, 0.5, BODY_D)
    mb.pop()
    mb.ink = 0.7
    mb.tube((mx + 0.3, 0, tz + 0.42), (mx + 1.6, 0, tz + 0.44), 0.13, BODY, n=8, r2=0.1)
    mb.tube((mx + 1.6, 0, tz + 0.44), (mx + 4.5, 0, tz + 0.49), 0.085, BODY, n=8)
    mb.tube((mx + 4.5, 0, tz + 0.49), (mx + 4.85, 0, tz + 0.5), 0.12, METAL, n=8)
    mb.ink = 1.0
    # Turmnummer in Weiss am Heckbuerzel / turret number in white on the bustle
    if number:
        for sy in (-1, 1):
            for k in range(2):
                xx = tx - 1.1 + k * 0.16
                _f(mb, [(xx, sy * 0.9, tz + 0.18), (xx + 0.09, sy * 0.92, tz + 0.18), (xx + 0.09, sy * 0.92, tz + 0.34), (xx, sy * 0.9, tz + 0.34)], 'paper50', (tx, 0, tz))
    # Antenne / antenna
    mb.ink = 0.15
    mb.tube((tx - 1.0, -0.55, tz + h), (tx - 1.35, -0.6, tz + h + 2.1), 0.012, METAL, n=3)
    mb.ink = 1.0


def build(shot, name, loc, heading_rad, mats, cam, number=1, ink=1.2, seed=1):
    """Panzer als eigenes Objekt (Tusche nach Entfernung zur Kamera) / the tank as an object of its own (ink by distance to the camera)"""
    import bpy
    mb = W.MeshB()
    tank(mb, np.random.default_rng(seed), number=number)
    ob = mb.build(shot, name, mats, ink=None)
    ob.location = Vector(loc)
    ob.rotation_euler = (0, 0, heading_rad)
    bpy.context.view_layer.update()
    W.add_ink(shot, ob, ink, cam)
    return ob
