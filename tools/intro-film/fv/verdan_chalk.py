"""
Kreide (Stufe C2) fuer B04 (und C02): ein Stueck Schulkreide, das nicht wie eine glatte Karte oder ein Stab liest.
Gemaltes Korn (unregelmaessige helle und dunkle Flocken, Laengskratzer, Poren: keine Rasterpunkte), ein unrunder
Koerper, ausgebrochene Kanten an beiden Enden, eine muschelige Bruchflaeche (heller, frisch) statt eines Sterns, das
abgeschriebene Ende als schraege Schreibflaeche. Dazu Kreidestaub: Flecken an den Fingerkuppen, die nach dem Greifen
erscheinen, und Staubkoerner, die beim Anheben fallen.
Chalk (stage C2) for B04 (and C02): a piece of school chalk that does not read as a smooth card or rod. Painted grain
(irregular light and dark flecks, lengthwise scratches, pores: no halftone dots), an out-of-round body, chipped edges at
both ends, a conchoidal fracture (lighter, fresh) instead of a star, the worn end as a slanted writing face. Plus chalk
dust: smudges on the fingertips that appear after the grasp, and grains that fall when it is lifted.
"""
import math

import numpy as np
from mathutils import Vector

from . import anime as A
from . import world as W


def grain_image(name, seed, size=(512, 256)):
    """Korn als Faktorbild (RGB um 1, Alpha 0): Flocken, Kratzer, Poren / grain as a factor picture: flecks, scratches, pores"""
    w, h = size
    R = np.random.default_rng(seed)
    img = np.ones((h, w, 4), np.float32)
    img[..., 3] = 0.0
    n1 = A.fbm(h, w, 18, seed + 1, 3)
    n2 = A.fbm(h, w, 5, seed + 2, 2)
    f = 0.96 + 0.14 * (n1 - 0.5)
    f = np.where(n2 > 0.7, 1.1, f)
    f = np.where(n2 < 0.26, 0.8, f)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # Laengskratzer (entlang u) / lengthwise scratches (along u)
    for _ in range(26):
        y0 = R.uniform(0, h)
        x0, ln = R.uniform(0, w), R.uniform(40, 220)
        m = (np.abs(yy - y0 - (xx - x0) * R.uniform(-0.03, 0.03)) < R.uniform(0.6, 1.4)) & (xx > x0) & (xx < x0 + ln)
        f = np.where(m, f * R.uniform(0.72, 0.82), f)
    # Poren: kleine unregelmaessige Gruebchen, verschieden gross / pores: small irregular pits of varied size
    for _ in range(160):
        cx, cy, r = R.uniform(0, w), R.uniform(0, h), R.uniform(1.0, 4.0)
        sq = R.uniform(0.5, 1.6)
        m = ((xx - cx) * sq) ** 2 + ((yy - cy) / sq) ** 2 < r * r
        f = np.where(m, f * R.uniform(0.6, 0.74), f)
    img[..., :3] = f[..., None]
    return W.image(name, img, srgb=False)


