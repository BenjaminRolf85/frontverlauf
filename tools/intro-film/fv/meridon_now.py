"""
Die Heimat Meridons heute fuer den Anime-Schnitt (Einstellungen E5a, E5b, E5c): die alte Hafenmetropole des
Filmanfangs (fv/meridon.py, A02) als Seemacht an einem goldenen Spaetnachmittag im Passat. Wo die Handelsschiffe lagen,
laeuft die Kriegsflotte aus: das Flaggschiff (Schlachtschiff mit Drillingstuermen, Dreibeinmast, Brueckennock), Zerstoerer
in Kiellinie, Kaperschiffe unter Segeln in den Farben der Liga, Landungsboote; am Kai die Werft mit Helling und
Portalkran, Kraene, die Geschuetzrohre verladen, Banner an der Bank, Sperrballone ueber der Stadt, Signalflaggen an allen
Rahen, Rauch aus den Schornsteinen, Kielwasser, Moewen. Die Schiffe sind Filmfassungen in wahrem Massstab (1 Einheit =
1 Meter): die Spielmodelle sind aus der Naehe Spielzeug.
The Meridon homeland today for the anime cut (shots E5a, E5b, E5c): the old harbour metropolis of the film's opening
(fv/meridon.py, A02) as a sea power on a golden late afternoon in the trade wind. Where the trade ships lay, the war
fleet sails out: the flagship (a battleship with triple turrets, tripod mast, bridge wing), destroyers in line ahead,
privateers under sail in the League's colours, landing boats; at the quay the shipyard with a slipway and a gantry
crane, cranes loading gun barrels, banners on the bank, barrage balloons above the city, signal flags on every yard,
smoke from the funnels, wakes, gulls. The ships are film versions at true scale (1 unit = 1 metre): the game's models
are toys when seen close.

Schichten fuer die Tiefe / depth layers: Nock mit Reling (scharf) - Nerezza - nahe Schiffe - Flotte in Kiellinie -
Kai, Bank, Terrassenstadt im Dunst - Huegel - gemalter Himmel mit Passatwolken. Farben nur aus Tokens (Tuerkis und
Orange der Liga, Elfenbein der Stadt, warmes Gold des Lichts); alles deterministisch.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

from . import anime as A
from . import arch as AR
from . import atmo as AT
from . import korvat as K
from . import leaders as LD
from . import lib as L
from . import meridon as M
from . import scenery as S
from . import troops as T
from . import world as W

MV = 3
c = A.cmix
SKY_SCALE = float(os.environ.get('FV_SKY', '1.0'))

# Farben der Flotte / the fleet's colours
HULL = c('meridonTeal', 'ink700', 0.6)
HULL_L = c('meridonTeal', 'smoke400', 0.45)
BOOT = c('red700', 'rust600', 0.4)
ORANGE = c('meridonOrange', 'yellow400', 0.12)
DECK = c('timber600', 'paper300', 0.55)
GREY = c('paper200', 'smoke400', 0.34)
GREY_L = c('paper100', 'smoke300', 0.3)
GREY_D = c('smoke400', 'meridonTeal', 0.3)
DARK = c('ink700', 'sky800', 0.4)
BRASS = c('brass400', 'yellow400', 0.2)
CANVAS = c('paper100', 'paper50', 0.4)
# Signalflaggen: (Grund, Zeichen) / signal flags: (field, mark)
SIGNALS = [('meridonOrange', 'paper50'), ('meridonTeal', 'yellow400'), ('paper50', 'red500'), ('yellow400', 'ink700'), ('red500', 'paper50'), ('blue600', 'paper50'), ('paper50', 'meridonTeal')]

# Deckshoehe und Nock des Flaggschiffs im Schiffsrahmen (Bug +x, Backbord +y) / deck height and bridge wing of the flagship in the ship's frame (bow +x, port +y)
FS_DECK = 8.0
WING_Z = 15.2
WING_X = (19.4, 22.0)                 # Laufsteg / gangway
PLAT_X = (17.8, 23.6)                 # Signalplattform am Ende / signal platform at the end
PLAT_Y = 14.0
WING_END = 17.4
BRIDGE_HALF = 6.2
RAIL_H = 0.95


def _dk(col, k):
    return np.clip(np.asarray(A.hexc(col) if isinstance(col, str) else col, np.float32) * k, 0, 1)


# ---------- Schiffsteile / ship parts ----------
def stripe(mb, st, col, z0=-1.0, z1=-0.45, k=1.004):
    """Farbstreifen entlang des Schanzkleids (unter der Deckskante) / a colour stripe along the bulwark (below the deck edge)"""
    for sy in (-1, 1):
        for i in range(len(st) - 1):
            (xa, ba, za, fa), (xb, bb, zb, fb) = st[i], st[i + 1]
            p = [(xa, sy * ba * fa * k, za + z0), (xb, sy * bb * fb * k, zb + z0), (xb, sy * bb * fb * k, zb + z1), (xa, sy * ba * fa * k, za + z1)]
            mb.face(p if sy < 0 else p[::-1], col)


def portholes(mb, R, st, z, x0, x1, step=3.0, lit=0.3, size=0.55):
    """Bullaugen entlang der Bordwand (leuchten nach Zufall) / portholes along the side (lit by chance)"""
    xs = [s[0] for s in st]
    bs = [s[1] * s[3] for s in st]
    for x in np.arange(x0, x1, step):
        b = float(np.interp(x, xs, bs)) * 0.985
        for sy in (-1, 1):
            yy = sy * (b + 0.06)
            pts = [(x, yy, z), (x + size, yy, z), (x + size, yy, z + size), (x, yy, z + size)]
            on = R.random() < lit
            mb.face(pts if sy < 0 else pts[::-1], 'window300' if on else DARK, emit=1.0 if on else 0.0)


def turret(mb, x, y, z, rot=0.0, size=1.0, guns=3, elev=5.0, col=None, barrel=None):
    """Geschuetzturm: Barbette, kantiges Turmhaus mit Entfernungsmesser-Ohren, Rohre mit Mantel / gun turret: barbette, an angular gun house with range-finder ears, sleeved barrels"""
    col = GREY if col is None else col
    barrel = barrel or 9.5
    mb.push(x, y, z, rot=rot, scale=size)
    mb.cyl(0, 0, -1.2, 3.6, 1.6, _dk(col, 0.86), n=14)
    # Turmhaus: vorn schraeg, hinten hoeher / gun house: sloped front, taller rear
    pts_lo = [(4.2, -2.9, 0.4), (4.2, 2.9, 0.4), (-3.4, 3.6, 0.4), (-3.4, -3.6, 0.4)]
    pts_hi = [(2.6, -2.5, 2.3), (2.6, 2.5, 2.3), (-3.2, 3.2, 2.7), (-3.2, -3.2, 2.7)]
    for i in range(4):
        j = (i + 1) % 4
        mb.face([pts_lo[i], pts_lo[j], pts_hi[j], pts_hi[i]], col if i != 0 else _dk(col, 0.92))
    mb.face(pts_hi, _dk(col, 1.08))
    for sy in (-1, 1):
        mb.cbox(-1.0, sy * 3.7, 1.2, 1.2, 0.9, 0.8, _dk(col, 0.9))
    e = math.radians(elev)
    for k in range(guns):
        yy = (k - (guns - 1) / 2) * 1.75
        a = Vector((3.4, yy, 1.35))
        d = Vector((math.cos(e), 0, math.sin(e)))
        mb.ink = 0.6
        mb.tube(a, a + d * 2.4, 0.52, _dk(col, 0.8), n=8, r2=0.4)
        mb.tube(a + d * 2.4, a + d * barrel, 0.3, DARK, n=8, r2=0.22)
        mb.tube(a + d * (barrel - 0.5), a + d * barrel, 0.29, _dk(col, 0.7), n=8)
        mb.ink = 1.0
    mb.pop()


def funnel(mb, x, z, h, rx=3.4, ry=2.6, band=ORANGE, body=None):
    """Schornstein: ovaler Mantel in der Schiffsfarbe, Band in Orange, schwarze Kappe, Dampfrohr / funnel: an oval casing in the ship's colour, an orange band, a black cap, a steam pipe"""
    body = HULL_L if body is None else body
    mb.push(x, 0, z, scale=(1.0, ry / rx, 1.0))
    mb.revolve(0, 0, [(rx * 1.08, 0.0), (rx * 1.08, 0.8), (rx, 0.8), (rx * 0.96, h * 0.62)], body, n=14, cap=False)
    mb.revolve(0, 0, [(rx * 0.975, h * 0.62), (rx * 0.965, h * 0.8)], band, n=14, cap=False)
    mb.revolve(0, 0, [(rx * 0.965, h * 0.8), (rx * 0.96, h), (rx * 0.8, h)], DARK, n=14)
    mb.pop()
    mb.ink = 0.4
    mb.tube((x + rx * 0.9, 0, z + h * 0.3), (x + rx * 0.9, 0, z + h * 1.06), 0.22, GREY_D, n=5)
    mb.ink = 1.0
    return (x - 0.4, 0.0, z + h)


