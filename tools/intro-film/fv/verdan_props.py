"""
Gezeichnete Requisiten fuer die Nacharbeit der Akte I-II und fuer Akt III (Stufe C1): Kisten aus Brettern mit Leisten,
Strebe und Schablonenzeichen, runde gemalte Buesche aus mehreren Kugeln, Bossenwerk (einzelne Quader mit Fase und
versetzten Fugen), Pilaster mit Basis und Kapitell, Gesimse, Wandlaternen, Plakate und Wasserflecken als gemalte
Karten. Alles aus Tokens, deterministisch ueber den Zufallsgenerator des Aufrufers.
Drawn props for the polish of acts I-II and for act III (stage C1): crates of boards with battens, a brace and
stencil marks, round painted bushes from several balls, rustication (single blocks with a chamfer and staggered
joints), pilasters with base and capital, cornices, wall lanterns, posters and water stains as painted cards. All from
tokens, deterministic through the caller's random generator.
"""
import math

import numpy as np

from . import anime as A
from . import world as W


def _dk(c, k):
    return np.asarray(A.hexc(c) if isinstance(c, str) else c, np.float32) * k


def crate(mb, R, w, d, h, color, stencil=None, slats=3, brace=True):
    """
    Kiste im Ursprung (Boden z = 0, Mitte xy = 0): Korpus, auf jeder Seite Bretter mit Fugen (leicht vorstehend),
    Eckleisten, eine Diagonalstrebe vorn und hinten, Deckelbretter, Schablonenzeichen (Pfeile, Ring, Balken) in dunkler
    Farbe auf der Vorderseite. / A crate at the origin (bottom z = 0, centre xy = 0): body, on every side boards with
    joints (slightly proud), corner battens, a diagonal brace front and back, lid boards, stencil marks (arrows, ring,
    bars) in a dark colour on the front.
    """
    c0 = np.asarray(A.hexc(color) if isinstance(color, str) else color, np.float32)
    dark = _dk(c0, 0.62)
    mb.box(-w / 2, -d / 2, 0.0, w / 2, d / 2, h, _dk(c0, 0.9), top=_dk(c0, 0.8))
    e = 0.018
    gap = 0.012
    old = mb.ink
    mb.ink = 0.45
    # Bretter: waagerecht auf den vier Seiten, je eins im Ton leicht anders / boards: horizontal on the four sides, each a slightly different tone
    bh = (h - gap * (slats - 1)) / slats
    for k in range(slats):
        z0, z1 = k * (bh + gap), k * (bh + gap) + bh
        tone = c0 * (0.94 + 0.1 * R.random())
        mb.box(-w / 2 + 0.02, -d / 2 - e, z0, w / 2 - 0.02, -d / 2, z1, tone, sides='s', cap=False)
        mb.box(-w / 2 + 0.02, d / 2, z0, w / 2 - 0.02, d / 2 + e, z1, tone, sides='n', cap=False)
        mb.box(-w / 2 - e, -d / 2 + 0.02, z0, -w / 2, d / 2 - 0.02, z1, tone, sides='w', cap=False)
        mb.box(w / 2, -d / 2 + 0.02, z0, w / 2 + e, d / 2 - 0.02, z1, tone, sides='e', cap=False)
    # Deckelbretter / lid boards
    nl = max(2, int(round(w / 0.24)))
    lw_ = (w - gap * (nl - 1)) / nl
    for k in range(nl):
        x0 = -w / 2 + k * (lw_ + gap)
        mb.box(x0, -d / 2, h, x0 + lw_, d / 2, h + e, c0 * (0.92 + 0.12 * R.random()), sides='')
    # Eckleisten / corner battens
    bt = 0.05
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.box(sx * w / 2 - bt / 2 + sx * e, sy * d / 2 - bt / 2 + sy * e, 0.0, sx * w / 2 + bt / 2 + sx * e, sy * d / 2 + bt / 2 + sy * e, h + e, dark)
    # Strebe / brace
    if brace:
        for sy in (-1, 1):
            yy = sy * (d / 2 + e * 1.6)
            pts = [(-w / 2 + bt, yy, bt), (-w / 2 + bt * 1.8, yy, bt), (w / 2 - bt, yy, h - bt), (w / 2 - bt * 1.8, yy, h - bt)]
            mb.face(pts if sy < 0 else pts[::-1], _dk(c0, 0.78))
    # Schablonenzeichen / stencil marks
    if stencil is not None:
        ink = np.asarray(A.hexc(stencil) if isinstance(stencil, str) else stencil, np.float32)
        y = -d / 2 - e * 2.2
        kind = int(R.integers(0, 3))
        cx, cz = 0.0, h * 0.52
        s = min(w, h) * 0.3
        if kind == 0:
            # zwei Pfeile nach oben / two arrows pointing up
            for dx in (-s * 0.6, s * 0.6):
                mb.face([(cx + dx - s * 0.08, y, cz - s * 0.6), (cx + dx + s * 0.08, y, cz - s * 0.6), (cx + dx + s * 0.08, y, cz + s * 0.15), (cx + dx - s * 0.08, y, cz + s * 0.15)], ink)
                mb.face([(cx + dx - s * 0.32, y, cz + s * 0.12), (cx + dx + s * 0.32, y, cz + s * 0.12), (cx + dx, y, cz + s * 0.62)], ink)
        elif kind == 1:
            # Ring mit Balken (Handelszeichen) / a ring with a bar (trade mark)
            n = 16
            for i in range(n):
                a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                if i % 4 == 3:
                    continue
                mb.face([(cx + s * 0.62 * math.cos(a0), y, cz + s * 0.62 * math.sin(a0)), (cx + s * 0.62 * math.cos(a1), y, cz + s * 0.62 * math.sin(a1)),
                         (cx + s * 0.44 * math.cos(a1), y, cz + s * 0.44 * math.sin(a1)), (cx + s * 0.44 * math.cos(a0), y, cz + s * 0.44 * math.sin(a0))], ink)
            mb.face([(cx - s * 0.9, y, cz - s * 0.08), (cx + s * 0.9, y, cz - s * 0.08), (cx + s * 0.9, y, cz + s * 0.08), (cx - s * 0.9, y, cz + s * 0.08)], ink)
        else:
            # Schriftbalken wie Schablonenbuchstaben (Gruppen kurzer Balken mit Luecken) / bars like stencil letters
            x = -w * 0.36
            while x < w * 0.34:
                bw = float(R.uniform(0.03, 0.07)) * w / 0.8
                mb.face([(x, y, cz - s * 0.25), (x + bw, y, cz - s * 0.25), (x + bw, y, cz + s * 0.25), (x, y, cz + s * 0.25)], ink)
                x += bw + 0.025
            mb.face([(-w * 0.36, y, cz - s * 0.55), (w * 0.34, y, cz - s * 0.55), (w * 0.34, y, cz - s * 0.45), (-w * 0.36, y, cz - s * 0.45)], ink)
    mb.ink = old


