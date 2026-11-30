"""
Die vier weiteren Anfuehrer als Filmfiguren (Anime-Schnitt, Stufe B1): Teile, Koerperhoehe, Gesichtszeichnungen, Wind
und die Glieder, denen ihr Tuch ausweicht. make() stellt eine Figur auf; die Posen stehen in fv/poses_leaders.py.
The four further leaders as film figures (anime cut, stage B1): pieces, body height, face drawings, wind and the limbs
their cloth gives way to. make() places a figure; the poses are in fv/poses_leaders.py.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

from . import anime as A
from . import figure as F
from . import korvat as K
from . import lib as L
from . import poses as P
from . import poses_leaders as PL

# Schenkel und Unterschenkel als Kapseln (Radius am Hueft-, Knie-, Knoechelgelenk) / thighs and shins as capsules (radius at hip, knee, ankle joint)
LEGS = [('legL', 'kneeL', 0.165, 0.125), ('legR', 'kneeR', 0.165, 0.125), ('kneeL', 'footL', 0.125, 0.1), ('kneeR', 'footR', 0.125, 0.1)]

# Schenkel fuer den Rockschoss (weich an den Beinen haengende Ecken des Koerperteils) / thighs for the coat skirt (vertices of the body piece hanging softly on the legs)
SKIRT = [('legL', 'kneeL', 0.185, 0.14), ('legR', 'kneeR', 0.185, 0.14)]
# Rumpf als zwei Kapseln von der Huefte zur Schulter (das Tuch bleibt vor dem Koerper) / the trunk as two capsules from hip to shoulder (cloth stays off the body)
BODY = [('legL', 'armL', 0.2, 0.2), ('legR', 'armR', 0.2, 0.2)]

LEADERS = {
    'korvat': {
        'pieces': ['fig_korvat_body', 'fig_korvat_head', 'fig_korvat_cape'], 'head': 'fig_korvat_head', 'cloth': ['fig_korvat_cape'],
        'faces': {'neutral': 'fig-korvat-head', 'narrow': 'fig-korvat-head-narrow', 'narrowhalf': 'fig-korvat-head-narrowhalf', 'blink': 'fig-korvat-head-blink'},
        'height': 1.86, 'wind': dict(direction=(-0.7, 0, -0.7), strength=0.35, wave=0.07), 'stand': P.STAND, 'hero': P.KORVAT_POINT, 'hero_rot': 12,
        'collide': {'fig_korvat_cape': LEGS}, 'skirt': {'fig_korvat_body': SKIRT},
    },
    'dravon': {
        'pieces': ['fig_dravon_body', 'fig_dravon_head', 'fig_dravon_coat'], 'head': 'fig_dravon_head', 'cloth': ['fig_dravon_coat'],
        'faces': {'neutral': 'fig-dravon-head', 'narrow': 'fig-dravon-head-narrow', 'narrowhalf': 'fig-dravon-head-narrowhalf', 'blink': 'fig-dravon-head-blink'},
        'height': 1.9, 'wind': dict(direction=(-0.8, 0, -0.6), strength=0.16, wave=0.045, speed=0.8), 'stand': P.STAND, 'hero': PL.DRAVON_WALL, 'hero_rot': 14,
        'collide': {'fig_dravon_coat': LEGS},
    },
    'velkar': {
        'pieces': ['fig_velkar_body', 'fig_velkar_head', 'fig_velkar_coat'], 'head': 'fig_velkar_head', 'cloth': ['fig_velkar_coat'],
        'faces': {'neutral': 'fig-velkar-head', 'smile': 'fig-velkar-head-smile', 'smilehalf': 'fig-velkar-head-smilehalf', 'narrow': 'fig-velkar-head-narrow', 'blink': 'fig-velkar-head-blink'},
        'height': 1.8, 'wind': dict(direction=(-0.95, 0, -0.3), strength=0.42, wave=0.08, speed=1.1), 'stand': P.STAND, 'hero': PL.KESH_BRIDGE, 'hero_rot': 16,
        'collide': {'fig_velkar_coat': LEGS + BODY},
    },
    'alvenia': {
        'pieces': ['fig_alvenia_body', 'fig_alvenia_head', 'fig_alvenia_cape'], 'head': 'fig_alvenia_head', 'cloth': ['fig_alvenia_cape'],
        'faces': {'neutral': 'fig-alvenia-head', 'narrow': 'fig-alvenia-head-narrow', 'narrowhalf': 'fig-alvenia-head-narrowhalf', 'blink': 'fig-alvenia-head-blink'},
        'height': 1.8, 'wind': dict(direction=(-0.85, 0, -0.5), strength=0.3, wave=0.07, speed=0.9), 'stand': PL.VALEN_STAND, 'hero': PL.VALEN_VIGIL, 'hero_rot': 8,
        'collide': {'fig_alvenia_cape': LEGS + BODY},
    },
    'meridon': {
        'pieces': ['fig_meridon_body', 'fig_meridon_head', 'fig_meridon_coat'], 'head': 'fig_meridon_head', 'cloth': ['fig_meridon_coat'],
        'faces': {'neutral': 'fig-meridon-head', 'smirk': 'fig-meridon-head-smirk', 'smirkhalf': 'fig-meridon-head-smirkhalf', 'narrow': 'fig-meridon-head-narrow', 'blink': 'fig-meridon-head-blink'},
        'height': 1.74, 'wind': dict(direction=(-0.9, 0, -0.4), strength=0.4, wave=0.09, speed=1.2), 'stand': P.STAND, 'hero': PL.NEREZZA_DECK, 'hero_rot': 12,
        'collide': {'fig_meridon_coat': LEGS},
    },
}


def make(shot, key, loc=(0, 0, 0), rot=0.0, wind=None, pose=None, t=0.0, height=None):
    """Figur eines Anfuehrers aufstellen (Tuch ohne Randlicht, Ausweichen des Tuchs eingerichtet) / place a leader's figure (cloth without rim light, cloth collision set up)"""
    sp = LEADERS[key]
    w = wind if wind is not None else (F.Wind(**sp['wind']) if sp.get('wind') else None)
    fig = F.Figure(shot, sp['pieces'], loc=loc, rot=rot, height=height or sp['height'], wind=w, name=key)
    for c in sp.get('cloth', []):
        fig.no_rim(c)
    for piece, caps in sp.get('collide', {}).items():
        fig.collide(piece, caps)
    for piece, caps in sp.get('skirt', {}).items():
        fig.collide(piece, caps, bones=('legL', 'legR'), soft=0.045)
    glow_keys(fig)
    fig.set_pose(pose if pose is not None else sp['stand'])
    fig.update(t)
    return fig