def halyard(mb, a, b, n=7, seed=1, size=1.0, sag=0.0):
    """Flaggenleine mit bunten Signalflaggen zwischen a und b / a halyard with coloured signal flags between a and b"""
    a, b = Vector(a), Vector(b)
    mb.ink = 0.1
    mb.tube(a, b, 0.03 * size, DARK, n=3)
    mb.ink = 0.35
    d = b - a
    side = Vector((d.y, -d.x, 0.0))
    side = side.normalized() if side.length > 1e-4 else Vector((0, 1, 0))
    for i in range(n):
        u = (i + 0.8) / (n + 0.8)
        p = a + d * u + Vector((0, 0, -sag * math.sin(u * math.pi)))
        f, m = SIGNALS[(i * 3 + seed) % len(SIGNALS)]
        w, h = 1.25 * size, 0.95 * size
        q = [p, p + side * w, p + side * w + Vector((0, 0, -h)), p + Vector((0, 0, -h))]
        mb.face(q, f)
        mb.face(q[::-1], f)
        kind = (i + seed) % 3
        if kind == 0:
            q2 = [p + side * (w * 0.35) + Vector((0, 0, -0.02 * h)), p + side * (w * 0.65) + Vector((0, 0, -0.02 * h)), p + side * (w * 0.65) + Vector((0, 0, -0.98 * h)), p + side * (w * 0.35) + Vector((0, 0, -0.98 * h))]
        elif kind == 1:
            q2 = [p + side * (w * 0.02) + Vector((0, 0, -0.36 * h)), p + side * (w * 0.98) + Vector((0, 0, -0.36 * h)), p + side * (w * 0.98) + Vector((0, 0, -0.64 * h)), p + side * (w * 0.02) + Vector((0, 0, -0.64 * h))]
        else:
            q2 = [p + side * (w * 0.5) + Vector((0, 0, -0.14 * h)), p + side * (w * 0.84) + Vector((0, 0, -0.5 * h)), p + side * (w * 0.5) + Vector((0, 0, -0.86 * h)), p + side * (w * 0.16) + Vector((0, 0, -0.5 * h))]
        for sgn in (1, -1):
            off = Vector((-side.y, side.x, 0)) * (0.012 * sgn)
            qq = [v + off for v in q2]
            mb.face(qq if sgn > 0 else qq[::-1], m)
    mb.ink = 1.0


def rail(mb, a, b, h=1.08, post=1.3, top=BRASS, wires=1, dodger=None, size=1.0):
    """Reling von a nach b: Stuetzen, Handlauf, Durchzuege; dodger = Farbe eines Segeltuchkleids / a rail from a to b: stanchions, handrail, wires; dodger = colour of a canvas screen"""
    a, b = Vector(a), Vector(b)
    d = b - a
    n = max(1, int(round(d.length / post)))
    mb.ink = 0.5 * size
    for i in range(n + 1):
        p = a + d * (i / n)
        mb.tube(p, p + Vector((0, 0, h)), 0.022, GREY_D, n=5)
    mb.tube(a + Vector((0, 0, h)), b + Vector((0, 0, h)), 0.03, top, n=6)
    for k in range(wires):
        z = h * (k + 1) / (wires + 1)
        mb.ink = 0.2 * size
        mb.tube(a + Vector((0, 0, z)), b + Vector((0, 0, z)), 0.009, GREY_D, n=4)
    mb.ink = 1.0
    if dodger is not None:
        for i in range(n):
            p0, p1 = a + d * (i / n), a + d * ((i + 1) / n)
            q = [p0 + Vector((0, 0, 0.1)), p1 + Vector((0, 0, 0.1)), p1 + Vector((0, 0, h - 0.06)), p0 + Vector((0, 0, h - 0.06))]
            tone = _dk(dodger, 1.0 if i % 2 else 0.95)
            mb.face(q, tone)
            mb.face(q[::-1], _dk(tone, 0.9))
            for z0, z1, col in ((h - 0.22, h - 0.06, c('meridonTeal', 'ink700', 0.25)),):
                q2 = [p0 + Vector((0, 0, z0)), p1 + Vector((0, 0, z0)), p1 + Vector((0, 0, z1)), p0 + Vector((0, 0, z1))]
                n_ = (p1 - p0).cross(Vector((0, 0, 1))).normalized() * 0.006
                mb.face([v + n_ for v in q2], col)
                mb.face([v - n_ for v in q2][::-1], col)


def life_ring(mb, p, normal=(1, 0, 0), r=0.36):
    """Rettungsring in Orange und Weiss / a life ring in orange and white"""
    nrm = Vector(normal).normalized()
    u = nrm.cross(Vector((0, 0, 1))).normalized()
    v = nrm.cross(u)
    n = 16
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        col = ORANGE if (i // 4) % 2 == 0 else 'paper50'
        p0 = Vector(p) + (u * math.cos(a0) + v * math.sin(a0)) * r
        p1 = Vector(p) + (u * math.cos(a1) + v * math.sin(a1)) * r
        mb.ink = 0.6
        mb.tube(p0, p1, 0.075, col, n=6)
    mb.ink = 1.0


def bridge_wing(mb, side=-1):
    """
    Brueckennock des Flaggschiffs fuer die Nahsicht: ein schmaler Laufsteg vom Steuerhaus und an seinem Ende eine breitere
    Signalplattform frei ueber dem Wasser; Holzdeck mit Fugen und Messingkante, ringsum offene Reling mit Messinghandlauf
    (kein Segeltuchkleid: es verdeckte bei tiefer Kamera Meer und Stadt), Rettungsring, Peilkompass. side = -1
    Steuerbord (-y), +1 Backbord.
    The flagship's bridge wing for the close view: a narrow gangway from the wheelhouse and at its end a wider signal
    platform free above the water; a wooden deck with seams and a brass edge, open rails with a brass handrail all
    around (no canvas screen: with a low camera it hid sea and city), a life ring, a pelorus. side = -1 starboard (-y),
    +1 port.
    """
    x0, x1 = WING_X
    px0, px1 = PLAT_X
    y0, ym, y1 = side * BRIDGE_HALF, side * PLAT_Y, side * WING_END
    plank = c('timber600', 'paper300', 0.62)
    seam = _dk(plank, 0.62)

    def deck(xa, xb, ya, yb):
        ya, yb = min(ya, yb), max(ya, yb)
        mb.box(xa, ya, WING_Z - 0.22, xb, yb, WING_Z, GREY, top=plank, bottom=True)
        n = int(round((xb - xa) / 0.2))
        for k in range(1, n):
            xx = xa + (xb - xa) * k / n
            mb.face([(xx - 0.008, ya, WING_Z + 0.003), (xx + 0.008, ya, WING_Z + 0.003), (xx + 0.008, yb, WING_Z + 0.003), (xx - 0.008, yb, WING_Z + 0.003)], seam)
        for yy in np.arange(ya + 0.9, yb, 2.3):
            mb.face([(xa, yy - 0.006, WING_Z + 0.004), (xb, yy - 0.006, WING_Z + 0.004), (xb, yy + 0.006, WING_Z + 0.004), (xa, yy + 0.006, WING_Z + 0.004)], seam)
        mb.box(xa - 0.04, ya - 0.04, WING_Z - 0.06, xb + 0.04, yb + 0.04, WING_Z + 0.012, BRASS, sides='nsew', cap=False)

    deck(x0, x1, y0, ym)
    deck(px0, px1, ym, y1)
    # Streben unter der Nock / braces below the wing
    for xx in (x0 + 0.3, x1 - 0.3):
        mb.ink = 0.5
        mb.tube((xx, side * BRIDGE_HALF, WING_Z - 4.2), (xx, side * (PLAT_Y + 0.6), WING_Z - 0.22), 0.09, GREY_D, n=5)
        mb.ink = 1.0
    h = RAIL_H
    for xx in (x0 + 0.06, x1 - 0.06):
        rail(mb, (xx, y0, WING_Z), (xx, ym, WING_Z), h=h, wires=2)
    # die Plattform selbst bleibt zur See hin offen (nur eine niedrige Messingkante): bei tiefer Kamera schnitte jede
    # Reling quer durch Stadt und Flotte; Gelaender stehen nur an ihren Seiten
    # the platform itself stays open towards the sea (a low brass kerb only): with a low camera any rail would cut
    # across city and fleet; rails stand at its sides only
    rail(mb, (px0 + 0.06, ym, WING_Z), (px0 + 0.06, y1 - side * 1.1, WING_Z), h=h, wires=2, post=1.0)
    # die vordere Reling entfaellt: aus der Kamera vor der Nock schnitte sie der Admiralin durch die Beine
    # the forward rail is left out: from the camera forward of the wing it would cut across the admiral's legs
    ya, yb = min(ym, y1), max(ym, y1)
    for (ax, ay, bx, by) in ((px0, y1, px1, y1), (px0, ya, px0, yb), (px1, ya, px1, yb)):
        mb.ink = 0.6
        mb.tube((ax, ay, WING_Z + 0.07), (bx, by, WING_Z + 0.07), 0.035, BRASS, n=6)
        mb.ink = 1.0
    life_ring(mb, (px0 + 0.0, side * (PLAT_Y + 1.0), WING_Z + 0.5), normal=(1, 0, 0))
    # Peilkompass auf Saeule am achteren Rand des Laufstegs (Vordergrund der Heldeneinstellung)
    # a pelorus on a pedestal at the gangway's after edge (foreground of the hero shot)
    cx_, cy_ = x0 + 0.2, side * (PLAT_Y - 1.2)
    mb.revolve(cx_, cy_, [(0.2, WING_Z), (0.2, WING_Z + 0.05), (0.11, WING_Z + 0.14), (0.075, WING_Z + 0.5), (0.085, WING_Z + 0.92), (0.19, WING_Z + 0.98), (0.19, WING_Z + 1.1)], BRASS, n=12,
               colors=[BRASS, _dk(BRASS, 0.9), BRASS, _dk(BRASS, 0.92), BRASS, _dk(BRASS, 0.85)])
    mb.revolve(cx_, cy_, [(0.17, WING_Z + 1.1), (0.12, WING_Z + 1.2), (0.0, WING_Z + 1.24)], c('water300', 'paper50', 0.45), n=12)
    for a in (0.0, 90.0):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) * 0.2
        mb.ink = 0.5
        mb.tube(Vector((cx_, cy_, WING_Z + 1.27)) - d, Vector((cx_, cy_, WING_Z + 1.27)) + d, 0.012, DARK, n=4)
        mb.ink = 1.0