def bush(mb, R, x, y, z, r, cols, n=5, seg=18):
    """
    Runder gemalter Busch: mehrere ueberlappende Kugeln (glatt, viele Seiten), dunkler Kern, hellere Kugeln oben.
    A round painted bush: several overlapping balls (smooth, many sides), a dark core, lighter balls on top.
    """
    mb.push(x, y, z)
    for k in range(n):
        a = 2 * math.pi * k / n + R.uniform(-0.3, 0.3)
        rr = r * (0.55 + 0.25 * R.random()) if k else r * 0.85
        dx, dy = (math.cos(a) * r * 0.45, math.sin(a) * r * 0.45) if k else (0.0, 0.0)
        dz = r * (0.9 + 0.35 * R.random()) if k else r * 0.95
        col = cols[min(len(cols) - 1, 0 if k == 0 else 1 + (k % (len(cols) - 1)))]
        prof = [(0.001, -rr)] + [(rr * math.sin(t), -rr * math.cos(t)) for t in np.linspace(0.15, math.pi - 0.15, 9)] + [(0.001, rr)]
        mb.push(dx, dy, dz)
        mb.revolve(0, 0, prof, col, n=seg)
        mb.pop()
    mb.pop()


def rustication(mb, R, x0, x1, z0, z1, y, course=0.9, block=1.8, depth=0.07, color=None, skip=None):
    """
    Bossenwerk vor einer Wand (Ebene y, Blick nach -y): einzelne Quader mit Fase, Fugen versetzt, jeder Stein im Ton
    leicht anders; skip(x, z) laesst Oeffnungen frei. / Rustication in front of a wall (plane y, facing -y): single
    blocks with a chamfer, staggered joints, every stone in a slightly different tone; skip(x, z) leaves openings free.
    """
    c0 = np.asarray(A.hexc(color) if isinstance(color, str) else color, np.float32)
    j = 0.04
    row = 0
    z = z0
    while z < z1 - 0.05:
        zt = min(z1, z + course)
        x = x0 - (block * 0.5 if row % 2 else 0.0)
        while x < x1:
            xa, xb = max(x0, x + j / 2), min(x1, x + block - j / 2)
            if xb - xa > 0.15 and not (skip and skip((xa + xb) / 2, (z + zt) / 2)):
                tone = c0 * (0.92 + 0.12 * R.random())
                # Fase: vordere Flaeche kleiner als der Grund / chamfer: the front face smaller than the base
                f = 0.05
                za, zb = z + j / 2, zt - j / 2
                mb.box(xa, y - depth * 0.5, za, xb, y, zb, _dk(tone, 0.86), sides='sew', cap=True)
                mb.face([(xa, y - depth * 0.5, za), (xb, y - depth * 0.5, za), (xb - f, y - depth, za + f), (xa + f, y - depth, za + f)], _dk(tone, 0.8))
                mb.face([(xa + f, y - depth, zb - f), (xb - f, y - depth, zb - f), (xb, y - depth * 0.5, zb), (xa, y - depth * 0.5, zb)], _dk(tone, 1.05))
                mb.face([(xa + f, y - depth, za + f), (xb - f, y - depth, za + f), (xb - f, y - depth, zb - f), (xa + f, y - depth, zb - f)], tone)
            x += block
        z = zt
        row += 1


