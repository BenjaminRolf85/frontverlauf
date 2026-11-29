"""
D07 (69-72 s): "NEXUS weckt seine Maschinen - und wartet." Eine dunkle Halle voller Maschinen: Rechnerschraenke mit
kalten Fugenlichtern, Kabelbuendel, ein Laufsteg, in Nischen stehen Androiden abgeschaltet in Reihen. Ganz vorn ein
Android mit gesenktem Kopf; sein Auge leuchtet cyan auf, er hebt den Kopf. Die Kamera faehrt heran, hinter ihm erwacht
der grosse Schirm: KERN-0 als Gesicht. Kamera: halbnah -> Detail, Zufahrt.
D07 (69-72 s): "NEXUS wakes its machines - and waits." A dark hall full of machines: computer cabinets with cold seam
lights, cable bundles, a catwalk, androids standing switched off in rows in alcoves. Right in front an android with its
head bowed; its eye lights up cyan, it raises its head. The camera pushes in, behind it the big screen wakes: KERN-0 as a
face. Camera: medium -> detail, push in.
"""
import math

import numpy as np
from mathutils import Vector

from ... import anime as A
from ... import atmo as AT
from ... import figure as F
from ... import leaders as LD
from ... import lib as L
from ... import poses as P
from ... import poses_starfall as PS
from ... import scenery as S
from ... import starfall_figs as SFF
from ... import starfall_fx as FX
from ... import world as W

DUR = 3.0
T_EYE, T_HEAD0, T_HEAD1, T_SCREEN = 0.35, 0.7, 1.7, 1.55
HERO = Vector((0.0, 0.0, 0.0))
SCREEN = Vector((0.0, 12.0, 5.0))