def glow_keys(fig):
    """
    Leuchtmaske aus den Schluesselfarben der Figur (meta.glow im Export): Ecken in genau dieser Vertexfarbe leuchten
    (das Leuchtgruen der Velkar steht nicht in der Leuchtliste des Spiels). Staerke je Teil ueber fill['glowoff'].
    Glow mask from the figure's key colours (meta.glow in the export): vertices of exactly this vertex colour glow (the
    Velkar glowing green is not in the game's glow list). Strength per piece through fill['glowoff'].
    """
    for pc in fig.pieces:
        keys = pc.data['figure'].get('meta', {}).get('glow') or []
        if not keys:
            continue
        me = pc.fill_me
        n = len(me.loops)
        col = np.empty(n * 4, np.float32)
        me.color_attributes['Col'].data.foreach_get('color', col)
        col = col.reshape(-1, 4)[:, :3]
        g = np.empty(n * 3, np.float32)
        me.attributes['glow'].data.foreach_get('vector', g)
        g = g.reshape(-1, 3)
        for k in keys:
            g[np.abs(col - np.asarray(k, np.float32)[None, :]).sum(1) < 0.012, 0] = 1.0
        me.attributes['glow'].data.foreach_set('vector', g.ravel())
        me.update()


# ---------- Buehne der Proben / stage of the proofs ----------
def srgb(*parts):
    """Farbe aus Tokens mischen: ('a',) oder ('a', 'b', t), dann optional ein Faktor / mix a colour from tokens"""
    c = A.hexc(parts[0]) if len(parts) < 3 else A.cmix(parts[0], parts[1], parts[2])
    return c * (parts[-1] if len(parts) in (2, 4) else 1.0)


def lin(*parts):
    return A.lin(np.clip(srgb(*parts), 0, 1))


def light(shot, shadow, mid, lit, az, el):
    """Drei Lichtbaender und die Sonne (Azimut 0 = hinter der Figur, die nach -y blickt) / three light bands and the sun (azimuth 0 = behind the figure, which faces -y)"""
    shot.toon.set_light(shadow, mid, lit)
    rot, sdir = A.sun_rot(az, el)
    shot.sunlight(rot=tuple(rot))
    return sdir


def finish(shot, sdir, haze, rim, bounce, haze_range=(14.0, 220.0, 0.7), rim_width=0.3, bounce_amount=0.26):
    A.haze_all(shot, haze, start=haze_range[0], dist=haze_range[1], amount=haze_range[2])
    A.rim_units(shot, sdir, rim, width=rim_width)
    K.bounce_units(shot, bounce, bounce_amount)


def camera(shot, target, dist, az, height, lens, aim=(0, 0, 0)):
    """Kamera um ein Ziel: Abstand, Azimut (0 = von vorn, + = von der linken Seite der Figur), Hoehe gegen das Ziel / camera about a target"""
    a = math.radians(az)
    t = Vector(target)
    shot.cam.data.lens = lens
    pos = t + Vector((math.sin(a) * dist, -math.cos(a) * dist, height))
    shot.look(pos, t + Vector(aim))
    return pos


class Rain:
    """Regen als schraege Striche in einem Kasten um die Figur, faellt und beginnt oben neu / rain as slanted streaks in a box around the figure, falling and wrapping"""

    def __init__(self, shot, n=420, box=(9.0, 7.0, 6.0), centre=(0, 0.5, 2.2), slant=(0.16, 0.0), speed=9.0, length=0.55, width=0.012, color=None, alpha=0.5, seed=7):
        R = np.random.default_rng(seed)
        self.p0 = (R.random((n, 3)) - 0.5) * np.array(box) + np.array(centre)
        self.len = length * (0.6 + 0.8 * R.random(n))
        self.box, self.centre, self.speed = np.array(box), np.array(centre), speed * (0.8 + 0.4 * R.random(n))
        self.dir = np.array([slant[0], slant[1], -1.0])
        self.dir /= np.linalg.norm(self.dir)
        self.w = width
        me = bpy.data.meshes.new('rain')
        me.from_pydata(np.zeros((n * 4, 3)).tolist(), [], [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(n)])
        me.materials.append(L.flat(color or lin('paper50'), name='rain', alpha=alpha))
        self.ob = bpy.data.objects.new('rain', me)
        shot.sc.collection.objects.link(self.ob)
        self.ob.visible_shadow = False
        self.update(0.0)

    def update(self, t):
        p = self.p0 + self.dir[None, :] * (self.speed * t)[:, None]
        lo = self.centre - self.box / 2
        p = (p - lo) % self.box + lo
        a = p
        b = p + self.dir[None, :] * self.len[:, None]
        side = np.array([self.w, 0, 0])
        v = np.stack([a - side, a + side, b + side, b - side], 1).reshape(-1, 3)
        self.ob.data.vertices.foreach_set('co', v.astype(np.float32).ravel())
        self.ob.data.update()


class Vapour:
    """Atemdampf: wenige runde, halb durchsichtige Wolken, die vom Ventil wegziehen, wachsen und vergehen / breath vapour: a few round, translucent puffs drifting away from the valve, growing and fading"""

    def __init__(self, shot, origin, color, n=6, life=1.1, drift=(0.12, -0.04, 0.02), size=(0.022, 0.05), seed=3):
        R = np.random.default_rng(seed)
        m = L.flat(color, name='vapour', alpha=0.42)
        self.items = []
        for i in range(n):
            ob = L.prim(shot, 'uv', m, loc=origin, size=1, ink=False, segments=20, smooth=True)
            ob.visible_shadow = False
            self.items.append((ob, R.normal(size=3) * 0.012, i * life / n, R.uniform(*size), R.uniform(0.8, 1.2)))
        self.origin, self.life, self.drift = Vector(origin), life, Vector(drift)

    def update(self, t):
        for ob, off, birth, sz, sp in self.items:
            p = ((t - birth) % self.life) / self.life
            s = sz * (0.35 + 0.65 * math.sin(min(1.0, p * 1.5) * math.pi * 0.5)) * (1 - L.seg(p, 0.7, 1.0))
            ob.scale = (max(s * 1.25, 1e-4), max(s, 1e-4), max(s * 0.9, 1e-4))
            ob.location = self.origin + Vector(off) * (1 + 3 * p) + self.drift * (p * sp) + Vector((0, 0, 0.03 * p * p))