def pilaster(mb, x, y, z0, z1, w, color, trim):
    """Pilaster vor der Wand: Basis, Schaft mit Kanneluren (Rillen als Leisten), Kapitell / pilaster: base, fluted shaft, capital"""
    mb.box(x - w / 2 - 0.12, y - 0.32, z0, x + w / 2 + 0.12, y, z0 + 0.45, trim)
    mb.box(x - w / 2 - 0.06, y - 0.27, z0 + 0.45, x + w / 2 + 0.06, y, z0 + 0.6, trim)
    mb.box(x - w / 2, y - 0.22, z0 + 0.6, x + w / 2, y, z1 - 0.55, color)
    old = mb.ink
    mb.ink = 0.3
    for k in range(1, 4):
        xx = x - w / 2 + k * w / 4
        mb.box(xx - 0.02, y - 0.235, z0 + 0.75, xx + 0.02, y - 0.22, z1 - 0.7, _dk(color, 0.78))
    mb.ink = old
    mb.box(x - w / 2 - 0.08, y - 0.28, z1 - 0.55, x + w / 2 + 0.08, y, z1 - 0.38, trim)
    mb.box(x - w / 2 - 0.18, y - 0.36, z1 - 0.38, x + w / 2 + 0.18, y, z1, trim)


def cornice(mb, x0, x1, y, z, color, depth=0.6):
    """Gesims: drei Lagen, nach oben weiter vorstehend, dazwischen Zahnschnitt / cornice: three courses, projecting further upward, dentils between"""
    mb.box(x0, y - depth * 0.35, z, x1, y, z + 0.18, _dk(color, 0.9))
    old = mb.ink
    mb.ink = 0.35
    for xx in np.arange(x0 + 0.1, x1 - 0.1, 0.32):
        mb.box(float(xx), y - depth * 0.55, z + 0.18, float(xx) + 0.16, y - depth * 0.35, z + 0.34, _dk(color, 0.95))
    mb.ink = old
    mb.box(x0, y - depth * 0.6, z + 0.34, x1, y, z + 0.5, color)
    mb.box(x0, y - depth, z + 0.5, x1, y, z + 0.72, _dk(color, 1.05))