def flagship(mb, R, lit=0.2, wing=-1):
    """
    Das Flaggschiff: Schlachtschiff, 172 m. Rumpf in dunklem Tuerkis mit orangem Streifen, Teakdeck, zwei Drillingstuerme
    vorn (ueberhoeht), zwei achtern, Brueckenturm mit Nocken, Dreibeinmast mit Leitstand und Rah, zwei Schornsteine,
    Mittelartillerie, Boote, Grossmast mit Gaffel. Rueckgabe: Punkte (Schornsteine, Flaggen, Leinen).
    The flagship: a battleship, 172 m. Hull in dark teal with an orange stripe, teak deck, two triple turrets forward
    (superfiring), two aft, a bridge tower with wings, a tripod mast with a director top and a yard, two funnels,
    secondary battery, boats, a mainmast with a gaff. Returns points (funnels, flags, halyards).
    """
    ln, beam, dz = 172.0, 25.0, FS_DECK
    st = AR._hull(mb, ln, beam, dz, 1.4, HULL, BOOT, DECK, n=20, bow=1.5, stern=0.72, draft=1.6)
    stripe(mb, st, ORANGE, -1.25, -0.7)
    stripe(mb, st, GREY_L, -0.45, -0.02)
    portholes(mb, R, st, 4.4, -70.0, 66.0, 3.2, lit)
    portholes(mb, R, st, 2.2, -60.0, 50.0, 4.8, lit * 0.6)
    # Ankerklüse und Bugwappen / hawse pipe and bow crest
    # Aufbaudeck (Schutzdeck) mit Kasematten / shelter deck with casemates
    mb.dens = lit
    mb.box(-30.0, -9.6, dz, 30.0, 9.6, dz + 3.6, GREY, mat=S.MAT['slit'], bay=3.0, floor=3.6, uo=4, g0=0.6, g1=1.0, top=DECK)
    for sx in (-18.0, -6.0, 8.0):
        for sy in (-1, 1):
            turret(mb, sx, sy * 10.4, dz + 1.4, rot=90.0 * sy, size=0.42, guns=2, elev=8.0, barrel=8.0)
    # Tuerme / turrets
    turret(mb, 58.0, 0, dz + 1.2, rot=0.0, size=1.25, elev=4.0)
    mb.cyl(42.0, 0, dz, 5.6, 4.2, _dk(GREY, 0.86), n=16)
    turret(mb, 42.0, 0, dz + 5.4, rot=0.0, size=1.25, elev=7.0)
    mb.cyl(-44.0, 0, dz, 5.6, 4.2, _dk(GREY, 0.86), n=16)
    turret(mb, -44.0, 0, dz + 5.4, rot=180.0, size=1.25, elev=7.0)
    turret(mb, -60.0, 0, dz + 1.2, rot=180.0, size=1.25, elev=4.0)
    # Brueckenturm: Kommandostand, Brueckendeck mit Nocken, Steuerhaus, Peildeck / bridge tower: conning level, bridge deck with wings, wheelhouse, compass platform
    z1 = dz + 3.6
    mb.box(13.0, -7.0, z1, 29.0, 7.0, WING_Z - 0.22, GREY, mat=S.MAT['slit'], bay=2.6, floor=3.4, uo=9, g0=0.8, g1=1.0, top=DECK)
    mb.box(15.0, -BRIDGE_HALF, WING_Z, 26.5, BRIDGE_HALF, WING_Z + 3.0, GREY_L, mat=S.MAT['office'], bay=1.9, floor=3.0, uo=12, dens=0.25, top=_dk(GREY, 0.9))
    mb.box(14.6, -BRIDGE_HALF - 0.4, WING_Z + 3.0, 27.0, BRIDGE_HALF + 0.4, WING_Z + 3.25, _dk(GREY, 0.92), bottom=True)
    mb.box(17.0, -4.2, WING_Z + 3.25, 24.0, 4.2, WING_Z + 5.6, GREY, mat=S.MAT['slit'], bay=2.3, floor=2.4, uo=15, top=_dk(GREY, 0.9))
    # Entfernungsmesser / range finder
    mb.cyl(20.5, 0, WING_Z + 5.6, 1.5, 1.3, GREY_D, n=10)
    mb.ink = 0.5
    mb.tube((20.5, -5.2, WING_Z + 6.5), (20.5, 5.2, WING_Z + 6.5), 0.42, GREY, n=8)
    mb.ink = 1.0
    for sd in (-1, 1):
        if sd == wing:
            bridge_wing(mb, sd)
        else:
            mb.box(WING_X[0], min(sd * BRIDGE_HALF, sd * PLAT_Y), WING_Z - 0.22, WING_X[1], max(sd * BRIDGE_HALF, sd * PLAT_Y), WING_Z, GREY, top=DECK, bottom=True)
            mb.box(PLAT_X[0], min(sd * PLAT_Y, sd * WING_END), WING_Z - 0.22, PLAT_X[1], max(sd * PLAT_Y, sd * WING_END), WING_Z, GREY, top=DECK, bottom=True)
            rail(mb, (PLAT_X[1] - 0.06, sd * PLAT_Y, WING_Z), (PLAT_X[1] - 0.06, sd * WING_END, WING_Z), dodger=CANVAS, size=0.6)
            rail(mb, (PLAT_X[0] + 0.06, sd * PLAT_Y, WING_Z), (PLAT_X[0] + 0.06, sd * WING_END, WING_Z), dodger=CANVAS, size=0.6)
            rail(mb, (PLAT_X[0] + 0.06, sd * WING_END, WING_Z), (PLAT_X[1] - 0.06, sd * WING_END, WING_Z), dodger=CANVAS, size=0.6)
    # Dreibeinmast mit Leitstand, Rah und Flaggenleinen / tripod mast with a director top, a yard and halyards
    mx, top = 12.0, 46.0
    mb.ink = 0.5
    mb.tube((mx, 0, z1), (mx, 0, top), 0.62, GREY, n=8, r2=0.34)
    for sy in (-1, 1):
        mb.tube((mx - 9.0, sy * 5.0, z1), (mx, 0, 34.0), 0.4, GREY, n=6)
    mb.ink = 1.0
    mb.cyl(mx, 0, 33.4, 3.4, 0.5, GREY_D, n=12)
    mb.cyl(mx, 0, 33.9, 2.9, 2.8, GREY_L, n=12)
    mb.cyl(mx, 0, 36.7, 3.2, 0.4, _dk(GREY, 0.85), n=12)
    mb.ink = 0.4
    mb.tube((mx, -9.5, 40.0), (mx, 9.5, 40.0), 0.16, GREY_D, n=5)
    mb.ink = 1.0
    hal = []
    for k, sy in enumerate((-1, 1)):
        a, b = (mx, sy * 8.6, 39.8), (mx + 5.0, sy * 6.4, WING_Z + 3.4)
        halyard(mb, a, b, n=9, seed=3 + 4 * k, size=1.25)
        hal.append((a, b))
        a, b = (mx, sy * 4.4, 39.8), (mx + 4.0, sy * 3.6, WING_Z + 5.8)
        halyard(mb, a, b, n=7, seed=8 + 5 * k, size=1.25)
    # Schornsteine / funnels
    fz = z1
    f1 = funnel(mb, -2.0, fz, 17.5, 4.0, 3.0)
    f2 = funnel(mb, -17.0, fz, 16.0, 3.8, 2.9)
    # Bootsdeck, Boote in Davits, Luefter / boat deck, boats in davits, ventilators
    for bx in (-9.5, 5.5):
        for sy in (-1, 1):
            mb.push(bx, sy * 8.4, fz + 0.9)
            AR._hull(mb, 9.0, 2.6, 1.1, 0.25, 'paper50', c('paper200', 'smoke400', 0.3), c('timber600', 'paper300', 0.5), n=6, draft=0.5)
            mb.pop()
    for vx in (-24.0, -10.0, 4.0):
        for sy in (-1, 1):
            mb.revolve(vx, sy * 4.6, [(0.55, fz), (0.5, fz + 2.2), (0.9, fz + 2.5), (0.9, fz + 3.2)], GREY_L, n=8)
    # achterer Aufbau, Grossmast mit Gaffel / after structure, mainmast with a gaff
    mb.box(-36.0, -6.0, z1, -27.0, 6.0, z1 + 3.2, GREY, mat=S.MAT['slit'], bay=2.6, floor=3.2, uo=21, top=_dk(GREY, 0.9))
    mb.ink = 0.5
    mb.tube((-31.0, 0, z1 + 3.2), (-31.0, 0, 40.0), 0.42, GREY, n=7, r2=0.2)
    mb.tube((-31.0, 0, 31.0), (-38.5, 0, 36.0), 0.13, GREY_D, n=5)
    mb.tube((-31.0, -6.0, 33.0), (-31.0, 6.0, 33.0), 0.12, GREY_D, n=5)
    mb.ink = 1.0
    halyard(mb, (-31.0, -5.4, 32.9), (-29.0, -5.6, z1 + 3.4), n=6, seed=2, size=1.2)
    # Bugflaggenstock, Reling am Bug, Ankerkette / jack staff, rail at the bow, anchor chain
    mb.ink = 0.3
    mb.tube((ln * 0.5 - 2.0, 0, dz + 1.6), (ln * 0.5 - 2.0, 0, dz + 8.5), 0.1, GREY_L, n=4)
    mb.ink = 1.0
    return {'funnels': [f1, f2], 'ensign': (-38.5, 0.0, 36.0), 'jack': (ln * 0.5 - 2.0, 0.0, dz + 8.5), 'deck': dz, 'length': ln, 'beam': beam, 'st': st}