class Rays:
    """Strahlenkranz hinter der Figur (wie auf den Portraets): schmale, halb durchsichtige Keile um eine Mitte, die sich langsam drehen / ray burst behind the figure (as on the portraits): narrow translucent wedges about a centre, turning slowly"""

    def __init__(self, shot, centre, color, n=22, r0=1.2, r1=60.0, width=0.07, alpha=0.2, seed=2, spin=0.02):
        R = np.random.default_rng(seed)
        self.c, self.n, self.r0, self.spin = np.array(centre, float), n, r0, spin
        self.a = (np.arange(n) + R.uniform(-0.25, 0.25, n)) / n * 2 * math.pi
        self.w = width * R.uniform(0.6, 1.5, n)
        self.r1 = r1 * R.uniform(0.6, 1.0, n)
        me = bpy.data.meshes.new('rays')
        me.from_pydata(np.zeros((n * 3, 3)).tolist(), [], [(i * 3, i * 3 + 1, i * 3 + 2) for i in range(n)])
        me.materials.append(L.flat(color, alpha=alpha))
        self.ob = bpy.data.objects.new('rays', me)
        shot.sc.collection.objects.link(self.ob)
        self.ob.visible_shadow = False
        self.update(0.0)

    def update(self, t):
        a = self.a + t * self.spin
        v = np.zeros((self.n, 3, 3))
        for k, (da, r) in enumerate(((0.0, self.r0), (-1.0, None), (1.0, None))):
            ang = a + da * self.w
            rr = self.r1 if r is None else np.full(self.n, r)
            v[:, k, 0] = self.c[0] + np.cos(ang) * rr
            v[:, k, 1] = self.c[1]
            v[:, k, 2] = self.c[2] + np.sin(ang) * rr
        self.ob.data.vertices.foreach_set('co', v.reshape(-1, 3).astype(np.float32).ravel())
        self.ob.data.update()


def beam(shot, origin, target, r0, r1, color, alpha):
    """Lichtkegel eines Scheinwerfers / the light cone of a searchlight"""
    ob = L.beam(shot, L.flat(color, alpha=alpha), origin, target, radius=0.5, segments=20, ink=False)
    me = ob.data
    # oben weiter als unten / wider at the far end
    zs = [v.co.z for v in me.vertices]
    for v in me.vertices:
        k = r1 if v.co.z > 0 else r0
        v.co.x *= k * 2
        v.co.y *= k * 2
    ob.visible_shadow = False
    del zs
    return ob


def face_keys(fig, sp, keys, step=False):
    """Mimik-Spur aus Namen: [(t, 'narrow', Anteil)] / expression track from names"""
    names = sp['faces']
    fig.face_setup(sp['head'], list(names.values()))
    fig.face([(t, names[n], k) for t, n, k in keys], step=step)


def blink(t0, name='blink'):
    return [(t0, name, 0.0), (t0 + 0.05, name, 1.0), (t0 + 0.15, name, 1.0), (t0 + 0.21, name, 0.0)]


# --- Dravon: Nacht auf der Mauerkrone, Scheinwerfer im Ruecken, Regen / night on the wall top, searchlights behind, rain ---
def stage_dravon(kind):
    sp = LEADERS['dravon']
    s = L.Shot(3.5 if kind == 'motion' else 1.0)
    close = kind == 'close'
    sdir = light(s, lin('dravonAnthracite', 'sky700', 0.35, 1.75), lin('rock400', 'dravonGold', 0.2, 0.98), lin('paper50', 'dravonGold', 0.3), 56.0 if not close else 128.0, 24.0 if not close else 18.0)
    L.sky(s, [(-1, lin('dravonBlack')), (-0.03, lin('dravonBlack', 'dravonAnthracite', 0.5)), (0.04, lin('dravonGold', 'dravonAnthracite', 0.5)), (0.22, lin('dravonAnthracite', 'dravonBlack', 0.35)), (1, lin('ink900'))])
    # Mauerkrone aus Beton mit niedriger Bruestung / concrete wall top with a low parapet
    wall = L.toon(s, lin('dravonAnthracite', 'rock400', 0.4))
    L.prim(s, 'cube', wall, loc=(0, 0.9, -1.5), size=(26, 3.4, 3.0), px=2.2)
    L.prim(s, 'cube', wall, loc=(0, 2.35, 0.19), size=(26, 0.5, 0.38), px=2.2)
    for i in (-3, -2, 2, 3):
        L.prim(s, 'cube', wall, loc=(i * 2.9, 2.35, 0.68), size=(1.5, 0.5, 0.6), px=2.2)
    fig = make(s, 'dravon', rot=14 if not close else 4, pose=PL.DRAVON_WALL)
    for o, tg, a in (((-9, 30, -6), (-3.5, -2, 9), 0.2), ((11, 34, -6), (4.5, -3, 11), 0.16), ((2, 40, -6), (-9, 0, 14), 0.1)):
        beam(s, o, tg, 0.5, 3.4, lin('dravonGold', 'paper50', 0.45), a)
    rain = Rain(s, n=300, box=(11.0, 7.0, 6.5), centre=(0, 3.4, 2.4), slant=(0.2, -0.05), length=0.4, width=0.006, alpha=0.4) if os.environ.get('FV_RAIN', '1') == '1' else None
    finish(s, sdir, lin('dravonAnthracite', 'dravonGold', 0.18), lin('paper50', 'dravonGold', 0.35), lin('dravonGold', 'dravonAnthracite', 0.4), rim_width=0.5)
    if kind == 'hero':
        camera(s, (0, 0, 1.0), 7.0, -8.0, -0.72, 62, aim=(0.05, 0, -0.02))
        fig.set_pose(PL.DRAVON_WATCH)
        fig.update(0.4)
    elif kind == 'close':
        fig.set_pose(PL.DRAVON_WALL)
        fig.layer(P.breathe(0.6, phase=0.3))
        face_keys(fig, sp, [(0.0, 'narrowhalf', 0.0), (0.3, 'narrowhalf', 1.0), (0.385, 'narrow', 1.0)], step=True)
        fig.update(0.0)
        e = fig.world('eyes')
        valve = fig.bone_world('head', (0, 0.03, 0.26))
        puffs = Vapour(s, valve, lin('paper50', 'dravonGold', 0.12), drift=(0.16, -0.05, -0.02))
        cam0 = camera(s, e + Vector((0, 0, -0.05)), 0.95, -9.0, -0.07, 85)

        @s.on
        def update(t):
            fig.update(t)
            puffs.update(t + 0.6)
            if rain:
                rain.update(t)
            p = L.ease_out(L.seg(t, 0, 1.0))
            ee = fig.world('eyes')
            s.look(cam0 + (ee - cam0).normalized() * (0.04 * p), ee + Vector((0, 0, -0.045)))
        update(float(os.environ.get('FV_T', '0.9')))
    else:
        fig.layer(P.breathe(1.0, phase=0.1))
        fig.layer(P.sway(0.4))
        fig.track([(0.0, PL.DRAVON_WATCH), (0.5, PL.DRAVON_WATCH), (1.35, PL.DRAVON_WALL, L.ease_io), (1.7, PL.DRAVON_WALL), (2.5, PL.DRAVON_ORDER, L.ease_io), (3.5, PL.DRAVON_ORDER)])
        face_keys(fig, sp, blink(0.9) + [(2.6, 'narrow', 0.0), (2.75, 'narrow', 1.0)])
        cam0 = camera(s, (0, 0, 1.0), 7.3, -8.0, -0.72, 62, aim=(0.05, 0, -0.02))
        aim = Vector((0.05, 0, 0.98))

        @s.on
        def update(t):
            fig.update(t)
            if rain:
                rain.update(t)
            p = L.ease_io(L.seg(t, 0, 3.5))
            s.look(cam0 + (aim - cam0).normalized() * (0.5 * p), aim)
        update(0.0)
    return s