def wall_lamp(mb, cam, x, y, z, color, dark, halo_mat=None, size=1.0):
    """Wandlaterne: Konsole, Glasgehaeuse (leuchtet), Dach, Lichthof / wall lantern: bracket, glass case (lit), roof, halo"""
    s = size
    mb.tube((x, y, z + 0.2 * s), (x, y - 0.5 * s, z + 0.35 * s), 0.035 * s, dark, n=4)
    mb.tube((x, y, z - 0.25 * s), (x, y - 0.42 * s, z + 0.3 * s), 0.025 * s, dark, n=4)
    mb.revolve(x, y - 0.5 * s, [(0.001, z - 0.18 * s), (0.12 * s, z - 0.16 * s), (0.16 * s, z + 0.18 * s), (0.001, z + 0.2 * s)], color, n=6, emit=1.0)
    mb.revolve(x, y - 0.5 * s, [(0.2 * s, z + 0.2 * s), (0.04 * s, z + 0.36 * s), (0.001, z + 0.4 * s)], dark, n=6)
    if halo_mat is not None:
        mb.card((x, y - 0.55 * s, z), 2.4 * s, 2.4 * s, cam, color, mat=halo_mat, alpha=0.5, hsh=0.5)


def poster_image(name, seed, size=(256, 360), kind=0):
    """
    Plakat als Bild (RGBA): Papierton, Rahmenlinie, Bildfeld (Schiff, Stern oder Balken), Schriftzeilen als Striche,
    eingerissene Ecke, Kleisterflecken. / A poster as a picture (RGBA): paper tone, frame line, a picture field (ship,
    star or bars), lines of writing as strokes, a torn corner, paste stains.
    """
    w, h = size
    R = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    papers = [A.cmix('paper100', 'sand300', 0.3), A.cmix('paper200', 'meridonOrange', 0.18), A.cmix('paper100', 'meridonTeal', 0.15)]
    inks = [A.cmix('red700', 'ink700', 0.25), A.cmix('meridonTeal', 'ink700', 0.35), A.cmix('ink700', 'sky800', 0.3)]
    pc, ic = papers[kind % 3], inks[kind % 3]
    img = np.empty((h, w, 4), np.float32)
    img[..., :3] = pc
    img[..., 3] = 1.0
    nz = A.fbm(h, w, 30.0, seed, 3)
    img[..., :3] *= (0.9 + 0.14 * nz)[..., None]

    def rect(x0, y0, x1, y1, c, a=1.0):
        m = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
        img[m, :3] = img[m, :3] * (1 - a) + np.asarray(c) * a
    rect(8, 8, w - 8, 12, ic)
    rect(8, h - 12, w - 8, h - 8, ic)
    rect(8, 8, 12, h - 8, ic)
    rect(w - 12, 8, w - 8, h - 8, ic)
    # Bildfeld / picture field
    fy0, fy1 = h * 0.12, h * 0.52
    rect(22, fy0, w - 22, fy1, A.cmix('paper50', 'sunDusk', 0.3))
    if kind % 3 == 0:
        # Schiff / a ship
        hull = (yy > fy1 - 0.12 * h) & (yy < fy1 - 0.05 * h) & (np.abs(xx - w / 2) < w * 0.32 - (yy - (fy1 - 0.12 * h)) * 0.6)
        img[hull, :3] = ic
        rect(w * 0.42, fy1 - 0.2 * h, w * 0.52, fy1 - 0.12 * h, ic)
        rect(w * 0.46, fy1 - 0.27 * h, w * 0.5, fy1 - 0.2 * h, ic)
    elif kind % 3 == 1:
        cx, cy = w / 2, (fy0 + fy1) / 2
        ang = np.arctan2(yy - cy, xx - cx)
        rr = np.hypot(xx - cx, yy - cy)
        star = rr < (0.1 * h) * (0.55 + 0.45 * np.cos(ang * 5) ** 8)
        img[star, :3] = ic
    else:
        for k in range(4):
            rect(30, fy0 + 12 + k * 22, w - 30 - k * 20, fy0 + 24 + k * 22, ic)
    # Schriftzeilen / lines of writing
    y = h * 0.58
    big = True
    while y < h * 0.9:
        x = 22.0
        th = 12 if big else 6
        while x < w - 30:
            bw = float(R.uniform(8, 30)) * (1.3 if big else 1.0)
            rect(x, y, min(x + bw, w - 22), y + th, ic if big else A.cmix('ink700', 'smoke700', 0.3))
            x += bw + 6
        y += th + (10 if big else 7)
        big = False
    # eingerissene Ecke und Kleister / a torn corner and paste
    torn = (xx + yy * 0.8 < 26 + 10 * nz) if kind % 2 else ((w - xx) + (h - yy) * 0.7 < 30 + 12 * nz)
    img[torn, 3] = 0.0
    stain = A.fbm(h, w, 14.0, seed + 3, 2) > 0.66
    img[stain, :3] *= 0.86
    return W.image(name, img)


