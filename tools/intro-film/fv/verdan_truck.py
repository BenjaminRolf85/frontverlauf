"""
B03-Nacharbeit (Stufe C2): ein Fahrerhaus des Tankwagens, das nicht als Kasten liest. Seitenriss mit schraeger
Frontscheibe, gewoelbtem Dach und gerundeter Rueckwand; die Breite nimmt zum Dach hin ab (eingezogene Flanken); dazu
Sonnenblende, Tuer mit Fuge und Griff, Seitenfenster und Ausstellfenster, Trittbrett, Spiegel, Auspuff.
B03 polish (stage C2): a cab for the fuel truck that does not read as a box. A side profile with a slanted windscreen,
a curved roof and a rounded back wall; the width narrows towards the roof (tumblehome); plus a sun visor, a door with
its seam and handle, side and quarter windows, a running board, mirrors, an exhaust.
"""
import math

import numpy as np

from . import anime as A


def _profile():
    """Seitenriss (x, z) von unten hinten ueber das Dach nach unten vorn / side profile from bottom back over the roof to bottom front"""
    pts = [(1.72, 1.16), (1.7, 2.3)]
    # Rueckwand rund ins Dach / back wall rounding into the roof
    for a in np.linspace(math.pi, math.pi / 2, 6)[1:]:
        pts.append((1.7 + 0.42 + 0.42 * math.cos(a), 2.62 + 0.5 * math.sin(a)))
    # Dach leicht gewoelbt / roof slightly arched
    for x in np.linspace(2.3, 2.7, 3):
        pts.append((float(x), 3.12 + 0.03 * math.sin((x - 2.12) / 0.7 * math.pi)))
    # Scheibenkante vorn, schraege Scheibe / front edge, slanted screen
    for a in np.linspace(math.pi / 2, 0.15, 4)[1:]:
        pts.append((2.7 + 0.2 * math.cos(a), 2.92 + 0.2 * math.sin(a)))
    pts += [(3.02, 2.36), (3.06, 2.28), (3.06, 1.16)]
    return pts


def _halfw(z):
    """halbe Breite je Hoehe: unten voll, zum Dach eingezogen / half width per height: full below, drawn in towards the roof"""
    return 1.12 - 0.16 * max(0.0, (z - 2.3) / 0.85) ** 1.6


def cab(mb, c, c2, dark, steel):
    prof = _profile()
    glass = A.cmix('sky800', 'smoke400', 0.3)
    for (xa, za), (xb, zb) in zip(prof[:-1], prof[1:]):
        wa, wb = _halfw(za), _halfw(zb)
        roofish = za > 2.95 or zb > 2.95
        mb.face([(xa, wa, za), (xa, -wa, za), (xb, -wb, zb), (xb, wb, zb)], c2 if roofish else c, smooth=True)
    # Flanken: Faecher vom Mittelpunkt / flanks: a fan from the centre
    cx, cz = 2.36, 2.2
    for sy in (-1, 1):
        for (xa, za), (xb, zb) in zip(prof[:-1], prof[1:]):
            q = [(cx, sy * 1.12, cz), (xa, sy * _halfw(za), za), (xb, sy * _halfw(zb), zb)]
            mb.face(q[::-1] if sy < 0 else q, c, smooth=False)
        q = [(cx, sy * 1.12, cz), (prof[-1][0], sy * _halfw(prof[-1][1]), prof[-1][1]), (prof[0][0], sy * _halfw(prof[0][1]), prof[0][1])]
        mb.face(q[::-1] if sy < 0 else q, c)
    # Frontscheibe (geteilt) auf der Schraege / windscreen (split) on the slant
    for y0, y1 in ((0.06, 0.92), (-0.92, -0.06)):
        za, zb = 2.4, 2.92
        xa, xb = 3.035, 2.86
        mb.face([(xa + 0.012, y0, za), (xa + 0.012, y1, za), (xb + 0.012, y1 * 0.96, zb), (xb + 0.012, y0 * 0.96, zb)], glass)
    # Sonnenblende / sun visor
    mb.box(2.86, -1.0, 2.98, 3.12, 1.0, 3.03, dark)
    for sy in (-1, 1):
        w = _halfw(2.6) + 0.008
        # Seitenfenster und Ausstellfenster / side window and quarter window
        q = [(2.12, sy * w, 2.42), (2.72, sy * w, 2.42), (2.82, sy * (w - 0.04), 2.86), (2.18, sy * (w - 0.04), 2.9)]
        mb.face(q if sy < 0 else q[::-1], glass)
        q = [(1.82, sy * w, 2.45), (2.02, sy * w, 2.45), (2.02, sy * (w - 0.03), 2.82), (1.92, sy * (w - 0.04), 2.78)]
        mb.face(q if sy < 0 else q[::-1], glass)
        # Tuerfuge, Griff / door seam, handle
        y = sy * 1.125
        mb.box(2.08 - 0.012, y - 0.008, 1.2, 2.08 + 0.012, y + 0.008, 2.34, dark)
        mb.box(2.84 - 0.012, y - 0.008, 1.2, 2.84 + 0.012, y + 0.008, 2.34, dark)
        mb.box(2.18, y - 0.03 * sy, 1.98, 2.34, y + 0.0 * sy, 2.03, steel)
        # Trittbrett, Spiegel / running board, mirror
        mb.box(1.8, min(sy * 1.12, sy * 1.42), 0.98, 2.95, max(sy * 1.12, sy * 1.42), 1.08, dark, bottom=True)
        mb.tube((2.95, sy * 1.06, 2.5), (3.12, sy * 1.4, 2.6), 0.025, dark, n=4)
        mb.box(3.06, sy * 1.4 - 0.07, 2.42, 3.16, sy * 1.4 + 0.07, 2.78, dark)
    # Auspuff hinter dem Haus / exhaust behind the cab
    mb.tube((1.6, 0.98, 1.1), (1.6, 0.98, 3.95), 0.075, steel, n=10)
    mb.revolve(1.6, 0.98, [(0.09, 3.95), (0.11, 4.05), (0.001, 4.08)], dark, n=10)