def destroyer(mb, R, lit=0.2, length=112.0):
    """Zerstoerer: schlanker Rumpf mit erhoehter Back, zwei Schornsteine, vier Einzelgeschuetze mit Schilden, Torpedorohre, Mast mit Flaggen / destroyer"""
    ln, beam, dz = length, 11.0, 4.4
    st = AR._hull(mb, ln, beam, dz, 1.6, HULL, BOOT, DECK, n=16, bow=1.4, stern=0.6, draft=1.2)
    stripe(mb, st, ORANGE, -0.95, -0.55)
    portholes(mb, R, st, 2.4, -ln * 0.36, ln * 0.4, 3.4, lit, size=0.45)
    # Back / forecastle
    mb.box(ln * 0.16, -beam * 0.36, dz, ln * 0.4, beam * 0.36, dz + 0.5, _dk(HULL, 1.05), top=DECK)
    for gx, gz, rot in ((ln * 0.36, dz + 0.5, 0.0), (ln * 0.26, dz + 2.6, 0.0), (-ln * 0.3, dz + 2.0, 180.0), (-ln * 0.4, dz, 180.0)):
        if gz > dz + 1.0:
            mb.cbox(gx, 0, dz, 4.4, 4.4, gz - dz, GREY, top=DECK)
        turret(mb, gx, 0, gz + 0.5, rot=rot, size=0.5, guns=1, elev=6.0, barrel=9.0)
    # Bruecke / bridge
    mb.dens = lit
    mb.box(ln * 0.1, -beam * 0.34, dz, ln * 0.2, beam * 0.34, dz + 2.8, GREY, mat=S.MAT['slit'], bay=2.4, floor=2.8, uo=5, top=DECK)
    mb.box(ln * 0.115, -beam * 0.3, dz + 2.8, ln * 0.185, beam * 0.3, dz + 5.4, GREY_L, mat=S.MAT['office'], bay=1.7, floor=2.6, uo=7, dens=0.3, top=_dk(GREY, 0.9))
    mb.box(ln * 0.1, -beam * 0.5, dz + 2.7, ln * 0.14, beam * 0.5, dz + 2.86, GREY, bottom=True)
    mx = ln * 0.09
    mb.ink = 0.4
    mb.tube((mx, 0, dz + 2.8), (mx, 0, dz + 22.0), 0.26, GREY, n=6, r2=0.12)
    mb.tube((mx, -4.4, dz + 16.0), (mx, 4.4, dz + 16.0), 0.09, GREY_D, n=4)
    mb.ink = 1.0
    mb.cyl(mx, 0, dz + 12.5, 1.1, 1.3, GREY_L, n=8)
    for k, sy in enumerate((-1, 1)):
        halyard(mb, (mx, sy * 4.0, dz + 15.9), (mx + 3.0, sy * 3.2, dz + 5.6), n=6, seed=1 + 3 * k, size=0.95)
    f1 = funnel(mb, -ln * 0.02, dz, 9.6, 2.2, 1.7)
    f2 = funnel(mb, -ln * 0.14, dz, 8.8, 2.1, 1.6)
    # Torpedorohre, Boote / torpedo tubes, boats
    for tx in (-ln * 0.075, -ln * 0.215):
        mb.cyl(tx, 0, dz, 1.6, 0.7, GREY_D, n=8)
        mb.ink = 0.4
        for sy in (-0.7, 0.0, 0.7):
            mb.tube((tx - 3.4, sy, dz + 1.2), (tx + 3.4, sy, dz + 1.2), 0.3, GREY, n=6)
        mb.ink = 1.0
    mb.ink = 0.3
    mb.tube((-ln * 0.47, 0, dz), (-ln * 0.48, 0, dz + 6.0), 0.08, GREY_L, n=4)
    mb.ink = 1.0
    return {'funnels': [f1, f2], 'ensign': (-ln * 0.48, 0.0, dz + 6.0), 'deck': dz, 'length': ln, 'beam': beam}


def privateer(mb, R, pal, length=54.0):
    """Kaperschiff: Segler der Liga, Rumpf tuerkis mit Stueckpforten, Segel in Elfenbein und Orange / privateer: a League sailing ship, teal hull with gun ports, sails in ivory and orange"""
    sail = c('sail', 'paper50', 0.5) if R.random() < 0.6 else c('meridonOrange', 'paper100', 0.42)
    info = AR.sailship(mb, R, pal, length=length, beam=length * 0.2, masts=3, lit=0.3, sail_col=sail)
    # Stueckpforten als Band mit dunklen Luken / gun ports as a band with dark lids
    for sy in (-1, 1):
        yy = sy * (length * 0.1 + 0.07)
        pts = [(-length * 0.34, yy, 2.0), (length * 0.26, yy, 2.0), (length * 0.26, yy, 2.9), (-length * 0.34, yy, 2.9)]
        mb.face(pts if sy < 0 else pts[::-1], c('meridonTeal', 'ink700', 0.3))
        for gx in np.arange(-length * 0.3, length * 0.24, 4.2):
            q = [(gx, yy * 1.01, 2.15), (gx + 1.1, yy * 1.01, 2.15), (gx + 1.1, yy * 1.01, 2.8), (gx, yy * 1.01, 2.8)]
            mb.face(q if sy < 0 else q[::-1], DARK)
    return {'tops': info['tops'], 'deck': 3.6, 'length': length, 'beam': length * 0.2, 'funnels': []}