def stains_image(name, seed, size=(1024, 512), moss=True):
    """
    Wasserflecken (RGBA): dunkle Laeufe von oben, die nach unten auslaufen, Moos am Fuss; fuer eine Karte vor einer Wand.
    Water stains (RGBA): dark runs from the top fading downward, moss at the foot; for a card in front of a wall.
    """
    w, h = size
    R = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.zeros((h, w), np.float32)
    for _ in range(int(w / 40)):
        cx = R.uniform(0, w)
        wd = R.uniform(6, 30)
        ln = R.uniform(0.25, 0.9) * h
        prof = np.clip(1 - np.abs(xx - cx - 6 * np.sin(yy / 37.0 + cx)) / wd, 0, 1) ** 0.7 * np.clip(1 - yy / ln, 0, 1) ** 1.4
        a = np.maximum(a, prof * R.uniform(0.35, 0.7))
    nz = A.fbm(h, w, 24.0, seed, 3)
    a *= 0.7 + 0.5 * nz
    a = np.where(a > 0.18, np.clip(a, 0.3, 0.55), a * 0.6)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = A.cmix('ink700', 'sky800', 0.4)
    img[..., 3] = a
    if moss:
        mm = (yy > h * (0.82 + 0.12 * nz)) & (A.fbm(h, w, 10.0, seed + 5, 2) > 0.45)
        img[mm, :3] = A.cmix('olive700', 'ink700', 0.3)
        img[mm, 3] = 0.7
    return W.image(name, img)