def chalk_stick(mb, R, length, r, color, mat=0, seg=16, emit=0.12, chips=3):
    """
    Kreidestueck entlang x im Ort des MeshB; mat = Index des Kornmaterials (UV: u entlang, v rundum).
    A piece of chalk along x in the MeshB's frame; mat = index of the grain material (UV: u along, v around).
    """
    c0 = np.asarray(A.hexc(color) if isinstance(color, str) else color, np.float32)
    nr = 11
    xs = np.linspace(-length / 2, length / 2, nr)
    lump = [R.uniform(-1, 1, 3) for _ in range(3)]
    chip_a = [(R.uniform(0, 2 * math.pi), R.uniform(0.35, 0.6), R.uniform(0.35, 0.55)) for _ in range(chips)]
    chip_b = [(R.uniform(0, 2 * math.pi), R.uniform(0.3, 0.5), R.uniform(0.28, 0.42)) for _ in range(max(1, chips - 1))]

    def radius(a, k):
        rr = r * (1.0 + 0.05 * math.sin(3 * a + lump[0][0]) + 0.035 * math.sin(5 * a + lump[1][1]) + 0.04 * math.sin(2 * a + k * 0.9 + lump[2][2]))
        # ausgebrochene Kanten: Bisse nahe den Enden / chipped edges: bites near the ends
        for (ca, wd, dp) in (chip_a if k <= 1 else []):
            d = math.atan2(math.sin(a - ca), math.cos(a - ca))
            rr -= r * dp * math.exp(-(d / wd) ** 2) * (1.0 if k == 0 else 0.45)
        for (ca, wd, dp) in (chip_b if k >= nr - 2 else []):
            d = math.atan2(math.sin(a - ca), math.cos(a - ca))
            rr -= r * dp * math.exp(-(d / wd) ** 2) * (1.0 if k == nr - 1 else 0.45)
        return rr
    rings = []
    for k, x in enumerate(xs):
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            rr = radius(a, k)
            # am Ende sitzen die Bisse auch in x zurueck / at the end the bites also sit back in x
            dx = 0.0
            if k == 0:
                for (ca, wd, dp) in chip_a:
                    d = math.atan2(math.sin(a - ca), math.cos(a - ca))
                    dx += r * dp * 2.2 * math.exp(-(d / wd) ** 2)
            ring.append((x + dx, rr * math.cos(a), rr * math.sin(a)))
        rings.append(ring)
    # Koerper mit Korn-UV (u entlang in Feldern, v rundum) / body with grain UVs
    ul = length / (2 * math.pi * r)
    for k in range(nr - 1):
        for i in range(seg):
            j = (i + 1) % seg
            u0, u1 = k / (nr - 1) * ul, (k + 1) / (nr - 1) * ul
            v0, v1 = i / seg, (i + 1) / seg
            mb.face([rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]], c0, mat=mat, uvs=[(u0, v0), (u0, v1), (u1, v1), (u1, v0)], emit=emit, smooth=True)
    # Bruchflaeche: muschelig (zwei innere Ringe und Mitte mit Versatz in x), flach getont, heller
    # fracture: conchoidal (two inner rings and a centre offset in x), flat toned, lighter
    x0 = xs[0]
    inner = []
    for f_, amp in ((0.66, 0.22), (0.3, 0.32)):
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            rr = radius(a, 0) * f_
            ring.append((x0 - r * (R.uniform(-amp, amp) + 0.08), rr * math.cos(a), rr * math.sin(a)))
        inner.append(ring)
    centre = (x0 - r * R.uniform(0.05, 0.25), r * R.uniform(-0.12, 0.12), r * R.uniform(-0.12, 0.12))
    fresh = np.minimum(c0 * 1.08, 1.0)
    rs = [rings[0]] + inner
    for q in range(2):
        for i in range(seg):
            j = (i + 1) % seg
            tone = fresh * R.uniform(0.9, 1.02)
            mb.face([rs[q][j], rs[q][i], rs[q + 1][i], rs[q + 1][j]], tone, mat=mat, uvs=[(0.1 * i, 0.3 * q), (0.1 * i + 0.1, 0.3 * q), (0.1 * i + 0.1, 0.3 * q + 0.3), (0.1 * i, 0.3 * q + 0.3)], emit=emit)
    for i in range(seg):
        j = (i + 1) % seg
        mb.face([inner[1][j], inner[1][i], centre], fresh * R.uniform(0.92, 1.03), mat=mat, uvs=[(0.2, 0.7), (0.3, 0.7), (0.25, 0.9)], emit=emit)
    # abgeschriebenes Ende: schraege Schreibflaeche, gerundeter Rand / worn end: slanted writing face, rounded rim
    x1 = xs[-1]
    cap = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        rr = radius(a, nr - 1) * 0.62
        cap.append((x1 + r * 0.6 * (0.5 + 0.5 * math.cos(a)), rr * math.cos(a), rr * math.sin(a)))
    for i in range(seg):
        j = (i + 1) % seg
        mb.face([rings[-1][i], rings[-1][j], cap[j], cap[i]], c0 * 1.02, mat=mat, uvs=[(ul, i / seg), (ul, (i + 1) / seg), (ul + 0.1, (i + 1) / seg), (ul + 0.1, i / seg)], emit=emit, smooth=True)
    mb.face(cap[::-1], np.minimum(c0 * 1.06, 1.0), mat=mat, uvs=[(0.5 + 0.4 * math.cos(2 * math.pi * i / seg), 0.5 + 0.4 * math.sin(2 * math.pi * i / seg)) for i in range(seg)][::-1], emit=emit)


