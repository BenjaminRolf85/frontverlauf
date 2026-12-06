"""
F03 (125-129 s), Teil a: "Und die Front wandert wieder." Der Kartentisch aus C02 im harten Mittagslicht. Die
Kreidegrenze ist gezogen, die fuenf Figuren stehen in ihren Reichen; in der Wueste suedlich davon ist die
Absturzstelle eingebrannt. Ein Finger faehrt ueber die Kreidegrenze und verschmiert sie; dann zieht sich eine neue
Linie selbst in Signalgelb, weiter im Sueden um die Absturzstelle herum: die Front. act6.py blendet von hier in die
Wueste (f03b), wo dieselbe Linie als leuchtende Front ueber die Duenen laeuft.
F03 (125-129 s), part a: "And the front is moving again." The map table of C02 in hard noon light. The chalk border
is drawn, the five pieces stand in their realms; in the desert south of it the crash site is burnt in. A finger runs
across the chalk border and smears it; then a new line draws itself in signal yellow, further south around the crash
site: the front. act6.py dissolves from here into the desert (f03b), where the same line runs across the dunes as a
glowing front.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

from ... import anime as A
from ... import atmo as AT
from ... import figure as F
from ... import lib as L
from ... import scenery as S
from ... import verdan as V
from ... import world as W
from . import a01
from . import c02

DUR = 3.2
MAP = c02.MAP
# Verschmieren: der Finger faehrt von SMEAR[0] nach SMEAR[1] (x auf der Karte) in dieser Zeit
# smearing: the finger travels from SMEAR[0] to SMEAR[1] (x on the map) during this time
SMEAR = (-0.86, -0.36)
SMEAR_T = (0.2, 1.15)
# die neue Linie zieht sich in dieser Zeit / the new line draws itself during this time
DRAW = (1.25, 3.05)
# Absturzstelle auf der Karte / the crash site on the map
SITE = (-0.5, -0.5)
c = A.cmix


def front_path():
    """Die neue Front (Welt, Meter): suedlich der Kreidegrenze, zackiger, sie umgreift die Absturzstelle / the new front: south of the chalk border, more jagged, it reaches around the crash site"""
    old = c02.chalk_path()
    xs = old[:, 0]
    u = (xs - xs[0]) / (xs[-1] - xs[0])
    bulge = 0.085 * np.exp(-((xs - SITE[0]) / 0.3) ** 2)
    ys = old[:, 1] - 0.045 - bulge + 0.018 * np.sin(u * 23.0 + 0.7) + 0.009 * np.sin(u * 57.0) + 0.012 * np.sign(np.sin(u * 31.0)) * (np.sin(u * 31.0) ** 2)
    return np.stack([xs, ys], 1)


def paint_line(path, res, color, lw=0.0085, seed=13, glow=0.0):
    """
    Kreidestrich entlang path wie c02.paint_chalk (Korn, gebrochener Rand, Staub) in einer Farbe, dazu der Weg je
    Bildpunkt; glow > 0: zusaetzlich ein weicher Schein als eigenes Bild.
    A chalk stroke along path as c02.paint_chalk (grain, broken edge, dust) in one colour, plus the path share per pixel;
    glow > 0: an extra soft halo as a picture of its own.
    """
    area = (MAP[0], -0.7, MAP[2], -0.02)
    w = res
    h = int(res * (area[3] - area[1]) / (area[2] - area[0]))
    sx = w / (area[2] - area[0])
    cover = np.zeros((h, w), np.float32)
    param = np.full((h, w), 2.0, np.float32)
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    s /= s[-1]
    rpx = lw * sx
    press = 0.85 + 0.22 * np.sin(s * 29.0) + 0.1 * np.sin(s * 83.0 + 1.0)
    for i in range(len(path)):
        cx, cy = (path[i, 0] - area[0]) * sx, (area[3] - path[i, 1]) * sx
        r = rpx * press[i]
        g = max(r * 1.6, rpx * 7.0 if glow else 0.0)
        x0, x1, y0, y1 = int(cx - g - 3), int(cx + g + 4), int(cy - g - 3), int(cy + g + 4)
        if x0 < 0 or y0 < 0 or x1 > w or y1 > h:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d = np.hypot(xx - cx, yy - cy) / r
        cover[y0:y1, x0:x1] = np.maximum(cover[y0:y1, x0:x1], np.clip(1.2 - d, 0, 1))
        sub = param[y0:y1, x0:x1]
        np.minimum(sub, np.where(d < (g / r), s[i], 2.0), out=sub)
    grain = A.fbm(h, w, 2.2, seed, 2) * 0.6 + A.fbm(h, w, 9.0, seed + 1, 2) * 0.4
    streak = A.fbm(h, w, 40.0, seed + 3, 2)
    a = np.clip((cover - 0.3 - (grain - 0.5) * 0.9 - (streak - 0.5) * 0.4) * 3.4, 0, 1)
    a = np.where(a > 0.5, np.clip(a * 1.35, 0, 1), a * 0.6)
    dust = (A.fbm(h, w, 1.3, seed + 4, 1) > 0.8) & (param < 1.5) & (cover < 0.2) & (cover > 0.0)
    a = np.maximum(a, dust * 0.5)
    col = np.empty((h, w, 4), np.float32)
    col[..., :3] = np.asarray(color, np.float32)[None, None, :] * (0.94 + 0.06 * grain[..., None])
    col[..., 3] = a
    pimg = np.zeros((h, w, 4), np.float32)
    pimg[..., 0] = np.clip(param, 0, 1.0)
    pimg[..., 3] = 1.0
    gl = None
    if glow:
        g = A._blur((cover > 0.05).astype(np.float32), rpx * 2.2, passes=3)
        gl = np.zeros((h, w, 4), np.float32)
        gl[..., :3] = np.asarray(c(color, 'flash100', 0.35), np.float32)
        gl[..., 3] = np.clip(g * 1.5, 0, 1) * glow
    return col, pimg, gl, area


def smeared(col, area):
    """
    Die verschmierte Fassung des Kreidestrichs: im Abschnitt SMEAR wird die Kreide breit und duenn verrieben (Streifen in
    Fahrtrichtung des Fingers), am Ende des Abschnitts ein Wulst aus zusammengeschobenem Staub.
    The smeared version of the chalk stroke: within SMEAR the chalk is rubbed wide and thin (streaks along the finger's
    travel), at the end of the zone a ridge of dust pushed together.
    """
    h, w = col.shape[:2]
    sx = w / (area[2] - area[0])
    a = col[..., 3]
    x = area[0] + (np.arange(w) + 0.5) / sx
    zone = np.clip((x - SMEAR[0]) / 0.012, 0, 1) * np.clip((SMEAR[1] - x) / 0.004, 0, 1)
    wide = A._blur(a, 0.011 * sx, passes=2)
    wide = A._blur(wide, 0.006 * sx, passes=1)
    # Streifen laengs: das Rauschen ist in x gestreckt / streaks along the travel: the noise is stretched in x
    st = A.fbm(h, max(8, w // 14), 3.0, 51, 2)
    st = np.repeat(st, 14, axis=1)[:, :w]
    if st.shape[1] < w:
        st = np.pad(st, ((0, 0), (0, w - st.shape[1])), mode='edge')
    rub = np.clip(wide * 3.2, 0, 1) * (0.25 + 0.5 * (st > 0.48)) * 0.75
    # Rest des Strichs bleibt blass stehen / a pale rest of the stroke remains
    rub = np.maximum(rub, a * 0.3)
    # Wulst am Ende / the ridge at the end
    ridge = np.exp(-((x - SMEAR[1] + 0.006) / 0.005) ** 2)[None, :] * np.clip(wide * 5.0, 0, 1) * (A.fbm(h, w, 2.0, 53, 1) > 0.35)
    rub = np.maximum(rub, ridge * 0.9)
    out = col.copy()
    out[..., 3] = a * (1 - zone[None, :]) + rub * zone[None, :]
    return out


def mix_mat(shot, name, img_a, img_b, lit=0.55):
    """Kreide mit zwei Fassungen: links von 'edge' (UV x) die zweite / chalk with two versions: left of 'edge' (uv x) the second one"""
    m = bpy.data.materials.new(name)
    nt, n, Lk = L._nodes(m)
    tc = n.new('ShaderNodeTexCoord')
    tex = []
    for im in (img_a, img_b):
        t = n.new('ShaderNodeTexImage')
        t.image = im
        t.interpolation = 'Linear'
        t.extension = 'CLIP'
        Lk.new(tc.outputs['UV'], t.inputs['Vector'])
        tex.append(t)
    sep = n.new('ShaderNodeSeparateXYZ')
    Lk.new(tc.outputs['UV'], sep.inputs[0])
    edge = n.new('ShaderNodeValue')
    edge.name = 'edge'
    f = W._m(n, Lk, 'LESS_THAN', sep.outputs[0], edge.outputs[0])
    col = W._mix(n, Lk, f, tex[0].outputs['Color'], tex[1].outputs['Color'])
    al = n.new('ShaderNodeMix')
    al.data_type = 'FLOAT'
    Lk.new(f, al.inputs[0])
    Lk.new(tex[0].outputs['Alpha'], al.inputs[2])
    Lk.new(tex[1].outputs['Alpha'], al.inputs[3])
    tg = n.new('ShaderNodeGroup')
    tg.node_tree = shot.toon.g
    Lk.new(col, tg.inputs['Base'])
    mx = W._mix(n, Lk, lit, tg.outputs[0], col)
    W._finish(m, mx, alpha=al.outputs[0])
    return m


def draw_mat(name, col_img, par_img, add=False):
    """Selbstleuchtender Strich, der sich zieht: Deckung = Bild-Alpha x (Weg < progress) / a self-lit stroke drawing itself"""
    m = bpy.data.materials.new(name)
    nt, n, Lk = L._nodes(m)
    tc = n.new('ShaderNodeTexCoord')
    t1 = n.new('ShaderNodeTexImage')
    t1.image = col_img
    t1.interpolation = 'Linear'
    t2 = n.new('ShaderNodeTexImage')
    t2.image = par_img
    t2.interpolation = 'Closest'
    for t in (t1, t2):
        Lk.new(tc.outputs['UV'], t.inputs['Vector'])
        t.extension = 'CLIP'
    sep = n.new('ShaderNodeSeparateColor')
    Lk.new(t2.outputs['Color'], sep.inputs[0])
    prog = n.new('ShaderNodeValue')
    prog.name = 'progress'
    lt = W._m(n, Lk, 'LESS_THAN', sep.outputs[0], prog.outputs[0])
    al = W._m(n, Lk, 'MULTIPLY', t1.outputs['Alpha'], lt)
    W._finish(m, t1.outputs['Color'], keep=1.0, alpha=al, add=add)
    return m


def quad(shot, name, area, z, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(area[0], area[1], z), (area[2], area[1], z), (area[2], area[3], z), (area[0], area[3], z)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='UVMap')
    for i, t in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = t
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    shot.sc.collection.objects.link(ob)
    ob.visible_shadow = False
    return ob


def paint_marks(res):
    """
    Was seit C02 auf die Karte kam: die Absturzstelle in der Wueste (eingebrannter Fleck mit violettem Kern und
    Strahlen, mit Tinte umrandet und beschriftet) und fuenf gestrichelte Marschlinien von den Hauptstaedten dorthin.
    What came onto the map since C02: the crash site in the desert (a burnt patch with a violet core and rays, ringed
    and labelled in ink) and five dashed march lines from the capitals to it.
    """
    cv = S.Canvas(MAP, res, (0, 0, 0))
    ink = c('ink700', 'timber', 0.3)
    # eigene Deckung fuehren: erst weiss malen (Maske), dann Farbe / keep an alpha of our own: paint white (mask), then colour
    layers = []

    def stroke(kind, args, color, alpha=1.0, **kw):
        tmp = S.Canvas(MAP, res, (0, 0, 0))
        getattr(tmp, kind)(*args, (1.0, 1.0, 1.0), 1.0, **kw)
        layers.append((tmp.img[..., 0].copy(), np.asarray(color, np.float32), alpha))
    sx_, sy_ = SITE
    R = np.random.default_rng(5)
    stroke('disc', ((sx_, sy_), 0.034), c('scorch900', 'timber', 0.35), 0.75, soft=0.006)
    for k in range(11):
        a_ = k * 2 * math.pi / 11 + R.uniform(-0.15, 0.15)
        r1 = R.uniform(0.045, 0.075)
        stroke('line', ((sx_ + 0.022 * math.cos(a_), sy_ + 0.022 * math.sin(a_)), (sx_ + r1 * math.cos(a_), sy_ + r1 * math.sin(a_)), 0.0035), c('scorch900', 'timber', 0.4), 0.6)
    stroke('disc', ((sx_, sy_), 0.017), c('zyrrViolet', 'xenoGlow', 0.25), 0.95)
    stroke('disc', ((sx_, sy_), 0.008), c('xenoGlow', 'alienMoon100', 0.4), 0.95)
    stroke('disc', ((sx_, sy_), 0.041), ink, 0.85, ring=0.0022)
    # Marschlinien: gestrichelt von jeder Hauptstadt / march lines: dashed from every capital
    tints = {'dravon': c('dravonGold', 'ink700', 0.35), 'velkar': c('velkarTealDeep', 'ink700', 0.2), 'korvat': c('korvatRed', 'ink700', 0.15), 'alvenia': c('alveniaBlue', 'ink700', 0.15),
             'meridon': c('meridonTeal', 'ink700', 0.3)}
    for pn, (cx, cy) in zip(c02.PIECES, c02.capitals()):
        dx, dy = sx_ - cx, sy_ - cy
        ln = math.hypot(dx, dy)
        ux, uy = dx / ln, dy / ln
        d = 0.045
        while d < ln - 0.07:
            e = min(d + 0.016, ln - 0.065)
            stroke('line', ((cx + ux * d, cy + uy * d), (cx + ux * e, cy + uy * e), 0.0036), tints[pn], 0.9)
            d += 0.027
        # Pfeilspitze / arrow head
        tip = (cx + ux * (ln - 0.05), cy + uy * (ln - 0.05))
        for sg in (-1, 1):
            bx_, by_ = tip[0] - ux * 0.018 - uy * sg * 0.009, tip[1] - uy * 0.018 + ux * sg * 0.009
            stroke('line', (tip, (bx_, by_), 0.0036), tints[pn], 0.9)
    out = np.zeros((cv.h, cv.w, 4), np.float32)
    for m, col_, a_ in layers:
        k = np.clip(m, 0, 1) * a_
        out[..., :3] = out[..., :3] * (1 - k[..., None]) + col_[None, None, :] * k[..., None]
        out[..., 3] = out[..., 3] + (1 - out[..., 3]) * k
    return out


def cached(name, fn):
    """Bilder mit Alpha im Malcache (npz) / pictures with alpha in the paint cache (npz)"""
    path = os.path.join(A.PAINT, name + '.npz')
    if os.path.exists(path):
        z = np.load(path)
        return [z[k].astype(np.float32) for k in sorted(z.files)]
    arrs = [np.asarray(a_, np.float32) for a_ in fn()]
    os.makedirs(A.PAINT, exist_ok=True)
    np.savez_compressed(path, **{'a%d' % i: (a_.astype(np.float16) if i != 1 else a_) for i, a_ in enumerate(arrs)})
    return arrs


def build():
    s = L.Shot(DUR)
    s.cam.data.lens = 40
    s.cam.data.clip_start, s.cam.data.clip_end = 0.03, 60.0
    # Licht: hartes Mittagslicht durchs Fenster, steiler als in C02 / light: hard noon light through the window, steeper than in C02
    rot, d = A.sun_rot(-128.0, 52.0)
    s.sunlight(rot=tuple(rot))
    s.sun.data.shadow_maximum_resolution = 0.002
    s.sc.eevee.shadow_resolution_scale = 1.0
    s.sun.data.shadow_filter_radius = 1.2
    s.toon.set_light(A.lin(c(c('desert500', 'timber', 0.5), 'flowerViolet', 0.3)), A.lin(c('desert300', 'timber', 0.3)), A.lin(c('paper50', 'desert300', 0.2)))
    s.toon.t1.default_value, s.toon.t2.default_value = 0.12, 0.4
    s.sc.world = bpy.data.worlds.new('dark')
    s.sc.world.use_nodes = True
    s.sc.world.node_tree.nodes['Background'].inputs[0].default_value = L.rgb('ink900')
    tex, area = a01.paint_table()
    S.ground(s, lambda x, y: 0.0, (3.4, 2.4), (1, 1), tex, area, name='f03_table', loc=(0.0, 0.0, 0.0), unit=True)
    mtex = A.painted('c02_map_v2', c02.paint_map, 4096)
    S.ground(s, lambda x, y: 0.0012, (MAP[2] - MAP[0], MAP[3] - MAP[1]), (1, 1), mtex, MAP, name='f03_map', loc=((MAP[0] + MAP[2]) / 2, (MAP[1] + MAP[3]) / 2))
    # Marken auf der Karte (Tinte: im Licht der Szene) / marks on the map (ink: in the scene's light)
    marks = cached('f03_marks_v2', lambda: [paint_marks(3072)])[0]
    mi = W.image('f03_marks', marks)
    quad(s, 'f03_marks', MAP, 0.0017, mix_mat(s, 'f03_marks', mi, mi, lit=0.2))
    # alte Kreide in zwei Fassungen / the old chalk in two versions
    col, par, carea = c02.chalk_cached(6144)
    sm = cached('f03_smear_v3', lambda: [smeared(col, carea)])[0]
    cm = mix_mat(s, 'f03_chalk', W.image('f03_chalk_a', col), W.image('f03_chalk_b', sm))
    quad(s, 'f03_chalk', carea, 0.0022, cm)
    edge = cm.node_tree.nodes['edge'].outputs[0]
    u_of = lambda x: (x - carea[0]) / (carea[2] - carea[0])
    # die neue Front in Signalgelb mit Schein / the new front in signal yellow with a halo
    fp = front_path()
    ycol, ypar, yglow, yarea = cached('f03_front_v3', lambda: paint_line(fp, 6144, A.hexc('hazard'), glow=0.55)[:3]) + [(MAP[0], -0.7, MAP[2], -0.02)]
    ypi = W.image('f03_front_par', ypar, srgb=False)
    gm = draw_mat('f03_front_glow', W.image('f03_front_glow', yglow), ypi, add=True)
    ym = draw_mat('f03_front', W.image('f03_front_col', ycol), ypi)
    quad(s, 'f03_front_glow', yarea, 0.0026, gm)
    quad(s, 'f03_front', yarea, 0.003, ym)
    progs = [m.node_tree.nodes['progress'].outputs[0] for m in (gm, ym)]

    # Fensterkreuz wie in C02 (unsichtbar, wirft die Lichtfelder) / the window cross as in C02 (invisible, throws the light patches)
    sun_dir = Vector(d).normalized()
    wb = W.MeshB()
    ctr = Vector((-0.55, -0.25, 0.0)) + sun_dir * (1.6 / max(0.2, sun_dir.z))
    wb.push(ctr.x, ctr.y, ctr.z, rot=math.degrees(math.atan2(sun_dir.y, sun_dir.x)) + 90)
    for (x0, x1) in ((-5.0, -1.5), (-0.035, 0.035), (1.5, 5.0)):
        wb.box(x0, -0.04, -5.0, x1, 0.04, 5.0, 'ink800')
    for (z0, z1) in ((-5.0, -1.3), (1.3, 5.0)):
        wb.box(-1.5, -0.04, z0, 1.5, 0.04, z1, 'ink800')
    for cx in (-0.76, 0.76):
        wb.box(cx - 0.014, -0.04, -1.3, cx + 0.014, 0.04, 1.3, 'ink800')
    wb.box(-1.5, -0.04, 0.2 - 0.014, 1.5, 0.04, 0.2 + 0.014, 'ink800')
    wb.pop()
    win = wb.build(s, 'f03_window', [W.flat_mat('f03_win', 'ink800', shadow=True)], weld=False)
    win.visible_camera = False

    # die fuenf Figuren auf ihren Hauptstaedten (Sockel und Banner wie C02) / the five pieces on their capitals (bases and banners as C02)
    bands = {'dravon': c('dravonGold', 'ink700', 0.2), 'velkar': 'velkarGreen', 'korvat': 'korvatRed', 'alvenia': 'alveniaBlue', 'meridon': 'meridonTeal'}
    flags = []
    for k, (pn, (cx, cy)) in enumerate(zip(c02.PIECES, c02.capitals())):
        b = W.MeshB()
        b.revolve(0, 0, [(0.001, 0.0), (0.024, 0.0), (0.024, 0.005), (0.019, 0.0065), (0.012, 0.009), (0.0075, 0.014), (0.0062, 0.024), (0.0105, 0.0265), (0.0105, 0.0285),
                         (0.0058, 0.03), (0.0068, 0.033), (0.0045, 0.0355), (0.001, 0.036)], c('brass400', 'timber', 0.3), n=24)
        b.revolve(0, 0, [(0.0243, 0.0008), (0.0243, 0.0042)], bands[pn], n=24, cap=False)
        base = b.build(s, 'f03_base_%s' % pn, [W.arch_mat(s, unit=True, name='f03_pieces')], ink=1.1, cam=(-0.6, -0.9, 0.9))
        pos = Vector((cx + 0.012, cy - 0.006, 0.0012))
        base.location = pos
        wm = V.WindMix((-1, 0, 0.0), 2.25, phase=k * 1.3, strength=0.04, wave=0.05)
        fig = F.Figure(s, ['fig_verdan_banner_%s' % pn], height=c02.PIECE_H, wind=wm, ground=(), crease_k=1.0, name='f03_pin_%s' % pn)
        fig.no_rim('fig_verdan_banner_%s' % pn)
        fig.root.location = pos + Vector((0, 0, 0.028))
        wm.orient(V.frame_from_axis((0, 0, 1)))
        flags.append(fig)

    motes = AT.Particles(s, 'f03_motes', 80, ((-1.3, -0.7, 0.05), (0.3, 0.3, 0.6)), (0.01, 0.004, 0.008), (0.001, 0.0025), c('paper50', 'sunDawn', 0.4), mode='ember', seed=6, sway=0.02)
    # Kreidestaub, den der Finger aufwirbelt / chalk dust kicked up by the finger
    puff = AT.Particles(s, 'f03_puff', 50, ((-0.03, -0.02, 0.003), (0.03, 0.02, 0.035)), (0.02, 0.004, 0.012), (0.0012, 0.003), c('chalk', 'white', 0.5), mode='ember', seed=4, sway=0.01)
    # Funken an der Spitze der neuen Linie / sparks at the tip of the new line
    spark = AT.Particles(s, 'f03_spark', 36, ((-0.02, -0.015, 0.003), (0.02, 0.015, 0.03)), (0.006, 0.002, 0.02), (0.0012, 0.0028), c('hazard', 'flash100', 0.5), mode='ember', seed=8, sway=0.01)

    # die Hand: Zeigefinger gestreckt, die anderen eingerollt / the hand: index finger extended, the others curled
    from ... import poses_people as PP
    hand = F.Figure(s, ['fig_civil_hand'], loc=(0, 0, 0), rot=-28, height=1.74, ground=(), crease_k=1.5, name='f03_hand')
    RUB = {**PP.WRITE, 'handR': [-26, 6, -84], 'fingersR': {'thumb1': [-20, 66, 18], 'thumb2': [30], 'thumb3': [40], 'index1': [16, 2], 'index2': [10], 'index3': [6],
                                                           'middle1': [70, 0], 'middle2': [96], 'middle3': [60], 'ring1': [78, -2], 'ring2': [100], 'ring3': [62], 'pinky1': [82, -6], 'pinky2': [100], 'pinky3': [62]}}
    hand.set_pose(RUB)
    hand.update(0.0)
    old = c02.chalk_path()
    seg = np.linalg.norm(np.diff(fp, axis=0), axis=1)
    fs = np.concatenate([[0], np.cumsum(seg)])
    fs /= fs[-1]

    def finger(t):
        """Ort der Fingerspitze und ob sie aufliegt / the fingertip's place and whether it touches"""
        t0, t1 = SMEAR_T
        if t < t0:
            a = L.ease_out(L.clamp((t - (t0 - 0.3)) / 0.3))
            x = SMEAR[0]
            lift = Vector((-0.1, 0.16, 0.2)) * (1 - a)
        elif t < t1:
            a = L.seg(t, t0, t1)
            x = SMEAR[0] + (SMEAR[1] - SMEAR[0]) * (0.25 * a + 0.75 * L.ease_io(a))
            lift = Vector((0, 0, 0))
        else:
            a = L.ease_in(L.clamp((t - t1) / 0.4))
            x = SMEAR[1] + 0.03 * a
            lift = Vector((0.16, 0.3, 0.26)) * a
        y = float(np.interp(x, old[:, 0], old[:, 1]))
        return Vector((x, y, 0.004)) + lift, x, t0 <= t < t1

    def update(t):
        tip, fx, down = finger(t)
        edge.default_value = u_of(fx + 0.004) if t >= SMEAR_T[0] else u_of(SMEAR[0] - 0.02)
        q = L.seg(t, *DRAW)
        q = 0.3 * q + 0.7 * L.ease_io(q)
        for p_ in progs:
            p_.default_value = -0.01 + q * 1.02
        hidden = t < SMEAR_T[0] - 0.3 or t > SMEAR_T[1] + 0.4
        L.hide(hand.root, hidden)
        if not hidden:
            hand.update(t)
            off = hand.world('tipR') - hand.root.location
            hand.root.location = tip - off
            hand.update(t)
        puff.ob.location = (fx, tip.y, 0.0)
        L.hide(puff.ob, not down)
        puff.update(t)
        sx_ = float(np.interp(q, fs, fp[:, 0]))
        spark.ob.location = (sx_, float(np.interp(sx_, fp[:, 0], fp[:, 1])), 0.0)
        L.hide(spark.ob, not (DRAW[0] < t < DRAW[1] + 0.1))
        spark.update(t)
        motes.update(t)
        for fig in flags:
            fig.update(t)
        # Kamera: von Sueden schraeg auf die Linie, folgt erst dem Finger, dann der Spitze der Front, und faehrt dabei
        # etwas zurueck (die ganze Front kommt ins Bild) / camera: from the south at a slant onto the line, follows the
        # finger first, then the front's tip, pulling back a little (the whole front comes into view)
        k = L.ease_io(L.seg(t, 1.0, DUR))
        cx = -0.66 + 0.1 * L.ease_io(L.seg(t, 0.0, 1.2)) + 0.03 * k
        aim = Vector((cx, -0.36 - 0.03 * k, 0.0))
        s.look(aim + Vector((0.04, -0.62 - 0.1 * k, 0.86 + 0.2 * k)), aim)
        W.clock(t)
    s.on(update)
    update(0.0)
    return s
