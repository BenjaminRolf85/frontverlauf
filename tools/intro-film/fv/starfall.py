"""
Welt des Sternfalls (Anime-Schnitt, Akt IV, nur Film): die Wueste in drei Lichtern (Nacht, Feuer, violetter Morgen),
Duenen als Hoehenfunktion mit Krater und Pflugfurche, gemalter Boden mit Windrippeln, das Mutterschiff der Zyrr als
gezeichnete Architektur (Plattenzellen mit Bullaugen, Rippen, Chitin-Dornen, Kommandoturm, Bruchkante mit Decks),
ganz (Sturz) oder gebrochen (Wrack), dazu Truemmer, Brandflecken und leuchtende Pfuetzen.
World of the Starfall (anime cut, act IV, film only): the desert in three lights (night, fire, violet morning), dunes
as a height function with a crater and a plough furrow, painted ground with wind ripples, the Zyrr mothership as drawn
architecture (plate cells with portholes, ribs, chitin spines, command tower, a break edge with decks), whole (the fall)
or broken (the wreck), plus debris, scorch marks and glowing puddles.

Massstab: 1 Einheit = 1 Meter. Das Schiff hat 480 m Durchmesser (die Spielfigur nennt es "riesig"); die stehende
Haelfte ragt 225 m hoch wie eine Kathedrale. Farben nur aus Tokens (gemischt).
Scale: 1 unit = 1 metre. The ship is 480 m across; the standing half rises 225 m like a cathedral. Colours from tokens
only (mixed).
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from . import anime as A
from . import atmo as AT
from . import lib as L
from . import scenery as S
from . import world as W

c = A.cmix

# ---------- Schiff: Masse / ship: dimensions ----------
RADIUS = 240.0
H_UP = 0.22 * RADIUS       # Oberschale / upper shell
H_LO = 0.09 * RADIUS       # Unterschale / lower shell
DECKS = 5
# Kraterzentrum und Lage der stehenden Haelfte (Achse am fernen Rand) / crater centre and the standing half's pose
CRATER = (0.0, 0.0)
CRATER_R = 420.0
STAND_TILT = 78.0
STAND_SINK = 22.0


# ---------- Gemalte Plattenzellen / painted plate cells ----------
def _plate_cell(kind, seed=1):
    """
    Eine Zelle der Aussenhaut (RGB = Faktor auf die Eckenfarbe, Alpha = Bullauge, das leuchten kann). kind: 'plate'
    (Oberschale: versetzte Platten, Nietreihen, ein rundes Bullauge mit Rahmen), 'metal' (Unterschale: Rippenband,
    Waben, schmaler Schlitz), 'deck' (Bruchflaeche: Deckreihe mit Fensterband und Spanten), 'chitin' (Dornen: Wuchsringe).
    One cell of the hull (RGB = factor on the corner colour, alpha = porthole that may glow). kind: 'plate' (upper
    shell: staggered plates, rivet rows, a round porthole with a frame), 'metal' (lower shell: rib band, cells, a narrow
    slit), 'deck' (break face: a deck row with a window band and frames), 'chitin' (spines: growth rings).
    """
    S_ = 256
    rgb = np.full((S_, S_, 3), 0.9, np.float32)
    al = np.zeros((S_, S_), np.float32)
    yy, xx = np.mgrid[0:S_, 0:S_].astype(np.float32)
    X, Y = (xx + 0.5) / S_, 1.0 - (yy + 0.5) / S_
    R = np.random.default_rng(seed)

    def box(x0, y0, x1, y1, v=None, a=None):
        k = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
        if v is not None:
            rgb[k] = v
        if a is not None:
            al[k] = a
        return k

    def line_h(y, w, v):
        rgb[np.abs(Y - y) < w] = v

    def line_v(x, y0, y1, w, v):
        rgb[(np.abs(X - x) < w) & (Y >= y0) & (Y < y1)] = v

    def disc(cx, cy, r, v=None, a=None, ring=None):
        d = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2)
        k = d < r
        if ring is not None:
            k &= d > r - ring
        if v is not None:
            rgb[k] = v
        if a is not None:
            al[k] = a
        return k

    if kind == 'plate':
        # zwei Plattenreihen, die untere versetzt; Fugen als dunkle Linie mit heller Kante darunter (Licht von oben)
        # two plate rows, the lower one staggered; joints as a dark line with a light edge below it (light from above)
        box(0, 0, 1, 0.5, 0.86)
        for y in (0.0, 0.5):
            line_h(y + 0.008, 0.009, 0.5)
            line_h(y + 0.024, 0.006, 1.0)
        line_v(0.02, 0.5, 1.0, 0.008, 0.5)
        line_v(0.52, 0.0, 0.5, 0.008, 0.5)
        line_v(0.035, 0.5, 1.0, 0.005, 1.0)
        # Nietreihen entlang der Fugen / rivet rows along the joints
        for i in range(12):
            x = (i + 0.5) / 12
            disc(x, 0.05, 0.007, 0.62)
            disc(x, 0.55, 0.007, 0.62)
        # ein Bullauge je Zelle in der oberen Platte, mit dunklem Rahmen und Glanzkerbe / one porthole per cell in the upper plate
        disc(0.3, 0.75, 0.115, 0.45)
        disc(0.3, 0.75, 0.085, (0.32, 0.3, 0.42), a=1.0)
        disc(0.3, 0.75, 0.13, 0.98, ring=0.016)
        # Bauchnaht mit kurzen Spantzeichen in der unteren Platte / a belly seam with short frame marks in the lower plate
        line_h(0.27, 0.004, 0.66)
        for x in (0.62, 0.7, 0.78, 0.86):
            line_v(x, 0.2, 0.34, 0.004, 0.66)
        # Verfaerbung: lavierte Flecken (flach, harte Kante) / discolouring: washed patches (flat, hard edge)
        f = A.fbm(S_, S_, 40.0, seed + 3, 3)
        rgb[(f > 0.62) & (rgb[..., 0] > 0.8)] *= 0.93
    elif kind == 'metal':
        box(0, 0, 1, 1, 0.82)
        line_h(0.5, 0.06, 0.95)
        line_h(0.5, 0.004, 0.55)
        line_h(0.44, 0.004, 0.55)
        line_h(0.56, 0.004, 0.55)
        for i in range(6):
            x = (i + 0.5) / 6
            line_v(x, 0.0, 0.44, 0.006, 0.55)
            line_v(x, 0.56, 1.0, 0.006, 0.55)
            for y in (0.14, 0.3, 0.7, 0.86):
                disc(x + 0.06, y, 0.012, 0.6)
        box(0.18, 0.74, 0.82, 0.8, 0.4)
        box(0.2, 0.755, 0.8, 0.785, (0.3, 0.3, 0.4), a=1.0)
    elif kind == 'deck':
        # Deckreihe: Boden (hell), Fensterband (Alpha), Decke (dunkel), Spanten / deck row: floor, window band, ceiling, frames
        box(0, 0, 1, 1, 0.34)
        box(0, 0.0, 1, 0.16, 0.92)
        line_h(0.16, 0.006, 0.4)
        box(0, 0.84, 1, 1.0, 0.7)
        for i in range(4):
            x0 = i * 0.25 + 0.035
            box(x0, 0.26, x0 + 0.18, 0.72, (0.3, 0.28, 0.4), a=1.0)
            line_v(x0 - 0.017, 0.16, 0.84, 0.011, 0.62)
        line_h(0.79, 0.005, 0.5)
    elif kind == 'chitin':
        box(0, 0, 1, 1, 0.9)
        for i in range(5):
            y = (i + R.uniform(0.2, 0.8)) / 5
            line_h(y, 0.006, 0.55)
            line_h(y - 0.02, 0.004, 1.0)
        f = A.fbm(S_, S_, 30.0, seed, 3)
        rgb[f > 0.6] *= 0.88
    out = np.concatenate([rgb, al[..., None]], 2)
    return out.reshape(S_ // 2, 2, S_ // 2, 2, 4).mean((1, 3))


def ship_mats(shot, glass=None, lit_gain=1.0, win=('xenoGlow', 'zyrrAcid', 'xenoGlow', 'alienMoon300', 'xenoGlow')):
    """
    Materialsatz des Schiffs: [0] glatt (Leisten, Leuchtteile), [1] Oberschale, [2] Unterschale, [3] Decks, [4] Chitin.
    Material set of the ship: [0] plain (trims, glowing parts), [1] upper shell, [2] lower shell, [3] decks, [4] chitin.
    """
    glass = glass if glass is not None else c('ink800', 'xeno600', 0.4)
    mats = [W.arch_mat(shot, name='ship_plain')]
    for i, k in enumerate(('plate', 'metal', 'deck', 'chitin')):
        tex = W.image('ship_' + k, _plate_cell(k, seed=3 + i))
        mats.append(W.arch_mat(shot, tex=tex, name='ship_' + k, glass=glass if k != 'chitin' else None, win_cols=win, lit_gain=lit_gain))
    return mats


SH_PLAIN, SH_PLATE, SH_METAL, SH_DECK, SH_CHITIN = range(5)


# ---------- Schiff: Geometrie / ship: geometry ----------
def _up(r):
    """Hoehe der Oberschale ueber der Mittelebene bei Radius r (0..1): flache Kuppel mit Deckstufe und Randwulst / height of the upper shell"""
    base = H_UP * max(0.0, 1.0 - r * r) ** 0.62
    tier = 0.36 * H_UP * L.clamp((0.6 - r) / 0.07) ** 0.8 * max(0.0, 1.0 - (r / 0.6) ** 2) ** 0.4
    lip = 0.05 * H_UP * math.exp(-((r - 0.955) / 0.03) ** 2)
    return base + tier + lip


def _lo(r):
    return -H_LO * max(0.0, 1.0 - r * r) ** 0.7 - 0.04 * H_UP * math.exp(-((r - 0.955) / 0.03) ** 2)


class Hull:
    """
    Eine Haelfte (oder beide) der Untertasse im eigenen Rahmen: Mitte im Ursprung, Bruch entlang y = cut(x) (gezackt),
    Rand bei y = +R. MeshB-Flaechen mit Plattenzellen (u laengs des Umfangs, v radial, je 12 x 7 m), Eckenfarbe je
    Plattenring (zwei Violetttoene), Fenster nach Dichte. Bauteile: Schalen, Randwulst mit Bullaugen, Leuchtfugen,
    Chitin-Dornen, Kommandoturm mit Kuppel und Mast, Triebwerke, Bruchflaeche mit Decks, Spanten und haengenden Platten.
    One half (or both) of the saucer in its own frame: centre at the origin, the break along y = cut(x) (jagged), the
    rim at y = +R. MeshB faces with plate cells (u along the circumference, v radial, 12 x 7 m each), corner colour per
    plate ring (two violet tones), windows by density. Parts: shells, rim bulge with portholes, glowing seams, chitin
    spines, command tower with dome and mast, engines, break face with decks, frames and hanging plates.
    """

    def __init__(self, mb, seed=1, half=True, jag=1.0, tower=True, engines=False, dens=0.35, scorch=0.0, nu=96, nv=26, spines=None, spine_k=1.0, cell=(12.0, 7.0), ring=False):
        self.mb, self.R = mb, np.random.default_rng(seed)
        self.cell = cell
        # Loecher in der Oberschale (vor dem Bau gesetzt): je dict(c=(x, y), r=Radius, n=Decks, seed) / holes in the upper shell
        self.holes = [dict(h, jag=np.random.default_rng(h.get('seed', 1)).uniform(0.0, 1.0, (h.get('n', 1) + 1, 40))) for h in getattr(self, 'holes', [])]
        if spines:
            self.spine_n = spines
        self.spine_k = spine_k
        R = RADIUS
        self.half, self.jag = half, jag
        rng = self.R
        # gezackte Bruchlinie: y = cut(x) (nur fuer Haelften) / jagged break line
        xs = np.linspace(-1, 1, 33)
        cut = np.abs(np.convolve(rng.normal(0, 1, 33), np.ones(3) / 3, 'same')) * 0.07 * jag + 0.012 * jag
        cut += 0.05 * jag * np.exp(-((xs - 0.25) / 0.18) ** 2)
        self.cutf = lambda x: float(np.interp(x / R, xs, cut)) * R if half else -math.sqrt(max(0.0, R * R - x * x))
        violet = [c('zyrrViolet', 'xeno600', 0.25), c('zyrrViolet', 'xeno400', 0.18), c('zyrrViolet', 'xeno600', 0.45)]
        if scorch:
            violet = [c(v, 'scorch900', scorch * (0.6 + 0.4 * (i % 2))) for i, v in enumerate(violet)]
        self.metal = [c('ink700', 'xeno600', 0.55), c('ink500', 'xeno400', 0.4), c('ink700', 'xeno600', 0.3)]
        # tone > 0: dunkler und kuehler (Hintergrund hinter einer hellen Figur) / darker and cooler (background behind a bright figure)
        tk = getattr(self, 'tone', 0.0)
        if tk:
            violet = [c(v, 'sky900', tk) for v in violet]
            self.metal = [c(v, 'sky900', tk) for v in self.metal]
        self.violet = violet
        mb.dens = dens
        self._shell(nu, nv, upper=True)
        self._shell(nu, nv // 2, upper=False)
        self._rim(nu)
        self._seams()
        self._spines()
        if tower:
            self._tower()
        if engines:
            self._engines()
        if ring:
            self._window_ring()
        if half:
            self._break()
        for h in self.holes:
            self._hole(h)
        mb.dens = 0.5

    def _heat(self, x, y, upper, k):
        """
        Gluehende Platten an der Vorderkante (Sturz): heat = (Winkel von, bis); unten breit, oben nur am Rand; in
        Streifen. / glowing plates at the leading edge (the fall): heat = (angle from, to); wide below, only at the rim
        on top; in stripes.
        """
        hz = getattr(self, 'heat', None)
        if not hz:
            return 0.0
        a = math.atan2(y, x) % (2 * math.pi)
        if not (hz[0] <= a <= hz[1]):
            return 0.0
        r = math.hypot(x, y) / RADIUS
        mid = 1.0 - abs((a - hz[0]) / (hz[1] - hz[0]) * 2 - 1)
        lim = (0.92 if upper else 0.55) + (0.0 if upper else 0.25 * (1 - mid))
        if r < lim:
            return 0.0
        return 1.0 if (k % 3) else 0.45

    # Oberflaechenpunkt bei (x, y) / surface point at (x, y)
    def pt(self, x, y, upper=True, lift=0.0):
        r = math.hypot(x, y) / RADIUS
        z = _up(min(r, 1.0)) if upper else _lo(min(r, 1.0))
        return (x, y, z + (lift if upper else -lift))

    # ---------- Loecher: Bresche mit Deckterrassen / holes: a breach with deck terraces ----------
    def hole_r(self, h, k, ang):
        """Gezackter Lochradius der Lage k beim Winkel ang / jagged hole radius of layer k at angle ang"""
        j = h['jag'][min(k, len(h['jag']) - 1)]
        f = (ang / (2 * math.pi)) % 1.0 * 40
        i0 = int(f) % 40
        a = j[i0] * (1 - (f - int(f))) + j[(i0 + 1) % 40] * (f - int(f))
        spike = 0.22 if i0 % 3 == 0 else 0.0
        return h['r'] * (1.0 - 0.16 * k) * (0.72 + 0.28 * a + spike * j[(i0 * 7) % 40])

    def in_hole(self, x, y, margin=0.0):
        for h in self.holes:
            dx, dy = x - h['c'][0], y - h['c'][1]
            d = math.hypot(dx, dy)
            if d < h['r'] * 1.25 and d < self.hole_r(h, 0, math.atan2(dy, dx)) + margin:
                return True
        return False

    def _hole(self, h):
        """
        Bresche in der Oberschale: zerrissener Plattenrand (nach aussen gebogene Lappen), darunter Deck um Deck als
        Terrassen, deren Waende Fensterbaender tragen (Kammern, die violett gluehen), unten der gluehende Kern;
        Spanten quer ueber das Loch, einige gebrochen.
        A breach in the upper shell: a torn plate rim (flaps bent outwards), below it deck after deck as terraces whose
        walls carry window bands (chambers glowing violet), at the bottom the glowing core; frames across the hole, some
        broken.
        """
        mb, rng = self.mb, np.random.default_rng(h.get('seed', 1) + 99)
        cx, cy = h['c']
        n = h.get('n', 1)
        na = 40
        depth = h.get('depth', 0.9)

        def P(k, r_k, ang, layer):
            x, y = cx + math.cos(ang) * r_k, cy + math.sin(ang) * r_k
            z = self.pt(x, y)[2]
            return Vector((x, y, z * (1.0 - depth * layer / max(n, 1)) + (0.7 if layer == 0 else 0.0)))
        angs = [2 * math.pi * i / na for i in range(na + 1)]
        # Rand: zerrissener Plattenring ueber der Schale / rim: a torn plate ring above the shell
        for i in range(na):
            t0, t1 = angs[i], angs[i + 1]
            r0a, r0b = self.hole_r(h, 0, t0), self.hole_r(h, 0, t1)
            ka, kb = 1.16 + 0.08 * h['jag'][0][(i * 3) % 40], 1.16 + 0.08 * h['jag'][0][(i * 3 + 1) % 40]
            q = [P(0, r0a, t0, 0), P(0, r0a * ka, t0, 0), P(0, r0b * kb, t1, 0), P(0, r0b, t1, 0)]
            mb.face(q, self.violet[(i // 3) % 3], SH_PLATE, [(p.x / self.cell[0], p.y / self.cell[1]) for p in q])
        # Terrassen: Wand bei r_(k-1) von Lage k-1 bis k, Boden der Lage k von r_k bis r_(k-1) / terraces
        for k in range(1, n + 1):
            wall_col = c('ink800', 'xeno600', 0.25 + 0.1 * (k % 2))
            floor_col = c('ink700', 'xeno600', 0.4) if k < n else c('xeno600', 'ink800', 0.2)
            mb.dens = min(0.95, 0.55 + 0.12 * k)
            for i in range(na):
                t0, t1 = angs[i], angs[i + 1]
                ra0, ra1 = self.hole_r(h, k - 1, t0), self.hole_r(h, k - 1, t1)
                hi0, hi1 = P(k, ra0, t0, k - 1), P(k, ra1, t1, k - 1)
                lo0, lo1 = P(k, ra0, t0, k), P(k, ra1, t1, k)
                arc0, arc1 = t0 * ra0 / 9.0, t1 * ra1 / 9.0
                zz = (hi0.z - lo0.z) / 7.0
                mb.face([lo1, lo0, hi0, hi1], wall_col, SH_DECK, [(arc1, 0), (arc0, 0), (arc0, zz), (arc1, zz)])
                if k < n:
                    rb0, rb1 = self.hole_r(h, k, t0), self.hole_r(h, k, t1)
                    q = [P(k, rb0, t0, k), lo0, lo1, P(k, rb1, t1, k)]
                    mb.face(q, floor_col, SH_DECK, [(p.x / 14.0, p.y / 14.0) for p in q], dens=0.3)
            mb.dens = 0.35
        # gluehender Grund / glowing floor
        ctr = P(n, 0.0, 0.0, n)
        for i in range(na):
            t0, t1 = angs[i], angs[i + 1]
            a0 = P(n, self.hole_r(h, n - 1, t0) * 1.01, t0, n)
            a1 = P(n, self.hole_r(h, n - 1, t1) * 1.01, t1, n)
            mb.face([ctr, a0, a1], c('xenoGlow', 'zyrrViolet', 0.35 if i % 2 else 0.15), SH_PLAIN, emit=1.0)
        # Lappen: nach aussen gebogene Plattenfetzen / flaps: plate rags bent outwards
        for i in range(int(h.get('flaps', 7))):
            t = rng.uniform(0, 2 * math.pi)
            w = rng.uniform(0.12, 0.22)
            r_ = self.hole_r(h, 0, t)
            a, b = P(0, r_ * 1.02, t - w, 0), P(0, r_ * 1.02, t + w, 0)
            mid = P(0, r_ * rng.uniform(0.86, 1.0), t, 0)
            tip = mid + Vector((math.cos(t), math.sin(t), 0)) * rng.uniform(-4, 6) + Vector((0, 0, rng.uniform(6, 16) * h['r'] / 60))
            mb.face([a, b, tip], self.violet[i % 3], SH_PLATE, [(0, 0), (1.2, 0), (0.6, 1.4)])
            mb.face([b, a, tip], self.metal[1], SH_METAL, [(0, 0), (1.2, 0), (0.6, 1.4)])
        # Spanten quer ueber das Loch zwischen Lage 0 und 1, manche gebrochen / frames across the hole, some broken
        mb.ink = 0.6
        for i in range(int(h.get('ribs', 5))):
            t = math.pi * (i + 0.5) / h.get('ribs', 5) + rng.uniform(-0.15, 0.15)
            ra, rb = self.hole_r(h, 0, t), self.hole_r(h, 0, t + math.pi)
            lay = rng.uniform(0.2, 0.7)
            a = P(0, ra * 0.98, t, lay)
            b = P(0, rb * 0.98, t + math.pi, lay)
            col = c('ink500', 'xeno400', 0.35)
            if rng.random() < 0.45:
                # gebrochen: endet in der Luft mit geknickter Spitze / broken: ends in the air with a bent tip
                m = a + (b - a) * rng.uniform(0.35, 0.6)
                bend = m + (b - a).normalized() * rng.uniform(4, 9) + Vector((0, 0, rng.uniform(-8, 6)))
                mb.tube(a, m, 1.6 * h['r'] / 60, col, n=6)
                mb.tube(m, bend, 1.3 * h['r'] / 60, col, n=6, r2=0.4)
            else:
                mb.tube(a, b, 1.5 * h['r'] / 60, col, n=6)
        mb.ink = 1.0

    def _grid(self, nu, nv):
        R = RADIUS
        rows = []
        for j in range(nv + 1):
            v = j / nv
            row = []
            for i in range(nu + 1):
                u = i / nu
                x = (u * 2 - 1) * R * 0.999
                y1 = math.sqrt(max(0.0, R * R - x * x))
                y0 = self.cutf(x) if self.half else -y1
                y0 = min(y0, y1)
                row.append((x, y0 + (y1 - y0) * v))
            rows.append(row)
        return rows

    def _shell(self, nu, nv, upper):
        mb = self.mb
        g = self._grid(nu, nv)
        for j in range(nv):
            for i in range(nu):
                a, b, cc, d = g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]
                if upper and self.in_hole((a[0] + cc[0]) / 2, (a[1] + cc[1]) / 2):
                    continue
                pts = [self.pt(*a, upper), self.pt(*b, upper), self.pt(*cc, upper), self.pt(*d, upper)]
                if not upper:
                    pts = pts[::-1]
                # UV in Zellen: u nach Weglaenge in x (12 m), v nach Weglaenge in y (7 m) / UV in cells
                uvs = [(p[0] / self.cell[0], p[1] / self.cell[1]) for p in (a, b, cc, d)]
                if not upper:
                    uvs = uvs[::-1]
                ring = int(math.hypot((a[0] + cc[0]) / 2, (a[1] + cc[1]) / 2) / 22.0)
                col = (self.violet if upper else self.metal)[(ring + (i // 9)) % 3]
                em = self._heat((a[0] + cc[0]) / 2, (a[1] + cc[1]) / 2, upper, ring + i)
                if em:
                    col = c('fire400', 'red700', 0.25 + 0.35 * ((ring + i // 5) % 2)) if em > 0.6 else c(col, 'red700', 0.5)
                mb.face(pts, col, SH_PLATE if upper else SH_METAL, uvs, emit=em)

    def _rim(self, nu):
        """Randwulst: Ring von der Ober- zur Unterschale mit Bullaugenband / rim bulge: a ring from the upper to the lower shell with a porthole band"""
        mb, R = self.mb, RADIUS
        a0, a1 = (math.atan2(self.cutf(R * 0.999), R * 0.999), math.pi - math.atan2(self.cutf(-R * 0.999), R * 0.999)) if self.half else (0.0, 2 * math.pi)
        n = nu
        prof = [(0.985, _up(0.985)), (1.0, _up(0.985) * 0.55), (1.012, 0.0), (1.0, _lo(0.985) * 0.6), (0.985, _lo(0.985))]
        for k in range(n):
            t0, t1 = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n
            for j in range(len(prof) - 1):
                (r0, z0), (r1, z1) = prof[j], prof[j + 1]
                p = [(math.cos(t0) * R * r0, math.sin(t0) * R * r0, z0), (math.cos(t1) * R * r0, math.sin(t1) * R * r0, z0),
                     (math.cos(t1) * R * r1, math.sin(t1) * R * r1, z1), (math.cos(t0) * R * r1, math.sin(t0) * R * r1, z1)]
                p = p[::-1]
                arc0, arc1 = t0 * R / 12.0, t1 * R / 12.0
                hz = getattr(self, 'heat', None)
                tm = (t0 + t1) / 2 % (2 * math.pi)
                if hz and hz[0] <= tm <= hz[1] and j >= 1:
                    mb.face(p, c('fire400', 'yellow400', 0.3) if j == 2 else c('fire400', 'red700', 0.3), SH_PLAIN, emit=1.0)
                elif j == 1:
                    # Bullaugenband: Plattenzelle mit Fenster (dichter beleuchtet) / porthole band
                    mb.face(p, self.violet[k % 2], SH_PLATE, [(arc1, 1.0), (arc0, 1.0), (arc0, 0.38), (arc1, 0.38)], dens=0.75)
                else:
                    mb.face(p, c('zyrrViolet', 'ink700', 0.35) if j < 2 else self.metal[0], SH_PLAIN)

    def _window_ring(self):
        """
        Fensterring an der Stufe der Oberschale (r = 0,6): ein senkrechtes Band mit Deckfenstern, das leuchtet wie die
        Fensterrose einer Kathedrale. / window ring at the upper shell's tier (r = 0.6): a vertical band of deck windows
        glowing like a cathedral's rose window.
        """
        mb, R = self.mb, RADIUS
        r = 0.585
        z0, z1 = _up(r + 0.03) + 0.5, _up(r - 0.02) - 0.5
        n = 72
        a0, a1 = (0.04, math.pi - 0.04) if self.half else (0.0, 2 * math.pi)
        mb.dens = 0.72
        for k in range(n):
            t0, t1 = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n
            p = [(math.cos(t1) * R * r, math.sin(t1) * R * r, z0), (math.cos(t0) * R * r, math.sin(t0) * R * r, z0),
                 (math.cos(t0) * R * r, math.sin(t0) * R * r, z1), (math.cos(t1) * R * r, math.sin(t1) * R * r, z1)]
            if self.half and min(p[0][1], p[1][1]) < self.cutf(p[0][0]) + 8:
                continue
            if self.in_hole(p[0][0], p[0][1], 4.0) or self.in_hole(p[1][0], p[1][1], 4.0):
                continue
            u0, u1 = t0 * R * r / 8.0, t1 * R * r / 8.0
            mb.face(p, c('ink800', 'xeno600', 0.35), SH_DECK, [(u1, 0), (u0, 0), (u0, 1.4), (u1, 1.4)])
        mb.dens = 0.35

    def _seams(self):
        """
        Leuchtfugen wie das Masswerk einer Fensterrose: radiale Fugen von innen zum Rand und drei Ringe; auf der stehenden
        Haelfte (rose=True) breit und alle leuchtend, sonst schmal und nur jede dritte.
        Glowing seams like the tracery of a rose window: radial seams from the inside to the rim and three rings; on the
        standing half (rose=True) wide and all glowing, otherwise narrow and only every third.
        """
        mb, R = self.mb, RADIUS
        rose = getattr(self, 'rose', False)
        w = getattr(self, 'seam_w', 2.4 if rose else 0.9)
        n = 18 if rose else 14
        span = math.pi if self.half else 2 * math.pi

        def strip(pts, glow, col):
            for p, q in zip(pts[:-1], pts[1:]):
                d = Vector((-(q[1] - p[1]), q[0] - p[0], 0))
                if d.length < 1e-6:
                    continue
                d = d.normalized() * w / 2
                mb.face([Vector(p) - d, Vector(q) - d, Vector(q) + d, Vector(p) + d], col, SH_PLAIN, emit=1.0 if glow else 0.0)
        for k in range(n):
            a = (k + 0.5) / n * span
            glow = (k % 3 == 0) if getattr(self, 'wild', False) else (rose or k % 3 == 1)
            pts = []
            for t in np.linspace(0.12 if rose else 0.63, 0.94 if rose else 0.9, 16):
                x, y = math.cos(a) * R * t, math.sin(a) * R * t
                if self.half and y < self.cutf(x) + 6:
                    continue
                if self.in_hole(x, y, 6.0):
                    if len(pts) > 1:
                        strip(pts, glow, c('xenoGlow', 'zyrrViolet', 0.25 if k % 2 else 0.0) if glow else c('zyrrViolet', 'ink800', 0.5))
                    pts = []
                    continue
                pts.append(self.pt(x, y, True, 0.3))
            strip(pts, glow, c('xenoGlow', 'zyrrViolet', 0.25 if k % 2 else 0.0) if glow else c('zyrrViolet', 'ink800', 0.5))
        if rose:
            for rr in ((0.3, 0.75) if getattr(self, 'wild', False) else (0.3, 0.75, 0.9)):
                pts = []
                for a in np.linspace(0.02, span - 0.02, 90):
                    x, y = math.cos(a) * R * rr, math.sin(a) * R * rr
                    if self.half and y < self.cutf(x) + 6:
                        continue
                    if self.in_hole(x, y, 6.0):
                        if len(pts) > 1:
                            strip(pts, True, c('xenoGlow', 'alienMoon100', 0.2))
                        pts = []
                        continue
                    pts.append(self.pt(x, y, True, 0.35))
                strip(pts, True, c('xenoGlow', 'alienMoon100', 0.2))

    def _spines(self):
        """Chitin-Dornen am Rand, nach aussen geneigt (Spitzen wie Fialen) / chitin spines on the rim, tilted outwards (tips like pinnacles)"""
        mb, R = self.mb, RADIUS
        n = self.spine_n if hasattr(self, 'spine_n') else (11 if self.half else 22)
        hk = getattr(self, 'spine_k', 1.0)
        mb.ink = 0.8
        for k in range(n):
            a = (k + 0.5 + self.R.uniform(-0.2, 0.2)) / n * (math.pi if self.half else 2 * math.pi)
            r = 0.86
            x, y = math.cos(a) * R * r, math.sin(a) * R * r
            if self.half and y < self.cutf(x) + 10:
                continue
            base = Vector(self.pt(x, y, True, -1.0))
            out = Vector((math.cos(a), math.sin(a), 0.0))
            h = (26.0 + 16.0 * (k % 2) + self.R.uniform(0, 10)) * (1.0 if k % 4 else 1.35) * hk
            axis = (out * 0.6 + Vector((0, 0, 1.0))).normalized()
            cut = 1.0
            if getattr(self, 'wild', False):
                # verschieden lang und geneigt, einige abgebrochen / different lengths and tilts, some snapped off
                rr = np.random.default_rng(200 + k)
                h *= rr.uniform(0.45, 1.5)
                side = Vector((-math.sin(a), math.cos(a), 0.0))
                axis = (out * rr.uniform(0.25, 1.2) + side * rr.uniform(-0.45, 0.45) + Vector((0, 0, 1.0))).normalized()
                if k in getattr(self, 'snapped', ()):
                    cut = rr.uniform(0.3, 0.5)
            self.cone(base, axis, 5.5 * min(1.6, hk ** 0.5), h, c('rock600', 'xeno600', 0.45), SH_CHITIN, seg=7, curl=out * 0.18, cut=cut)
        mb.ink = 1.0

    def cone(self, base, axis, r0, h, col, mat, seg=7, curl=None, rings=6, cut=1.0):
        """Gebogener Kegel (Dorn); cut < 1: abgebrochen mit gezackter Bruchflaeche / curved cone (spine); cut < 1: snapped with a jagged break"""
        mb = self.mb
        axis = Vector(axis).normalized()
        side = axis.cross(Vector((0, 0, 1)) if abs(axis.z) < 0.95 else Vector((1, 0, 0))).normalized()
        up = side.cross(axis).normalized()
        cen = []
        for j in range(rings + 1):
            t = j / rings * cut
            p = Vector(base) + axis * h * t + (curl or Vector()) * h * t * t
            cen.append((p, r0 * (1 - t) ** 1.1 + 0.15))
        for j in range(rings):
            (p0, ra), (p1, rb) = cen[j], cen[j + 1]
            for i in range(seg):
                t0, t1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
                q = [p0 + (side * math.cos(t0) + up * math.sin(t0)) * ra, p0 + (side * math.cos(t1) + up * math.sin(t1)) * ra,
                     p1 + (side * math.cos(t1) + up * math.sin(t1)) * rb, p1 + (side * math.cos(t0) + up * math.sin(t0)) * rb]
                mb.face(q, col, mat, [(i * 0.5, j * 0.4), ((i + 1) * 0.5, j * 0.4), ((i + 1) * 0.5, (j + 1) * 0.4), (i * 0.5, (j + 1) * 0.4)], smooth=True)
        if cut < 1.0:
            p1, rb = cen[-1]
            # schraege Bruchflaeche mit einem stehengebliebenen Zahn / a slanted break face with one tooth left standing
            tip = p1 + axis * rb * 0.35 + side * rb * 0.4
            for i in range(seg):
                t0, t1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
                q0 = p1 + (side * math.cos(t0) + up * math.sin(t0)) * rb
                q1 = p1 + (side * math.cos(t1) + up * math.sin(t1)) * rb
                mb.face([q0, q1, tip + axis * (rb * 1.6 if i == 2 else 0.0)], c(col, 'ink800', 0.45), SH_PLAIN)

    def _tower(self):
        """Kommandoturm auf der Deckstufe: Trommel, Fensterband, Kuppel, Ring, geknickter Mast / command tower"""
        mb = self.mb
        cx, cy = 0.12 * RADIUS, 0.36 * RADIUS
        if self.half and cy < self.cutf(cx) + 30:
            cy = self.cutf(cx) + 40
        z0 = _up(math.hypot(cx, cy) / RADIUS) - 2.0
        r = 0.2 * RADIUS * 0.6
        dark, mid = c('zyrrViolet', 'ink800', 0.45), c('zyrrViolet', 'xeno400', 0.1)
        mb.revolve(cx, cy, [(r * 1.15, z0), (r * 1.05, z0 + 8), (r, z0 + 20)], dark, n=28, mat=SH_PLATE, smooth=False)
        mb.revolve(cx, cy, [(r, z0 + 20), (r, z0 + 26)], 'xenoGlow', n=28, mat=SH_PLAIN, emit=1.0, smooth=False)
        mb.revolve(cx, cy, [(r * 1.04, z0 + 26), (r * 1.04, z0 + 28)], c('ink500', 'xeno400', 0.5), n=28, mat=SH_PLAIN, smooth=False)
        dome = [(r * 0.98 * math.cos(math.radians(a)), z0 + 28 + r * 0.8 * math.sin(math.radians(a))) for a in range(0, 91, 10)]
        mb.revolve(cx, cy, dome, c('sky800', 'xeno600', 0.5), n=28, mat=SH_PLAIN, smooth=True)
        # Mast mit Saeurespitze / mast with an acid tip
        top = Vector((cx, cy, z0 + 28 + r * 0.8))
        k1 = top + Vector((10, -8, 26))
        k2 = k1 + Vector((22, 4, 6))
        mb.ink = 0.5
        mb.tube(top, k1, 1.6, c('ink500', 'xeno400', 0.5), n=6)
        mb.tube(k1, k2, 1.1, c('ink500', 'xeno400', 0.5), n=6)
        mb.ink = 1.0
        mb.revolve(k2.x, k2.y, [(0.01, k2.z - 3), (3, k2.z), (0.01, k2.z + 3)], 'zyrrAcid', n=8, mat=SH_PLAIN, emit=1.0)
        self.tower_top = top

    def _engines(self):
        mb = self.mb
        for x in (-0.45, 0.0, 0.45):
            a = math.atan2(-0.92, x)
            p = Vector((x * RADIUS, -0.92 * RADIUS, 0.0))
            out = Vector((math.cos(a), math.sin(a), 0))
            mb.tube(p - out * 4, p + out * 26, 22.0, self.metal[0], n=16, r2=19.0)
            mb.tube(p + out * 25, p + out * 27, 19.5, c('xeno600', 'ink900', 0.4), n=16)
            mb.tube(p + out * 26.5, p + out * 27.5, 8.0, c('xeno600', 'xenoGlow', 0.45), n=16, emit=0.7)

    def _break(self):
        """
        Bruchflaeche entlang der gezackten Linie: Wand zwischen den Schalen mit Deckzellen (Fensterbaender), Deckboeden,
        die verschieden weit herausragen, gebrochene Spanten und herabhaengende Platten.
        Break face along the jagged line: a wall between the shells with deck cells (window bands), deck floors sticking
        out at different lengths, broken frames and plates hanging down.
        """
        mb, R, rng = self.mb, RADIUS, self.R
        xs = np.linspace(-R * 0.97, R * 0.97, 72)
        for x0, x1 in zip(xs[:-1], xs[1:]):
            y0, y1 = self.cutf(x0), self.cutf(x1)
            r0, r1 = math.hypot(x0, y0) / R, math.hypot(x1, y1) / R
            z0u, z1u = _up(min(r0, 1)), _up(min(r1, 1))
            z0l, z1l = _lo(min(r0, 1)), _lo(min(r1, 1))
            inset = 0.0
            pts = [(x0, y0 + inset, z0l), (x1, y1 + inset, z1l), (x1, y1 + inset, z1u), (x0, y0 + inset, z0u)]
            uvs = [(x0 / 14.0, z0l / (H_UP / DECKS)), (x1 / 14.0, z1l / (H_UP / DECKS)), (x1 / 14.0, z1u / (H_UP / DECKS)), (x0 / 14.0, z0u / (H_UP / DECKS))]
            mb.face(pts, c('ink800', 'xeno600', 0.3), SH_DECK, uvs, dens=0.62)
        # Deckboeden ragen heraus / deck floors stick out
        dz = H_UP / DECKS
        for k in range(1, DECKS):
            z = k * dz - 0.5 * dz
            for x in np.arange(-R * 0.85, R * 0.85, 26.0):
                if rng.random() < 0.45:
                    continue
                w = rng.uniform(10, 24)
                r = math.hypot(x, self.cutf(x)) / R
                if z > _up(min(r, 1)) - 3:
                    continue
                y = self.cutf(x)
                out = rng.uniform(2, 16)
                mb.box(x - w / 2, y - out, z - 0.9, x + w / 2, y + 4, z + 0.9, c('ink700', 'xeno400', 0.3), SH_PLAIN, sides='nsew')
        # gebrochene Spanten (Rippen wie Gewoelberippen) / broken frames (ribs like vault ribs)
        mb.ink = 0.7
        for x in np.linspace(-R * 0.8, R * 0.8, 9):
            y = self.cutf(x)
            r = math.hypot(x, y) / R
            zt = _up(min(r, 1))
            base = Vector((x, y + 6, zt * 0.5))
            tip = base + Vector((rng.uniform(-6, 6), -rng.uniform(14, 34), zt * rng.uniform(0.4, 0.9)))
            mb.tube(base, tip, 1.8, c('ink500', 'xeno400', 0.35), n=6, r2=0.9)
        mb.ink = 1.0
        # herabhaengende Platten / plates hanging down
        for x in rng.uniform(-R * 0.8, R * 0.8, 7):
            y = self.cutf(x)
            r = math.hypot(x, y) / R
            z = _up(min(r, 1))
            w, ln = rng.uniform(8, 16), rng.uniform(10, 22)
            a = math.radians(rng.uniform(40, 75))
            p0, p1 = Vector((x - w / 2, y, z)), Vector((x + w / 2, y, z))
            d = Vector((rng.uniform(-0.2, 0.2), -math.cos(a), -math.sin(a))) * ln
            mb.face([p0, p1, p1 + d, p0 + d], self.violet[1], SH_PLATE, [(0, 0), (w / 12, 0), (w / 12, ln / 7), (0, ln / 7)])
        # gluehender Kern im Bruch / glowing core in the break
        for x in (-0.18 * R, 0.08 * R, 0.3 * R):
            y = self.cutf(x) + 8
            mb.revolve(x, y, [(0.01, 2), (16, 6), (19, 16), (13, 26), (0.01, 30)], 'xenoGlow', n=14, mat=SH_PLAIN, emit=1.0)


def pose_matrix(kind, at=(0.0, 0.0, 0.0), yaw=0.0):
    """
    Lage einer Haelfte: 'stand' (auf dem fernen Rand gekippt, Bruch oben, Oberschale zur Kamera), 'flat' (flach im Sand,
    leicht gesunken), 'whole' (das ganze Schiff). yaw dreht um die Hochachse.
    Pose of a half: 'stand' (tilted on its far rim, the break on top, the upper shell towards the camera), 'flat' (flat
    in the sand, slightly sunk), 'whole' (the whole ship). yaw turns about the vertical axis.
    """
    T = Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
    if kind == 'stand':
        # auf der Bruchkante stehend, um sie gekippt: der runde Rand steigt in den Himmel wie ein Spitzbogen, die
        # Oberschale schaut zur Kamera (-y), der gluehende Bruch liegt unten im Sand
        # standing on its break, tilted about it: the round rim rises into the sky like a pointed arch, the upper shell
        # faces the camera (-y), the glowing break lies below in the sand
        return T @ Matrix.Translation((0, 0, -STAND_SINK)) @ Matrix.Rotation(math.radians(STAND_TILT), 4, 'X')
    if kind == 'flat':
        # um 180 Grad gedreht (Bruch zur stehenden Haelfte), leicht gekippt und gesunken / turned 180 degrees, tilted and sunk
        return T @ Matrix.Translation((0, 0, -H_UP * 0.32)) @ Matrix.Rotation(math.radians(180), 4, 'Z') @ Matrix.Rotation(math.radians(5.5), 4, 'X') @ Matrix.Rotation(math.radians(-2.5), 4, 'Y')
    return T


# Breschen der stehenden Haelfte (im Rahmen der Haelfte): die grosse links mit vier Decks, eine kleinere rechts, Risse
# mit freiliegenden Spanten / breaches of the standing half (in the half's frame): the big one on the left with four
# decks, a smaller one on the right, tears with exposed frames
WRECK_HOLES = [dict(c=(-80.0, 95.0), r=62.0, n=4, seed=3, ribs=6, flaps=10), dict(c=(112.0, 138.0), r=30.0, n=3, seed=5, ribs=3, flaps=6),
               dict(c=(-22.0, 182.0), r=17.0, n=1, seed=7, ribs=3, flaps=4, depth=0.35), dict(c=(-172.0, 72.0), r=16.0, n=1, seed=9, ribs=2, flaps=4, depth=0.4),
               dict(c=(168.0, 58.0), r=14.0, n=1, seed=11, ribs=2, flaps=3, depth=0.4)]


def build_wreck(shot, cam, mats=None, name='wreck', ink=1.1, flat=True, stand=True, at=(0.0, 0.0, 0.0), yaw=0.0, flat_at=(0.0, -150.0, 0.0), stand_yaw=None, wild=False, tone=0.0):
    """
    Das Wrack: stehende und liegende Haelfte als je ein Netz. wild = Breschen, Risse, ungleiche und gebrochene Dornen,
    schmalere Fugen (D05, F02). / the wreck: standing and lying half, one mesh each. wild = breaches, tears, uneven and
    snapped spines, narrower seams (D05, F02).
    """
    mats = mats or ship_mats(shot)
    obs = {}
    if stand:
        mb = W.MeshB()
        mb.stack.append(pose_matrix('stand', at, yaw if stand_yaw is None else stand_yaw))
        hull = Hull.__new__(Hull)
        hull.rose, hull.tone = True, tone
        if wild:
            hull.wild, hull.seam_w, hull.holes, hull.snapped = True, 1.1, WRECK_HOLES, (2, 6, 10, 14)
        Hull.__init__(hull, mb, seed=4, half=True, jag=1.0, scorch=0.25, spines=17, spine_k=1.7, cell=(22.0, 13.0), ring=True, dens=0.3, tower=not wild)
        obs['stand'] = mb.build(shot, name + '_stand', mats, ink=ink, cam=cam)
        obs['stand_hull'] = hull
    if flat:
        mb = W.MeshB()
        mb.stack.append(pose_matrix('flat', flat_at, yaw))
        hull = Hull.__new__(Hull)
        hull.tone = tone
        Hull.__init__(hull, mb, seed=9, half=True, jag=1.3, tower=False, scorch=0.4, dens=0.18)
        obs['flat'] = mb.build(shot, name + '_flat', mats, ink=ink, cam=cam)
        obs['flat_hull'] = hull
    return obs, mats


def build_ship(shot, cam, mats=None, name='ship', ink=1.2, heat=None, wild=False, engines=True, detail=False):
    """
    Das ganze Schiff (Sturz): beide Haelften, Triebwerke; heat = gluehende Vorderkante (Winkel von, bis); wild = Risse
    und ungleiche Dornen wie am Wrack; detail = die Zeichnung des Wracks aus D05 (grosse Platten, Fugenrose, Fensterring,
    Brandspuren) statt der kleinen Platten mit vielen Fenstern. / the whole ship (the fall): both halves, engines; heat =
    a glowing leading edge; wild = tears and uneven spines as on the wreck; detail = the wreck's drawing from D05 (large
    plates, seam rose, window ring, scorch marks) instead of the small plates with many windows.
    """
    mats = mats or ship_mats(shot)
    mb = W.MeshB()
    hull = Hull.__new__(Hull)
    hull.heat = heat
    if wild:
        hull.wild, hull.snapped = True, (3, 9, 15)
        hull.holes = [dict(c=(-60.0, 120.0), r=26.0, n=2, seed=13, ribs=3, flaps=6), dict(c=(110.0, -80.0), r=20.0, n=1, seed=15, ribs=2, flaps=4, depth=0.4),
                      dict(c=(-150.0, -60.0), r=16.0, n=1, seed=17, ribs=2, flaps=3, depth=0.4)]
    if detail:
        hull.rose, hull.seam_w = True, 1.1
        Hull.__init__(hull, mb, seed=4, half=False, tower=True, engines=engines, dens=0.26, nu=120, nv=24, scorch=0.2, cell=(22.0, 13.0), ring=True)
    else:
        Hull.__init__(hull, mb, seed=4, half=False, tower=True, engines=engines, dens=0.45, nu=120, nv=24)
    return mb.build(shot, name, mats, ink=ink, cam=cam), mats


# ---------- Wueste / desert ----------
def dunes(x, y, seed=0):
    """Duenenfeld: lange Kaemme quer zum Wind (asymmetrisch: flache Luv-, steile Leeseite) / dune field: long crests across the wind"""
    w = x * 0.94 + y * 0.34
    v = -x * 0.34 + y * 0.94
    h = 0.0
    for k, (lam, amp, ph) in enumerate(((310.0, 16.0, 0.3), (170.0, 7.0, 1.7), (95.0, 3.0, 4.1))):
        s = (w + 40.0 * math.sin(v / (260.0 + 90 * k) + ph + seed)) / lam
        f = s - math.floor(s)
        # Saegezahn geglaettet: langsamer Anstieg, steiler Abfall / smoothed sawtooth: slow rise, steep drop
        prof = (f / 0.78) if f < 0.78 else (1.0 - (f - 0.78) / 0.22)
        prof = prof * prof * (3 - 2 * prof)
        h += amp * prof * (0.7 + 0.3 * math.sin(v / (400.0 + 70 * k) + ph * 2))
    return h


def dunes_np(x, y, seed=0):
    """dunes() fuer Felder (numpy) / dunes() for arrays (numpy)"""
    w = x * 0.94 + y * 0.34
    v = -x * 0.34 + y * 0.94
    h = np.zeros_like(x, dtype=np.float64)
    for k, (lam, amp, ph) in enumerate(((310.0, 16.0, 0.3), (170.0, 7.0, 1.7), (95.0, 3.0, 4.1))):
        s_ = (w + 40.0 * np.sin(v / (260.0 + 90 * k) + ph + seed)) / lam
        f = s_ - np.floor(s_)
        prof = np.where(f < 0.78, f / 0.78, 1.0 - (f - 0.78) / 0.22)
        prof = prof * prof * (3 - 2 * prof)
        h += amp * prof * (0.7 + 0.3 * np.sin(v / (400.0 + 70 * k) + ph * 2))
    return h


def moonlit_crests(scale_z=1.0, moon=(-0.5, 0.7), lit=None, dark=None):
    """
    Markierung fuer paint_desert: Mondlicht auf den Duenen als harte Tonstufen (Luvhang hell, Kamm-Saum heller, Lee
    dunkel). / a mark for paint_desert: moonlight on the dunes as hard tone steps (windward slope light, crest fringe
    lighter, lee dark).
    """
    def m(cv):
        x0, y0, x1, y1 = cv.area
        yy, xx = np.mgrid[0:cv.h, 0:cv.w].astype(np.float64)
        wx = x0 + (xx + 0.5) / cv.sx
        wy = y1 - (yy + 0.5) / cv.sy
        hgt = dunes_np(wx, wy) * scale_z
        gy, gx = np.gradient(hgt, -1.0 / cv.sy, 1.0 / cv.sx)
        md = np.array(moon, np.float64)
        md /= np.linalg.norm(md)
        dot = -(gx * md[0] + gy * md[1])
        l_ = np.asarray(lit, np.float32)
        d_ = np.asarray(dark, np.float32)
        band1 = (dot > 0.08)[..., None]
        band2 = (dot > 0.18)[..., None]
        lee = (dot < -0.08)[..., None]
        cv.img = np.where(band1, cv.img * 0.7 + l_ * 0.3, cv.img)
        cv.img = np.where(band2, cv.img * 0.45 + l_ * 0.55, cv.img)
        cv.img = np.where(lee, cv.img * 0.6 + d_ * 0.4, cv.img).astype(np.float32)
    return m


def crater_height(x, y):
    """Duenen mit Krater (Schuessel, aufgeworfener Wall) und Pflugfurche von rechts / dunes with a crater and a plough furrow from the right"""
    dx, dy = x - CRATER[0], y - CRATER[1]
    r = math.hypot(dx * 0.92, dy * 1.06)
    d = dunes(x, y)
    bowl = -46.0 * max(0.0, 1.0 - (r / CRATER_R) ** 2) ** 1.2
    # aufgeworfene Sandbaenke: der Wall wechselt in Buckeln die Hoehe / thrown-up sand banks: the rim rises and falls in humps
    ang = math.atan2(dy, dx)
    lump = 1.0 + 0.4 * math.sin(ang * 9.0 + 1.3) * math.sin(ang * 4.0 + 0.4) + 0.22 * math.sin(ang * 17.0 + 2.0)
    wall = 18.0 * lump * math.exp(-((r - CRATER_R * 1.02) / 70.0) ** 2) + 6.0 * math.exp(-((r - CRATER_R * 1.25) / 110.0) ** 2)
    k = L.clamp((r - CRATER_R * 0.75) / (CRATER_R * 0.5))
    # Furche: von rechts hinten (x > 0) in den Krater, Waelle zu beiden Seiten / furrow from the back right into the crater
    fy = 120.0 + (x - 300.0) * 0.12
    fd = abs(y - fy)
    fur = 0.0
    if x > 200.0:
        t = L.clamp((x - 200.0) / 400.0)
        fur = -22.0 * math.exp(-(fd / 70.0) ** 2) * t + 9.0 * math.exp(-((fd - 95.0) / 35.0) ** 2) * t * L.clamp((2400 - x) / 1200)
    return d * k + bowl + wall + fur


def paint_desert(area, res, h, sun_az, cols, seed=1, ripples=True, crater=True, name='desert', marks=(), lam=2.4):
    """
    Wuestenboden in Draufsicht: drei Sandtoene als flache Flecken, Windrippeln (dunkle Linie mit hellem Saum), Brandboden
    und Glas im Krater, leuchtende Pfuetzen, Ascheschleier in Windrichtung, Truemmerspuren. cols = dict(sand, light, dark,
    scorch, ash, glow, glass).
    Desert ground in top view: three sand tones as flat patches, wind ripples (a dark line with a light fringe), scorched
    ground and glass in the crater, glowing puddles, ash veils downwind, debris tracks.
    """
    cv = S.Canvas(area, res, cols['sand'])
    x0, y0, x1, y1 = area
    span = x1 - x0
    # grosse ruhige Tonflaechen (die Duenen bekommen ihr Licht aus den Lichtbaendern) / large calm tone areas
    cv.wash(cols['light'], 0.45, span / 5.0, seed + 1, thr=0.5)
    cv.wash(cols['dark'], 0.18, span / 7.0, seed + 5, thr=0.66)
    ii, jj = cv.w, cv.h
    yy, xx = np.mgrid[0:jj, 0:ii].astype(np.float32)
    wx = x0 + (xx + 0.5) / cv.sx
    wy = y1 - (yy + 0.5) / cv.sy
    # Windstreifen: lange schmale hellere Bahnen in Windrichtung, harte Kante / wind streaks: long narrow lighter lanes downwind
    n0 = A.fbm(jj, ii, max(6.0, ii / 30.0), seed + 17, 3) - 0.5
    ph = (wx * 0.34 - wy * 0.94) / max(6.0, span / 60.0) + n0 * 3.0
    st = (np.abs(np.sin(ph * math.pi)) > 0.985) * (A.fbm(jj, ii, max(6.0, ii / 10.0), seed + 19, 2) > 0.5)
    cv.img += (np.asarray(cols['light'], np.float32) - cv.img) * (st * 0.55)[..., None]
    if ripples:
        # Rippeln quer zum Wind, gebogen: dunkle Linie mit hellem Saum, in Feldern / ripples across the wind, bent, in fields
        if lam * cv.sx > 3.0:
            n = A.fbm(jj, ii, max(8.0, cv.w / 24), seed + 9, 3) - 0.5
            ph = (wx * 0.94 + wy * 0.34) / lam + n * 2.6 + 0.5 * np.sin(wy / 17.0)
            f = ph - np.floor(ph)
            dens = np.clip((A.fbm(jj, ii, max(6.0, cv.w / 10), seed + 13, 2) - 0.3) * 4.0, 0, 1)
            dark = (f < 0.16) * dens
            lit = ((f > 0.16) & (f < 0.27)) * dens
            cv.img += (np.asarray(cols['dark'], np.float32) - cv.img) * (dark * 0.6)[..., None]
            cv.img += (np.asarray(cols['light'], np.float32) - cv.img) * (lit * 0.55)[..., None]
    if crater:
        R = np.random.default_rng(seed + 21)
        cx, cy = CRATER
        rr = np.sqrt((wx - cx) ** 2 + (wy - cy) ** 2)
        cv.disc((cx, cy), CRATER_R * 1.05, cols['ash'], 0.45, soft=50.0)
        cv.disc((cx, cy), CRATER_R * 0.82, cols['scorch'], 0.85, soft=24.0)
        # Asche als flache Flecken nur im Krater (runde Maske) / ash as flat patches inside the crater only (round mask)
        fa = A.fbm(jj, ii, max(6.0, 30.0 * cv.sx), seed + 31, 3)
        m = (fa > 0.55) * (rr < CRATER_R * 0.95)
        cv.img += (np.asarray(cols['ash'], np.float32) - cv.img) * (m * 0.7)[..., None]
        for i in range(26):
            a, r = R.uniform(0, 6.28), CRATER_R * R.uniform(0.15, 0.75)
            p = (cx + math.cos(a) * r, cy + math.sin(a) * r * 0.9)
            cv.disc(p, R.uniform(8, 26), cols['glass'], 0.9, squash=R.uniform(0.5, 1.0))
        # Ascheschleier in Windrichtung: schmale harte Bahnen / ash veils downwind: narrow hard lanes
        for i in range(14):
            yv = cy + R.uniform(-CRATER_R * 0.8, CRATER_R * 0.8)
            cv.line((cx - CRATER_R * 0.6, yv), (cx - CRATER_R * R.uniform(1.6, 2.8), yv + R.uniform(-120, 120)), R.uniform(6, 22), cols['ash'], 0.45)
        # Auswurfstrahlen: helle und dunkle Sandzungen strahlen vom Wall nach aussen / ejecta rays: light and dark sand tongues
        for i in range(48):
            a = R.uniform(0, 6.28)
            r0, r1 = CRATER_R * R.uniform(0.95, 1.08), CRATER_R * R.uniform(1.35, 2.3)
            w0 = R.uniform(14, 46)
            col = cols['light'] if i % 3 else cols['dark']
            p0 = (cx + math.cos(a) * r0, cy + math.sin(a) * r0)
            pm = (cx + math.cos(a + 0.02) * (r0 + r1) / 2, cy + math.sin(a + 0.02) * (r0 + r1) / 2)
            p1 = (cx + math.cos(a + 0.03) * r1, cy + math.sin(a + 0.03) * r1)
            cv.line(p0, pm, w0, col, 0.4, soft=6.0)
            cv.line(pm, p1, w0 * 0.45, col, 0.3, soft=6.0)
        # Furche: Brandspur von rechts / furrow: a burn track from the right
        cv.line((CRATER_R * 0.7, 140.0), (3000.0, 470.0), 120.0, cols['scorch'], 0.7, soft=30.0)
        cv.line((CRATER_R * 0.7, 140.0), (3000.0, 470.0), 46.0, cols['glass'], 0.5, soft=8.0)
    for m in marks:
        m(cv)
    return cv.image(name)


# ---------- Himmel / skies ----------
def violet_morning(shot, centre, name='sky_d05', scale=1.0, az=(-80.0, 70.0), el=(-8.0, 44.0), sun=(-52.0, 2.2), trail=True, dawn=False):
    """
    Violetter Morgen nach dem Absturz: tiefe warme Daemmerung links, violett nach oben, zerrissene Wolkenbaender mit
    Morgensaum, die Einflugspur des Schiffs als verwehter Rauchstreif quer ueber den Himmel, blasser Mond.
    Violet morning after the crash: low warm dawn on the left, violet upwards, torn cloud bands with a morning fringe,
    the ship's entry trail as a drifting smoke streak across the sky, a pale moon.
    """
    w = int(5120 * scale)
    vio, deep = c('zyrrViolet', 'skyMid', 0.45), c('skyMid', 'sky900', 0.35)
    bands = [
        {'el': 9.0, 'az': (az[0], az[1]), 'n': 12, 'len': (14, 38), 'thick': (0.6, 1.6), 'jitter': 2.4, 'seed': 4,
         'cols': (c('xeno600', 'zyrrViolet', 0.4), c('alienSky300', 'sunDawn', 0.5), c('sunDawn', 'flash100', 0.55)), 'split': -0.1},
        {'el': 18.0, 'az': (az[0], az[1]), 'n': 10, 'len': (22, 54), 'thick': (1.0, 2.6), 'jitter': 4.0, 'seed': 9,
         'cols': (c('xeno600', 'skyMid', 0.45), c('zyrrViolet', 'alienSky300', 0.4), c('alienSky300', 'sunDawn', 0.6)), 'split': 0.05},
        {'el': 30.0, 'az': (az[0], az[1]), 'n': 7, 'len': (30, 70), 'thick': (1.6, 3.4), 'jitter': 5.0, 'seed': 13,
         'cols': (c('skyMid', 'sky900', 0.3), c('xeno600', 'zyrrViolet', 0.3), c('zyrrViolet', 'alienSky300', 0.4)), 'split': 0.2},
    ]

    def post(img, spec):
        if not trail:
            return img
        # Einflugspur: ein breiter, gewundener Streif von oben rechts zum Wrack, ausgefranst, zwei Toene
        # entry trail: a wide winding streak from the upper right down to the wreck, frayed, two tones
        h_, w_ = img.shape[:2]
        yy, xx = np.mgrid[0:h_, 0:w_].astype(np.float32)
        azs = spec.az[0] + (xx + 0.5) / w_ * (spec.az[1] - spec.az[0])
        t0, t1 = math.tan(math.radians(spec.el[1])), math.tan(math.radians(spec.el[0]))
        els = np.degrees(np.arctan(t0 + (yy + 0.5) / h_ * (t1 - t0)))
        # Bahn: el = f(az) / path
        path = 4.0 + (azs - 2.0) * 0.36 + 2.0 * np.sin(azs / 9.0)
        wid = 0.7 + 0.05 * np.clip(azs - 2.0, 0, 80)
        n = A.fbm(h_, w_, 40.0 * scale, 77, 3) - 0.5
        d = np.abs(els - path + n * wid * 1.4) / wid
        a = np.clip((1.0 - d) * 4.0, 0, 1) * np.clip((azs - 1.0) / 4.0, 0, 1) * np.clip((62.0 - azs) / 20.0, 0, 1)
        lit = (els - path + n * wid) < -0.15 * wid
        col_d, col_l = c('xeno600', 'skyMid', 0.3), c('alienSky300', 'sunDawn', 0.35)
        cc = np.where(lit[..., None], col_l, col_d)
        img = img + (cc - img) * (a * 0.8)[..., None]
        # blasser Mond oben links / a pale moon at the upper left
        m_az, m_el = -30.0, 26.0
        dm = np.sqrt(((azs - m_az) * math.cos(math.radians(m_el))) ** 2 + (els - m_el) ** 2)
        mk = np.clip((1.3 - dm) * 6.0, 0, 1)
        img = img + (c('alienMoon300', 'alienMoon100', 0.4) - img) * (mk * 0.75)[..., None]
        return img
    grad = [(el[0], c('alienSky300', 'sunDawn', 0.5)), (0.0, c('sunDawn', 'flash100', 0.35)), (2.5, c('sunDawn', 'alienSky300', 0.35)), (6.0, c('alienSky300', 'zyrrViolet', 0.35)),
            (12.0, c('zyrrViolet', 'alienSky300', 0.35)), (22.0, vio), (34.0, deep), (el[1], c('sky900', 'skyMid', 0.4))]
    if dawn:
        # Daemmerungsverlauf: Gold am Horizont, Rosa, dann Violett, oben tiefblau / dawn gradient: gold at the horizon, pink, violet, deep blue on top
        grad = [(el[0], c('sunDawn', 'flash100', 0.3)), (0.0, c('sunDawn', 'yellow400', 0.3)), (5.0, c('sunDawn', 'alienSky300', 0.3)), (12.0, c('alienSky300', 'sunDawn', 0.25)),
                (22.0, c('alienSky300', 'zyrrViolet', 0.45)), (34.0, c('zyrrViolet', 'skyMid', 0.4)), (50.0, c('skyMid', 'sky900', 0.35)), (el[1], c('sky900', 'space900', 0.3))]
    return AT.sky(shot, name, centre, radius=7000.0, bands=bands, w=w, h=int(w * 0.42), az=az, el=el, sun=sun, post=post, grad=grad,
                  glow=(c('sunDawn', 'flash100', 0.3), A.hexc('flash100')), rays=0.35, seed=21,
                  clouds=[{'at': (-58, 1.8), 'w': 40, 'h': 3.6, 'size': 1.5, 'tone': -0.4}, {'at': (38, 2.0), 'w': 44, 'h': 4.0, 'size': 1.8, 'tone': -0.2}],
                  cloud_cols=(c('xeno600', 'zyrrViolet', 0.4), c('zyrrViolet', 'alienSky300', 0.4), c('alienSky300', 'sunDawn', 0.5), c('sunDawn', 'flash100', 0.5)),
                  land=[{'el': 0.9, 'amp': 1.6, 'waves': 5, 'seed': 5, 'col': c('alienHaze', 'alienSky300', 0.3), 'rim': c('sunDawn', 'alienSky300', 0.4)},
                        {'el': 0.35, 'amp': 0.9, 'waves': 9, 'seed': 8, 'col': c('alienHaze', 'xeno600', 0.3), 'rim': c('alienSky300', 'sunDawn', 0.3)}])


# Farben des Morgens / colours of the morning
def morning_cols():
    return dict(sand=c('desert300', 'alienSky300', 0.3), light=c('desert300', 'sunDawn', 0.45), dark=c('desert500', 'xeno600', 0.42),
                scorch=c('scorch900', 'xeno600', 0.25), ash=c('ash600', 'xeno600', 0.35), glow=A.hexc('xenoGlow'), glass=c('xeno600', 'ink800', 0.3))


def torn_sky(shot, centre, name='sky_d02', scale=1.0, az=(-70.0, 80.0), el=(-8.0, 52.0), tear=((70.0, 46.0), (-40.0, 4.0)), glow=1.0, low=None):
    """
    Zerrissener Nachthimmel: violetter Verlauf, der Riss entlang der Bahn des Schiffs als heller Schnitt mit gezacktem
    Rand und Hof, von unten beleuchtete Wolkenbaender, blasse Sterne. tear = (Anfang, Ende) in (Azimut, Hoehe).
    Torn night sky: a violet gradient, the tear along the ship's path as a bright cut with a jagged edge and a halo,
    cloud bands lit from below, faint stars. tear = (start, end) in (azimuth, elevation).
    """
    w = int(4608 * scale)
    low = low if low is not None else c('xeno600', 'fire400', 0.25)
    bands = [
        {'el': 12.0, 'az': az, 'n': 12, 'len': (18, 46), 'thick': (0.8, 2.0), 'jitter': 4.0, 'seed': 5,
         'cols': (c('sky900', 'xeno600', 0.45), c('zyrrViolet', 'alienSky300', 0.35), c('alienSky300', 'flash100', 0.5)), 'split': 0.1},
        {'el': 26.0, 'az': az, 'n': 9, 'len': (26, 64), 'thick': (1.4, 3.2), 'jitter': 5.0, 'seed': 11,
         'cols': (c('sky900', 'ink900', 0.4), c('xeno600', 'skyMid', 0.3), c('zyrrViolet', 'alienSky300', 0.4)), 'split': 0.25},
    ]
    (a0, e0), (a1, e1) = tear

    def post(img, spec):
        h_, w_ = img.shape[:2]
        yy, xx = np.mgrid[0:h_, 0:w_].astype(np.float32)
        azs = spec.az[0] + (xx + 0.5) / w_ * (spec.az[1] - spec.az[0])
        t0, t1 = math.tan(math.radians(spec.el[1])), math.tan(math.radians(spec.el[0]))
        els = np.degrees(np.arctan(t0 + (yy + 0.5) / h_ * (t1 - t0)))
        # Abstand zur Rissbahn (Gerade in az/el) / distance to the tear's path
        dx, dy = a1 - a0, e1 - e0
        ln = math.hypot(dx, dy)
        u = ((azs - a0) * dx + (els - e0) * dy) / (ln * ln)
        d = np.abs((azs - a0) * dy - (els - e0) * dx) / ln
        n = A.fbm(h_, w_, 30.0 * scale, 91, 4) - 0.5
        jag = 0.5 + 0.45 * np.abs(np.sin(u * 61.0)) + n * 0.8
        wid = (0.35 + 1.6 * np.clip(1 - u, 0, 1)) * jag
        inside = (np.clip(u, 0, 1) == u)
        core = (d < wid * 0.35) & inside
        rim = (d < wid) & inside
        soft_in = np.clip(u / 0.06, 0, 1) * np.clip((1.0 - u) / 0.04 + 0.6, 0, 1)
        halo = np.clip(1.0 - d / (wid * 6.0 + 4.0), 0, 1) * soft_in * glow
        img = img + (c('alienSky300', 'zyrrViolet', 0.3) - img) * (halo ** 1.6 * 0.75)[..., None]
        img = np.where(rim[..., None], c('alienSky300', 'flash100', 0.55), img)
        img = np.where(core[..., None], A.hexc('flash100'), img)
        return img
    return AT.sky(shot, name, centre, radius=7000.0, bands=bands, w=w, h=int(w * 0.42), az=az, el=el, sun=(a1, -20.0), post=post,
                  stars=(1600, A.hexc('starCool'), 9, 6.0),
                  grad=[(el[0], low), (0.0, c('xeno600', 'alienSky300', 0.4)), (4.0, c('zyrrViolet', 'xeno600', 0.4)), (12.0, c('xeno600', 'sky900', 0.35)),
                        (26.0, c('sky900', 'skyMid', 0.45)), (el[1], c('space900', 'sky900', 0.5))],
                  clouds=[], cloud_cols=(A.hexc('sky900'), A.hexc('xeno600'), A.hexc('zyrrViolet'), A.hexc('alienSky300')),
                  land=[{'el': 0.8, 'amp': 1.4, 'waves': 5, 'seed': 6, 'col': c('ink900', 'xeno600', 0.3), 'rim': c('alienSky300', 'zyrrViolet', 0.4)},
                        {'el': 0.3, 'amp': 0.8, 'waves': 8, 'seed': 9, 'col': c('ink900', 'sky900', 0.4), 'rim': c('zyrrViolet', 'xeno600', 0.3)}])


def night_cols():
    return dict(sand=c('desert500', 'xeno600', 0.55), light=c('desert300', 'zyrrViolet', 0.45), dark=c('sky900', 'xeno600', 0.45),
                scorch=c('scorch900', 'xeno600', 0.25), ash=c('ash600', 'xeno600', 0.35), glow=A.hexc('xenoGlow'), glass=c('xeno600', 'ink800', 0.3))


def camp(shot, at, h, cam, rot=0.0, fire=True):
    """
    Lager des Hirten auf dem Duenenkamm: Zelt aus Bahnen mit Stangen und Leinen, Feuerstelle aus Steinen, Packsaettel.
    The shepherd's camp on the dune crest: a tent of cloth lanes with poles and lines, a fire pit of stones, pack saddles.
    """
    mb = W.MeshB()
    x0, y0 = at
    z0 = h(x0, y0)
    mb.push(x0, y0, z0, rot)
    cloth, dark, wood = c('desert300', 'rust600', 0.35), c('rust600', 'ink800', 0.5), c('timber600', 'ink700', 0.3)
    # Zelt: flaches Satteldach aus zwei Bahnen mit Durchhang, Rueckwand / tent: a low ridge of two sagging lanes, back wall
    L_, W_, H_ = 5.0, 3.6, 1.9
    for side in (-1, 1):
        for k in range(6):
            u0, u1 = k / 6, (k + 1) / 6
            sag = lambda u: -0.18 * math.sin(math.pi * u)
            p = [(-L_ / 2 + L_ * u0, 0.0, H_ + sag(u0)), (-L_ / 2 + L_ * u1, 0.0, H_ + sag(u1)), (-L_ / 2 + L_ * u1, side * W_ / 2, 0.15), (-L_ / 2 + L_ * u0, side * W_ / 2, 0.15)]
            mb.face(p if side > 0 else p[::-1], cloth if k % 2 else c(cloth, dark, 0.2), 0)
    mb.face([(-L_ / 2, -W_ / 2, 0.15), (-L_ / 2, W_ / 2, 0.15), (-L_ / 2, 0, H_)], dark, 0)
    mb.ink = 0.4
    for x in (-L_ / 2 - 0.1, L_ / 2 + 0.1):
        mb.tube((x, 0, 0), (x, 0, H_ + 0.3), 0.05, wood, n=5)
    for x, y in ((-L_ / 2 - 1.6, 0.0), (L_ / 2 + 1.6, 0.0), (0.0, -W_ / 2 - 1.4), (0.0, W_ / 2 + 1.4)):
        mb.tube((x, y, 0.05), (x * 0.95 if abs(x) > 0.1 else 0.0, y * 0.4, H_ * 0.92), 0.015, c('paper200', 'rust600', 0.3), n=3)
    mb.ink = 1.0
    # Feuerstelle / fire pit
    R = np.random.default_rng(5)
    for i in range(9):
        a = i / 9 * 2 * math.pi
        mb.cbox(2.2 + math.cos(a) * 0.55, -3.2 + math.sin(a) * 0.55, 0.0, 0.28, 0.24, 0.18 + 0.06 * R.random(), c('rock600', 'ink800', 0.4))
    # Packsaettel und Saecke / pack saddles and sacks
    for i, (x, y) in enumerate(((-3.6, -2.0), (-3.0, -2.6), (3.8, 1.6))):
        mb.cbox(x, y, 0.0, 0.9, 0.6, 0.55, c('timber600', 'desert500', 0.3 + 0.2 * i))
    mb.pop()
    ob = mb.build(shot, 'camp', [W.arch_mat(shot, name='camp_mat')], ink=1.2, cam=cam)
    return ob, Vector((x0 + 2.2 * math.cos(math.radians(rot)) + 3.2 * math.sin(math.radians(rot)), y0 + 2.2 * math.sin(math.radians(rot)) - 3.2 * math.cos(math.radians(rot)), z0 + 0.25))


def beast(mb, kind, x, y, z, rot, col, dark, rng):
    """
    Ziege oder Esel aus Grundformen (Leib liegend gedreht, Beine, Hals, Kopf, Hoerner oder lange Ohren, Schwanz; der
    Esel mit Packsattel), fuer Umrisse vor dem Feuerball. / a goat or a donkey from basic forms (body turned lying,
    legs, neck, head, horns or long ears, tail; the donkey with a pack saddle), for silhouettes against the fireball.
    """
    big = kind == 'donkey'
    L_, r0, leg = (1.35, 0.3, 0.72) if big else (0.95, 0.2, 0.5)
    mb.push(x, y, z, rot)
    # Leib: Rotationskoerper laengs der x-Achse / body: a solid of revolution along the x axis
    mb.stack[-1] = mb.stack[-1] @ Matrix.Translation((0.0, 0.0, leg + r0 * 0.9)) @ Matrix.Rotation(math.radians(90.0), 4, 'Y')
    prof = [(0.02, -L_ / 2), (r0 * 0.7, -L_ / 2 + 0.06), (r0, -L_ * 0.2), (r0 * 1.04, L_ * 0.12), (r0 * 0.85, L_ / 2 - 0.05), (0.02, L_ / 2)]
    mb.revolve(0, 0, [(r, zz) for r, zz in prof], col, n=12)
    mb.pop()
    mb.push(x, y, z, rot)
    hb = leg + r0 * 0.9
    mb.ink = 0.6
    for lx, ly in ((L_ * 0.36, 0.12 if not big else 0.16), (L_ * 0.36, -0.12 if not big else -0.16), (-L_ * 0.34, 0.12 if not big else 0.16), (-L_ * 0.34, -0.12 if not big else -0.16)):
        kn = rng.uniform(-0.04, 0.04)
        mb.tube((lx, ly, hb - r0 * 0.5), (lx + kn, ly, leg * 0.45), 0.055 if not big else 0.075, col, n=5, r2=0.035 if not big else 0.05)
        mb.tube((lx + kn, ly, leg * 0.45), (lx, ly, 0.0), 0.03 if not big else 0.045, dark, n=5)
    # Hals und Kopf / neck and head
    nb = (L_ * 0.42, 0.0, hb + r0 * 0.3)
    nt = (L_ * 0.62, 0.0, hb + r0 * (1.6 if not big else 1.3))
    mb.tube(nb, nt, r0 * 0.42, col, n=6, r2=r0 * 0.3)
    hd = (nt[0] + (0.22 if not big else 0.34), 0.0, nt[2] - (0.08 if not big else 0.18))
    mb.tube(nt, hd, r0 * 0.34, col, n=6, r2=r0 * 0.2)
    if big:
        for sy in (-1, 1):
            mb.tube((nt[0] + 0.02, sy * 0.05, nt[2] + 0.08), (nt[0] - 0.06, sy * 0.12, nt[2] + 0.42), 0.035, col, n=4, r2=0.015)
        # Packsattel mit Saecken / pack saddle with sacks
        mb.ink = 1.0
        mb.cbox(0.0, 0.0, hb + r0 * 0.7, 0.62, 0.7, 0.22, dark)
        for sy in (-1, 1):
            mb.cbox(0.0, sy * 0.38, hb - 0.12, 0.5, 0.24, 0.42, c(dark, col, 0.4))
        mb.ink = 0.6
    else:
        # Hoerner nach hinten gebogen, Bart / horns curved back, beard
        for sy in (-1, 1):
            h0 = Vector((nt[0] + 0.04, sy * 0.05, nt[2] + 0.05))
            h1 = h0 + Vector((-0.12, sy * 0.05, 0.14))
            h2 = h1 + Vector((-0.12, sy * 0.02, -0.02))
            mb.tube(h0, h1, 0.03, dark, n=4, r2=0.02)
            mb.tube(h1, h2, 0.02, dark, n=4, r2=0.008)
        mb.tube((hd[0] - 0.04, 0.0, hd[2] - 0.05), (hd[0] - 0.06, 0.0, hd[2] - 0.16), 0.025, dark, n=4, r2=0.008)
    mb.tube((-L_ / 2, 0.0, hb + r0 * 0.4), (-L_ / 2 - 0.12, 0.0, hb + r0 * (0.9 if not big else -0.2)), 0.03, col, n=4, r2=0.012)
    mb.ink = 1.0
    mb.pop()


def shard(mb, w, d, th, col, rng, mat=SH_PLATE, edge=None):
    """
    Abgerissene Rumpfplatte: gezackter Umriss (sieben bis neun Ecken), Plattenzellen oben, dunkle Bruchkanten.
    A torn hull plate: a jagged outline (seven to nine corners), plate cells on top, dark broken edges.
    """
    n = int(rng.integers(7, 10))
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.25, 0.25)
        k = rng.uniform(0.55, 1.0) if i % 2 else rng.uniform(0.85, 1.1)
        pts.append((math.cos(a) * w / 2 * k, math.sin(a) * d / 2 * k))
    top = [(x, y, th) for x, y in pts]
    mb.face(top, col, mat, [(x / 6.0, y / 3.5) for x, y in pts])
    ec = edge if edge is not None else c('ink800', 'xeno600', 0.3)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        mb.face([(x0, y0, 0.0), (x1, y1, 0.0), (x1, y1, th), (x0, y0, th)], ec, SH_PLAIN)