class Dust:
    """
    Kreidestaub an der Hand: weiche helle Flecken auf den Fingerkuppen (zur Kamera hin knapp vor der Haut), eingeblendet
    ab t_on; fallende Koerner ab t_fall vom Kreidestueck. Alles in einem Netz mit weicher Scheibe (kein Flimmern).
    Chalk dust at the hand: soft light smudges on the fingertips (just in front of the skin towards the camera), faded in
    from t_on; falling grains from the chalk from t_fall. All in one mesh with a soft disc (no flicker).
    """

    def __init__(self, shot, name, color, marks, n_fall=22, t_on=0.0, t_fall=0.0, seed=3):
        R = np.random.default_rng(seed)
        self.marks = marks
        self.t_on, self.t_fall = t_on, t_fall
        self.mat = W.sprite_mat(name + '_mat', attr_col=True, shape='disc', keep=0.3)
        self.spots = [(m, Vector(off), size, a) for (m, off, size, a) in marks]
        self.fall = [(Vector((R.uniform(-0.03, 0.03), R.uniform(-0.01, 0.01), R.uniform(-0.01, 0.01))), R.uniform(0.0, 0.7), R.uniform(0.0015, 0.0035), R.uniform(0.6, 1.0),
                      R.uniform(-0.02, 0.02), R.uniform(0.18, 0.32)) for _ in range(n_fall)]
        mb = W.MeshB()
        for _ in range(len(self.spots) + n_fall):
            mb.card((0, 0, -50.0), 0.01, 0.01, (0, -1, -50.0), color, alpha=0.0)
        self.ob = mb.build(shot, name, [self.mat], weld=False, shadow=False)
        self.me = self.ob.data
        self.col = np.asarray(W.col(color)[:3], np.float32)

    def update(self, t, fig, cam, src):
        """fig = Figur mit den Marken, cam = Kameraort, src() = Ort der Kreide (Quelle der Koerner) / fig with the marks, cam position, src() = chalk position"""
        cam = Vector(cam)
        V, A_ = [], []
        on = min(1.0, max(0.0, (t - self.t_on) / 0.25))
        for (m, off, size, a) in self.spots:
            p = (fig.bone_world(m[5:]) if m.startswith('bone:') else fig.world(m)) + off
            d = (cam - p).normalized()
            p = p + d * 0.011
            V.extend(self._quad(p, d, size))
            A_.append(a * on)
        s0 = src()
        for (o, delay, size, a, drift, speed) in self.fall:
            tt = t - self.t_fall - delay
            if tt < 0:
                V.extend(self._quad(Vector((0, 0, -50.0)), Vector((0, -1, 0)), 0.0001))
                A_.append(0.0)
                continue
            p = s0 + o + Vector((drift * tt + 0.004 * math.sin(tt * 9.0 + delay * 7.0), 0.0, -speed * tt - 0.5 * 0.35 * tt * tt))
            d = (cam - p).normalized()
            V.extend(self._quad(p, d, size))
            A_.append(a * max(0.0, 1.0 - tt / 1.2))
        self.me.vertices.foreach_set('co', np.asarray([tuple(v) for v in V], np.float32).ravel())
        ca = self.me.color_attributes['Col']
        cols = np.zeros((len(A_) * 4, 4), np.float32)
        cols[:, :3] = self.col
        cols[:, 3] = np.repeat(np.asarray(A_, np.float32), 4)
        ca.data.foreach_set('color', cols.ravel())
        self.me.update()

    @staticmethod
    def _quad(p, d, s):
        r = Vector((0, 0, 1)).cross(d)
        r = r.normalized() if r.length > 1e-6 else Vector((1, 0, 0))
        u = d.cross(r).normalized()
        return [p + (r * sx + u * sy) * s for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
