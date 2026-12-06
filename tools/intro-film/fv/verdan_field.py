"""
Akt III (Stufe C2): ein gemaltes Kornfeld. Statt spitzer Einzelhalme (die als Scherben lasen und in der Bewegung
flimmerten) stehen gezeichnete Bueschel auf Karten: Halme mit Blatt, Aehren als Mandeln mit Lichtseite, Schattenkante,
Kornkerben und Grannen, alles mit braunem Tuschestrich. Nah an der Kamera wenige grosse Halme (grob), weiter hinten
dichte Bueschel mit vielen kleinen Aehren; noch weiter malt der Boden das Feld. Die Karten liegen von hinten nach vorn
in einem Netz (weiche Kanten, kein Flimmern) und wiegen sich als ein Feld im Wind (gleiche Welle fuer Nachbarn).
Act III (stage C2): a painted grain field. Instead of spiky single blades (which read as shards and shimmered in
motion) drawn tufts stand on cards: stalks with a leaf, ears as almonds with a lit side, a shade edge, kernel notches
and awns, all with a brown ink stroke. Close to the camera few large stalks (coarse), further back dense tufts with many
small ears; further still the ground paints the field. The cards lie back to front in one mesh (soft edges, no
flicker) and sway as one field in the wind (the same wave for neighbours).
"""
import math
import os

import bpy
import numpy as np

from . import anime as A
from . import world as W


def _seg_dist(X, Y, P):
    """Abstand jedes Bildpunkts zur Linienfolge P (n, 2) und die Lage entlang (0..1) / distance of every pixel to the polyline P and the place along it"""
    best = np.full(X.shape, 1e9)
    along = np.zeros(X.shape)
    tot = np.sum(np.hypot(*np.diff(P, axis=0).T))
    acc = 0.0
    for a, b in zip(P[:-1], P[1:]):
        d = b - a
        ll = float(d @ d) or 1e-9
        u = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / ll, 0, 1)
        dist = np.hypot(X - a[0] - u * d[0], Y - a[1] - u * d[1])
        m = dist < best
        best[m] = dist[m]
        along[m] = (acc + u[m] * math.sqrt(ll)) / tot
        acc += math.sqrt(ll)
    return best, along