def console(mb, x, w, y_wall, y_front, z_top, z_bot, color, face=-1):
    """
    Volutenkonsole unter einer Platte: Seitenansicht als Kurve (oben weit vorstehend, nach unten in einer Hohlkehle zur
    Wand zurueck, unten eine kleine Schnecke), in x um w breit ausgezogen; face = -1: die Konsole steht vor einer Wand,
    die nach -y blickt. Ersetzt gestufte Kloetze, die im Umriss wie Treppen wirken.
    A scroll console under a slab: the side view as a curve (projecting far at the top, curving back to the wall in a
    cove, a small scroll at the bottom), extruded w wide in x; face = -1: the console stands before a wall facing -y.
    Replaces stepped blocks that read as stairs in silhouette.
    """
    dep = abs(y_front - y_wall)
    hgt = z_top - z_bot
    prof = [(0.0, 0.0), (dep, 0.0), (dep, -0.12 * hgt)]
    for t in np.linspace(0.0, 1.0, 9):
        a = t * math.pi / 2
        prof.append((dep * (1.0 - math.sin(a)) * 0.82 + 0.18 * dep * (1 - t), -0.12 * hgt - 0.7 * hgt * (1 - math.cos(a))))
    # Schnecke unten / the scroll at the bottom
    cy, cr = -0.86 * hgt, 0.1 * hgt
    for t in np.linspace(0.0, 1.6 * math.pi, 9):
        prof.append((0.16 * dep + cr * math.cos(t) * (1 - t / 6), cy - cr * math.sin(t) * (1 - t / 6)))
    prof += [(0.0, -hgt)]
    pts = [(y_wall + face * p[0], z_top + p[1]) for p in prof]
    x0, x1 = x - w / 2, x + w / 2
    c0 = np.asarray(A.hexc(color) if isinstance(color, str) else color, np.float32)
    mb.face([(x0, y, z) for (y, z) in pts][::-1], _dk(c0, 0.92))
    mb.face([(x1, y, z) for (y, z) in pts], _dk(c0, 0.92))
    for (ya, za), (yb, zb) in zip(pts[:-1], pts[1:]):
        mb.face([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], c0)


def chalk_stick(mb, R, length, r, color, seg=14, emit=0.12):
    """
    Kreidestueck entlang x: leicht unrund, ein gebrochenes Ende (zackige Bruchflaeche), ein abgeschriebenes Ende (schraeg
    und gerundet), Laengsstreifen in zwei Toenen (Korn), wenig Eigenleuchten (das Licht der Szene formt es).
    A piece of chalk along x: slightly out of round, one broken end (a jagged fracture), one worn end (slanted and
    rounded), lengthwise streaks in two tones (grain), little self glow (the scene's light shapes it).
    """
    c0 = np.asarray(A.hexc(color) if isinstance(color, str) else color, np.float32)
    rad = [r * (1.0 + 0.06 * math.sin(3 * 2 * math.pi * i / seg + 0.7) + 0.04 * R.uniform(-1, 1)) for i in range(seg)]
    rings = []
    xs = np.linspace(-length / 2, length / 2, 7)
    for k, x in enumerate(xs):
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            rr = rad[i] * (0.97 + 0.03 * math.cos(k))
            ring.append((x, rr * math.cos(a), rr * math.sin(a)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            tone = c0 * (0.9 if (i + k) % 3 == 0 else 1.0)
            mb.face([rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]], tone, emit=emit, smooth=True)
    # gebrochenes Ende: Punkte mit zufaelligem Versatz in x / broken end: points with random offsets in x
    x0 = xs[0]
    tip = (x0 - r * 0.25, 0.0, 0.0)
    for i in range(seg):
        j = (i + 1) % seg
        a, b = rings[0][i], rings[0][j]
        dz = R.uniform(-0.5, 0.5) * r
        mid = ((a[0] + b[0]) / 2 - r * 0.2 + dz * 0.3, (a[1] + b[1]) / 2 * 0.6, (a[2] + b[2]) / 2 * 0.6)
        mb.face([b, a, mid], c0 * 0.86, emit=emit)
        mb.face([mid, a, tip], c0 * 0.8, emit=emit) if i % 2 else mb.face([b, mid, tip], c0 * 0.82, emit=emit)
    # abgeschriebenes Ende: schraeg und gerundet / worn end: slanted and rounded
    x1 = xs[-1]
    cap = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        cap.append((x1 + r * 0.55 * (0.5 + 0.5 * math.cos(a)), rad[i] * 0.55 * math.cos(a), rad[i] * 0.55 * math.sin(a)))
    for i in range(seg):
        j = (i + 1) % seg
        mb.face([rings[-1][i], rings[-1][j], cap[j], cap[i]], c0 * 1.02, emit=emit, smooth=True)
    mb.face(cap[::-1], c0 * 1.04, emit=emit)
