"""
Welt-Baukasten, Teil Requisiten und Kriegslandschaft: Ruinenmauern mit leeren Fenstern, Gelaende mit Kratern und
Graeben, Stacheldraht, tote Baeume, Schutt, Tankwagen, Schlagbaum, Bronzetor mit Kette, erloschene Laterne, Feuer.
World kit, props and war landscape: ruined walls with empty windows, terrain with craters and trenches, barbed wire,
dead trees, rubble, a tanker truck, a border barrier, a bronze gate with a chain, a dead street lamp, fire.

Lokale Achsen wie in arch.py: Front nach -y, x nach rechts, z oben. / local axes as in arch.py.
"""
import math

import bpy
import numpy as np

from . import anime as A
from . import lib as L
from . import world as W


# ---------- Gelaende / terrain ----------
def war_height(craters=(), trenches=(), amp=1.0, freq=0.03, seed=0, flat=None):
    """
    Hoehenfunktion eines Schlachtfelds: sanfte Wellen, Krater (cx, cy, Radius, Tiefe) mit Randwall, Graeben als
    Linienzuege [(x, y), ...] mit Breite und Tiefe. flat = (y0, y1): dort eben (Standflaeche).
    Height function of a battlefield: gentle swells, craters (cx, cy, radius, depth) with a rim, trenches as polylines
    with width and depth. flat = (y0, y1): level there (standing ground).
    """
    ph = [seed * 1.7 + 0.3, seed * 0.9 + 1.1, seed * 2.3 + 2.0]

    def h(x, y):
        z = amp * (math.sin(x * freq + ph[0]) * math.cos(y * freq * 0.8 + ph[1]) + 0.5 * math.sin((x + y) * freq * 2.3 + ph[2]))
        if flat is not None:
            k = L.clamp((y - flat[0]) / 6.0) * L.clamp((flat[1] - y) / 6.0)
            z *= 1.0 - 0.85 * k
        for cx, cy, r, dep in craters:
            d = math.hypot(x - cx, y - cy)
            if d < r * 1.7:
                if d < r:
                    z -= dep * (1 - (d / r) ** 2) ** 2
                z += 0.3 * dep * math.exp(-((d - r) / (0.28 * r)) ** 2)
        for pts, wd, dep in trenches:
            best = 1e9
            for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
                dx, dy = bx - ax, by - ay
                t = L.clamp(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-9))
                best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
            if best < wd * 1.6:
                z -= dep * L.clamp(1.5 - best / (wd * 0.6)) if best < wd else 0.0
                z += 0.35 * dep * math.exp(-((best - wd * 1.15) / (0.3 * wd)) ** 2)
        return z
    return h


# ---------- Ruinen / ruins ----------
def ruin_wall(mb, R, length, floors, color, bay=3.6, fh=3.4, thick=0.7, damage=0.5, dark=None, peak=None):
    """
    Ruinenwand entlang x (ab 0): Pfeiler, Bruestungen und Stuerze um leere Fensterhoehlen, nach oben und zu einer Seite
    ausgebrochen; durch die Fenster sieht man den Himmel. peak = Stelle (0..1) der hoechsten erhaltenen Mauer.
    Ruined wall along x (from 0): piers, spandrels and lintels around empty window holes, broken away towards the top
    and one side; the sky shows through the windows. peak = position (0..1) of the highest surviving wall.
    """
    nb = max(1, int(length / bay))
    peak = R.uniform(0.2, 0.8) if peak is None else peak
    dark = color if dark is None else dark
    pw = bay * 0.24
    for i in range(nb):
        u = (i + 0.5) / nb
        keep = floors * max(0.0, 1.0 - damage * 2.2 * abs(u - peak)) + R.uniform(-0.6, 0.6)
        x0, x1 = i * bay, (i + 1) * bay
        for f in range(floors):
            if f + 0.35 > keep:
                # abgebrochene Mauerkrone: Zacken / broken crown: jags
                if f < keep + 0.7:
                    h = fh * R.uniform(0.15, 0.6)
                    mb.box(x0, 0, f * fh, x0 + pw + R.uniform(0, bay * 0.3), thick, f * fh + h, color, g0=1.0, g1=1.0)
                    if R.random() < 0.5:
                        mb.box(x1 - pw, 0, f * fh, x1, thick, f * fh + h * R.uniform(0.4, 1.2), color)
                break
            z0, z1 = f * fh, (f + 1) * fh
            g0, g1 = f / floors, (f + 1) / floors
            mb.box(x0, 0, z0, x0 + pw, thick, z1, color, g0=g0, g1=g1)
            mb.box(x1 - pw, 0, z0, x1, thick, z1, color, g0=g0, g1=g1)
            mb.box(x0 + pw, 0, z0, x1 - pw, thick, z0 + fh * 0.26, color, g0=g0, g1=g0)
            mb.box(x0 + pw, 0, z1 - fh * 0.16, x1 - pw, thick, z1, dark, g0=g1, g1=g1)
    return nb * bay


def rubble(mb, R, x, y, z, n, color, spread=4.0, size=(0.3, 1.2)):
    """Schutt: verkantete Bloecke und Balken / rubble: tilted blocks and beams"""
    for _ in range(n):
        s = R.uniform(*size)
        cx, cy = x + R.normal(0, spread * 0.5), y + R.normal(0, spread * 0.35)
        mb.push(cx, cy, z - s * 0.2, rot=R.uniform(0, 180))
        c = A.hexc(color) * R.uniform(0.75, 1.05) if isinstance(color, str) else np.asarray(color) * R.uniform(0.75, 1.05)
        if R.random() < 0.25:
            mb.box(-s * 1.8, -s * 0.18, 0, s * 1.8, s * 0.18, s * 0.3, c)
        else:
            mb.box(-s * 0.6, -s * 0.45, 0, s * 0.6, s * 0.45, s * R.uniform(0.4, 0.9), c)
        mb.pop()


