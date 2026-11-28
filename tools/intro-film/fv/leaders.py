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

# Rumpf als zwei Kapseln von der Huefte zur Schulter (das Tuch bleibt vor dem Koerper) / the trunk as two capsules from hip to shoulder (cloth stays off the body)
BODY = [('legL', 'armL', 0.2, 0.2), ('legR', 'armR', 0.2, 0.2)]

LEADERS = {
    'korvat': {
        'pieces': ['fig_korvat_body', 'fig_korvat_head', 'fig_korvat_cape'], 'head': 'fig_korvat_head', 'cloth': ['fig_korvat_cape'],
        'faces': {'neutral': 'fig-korvat-head', 'narrow': 'fig-korvat-head-narrow', 'narrowhalf': 'fig-korvat-head-narrowhalf', 'blink': 'fig-korvat-head-blink'},
        'height': 1.86, 'wind': dict(direction=(-0.7, 0, -0.7), strength=0.35, wave=0.07), 'stand': P.STAND, 'hero': P.KORVAT_POINT, 'hero_rot': 12,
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


STAGES = {'dravon': stage_dravon, 'velkar': stage_velkar}
SOLDIERS = {}