class Halos:
    """Lichthof vor leuchtenden Glaesern: je Glas zwei runde, halb durchsichtige Scheiben, die mit der Staerke wachsen / halo in front of glowing lenses: two round translucent discs per lens growing with the strength"""

    def __init__(self, shot, fig, piece, color, ymin=0.75, radius=0.085):
        d = L.unit_data(piece)
        part = d['parts'][0]
        keys = d['figure'].get('meta', {}).get('glow') or []
        pos, col = part['pos'].astype(np.float64), part['col']
        m = (np.abs(col - np.asarray(keys[0], np.float32)[None, :]).sum(1) < 0.012) & (pos[:, 1] > ymin)
        head = fig.rig.head[fig.rig.index['head']]
        self.fig, self.items, self.r = fig, [], radius
        for side in (-1, 1):
            k = m & (pos[:, 0] * side > 0.02)
            c = pos[k].mean(0)
            n = c - np.array([0.0, c[1] - 0.12, 0.0])
            for kk, (rr, al) in enumerate(((1.0, 0.16), (0.62, 0.22))):
                ob = L.prim(shot, 'uv', L.flat(color, name='halo%d' % kk, alpha=al), size=1, ink=False, segments=24, smooth=True)
                ob.visible_shadow = False
                self.items.append((ob, c - head + n / np.linalg.norm(n) * 0.03, rr))

    def update(self, k):
        for ob, rel, rr in self.items:
            ob.location = self.fig.bone_world('head', rel)
            s = max(1e-4, self.r * rr * k) * self.fig.scale * L.TILE * 2
            ob.scale = (s, s, s)


def glow(fig, piece, k):
    """Leuchtstaerke eines Teils 0..1 / glow strength of a piece 0..1"""
    fig.obs[piece][0]['glowoff'] = 1.0 - float(k)


class Aurora:
    """
    Polarlicht: gewellte Baender weit hinten, je Band mehrere halb durchsichtige Schichten uebereinander (unten hell,
    nach oben verblassend), die langsam wandern.
    Aurora: wavy bands far behind, several translucent layers on top of each other per band (bright at the bottom,
    fading upward), drifting slowly.
    """

    def __init__(self, shot, bands, seed=5):
        self.items = []
        R = np.random.default_rng(seed)
        for (x0, x1, y, z0, h, color, alpha) in bands:
            n = 72
            ph = R.uniform(0, 6.28)
            for k, (hk, ak) in enumerate(((1.0, 0.3), (0.62, 0.34), (0.34, 0.4), (0.14, 0.5))):
                me = bpy.data.meshes.new('aurora')
                me.from_pydata(np.zeros(((n + 1) * 2, 3)).tolist(), [], [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(n)])
                me.materials.append(L.flat(color, alpha=alpha * ak))
                ob = bpy.data.objects.new('aurora', me)
                shot.sc.collection.objects.link(ob)
                ob.visible_shadow = False
                self.items.append((ob, n, x0, x1, y + k * 0.5, z0, h * hk, ph))
        self.update(0.0)

    def update(self, t):
        for ob, n, x0, x1, y, z0, h, ph in self.items:
            u = np.linspace(0, 1, n + 1)
            x = x0 + (x1 - x0) * u
            w = np.sin(u * 7.0 + ph + t * 0.3) * 0.6 + np.sin(u * 17.0 + ph * 2 - t * 0.45) * 0.25
            lo = z0 + w * 22.0
            # Strahlen: der obere Rand zackt / rays: the upper edge is jagged
            hi = lo + h * (0.55 + 0.45 * np.abs(np.sin(u * 61.0 + ph * 3 + t * 0.7))) * np.sin(np.pi * np.clip(u * 1.1, 0, 1)) ** 0.5
            v = np.stack([np.stack([x, np.full_like(x, y), lo], 1), np.stack([x, np.full_like(x, y), hi], 1)], 1).reshape(-1, 3)
            ob.data.vertices.foreach_set('co', v.astype(np.float32).ravel())
            ob.data.update()