def hall(s, cam):
    """
    Halle: Boden aus Platten, Schrankreihen links und rechts (Fassade 'slit' mit cyanen Fugen), Saeulen, Laufsteg,
    Kabelbuendel von der Decke, Nischen fuer die Androiden, der grosse Schirm im Rahmen.
    Hall: a floor of plates, rows of cabinets left and right (facade 'slit' with cyan seams), pillars, a catwalk, cable
    bundles from the ceiling, alcoves for the androids, the big screen in its frame.
    """
    c = A.cmix
    mats = S.facade_mats(s, glass=c('ink900', 'nexusSteel', 0.2), win_cols=('nexusGlow', 'nexusIce', 'nexusGlow', 'nexusSteel', 'nexusGlow'), lit_gain=1.2)
    R = np.random.default_rng(3)
    mb = W.MeshB()
    steel, dark, edge = c('ink800', 'nexusSteel', 0.25), c('ink900', 'nexusSteel', 0.1), c('nexusSteel', 'ink700', 0.4)
    mb.dens = 0.55
    for side in (-1, 1):
        for k in range(9):
            y = 2.0 + k * 3.6
            x0 = side * 6.0
            # Schrank / cabinet
            mb.box(min(x0, x0 + side * 2.2), y - 1.4, 0.0, max(x0, x0 + side * 2.2), y + 1.4, 5.6, steel, S.MAT['slit'], bay=0.7, floor=0.9, top=dark)
            # Saeule zwischen den Schraenken / pillar between the cabinets
            mb.box(side * 5.6 - 0.35, y + 1.45, 0.0, side * 5.6 + 0.35, y + 2.15, 9.0, dark, 0)
    mb.dens = 0.5
    # Laufsteg oben links mit Gelaender / catwalk high on the left with a rail
    mb.box(-5.4, 0.0, 6.2, -3.2, 34.0, 6.4, dark, 0)
    mb.ink = 0.3
    for y in np.arange(0.0, 34.0, 1.6):
        mb.tube((-3.25, y, 6.4), (-3.25, y, 7.4), 0.03, edge, n=4)
    mb.tube((-3.25, 0.0, 7.4), (-3.25, 34.0, 7.4), 0.04, edge, n=4)
    # Kabelbuendel, durchhaengend / cable bundles, sagging
    for i in range(14):
        x = R.uniform(-5, 5)
        y0, y1 = R.uniform(0, 30), R.uniform(0, 30)
        pts = [Vector((x + (R.uniform(-1, 1)), y0 + (y1 - y0) * u, 9.5 - 1.8 * math.sin(math.pi * u))) for u in np.linspace(0, 1, 7)]
        for a, b in zip(pts[:-1], pts[1:]):
            mb.tube(a, b, R.uniform(0.04, 0.09), dark, n=5)
    mb.ink = 1.0
    # Rechenkerne: hohe Zylinder mit leuchtenden Ringen zwischen den Schraenken, Rohre an den Waenden
    # computing cores: tall cylinders with glowing rings between the cabinets, pipes along the walls
    cores = [(side * 8.6, 3.8 + k * 7.2) for side in (-1, 1) for k in range(5)] + [(-3.0, 7.5), (3.2, 8.4), (-2.4, 16.0), (2.6, 17.0)]
    for k, (cx, cy) in enumerate(cores):
        mb.revolve(cx, cy, [(1.1, 0.0), (1.1, 0.6), (0.9, 0.8), (0.9, 8.4), (1.1, 8.6), (1.1, 9.6)], steel, n=16, smooth=False)
        for z in np.arange(1.4, 8.2, 1.1):
            lit = (k + int(z)) % 3 != 0
            mb.revolve(cx, cy, [(0.93, z), (0.93, z + 0.12)], 'nexusGlow' if lit else c('nexusSteel', 'ink800', 0.3), n=16, emit=1.0 if lit else 0.0, smooth=False)
    mb.ink = 0.4
    for side in (-1, 1):
        for z in (7.6, 8.1, 8.6):
            mb.tube((side * 9.6, -6.0, z), (side * 9.6, 36.0, z), 0.16, dark, n=6)
    mb.ink = 1.0
    # Decke und Rueckwand mit Schirmrahmen / ceiling and back wall with the screen frame
    mb.box(-10.0, -6.0, 10.0, 10.0, 36.0, 10.4, dark, 0)
    mb.box(-10.0, SCREEN.y + 0.6, 0.0, 10.0, SCREEN.y + 1.0, 10.0, dark, S.MAT['plain'], bay=2.0, floor=2.0)
    mb.box(SCREEN.x - 2.8, SCREEN.y + 0.3, SCREEN.z - 1.8, SCREEN.x + 2.8, SCREEN.y + 0.6, SCREEN.z + 1.8, edge, 0)
    ob = mb.build(s, 'd07_hall', mats, ink=0.9, cam=cam)
    # Boden: Platten mit Fugen, Glanz der Lichter / floor: plates with joints, gleam of the lights
    area = (-12.0, -8.0, 12.0, 38.0)
    cv = S.Canvas(area, 2048, c('ink800', 'nexusSteel', 0.15))
    for x in np.arange(-12, 12, 1.2):
        cv.line((x, -8), (x, 38), 0.03, c('ink900', 'ink800', 0.3), 0.9)
    for y in np.arange(-8, 38, 1.2):
        cv.line((-12, y), (12, y), 0.03, c('ink900', 'ink800', 0.3), 0.9)
    cv.line((0.0, -8.0), (0.0, 38.0), 0.12, c('nexusSteel', 'nexusGlow', 0.4), 0.8)
    for side in (-1, 1):
        cv.line((side * 4.6, -8.0), (side * 4.6, 38.0), 0.6, c('nexusSteel', 'ink800', 0.5), 0.5, soft=0.3)
    S.ground(s, lambda x, y: 0.0, (24.0, 46.0), (4, 4), cv.image('d07_floor'), area, name='d07_floor', loc=(0.0, 15.0, 0.0))
    return ob


