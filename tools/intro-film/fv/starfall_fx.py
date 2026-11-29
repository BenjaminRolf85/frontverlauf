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

    def __init__(self, shot, name, origin, t0, radius=120.0, n=26, seed=5, rise=260.0):
        R = np.random.default_rng(seed)
        self.shot, self.t0, self.r, self.n, self.rise = shot, t0, radius, n, rise
        self.origin = np.array(origin, np.float64)
        self.layers = []
        for k, (dk, lt, rim, cnt, sc, up, lag) in enumerate((
                (c('fire400', 'red700', 0.5), c('yellow400', 'flash100', 0.5), A.hexc('flash100'), n // 2, 1.0, 0.35, 0.0),
                (c('red700', 'xeno600', 0.35), c('fire400', 'red500', 0.35), c('yellow400', 'fire400', 0.4), n // 2, 1.0, 0.9, 0.15),
                (c('ink800', 'xeno600', 0.45), c('xeno600', 'zyrrViolet', 0.45), c('zyrrViolet', 'fire400', 0.35), n // 3, 1.05, 1.6, 0.35))):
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
            self.layers.append(dict(me=me, ob=ob, dirs=dirs, var=R.uniform(0.6, 1.2, cnt), sc=sc, lag=lag * 2.0, col=np.ones((4 * cnt, 4), np.float32), up=up, zoff=(0.0, 0.45, 0.9)[k]))

    def update(self, t):
        M = self.shot.cam.matrix_world
        right, upv = np.array(M.col[0][:3]), np.array(M.col[1][:3])
        for ly in self.layers:
            age = max(0.0, t - self.t0 - ly['lag'])
            on = t >= self.t0 + ly['lag']
            g = 1 - math.exp(-age * 2.6) + 0.12 * age
            pos = self.origin + ly['dirs'] * (self.r * g * ly['var'])[:, None] + np.array([0, 0, self.rise * (age ** 1.3) * 0.18 * ly['up'] + self.r * ly['zoff'] * g])
            sz = self.r * ly['sc'] * (0.35 + 0.6 * g) * ly['var'] * on
            fade = math.exp(-max(0.0, age - 0.6) * 0.5) if ly['lag'] == 0.0 else 1.0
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
    state = {'hz': tuple(hz.default_value), 'lights': None}

    def set_(kind, lights):
        L.hide(white, kind != 'white')
        L.hide(lines, kind != 'bw')
        if kind == 'bw':
            shot.toon.set_light((0, 0, 0, 1), (0, 0, 0, 1), (0, 0, 0, 1))
            if sky is not None:
                AT.sky_tint(sky, (30, 30, 30))
            hz.default_value = (1, 1, 1, 1)
        else:
            shot.toon.set_light(*lights)
            if sky is not None:
                AT.sky_tint(sky, (1, 1, 1))
            hz.default_value = state['hz']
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
def kern_face(size=(640, 400), state='on'):
    """
    Das Gesicht von KERN-0 auf dem Schirm (nach dem Portraet): dunkles Glas, zwei quadratische cyane Augen mit hellem
    Kern, ein Strich als Mund, ein Hof um die Augen, feine Zeilen; 'boot' = nur die Zeilen und ein Strich.
    KERN-0's face on the screen (after the portrait): dark glass, two square cyan eyes with a bright core, a stroke as the
    mouth, a halo around the eyes, fine scan rows; 'boot' = only the rows and one stroke.
    """
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X, Y = (xx + 0.5) / w, (yy + 0.5) / h
    glass, glow, core, halo = c('ink900', 'nexusSteel', 0.12), A.hexc('nexusGlow'), c('nexusGlow', 'nexusIce', 0.6), c('ink900', 'nexusGlow', 0.25)
    img = np.empty((h, w, 3), np.float32)
    img[:] = glass
    rows = (np.floor(yy / 4) % 2 == 0)
    img[rows] = img[rows] * 0.85
    if state == 'boot':
        k = np.abs(Y - 0.5) < 0.012
        img[k] = glow
        return img
    for cx in (0.31, 0.69):
        d = np.maximum(np.abs(X - cx) * w / h, np.abs(Y - 0.42))
        img[d < 0.21] = img[d < 0.21] * 0.5 + halo * 0.5
        img[d < 0.13] = glow
        img[d < 0.075] = core
    m = (np.abs(Y - 0.72) < 0.022) & (np.abs(X - 0.5) < 0.17)
    img[m] = glow
    # drei Sechsecke ueber den Augen (wie im Portraet) / three hexagons above the eyes (as in the portrait)
    for cx in (0.38, 0.5, 0.62):
        dx, dy = np.abs(X - cx) * w / h, np.abs(Y - 0.13)
        hexm = (dy < 0.05) & (dx * 0.866 + dy * 0.5 < 0.05)
        img[hexm] = core
        ring = (dy < 0.065) & (dx * 0.866 + dy * 0.5 < 0.065) & ~hexm
        img[ring] = img[ring] * 0.4 + glow * 0.6
    # Rahmenlicht oben / frame light on top
    img[Y < 0.03] = img[Y < 0.03] * 0.5 + glow * 0.5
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