def landing_boat(mb, R, length=17.0):
    """
    Landungsboot: kastenfoermiger Rumpf mit hohen Seitenwaenden und schraeger Bugrampe, Steuerstand achtern mit Flagge;
    ueber dem Schanzkleid nur die Helme der Marineinfanterie in Reihen, einzelne Gewehrlaeufe und ein Offizier am Bug.
    Landing boat: a box hull with high sides and a sloped bow ramp, a steering position aft with a flag; above the
    bulwark only the marines' helmets in rows, a few rifle barrels and an officer at the bow.
    """
    beam = length * 0.3
    hb = beam / 2
    side = c('meridonTeal', 'smoke400', 0.35)
    side_d = _dk(side, 0.82)
    z0, z1 = -0.6, 2.3
    # Rumpf als Kasten mit eingezogenem Boden / the hull as a box with a drawn-in bottom
    x0, x1 = -length * 0.5, length * 0.36
    for sy in (-1, 1):
        q = [(x0, sy * hb, z0 + 0.4), (x1, sy * hb, z0 + 0.4), (x1, sy * hb, z1), (x0, sy * hb, z1)]
        mb.face(q if sy < 0 else q[::-1], side)
        q = [(x0, sy * hb * 0.8, z0), (x1, sy * hb * 0.8, z0), (x1, sy * hb, z0 + 0.4), (x0, sy * hb, z0 + 0.4)]
        mb.face(q if sy < 0 else q[::-1], BOOT)
        # Scheuerleiste und Nummer / rubbing strake and number
        q = [(x0, sy * (hb + 0.02), z1 - 0.32), (x1, sy * (hb + 0.02), z1 - 0.32), (x1, sy * (hb + 0.02), z1 - 0.12), (x0, sy * (hb + 0.02), z1 - 0.12)]
        mb.face(q if sy < 0 else q[::-1], ORANGE)
    mb.face([(x0, -hb, z0 + 0.4), (x0, hb, z0 + 0.4), (x0, hb, z1), (x0, -hb, z1)][::-1], side_d)
    # Bugrampe: schraeg nach vorn geneigt / bow ramp: sloped forward
    r0, r1 = x1, x1 + 1.5
    mb.face([(r0, -hb, z0 + 0.4), (r1, -hb * 0.96, z1 + 0.1), (r1, hb * 0.96, z1 + 0.1), (r0, hb, z0 + 0.4)], side_d)
    for sy in (-1, 1):
        q = [(r0, sy * hb, z0 + 0.4), (r1, sy * hb * 0.96, z1 + 0.1), (x1, sy * hb, z1)]
        mb.face(q if sy < 0 else q[::-1], side)
    mb.face([(x0, -hb, z1), (x1, -hb, z1), (x1, -hb + 0.25, z1), (x0, -hb + 0.25, z1)], _dk(side, 1.1))
    mb.face([(x0, hb - 0.25, z1), (x1, hb - 0.25, z1), (x1, hb, z1), (x0, hb, z1)], _dk(side, 1.1))
    # Deck im Inneren (dunkel) / the deck inside (dark)
    mb.face([(x0, -hb + 0.25, z1 - 1.0), (x1, -hb + 0.25, z1 - 1.0), (x1, hb - 0.25, z1 - 1.0), (x0, hb - 0.25, z1 - 1.0)], c('ink700', 'meridonTeal', 0.25))
    # Marineinfanterie: Helme in Reihen, Gewehrlaeufe / marines: helmets in rows, rifle barrels
    helm = c('smoke400', 'meridonTeal', 0.45)
    for row, yy in enumerate(np.linspace(-hb + 0.75, hb - 0.75, 4)):
        for i in range(7):
            x = x0 + 4.2 + i * 1.12 + R.uniform(-0.12, 0.12)
            zz = z1 - 0.08 + R.uniform(-0.05, 0.08)
            mb.revolve(x, yy, [(0.27, zz), (0.27, zz + 0.1), (0.2, zz + 0.26), (0.0, zz + 0.32)], helm, n=7)
            mb.revolve(x, yy, [(0.34, zz), (0.34, zz + 0.04)], _dk(helm, 0.75), n=7)
            if R.random() < 0.35:
                mb.ink = 0.2
                mb.tube((x - 0.15, yy + 0.2, zz - 0.3), (x - 0.2, yy + 0.24, zz + 0.95), 0.03, DARK, n=3)
                mb.ink = 1.0
    # Steuerstand achtern mit Flaggenstock / steering position aft with a flag staff
    mb.box(x0 + 0.3, -hb * 0.55, z1, x0 + 2.6, hb * 0.55, z1 + 1.5, GREY_L, top=DARK)
    mb.face([(x0 + 2.62, -hb * 0.45, z1 + 0.8), (x0 + 2.62, hb * 0.45, z1 + 0.8), (x0 + 2.62, hb * 0.45, z1 + 1.3), (x0 + 2.62, -hb * 0.45, z1 + 1.3)], c('sky800', 'water300', 0.4))
    mb.ink = 0.3
    mb.tube((x0 + 0.8, 0, z1 + 1.5), (x0 + 0.8, 0, z1 + 4.4), 0.05, GREY_D, n=4)
    mb.ink = 1.0
    return {'deck': z1, 'length': length * 1.1, 'beam': beam, 'funnels': [], 'ensign': (x0 + 0.8, 0.0, z1 + 4.4)}


def buoy(mb, x, y, z=0.0):
    """Fahrwassertonne: Spiere in Orange und Weiss mit Toppzeichen und Laterne / channel buoy: a spar in orange and white with a top mark and a lantern"""
    prof = [(1.5, -0.6), (1.6, 0.5), (1.2, 1.3), (0.5, 1.6)]
    mb.revolve(x, y, prof, ORANGE, n=14, colors=[BOOT, ORANGE, 'paper50'])
    mb.cbox(x, y, z + 1.6, 1.1, 1.1, 1.4, 'paper50', top=ORANGE)
    for k in range(3):
        mb.cbox(x, y, z + 3.0 + k * 0.9, 0.9 - k * 0.12, 0.9 - k * 0.12, 0.45, ORANGE if k % 2 == 0 else 'paper50')
    mb.ink = 0.5
    mb.tube((x, y, z + 5.7), (x, y, z + 6.8), 0.06, DARK, n=4)
    mb.ink = 1.0
    mb.revolve(x, y, [(0.42, z + 6.8), (0.42, z + 6.88), (0.0, z + 7.5)], 'meridonTeal', n=8)
    mb.cyl(x, y, z + 5.4, 0.26, 0.3, c('flash100', 'yellow400', 0.4), n=8, emit=0.6)
    return (x, y, z + 7.5)