# --- Velkar: Polarnacht auf der Glasbruecke, Polarlicht / polar night on the glass bridge, aurora ---
def stage_velkar(kind):
    sp = LEADERS['velkar']
    s = L.Shot(3.5 if kind == 'motion' else 1.0)
    close = kind == 'close'
    sdir = light(s, lin('sky700', 'velkarTealDeep', 0.4, 1.35), lin('velkarIce', 'paper100', 0.3, 0.96), lin('velkarFrost', 'paper50', 0.35), 150.0 if not close else 140.0, 30.0 if not close else 22.0)
    L.sky(s, [(-1, lin('sky800', 'velkarTealDeep', 0.3, 0.7)), (-0.02, lin('velkarTealDeep', 'sky800', 0.35)), (0.05, lin('velkarTealDeep', 'velkarFrost', 0.35)), (0.3, lin('sky700', 'velkarTealDeep', 0.35)), (1, lin('sky800', 'ink900', 0.4))], stars=0.5)
    aur = Aurora(s, [(-420, 300, 400, 78, 160, lin('velkarGreen', 'velkarTeal', 0.2), 0.62), (-200, 460, 440, 150, 130, lin('velkarTeal', 'velkarGreen', 0.35), 0.5)])
    # Glasbruecke: Bodenplatte, Messinggelaender mit Pfosten, Glasfelder / glass bridge: deck, brass rail with posts, glass panels
    brass = L.toon(s, lin('brass400', 'velkarIce', 0.2))
    steel = L.toon(s, lin('velkarLab', 'velkarIce', 0.3))
    L.prim(s, 'cube', L.toon(s, lin('velkarIce', 'velkarTealDeep', 0.35)), loc=(0, 0.25, -0.08), size=(30, 1.9, 0.16), px=2.2)
    L.prim(s, 'cube', steel, loc=(0, -0.66, -0.2), size=(30, 0.1, 0.42), px=2.2)
    rail_y, rail_z = -0.34, 1.03
    L.beam(s, brass, (-15, rail_y, rail_z), (15, rail_y, rail_z), radius=0.024, segments=12, px=2.0)
    L.beam(s, steel, (-15, rail_y, 0.14), (15, rail_y, 0.14), radius=0.016, segments=8, px=1.6)
    for i in range(-6, 7):
        L.beam(s, steel, (i * 1.9 + 0.95, rail_y, 0.0), (i * 1.9 + 0.95, rail_y, rail_z), radius=0.02, segments=8, px=1.8)
    glass = L.flat(lin('velkarTeal', 'velkarFrost', 0.5), name='bridge_glass', alpha=0.13)
    L.mesh_obj(s, 'glass', [(-15, rail_y, 0.14), (15, rail_y, 0.14), (15, rail_y, rail_z), (-15, rail_y, rail_z)], [(0, 1, 2, 3)], glass).visible_shadow = False
    fig = make(s, 'velkar', rot=16 if not close else 30, pose=PL.KESH_BRIDGE)
    finish(s, sdir, lin('velkarTealDeep', 'velkarFrost', 0.3), lin('velkarFrost', 'velkarGreen', 0.3), lin('velkarTeal', 'velkarFrost', 0.4), rim_width=0.34, bounce_amount=0.3)
    head = sp['head']
    if kind == 'hero':
        fig.update(0.5)
        camera(s, (0, 0, 1.0), 6.4, 10.0, -0.74, 62, aim=(-0.12, 0, 0.04))
    elif kind == 'close':
        fig.layer(P.breathe(0.6, phase=0.3))
        face_keys(fig, sp, [(0.0, 'smilehalf', 0.0), (0.42, 'smilehalf', 1.0), (0.54, 'smile', 1.0)], step=True)
        fig.update(0.0)
        e = fig.world('eyes')
        cam0 = camera(s, e + Vector((0, 0, -0.035)), 1.38, 4.0, -0.2, 85)
        halos = Halos(s, fig, head, lin('velkarGreen', 'velkarFrost', 0.35))

        @s.on
        def update(t):
            fig.update(t)
            aur.update(t)
            # die Glaeser der Schutzbrille leuchten auf / the goggle lenses light up
            glow(fig, head, L.ease_io(L.seg(t, 0.1, 0.5)))
            halos.update(L.ease_io(L.seg(t, 0.15, 0.6)))
            ee = fig.world('eyes')
            p = L.ease_out(L.seg(t, 0, 1.0))
            s.look(cam0 + (ee - cam0).normalized() * (0.05 * p), ee + Vector((0, 0, -0.035)))
        update(float(os.environ.get('FV_T', '0.9')))
    else:
        fig.layer(P.breathe(1.0, phase=0.1))
        fig.layer(P.sway(0.5))
        fig.track([(0.0, PL.KESH_STUDY), (0.6, PL.KESH_STUDY), (1.6, PL.KESH_BRIDGE, L.ease_io), (3.5, PL.KESH_BRIDGE)])
        face_keys(fig, sp, blink(0.4) + [(1.9, 'smile', 0.0), (2.2, 'smile', 1.0)])
        cam0 = camera(s, (0, 0, 1.0), 7.4, 16.0, -0.78, 62, aim=(-0.12, 0, 0.06))
        aim = Vector((-0.12, 0, 1.06))
        halos = Halos(s, fig, head, lin('velkarGreen', 'velkarFrost', 0.35))

        @s.on
        def update(t):
            fig.update(t)
            aur.update(t)
            glow(fig, head, 0.25 + 0.75 * L.ease_io(L.seg(t, 2.0, 2.7)))
            halos.update(L.ease_io(L.seg(t, 2.1, 2.9)))
            # Fahrt seitlich / lateral track
            p = L.ease_io(L.seg(t, 0, 3.5))
            s.look(cam0 + Vector((-1.6 * p, 0.1 * p, 0.0)), aim)
        update(0.0)
    return s