def build():
    s = L.Shot(DUR)
    c = A.cmix
    s.cam.data.lens = 40
    s.cam.data.clip_start, s.cam.data.clip_end = 0.05, 400.0
    sdir = LD.light(s, LD.lin('ink900', 'sky900', 0.4), LD.lin('sky900', 'nexusSteel', 0.4), LD.lin('nexusIce', 'nexusSteel', 0.35), 155.0, 34.0)
    s.toon.t1.default_value, s.toon.t2.default_value = 0.22, 0.62
    L.sky(s, [(-1, 'ink900'), (1, 'ink900')])
    hall(s, (0.0, -6.0, 1.6))
    # Schirm: dunkel, Startzeile, Gesicht (harte Wechsel) / screen: dark, boot line, face (hard changes)
    faces = {}
    for st in ('boot', 'on'):
        img = W.image('kern_%s' % st, FX.kern_face(state=st))
        m = W.sprite_mat('kern_%s' % st, tex=img, keep=1.0)
        me = bpy_plane(s, 'd07_screen_%s' % st, 5.2, 3.25, m)
        me.location = (SCREEN.x, SCREEN.y + 0.25, SCREEN.z)
        faces[st] = me
    # der Held vorn und die schlafenden Reihen (gebackene Kopien) / the hero in front and the sleeping rows (baked copies)
    hero = SFF.make(s, 'nexus', loc=tuple(HERO), rot=0.0, pose=PS.NEXUS_SLEEP, t=0.0)
    hero.layer(P.breathe(0.25, rate=0.2))
    hero.track([(0.0, PS.NEXUS_SLEEP), (T_HEAD0, PS.NEXUS_SLEEP), (T_HEAD1, PS.NEXUS_WAKE, L.ease_io), (3.0, PS.NEXUS_WAKE)])
    eye = hero.obs['fig_nexus_eye']
    proto = SFF.make(s, 'nexus', loc=(0.0, -50.0, 0.0), rot=0.0, pose=PS.NEXUS_SLEEP, t=0.0)
    frames = [proto.bake(ink_px=(s.px(9.0), s.px_out(9.0)))]
    proto.hide(True)
    rows = []
    for side in (-1, 1):
        for k in range(8):
            y = 2.0 + k * 3.6
            rows.append(F.Baked(s, frames, loc=(side * 4.3, y, 0.0), rot=-side * 90.0 + 180.0 * 0, scale=proto.scale, name='andro%d_%d' % (side, k)))
    # Lichtkegel von der Decke (additiv), Staub im Licht / light cones from the ceiling (additive), dust in the light
    AT.shafts(s, [((0.0, 1.0, 10.0), (0.0, 0.5, 0.0), 0.6, 3.2), ((-4.3, 9.2, 10.0), (-4.3, 9.2, 0.0), 0.4, 2.2), ((4.3, 16.4, 10.0), (4.3, 16.4, 0.0), 0.4, 2.2)],
              c('nexusSteel', 'nexusGlow', 0.3), alpha=0.12, name='d07_shafts')
    dust = AT.Particles(s, 'd07_dust', 120, ((-2.5, -1.5, 0.2), (2.5, 3.0, 6.0)), (0.05, 0.02, 0.04), (0.006, 0.014), c('nexusIce', 'nexusSteel', 0.4), mode='flake', seed=5, sway=0.2, alpha=0.6, shape='disc')
    LD.finish(s, sdir, LD.lin('ink900', 'nexusSteel', 0.15), LD.lin('nexusGlow', 'nexusIce', 0.3), LD.lin('nexusSteel', 'ink900', 0.4), haze_range=(6.0, 60.0, 0.75), rim_width=0.4, bounce_amount=0.2)
    W.haze(s, c('ink900', 'nexusSteel', 0.2), start=4.0, dist=30.0, amount=0.85, hfloor=1.0, hscale=20.0, ink=0.5)
    cam0 = Vector((0.75, -3.4, 1.25))

    def update(t):
        hero.update(t)
        L.hide(eye[0], t < T_EYE)
        L.hide(eye[1], t < T_EYE)
        on = 'on' if t >= T_SCREEN + 0.12 else 'boot' if t >= T_SCREEN else None
        for k, ob in faces.items():
            L.hide(ob, k != on)
        e = hero.world('eyes')
        p = L.ease_io(L.seg(t, 0.2, DUR))
        pos = cam0.lerp(e + Vector((0.25, -1.35, -0.05)), p)
        tgt = Vector((0.0, 0.0, 1.25)).lerp(e + Vector((0.0, 0.0, 0.02)), p)
        s.look(pos, tgt)
        dust.update(t)
        W.clock(t)
    s.on(update)
    return s


def bpy_plane(s, name, w, h, mat):
    """Senkrechte Flaeche (Schirm) zur Kamera hin (-y) / a vertical plane (screen) facing the camera (-y)"""
    import bpy
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32))
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    s.sc.collection.objects.link(ob)
    ob.visible_shadow = False
    return ob