def balloon(mb, x, y, z, size=1.0, rot=0.0):
    """Sperrballon: silbriger Koerper mit drei Flossen, Halteseil / barrage balloon: a silvery body with three fins, a tether"""
    col = c('smoke300', 'meridonTeal', 0.25)
    mb.push(x, y, z, rot=rot, scale=size)
    prof = [(0.0, -11.0), (2.6, -9.0), (4.4, -4.0), (4.8, 1.0), (4.0, 6.0), (2.2, 9.5), (0.0, 11.0)]
    # Drehkoerper liegend: Achse entlang x / a lying solid of revolution: axis along x
    n = 12
    for j in range(len(prof) - 1):
        (r0, a0), (r1, a1) = prof[j], prof[j + 1]
        for i in range(n):
            t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            q = [(a0, math.cos(t0) * r0, math.sin(t0) * r0), (a0, math.cos(t1) * r0, math.sin(t1) * r0), (a1, math.cos(t1) * r1, math.sin(t1) * r1), (a1, math.cos(t0) * r1, math.sin(t0) * r1)]
            if r0 < 1e-6:
                q = [q[0], q[2], q[3]]
            elif r1 < 1e-6:
                q = q[:3]
            mb.face(q[::-1], _dk(col, 1.0 if (i // 2) % 2 else 0.94), smooth=True)
    for ang in (90, 210, 330):
        a = math.radians(ang)
        d = Vector((0, math.cos(a), math.sin(a)))
        q = [Vector((-6.0, 0, 0)) + d * 3.2, Vector((-11.5, 0, 0)) + d * 1.4, Vector((-12.5, 0, 0)) + d * 5.6, Vector((-8.0, 0, 0)) + d * 6.2]
        mb.face(q, c('meridonOrange', 'paper200', 0.3))
        mb.face(q[::-1], c('meridonOrange', 'paper200', 0.3))
    mb.pop()
    mb.ink = 0.12
    mb.tube((x, y, z - 4.6 * size), (x + 14.0, y - 6.0, 0.0), 0.12, DARK, n=3)
    mb.ink = 1.0


# ---------- Himmel, Licht / sky, light ----------
def sky(shot, cam, name='sky_meridon_now', turn=0.0, az=(-58.0, 58.0)):
    """Passathimmel am Spaetnachmittag: unten warmes Gold, darueber Tuerkis bis tiefes Blaugruen, Kumulustuerme mit Goldkante, Zuege kleiner Wolken / the trade-wind sky in the late afternoon"""
    w = int(5632 * SKY_SCALE)
    span = az[1] - az[0]
    el = (-8.0, 38.0)
    asp = (math.tan(math.radians(el[1])) - math.tan(math.radians(el[0]))) / math.radians(span)
    cl = (c('teal500', 'smoke400', 0.5), c('sunDusk', 'paper50', 0.45), c('paper50', 'yellow400', 0.12), c('flash100', 'yellow400', 0.3))
    bands = [
        {'el': 17.0, 'az': (-70, 70), 'n': 12, 'len': (6, 16), 'thick': (1.0, 2.2), 'jitter': 2.2, 'seed': 4, 'rim': 1.6,
         'cols': (c('teal500', 'smoke300', 0.55), c('paper50', 'sunDusk', 0.25), c('flash100', 'paper50', 0.4)), 'split': -0.1},
        {'el': 27.0, 'az': (-70, 70), 'n': 9, 'len': (10, 24), 'thick': (1.4, 3.0), 'jitter': 3.0, 'seed': 9, 'rim': 1.6,
         'cols': (c('teal500', 'smoke300', 0.45), c('paper50', 'sunDusk', 0.2), c('flash100', 'paper50', 0.4)), 'split': 0.0},
        # Passatzuege hoch oben, damit der obere Bildteil nicht leer bleibt / trade-wind streaks high up, so the upper picture does not stay empty
        {'el': 21.5, 'az': (-70, 70), 'n': 8, 'len': (14, 30), 'thick': (1.6, 3.4), 'jitter': 3.5, 'seed': 27, 'rim': 1.8,
         'cols': (c('teal500', 'water700', 0.3), c('paper50', 'teal500', 0.25), c('flash100', 'paper50', 0.3)), 'split': 0.1},
    ]

    def ridge(a, prof):
        # ueber dem offenen Meer (links) kein Gebirge / no mountains over the open sea (left)
        return prof - 6.0 * np.clip((-40.0 - a) / 12.0, 0, 1)
    out = AT.sky(shot, '%s_k%d' % (name, MV), (cam[0], cam[1], 0.0), radius=6000.0, bands=bands, w=w, h=int(w * asp), az=az, el=el, sun=(-72.0, 30.0), glow=None, seed=13,
                 grad=[(-8, c('yellow400', 'paper50', 0.55)), (0.0, c('paper50', 'yellow400', 0.3)), (2.5, c('paper50', 'water100', 0.45)), (7.0, c('water100', 'teal500', 0.3)),
                       (14.0, c('teal500', 'water300', 0.45)), (24.0, c('teal500', 'water700', 0.4)), (38.0, c('water700', 'sky700', 0.35))],
                 clouds=[{'at': (-28, 3.0), 'w': 40, 'h': 9.5, 'size': 2.4, 'tone': 0.5, 'peak': 1.3}, {'at': (22, 2.6), 'w': 34, 'h': 7.0, 'size': 2.2, 'tone': 0.3, 'peak': 1.5},
                         {'at': (50, 3.0), 'w': 26, 'h': 11.0, 'size': 2.6, 'tone': 0.6, 'peak': 1.2}, {'at': (-2, 2.0), 'w': 30, 'h': 4.0, 'size': 1.6, 'tone': -0.3, 'peak': 1.8}],
                 cloud_cols=cl,
                 land=[{'el': 0.6, 'amp': 2.4, 'waves': 4, 'seed': 5, 'col': c('water100', 'teal500', 0.42), 'rim': c('paper50', 'yellow400', 0.3), 'shape': ridge},
                       {'el': 0.2, 'amp': 1.4, 'waves': 7, 'seed': 8, 'col': c('teal500', 'water100', 0.42), 'rim': c('paper50', 'yellow400', 0.25), 'shape': ridge}])
    out[0].rotation_euler = (0, 0, -math.radians(turn))
    return out


def lights(shot, az=-118.0, el=30.0):
    """
    Licht des Spaetnachmittags: Schatten kuehles Blaugrau, Mitte warmes Elfenbein, Licht goldenes Weiss; die Sonne steht
    im Suedwesten (links hinter der Kamera, die nach Norden blickt). / late afternoon light: shadow a cool blue-grey,
    mid a warm ivory, light a golden white; the sun stands in the south-west (left behind a camera looking north).
    """
    shot.toon.set_light(LD.lin('sky700', 'paper200', 0.62, 0.98), LD.lin('paper100', 'meridonOrange', 0.13, 0.98), LD.lin('paper50', 'yellow400', 0.14))
    rot, sdir = A.sun_rot(az, el)
    shot.sunlight(rot=tuple(rot))
    L.sky(shot, [(-1, 'water100'), (1, 'teal500')])
    return sdir


def finish(shot, sdir, haze=(260.0, 900.0, 0.82), rim_width=0.34):
    """Nach dem Aufbau: heller Seedunst, Randlicht der Sonne, Bodenlicht vom Wasser / after the build: light sea haze, the sun's rim light, bounce from the water"""
    W.haze(shot, c(c('paper50', 'water100', 0.5), 'yellow400', 0.1), start=haze[0], dist=haze[1], amount=haze[2], hfloor=0.55, hscale=110.0)
    A.rim_units(shot, sdir, c('paper50', 'yellow400', 0.3), width=rim_width)
    K.bounce_units(shot, c('meridonTeal', 'paper100', 0.5), 0.2)


def water(shot, cam, sun_az=None):
    """Das Hafenbecken am Nachmittag: tiefes Tuerkis vorn, heller Spiegel des Himmels hinten, goldene Lichter / the basin in the afternoon: deep teal in front, the sky's light mirror behind, golden glints"""
    return S.Water(shot, (-6000, -3600, 6000, 2600), cam, near=c('meridonTeal', 'water900', 0.5), mid=c('meridonTeal', 'water500', 0.4), far=c('water100', 'paper50', 0.45),
                   hi=c('flash100', 'paper50', 0.4), lo=c('water900', 'sky800', 0.3), sun_az=sun_az, sun_col='flash100', sun_width=7.0, sun_gain=2.0, far_dist=1300.0,
                   alpha=(0.9, 0.62), dash=(0.34, 0.44), hi_thr=(0.7, 0.56), calm=0.36, name='water_now')


# ---------- der Ort / the place ----------
class Ship:
    """Ein Schiff der Flotte als Objekt: faehrt, stampft leicht, zieht Kielwasser und Rauch, traegt Flaggen / a ship of the fleet as an object: it sails, pitches a little, trails a wake and smoke, carries flags"""

    def __init__(self, shot, cam, name, builder, mats, loc, heading, speed=0.0, ink=1.2, bob=0.12, seed=1, wake=None, smoke=None, flag=5.0, wind=None):
        self.shot = shot
        R = np.random.default_rng(seed)
        mb = W.MeshB()
        self.info = builder(mb, R)
        self.ob = mb.build(shot, name, mats, ink=None)
        self.loc, self.heading, self.speed, self.bob, self.ph = Vector(loc), heading, speed, bob, seed * 1.7
        a = math.radians(heading)
        self.fwd = Vector((math.sin(a), math.cos(a), 0.0))
        self.ob.location = self.loc
        self.ob.rotation_euler = (0, 0, math.atan2(self.fwd.y, self.fwd.x))
        bpy.context.view_layer.update()
        W.add_ink(shot, self.ob, ink, cam)
        self.objs = [self.ob]
        ln, beam = self.info['length'], self.info['beam']
        if wake is None:
            wake = speed > 0.5
        if wake:
            wm = W.MeshB()
            S.wake(wm, ln * 1.5, beam * 1.25, 'foam', 0, alpha=0.7)
            # Bugwelle: zwei kurze Keile am Bug / bow wave: two short wedges at the bow
            wm.push(ln * 0.94, 0, 0)
            S.wake(wm, ln * 0.5, beam * 0.75, 'foam', 0, alpha=0.6, z=0.14)
            wm.pop()
            wk = wm.build(shot, name + '_wake', [W.sprite_mat('wake_now', attr_col=True)], weld=False, shadow=False)
            wk.parent = self.ob
            wk.location = (-ln * 0.47, 0, 0)
        self.trails = []
        if smoke is not None:
            for k, fp in enumerate(self.info.get('funnels', [])):
                # Fahrtwind plus Passat: der Rauch zieht achteraus / headwind plus trade wind: the smoke streams astern
                wd = wind if wind is not None else (22.0, 7.0)
                tr = AT.Trail(shot, '%s_smoke%d' % (name, k), smoke, n=11, size=(0.11 * beam, 0.62 * beam), wind=wd, rise=20.0 + 3.0 * k, life=11.0, alpha=0.9, seed=seed * 3 + k, fade=0.9)
                self.trails.append((tr, fp))
        self.flag = None
        fp = self.info.get('ensign')
        if fp is not None and flag:
            self.flag = AT.Flag(shot, (0, 0, 0), flag, flag * 0.6, 'meridonTeal', stripe=('meridonOrange', lambda u, v: 0.34 < v < 0.67), wind=(0.9, 0.42), seed=seed + 2, unit=True)
            self.flag_at = fp
        self.update(0.0)

    def world(self, p):
        return self.ob.matrix_world @ Vector(p)

    def update(self, t):
        p = self.loc + self.fwd * (self.speed * t)
        self.ob.location = (p.x, p.y, math.sin(t * 0.8 + self.ph) * self.bob)
        self.ob.rotation_euler = (math.sin(t * 0.6 + self.ph) * 0.01 * (self.bob > 0), math.sin(t * 0.47 + self.ph * 2) * 0.006 * (self.bob > 0), math.atan2(self.fwd.y, self.fwd.x))

    def follow(self, t):
        """Nach view_layer.update(): Rauch und Flaggen an ihre Punkte / after view_layer.update(): smoke and flags to their points"""
        for tr, fp in self.trails:
            tr.origin = np.array(self.world(fp))
            tr.update(t + 30.0)
        if self.flag is not None:
            self.flag.loc = self.world(self.flag_at)
            self.flag.update(t)


class MeridonNow:
    """
    Meridon heute, fuer eine Kamera gebaut: die Stadt aus fv/meridon.py im Tageslicht (ohne Handelsschiffe, Laternen
    aus), dazu Werft, Geschuetzkraene, Banner, Sperrballone und die Flotte. fleet = Liste von Schiffen (siehe FLEET);
    update(t) bewegt alles.
    Meridon today, built for one camera: the city of fv/meridon.py in daylight (no trade ships, lamps off), plus the
    shipyard, gun cranes, banners, barrage balloons and the fleet. fleet = list of ships (see FLEET); update(t) moves
    everything.
    """

    def __init__(self, shot, cam, fleet=None, ink=1.3, far=True, sun_az=None, banks=True, gulls=True, wing=-1, lit=0.07, balloons=True):
        self.s, self.cam = shot, tuple(cam)
        try:
            bpy.context.preferences.system.anisotropic_filter = os.environ.get('FV_ANISO', 'FILTER_16')
        except Exception:
            pass
        glass = c('water700', 'sky700', 0.4)
        self.city = M.Meridon(shot, cam, lit=lit, ink=ink, far=far, ships=False, people=False, glass=glass, nexus_beam=0.0, nexus_lit=0.06, mirror=True)
        # Tag: die Lichthoefe der Laternen bleiben aus (auch im Spiegelbild) / day: the lamps' halos stay off (in the mirror image too)
        for ob, o2, _S in self.city.pairs:
            if ob == self.city.ob_lights:
                o2.hide_render = True
        self.city.ob_lights.hide_render = True
        # NEXUS auf dem Kamm: im Tageslicht verschwinden die dunklen Scheiben im Dunst und nur die leuchtenden Felder
        # schweben als Quadrate am Himmel; heute steht dort nichts mehr. / NEXUS on the ridge: in daylight the dark slabs
        # vanish in the haze and only the lit panes float as squares in the sky; today nothing stands there any more.
        for ob, o2, _S in self.city.pairs:
            if ob == getattr(self.city, 'ob_nexus', None):
                o2.hide_render = True
        if getattr(self.city, 'ob_nexus', None) is not None:
            self.city.ob_nexus.hide_render = True
        self.mats = self.city.mats
        self.pal = self.city.pal
        self.live, self.ships = [], []
        self._yard(ink)
        self.smoke = AT.puff_atlas('now_smoke_k%d' % MV, (3, 8, 14, 21), c('smoke400', 'meridonTeal', 0.25), c('paper100', 'smoke300', 0.35), rim=c('paper50', 'yellow400', 0.25), flat_base=False, size=(256, 192), n=7)
        self.wing = wing
        for spec in (fleet if fleet is not None else FLEET):
            self._ship(spec, ink)
        bpy.context.view_layer.update()
        self.pairs = S.mirror(shot, [sh.ob for sh in self.ships] + self.extra, stretch=1.35)
        self.water = water(shot, cam, sun_az)
        if banks:
            for k, (y, z1, a) in enumerate(((214, 52, 0.08), (452, 104, 0.13), (900, 200, 0.24))):
                AT.haze_bank(shot, (-1500, y), (1500, y), M.height(0, y) - 4, z1, c(c('paper50', 'water100', 0.5), 'yellow400', 0.12), alpha=a, name='now_bank%d' % k)
        if gulls:
            g = c('paper50', 'white', 0.5)
            self.live.append(AT.Birds(shot, 'now_gulls', 14, (cam[0] - 30.0, cam[1] + 120.0, cam[2] + 16.0), 60.0, g, size=(0.9, 1.4), speed=11.0, seed=3, spread_z=10.0))
            self.live.append(AT.Birds(shot, 'now_gulls2', 22, (cam[0] + 60.0, cam[1] + 320.0, cam[2] + 30.0), 90.0, g, size=(1.1, 1.8), speed=10.0, seed=5, spread_z=16.0))
        self.update(0.0)

    def _ship(self, spec, ink):
        kind, name, loc, heading, speed = spec[:5]
        opt = spec[5] if len(spec) > 5 else {}
        if kind == 'flagship':
            sh = Ship(self.s, self.cam, name, lambda mb, R: flagship(mb, R, wing=self.wing), self.mats, loc, heading, speed, ink=opt.get('ink', ink), bob=opt.get('bob', 0.05), seed=3, smoke=self.smoke, flag=opt.get('flag', 9.0),
                      wake=opt.get('wake'), wind=opt.get('wind'))
        elif kind == 'destroyer':
            sh = Ship(self.s, self.cam, name, destroyer, self.mats, loc, heading, speed, ink=ink, bob=0.14, seed=5 + len(self.ships), smoke=self.smoke, flag=5.0)
        elif kind == 'privateer':
            sh = Ship(self.s, self.cam, name, lambda mb, R: privateer(mb, R, self.pal, length=opt.get('length', 54.0)), self.mats, loc, heading, speed, ink=ink, bob=0.24, seed=9 + len(self.ships), flag=0)
            # Segel werfen keinen Schatten: sonst zerfallen sie in gezackte Flecken (Segel beschatten Segel)
            # sails cast no shadow: otherwise they break into jagged patches (sails shading sails)
            sh.ob.visible_shadow = False
        else:
            sh = Ship(self.s, self.cam, name, landing_boat, self.mats, loc, heading, speed, ink=ink * 0.8, bob=0.22, seed=13 + len(self.ships), flag=2.2)
        self.ships.append(sh)
        return sh

    def _yard(self, ink):
        """Werft am Ostpier, Geschuetzkraene am Kai, Banner an der Bank, Sperrballone, Kuestenbatterie auf der Bastion / shipyard at the east pier, gun cranes at the quay, banners on the bank, barrage balloons, a coastal battery on the bastion"""
        mb = W.MeshB()
        pal = self.pal
        R = np.random.default_rng(31)
        qz = M.QUAY_Z
        # Helling am Westkai mit Rumpf im Bau unter einem Portalkran / a slipway at the west quay with a hull under construction below a gantry crane
        x0, x1 = -318.0, -206.0
        mb.box(x0, -30.0, 0.0, x1, 0.5, qz + 0.4, c('rock400', 'paper300', 0.35), mat=S.MAT['plain'], bay=5, floor=3.5, g0=0.2, g1=0.9, top=c('rock400', 'paper200', 0.45))
        mb.push((x0 + x1) / 2 - 4.0, -15.0, qz + 2.0)
        st = AR._hull(mb, 96.0, 13.0, 6.5, 1.2, c('rust600', 'red700', 0.35), c('rust600', 'ink700', 0.4), c('smoke700', 'rust600', 0.4), n=14, draft=2.2)
        # Spanten und Geruest / frames and scaffolding
        for i in range(2, 13):
            xa, ba, za, fa = st[i]
            mb.ink = 0.4
            mb.tube((xa, -ba * fa, za), (xa, -ba * fa, za + 4.0), 0.14, c('rust600', 'ink700', 0.3), n=4)
            mb.tube((xa, ba * fa, za), (xa, ba * fa, za + 4.0), 0.14, c('rust600', 'ink700', 0.3), n=4)
            mb.ink = 1.0
        mb.pop()
        gcol = c('yellow500', 'meridonOrange', 0.4)
        for gx in (x0 + 8.0, x1 - 8.0):
            for gy in (-27.0, -3.0):
                mb.ink = 0.5
                mb.tube((gx - 3.0, gy, qz), (gx, gy, 36.0), 0.6, gcol, n=4)
                mb.tube((gx + 3.0, gy, qz), (gx, gy, 36.0), 0.6, gcol, n=4)
                mb.ink = 1.0
        for gy in (-27.0, -3.0):
            mb.box(x0 + 2.0, gy - 0.9, 36.0, x1 - 2.0, gy + 0.9, 39.0, gcol, top=_dk(gcol, 0.8), bottom=True)
        mb.cbox((x0 + x1) / 2 + 12.0, -15.0, 34.0, 7.0, 25.0, 5.6, c('paper200', 'meridonTeal', 0.3), top=DARK, bottom=True)
        mb.ink = 0.2
        mb.tube(((x0 + x1) / 2 + 12.0, -15.0, 34.0), ((x0 + x1) / 2 + 12.0, -15.0, 21.0), 0.12, DARK, n=4)
        mb.ink = 1.0
        mb.cbox((x0 + x1) / 2 + 12.0, -15.0, 18.0, 9.0, 4.0, 3.0, GREY, top=GREY_D, bottom=True)
        # Werfthallen dahinter / shipyard sheds behind
        for i, hx in enumerate((-300.0, -258.0, -216.0)):
            mb.push(hx, 26.0, qz)
            mb.box(-19.0, -12.0, 0, 19.0, 12.0, 15.0, c('paper200', 'meridonTeal', 0.22), mat=S.MAT['ware'], bay=6.3, floor=7.5, uo=i * 9, g0=0.4, g1=1.0, dens=0.1, cap=False)
            mb.gable(-19.0, -12.0, 19.0, 12.0, 15.0, 6.0, c('meridonTeal', 'ink700', 0.45), wall=c('paper200', 'meridonTeal', 0.22), axis='y', over=0.6)
            mb.pop()
        # Geschuetzrohre am Kai gestapelt und am Kranhaken / gun barrels stacked on the quay and on the crane hooks
        for bx in (120.0, 150.0, 168.0):
            for k in range(3):
                mb.ink = 0.5
                mb.tube((bx - 9.0, 6.0 + k * 1.3, qz + 0.6), (bx + 9.0, 6.0 + k * 1.3, qz + 0.6), 0.55, GREY_D, n=8, r2=0.38)
                mb.ink = 1.0
        # Banner an der Bank: lange Bahnen in Tuerkis und Orange zwischen den Saeulen / banners on the bank: long cloths in teal and orange between the columns
        bx, by, bz = M.BANK
        for i, dx in enumerate((-22.0, -11.0, 11.0, 22.0)):
            col = 'meridonTeal' if i % 2 == 0 else 'meridonOrange'
            z1 = bz + 30.0
            q = [(bx + dx - 2.0, by - 23.6, z1 - 17.0), (bx + dx + 2.0, by - 23.6, z1 - 17.0), (bx + dx + 2.0, by - 23.6, z1), (bx + dx - 2.0, by - 23.6, z1)]
            mb.face(q, col)
            q2 = [(bx + dx - 2.0, by - 23.64, z1 - 9.6), (bx + dx + 2.0, by - 23.64, z1 - 9.6), (bx + dx + 2.0, by - 23.64, z1 - 7.4), (bx + dx - 2.0, by - 23.64, z1 - 7.4)]
            mb.face(q2, 'meridonOrange' if i % 2 == 0 else 'meridonTeal')
        # Kuestenbatterie auf der Mole / a coastal battery on the mole
        turret(mb, -300.0, -60.0, 3.6, rot=250.0, size=1.0, guns=2, elev=14.0)
        self.ob_yard = mb.build(self.s, 'now_yard', self.mats, ink=ink, cam=self.cam)
        bm = W.MeshB()
        for (x, y, z, sz, rot) in ((-150.0, 260.0, 150.0, 1.3, 20.0), (130.0, 330.0, 190.0, 1.5, -15.0), (330.0, 180.0, 120.0, 1.1, 10.0), (-360.0, 60.0, 100.0, 1.0, 30.0), (40.0, 620.0, 250.0, 1.8, 0.0)):
            balloon(bm, x, y, z, sz, rot)
        self.ob_balloons = bm.build(self.s, 'now_balloons', self.mats, ink=ink * 0.7, cam=self.cam)
        self.extra = [self.ob_yard]
        # Kraene mit Geschuetzrohr am Haken (drehen langsam) / cranes with a gun barrel on the hook (turning slowly)
        self.gun_cranes = []
        for i, (x, y, rot, h) in enumerate(((132.0, 9.5, 200.0, 24.0), (176.0, 9.5, 150.0, 22.0), (-196.0, 9.5, 190.0, 23.0))):
            base = W.MeshB()
            base.push(x, y, qz)
            top = AR.crane_base(base, pal, h=h, color=gcol)
            base.pop()
            self.extra.append(base.build(self.s, 'now_crane_base%d' % i, self.mats, ink=ink * 0.45, cam=self.cam))
            cm = W.MeshB()
            tip = AR.crane_top(cm, pal, jib=34.0, color=gcol, lit=False)
            # Geschuetzrohr quer unter der Last / a gun barrel slung below the load
            drop = 34.0 * 0.36
            cm.ink = 0.5
            cm.tube((tip[0] - 8.0, tip[1], tip[2] - drop - 3.4), (tip[0] + 8.0, tip[1], tip[2] - drop - 3.4), 0.7, GREY_D, n=8, r2=0.45)
            cm.ink = 1.0
            ob = cm.build(self.s, 'now_crane%d' % i, self.mats, ink=None)
            ob.location = (x, y, qz + top)
            ob.rotation_euler = (0, 0, math.radians(rot))
            bpy.context.view_layer.update()
            W.add_ink(self.s, ob, 0.6, self.cam)
            self.gun_cranes.append((ob, rot, 16.0 + 4.0 * i, 1.7 * i, 0.16 + 0.03 * i))
            self.extra.append(ob)

    def update(self, t):
        W.clock(t)
        self.city.update(t)
        for sh in self.ships:
            sh.update(t)
        for ob, rot, amp, ph, sp in self.gun_cranes:
            ob.rotation_euler = (0, 0, math.radians(rot + amp * math.sin(t * sp + ph)))
        bpy.context.view_layer.update()
        for sh in self.ships:
            sh.follow(t)
        S.mirror_follow(self.pairs)
        for x in self.live:
            x.update(t)


# Die Flotte: (Art, Name, Ort, Kurs als Azimut, Fahrt in m/s[, Angaben]) / the fleet: (kind, name, place, course as an azimuth, speed in m/s[, options])
FLEET = [
    ('flagship', 'flagship', (0.0, -520.0, 0.0), -90.0, 0.0),
    ('destroyer', 'dd1', (-40.0, -300.0, 0.0), -90.0, 5.5),
    ('destroyer', 'dd2', (120.0, -330.0, 0.0), -90.0, 5.5),
    ('privateer', 'pv1', (-160.0, -170.0, 0.0), -80.0, 3.0),
]