# --- Alvenia: Morgen vor der Kathedrale, Lichtsaeule im Ruecken / morning in front of the cathedral, a pillar of light behind ---
def stage_alvenia(kind):
    sp = LEADERS['alvenia']
    s = L.Shot(3.5 if kind == 'motion' else 1.0)
    close = kind == 'close'
    sdir = light(s, lin('alveniaBlue', 'paper50', 0.5, 0.86), lin('paper50', 'alveniaGoldLight', 0.16, 0.96), lin('white', 'alveniaBeam', 0.3), 208.0, 34.0)
    L.sky(s, [(-1, lin('alveniaBlue', 'white', 0.4)), (-0.02, lin('alveniaBeam', 'white', 0.4)), (0.05, lin('alveniaBlue', 'alveniaBeam', 0.45)), (0.35, lin('alveniaBlue', 'white', 0.1)), (1, lin('alveniaRoyal', 'alveniaBlue', 0.3))])
    # Stufen aus weissem Stein mit Goldkante / steps of white stone with a gold edge
    stone = L.toon(s, lin('alveniaPlate', 'paper100', 0.25))
    gold = L.toon(s, lin('alveniaGold'))
    for i, (r, h) in enumerate(((3.2, 0.0), (4.6, -0.22), (6.2, -0.44))):
        L.prim(s, 'cyl', stone, loc=(0, 0.6, h - 0.11), size=(r * 2, r * 2, 0.22), segments=48, px=2.2)
        L.prim(s, 'cyl', gold, loc=(0, 0.6, h - 0.012), size=(r * 2 + 0.02, r * 2 + 0.02, 0.022), segments=48, ink=False)
    L.prim(s, 'cube', stone, loc=(0, 0.6, -0.9), size=(80, 80, 0.5), ink=False)
    # Lichtsaeule (schmaler heller Kern) und Strahlenkranz hinter dem Kopf / pillar of light (a narrow bright core) and a ray burst behind the head
    for r, al in ((0.42, 0.55), (0.8, 0.24)):
        beam(s, (0, 9.0, -4), (0, 9.0, 80), r, r * 1.15, lin('alveniaBeam', 'white', 0.35), al)
    rays = Rays(s, (0, 9.5, 2.3), lin('alveniaBeam', 'white', 0.4), n=26, r0=0.9, r1=70.0, width=0.055, alpha=0.2)
    fig = make(s, 'alvenia', rot=8 if not close else 0, pose=PL.VALEN_VIGIL)
    finish(s, sdir, lin('alveniaBeam', 'white', 0.4), lin('white', 'alveniaBeam', 0.4), lin('alveniaGoldLight', 'white', 0.4), rim_width=0.3, bounce_amount=0.22)
    detail = close and os.environ.get('FV_CLOSE', '') != 'face'
    if kind == 'hero':
        fig.update(0.5)
        camera(s, (0, 0, 1.0), 7.0, -6.0, -0.8, 62, aim=(0, 0, 0.08))
    elif detail:
        # Detail: die Hand schliesst sich um den Griff, ein Lichtstreif laeuft ueber die Klinge
        # detail: the hand closes on the grip, a streak of light runs along the blade
        fig.track([(0.0, PL.VALEN_PRAY), (0.2, PL.VALEN_PRAY), (0.55, PL.VALEN_VIGIL, L.ease_io), (1.0, PL.VALEN_VIGIL)])
        fig.layer(P.breathe(0.5, phase=0.2))
        fig.update(0.0)
        hilt = fig.bone_world('sword', (0, 0.03, 0))
        cam0 = camera(s, hilt, 1.25, -24.0, 0.1, 85, aim=(0, 0, -0.03))
        flash = L.mesh_obj(s, 'flash', [(0, 0, 0)] * 4, [(0, 1, 2, 3)], L.flat(lin('white'), name='blade_flash', alpha=0.85))
        flash.visible_shadow = False

        @s.on
        def update(t):
            fig.update(t)
            # Lichtstreif: schmales schraeges Band, das vom Griff zur Spitze wandert / streak: a narrow slanted band travelling from the guard to the tip
            k = L.seg(t, 0.5, 0.92)
            a = fig.bone_world('sword', (0, -0.1, 0))
            b = fig.bone_world('sword', (0, -1.9, 0))
            sx = fig.bone_world('sword', (1, 0, 0)) - fig.bone_world('sword', (0, 0, 0))
            sz = (fig.bone_world('sword', (0, 0, 1)) - fig.bone_world('sword', (0, 0, 0))).normalized()
            if (cam0 - a).dot(sz) < 0:
                sz = -sz
            ax = (b - a)
            c = a + ax * (0.02 + 0.55 * k) + sz * 0.012
            w = sx.normalized() * 0.034
            ln = ax.normalized() * (0.075 if 0.0 < k < 1.0 else 0.0)
            for i, v in enumerate((c - w - ln * 0.4, c + w + ln * 0.6, c + w + ln * 1.6, c - w + ln * 0.6)):
                flash.data.vertices[i].co = v
            flash.data.update()
            s.look(cam0, hilt + Vector((0, 0, -0.03)))
        update(float(os.environ.get('FV_T', '0.7')))
    elif close:
        fig.layer(P.breathe(0.6, phase=0.3))
        face_keys(fig, sp, [(0.0, 'narrowhalf', 0.0), (0.3, 'narrowhalf', 1.0), (0.385, 'narrow', 1.0)], step=True)
        fig.update(0.0)
        e = fig.world('eyes')
        # fast auf Augenhoehe und mit langer Brennweite: steil von unten zeigt der Helm seine Unterseite und das Kinn seine Kante
        # almost at eye level with a long lens: steeply from below the helmet shows its underside and the chin its edge
        cam0 = camera(s, e + Vector((0, 0, -0.02)), 2.5, -14.0, -0.1, 175)

        @s.on
        def update(t):
            fig.update(t)
            ee = fig.world('eyes')
            s.look(cam0 + (ee - cam0).normalized() * (0.04 * L.ease_out(L.seg(t, 0, 1.0))), ee)
        update(float(os.environ.get('FV_T', '0.9')))
    else:
        fig.layer(P.breathe(1.0, phase=0.1))
        fig.track([(0.0, PL.VALEN_PRAY), (0.8, PL.VALEN_PRAY), (2.0, PL.VALEN_VIGIL, L.ease_io), (3.5, PL.VALEN_VIGIL)])
        face_keys(fig, sp, [(0.0, 'blink', 1.0), (1.3, 'blink', 1.0), (1.42, 'blink', 0.0), (2.9, 'narrow', 0.0), (3.1, 'narrow', 1.0)])
        cam0 = camera(s, (0, 0, 1.0), 7.2, -6.0, -0.8, 62, aim=(0, 0, 0.08))
        aim = Vector((0, 0, 1.08))

        @s.on
        def update(t):
            fig.update(t)
            rays.update(t)
            p = L.ease_io(L.seg(t, 0, 3.5))
            s.look(cam0 + (aim - cam0).normalized() * (0.45 * p) + Vector((0, 0, 0.12 * p)), aim + Vector((0, 0, 0.05 * p)))
        update(0.0)
    return s