class _Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.rgb = np.zeros((h, w, 3), np.float32)
        self.a = np.zeros((h, w), np.float32)
        self.Y, self.X = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5

    def _box(self, pts, pad):
        x0, y0 = np.floor(pts.min(0) - pad).astype(int)
        x1, y1 = np.ceil(pts.max(0) + pad).astype(int)
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(self.w, x1), min(self.h, y1)
        return slice(y0, y1), slice(x0, x1)

    def put(self, sl, cover, col):
        """cover 0..1 (weiche Kante) mit Farbe col ueber das Bild legen / lay cover with colour col over the picture"""
        c = np.clip(cover, 0, 1)[..., None]
        self.rgb[sl] = self.rgb[sl] * (1 - c) + np.asarray(col, np.float32) * c
        self.a[sl] = np.maximum(self.a[sl], c[..., 0])

    def stroke(self, P, width, col, w1=None):
        """Strich entlang P, Breite width (unten) bis w1 (oben) / stroke along P, width at the start to w1 at the end"""
        P = np.asarray(P, np.float32)
        w1 = width if w1 is None else w1
        sl = self._box(P, max(width, w1) + 2)
        X, Y = self.X[sl], self.Y[sl]
        if X.size == 0:
            return
        d, u = _seg_dist(X, Y, P)
        r = (width + (w1 - width) * u) * 0.5
        self.put(sl, r + 0.5 - d, col)

    def almond(self, c, axis, length, half, col, light, shade, ink, ink_w, notches=5, notch=None):
        """
        Aehre: Mandel um c entlang axis (Spitze vorn), Lichtseite links, Schattenkante rechts, Kerben, Tuscheumriss.
        Ear: an almond round c along axis (tip in front), lit side left, shade edge right, notches, ink outline.
        """
        c = np.asarray(c, np.float32)
        d = np.asarray(axis, np.float32)
        d /= np.linalg.norm(d)
        n = np.array([-d[1], d[0]], np.float32)
        ends = np.stack([c - d * length * 0.5, c + d * length * 0.5])
        sl = self._box(ends, half + ink_w + 2)
        X, Y = self.X[sl] - c[0], self.Y[sl] - c[1]
        if X.size == 0:
            return
        u = (X * d[0] + Y * d[1]) / (length * 0.5)
        v = X * n[0] + Y * n[1]
        prof = np.where(u > 0, np.clip(1 - u, 0, 1) ** 0.85, np.clip(1 - u * u, 0, 1) ** 0.6)
        wid = half * prof
        inside = wid - np.abs(v)
        # Tusche: der Rand / ink: the rim
        self.put(sl, np.clip(inside + ink_w + 0.5, 0, 1) * (u > -1.02) * (u < 1.02), ink)
        self.put(sl, np.clip(inside + 0.5, 0, 1), col)
        # Lichtseite (v < 0 ist links bei aufrechter Aehre) / lit side
        lit = np.clip(inside + 0.5, 0, 1) * np.clip(-v - wid * 0.1 + 0.5, 0, 1)
        self.put(sl, lit, light)
        sh = np.clip(inside + 0.5, 0, 1) * np.clip(v - wid * 0.45 + 0.5, 0, 1)
        self.put(sl, sh, shade)
        # Kerben: kurze schraege Striche je Kornpaar, in einem dunkleren Goldton (keine Schraffur) / notches: short slanted strokes per kernel pair, in a darker gold (no hatching)
        notch = shade if notch is None else notch
        for k in range(notches):
            uu = -0.62 + 1.3 * (k + 0.5) / notches
            p0 = c + d * uu * length * 0.5
            w_ = half * (np.clip(1 - uu, 0, 1) ** 0.85 if uu > 0 else (1 - uu * uu) ** 0.6)
            for sgn in (-1, 1):
                q = p0 + n * sgn * w_ * 0.78 + d * length * 0.06
                self.stroke([p0 + n * sgn * w_ * 0.12, q], ink_w * 0.7, notch)

    def out(self, down=2):
        h, w = self.h // down, self.w // down
        rgb = self.rgb[:h * down, :w * down].reshape(h, down, w, down, 3)
        a = self.a[:h * down, :w * down].reshape(h, down, w, down)
        aa = a.mean((1, 3))
        # vormultipliziert mitteln, dann wieder teilen (keine dunklen Saeume) / average premultiplied, then divide (no dark fringes)
        pm = (rgb * a[..., None]).mean((1, 3)) / np.maximum(aa[..., None], 1e-4)
        return np.concatenate([pm, aa[..., None]], 2)


def _mass(cv, R, x0, cw, ch, down, gold, light, shade, sep, stem):
    """
    Ein Feldstueck fuer die Mitte des Felds: keine Tusche, keine Grannen. Ein ruhiger Koerper im Goldton, oben eine Reihe
    runder Aehrenkoepfe mit Lichtseite und Schattenkante, getrennt durch eine duenne dunklere Goldlinie; unten wenige
    Halmlinien. Von weitem lesen sich viele davon als Tonflaeche mit gewellter Oberkante statt als graues Rauschen.
    A piece of field for the mid distance: no ink, no awns. A calm body in the gold tone, on top a row of round ear heads
    with a lit side and a shade edge, separated by a thin darker gold line; a few stalk lines below. From afar many of
    them read as a tone area with a scalloped top edge instead of grey noise.
    """
    n = int(R.integers(5, 8))
    top = ch * (1.0 - R.uniform(0.56, 0.64))
    m = cw * 0.07
    xs = np.linspace(x0 + m, x0 + cw - m, n + 1)
    heads = []
    for k in range(n):
        cx = (xs[k] + xs[k + 1]) * 0.5 + R.uniform(-0.1, 0.1) * (xs[1] - xs[0])
        ln_ = ch * R.uniform(0.15, 0.2)
        heads.append((cx, top + R.uniform(-0.035, 0.035) * ch, ln_, (xs[1] - xs[0]) * R.uniform(0.5, 0.6), R.uniform(-0.16, 0.16)))
    # Koerper: unter den Koepfen, Seiten folgen den aeusseren Koepfen / the body: below the heads, its sides follow the outer heads
    y0 = int(top)
    sl = (slice(y0, ch), slice(int(x0 + m * 0.6), int(x0 + cw - m * 0.6)))
    X, Y = cv.X[sl], cv.Y[sl]
    edge = np.minimum(X - (x0 + m * 0.6), (x0 + cw - m * 0.6) - X)
    cv.put(sl, np.minimum(edge * 0.5, (Y - top) * 0.5), gold)
    # Schattenfuss: das untere Drittel dunkler (steht im Schatten der Nachbarn) / shade foot: the lower third darker
    cv.put(sl, np.minimum(edge * 0.5, (Y - (top + (ch - top) * 0.8)) * 0.5), shade)
    for k in range(int(R.integers(3, 5))):
        bx = x0 + cw * R.uniform(0.15, 0.85)
        cv.stroke([(bx, ch), (bx + R.uniform(-0.03, 0.03) * cw, top + ch * 0.12)], 2.6 * down, stem, 1.6 * down)
    for (cx, cy, ln_, hw, lean) in sorted(heads, key=lambda h: -h[1]):
        cv.almond((cx, cy), (math.sin(lean), -math.cos(lean)), ln_, hw, gold, light, shade, sep, 1.1 * down, notches=0)