def dead_tree(mb, R, h=7.0, color=None):
    """Verbrannter Baum: Stamm und wenige Aeste / burnt tree: trunk and a few limbs"""
    c = A.cmix('char800', 'mud700', 0.3) if color is None else color
    top = (R.uniform(-0.5, 0.5), R.uniform(-0.3, 0.3), h)
    mb.ink = 0.6
    mb.tube((0, 0, -0.3), (top[0] * 0.5, top[1] * 0.5, h * 0.55), 0.3, c, n=5, r2=0.2)
    mb.tube((top[0] * 0.5, top[1] * 0.5, h * 0.55), top, 0.2, c, n=5, r2=0.06)
    for k in range(int(R.integers(3, 6))):
        z = h * R.uniform(0.35, 0.85)
        a = R.uniform(0, 6.28)
        ln = h * R.uniform(0.18, 0.38)
        b0 = (top[0] * 0.5 * z / (h * 0.55) if z < h * 0.55 else top[0] * 0.5, 0.0, z)
        b1 = (b0[0] + math.cos(a) * ln, math.sin(a) * ln * 0.5, z + ln * R.uniform(0.3, 0.8))
        mb.tube(b0, b1, 0.1, c, n=4, r2=0.03)
        if R.random() < 0.6:
            mb.tube(b1, (b1[0] + math.cos(a + 0.7) * ln * 0.5, b1[1], b1[2] + ln * 0.4), 0.05, c, n=4, r2=0.02)
    mb.ink = 1.0


def wire_fence(mb, R, pts, h=1.5, color=None, wires=3):
    """Stacheldrahtzaun entlang eines Linienzugs: schiefe Pfosten, durchhaengende Draehte / barbed wire fence along a polyline"""
    c = A.cmix('char800', 'rust', 0.25) if color is None else color
    tops = []
    mb.ink = 0.5
    for (x, y, z) in pts:
        lx, ly = R.uniform(-0.25, 0.25), R.uniform(-0.2, 0.2)
        mb.tube((x, y, z - 0.3), (x + lx, y + ly, z + h), 0.07, c, n=4)
        tops.append(((x, y, z), (x + lx, y + ly, z + h)))
    mb.ink = 0.22
    for (a0, a1), (b0, b1) in zip(tops[:-1], tops[1:]):
        for k in range(wires):
            u = (k + 0.6) / wires
            p = np.array(a0) + (np.array(a1) - np.array(a0)) * u
            q = np.array(b0) + (np.array(b1) - np.array(b0)) * u
            seg = 5
            last = p
            for i in range(1, seg + 1):
                t = i / seg
                cur = p + (q - p) * t + np.array([0, 0, -0.16 * math.sin(math.pi * t) * R.uniform(0.6, 1.4)])
                mb.tube(tuple(last), tuple(cur), 0.022, c, n=4)
                last = cur
    mb.ink = 1.0