class CoinWalk:
    """
    Muenzspiel: die Muenze wandert ueber die Fingerruecken der Hand (vom Zeigefinger zum kleinen Finger und zurueck),
    kippt dabei von Finger zu Finger um ihre Kante. Die Muenze ist ein eigenes Modell (fig_meridon_coin).
    Coin play: the coin walks across the backs of the fingers (index to little finger and back), tipping over its edge
    from finger to finger. The coin is a model of its own (fig_meridon_coin).
    """

    def __init__(self, shot, fig, side='R', rate=1.6, surface=False):
        self.fig, self.side, self.rate = fig, side, rate
        self.coin = F.Figure(shot, ['fig_meridon_coin'], height=0.096 * fig.scale * L.TILE, ground=(), name='coin')
        self.r = 0.048 * fig.scale * L.TILE
        # surface (Stufe H3): die Muenze liegt auf der Haut der Finger (Strahl von oben auf die Hand), nicht auf einem
        # festen Abstand ueber den Knochen: sonst schwebte sie flach und tauchte gekippt in die Finger
        # surface (stage H3): the coin rests on the skin of the fingers (a ray from above onto the hand), not at a fixed
        # offset above the bones: otherwise it floated when flat and dipped into the fingers when tipped
        self.surface = surface

    def _skin(self, p, up):
        """Hautpunkt der Hand unter p entlang -up (Welt) oder None / skin point of the hand below p along -up (world) or None"""
        best = None
        o = p + up * (self.r * 3.0)
        for fill, _line in self.fig.obs.values():
            Mi = fill.matrix_world.inverted()
            lo = Mi @ o
            ld = (Mi.to_3x3() @ (-up)).normalized()
            hit, loc, _n, _i = fill.ray_cast(lo, ld, distance=self.r * 6.0 / max(1e-9, fill.matrix_world.to_scale()[0]))
            if hit:
                w = fill.matrix_world @ loc
                if best is None or (w - o).length < (best - o).length:
                    best = w
        return best

    def update(self, t):
        f, S = self.fig, self.side
        # Stuetzpunkte: Mitte der Grundglieder / supports: the middle of the proximal bones
        pts = [(f.bone_world(n + '1' + S) + f.bone_world(n + '2' + S)) * 0.5 for n in ('index', 'middle', 'ring', 'pinky')]
        along = (f.bone_world('middle2' + S) - f.bone_world('middle1' + S)).normalized()
        up = (f.bone_world('hand' + S, (-1.0 if S == 'R' else 1.0, 0, 0)) - f.bone_world('hand' + S)).normalized()
        u = (t * self.rate) % 6.0
        seg = int(u)
        k = L.ease_io(u - seg)
        i, j = (seg, seg + 1) if seg < 3 else (6 - seg, 5 - seg)
        a, b = pts[i], pts[j]
        # die Muenze kippt um die Fingerrichtung: bei k = 0 und 1 liegt sie flach / the coin tips about the finger direction: flat at k = 0 and 1
        ang = math.pi * k * (1 if seg < 3 else -1)
        if self.surface:
            bpy.context.view_layer.update()
            sa, sb = self._skin(a, up), self._skin(b, up)
            sa = sa if sa is not None else a + up * self.r * 0.3
            sb = sb if sb is not None else b + up * self.r * 0.3
            # tiefster Punkt der Scheibe liegt r |sin| + halbe Dicke |cos| unter der Mitte / the disc's lowest point lies r |sin| + half the thickness |cos| below the centre
            pos = sa.lerp(sb, k) + up * (self.r * abs(math.sin(ang)) + self.r * 0.07 * abs(math.cos(ang)) + self.r * 0.02)
        else:
            pos = a.lerp(b, k) + up * (self.r * (0.16 + 0.84 * math.sin(math.pi * k)) + 0.006)
        side = along.cross(up).normalized()
        n = (up * math.cos(ang) + side * math.sin(ang)).normalized()
        x = along
        z = x.cross(n).normalized()
        from mathutils import Matrix
        sc = self.coin.scale
        m = Matrix(((x.x * sc, z.x * sc, n.x * sc, pos.x), (x.y * sc, z.y * sc, n.y * sc, pos.y), (x.z * sc, z.z * sc, n.z * sc, pos.z), (0, 0, 0, 1)))
        self.coin.root.matrix_world = m
        self.coin.update(t)


# --- Meridon: Sonnenuntergang auf der Brueckennock / sunset on the bridge wing ---
def stage_meridon(kind):
    sp = LEADERS['meridon']
    s = L.Shot(3.5 if kind == 'motion' else 1.0)
    close = kind == 'close'
    sdir = light(s, lin('sky700', 'paper200', 0.6, 0.98), lin('paper100', 'meridonOrange', 0.3, 0.98), lin('paper50', 'yellow400', 0.2), 292.0, 14.0)
    L.sky(s, [(-1, lin('meridonTeal', 'sky800', 0.55)), (-0.02, lin('meridonTeal', 'sky700', 0.3)), (0.0, lin('yellow400', 'meridonOrange', 0.3)), (0.1, lin('meridonOrange', 'yellow400', 0.25)), (0.34, lin('meridonTeal', 'meridonOrange', 0.3)), (1, lin('meridonTeal', 'sky800', 0.5))])
    # Sonne mit Strahlenkranz tief am Horizont / the sun with a ray burst low on the horizon
    sun_at = Vector((-150, 330, 26))
    L.prim(s, 'uv', L.flat(lin('paper50', 'yellow400', 0.3)), loc=sun_at, size=58, ink=False, segments=40, smooth=True).visible_shadow = False
    rays = Rays(s, (sun_at.x, sun_at.y - 6, sun_at.z), lin('yellow400', 'paper50', 0.4), n=20, r0=34.0, r1=520.0, width=0.05, alpha=0.2, seed=6)
    # Meer mit Glanzstreifen unter der Sonne / the sea with glints below the sun
    L.prim(s, 'cube', L.flat(lin('meridonTeal', 'sky800', 0.42)), loc=(0, 300, -14.5), size=(3000, 1200, 1.0), ink=False).visible_shadow = False
    R = np.random.default_rng(4)
    glint = L.flat(lin('yellow400', 'paper50', 0.35), name='sea_glint', alpha=0.75)
    for i in range(46):
        d = R.uniform(40, 300)
        w = R.uniform(2.0, 9.0) * (0.4 + d / 300)
        x = sun_at.x * d / 330 + R.normal() * (6 + d * 0.05)
        L.mesh_obj(s, 'glint', [(x - w, d, -13.95), (x + w, d, -13.95), (x + w, d + 0.5 + d * 0.012, -13.95), (x - w, d + 0.5 + d * 0.012, -13.95)], [(0, 1, 2, 3)], glint).visible_shadow = False
    # Brueckennock: Stahldeck, Schanzkleid aus Segeltuch zwischen Stuetzen, Messinghandlauf / bridge wing: steel deck, a canvas dodger between stanchions, brass handrail
    steel = L.toon(s, lin('meridonTeal', 'ink700', 0.6))
    brass = L.toon(s, lin('brass400', 'meridonOrange', 0.2))
    L.prim(s, 'cube', steel, loc=(0, 1.2, -0.1), size=(30, 4.2, 0.2), px=2.2)
    ry, rz = 2.3, 1.08
    L.prim(s, 'cube', L.toon(s, lin('paper100', 'meridonOrange', 0.12)), loc=(0, ry, 0.36), size=(30, 0.04, 0.52), px=2.0)
    L.beam(s, steel, (-15, ry, 0.72), (15, ry, 0.72), radius=0.014, segments=8, px=1.6)
    L.beam(s, brass, (-15, ry, rz), (15, ry, rz), radius=0.028, segments=12, px=2.0)
    for i in range(-7, 8):
        L.beam(s, steel, (i * 2.1 + 1.0, ry, 0.0), (i * 2.1 + 1.0, ry, rz), radius=0.024, segments=8, px=1.8)
    fig = make(s, 'meridon', rot=12 if not close else 0, pose=PL.NEREZZA_DECK)
    finish(s, sdir, lin('meridonOrange', 'paper100', 0.4), lin('yellow400', 'paper50', 0.35), lin('meridonOrange', 'yellow400', 0.4), rim_width=0.36, bounce_amount=0.24)
    detail = close and os.environ.get('FV_CLOSE', '') != 'face'
    if kind == 'hero':
        fig.update(0.5)
        camera(s, (0, 0, 1.0), 6.9, 8.0, -0.76, 62, aim=(0, 0, 0.02))
    elif detail:
        # Detail: die Goldmuenze laeuft ueber die Finger der Rechten / detail: the gold coin runs across the fingers of the right hand
        fig.set_pose(PL.NEREZZA_COIN)
        fig.layer(P.breathe(0.5, phase=0.2))
        fig.update(0.0)
        coin = CoinWalk(s, fig, 'R', rate=3.0)
        hand = fig.bone_world('middle1R')
        cam0 = camera(s, hand, 0.8, -40.0, 0.36, 85, aim=(0.03, 0, -0.01))

        @s.on
        def update(t):
            fig.update(t)
            coin.update(t)
            s.look(cam0, fig.bone_world('middle1R') + Vector((0.03, 0, -0.01)))
        update(float(os.environ.get('FV_T', '0.5')))
    elif close:
        fig.layer(P.breathe(0.6, phase=0.3))
        face_keys(fig, sp, [(0.0, 'smirkhalf', 0.0), (0.4, 'smirkhalf', 1.0), (0.5, 'smirk', 1.0)], step=True)
        fig.update(0.0)
        e = fig.world('eyes')
        cam0 = camera(s, e + Vector((0, 0, -0.01)), 1.2, -22.0, -0.1, 85)

        @s.on
        def update(t):
            fig.update(t)
            ee = fig.world('eyes')
            s.look(cam0 + (ee - cam0).normalized() * (0.04 * L.ease_out(L.seg(t, 0, 1.0))), ee + Vector((0, 0, -0.01)))
        update(float(os.environ.get('FV_T', '0.9')))
    else:
        fig.layer(P.breathe(1.0, phase=0.1))
        fig.layer(P.sway(0.5))
        fig.track([(0.0, PL.NEREZZA_SPY), (0.7, PL.NEREZZA_SPY), (1.9, PL.NEREZZA_DECK, L.ease_io), (3.5, PL.NEREZZA_DECK)])
        face_keys(fig, sp, blink(1.5) + [(2.4, 'smirk', 0.0), (2.7, 'smirk', 1.0)])
        cam0 = camera(s, (0, 0, 1.0), 7.1, 14.0, -0.76, 62, aim=(0, 0, 0.02))
        aim = Vector((0, 0, 1.02))

        @s.on
        def update(t):
            fig.update(t)
            rays.update(t)
            p = L.ease_io(L.seg(t, 0, 3.5))
            s.look(cam0 + Vector((-1.5 * p, 0.1 * p, 0.0)), aim)
        update(0.0)
    return s