def paint_tufts(seed, cell=(220, 440), coarse=4, dense=4, down=2, mass=4):
    """
    Atlas der Bueschel: coarse grobe (3-5 Halme, grosse Aehren), dense dichte (9-14 Halme), mass ruhige Feldstuecke ohne
    Tusche fuer die Mitte des Felds. Rueckgabe RGBA (oben zuerst).
    Atlas of the tufts: coarse ones (3-5 stalks, big ears), dense ones (9-14 stalks), mass calm pieces of field without
    ink for the mid distance. Returns RGBA (top row first).
    """
    c = A.cmix
    R = np.random.default_rng(seed)
    cw, ch = cell[0] * down, cell[1] * down
    n = coarse + dense
    cv = _Canvas(cw * (n + mass), ch)
    ink = c('soil500', 'ink700', 0.55)
    golds = [(c('steppe300', 'sunDawn', 0.4), c('yellow400', 'paper50', 0.35), c('khaki500', 'sunDawn', 0.25)),
             (c('steppe300', 'yellow400', 0.3), c('paper50', 'yellow400', 0.45), c('khaki500', 'steppe300', 0.3)),
             (c('sunDawn', 'steppe300', 0.45), c('yellow400', 'paper50', 0.5), c('khaki500', 'soil500', 0.2))]
    stem_cols = (c('steppe300', 'khaki500', 0.5), c('khaki500', 'steppe300', 0.3), c('khaki500', 'olive500', 0.3))
    for i in range(n):
        x0 = i * cw
        big = i < coarse
        m = int(R.integers(6, 10)) if big else int(R.integers(13, 20))
        order = sorted(range(m), key=lambda _: R.random())
        for j, _ in enumerate(order):
            back = j < m * 0.45
            bx = x0 + cw * (0.5 + R.uniform(-0.18, 0.18))
            hgt = ch * R.uniform(0.6, 0.72) if big else ch * R.uniform(0.5, 0.7)
            lean = R.uniform(-0.28, 0.28) * cw
            top = np.array([bx + lean, ch - hgt], np.float32)
            mid = np.array([bx + lean * 0.35 + R.uniform(-4, 4) * down, ch - hgt * 0.5], np.float32)
            base = np.array([bx, ch + 2.0], np.float32)
            t = np.linspace(0, 1, 9)[:, None]
            P = (1 - t) ** 2 * base + 2 * (1 - t) * t * mid + t * t * top
            sw = (3.4 if big else 2.4) * down
            g = golds[int(R.integers(0, 3))]
            dim = 0.82 if back else 1.0
            stem = np.asarray(stem_cols[int(R.integers(0, 3))]) * dim
            cv.stroke(P, sw + 2.2 * down, ink, sw * 0.7 + 2.0 * down)
            cv.stroke(P, sw, stem, sw * 0.6)
            # Blatt: ein Bogen vom Halm nach aussen / leaf: an arc from the stalk outwards
            if R.random() < (0.6 if big else 0.3):
                k = int(R.integers(3, 6))
                side = R.choice([-1, 1])
                a0 = P[k]
                L_ = hgt * R.uniform(0.2, 0.32)
                tip = a0 + np.array([side * L_ * 0.75, L_ * 0.05], np.float32)
                ctl = a0 + np.array([side * L_ * 0.35, -L_ * 0.4], np.float32)
                LP = (1 - t) ** 2 * a0 + 2 * (1 - t) * t * ctl + t * t * tip
                cv.stroke(LP, sw * 1.6 + 2.0 * down, ink, 1.0 * down)
                cv.stroke(LP, sw * 1.3, np.asarray(stem_cols[0]) * dim, 0.4 * down)
            # Aehre am Ende: Kornpaare wechselnd links und rechts der Spindel (je eine kleine Mandel mit Licht- und
            # Schattenseite und duenner Tusche), aus jedem Korn eine lange Granne; oben ein Endkorn
            # the ear at the end: kernel pairs alternating left and right of the rachis (each a small almond with a lit
            # and a shade side and thin ink), a long awn from every kernel; an end kernel on top
            d = P[-1] - P[-3]
            d = d / np.linalg.norm(d)
            elen = hgt * (R.uniform(0.13, 0.16) if big else R.uniform(0.12, 0.15))
            nrm = np.array([-d[1], d[0]], np.float32)
            nk = 5
            awn_c = np.asarray(g[2]) * 0.8 + ink * 0.2
            kern = []
            for k in range(nk):
                u = k / (nk - 0.4)
                for sgn in ((-1, 1) if k % 2 == 0 else (1, -1)):
                    tilt = 0.42 * sgn * (1.0 - 0.4 * u)
                    ax = d * math.cos(tilt) + nrm * math.sin(tilt)
                    c_ = P[-1] + d * elen * (0.12 + 0.8 * u) + nrm * sgn * elen * 0.075 * (1.0 - 0.35 * u)
                    kern.append((c_, ax, elen * 0.3 * (1.0 - 0.25 * u), elen * 0.1 * (1.0 - 0.2 * u)))
            top_c = P[-1] + d * elen * 1.02
            kern.append((top_c, d, elen * 0.26, elen * 0.085))
            for (c_, ax, ln_, hw) in kern:
                tip = c_ + ax * ln_ * 0.5
                q = tip + ax * elen * R.uniform(0.9, 1.4) + nrm * R.uniform(-0.05, 0.05) * elen
                cv.stroke([tip, q], 1.3 * down, awn_c, 0.45 * down)
            for (c_, ax, ln_, hw) in kern:
                cv.almond(c_, ax, ln_, hw, np.asarray(g[0]) * dim, np.asarray(g[1]) * (0.9 if back else 1.0), np.asarray(g[2]) * dim, ink, 0.9 * down, notches=0)
    for i in range(mass):
        g = golds[i % 3]
        _mass(cv, R, (n + i) * cw, cw, ch, down, np.asarray(g[0]), np.asarray(g[1]), np.asarray(g[2]), np.asarray(c(g[2], 'soil500', 0.3)), np.asarray(stem_cols[1]))
    return cv.out(down)