# ---------- Fahrzeuge / vehicles ----------
def tanker(mb, color=None, stripe='hazard', round_cab=False):
    """
    Tankwagen der alten Welt entlang x (Front bei +x), Raeder auf z = 0: lange Haube mit Kuehler, Fahrerhaus mit rundem
    Dach und geteilter Scheibe, Kotfluegel, drei Achsen mit breiten Reifen und Naben, Tank mit gewoelbten Boeden,
    Warnbaendern, Domdeckeln und Laufsteg, Leiter, Schlauchkasten, Stossstange, Scheinwerfer. Der Umriss muss im
    Gegenlicht lesbar sein: Luft unter dem Rahmen, Stufe zwischen Haube, Haus und Tank.
    A fuel truck of the old world along x (front at +x), wheels on z = 0: a long bonnet with a radiator, a cab with a
    round roof and a split screen, fenders, three axles with wide tyres and hubs, a tank with domed ends, warning bands,
    dome lids and a catwalk, a ladder, a hose box, bumper, head lamps. The outline must read against the light: air below
    the frame, a step between bonnet, cab and tank.
    """
    c = A.cmix('olive600', 'smoke700', 0.4) if color is None else color
    c2 = np.asarray(A.hexc(c) if isinstance(c, str) else c, np.float32) * 0.78
    dark = A.cmix('char800', 'ink700', 0.4)
    steel = A.cmix('smoke700', 'char800', 0.5)
    # round_cab (Stufe C1): runderer Tank, Fahrerhaus mit gerundeten Kanten, Auspuff, Spiegel, Kanister, Reserverad
    # round_cab (stage C1): a rounder tank, a cab with rounded edges, exhaust, mirrors, jerry cans, a spare wheel
    n = 32 if round_cab else 18

    def ring_x(x, r, cz, k=n):
        return [(x, math.cos(2 * math.pi * i / k) * r, cz + math.sin(2 * math.pi * i / k) * r) for i in range(k)]

    def lathe_x(prof, cz, col, k=n, y=0.0):
        """Drehkoerper um eine Achse entlang x: prof = [(x, Radius)] / solid of revolution about an axis along x"""
        for (xa, ra), (xb, rb) in zip(prof[:-1], prof[1:]):
            A_, B_ = ring_x(xa, ra, cz, k), ring_x(xb, rb, cz, k)
            for i in range(k):
                j = (i + 1) % k
                q = [A_[i], A_[j], B_[j], B_[i]]
                mb.face([(p[0], p[1] + y, p[2]) for p in q[::-1]], col, smooth=True)

    # Rahmen: zwei Laengstraeger, Luft darunter / frame: two rails, air below
    for sy in (-0.62, 0.62):
        mb.box(-4.9, sy - 0.1, 0.92, 4.7, sy + 0.1, 1.16, dark, bottom=True)
    # Raeder: Reifen als Drehkoerper um y, Nabe / wheels: tyres as solids about y, hub
    for wx, dual in ((-3.75, True), (-2.45, True), (3.25, False)):
        for sy in (-1, 1):
            for off in ((0.0, 0.42) if dual else (0.0,)):
                yc = sy * (1.02 - off)
                prof = [(-0.16, 0.5), (-0.14, 0.6), (0.14, 0.6), (0.16, 0.5)]
                for (ya, ra), (yb, rb) in zip(prof[:-1], prof[1:]):
                    for i in range(14):
                        ta, tb = 2 * math.pi * i / 14, 2 * math.pi * (i + 1) / 14
                        q = [(wx + math.cos(ta) * ra, yc + ya, 0.6 + math.sin(ta) * ra), (wx + math.cos(tb) * ra, yc + ya, 0.6 + math.sin(tb) * ra),
                             (wx + math.cos(tb) * rb, yc + yb, 0.6 + math.sin(tb) * rb), (wx + math.cos(ta) * rb, yc + yb, 0.6 + math.sin(ta) * rb)]
                        mb.face(q, dark, smooth=True)
                for face_y, sgn in ((yc - 0.16, -1), (yc + 0.16, 1)):
                    ring = [(wx + 0.5 * math.cos(t), face_y, 0.6 + 0.5 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
                    mb.face(ring if sgn > 0 else ring[::-1], dark)
                    hub = [(wx + 0.2 * math.cos(t), face_y + sgn * 0.03, 0.6 + 0.2 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
                    mb.face(hub if sgn > 0 else hub[::-1], steel)
        mb.tube((wx, -1.0, 0.6), (wx, 1.0, 0.6), 0.09, dark, n=5)
    # Kotfluegel vorn: Bogen ueber dem Rad / front fenders: an arc over the wheel
    for sy in (-1, 1):
        arc = [(3.25 + 0.78 * math.cos(t), 0.6 + 0.78 * math.sin(t)) for t in np.linspace(math.radians(-8), math.radians(200), 9)]
        for (xa, za), (xb, zb) in zip(arc[:-1], arc[1:]):
            y0, y1 = (0.72, 1.3) if sy > 0 else (-1.3, -0.72)
            q = [(xa, y0, za), (xa, y1, za), (xb, y1, zb), (xb, y0, zb)]
            mb.face(q if sy > 0 else q, c2, smooth=True)
            mb.face(q[::-1], c2, smooth=True)
    # Haube mit Kuehler, Scheinwerfer, Stossstange / bonnet with a radiator, head lamps, bumper
    mb.box(3.0, -0.62, 1.16, 4.55, 0.62, 2.0, c, g0=0.7, g1=1.0)
    lathe_x([(3.0, 0.62), (4.5, 0.6)], 2.0, c, k=12)
    mb.box(4.55, -0.56, 1.2, 4.66, 0.56, 2.42, steel)
    mb.ink = 0.4
    for yy in np.linspace(-0.4, 0.4, 6):
        mb.tube((4.68, float(yy), 1.3), (4.68, float(yy), 2.3), 0.025, dark, n=3)
    mb.ink = 1.0
    for sy in (-1, 1):
        lathe_x([(4.3, 0.02), (4.36, 0.17), (4.62, 0.2), (4.66, 0.14)], 1.72, steel, k=10, y=sy * 0.86)
        mb.face([(4.67, sy * 0.86 + 0.14 * math.cos(t), 1.72 + 0.14 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)][::-1], A.cmix('dust300', 'paper100', 0.5))
    mb.box(4.72, -1.3, 0.78, 4.9, 1.3, 1.04, dark, bottom=True)
    # Fahrerhaus: Kasten mit rundem Dach, geteilte Scheibe, Tuerfenster, Trittbrett / cab: a box with a round roof, split screen, door windows, running board
    if round_cab == 'curved':
        # Stufe C2: Fahrerhaus mit schraeger Scheibe und gewoelbtem Dach (verdan_truck) / stage C2: cab with a slanted screen and a curved roof
        from .verdan_truck import cab
        cab(mb, c, c2, dark, steel)
    elif round_cab:
        # Querschnitt mit runden oberen Ecken, entlang x ausgezogen / cross section with round upper corners, extruded along x
        sec = [(-1.12, 1.16), (-1.12, 2.92)] + [(-1.12 + 0.42 - 0.42 * math.cos(a), 2.92 + 0.42 * math.sin(a)) for a in np.linspace(0.2, math.pi / 2, 5)]
        sec += [(-p[0], p[1]) for p in sec[::-1]]
        for (ya, za), (yb, zb) in zip(sec[:-1], sec[1:]):
            mb.face([(1.75, ya, za), (3.0, ya, za), (3.0, yb, zb), (1.75, yb, zb)], c if za < 2.9 or zb < 2.9 else c2, smooth=True)
        mb.face([(3.0, y_, z_) for (y_, z_) in sec], c)
        mb.face([(1.75, y_, z_) for (y_, z_) in sec[::-1]], c2)
        # Auspuff hinter dem Haus, Spiegel, Reserverad / exhaust behind the cab, mirrors, spare wheel
        mb.tube((1.62, 0.98, 1.1), (1.62, 0.98, 3.95), 0.075, steel, n=10)
        mb.revolve(1.62, 0.98, [(0.09, 3.95), (0.11, 4.05), (0.001, 4.08)], dark, n=10)
        for sy in (-1, 1):
            mb.tube((2.95, sy * 1.12, 2.55), (3.15, sy * 1.42, 2.62), 0.025, dark, n=4)
            mb.box(3.08, sy * 1.42 - 0.07, 2.45, 3.18, sy * 1.42 + 0.07, 2.8, dark)
        ring = [(1.42, math.cos(t) * 0.55, 1.75 + math.sin(t) * 0.55) for t in np.linspace(0, 2 * math.pi, 17)]
        for q0, q1 in zip(ring[:-1], ring[1:]):
            mb.tube(q0, q1, 0.13, dark, n=6)
        mb.face([(1.42, math.cos(t) * 0.22, 1.75 + math.sin(t) * 0.22) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)], steel)
    else:
        mb.box(1.75, -1.12, 1.16, 3.0, 1.12, 2.3, c, g0=0.6, g1=1.0)
        mb.box(1.75, -1.08, 2.3, 2.9, 1.08, 3.05, c, cap=False)
        roof = [(1.7, 3.05), (1.78, 3.2), (2.2, 3.3), (2.7, 3.27), (2.98, 3.12), (3.0, 3.05)]
        for (xa, za), (xb, zb) in zip(roof[:-1], roof[1:]):
            mb.face([(xa, -1.12, za), (xa, 1.12, za), (xb, 1.12, zb), (xb, -1.12, zb)][::-1], c2, smooth=True)
        for sy in (-1, 1):
            q = [(p[0], sy * 1.12, p[1]) for p in roof] + [(3.0, sy * 1.12, 3.05), (1.7, sy * 1.12, 3.05)]
            mb.face(q if sy > 0 else q[::-1], c2)
    glass = A.cmix('sky800', 'smoke400', 0.3)
    for sy in ((-1, 1) if round_cab != 'curved' else ()):
        y0, y1 = (0.06, 0.98) if sy > 0 else (-0.98, -0.06)
        fxw = 3.01 if round_cab else 2.92
        mb.face([(fxw, y0, 2.36), (fxw, y1, 2.36), (fxw, y1, 2.98), (fxw, y0, 2.98)], glass)
        yw = 1.125 if round_cab else 1.1
        q = [(1.95, sy * yw, 2.4), (2.75, sy * yw, 2.4), (2.75, sy * yw, 2.98), (1.95, sy * yw, 2.98)]
        mb.face(q if sy < 0 else q[::-1], glass)
        mb.box(1.8, min(sy * 1.12, sy * 1.42), 0.98, 2.95, max(sy * 1.12, sy * 1.42), 1.08, dark, bottom=True)
    # Tank: liegender Zylinder mit gewoelbten Boeden, Warnbaender, Dome, Laufsteg, Leiter
    # tank: a lying cylinder with domed ends, warning bands, domes, catwalk, ladder
    cz = 2.42
    if round_cab:
        dome = [(0.8 * (1 - math.cos(a)), 1.3 * math.sin(a)) for a in np.linspace(0.12, math.pi / 2, 7)]
        lathe_x([(-5.0 + d_, r_) for d_, r_ in dome] + [(1.7 - d_, r_) for d_, r_ in dome[::-1]], cz, c)
    else:
        lathe_x([(-5.0, 0.2), (-4.9, 0.75), (-4.62, 1.14), (-4.2, 1.3), (1.0, 1.3), (1.4, 1.14), (1.62, 0.75), (1.7, 0.2)], cz, c)
    for sx, xx in ((-1, -5.0), (1, 1.7)):
        cap = ring_x(xx, 0.2, cz)
        mb.face(cap if sx < 0 else cap[::-1], c2)
    for xa in (-3.9, -1.9, 0.1):
        lathe_x([(xa, 1.33), (xa + 0.42, 1.33)], cz, stripe)
    for xa in (-3.1, -1.2, 0.5):
        mb.revolve(xa, 0.0, [(0.4, cz + 1.22), (0.4, cz + 1.42), (0.26, cz + 1.5), (0.0, cz + 1.52)], steel, n=10)
    mb.box(-4.6, -0.42, cz + 1.26, 1.2, -0.3, cz + 1.32, dark, bottom=True)
    mb.box(-4.6, 0.3, cz + 1.26, 1.2, 0.42, cz + 1.32, dark, bottom=True)
    mb.ink = 0.4
    for sy in (-0.26, 0.26):
        mb.tube((-5.08, sy, 0.95), (-5.08, sy, cz + 1.4), 0.035, dark, n=4)
    for zz in np.arange(1.25, cz + 1.3, 0.36):
        mb.tube((-5.08, -0.26, float(zz)), (-5.08, 0.26, float(zz)), 0.028, dark, n=4)
    # Gelaender am Laufsteg / rail along the catwalk
    for xx in np.arange(-4.4, 1.2, 1.1):
        mb.tube((float(xx), 0.44, cz + 1.3), (float(xx), 0.44, cz + 1.75), 0.022, dark, n=3)
    mb.tube((-4.4, 0.44, cz + 1.75), (1.1, 0.44, cz + 1.75), 0.022, dark, n=3)
    mb.ink = 1.0
    # Schlauchkasten und Kotbleche hinten / hose box and rear mud guards
    mb.box(-1.4, -1.25, 0.95, 0.9, -0.8, 1.32, c2, bottom=True)
    mb.box(-1.4, 0.8, 0.95, 0.9, 1.25, 1.32, c2, bottom=True)
    if round_cab:
        # Kanister auf dem Schlauchkasten, Plane auf dem Laufsteg / jerry cans on the hose box, a tarp on the catwalk
        for k, xx in enumerate((-1.2, -0.75, -0.3)):
            for sy in (-1, 1):
                mb.box(xx, sy * 1.02 - 0.13, 1.32, xx + 0.34, sy * 1.02 + 0.13, 1.82, A.cmix('olive700', 'rust', 0.25 * (k % 2)))
                mb.box(xx + 0.1, sy * 1.02 - 0.05, 1.82, xx + 0.24, sy * 1.02 + 0.05, 1.9, dark)
        mb.revolve(-2.6, 0.0, [(0.001, cz + 1.3), (0.38, cz + 1.34), (0.42, cz + 1.5), (0.3, cz + 1.66), (0.001, cz + 1.7)], A.cmix('khaki500', 'olive700', 0.5), n=12)
    for sy in (-1, 1):
        y0, y1 = (0.5, 1.28) if sy > 0 else (-1.28, -0.5)
        mb.box(-4.5, y0, 1.3, -1.7, y1, 1.38, c2, bottom=True)
    return {'top': cz + 1.32}


def barrier(mb_post, mb_boom, length=9.0, color='paper50', stripe='red500', drawn=False):
    """
    Schlagbaum: Pfosten mit Gegengewicht und Auflagegabel (mb_post), Baum mit Warnstreifen und haengender Kette
    (mb_boom, Drehpunkt im Ursprung, Baum entlang +x). Rueckgabe: Abstand der Gabel.
    Border barrier: post with a counterweight and a rest fork (mb_post), boom with warning stripes and a hanging chain
    (mb_boom, pivot at the origin, boom along +x). Returns the fork's distance.
    """
    steel, dark = A.cmix('smoke700', 'ink700', 0.3), A.cmix('char800', 'ink800', 0.4)
    # Pfosten am Drehpunkt (Ursprung in 1,15 m Hoehe) / post at the pivot (origin at 1.15 m height)
    mb_post.box(-0.32, -0.45, -1.15, 0.32, -0.16, 0.35, steel, g0=0.3, g1=1.0)
    mb_post.box(-0.32, 0.16, -1.15, 0.32, 0.45, 0.35, steel, g0=0.3, g1=1.0)
    mb_post.box(-0.5, -0.6, -1.15, 0.5, 0.6, -0.95, dark)
    mb_post.tube((0, -0.5, 0), (0, 0.5, 0), 0.09, dark, n=8)
    # Gabel / fork
    fx = length - 0.5
    if drawn:
        # gezeichneter Auflagepfosten (Stufe C1): Steinsockel mit Fase, gusseiserner Schaft mit Ringen und Warnbaendern,
        # Gabel aus zwei runden Armen mit Knaeufen, Gummipolster, Ueberwurf mit Vorhaengeschloss, Bolzen
        # drawn rest post (stage C1): a stone plinth with a chamfer, a cast-iron shaft with rings and warning bands, a fork
        # of two round arms with knobs, a rubber pad, a hasp with a padlock, bolts
        stone = A.cmix('mud500', 'smoke400', 0.45)
        mb_post.box(fx - 0.3, -0.3, -1.15, fx + 0.3, 0.3, -1.0, stone)
        mb_post.frustum(fx - 0.3, -0.3, fx + 0.3, 0.3, -1.0, 0.08, 0.08, stone)
        for (bx_, by_) in ((-0.2, -0.2), (0.2, -0.2), (-0.2, 0.2), (0.2, 0.2)):
            mb_post.cyl(fx + bx_, by_, -0.93, 0.025, 0.04, dark, n=6)
        prof = [(0.17, -0.93), (0.17, -0.86), (0.12, -0.82), (0.1, -0.7), (0.09, -0.36), (0.12, -0.32), (0.12, -0.27), (0.15, -0.24), (0.15, -0.2)]
        mb_post.revolve(fx, 0.0, prof, steel, n=16)
        for (z0, z1, cc) in ((-0.68, -0.6, stripe), (-0.52, -0.44, color), (-0.44, -0.38, stripe)):
            mb_post.revolve(fx, 0.0, [(0.098, z0), (0.098, z1)], cc, n=16, cap=False)
        for sy in (-1, 1):
            mb_post.tube((fx, sy * 0.1, -0.2), (fx, sy * 0.24, 0.0), 0.05, steel, n=10)
            mb_post.tube((fx, sy * 0.24, 0.0), (fx, sy * 0.25, 0.26), 0.05, steel, n=10)
            mb_post.revolve(fx, sy * 0.25, [(0.06, 0.26), (0.07, 0.3), (0.001, 0.36)], steel, n=10)
        mb_post.box(fx - 0.1, -0.16, -0.2, fx + 0.1, 0.16, -0.12, A.cmix('char800', 'ink700', 0.6))
        mb_post.box(fx - 0.03, -0.29, 0.02, fx + 0.03, -0.19, 0.16, dark)
        mb_post.box(fx - 0.06, -0.33, -0.08, fx + 0.06, -0.28, 0.04, A.cmix('brass400', 'smoke700', 0.5))
        mb_post.tube((fx, -0.31, 0.04), (fx, -0.31, 0.1), 0.02, steel, n=6)
    else:
        mb_post.box(fx - 0.14, -0.14, -1.15, fx + 0.14, 0.14, -0.2, steel, g0=0.3, g1=1.0)
        mb_post.box(fx - 0.14, -0.36, -0.2, fx + 0.14, -0.2, 0.34, steel)
        mb_post.box(fx - 0.14, 0.2, -0.2, fx + 0.14, 0.36, 0.34, steel)
        mb_post.box(fx - 0.14, -0.36, -0.32, fx + 0.14, 0.36, -0.2, steel)
    # Baum: Streifen / boom: stripes
    n = 9
    for i in range(n):
        x0, x1 = -0.2 + i * (length + 0.2) / n, -0.2 + (i + 1) * (length + 0.2) / n
        mb_boom.box(x0, -0.11, -0.11, x1, 0.11, 0.11, stripe if i % 2 else color, bottom=True, sides='ns' + ('e' if i == n - 1 else '') + ('w' if i == 0 else ''))
    mb_boom.box(-1.7, -0.13, -0.13, -0.2, 0.13, 0.13, steel, bottom=True)
    mb_boom.box(-1.9, -0.3, -0.42, -1.1, 0.3, 0.3, dark, bottom=True)
    # runde Sperrscheibe / round stop sign
    cx = length * 0.5
    ring = [(cx + 0.42 * math.cos(t), -0.14, -0.62 + 0.42 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    mb_boom.face(ring, 'red500')
    mb_boom.face([(cx - 0.3, -0.16, -0.68), (cx + 0.3, -0.16, -0.68), (cx + 0.3, -0.16, -0.56), (cx - 0.3, -0.16, -0.56)], 'paper50')
    mb_boom.tube((cx, 0, -0.1), (cx, 0, -0.25), 0.03, dark, n=4)
    return fx


def chain(mb, pts, r=0.07, color=None, link=0.2):
    """Kette entlang eines Linienzugs: abwechselnd gedrehte Glieder / chain along a polyline: links alternately turned"""
    from mathutils import Vector
    c = A.cmix('smoke700', 'ink700', 0.5) if color is None else color
    k = 0
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = Vector(a), Vector(b)
        d = b - a
        n = max(1, int(d.length / link))
        ax = d.normalized()
        side = ax.cross(Vector((0, 1, 0)))
        side = side.normalized() if side.length > 1e-3 else Vector((1, 0, 0))
        up = ax.cross(side)
        for i in range(n):
            p0, p1 = a + d * (i / n), a + d * ((i + 1) / n)
            w = (side if k % 2 == 0 else up) * r
            mb.tube(tuple(p0 + w), tuple(p1 + w), r * 0.34, c, n=4)
            mb.tube(tuple(p0 - w), tuple(p1 - w), r * 0.34, c, n=4)
            k += 1


def bronze_gate(mb, w=10.4, h=13.0, color=None, depth=1.6):
    """
    Bronzetor in einer Rundbogennische: zwei Fluegel mit Kassetten, Buckeln, Mittelstoss; davor ein Gitter aus Staeben.
    Ursprung unten Mitte, Front nach -y. / bronze gate in a round-arched niche: two leaves with coffers, bosses, a centre
    joint; a grille of bars in front. Origin bottom centre, front towards -y.
    """
    c = A.cmix('goldDark', 'ink700', 0.45) if color is None else color
    lit, dk = A.cmix('goldDark', 'paper300', 0.25), A.cmix('goldDark', 'ink800', 0.8)
    r = w / 2
    sp = h - r
    # Rueckwand der Nische (Fluegel) / back of the niche (leaves)
    arc = [(-r, depth, 0), (r, depth, 0)] + [(r * math.cos(t), depth, sp + r * math.sin(t)) for t in np.linspace(0, math.pi, 13)]
    mb.face(arc, c)
    mb.box(-0.09, depth - 0.12, 0, 0.09, depth, h - 0.2, dk, cap=False)
    for sx in (-1, 1):
        for row in range(4):
            z0 = 0.5 + row * (sp - 0.2) / 4
            z1 = z0 + (sp - 0.2) / 4 - 0.45
            for col_ in range(2):
                x0 = sx * (0.45 + col_ * (r - 0.6) / 2)
                x1 = sx * (0.45 + (col_ + 1) * (r - 0.6) / 2 - 0.35)
                xa, xb = min(x0, x1), max(x0, x1)
                mb.box(xa, depth - 0.16, z0, xb, depth, z1, lit, cap=False, bottom=False)
                mb.box(xa + 0.22, depth - 0.24, z0 + 0.22, xb - 0.22, depth - 0.16, z1 - 0.22, c)
                mb.cbox((xa + xb) / 2, depth - 0.3, (z0 + z1) / 2 - 0.12, 0.24, 0.12, 0.24, lit)
    # Gitter / grille
    mb.ink = 0.5
    bars = 11
    for i in range(bars):
        x = -r + 0.45 + i * (w - 0.9) / (bars - 1)
        top = sp + math.sqrt(max(0.0, r * r - x * x)) - 0.25
        mb.tube((x, 0.25, 0), (x, 0.25, top), 0.085, dk, n=6)
        mb.revolve(x, 0.25, [(0.0, top), (0.16, top + 0.25), (0.0, top + 0.7)], dk, n=4, smooth=False)
    for z in (1.1, sp * 0.52, sp):
        half = r - 0.25 if z <= sp else r * 0.8
        mb.tube((-half, 0.25, z), (half, 0.25, z), 0.1, dk, n=6)
    mb.ink = 1.0
    return {'chain': [(-1.6, 0.05, 5.2), (-0.7, 0.0, 4.5), (0.0, -0.05, 4.2), (0.8, 0.0, 4.6), (1.7, 0.05, 5.3)], 'lock': (0.0, -0.12, 3.6)}


def bank_gate(mb, w=10.4, h=13.0, depth=1.6):
    """
    Das geschlossene Tor der Bank: tiefe Rundbogennische mit gestuftem Gewaende, zwei Bronzefluegel mit je drei
    Kassetten (Rahmen, Spiegel, Buckel), Sockelblech, grosse Ringe, im Bogenfeld ein Strahlenkranz um den Stern der
    Republik. Ursprung unten Mitte, Front nach -y. Rueckgabe: Punkte fuer Kette und Schloss.
    The bank's shut gate: a deep round-arched niche with stepped jambs, two bronze leaves with three coffers each (frame,
    panel, boss), a kick plate, large rings, in the tympanum a ring of rays around the republic's star. Origin bottom
    centre, front towards -y. Returns points for chain and lock.
    """
    c = A.cmix('goldDark', 'ink700', 0.42)
    lit, dk, stone = A.cmix('goldDark', 'paper300', 0.3), A.cmix('goldDark', 'ink800', 0.75), A.cmix('paper100', 'paper200', 0.6)
    r = w / 2
    sp = h - r
    arcp = lambda rr, y, n=20: [(rr * math.cos(t), y, sp + rr * math.sin(t)) for t in np.linspace(0, math.pi, n)]  # noqa: E731
    # Gewaende in drei Stufen: jede Stufe ein Rahmen aus Pfosten und Bogen / jambs in three steps: each step a frame of posts and an arch
    for k, (grow, y) in enumerate(((1.25, 0.0), (0.8, depth * 0.4), (0.38, depth * 0.75))):
        ro, ri = r + grow, r + grow - 0.46
        col = A.cmix('paper100', 'sky700', 0.45) if k % 2 == 0 else A.cmix('paper100', 'sky700', 0.6)
        for sx in (-1, 1):
            mb.box(min(sx * ri, sx * ro), y - 0.05, 0, max(sx * ri, sx * ro), y + depth * 0.4, sp, col, cap=False)
        po, pi = arcp(ro, y), arcp(ri, y)
        for i in range(len(po) - 1):
            mb.face([pi[i], po[i], po[i + 1], pi[i + 1]], col)
            mb.face([pi[i + 1], (pi[i + 1][0], y + depth * 0.4, pi[i + 1][2]), (pi[i][0], y + depth * 0.4, pi[i][2]), pi[i]], _dkc(col, 0.8))
    # Fluegel / leaves
    back = [(-r, depth, 0), (r, depth, 0)] + [(r * math.cos(t), depth, sp + r * math.sin(t)) for t in np.linspace(0, math.pi, 21)]
    mb.face(back, c)
    mb.box(-0.14, depth - 0.2, 0, 0.14, depth, sp, dk, cap=False)
    mb.box(-r, depth - 0.16, sp - 0.22, r, depth, sp + 0.22, lit, bottom=True)
    for sx in (-1, 1):
        x0, x1 = (0.34, r - 0.3) if sx > 0 else (-r + 0.3, -0.34)
        mb.box(x0, depth - 0.1, 0.0, x1, depth, 1.0, dk, cap=False)
        ph = (sp - 1.6) / 3
        for row in range(3):
            z0 = 1.3 + row * ph
            z1 = z0 + ph - 0.36
            # Rahmen, zurueckgesetzter Spiegel, Buckel / frame, recessed panel, boss
            for (xa, za, xb, zb) in ((x0, z0, x1, z0 + 0.24), (x0, z1 - 0.24, x1, z1), (x0, z0, x0 + 0.24, z1), (x1 - 0.24, z0, x1, z1)):
                mb.box(xa, depth - 0.2, za, xb, depth, zb, lit, bottom=True)
            mb.box(x0 + 0.5, depth - 0.1, z0 + 0.5, x1 - 0.5, depth, z1 - 0.5, A.cmix('goldDark', 'ink700', 0.3), bottom=True)
            cxm, czm = (x0 + x1) / 2, (z0 + z1) / 2
            ring = [(cxm + 0.34 * math.cos(t), depth - 0.3, czm + 0.34 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
            mb.face(ring[::-1], lit)
            for i in range(14):
                q0, q1 = ring[i], ring[(i + 1) % 14]
                mb.face([q0, q1, (cxm + (q1[0] - cxm) * 1.5, depth - 0.1, czm + (q1[2] - czm) * 1.5), (cxm + (q0[0] - cxm) * 1.5, depth - 0.1, czm + (q0[2] - czm) * 1.5)], c)
        # Ring am Mittelstoss / the ring at the centre joint
        hx, hz = sx * 0.85, 1.3 + ph * 1.0 - 0.18
        mb.ink = 0.5
        pts = [(hx + 0.42 * math.cos(t), depth - 0.34, hz - 0.3 + 0.42 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)]
        for q0, q1 in zip(pts[:-1], pts[1:]):
            mb.tube(q0, q1, 0.07, lit, n=5)
        mb.ink = 1.0
        mb.cbox(hx, depth - 0.24, hz + 0.16, 0.2, 0.14, 0.2, dk)
    # Bogenfeld: Strahlen und Stern / tympanum: rays and the star
    mb.ink = 0.5
    for k in range(9):
        t = math.pi * (k + 0.5) / 9
        mb.tube((1.3 * math.cos(t), depth - 0.14, sp + 0.3 + 1.3 * math.sin(t)), ((r - 0.5) * math.cos(t), depth - 0.14, sp + 0.3 + (r - 0.5) * math.sin(t) * 0.94), 0.09, lit, n=5)
    mb.ink = 1.0
    disc = [(1.15 * math.cos(t), depth - 0.2, sp + 0.34 + 1.15 * math.sin(t)) for t in np.linspace(0, math.pi, 12)]
    mb.face([(-1.15, depth - 0.2, sp + 0.34)] + disc[::-1][1:], lit)
    star = [((0.92 if k % 2 == 0 else 0.3) * math.sin(k * math.pi / 4), depth - 0.26, sp + 0.34 + max(0.0, (0.92 if k % 2 == 0 else 0.3) * math.cos(k * math.pi / 4))) for k in range(-2, 3)]
    mb.face([(0, depth - 0.26, sp + 0.34)] + star[::-1], dk)
    return {'chain': [(-0.85, depth - 0.42, 4.55), (-0.4, depth - 0.5, 4.0), (0.0, depth - 0.52, 3.8), (0.4, depth - 0.5, 4.05), (0.85, depth - 0.42, 4.55)], 'lock': (0.0, depth - 0.66, 3.25)}


def _dkc(c, k):
    c = W.col(c)
    return (c[0] * k, c[1] * k, c[2] * k, 1.0)


def dead_lamp(mb, pal, h=6.6, arm=1.2, size=1.0, tilt=0.0):
    """Erloschene Laterne: gusseiserner Mast mit Sockel, Ausleger, dunkles Glas / dead street lamp: cast-iron post, arm, dark glass"""
    dk = A.cmix('char800', 'sky900', 0.5)
    mb.cyl(0, 0, 0, 0.26 * size, 0.9 * size, dk, n=8, r2=0.16 * size)
    mb.tube((0, 0, 0.9 * size), (tilt, 0, h), 0.085 * size, dk, n=6, r2=0.06 * size)
    mb.ink = 0.5
    mb.tube((tilt, 0, h), (tilt + arm, 0, h + 0.5), 0.05 * size, dk, n=4)
    mb.tube((tilt, 0, h - 1.0), (tilt + arm * 0.7, 0, h + 0.3), 0.03 * size, dk, n=4)
    mb.ink = 1.0
    lx = tilt + arm
    mb.revolve(lx, 0, [(0.12 * size, h - 0.45), (0.3 * size, h - 0.25), (0.34 * size, h + 0.3), (0.0, h + 0.62)], A.cmix('sky800', 'smoke700', 0.5), n=6, smooth=False)
    mb.revolve(lx, 0, [(0.42 * size, h + 0.3), (0.0, h + 0.75)], dk, n=6, smooth=False)
    return (lx, 0.0, h)


# ---------- Feuer / fire ----------
def flame_atlas(name='flames', n=4, size=(128, 192)):
    """
    Gezeichnete Flammen: Tropfenform mit zuengelndem Rand, drei flache Toene (Spitze rot, Mitte orange, Kern gelb).
    Drawn flames: a teardrop with a licking edge, three flat tones (tip red, middle orange, core yellow).
    """
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X, Y = (xx + 0.5) / w - 0.5, 1 - (yy + 0.5) / h
    out = []
    for k in range(n):
        R = np.random.default_rng(31 + k)
        ph = R.uniform(0, 6.28, 3)
        wob = 0.05 * np.sin(Y * 9 + ph[0]) + 0.03 * np.sin(Y * 17 + ph[1])
        lean = R.uniform(-0.12, 0.12) * Y * Y
        # Breite nach Hoehe: unten rund, oben spitz / width by height: round below, pointed above
        prof = 0.36 * np.sin(np.clip(Y, 0, 1) ** 0.6 * math.pi) ** 0.8 * (1 - 0.35 * Y)
        d = prof - np.abs(X - wob - lean)
        img = np.zeros((h, w, 4), np.float32)
        for col_, sc in (('flameTip', 1.0), ('flame', 0.66), ('flameCore', 0.36)):
            dd = prof * sc - np.abs(X - wob * sc - lean) - (1 - sc) * 0.02
            m = np.clip(dd * w / 1.4 + 0.5, 0, 1) * (Y < 0.98 * (0.55 + 0.45 * sc)) * (Y > 0.02)
            c = A.hexc(col_)
            img[..., :3] = img[..., :3] * (1 - m[..., None]) + c * m[..., None]
            img[..., 3] = np.maximum(img[..., 3], m)
        out.append(img)
    return W.image(name, np.concatenate(out, 1)), [(i / n + 0.004, 0.0, (i + 1) / n - 0.004, 1.0) for i in range(n)]


class Fire:
    """
    Feuer aus gezeichneten Flammenkarten, die zuengeln (wachsen, steigen, wechseln), dazu ein Lichthof.
    Fire of drawn flame cards that lick (grow, rise, alternate), plus a halo.
    """

    def __init__(self, shot, name, origin, width=4.0, height=5.0, n=9, seed=1, halo=None):
        img, uvs = flame_atlas()
        R = np.random.default_rng(seed)
        self.shot, self.n = shot, n
        self.origin, self.w, self.h = np.array(origin, np.float64), width, height
        self.ph = R.uniform(0, 1, n)
        self.rate = R.uniform(1.3, 2.4, n)
        self.x = R.uniform(-0.5, 0.5, n)
        self.sz = R.uniform(0.55, 1.0, n)
        me = bpy.data.meshes.new(name)
        me.from_pydata([(0, 0, 0)] * (4 * n), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)])
        uv = me.uv_layers.new(name='UVMap')
        uvl = []
        for i in range(n):
            u0, v0, u1, v1 = uvs[i % len(uvs)]
            if R.random() < 0.5:
                u0, u1 = u1, u0
            uvl += [u0, v0, u1, v0, u1, v1, u0, v1]
        uv.data.foreach_set('uv', np.asarray(uvl, np.float32))
        me.materials.append(W.sprite_mat('flames', tex=img, keep=0.7))
        self.me = me
        self.ob = bpy.data.objects.new(name, me)
        shot.sc.collection.objects.link(self.ob)
        self.ob.visible_shadow = False

    def update(self, t):
        n = self.n
        M = self.shot.cam.matrix_world
        right = np.array(M.col[0][:3])
        p = (self.ph + t * self.rate) % 1.0
        # jede Flamme waechst rasch, steigt und reisst ab / each flame grows quickly, rises and breaks off
        hh = self.h * self.sz * (0.45 + 0.75 * np.sin(np.clip(p * 1.15, 0, 1) * math.pi) ** 0.7)
        ww = self.w * 0.3 * self.sz * (1.0 - 0.3 * p)
        pos = self.origin + np.outer(self.x * self.w, right) + np.outer(p * self.h * 0.12, [0, 0, 1.0])
        v = np.empty((n, 4, 3))
        v[:, 0] = pos - np.outer(ww, right)
        v[:, 1] = pos + np.outer(ww, right)
        v[:, 2] = pos + np.outer(ww, right) + np.outer(hh, [0, 0, 1.0])
        v[:, 3] = pos - np.outer(ww, right) + np.outer(hh, [0, 0, 1.0])
        self.me.vertices.foreach_set('co', v.ravel())
        self.me.update()
