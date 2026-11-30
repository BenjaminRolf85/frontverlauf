"""
Gezeichnete Effekte des Sternfalls (Anime-Schnitt, Akt IV, nur Film): Truemmerspuren am Himmel (Striche mit hellem Kopf),
Feuerschweif als Band mit laufendem gemaltem Bild, Flammenmantel an der Vorderkante, Feuerball aus gemalten Ballen in
drei flachen Toenen, Druckring ueber den Duenen, Hitzeflimmern als gezeichnete Wellenlinien, Speedlines in eine
Richtung, Aufprallbilder (weiss, schwarz auf weiss), der Xeno-Boden, der sich wie Tinte ausbreitet, und der Schirm mit
dem Gesicht von KERN-0. Deterministisch, Farben nur aus Tokens.
Drawn effects of the Starfall (anime cut, act IV, film only): debris trails in the sky (strokes with a bright head), a
fire trail as a band with a scrolling painted picture, a flame sheath at the leading edge, a fireball of painted lumps in
three flat tones, a pressure ring across the dunes, heat shimmer as drawn wavy lines, speed lines in one direction,
impact frames (white, black on white), the xeno ground spreading like ink, and the screen with KERN-0's face.
Deterministic, colours from tokens only.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

from . import anime as A
from . import atmo as AT
from . import lib as L
from . import world as W

c = A.cmix


def _quads(shot, name, n, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(0, 0, 0)] * (4 * n), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)])
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.tile(np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32), n))
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    ca.data.foreach_set('color', np.ones(16 * n, np.float32))
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    shot.sc.collection.objects.link(ob)
    ob.visible_shadow = False
    return me, ob


def streak_mat(name):
    """Strich: u quer (weicher Rand), v laengs: v = 1 Kopf hell, zum Schwanz ausdunkelnd; additiv / stroke: additive"""
    # spitz auslaufend zu beiden Seiten und zum Schwanz (keine Rechtecke) / tapering to both sides and towards the tail (no rectangles)
    m = W.sprite_mat(name, attr_col=True, add=True, shape='hfade', keep=1.0)
    return m


class Streaks:
    """
    Truemmerspuren: n Striche, die entlang dir fallen (Kopf voran), je mit eigener Laenge, Breite, Geschwindigkeit und
    Startzeit; der Kopf ist ein heller Fleck (zweite Karte). Die Striche liegen in der Welt und drehen sich quer zur Kamera.
    Debris trails: n strokes falling along dir (head first), each with its own length, width, speed and start time; the
    head is a bright spot (a second card). The strokes lie in the world and turn across to the camera.
    """

    def __init__(self, shot, name, n, box, direction, speed, length, width, col_tail, col_head, seed=1, t0=0.0, life=(1.5, 3.0), alpha=1.0, loop=False, origins=None):
        R = np.random.default_rng(seed)
        self.shot, self.n, self.loop = shot, n, loop
        lo, hi = np.array(box[0], np.float64), np.array(box[1], np.float64)
        self.p0 = lo + R.random((n, 3)) * (hi - lo) if origins is None else np.array(origins, np.float64)[R.integers(0, len(origins), n)]
        self.frame = None
        d = np.array(direction, np.float64)
        self.d = d / np.linalg.norm(d)
        self.dirs = self.d[None, :] + R.normal(0, 0.06, (n, 3))
        self.dirs /= np.linalg.norm(self.dirs, axis=1, keepdims=True)
        self.spd = R.uniform(*speed, n)
        self.len = R.uniform(*length, n)
        self.wid = R.uniform(*width, n)
        self.t0 = t0 + R.uniform(0.0, 0.6, n)
        self.life = R.uniform(*life, n)
        self.alpha = alpha
        ct, ch = W.col(col_tail), W.col(col_head)
        self.me, self.ob = _quads(shot, name, n, streak_mat(name))
        col = np.tile(np.array([ct[0], ct[1], ct[2], alpha], np.float32), (4 * n, 1))
        for i in range(n):
            col[4 * i + 2, :3] = ch
            col[4 * i + 3, :3] = ch
        self.col = col
        self.me.color_attributes['Col'].data.foreach_set('color', col.ravel())
        self.hme, self.hob = _quads(shot, name + '_head', n, W.sprite_mat(name + '_head', attr_col=True, add=True, shape='disc', keep=1.0))
        hc = np.tile(np.array([ch[0], ch[1], ch[2], alpha], np.float32), (4 * n, 1))
        self.hcol = hc
        self.hme.color_attributes['Col'].data.foreach_set('color', hc.ravel())

    def update(self, t):
        n = self.n
        cam = np.array(self.shot.cam.matrix_world.translation)
        age = t - self.t0
        if self.loop:
            age = np.mod(age, self.life)
        on = (age > 0) & (age < self.life)
        grow = np.clip(age / (0.25 if not self.loop else 0.08 * self.life), 0, 1) * np.clip((self.life - age) / (0.3 if not self.loop else 0.5 * self.life), 0, 1)
        base = self.p0 if self.frame is None else np.array([tuple(self.frame @ Vector(p)) for p in self.p0])
        head = base + self.dirs * (np.maximum(age, 0) * self.spd)[:, None]
        tail = head - self.dirs * (self.len * grow)[:, None]
        mid = (head + tail) * 0.5
        side = np.cross(self.dirs, mid - cam)
        side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
        w = (self.wid * grow * on)[:, None]
        v = np.empty((n, 4, 3))
        v[:, 0] = tail - side * w * 0.3
        v[:, 1] = tail + side * w * 0.3
        v[:, 2] = head + side * w
        v[:, 3] = head - side * w
        self.me.vertices.foreach_set('co', v.ravel())
        self.me.update()
        # Kopf: helle Scheibe zur Kamera / head: a bright disc facing the camera
        M = self.shot.cam.matrix_world
        right, up = np.array(M.col[0][:3]), np.array(M.col[1][:3])
        hs = (self.wid * 2.6 * grow * on)[:, None]
        hv = np.empty((n, 4, 3))
        hv[:, 0] = head - right * hs - up * hs
        hv[:, 1] = head + right * hs - up * hs
        hv[:, 2] = head + right * hs + up * hs
        hv[:, 3] = head - right * hs + up * hs
        self.hme.vertices.foreach_set('co', hv.ravel())
        self.hme.update()


def flame_atlas(name, cols, n=6, size=(160, 512), seed=3):
    """
    Gezeichnete Flammenzungen, n Varianten nebeneinander: Umriss mit gewellten Raendern und zwei bis drei Spitzen, drei
    flache Toene (aussen rot, Mitte orange, Kern gelb-weiss), dunkle Tuschekante aussen; Fuss unten (v = 0), Spitze oben.
    Rueckgabe (Bild, UV-Rechtecke). / drawn flame tongues, n variants side by side: an outline with wavy edges and two to
    three tips, three flat tones (red outside, orange middle, yellow-white core), a dark ink edge outside; the root at the
    bottom (v = 0), the tip on top. Returns (picture, uv rectangles).
    """
    w, h = size
    R = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    V_ = 1.0 - (yy + 0.5) / h          # 0 Fuss, 1 Spitze / 0 root, 1 tip
    U = ((xx + 0.5) / w - 0.5) * w / h * 3.2   # quer in Laengeneinheiten (Karte 1 : 3.2) / across in length units

    def tongue(u, v, ln, wd, ph, sway):
        """Zunge: Fuss bei v = 0, Spitze bei v = ln; Bauch tief, gewellte Raender / tongue: root at v = 0, tip at v = ln"""
        t = np.clip(v / ln, 0, 1)
        half = wd * (1 - t) ** 0.85 * (0.55 + 0.45 * np.sin(math.pi * np.clip(t * 1.7, 0, 1))) + 0.06 * wd * np.sin(t * 11.0 + ph) * t
        cx = sway * np.sin(t * 3.6 + ph) * t ** 1.4
        return (v >= 0) & (v <= ln) & (np.abs(u - cx) < half)
    tiles = []
    for k in range(n):
        ph, sw = R.uniform(0, 6.28), R.uniform(0.08, 0.16)
        licks = [(R.uniform(0.2, 0.5), R.choice([-1, 1]) * R.uniform(0.25, 0.5), R.uniform(0.3, 0.45)) for _ in range(int(R.integers(1, 4)))]

        def shape(sc_l, sc_w):
            m = tongue(U, V_, 0.98 * sc_l, 0.42 * sc_w, ph, sw)
            for vr, ang, ln in licks:
                # Nebenzunge: am Rand abzweigend, schraeg nach aussen / a side tongue branching off the edge, slanted outwards
                ca, sa = math.cos(ang), math.sin(ang)
                u0 = 0.2 * np.sign(ang) * sc_w
                du, dv = U - u0, V_ - vr
                ur, vv = du * ca - dv * sa, du * sa + dv * ca
                m |= tongue(ur, vv, ln * sc_l, 0.16 * sc_w, ph + 1.0, 0.05)
            return m
        a = shape(1.0, 1.0)
        inner = shape(0.95, 0.86)
        mid = shape(0.74, 0.66)
        core = tongue(U, V_, 0.46, 0.2, ph, sw * 0.6)
        img = np.zeros((h, w, 4), np.float32)
        img[a, :3] = np.asarray(cols[0]) * 0.5
        img[inner, :3] = cols[0]
        img[mid, :3] = cols[1]
        img[core, :3] = cols[2]
        img[..., 3] = a.astype(np.float32)
        tiles.append(img)
    img = np.concatenate(tiles, 1)
    return W.image(name, img), [(i / n + 0.002, 0.0, (i + 1) / n - 0.002, 1.0) for i in range(n)]


class FlameTongues:
    """
    Flammenmantel aus gezeichneten Zungen: je Zunge eine Karte, am Fuss an einem Punkt der Vorderkante, laengs nach
    hinten (Fahrtwind), quer zur Kamera gedreht; Laenge flackert, das Bild wechselt alle zwei Bilder (auf Zweien wie im
    Anime). / a flame sheath of drawn tongues: one card per tongue, rooted at a point of the leading edge, lengthwise
    backwards (slipstream), turned across to the camera; the length flickers, the drawing changes every two frames (on
    twos as in anime).
    """

    def __init__(self, shot, name, origins, direction, length, width, cols, n=40, seed=3, add=False, alpha=1.0, jitter=0.12):
        R = np.random.default_rng(seed)
        img, self.uvs = flame_atlas(name, cols, seed=seed)
        mat = W.sprite_mat(name, tex=img, attr_col=True, add=add, keep=1.0)
        self.me, self.ob = _quads(shot, name, n, mat)
        self.shot, self.n = shot, n
        o = np.array(origins, np.float64)
        self.p0 = o[R.integers(0, len(o), n)] if n != len(o) else o
        d = np.array(direction, np.float64)
        d /= np.linalg.norm(d)
        self.dirs = d[None, :] + R.normal(0, jitter, (n, 3))
        self.dirs /= np.linalg.norm(self.dirs, axis=1, keepdims=True)
        self.len = R.uniform(*length, n)
        self.wid = R.uniform(*width, n)
        self.ph = R.uniform(0, 6.28, n)
        self.cell = R.integers(0, len(self.uvs), n)
        col = np.ones((4 * n, 4), np.float32)
        col[:, 3] = alpha
        self.me.color_attributes['Col'].data.foreach_set('color', col.ravel())

    def update(self, t):
        n = self.n
        cam = np.array(self.shot.cam.matrix_world.translation)
        step = int(t * L.FPS) // 2
        fl = 0.78 + 0.22 * np.sin(step * 2.3 + self.ph) * np.sin(step * 0.9 + self.ph * 2)
        root = self.p0
        tip = root + self.dirs * (self.len * fl)[:, None]
        mid = (root + tip) * 0.5
        side = np.cross(self.dirs, mid - cam)
        side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
        w = self.wid[:, None] * 0.5
        v = np.empty((n, 4, 3))
        v[:, 0] = root - side * w
        v[:, 1] = root + side * w
        v[:, 2] = tip + side * w
        v[:, 3] = tip - side * w
        self.me.vertices.foreach_set('co', v.ravel())
        uvl = np.empty((n, 8), np.float32)
        for i in range(n):
            u0, v0, u1, v1 = self.uvs[int((self.cell[i] + step) % len(self.uvs))]
            uvl[i] = (u0, v0, u1, v0, u1, v1, u0, v1)
        self.me.uv_layers[0].data.foreach_set('uv', uvl.ravel())
        self.me.update()


def _band_tex(seed, cols, size=(256, 1024), lumps=16, kind='fire'):
    """
    Gemaltes Band (kachelt laengs): Feuer = Zungen in drei Toenen mit hellem Kern, Rauch = Ballen in drei Toenen.
    A painted band (tiles lengthwise): fire = tongues in three tones with a bright core, smoke = lumps in three tones.
    """
    if kind == 'smoke':
        return AT._column_tex(seed, cols[0], cols[1], cols[2], size=size, lumps=lumps)
    if kind == 'shimmer':
        # Hitzeflimmern: duenne Wellenlinien laengs, durchscheinend / heat shimmer: thin wavy lines lengthwise, translucent
        w, h = size
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        a = np.zeros((h, w), np.float32)
        R = np.random.default_rng(seed)
        for k in range(7):
            x0 = w * (0.12 + 0.76 * k / 6) + R.uniform(-8, 8)
            xc = x0 + 9 * np.sin(yy * 2 * math.pi * R.integers(5, 9) / h + R.uniform(0, 6))
            a = np.maximum(a, np.clip(1.6 - np.abs(xx - xc), 0, 1) * (0.5 + 0.5 * np.sin(yy * 2 * math.pi * 3 / h + k)))
        col = np.ones((h, w, 3), np.float32) * np.asarray(cols[0], np.float32)
        return np.concatenate([col, a[..., None]], 2)
    w, h = size
    R = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X = (xx + 0.5) / w - 0.5
    # Zungen: Breite schwankt laengs, Kante mit kurzen Spitzen / tongues: the width wobbles lengthwise, the edge has short points
    n1 = np.zeros(h, np.float32)
    for k in range(5):
        n1 += np.sin(np.arange(h) * 2 * math.pi * (k + 2) / h + R.uniform(0, 6.28)) / (k + 1)
    wid = 0.34 + 0.08 * n1[:, None] / 2.0
    sp = 0.05 * np.abs(np.sin(yy * 2 * math.pi * 14 / h + X * 3))
    d = wid + sp - np.abs(X)
    a = np.clip(d * w / 1.4 + 0.5, 0, 1)
    core = np.abs(X) < wid * 0.45
    mid = np.abs(X) < wid * 0.75
    col = np.where(core[..., None], np.asarray(cols[2], np.float32), np.where(mid[..., None], np.asarray(cols[1], np.float32), np.asarray(cols[0], np.float32)))
    return np.concatenate([col, a[..., None]], 2)


class Ribbon:
    """
    Schweif als Band entlang einer Bahn (Punkte path(s), s = 0 Spitze .. 1 Ende), zur Kamera gedreht, mit einem
    gemalten Bild, das laengs laeuft; Breite je Weg width(s); Deckung zum Ende hin aus. add = additiv (Feuer).
    A trail as a band along a path (points path(s), s = 0 tip .. 1 end), turned to the camera, with a painted picture
    running lengthwise; width per distance width(s); alpha fading towards the end. add = additive (fire).
    """

    def __init__(self, shot, name, cols, kind='fire', nseg=48, add=False, alpha=1.0, seed=3, repeat=3.0, speed=1.2, keep=0.8, fade=1.4):
        self.shot, self.nseg, self.speed, self.repeat = shot, nseg, speed, repeat
        img = W.image(name, _band_tex(seed, cols, kind=kind))
        self.mat = W.sprite_mat(name, tex=img, attr_col=True, add=add, keep=keep)
        self.mat.node_tree.nodes['tex'].extension = 'REPEAT'
        n = nseg
        me = bpy.data.meshes.new(name)
        me.from_pydata([(0, 0, 0)] * (2 * (n + 1)), [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)])
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        s_ = np.linspace(0, 1, n + 1)
        a = np.clip(s_ / 0.04, 0, 1) * (1 - s_) ** fade * alpha
        col = np.ones((4 * n, 4), np.float32)
        uv = np.zeros((4 * n, 2), np.float32)
        for i in range(n):
            col[4 * i:4 * i + 4, 3] = (a[i], a[i], a[i + 1], a[i + 1])
            uv[4 * i:4 * i + 4] = ((0, s_[i] * repeat), (1, s_[i] * repeat), (1, s_[i + 1] * repeat), (0, s_[i + 1] * repeat))
        ca.data.foreach_set('color', col.ravel())
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
        me.materials.append(self.mat)
        self.me = me
        self.ob = bpy.data.objects.new(name, me)
        shot.sc.collection.objects.link(self.ob)
        self.ob.visible_shadow = False

    def update(self, t, path, width):
        n = self.nseg
        cam = np.array(self.shot.cam.matrix_world.translation)
        s_ = np.linspace(0, 1, n + 1)
        P = np.array([tuple(path(s)) for s in s_], np.float64)
        tan = np.gradient(P, axis=0)
        side = np.cross(tan, P - cam)
        side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
        wd = np.array([width(s) for s in s_])[:, None]
        v = np.empty((n + 1, 2, 3))
        v[:, 0] = P - side * wd
        v[:, 1] = P + side * wd
        self.me.vertices.foreach_set('co', v.ravel())
        self.me.update()
        self.mat.node_tree.nodes['map'].inputs['Location'].default_value[1] = (t * self.speed) % 1.0


def puff_cards(shot, name, seeds, dark, mid, light, rim=None, size=(384, 384)):
    """Ballen fuer den Feuerball: drei Toene (Schatten, Mitte, Licht) aus zwei Puff-Bildern / lumps for the fireball"""
    img, uvs = AT.puff_atlas(name, seeds, dark, light, rim=rim, size=size, n=9, flat_base=False)
    return img, uvs


def padded_puffs(name, seeds, dark, light, rim, size=256, pad=0.3):
    """Ballenbilder mit freiem Rand (die Ballen werden nicht am Kartenrand abgeschnitten) / lump pictures with a free margin"""
    tiles = []
    for sd in seeds:
        t = AT._puff(sd, dark, light, rim, n=9, size=(size, size), flat_base=False)
        P = int(size * pad)
        big = np.zeros((size + 2 * P, size + 2 * P, 4), np.float32)
        big[P:P + size, P:P + size] = t
        tiles.append(big)
    img = np.concatenate(tiles, 1)
    k = len(seeds)
    return W.image(name, img), [(i / k + 0.002, 0.0, (i + 1) / k - 0.002, 1.0) for i in range(k)]


class Fireball:
    """
    Feuerball als Haufen gemalter Ballenkarten: im Kern hell (gelb-weiss), aussen Glut, oben steigender dunkler Rauch;
    waechst schnell, dann langsam, steigt als Pilz. Karten zur Kamera, nach Entfernung sortiert (Ursprung je Karte).
    Fireball as a heap of painted lump cards: bright in the core (yellow white), embers outside, dark smoke rising on top;
    grows fast, then slowly, rises as a mushroom. Cards facing the camera.
    """

    def __init__(self, shot, name, origin, t0, radius=120.0, n=26, seed=5, rise=260.0, core=False):
        R = np.random.default_rng(seed)
        self.shot, self.t0, self.r, self.n, self.rise = shot, t0, radius, n, rise
        self.origin = np.array(origin, np.float64)
        self.layers = []
        spec = [(c('fire400', 'red700', 0.5), c('yellow400', 'flash100', 0.5), A.hexc('flash100'), n // 2, 1.0, 0.35, 0.0),
                (c('red700', 'xeno600', 0.35), c('fire400', 'red500', 0.35), c('yellow400', 'fire400', 0.4), n // 2, 1.0, 0.9, 0.15),
                (c('ink800', 'xeno600', 0.45), c('xeno600', 'zyrrViolet', 0.45), c('zyrrViolet', 'fire400', 0.35), n // 3, 1.05, 1.6, 0.35)]
        if core:
            # gezeichneter Kern: helle Ballen vor der Glut, zur Kamera versetzt (innere Schicht sichtbar) / a drawn core: bright lumps before the embers
            spec.append((c('yellow400', 'fire400', 0.35), c('yellow400', 'flash100', 0.6), A.hexc('flash100'), n // 3, 0.55, 0.3, 0.05))
        for k, (dk, lt, rim, cnt, sc, up, lag) in enumerate(spec):
            img, uvs = padded_puffs('%s_%d' % (name, k), (3 + k * 5, 7 + k * 5, 11 + k * 5), dk, lt, rim)
            mat = W.sprite_mat('%s_%d' % (name, k), tex=img, attr_col=True, keep=0.95 - 0.3 * k)
            me, ob = _quads(shot, '%s_%d' % (name, k), cnt, mat)
            uvl = []
            for i in range(cnt):
                u0, v0, u1, v1 = uvs[i % len(uvs)]
                uvl += [u0, v0, u1, v0, u1, v1, u0, v1]
            me.uv_layers[0].data.foreach_set('uv', np.asarray(uvl, np.float32))
            a = R.uniform(0, 2 * math.pi, cnt)
            el = R.uniform(-0.1, 1.0, cnt)
            dirs = np.stack([np.cos(a) * (1 - 0.5 * el), np.sin(a) * (1 - 0.5 * el), el + up], 1)
            if k == 3:
                dirs = dirs * 0.45
            self.layers.append(dict(me=me, ob=ob, dirs=dirs, var=R.uniform(0.6, 1.2, cnt), sc=sc, lag=lag * 2.0, col=np.ones((4 * cnt, 4), np.float32), up=up, zoff=(0.0, 0.45, 0.9, 0.25)[k],
                                    toward=0.55 if k == 3 else 0.0))

    def update(self, t):
        M = self.shot.cam.matrix_world
        right, upv = np.array(M.col[0][:3]), np.array(M.col[1][:3])
        for ly in self.layers:
            age = max(0.0, t - self.t0 - ly['lag'])
            on = t >= self.t0 + ly['lag']
            g = 1 - math.exp(-age * 2.6) + 0.12 * age
            pos = self.origin + ly['dirs'] * (self.r * g * ly['var'])[:, None] + np.array([0, 0, self.rise * (age ** 1.3) * 0.18 * ly['up'] + self.r * ly['zoff'] * g])
            if ly['toward']:
                tc = np.array(M.translation) - self.origin
                pos = pos + tc / np.linalg.norm(tc) * self.r * ly['toward'] * g
            sz = self.r * ly['sc'] * (0.35 + 0.6 * g) * ly['var'] * on
            fade = math.exp(-max(0.0, age - 0.6) * 0.5) if ly['lag'] < 0.2 else 1.0
            n = len(ly['var'])
            v = np.empty((n, 4, 3))
            rv, uv_ = np.outer(sz, right), np.outer(sz, upv)
            v[:, 0] = pos - rv - uv_
            v[:, 1] = pos + rv - uv_
            v[:, 2] = pos + rv + uv_
            v[:, 3] = pos - rv + uv_
            ly['me'].vertices.foreach_set('co', v.ravel())
            ly['col'][:, 3] = fade * on
            ly['me'].color_attributes['Col'].data.foreach_set('color', ly['col'].ravel())
            ly['me'].update()


class ShockRing:
    """
    Druckring ueber den Duenen: ein flacher Ring aus Staubkarten am Boden, der nach aussen laeuft, dazu ein heller
    Lichtring (additiv) knapp ueber dem Sand. / pressure ring across the dunes: a flat ring of dust cards on the ground
    running outwards, plus a bright light ring (additive) just above the sand.
    """

    def __init__(self, shot, name, centre, height, t0, speed=900.0, n=90, seed=7, size=(30.0, 70.0), dark=None, light=None):
        R = np.random.default_rng(seed)
        self.shot, self.t0, self.speed, self.h, self.n = shot, t0, speed, height, n
        self.c = np.array(centre, np.float64)
        dark = dark if dark is not None else c('desert500', 'zyrrViolet', 0.3)
        light = light if light is not None else c('desert300', 'flash100', 0.4)
        img, uvs = AT.puff_atlas(name, (5, 9, 13), dark, light, size=(384, 160), n=10, soft=6.0)
        mat = W.sprite_mat(name, tex=img, attr_col=True, keep=0.6)
        self.me, self.ob = _quads(shot, name, n, mat)
        uvl = []
        for i in range(n):
            u0, v0, u1, v1 = uvs[i % len(uvs)]
            uvl += [u0, v0, u1, v0, u1, v1, u0, v1]
        self.me.uv_layers[0].data.foreach_set('uv', np.asarray(uvl, np.float32))
        self.ang = np.linspace(0, 2 * math.pi, n, endpoint=False) + R.uniform(-0.03, 0.03, n)
        self.var = R.uniform(0.7, 1.3, n)
        self.size = size
        self.col = np.ones((4 * n, 4), np.float32)

    def update(self, t):
        age = t - self.t0
        on = age > 0
        r = max(0.0, age) * self.speed * (1 - 0.25 * min(1.0, max(0.0, age) / 3.0))
        M = self.shot.cam.matrix_world
        right, upv = np.array(M.col[0][:3]), np.array(M.col[1][:3])
        n = self.n
        pos = self.c + np.stack([np.cos(self.ang) * r, np.sin(self.ang) * r, np.zeros(n)], 1)
        pos[:, 2] = [self.h(p[0], p[1]) for p in pos]
        sz = (self.size[0] + (self.size[1] - self.size[0]) * min(1.0, max(age, 0) / 2.0)) * self.var * on
        pos[:, 2] += sz * 0.35
        rv, uv_ = np.outer(sz, right), np.outer(sz * 0.42, upv)
        v = np.empty((n, 4, 3))
        v[:, 0] = pos - rv - uv_
        v[:, 1] = pos + rv - uv_
        v[:, 2] = pos + rv + uv_
        v[:, 3] = pos - rv + uv_
        self.me.vertices.foreach_set('co', v.ravel())
        self.col[:, 3] = on * math.exp(-max(0.0, age - 1.2) * 0.7)
        self.me.color_attributes['Col'].data.foreach_set('color', self.col.ravel())
        self.me.update()


def impact_frames(shot, sky=None):
    """
    Aufprallbilder: weisse Flaeche vor der Kamera und Speedlines; set(kind) mit kind in (None, 'white', 'bw').
    Schwarz auf Weiss: alle Flaechen schwarz, Himmel und Dunst weiss (wie B02).
    Impact frames: a white plane in front of the camera and speed lines; set(kind) with kind in (None, 'white', 'bw').
    Black on white: all faces black, sky and haze white (as B02).
    """
    # vor der Kamera, aber hinter der Nahgrenze / in front of the camera but beyond the near clip
    d0 = max(0.3, shot.cam.data.clip_start * 1.6)
    white = L.cam_plane(shot, L.flat('white', name='imp_white'), dist=d0, scale=1.3, name='imp_white')
    white.visible_shadow = False
    lines = L.speed_lines(shot, n=72, dist=d0 * 1.05, seed=11, inner=0.22, color='ink')
    lines.visible_shadow = False
    hz = W.haze_group().nodes['color'].outputs[0]
    # Dunstfarbe erst beim Umschalten merken: die Einstellungen setzen W.haze oft erst nach impact_frames (sonst blieb
    # das Grau des Knotens stehen) / remember the haze colour only when switching: shots often call W.haze after
    # impact_frames (otherwise the node's default grey stuck)
    state = {'hz': None, 'lights': None}

    def set_(kind, lights):
        L.hide(white, kind != 'white')
        L.hide(lines, kind != 'bw')
        if kind == 'bw':
            shot.toon.set_light((0, 0, 0, 1), (0, 0, 0, 1), (0, 0, 0, 1))
            if sky is not None:
                AT.sky_tint(sky, (30, 30, 30))
            if state['hz'] is None:
                state['hz'] = tuple(hz.default_value)
            hz.default_value = (1, 1, 1, 1)
        else:
            shot.toon.set_light(*lights)
            if sky is not None:
                AT.sky_tint(sky, (1, 1, 1))
            if state['hz'] is not None:
                hz.default_value = state['hz']
                state['hz'] = None
    return set_


def wind_lines(shot, name, n, dist, direction=(1.0, 0.0), seed=3, color='paper50', alpha=0.5, length=(0.2, 0.7), width=(0.002, 0.006)):
    """
    Speedlines in eine Richtung (Fahrtwind) vor der Kamera: duenne Striche, die je Bild weiterwandern.
    Speed lines in one direction (slipstream) in front of the camera: thin strokes that travel on per frame.
    """
    R = np.random.default_rng(seed)
    m = W.sprite_mat(name, attr_col=True, add=False, shape='hfade', keep=1.0)
    me, ob = _quads(shot, name, n, m)
    ob.parent = shot.cam
    ob.location = (0, 0, -dist)
    w = shot.px(dist) * shot.w
    h = w * shot.h / shot.w
    cc = W.col(color)
    col = np.tile(np.array([cc[0], cc[1], cc[2], alpha], np.float32), (4 * n, 1))
    me.color_attributes['Col'].data.foreach_set('color', col.ravel())
    st = dict(x=R.uniform(-0.7, 0.7, n) * w, y=R.uniform(-0.5, 0.5, n) * h, ln=R.uniform(*length, n) * w, wd=R.uniform(*width, n) * w, sp=R.uniform(1.2, 2.4, n) * w, w=w, h=h, me=me)
    d = np.array(direction, np.float64)
    d /= np.linalg.norm(d)

    def update(t, k=1.0):
        x = (st['x'] + st['sp'] * t) % (1.6 * st['w']) - 0.8 * st['w']
        cx, cy = x * d[0] - st['y'] * d[1], x * d[1] + st['y'] * d[0]
        px, py = -d[1], d[0]
        n_ = len(x)
        v = np.zeros((n_, 4, 3))
        ln, wd = st['ln'] * k, st['wd'] * (k > 0.01)
        # Strich: v laengs (hfade blendet beide Enden), u quer / stroke
        for j, (a, b) in enumerate(((-0.5, -1), (-0.5, 1), (0.5, 1), (0.5, -1))):
            v[:, j, 0] = cx + d[0] * ln * a + px * wd * b
            v[:, j, 1] = cy + d[1] * ln * a + py * wd * b
        st['me'].vertices.foreach_set('co', v.ravel())
        st['me'].update()
    return ob, update


# ---------- Xeno-Boden / xeno ground ----------
def ink_spread_mat(shot, name, growth, cols, edge=0.03):
    """
    Boden, der sich wie Tinte faerbt: growth = Bild (Graustufe, Rot-Kanal) mit der Zeit, zu der jeder Punkt bedeckt wird
    (0..1 auf die Dauer gestreckt); ein Wert 'grow' (0..1) im Material zeigt den Stand. Bedeckt: zwei Violetttoene und
    leuchtende Adern (Gruen- und Blaukanal des Bildes), an der Front eine dunkle Tuschekante; sonst durchsichtig.
    Ground that colours like ink: growth = a picture (red channel) with the time at which each point gets covered; a value
    'grow' (0..1) in the material shows the progress. Covered: two violet tones and glowing veins (green and blue channel
    of the picture), a dark ink edge at the front; transparent otherwise.
    """
    m = bpy.data.materials.new(name)
    nt, n, Lk = L._nodes(m)
    uv = n.new('ShaderNodeUVMap')
    tx = n.new('ShaderNodeTexImage')
    tx.image = growth
    tx.interpolation = 'Linear'
    tx.extension = 'CLIP'
    Lk.new(uv.outputs['UV'], tx.inputs['Vector'])
    sep = n.new('ShaderNodeSeparateColor')
    Lk.new(tx.outputs['Color'], sep.inputs[0])
    gv = n.new('ShaderNodeValue')
    gv.name = 'grow'
    gv.outputs[0].default_value = 0.0
    covered = W._m(n, Lk, 'LESS_THAN', sep.outputs[0], gv.outputs[0])
    front = W._m(n, Lk, 'MULTIPLY', covered, W._m(n, Lk, 'GREATER_THAN', sep.outputs[0], W._m(n, Lk, 'SUBTRACT', gv.outputs[0], edge)))
    base = W._mix(n, Lk, W._m(n, Lk, 'GREATER_THAN', sep.outputs[1], 0.5), W._rgb(n, 'c0', W.col(cols[0])), W._rgb(n, 'c1', W.col(cols[1])))
    vein = W._m(n, Lk, 'GREATER_THAN', sep.outputs[2], 0.5)
    tg = n.new('ShaderNodeGroup')
    tg.node_tree = shot.toon.g
    Lk.new(base, tg.inputs['Base'])
    col = W._mix(n, Lk, vein, tg.outputs[0], W._rgb(n, 'vein', W.col(cols[2])))
    col = W._mix(n, Lk, front, col, W._rgb(n, 'edge', W.col(cols[3])))
    W._finish(m, col, keep=W._m(n, Lk, 'MULTIPLY', vein, 0.8), alpha=covered)
    return m


def growth_map(size, seed, centre=(0.5, 0.5), tendrils=9, aniso=(1.0, 1.0)):
    """
    Zeitkarte der Ausbreitung (R), Fleckenmuster (G), Adern (B): Abstand vom Fuss mit Rauschen und Auslaeufern
    (Ranken), die schneller wachsen. / time map of the spread (R), blotch pattern (G), veins (B): distance from the foot
    with noise and runners (tendrils) that grow faster.
    """
    R = np.random.default_rng(seed)
    h = w = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X, Y = ((xx + 0.5) / w - centre[0]) / aniso[0], ((yy + 0.5) / h - centre[1]) / aniso[1]
    r = np.sqrt(X * X + Y * Y)
    a = np.arctan2(Y, X)
    n = A.fbm(h, w, size / 10.0, seed, 4) - 0.5
    t = r * (1.0 + 0.7 * n)
    for k in range(tendrils):
        ak = R.uniform(-math.pi, math.pi)
        wob = 0.12 * np.sin(r * R.uniform(14, 24) + R.uniform(0, 6))
        da = np.abs(np.angle(np.exp(1j * (a - ak - wob))))
        run = np.exp(-(da * r / 0.018) ** 2)
        t = np.minimum(t, r * (0.45 + 0.2 * R.random()) + (1 - run) * 2.0)
    # 1.0 = Inkreis der Karte / 1.0 = the map's inscribed circle
    t = np.clip(t / 0.52, 0, 1)
    g = (A.fbm(h, w, size / 18.0, seed + 3, 3) > 0.52).astype(np.float32)
    vn = A.fbm(h, w, size / 7.0, seed + 5, 3)
    veins = (np.abs(vn - 0.5) < 0.006).astype(np.float32) * (r < 0.45)
    return np.stack([t, g, veins, np.ones_like(t)], 2)


# ---------- KERN-0 ----------
def _rrect(X, Y, x0, y0, x1, y1, r):
    """Maske eines Rechtecks mit runden Ecken (Bildkoordinaten in Pixeln) / mask of a rounded rectangle (pixels)"""
    cx, cy = np.clip(X, x0 + r, x1 - r), np.clip(Y, y0 + r, y1 - r)
    return (X - cx) ** 2 + (Y - cy) ** 2 <= r * r


def _seg_d(X, Y, a, b):
    """Abstand zu einer Strecke / distance to a segment"""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1)
    return np.hypot(X - ax - t * dx, Y - ay - t * dy)


def _hex(X, Y, cx, cy, r):
    dx, dy = np.abs(X - cx), np.abs(Y - cy)
    return (dy < r * 0.866) & (dx * 0.866 + dy * 0.5 < r * 0.866)


def kern_face(size=(1024, 640), state='on'):
    """
    KERN-0 auf dem grossen Schirm, nach dem Portraet des Spiels gezeichnet: vor einem dunkelblauen Grund mit cyanen
    Leiterbahnen der Kopf aus Stahl (abgerundeter Kasten, Fasen in drei Toenen, Fugen, Nieten), oben drei Sechseck-
    leuchten, seitlich Ohrmodule mit Leuchtbalken, zwei Antennen mit Leuchtkugeln, vorn der dunkle Bildschirm mit Zeilen;
    darauf zwei quadratische Augen mit hellem Kern und Hof und ein Strich als Mund; Tuschelinien um alle Formen; unten
    der Kragen mit dem Sechseckkern. 'boot' = Kopf dunkel, nur eine Startzeile auf dem Bildschirm.
    KERN-0 on the big screen, drawn after the game's portrait: against a dark blue ground with cyan circuit traces the
    steel head (a rounded box, bevels in three tones, joints, rivets), three hexagon lights on top, ear modules with light
    bars at the sides, two antennas with glowing balls, the dark screen with scan rows at the front; on it two square eyes
    with a bright core and halo and a stroke as the mouth; ink lines around every shape; below the collar with the
    hexagon core. 'boot' = the head dark, only a boot line on the screen.
    """
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X, Y = xx + 0.5, yy + 0.5
    ink = c('ink900', 'nexusSteel', 0.05)
    bg, trace = c('ink900', 'nexusGlow', 0.12), c('nexusGlow', 'ink900', 0.35)
    steel, steel_l, steel_d = c('nexusIce', 'nexusSteel', 0.45), c('nexusIce', 'paper50', 0.3), c('nexusSteel', 'ink800', 0.45)
    glass, glow, core = c('ink900', 'nexusSteel', 0.1), A.hexc('nexusGlow'), c('nexusGlow', 'nexusIce', 0.6)
    on = state == 'on'
    k = 1.0 if on else 0.45
    img = np.empty((h, w, 3), np.float32)
    img[:] = bg
    # Leiterbahnen im Grund: rechtwinklige Zuege mit Endpunkten / circuit traces: right-angled runs with end dots
    R = np.random.default_rng(5)
    for i in range(26):
        x0, y0 = R.uniform(0, w), R.uniform(0, h)
        x1 = x0 + R.choice([-1, 1]) * R.uniform(40, 180)
        y1 = y0 + R.choice([-1, 1]) * R.uniform(30, 140)
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1))):
            m = _seg_d(X, Y, a, b) < 1.6
            img[m] = img[m] * 0.4 + np.asarray(trace) * 0.6 * k
        m = np.hypot(X - x1, Y - y1) < 4.5
        img[m] = np.asarray(glow) * k + img[m] * (1 - k)
    # Kragen mit Sechseckkern / collar with the hexagon core
    col_m = _rrect(X, Y, w * 0.22, h * 0.86, w * 0.78, h * 1.2, 30)
    img[col_m] = steel_d
    img[_rrect(X, Y, w * 0.3, h * 0.88, w * 0.7, h * 1.2, 24)] = steel
    hx = _hex(X, Y, w * 0.5, h * 0.96, h * 0.06)
    img[hx] = steel_d
    img[_hex(X, Y, w * 0.5, h * 0.96, h * 0.04)] = glow if on else steel_d
    # Antennen / antennas
    for sx in (-1, 1):
        a, b = (w * (0.5 + sx * 0.16), h * 0.2), (w * (0.5 + sx * 0.22), h * 0.02)
        d = _seg_d(X, Y, a, b)
        img[d < 7] = ink
        img[d < 4.5] = steel_d
        dd = np.hypot(X - b[0], Y - b[1])
        img[dd < 15] = ink
        img[dd < 12] = glow if on else steel_d
        img[(dd < 5) & on] = core
    # Ohrmodule / ear modules
    for sx in (-1, 1):
        x0, x1 = (w * 0.205, w * 0.25) if sx < 0 else (w * 0.75, w * 0.795)
        m = _rrect(X, Y, x0 - 4, h * 0.3 - 4, x1 + 4, h * 0.66 + 4, 12)
        img[m] = ink
        img[_rrect(X, Y, x0, h * 0.3, x1, h * 0.66, 10)] = steel_d
        img[_rrect(X, Y, (x0 + x1) / 2 - 4, h * 0.36, (x0 + x1) / 2 + 4, h * 0.6, 3)] = glow if on else steel_d
    # Kopfkasten: Tusche, Stahl, Fase hell oben, dunkel unten / head box: ink, steel, bevel light on top, dark below
    hx0, hy0, hx1, hy1 = w * 0.25, h * 0.17, w * 0.75, h * 0.86
    img[_rrect(X, Y, hx0 - 6, hy0 - 6, hx1 + 6, hy1 + 6, 46)] = ink
    head = _rrect(X, Y, hx0, hy0, hx1, hy1, 40)
    img[head] = steel_d
    img[_rrect(X, Y, hx0 + 8, hy0 + 6, hx1 - 8, hy1 - 14, 34)] = steel
    top = head & (Y < hy0 + 22) & _rrect(X, Y, hx0 + 10, hy0 + 4, hx1 - 10, hy1, 34)
    img[top] = steel_l
    # Fugen und Nieten / joints and rivets
    for x in (hx0 + 60, hx1 - 60):
        m = (np.abs(X - x) < 1.8) & (Y > hy0 + 6) & (Y < hy0 + 70)
        img[m] = ink
    for x, y in ((hx0 + 26, hy0 + 30), (hx1 - 26, hy0 + 30), (hx0 + 26, hy1 - 34), (hx1 - 26, hy1 - 34)):
        dd = np.hypot(X - x, Y - y)
        img[dd < 7] = ink
        img[dd < 5] = steel_l
    # drei Sechseckleuchten / three hexagon lights
    for x in (0.4, 0.5, 0.6):
        img[_hex(X, Y, w * x, h * 0.25, 26)] = ink
        img[_hex(X, Y, w * x, h * 0.25, 22)] = steel_d
        img[_hex(X, Y, w * x, h * 0.25, 15)] = glow if on else steel_d
        img[_hex(X, Y, w * x, h * 0.25, 7) & on] = core
    # Bildschirm / screen
    sx0, sy0, sx1, sy1 = w * 0.32, h * 0.35, w * 0.68, h * 0.77
    img[_rrect(X, Y, sx0 - 7, sy0 - 7, sx1 + 7, sy1 + 7, 24)] = ink
    scr = _rrect(X, Y, sx0, sy0, sx1, sy1, 18)
    img[scr] = glass
    rows = scr & (np.floor(Y / 5) % 2 == 0)
    img[rows] = img[rows] * 0.82
    gl = scr & (X - sx0 < (sy1 - Y) * 0.35 + 30) & (X - sx0 > (sy1 - Y) * 0.35 + 10)
    img[gl] = img[gl] * 0.75 + np.asarray(steel_l) * 0.25
    if not on:
        m = scr & (np.abs(Y - (sy0 + sy1) / 2) < 3) & (np.abs(X - w / 2) < w * 0.12)
        img[m] = glow
        return img
    ey = sy0 + (sy1 - sy0) * 0.4
    for ex in (w * 0.42, w * 0.58):
        d = np.maximum(np.abs(X - ex), np.abs(Y - ey))
        halo = scr & (d < 56)
        f = (0.5 * np.clip(1 - (d[halo] - 30) / 26, 0, 1))[:, None]
        img[halo] = img[halo] + (np.asarray(glow) - img[halo]) * f
        img[scr & (d < 36)] = glow
        img[scr & (d < 20)] = core
    m = scr & (np.abs(Y - (sy0 + (sy1 - sy0) * 0.78)) < 5) & (np.abs(X - w / 2) < w * 0.07)
    img[m] = glow
    return img


class Plume:
    """
    Rauchsaeule aus gemalten Wolkenkarten (zwei Toene und ein heller Saum zur Lichtseite), entlang einer Bahn, die mit
    dem Wind umbiegt; die Karten steigen langsam und quellen ein wenig (kein Kreislauf: in wenigen Sekunden wandert
    Rauch kaum). Die Karten werden von oben nach unten angelegt: die unteren liegen vorn.
    A smoke column of painted cloud cards (two tones and a light fringe towards the light), along a path bending over
    with the wind; the cards rise slowly and billow a little (no cycle: in a few seconds smoke hardly travels). The cards
    are laid out from top to bottom: the lower ones lie in front.
    """

    def __init__(self, shot, name, origin, dark, light, rim=None, n=16, rise=500.0, wind=(-300.0, 0.0), size=(30.0, 160.0), seed=3, drift=6.0, alpha=1.0):
        R = np.random.default_rng(seed)
        img, uvs = padded_puffs(name, (seed, seed + 4, seed + 8, seed + 12), dark, light, rim)
        mat = W.sprite_mat(name, tex=img, attr_col=True, keep=0.5)
        self.me, self.ob = _quads(shot, name, n, mat)
        uvl = []
        for i in range(n):
            u0, v0, u1, v1 = uvs[int(R.integers(0, len(uvs)))]
            if R.random() < 0.5:
                u0, u1 = u1, u0
            uvl += [u0, v0, u1, v0, u1, v1, u0, v1]
        self.me.uv_layers[0].data.foreach_set('uv', np.asarray(uvl, np.float32))
        self.shot, self.n, self.drift = shot, n, drift
        s_ = np.linspace(1.0, 0.0, n) + R.uniform(-0.02, 0.02, n)
        s_ = np.clip(s_, 0.0, 1.0)
        o = np.array(origin, np.float64)
        wv = np.array([wind[0], wind[1], 0.0])
        self.pos = o + np.outer(s_ ** 1.6, wv) + np.outer(s_ ** 0.85, [0, 0, rise]) + np.stack([R.uniform(-0.3, 0.3, n), R.uniform(-0.3, 0.3, n), np.zeros(n)], 1) * (size[0] + (size[1] - size[0]) * s_[:, None] ** 0.75) * 0.5
        self.sz = (size[0] + (size[1] - size[0]) * s_ ** 0.75) * R.uniform(0.85, 1.15, n)
        self.ph = R.uniform(0, 6.28, n)
        col = np.ones((4 * n, 4), np.float32)
        col[:, 3] = alpha
        self.me.color_attributes['Col'].data.foreach_set('color', col.ravel())

    def update(self, t):
        M = self.shot.cam.matrix_world
        right, upv = np.array(M.col[0][:3]), np.array(M.col[1][:3])
        k = 1.0 + 0.04 * np.sin(t * 0.8 + self.ph)
        p = self.pos + np.outer(np.ones(self.n), [0, 0, self.drift * t]) * (0.5 + self.sz[:, None] / self.sz.max())
        sz = self.sz * k * 0.5
        v = np.empty((self.n, 4, 3))
        rv, uv_ = np.outer(sz, right), np.outer(sz, upv)
        v[:, 0] = p - rv - uv_
        v[:, 1] = p + rv - uv_
        v[:, 2] = p + rv + uv_
        v[:, 3] = p - rv + uv_
        self.me.vertices.foreach_set('co', v.ravel())
        self.me.update()