# Tonbaender der Feldmitte: Licht, Mitte, Schatten als Faktor auf das Gold (flache Stufen, keine Verlaeufe)
# the mid field's tone bands: lit, mid, shade as a factor on the gold (flat steps, no gradients)
BANDS = ((1.08, 1.06, 0.98), (0.96, 0.9, 0.76), (0.78, 0.7, 0.6))


def band(x, y, cam):
    """0 Licht, 1 Mitte, 2 Schatten: ruhige Baender quer zum Blick, zur Ferne gestaucht wie die Perspektive / calm bands across the view"""
    d = math.hypot(x - cam[0], y - cam[1])
    v = math.sin(8.2 * math.log(max(d, 1.0)) + 0.9 * math.sin(x * 0.11 + 0.4) + 0.5 * math.sin(x * 0.047 + y * 0.02))
    return 0 if v > 0.25 else (2 if v < -0.55 else 1)


class Field:
    """
    Kornfeld aus gemalten Bueschel-Karten. keep(x, y) -> im Feld; cam = Kamerastandpunkt (Karten zu ihm gedreht);
    hz = Hoehenfunktion; d = (naechste, fernste Entfernung); fov = halber Blickwinkel (Grad) um die Blickrichtung aim.
    A grain field of painted tuft cards. keep(x, y) -> in the field; cam = camera position (cards turned to it); hz =
    height function; d = (nearest, farthest distance); fov = half the view angle (degrees) round the view direction aim.
    """

    def __init__(self, shot, name, keep, cam, aim, hz, n=2400, d=(1.3, 42.0), fov=40.0, seed=5, height=(0.95, 1.15), coarse_until=5.5, mass_from=(5.6, 8.5)):
        R = np.random.default_rng(seed)
        if os.environ.get('FV_VF'):
            _v = [float(q) for q in os.environ['FV_VF'].split(',')]
            coarse_until, mass_from = _v[0], (_v[1], _v[2])
        img = paint_tufts(seed + 11)
        tex = W.image(name + '_tufts', img)
        tex.alpha_mode = 'STRAIGHT'
        ncell = 12
        cam = np.asarray(cam, np.float64)
        yaw0 = math.atan2(aim[0] - cam[0], aim[1] - cam[1])
        pts = []
        tries = 0
        while len(pts) < n and tries < n * 40:
            tries += 1
            dist = d[0] * (d[1] / d[0]) ** R.random()
            ang = yaw0 + math.radians(R.uniform(-fov, fov))
            x, y = cam[0] + math.sin(ang) * dist, cam[1] + math.cos(ang) * dist
            if keep(x, y):
                pts.append((dist, x, y))
        pts.sort(key=lambda p: -p[0])
        mb = W.MeshB()
        self.base, self.top = [], []
        for (dist, x, y) in pts:
            z = hz(x, y)
            near = dist < coarse_until
            # Mitte des Felds: ruhige Feldstuecke in Tonbaendern statt gezeichneter Bueschel (Uebergang gestreut)
            # the mid field: calm pieces in tone bands instead of drawn tufts (a scattered transition)
            far = (not near) and dist > mass_from[0] + (mass_from[1] - mass_from[0]) * R.random()
            cell = int(R.integers(0, 4)) if near else (int(R.integers(8, 12)) if far else int(R.integers(4, 8)))
            h = R.uniform(*height) * (1.08 if near else 1.0)
            w = h * 0.5 * (1.0 if near else R.uniform(1.0, 1.5)) * (1.5 if far else 1.0)
            u0 = cell / ncell
            # Lichtwellen uebers Feld (ruhige Flecken an Weltkoordinaten), dazu je Karte ein wenig Streuung
            # light waves across the field (calm patches at world coordinates), plus a little scatter per card
            wave = 0.5 + 0.5 * math.sin(x * 0.21 + y * 0.09 + 0.6) * math.cos(y * 0.13 - x * 0.05)
            k_ = 0.84 + 0.24 * wave + R.uniform(-0.04, 0.04)
            tint = (min(1.08, k_ * 1.02), min(1.06, k_), min(1.0, k_ * 0.95))
            if far:
                tint = BANDS[band(x, y, cam)]
            k = len(mb.v)
            # leicht in den Boden gesenkt (kein Spalt) / sunk slightly into the ground (no gap)
            mb.card((x, y, z + h / 2 - 0.08), w, h, (cam[0], cam[1], z + h / 2), tint, alpha=1.0, uvr=(u0, 0.0, u0 + 1.0 / ncell, 1.0), up=(0, 0, 1))
            self.base.append(k)
            self.top.append((k + 2, k + 3))
        self.mat = W.sprite_mat(name + '_mat', tex=tex, attr_col=True)
        self.ob = mb.build(shot, name, [self.mat], weld=False, shadow=False)
        self.me = self.ob.data
        co = np.empty(len(self.me.vertices) * 3, np.float32)
        self.me.vertices.foreach_get('co', co)
        self.P0 = co.reshape(-1, 3).astype(np.float64)
        tops = np.array([i for pair in self.top for i in pair], np.int64)
        self.tops = tops
        self.count = len(pts)

    def update(self, t, strength=1.0):
        """Wind: die oberen Ecken wiegen mit einer ruhigen Welle quer uebers Feld / wind: the top corners sway with a calm wave across the field"""
        P = self.P0.copy()
        q = P[self.tops]
        ph = q[:, 0] * 0.35 + q[:, 1] * 0.22 - t * 1.9
        sway = (0.05 * np.sin(ph) + 0.022 * np.sin(ph * 1.7 + 0.8) + 0.03) * strength
        P[self.tops, 0] -= sway
        P[self.tops, 1] -= sway * 0.25
        P[self.tops, 2] -= np.abs(sway) * 0.15
        self.me.vertices.foreach_set('co', P.astype(np.float32).ravel())
        self.me.update()