STAGES = {'dravon': stage_dravon, 'velkar': stage_velkar, 'alvenia': stage_alvenia, 'meridon': stage_meridon}
# ---------- Soldaten / soldiers ----------
# je Volk: (Teil, Pose, Koerperhoehe) der Ausruestungen / per people: (piece, pose, body height) of the kits
TROOPS = {
    'dravon': [('fig_dravon_rifle', PL.TROOP_EASE), ('fig_dravon_guard', PL.TROOP_ORDER), ('fig_dravon_officer', PL.TROOP_OFFICER)],
    'velkar': [('fig_velkar_trooper', PL.TROOP_EASE), ('fig_velkar_tech', PL.TROOP_TECH)],
    'alvenia': [('fig_alvenia_warden', PL.TROOP_ORDER), ('fig_alvenia_paladin', PL.TROOP_KNEEL), ('fig_alvenia_paladin', PL.TROOP_SWORD)],
    'meridon': [('fig_meridon_sailor', PL.TROOP_EASE), ('fig_meridon_marine', PL.TROOP_ORDER)],
}


def soldier(shot, piece, pose, loc=(0, 0, 0), rot=0.0, wind=None, t=0.0, height=1.8):
    """Soldat eines Volkes aufstellen (Tuch weicht den Beinen aus) / place a people's soldier (cloth gives way to the legs)"""
    fig = F.Figure(shot, [piece], loc=loc, rot=rot, height=height, wind=wind or F.Wind(direction=(-0.8, 0, -0.6), strength=0.22, wave=0.06), name=piece)
    fig.collide(piece, LEGS + BODY)
    fig.set_pose(pose)
    fig.update(t)
    return fig


def flag(shot, faction, loc=(0, 0, 0), rot=180.0, height=3.3, wind=None):
    """Banner eines Volkes / a people's banner"""
    return F.Figure(shot, ['fig_%s_banner' % faction], loc=loc, rot=rot, height=height, wind=wind or F.Wind((-1, 0, 0.15), 0.25, 0.14, speed=1.3), ground=(), crease_k=1.2, name='banner')


def soldiers_sheet(who):
    """Bogen: die Soldaten des Volkes, ihr Banner, daneben der Anfuehrer (Massstab) / sheet: the people's soldiers, their banner, the leader beside them (scale)"""
    s = L.Shot(1.0)
    s.toon.day()
    rot, _sdir = A.sun_rot(140.0, 42.0)
    s.sunlight(rot=tuple(rot))
    L.sky(s, [(-1, 'paper100'), (1, 'paper50')])
    L.ground(s, 'paper100', size=60, sub=2)
    kits = TROOPS[who]
    n = len(kits)
    x0 = -(n + 1.6) * 0.62
    for i, (piece, pose) in enumerate(kits):
        soldier(s, piece, pose, loc=(x0 + i * 1.25, 0, 0), rot=14 - 8 * i, t=0.3 + i)
    b = flag(s, who, loc=(x0 + n * 1.25 - 0.15, 0.5, 0))
    b.update(0.4)
    sp = LEADERS[who]
    make(s, who, loc=(x0 + n * 1.25 + 1.5, 0, 0), rot=-12, pose=sp['stand'], t=0.2)
    s.cam.data.lens = 60
    cx = x0 + (n * 1.25 + 1.5) / 2
    s.look((cx, -11.5, 1.5), (cx, 0, 1.28))
    return s


SOLDIERS = {k: (lambda k=k: soldiers_sheet(k)) for k in TROOPS}
