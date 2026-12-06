"""
A03 (10-13 s): "Besitz bedeutete Macht." Reichtum oben, Arbeit unten, auf einen Blick: im Hof neben der Freitreppe
der Bank traegt eine Terrasse vor den hohen erleuchteten Fenstern die Abendgesellschaft (Glaeser, Zylinder, Kleider
im letzten Sonnenlicht, Laternen); darunter, im kuehlen Schatten des Sockels, schleppen Hafenarbeiter Kisten zum
Lieferanteneingang, einer schiebt einen Karren, ein Junge sieht hinauf. Kamera: Halbtotale von unten ueber die Schulter
eines Traegers, langsamer Schwenk nach oben, der am Ende beide Welten in einem Bild haelt.
A03 (10-13 s): "Property meant power." Wealth above, work below, at a glance: in the yard beside the bank's grand
stairs a terrace before the tall lit windows carries the evening party (glasses, top hats, gowns in the last sunlight,
lanterns); below, in the cool shade of the podium, dock workers haul crates to the service door, one pushes a cart, a
boy looks up. Camera: medium wide from below over a porter's shoulder, a slow tilt up that ends holding both worlds in
one frame.

Alle Menschen sind Figuren aus dem Figuren-Baukasten (fv/people.py). Der Schatten im Hof kommt von einer unsichtbaren
Blende (wie am Filmset): ihre Oberkante laeuft parallel zur Wand, darum liegt die Schattengrenze waagerecht unter der
Terrasse.
All people are figures from the character kit (fv/people.py). The shade in the yard comes from an invisible flag (as on
a film set): its top edge runs parallel to the wall, so the shadow edge lies level below the terrace.
"""
import math

import numpy as np

from ... import anime as A
from ... import arch as AR
from ... import figure as F
from ... import lib as L
from ... import meridon as M
from ... import people as PE
from ... import poses_people as PP
from ... import scenery as S
from ... import verdan_props as VP
from ... import verdan_wall as VW
from ... import world as W
from . import a02 as A02

DUR = 3.0
CAM = (92.2, 70.4)
PITCH = (3.0, 6.9)
AZ = -3.5
# Terrasse: x0, x1, Vorderkante y, Wand y / terrace: x0, x1, front edge y, wall y
TER = (82.0, 100.6, 90.3, 95.4)
YARD_Z = 8.0


def build():
    s = L.Shot(DUR)
    c = A.cmix
    R = np.random.default_rng(31)
    s.cam.data.lens = 40
    s.cam.data.clip_start, s.cam.data.clip_end = 0.4, 16000.0
    # Lichtbaender wie A02, aber die Sonne steht fuer diese Einstellung hinter der Kamera links (die Wand der Bank
    # und die Terrasse liegen im letzten Licht, der Mittelbau wirft seinen Schatten nicht ueber die Terrasse)
    # light bands as A02, but for this shot the sun stands behind the camera to the left (the bank's wall and the
    # terrace lie in the last light, the central block does not throw its shadow across the terrace)
    rot, d = A.sun_rot(-150.0, 20.0)
    s.sunlight(rot=tuple(rot))
    s.toon.set_light(A.lin(c(c('sky700', 'skyMid', 0.4), 'sunDusk', 0.26)), A.lin(c('sunDusk', 'paper50', 0.3) * 0.9), tuple(x * 1.15 for x in A.lin(c('paper50', 'yellow400', 0.3))[:3]) + (1,))
    s.sun.data.shadow_maximum_resolution = 0.025
    cam = (CAM[0], CAM[1], YARD_Z + 1.3)
    s.look(cam, (CAM[0] - 1.0, 95, 12))
    # Stufe C1: Voluten statt gestufter Kloetze unter dem Balkon des Eckpavillons (oben links im Bild)
    # stage C1: volutes instead of stepped blocks below the corner pavilion's balcony (upper left in the picture)
    AR.CONSOLE = 'scroll'
    city = M.Meridon(s, cam, lit=0.55, glass=c('sunDusk', 'sky700', 0.45), far=False, ships=False, people=False, rows=[0, 1, 2, 3, 4], mirror=False, ink=1.6, avenue=False)
    b = city.bank
    pal = city.pal
    tz = M.BANK[2] + b['base']
    x0, x1, y0, y1 = TER
    stone, stone2, trim = c('paper50', 'paper100', 0.6), c('paper100', 'paper200', 0.6), pal.trim
    A02.dusk_sky(s, (cam[0], cam[1], 0.0), name='sky_a03')

    # ----- Terrasse auf Konsolen, Balustrade, Laternen / terrace on consoles, balustrade, lanterns -----
    mb = W.MeshB()
    mb.box(x0, y0, tz - 0.6, x1, y1, tz, trim, bottom=True, g0=0.5, g1=0.5)
    mb.box(x0 + 0.25, y0 + 0.25, tz - 0.95, x1 - 0.25, y1, tz - 0.6, stone2, bottom=True, g0=0.45, g1=0.5)
    cons = np.linspace(x0 + 1.0, x1 - 1.0, 5)
    for cx in cons:
        # Stufe C1: Pfeiler als Pilaster (Basis, Kanneluren, Kapitell), darauf eine Volutenkonsole statt gestufter Kloetze
        # stage C1: the piers as pilasters (base, flutes, capital) carrying a scroll console instead of stepped blocks
        mb.box(cx - 0.7, y1 - 0.9, YARD_Z, cx + 0.7, y1, tz - 3.3, stone, g0=0.0, g1=0.35)
        VP.pilaster(mb, cx, y1 - 0.9, YARD_Z, tz - 3.3, 1.2, stone, stone2)
        VP.console(mb, cx, 1.1, y1 - 1.26, y0 + 0.7, tz - 0.95, tz - 3.35, stone2)
    # Zahnschnittgesims unter der Vorderkante der Terrasse / dentil cornice below the terrace's front edge
    VP.cornice(mb, x0 + 0.25, x1 - 0.25, y0 + 0.62, tz - 1.62, stone2, depth=0.36)
    # Gelaender aus Schmiedeeisen zwischen Steinpfeilern: duenne Staebe, durch die man die Gesellschaft von unten sieht
    # (eine steinerne Balustrade verdeckt sie aus der Untersicht bis zum Scheitel)
    # a wrought-iron rail between stone pedestals: thin bars through which the party shows from below (a stone
    # balustrade hides them up to the crown from the low angle)
    iron = c('ink800', 'sky900', 0.3)
    nb = int((x1 - x0) / 0.16)
    npd = 4
    for i in range(npd + 1):
        bx = x0 + 0.3 + i * (x1 - x0 - 0.6) / npd
        mb.box(bx - 0.3, y0 + 0.02, tz, bx + 0.3, y0 + 0.62, tz + 1.22, trim, g0=0.5, g1=0.55)
        mb.box(bx - 0.36, y0 - 0.04, tz + 1.22, bx + 0.36, y0 + 0.68, tz + 1.34, stone2, bottom=True)
    mb.ink = 0.25
    for i in range(nb + 1):
        bx = x0 + 0.1 + i * (x1 - x0 - 0.2) / nb
        if min(abs(bx - (x0 + 0.3 + k * (x1 - x0 - 0.6) / npd)) for k in range(npd + 1)) < 0.34:
            continue
        mb.tube((bx, y0 + 0.3, tz + 0.1), (bx, y0 + 0.3, tz + 1.04), 0.013, iron, n=3)
        if i % 4 == 0:
            # Zierring in jedem vierten Feld / an ornamental ring in every fourth field
            ring = [(bx + 0.32 + 0.2 * math.cos(t), y0 + 0.3, tz + 0.6 + 0.2 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 11)]
            for q0, q1 in zip(ring[:-1], ring[1:]):
                mb.tube(q0, q1, 0.012, iron, n=3)
    for zz in (0.1, 1.04):
        mb.tube((x0 + 0.3, y0 + 0.3, tz + zz), (x1 - 0.3, y0 + 0.3, tz + zz), 0.028 if zz > 0.5 else 0.02, iron, n=4)
    for bx in (x0 + 0.3, x1 - 0.3):
        mb.tube((bx, y0 + 0.3, tz + 1.04), (bx, y1, tz + 1.04), 0.028, iron, n=4)
        for yy in np.arange(y0 + 0.6, y1 - 0.1, 0.16):
            mb.tube((bx, float(yy), tz + 0.02), (bx, float(yy), tz + 1.04), 0.013, iron, n=3)
    mb.ink = 1.0
    # Lorbeerkuebel an der Wand, Tisch mit weissem Tuch / laurel tubs at the wall, a table with a white cloth
    for bx in (x0 + 1.4, x1 - 1.4, (x0 + x1) / 2 + 3.2):
        mb.revolve(bx, y1 - 0.9, [(0.42, tz), (0.5, tz + 0.7), (0.44, tz + 0.72)], c('rust', 'paper300', 0.4), n=8)
        mb.tube((bx, y1 - 0.9, tz + 0.7), (bx, y1 - 0.9, tz + 1.5), 0.06, pal.dark, n=4)
        VP.bush(mb, R, bx, y1 - 0.9, tz + 1.35, 0.62, [c('treeDark', 'ink700', 0.3), c('treeDark', 'forest500', 0.35), c('forest500', 'treeDark', 0.3), c('forest500', 'grass500', 0.3)], n=6)
    tx, ty = (x0 + x1) / 2 - 2.6, y1 - 1.3
    mb.box(tx - 1.3, ty - 0.55, tz + 0.2, tx + 1.3, ty + 0.55, tz + 0.82, c('paper50', 'sunDusk', 0.12), bottom=True)
    for k, bxx in enumerate((-0.8, -0.3, 0.35, 0.85)):
        mb.revolve(tx + bxx, ty, [(0.07, tz + 0.82), (0.08, tz + 1.05), (0.03, tz + 1.16), (0.03, tz + 1.3)], c('meridonTeal', 'ink700', 0.5) if k % 2 else c('gold', 'timber', 0.3), n=6)
    ob_t = mb.build(s, 'terrace', city.mats, ink=1.6, cam=cam)
    # Laternen auf den Pfeilern: warm, mit Lichthof / lanterns on the pedestals: warm, with halos
    lights = W.MeshB()
    for i in range(npd + 1):
        bx = x0 + 0.3 + i * (x1 - x0 - 0.6) / npd
        lights.tube((bx, y0 + 0.3, tz + 1.3), (bx, y0 + 0.3, tz + 2.5), 0.05, pal.dark, n=4)
        lights.revolve(bx, y0 + 0.3, [(0.0, tz + 2.45), (0.2, tz + 2.6), (0.2, tz + 2.95), (0.0, tz + 3.12)], pal.lamp, n=8, emit=1.0)
        lights.card((bx, y0 + 0.3, tz + 2.8), 4.4, 4.4, cam, pal.lamp, mat=1, alpha=0.5, hsh=0.5)
    # Lieferanteneingang: drei Boegen im Sockel, einer steht offen und leuchtet / the service entrance: three arches in the podium, one stands open and lit
    wy = y1 - 0.92
    for k, ax in enumerate((cons[0] + (cons[1] - cons[0]) / 2, cons[1] + (cons[2] - cons[1]) / 2, cons[3] + (cons[4] - cons[3]) / 2)):
        arc = [(ax - 1.25, wy, YARD_Z), (ax + 1.25, wy, YARD_Z)] + [(ax + 1.25 * math.cos(t), wy, YARD_Z + 2.0 + 1.25 * math.sin(t)) for t in np.linspace(0, math.pi, 11)]
        lit = k == 0
        lights.face(arc, c('window300', 'sunDusk', 0.3) if lit else c('ink800', 'sky900', 0.4), emit=1.0 if lit else 0.0)
        fr = [(ax + 1.42 * math.cos(t), wy - 0.04, YARD_Z + 2.0 + 1.42 * math.sin(t)) for t in np.linspace(0, math.pi, 11)]
        for q0, q1 in zip(fr[:-1], fr[1:]):
            lights.tube(q0, q1, 0.09, stone2, n=4)
        if lit:
            lights.card((ax, wy - 0.4, YARD_Z + 1.6), 7.0, 5.0, cam, c('window300', 'sunDusk', 0.3), mat=1, alpha=0.4, hsh=0.5)
            S.flat_disc(lights, (ax, wy - 1.6, YARD_Z + 0.06), 3.4, c('window300', 'sunDusk', 0.3), 2, alpha=0.4, hsh=0.5)
        else:
            for dx in (-0.6, 0.0, 0.6):
                lights.tube((ax + dx, wy - 0.03, YARD_Z), (ax + dx, wy - 0.03, YARD_Z + 2.0 + math.sqrt(max(0.0, 1.25 ** 2 - dx * dx))), 0.03, c('timber', 'ink700', 0.5), n=3)
    # Wandlaternen zwischen den Boegen (Stufe C1) / wall lanterns between the arches (stage C1)
    for lx in (cons[1] - 0.95, cons[2] + 0.95, cons[3] - 0.95, cons[4] + 0.95):
        VP.wall_lamp(lights, cam, float(lx), 94.97, YARD_Z + 3.1, pal.lamp, pal.dark, halo_mat=1, size=1.1)
    lights.build(s, 'a03_lights', [city.mats[0], city.halo, city.pool], weld=False, shadow=False)
    # Lichthof hinter der Gesellschaft: Ursprung weit hinten, damit er vor den Figuren gezeichnet wird
    # halo behind the party: origin far back so it is drawn before the figures
    glow = W.MeshB()
    glow.card(((x0 + x1) / 2, y1 + 1.0 - 400.0, tz + 3.2), 30, 12, (cam[0], cam[1] - 400.0, cam[2]), c('window300', 'sunDusk', 0.3), mat=0, alpha=0.32)
    glow.build(s, 'terrace_glow', [city.halo], weld=False, shadow=False).location = (0.0, 400.0, 0.0)

    # ----- Hof: Pflaster aus grossen Platten, Radspuren, Rinne, Stroh / the yard: paving of large slabs, wheel tracks, a gutter, straw -----
    area = (74.0, 64.0, 112.0, 95.6)
    cv = S.Canvas(area, 3072, c('paper200', 'rock400', 0.45))
    joint, worn, damp = c('rock600', 'ink700', 0.3), c('paper100', 'paper200', 0.5), c('rock600', 'sky800', 0.35)
    cv.wash(c('paper300', 'rock400', 0.5), 0.5, 3.0, 4, thr=0.5)
    cv.wash(worn, 0.5, 5.0, 9, thr=0.6)
    for j, yy in enumerate(np.arange(64.0, 95.6, 1.1)):
        cv.rect(74.0, float(yy), 112.0, float(yy) + 0.05, joint, 0.75)
        for xx in np.arange(74.0 + (0.9 if j % 2 else 0.0), 112.0, 1.8):
            cv.rect(float(xx), float(yy), float(xx) + 0.05, float(yy) + 1.1, joint, 0.75)
    # Rinne entlang des Sockels, feuchte Flecken, Radspuren zum Lieferanteneingang / a gutter along the podium, damp patches, wheel tracks to the service door
    cv.rect(78.0, 89.6, 110.0, 89.95, damp, 0.8)
    cv.wash(damp, 0.6, 2.2, 13, thr=0.62, area=(78.0, 84.0, 110.0, 95.0))
    for off_ in (-0.92, 0.92):
        cv.poly([(80.0, 86.4 + off_), (92.0, 87.2 + off_), (104.0, 87.2 + off_), (111.0, 85.6 + off_)], 0.16, damp, 0.6, soft=0.08)
    Rs = np.random.default_rng(5)
    for _ in range(160):
        x_, y_ = float(Rs.uniform(80, 104)), float(Rs.uniform(72, 93))
        a_ = float(Rs.uniform(0, 3.14))
        cv.line((x_, y_), (x_ + 0.34 * math.cos(a_), y_ + 0.34 * math.sin(a_)), 0.035, c('yellow400', 'paper200', 0.5), 0.8)
    # Pfuetze vor dem Karren: sie faengt die warmen Fenster der Terrasse (die Kamera schwenkt nur, darum darf die
    # Spiegelung gemalt sein) / a puddle before the cart: it catches the terrace's warm windows (the camera only tilts,
    # so the reflection may be painted)
    Rp = np.random.default_rng(23)
    for (px_, py_, pr_, sq_) in ((93.4, 81.6, 1.5, 0.42), (95.2, 82.3, 0.8, 0.4), (91.6, 80.9, 0.6, 0.45)):
        cv.disc((px_, py_), pr_, c('ink700', 'sky800', 0.45), 0.9, soft=0.06, squash=sq_)
    for k_ in range(14):
        wx_ = float(Rp.uniform(91.4, 95.8))
        if abs(wx_ - 93.4) > 1.35 and abs(wx_ - 95.2) > 0.7:
            continue
        cv.rect(wx_, 81.0, wx_ + float(Rp.uniform(0.07, 0.16)), 82.0 + float(Rp.uniform(-0.2, 0.3)), c('window300', 'sunDusk', 0.25), 0.85)
    cv.disc((93.4, 81.6), 1.5, c('paper50', 'sunDusk', 0.3), 0.18, soft=0.5, squash=0.12)
    # Stroh und Spaene auch vorn, wo die Kamera beginnt / straw and shavings in front as well, where the camera starts
    for _ in range(90):
        x_, y_ = float(Rp.uniform(86, 99)), float(Rp.uniform(76, 84))
        a_ = float(Rp.uniform(0, 3.14))
        cv.line((x_, y_), (x_ + 0.28 * math.cos(a_), y_ + 0.28 * math.sin(a_)), 0.03, c('yellow400', 'paper200', 0.5), 0.75)
    S.ground(s, lambda x, y: YARD_Z + 0.015, (38.0, 31.6), (2, 2), cv.image('a03_yard'), area, name='a03_yard', loc=(93.0, 79.8, 0))

    # ----- Hof: Kisten, Faesser, Karren / the yard: crates, barrels, a cart -----
    yard = W.MeshB()
    crate_stack(yard, R, 97.6, 91.6, YARD_Z, 8, spread=1.5, size=(0.7, 1.1))
    crate_stack(yard, R, 85.2, 92.4, YARD_Z, 5, spread=1.0, size=(0.6, 1.0))
    for (bx, by) in ((100.6, 90.2), (101.5, 90.9), (100.9, 91.8)):
        yard.revolve(bx, by, [(0.34, YARD_Z), (0.42, YARD_Z + 0.5), (0.34, YARD_Z + 1.0), (0.0, YARD_Z + 1.0)], c('timber', 'ink700', 0.3), n=10)
        yard.ink = 0.0
        for zz in (0.22, 0.78):
            yard.revolve(bx, by, [(0.4, YARD_Z + zz), (0.4, YARD_Z + zz + 0.06)], c('ink700', 'smoke700', 0.4), n=10, cap=False)
        yard.ink = 1.0
    # vorn rahmen Ladung und Saecke das Bild (links und rechts angeschnitten, im Schatten) / in front, cargo and sacks
    # frame the picture (cut by the frame left and right, in the shade)
    Rf = np.random.default_rng(77)
    crate_stack(yard, Rf, 96.4, 79.6, YARD_Z, 4, spread=0.7, size=(0.7, 1.0))
    lite = [c('timber', 'paper300', k) for k in (0.35, 0.5, 0.6)]
    stencil = c('ink700', 'timber', 0.4)
    for (kx, ky, kz, ks, kr, kc) in ((88.3, 79.6, 0.0, 0.8, 8, 0), (89.25, 79.9, 0.0, 0.8, -6, 1), (88.7, 79.7, 0.81, 0.62, 14, 2)):
        yard.push(kx, ky, YARD_Z + kz, rot=kr)
        VP.crate(yard, Rf, ks * 1.3, ks, ks, lite[kc], stencil=stencil)
        yard.pop()
    for (bx, by) in ((97.6, 81.2),):
        yard.revolve(bx, by, [(0.34, YARD_Z), (0.42, YARD_Z + 0.5), (0.34, YARD_Z + 1.0), (0.0, YARD_Z + 1.0)], c('timber', 'ink700', 0.3), n=10)
        yard.ink = 0.0
        for zz in (0.22, 0.78):
            yard.revolve(bx, by, [(0.4, YARD_Z + zz), (0.4, YARD_Z + zz + 0.06)], c('ink700', 'smoke700', 0.4), n=10, cap=False)
        yard.ink = 1.0
    yard.build(s, 'yard', city.mats, ink=1.6, cam=cam)
    dress_wall(s, R, cam, cons, tz, city)
    # Stufe C2: Fugengrund, Kassetten, Laden, Rohre, Lichtflecken / stage C2: joint ground, coffers, shop, pipes, light patches
    VW.dress_lower(s, R, cam, cons, tz, city, TER, YARD_Z)
    cart = W.MeshB()
    wood = c('timber', 'ink700', 0.35)
    CART0 = (88.0 + 3.72, 87.2)
    cart.push(CART0[0], CART0[1], YARD_Z)
    cart.box(-1.5, -0.8, 0.72, 1.5, 0.8, 0.86, wood, bottom=True)
    for sx in (-1.5, 1.5):
        cart.box(sx - 0.05, -0.8, 0.86, sx + 0.05, 0.8, 1.4, wood)
    for sy in (-1, 1):
        # Speichenrad: Felge, Nabe, acht Speichen / a spoked wheel: rim, hub, eight spokes
        ring = [(0.62 * math.cos(t), sy * 0.92, 0.62 + 0.62 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)]
        for q0, q1 in zip(ring[:-1], ring[1:]):
            cart.tube(q0, q1, 0.06, wood, n=5)
        cart.ink = 0.5
        for k_ in range(8):
            t_ = k_ * math.pi / 4 + 0.2
            cart.tube((0, sy * 0.92, 0.62), (0.6 * math.cos(t_), sy * 0.92, 0.62 + 0.6 * math.sin(t_)), 0.03, wood, n=4)
        cart.ink = 1.0
        cart.tube((0, sy * 0.84, 0.62), (0, sy * 1.0, 0.62), 0.1, c('ink700', 'timber', 0.3), n=6)
    cart.tube((0, -0.92, 0.62), (0, 0.92, 0.62), 0.05, wood, n=4)
    cart.ink = 0.5
    cart.tube((-1.5, -0.5, 0.78), (-3.0, -0.5, 1.02), 0.045, wood, n=4)
    cart.tube((-1.5, 0.5, 0.78), (-3.0, 0.5, 1.02), 0.045, wood, n=4)
    cart.tube((-3.0, -0.5, 1.02), (-3.0, 0.5, 1.02), 0.045, wood, n=4)
    cart.ink = 1.0
    # Ladung: drei helle Kisten mit Baendern, ein Sack / the load: three light crates with straps, a sack
    for (cx_, cy_, w_, d_, h_, z_, col_) in ((-0.7, -0.1, 0.62, 0.6, 0.6, 0.86, c('timber', 'paper300', 0.55)), (0.55, 0.05, 0.6, 0.62, 0.72, 0.86, c('timber', 'paper300', 0.4)),
                                             (-0.3, 0.0, 0.5, 0.5, 0.46, 1.46, c('timber', 'paper200', 0.6))):
        cart.box(cx_ - w_, cy_ - d_, z_, cx_ + w_, cy_ + d_, z_ + h_, col_, bottom=True)
        cart.ink = 0.0
        for k_ in (-0.5, 0.5):
            cart.box(cx_ + k_ * w_ - 0.05, cy_ - d_ - 0.012, z_, cx_ + k_ * w_ + 0.05, cy_ + d_ + 0.012, z_ + h_ + 0.012, c('timber', 'ink700', 0.45))
        cart.ink = 1.0
    cart.revolve(0.75, 0.0, [(0.0, 1.58), (0.34, 1.62), (0.4, 1.86), (0.22, 2.06), (0.0, 2.1)], c('sand300', 'smoke400', 0.4), n=9)
    cart.pop()
    cart_ob = cart.build(s, 'cart', city.mats, ink=1.6, cam=cam)

    # ----- Blende: Schatten ueber dem Hof, Sonne auf der Terrasse / the flag: shade over the yard, sun on the terrace -----
    sx_, sy_, sz_ = d[0], d[1], d[2]
    gy = 64.0
    # die Schattengrenze liegt knapp ueber der Terrassenkante: die Stirn der Terrasse bleibt ganz im Schatten (eine Grenze
    # mitten auf der Stirn zeigt die Stufen der Schattenkarte als Saege)
    # the shadow edge lies just above the terrace edge: the terrace front stays fully in shade (an edge across the front
    # shows the shadow map's steps as a sawtooth)
    gz = (tz + 0.12) + (y0 - gy) * sz_ / max(1e-6, -sy_)
    gb = W.MeshB()
    off = (y1 - gy) * sx_ / sy_
    gb.box(x0 - 6.0 - abs(off) * 1.05, gy - 0.2, YARD_Z - 1.0, x1 + 4.0, gy, gz, 'ink900')
    gobo = gb.build(s, 'gobo', [city.mats[0]], weld=False)
    gobo.visible_camera = False

    # ----- die Gesellschaft auf der Terrasse / the party on the terrace -----
    wind = F.Wind((-0.8, 0, -0.3), 0.05, 0.03, speed=0.6)
    party = PE.Crowd(s, cam, near=200.0, full=200.0, wind=wind, atlas=4096)
    wine, plum, cream = c('red700', 'ink700', 0.3), c('flowerViolet', 'ink700', 0.45), c('paper100', 'sunDusk', 0.25)
    gy_ = y0 + 0.95
    party.add('lady_glass', (85.3, gy_ + 0.5, tz), rot=24, pose=PP.LADY_TOAST, colours={'top': wine, 'bottom': wine}, idle=0.7)
    party.add('gent_glass', (86.6, gy_ + 0.2, tz), rot=-30, pose=PP.TOAST, idle=0.7)
    party.add('banker_glass', (89.4, gy_ + 0.35, tz), rot=28, pose=PP.GLASS, idle=0.8, track=[(0.0, PP.GLASS), (0.9, PP.GLASS), (1.7, PP.TOAST, L.ease_io)])
    party.add('lady_glass', (90.7, gy_ + 0.1, tz), rot=-32, pose=PP.LADY_GLASS, idle=0.8, track=[(0.0, PP.LADY_GLASS), (1.1, PP.LADY_GLASS), (1.9, PP.LADY_TOAST, L.ease_io)])
    party.add('gent', (93.3, y0 + 0.82, tz), rot=4, pose=PP.RAIL, idle=0.4)
    party.add('lady', (95.6, gy_ + 0.6, tz), rot=40, pose=PP.STAND, colours={'top': plum, 'bottom': plum}, idle=0.8)
    party.add('banker', (96.8, gy_ + 0.3, tz), rot=-36, pose=PP.WAIT_ARMS, idle=0.8)
    party.add('lady_glass', (98.9, gy_ + 0.4, tz), rot=-12, pose=PP.LADY_GLASS, colours={'top': cream, 'bottom': cream, 'second': c('paper50', 'paper100', 0.5)}, idle=0.7)
    party.add('clerk', (83.4, y1 - 1.4, tz), rot=-50, pose=PP.WAIT_ARMS, colours={'top': c('ink800', 'ink700', 0.5), 'bottom': c('ink800', 'ink700', 0.5)}, idle=0.5)
    # ----- die Arbeit im Hof / the work in the yard -----
    blue, brown, grey = c('sky800', 'smoke400', 0.55), c('timber600', 'ink700', 0.4), c('smoke700', 'sky800', 0.3)
    party.add('docker', (99.5, 88.3, YARD_Z), rot=-96, pose=PP.walk(0.0, 0.9, PP.CARRY), idle=0.0)
    party.add('worker', (88.0, 87.2, YARD_Z), rot=84, pose=PP.walk(0.0, 0.8, PP.PUSH), colours={'top': c('paper200', 'sky700', 0.3)}, idle=0.0)
    party.add('worker', (96.4, 90.1, YARD_Z), rot=160, pose=PP.LIFT, colours={'top': grey, 'bottom': brown, 'hat': brown}, idle=0.5)
    party.add('docker', (84.9, 89.9, YARD_Z), rot=205, pose=PP.CARRY, colours={'top': c('rust600', 'smoke700', 0.5), 'bottom': grey}, idle=0.3)
    party.add('boy', (93.6, 86.3, YARD_Z), rot=178, pose=PP.LOOK_UP, idle=0.5)
    party.add('porter', (101.8, 87.6, YARD_Z), rot=150, pose=PP.WAIT_BOWED, colours={'top': brown, 'bottom': grey}, idle=0.6)
    # im Vordergrund: ein Traeger von hinten, gross und dunkel / in the foreground: a porter from behind, large and dark
    party.add('docker', (90.3, 74.9, YARD_Z), rot=178, pose=PP.walk(0.3, 0.6, PP.CARRY), colours={'top': blue, 'bottom': c('olive800', 'ink700', 0.4)}, idle=0.0)
    party.build()
    carrier, pusher, fg = party.figure(9), party.figure(10), party.figure(15)
    A.rim_units(s, d, c('sunDusk', 'paper50', 0.35), width=0.26, amount=0.85)
    W.haze(s, c('hazeDusk', 'yellow400', 0.12), start=60.0, dist=500.0, amount=0.85, hfloor=0.6, hscale=110.0)

    def update(t):
        u = L.clamp(t / DUR)
        p = 0.3 * u + 0.7 * L.ease_io(u)
        s.look(cam, tuple(A02.aim(cam, AZ, L.lerp(PITCH[0], PITCH[1], p))))
        W.clock(t)
        city.update(t)
        # Traeger und Karren gehen im Schritt; die Schrittlaenge passt zur Geschwindigkeit (keine gleitenden Fuesse)
        # the porter and the cart walk in step; the stride matches the speed (no sliding feet)
        x = 99.5 - 1.05 * t
        carrier.root.location = (x, 88.3, YARD_Z)
        carrier.set_pose(PP.walk((t * 0.9) % 1.0, 0.9, PP.CARRY))
        px = 88.0 + 0.8 * t
        pusher.root.location = (px, 87.2, YARD_Z)
        pusher.set_pose(PP.walk((t * 0.74 + 0.2) % 1.0, 0.8, PP.PUSH))
        cart_ob.location = (px - 88.0, 0.0, 0.0)
        fg.root.location = (90.4 + 0.02 * t, 74.9 + 0.5 * t, YARD_Z)
        fg.set_pose(PP.walk((t * 0.62 + 0.3) % 1.0, 0.6, PP.CARRY))
        party.update(t)
    s.on(update)
    return s


def crate_stack(mb, R, x, y, z, n, spread=1.0, size=(0.7, 1.0)):
    """
    Kistenstapel aus gezeichneten Kisten (Bretter, Leisten, Strebe, Schablonenzeichen), dazwischen Faesser; einige
    Kisten stehen auf anderen. / A stack of drawn crates (boards, battens, brace, stencil marks) with barrels between;
    some crates stand on others.
    """
    c = A.cmix
    cols = [c('timber', 'paper300', k) for k in (0.3, 0.45, 0.58)] + [c('timber', 'meridonTeal', 0.18), c('rust', 'paper300', 0.45)]
    inks = [c('ink700', 'timber', 0.4), c('red700', 'ink700', 0.4), c('meridonTeal', 'ink700', 0.45)]
    placed = []
    for _ in range(n):
        cx, cy = x + R.uniform(-spread, spread), y + R.uniform(-spread * 0.5, spread * 0.5)
        if R.random() < 0.2:
            mb.revolve(cx, cy, [(0.32, z), (0.4, z + 0.5), (0.32, z + 0.95), (0.0, z + 0.95)], c('timber', 'rust', 0.4), n=14)
            continue
        sz = R.uniform(*size)
        w = sz * R.uniform(1.0, 1.5)
        zz = z
        for (px, py, pw, ph) in placed:
            if abs(px - cx) < (pw + w) * 0.35 and abs(py - cy) < 0.5 and R.random() < 0.6:
                zz = z + ph
                break
        mb.push(cx, cy, zz, rot=R.uniform(-12, 12))
        VP.crate(mb, R, w, sz, sz, cols[int(R.integers(0, len(cols)))], stencil=inks[int(R.integers(0, len(inks)))] if R.random() < 0.8 else None)
        mb.pop()
        placed.append((cx, cy, w, sz + (zz - z)))


def dress_wall(s, R, cam, cons, tz, city):
    """
    Der Sockel unter der Terrasse (Stufe C1): Bossenwerk mit Fase und versetzten Fugen statt grosser flacher Flaechen,
    Plakate zwischen den Pfeilern, Wasserlaeufe und Moos. / The podium below the terrace (stage C1): rustication with a
    chamfer and staggered joints instead of large flat planes, posters between the piers, water runs and moss.
    """
    c = A.cmix
    wall_y = 95.04
    arches = (cons[0] + (cons[1] - cons[0]) / 2, cons[1] + (cons[2] - cons[1]) / 2, cons[3] + (cons[4] - cons[3]) / 2)

    def skip(x, z):
        if any(abs(x - a) < 1.55 and z < YARD_Z + 3.55 for a in arches):
            return True
        return any(abs(x - cx) < 0.78 for cx in cons)
    mb = W.MeshB()
    VP.rustication(mb, R, 74.0, 110.0, YARD_Z, tz - 0.9, wall_y, course=0.82, block=1.64, depth=0.08, color=c('paper200', 'rock400', 0.4), skip=skip)
    # Sockelstreifen am Boden / a plinth strip at the foot
    mb.box(74.0, wall_y - 0.16, YARD_Z, 110.0, wall_y - 0.02, YARD_Z + 0.32, c('rock400', 'paper300', 0.5), sides='s')
    mb.build(s, 'a03_wall', city.mats, ink=1.3, cam=cam)
    # Plakate und Flecken als Karten / posters and stains as cards
    pm = [W.sprite_mat('a03_poster%d' % k, tex=VP.poster_image('a03_poster_img%d' % k, 11 + k, kind=k)) for k in range(4)]
    sm = W.sprite_mat('a03_stains', tex=VP.stains_image('a03_stains_img', 5))
    sm.node_tree.nodes['tex'].extension = 'REPEAT'
    cards = W.MeshB()
    for k, (px_, pz_, pw_, rot_) in enumerate(((cons[1] + 1.05, YARD_Z + 1.5, 0.95, 2.0), (cons[2] - 1.2, YARD_Z + 1.7, 0.85, -3.0), (cons[0] - 1.6, YARD_Z + 1.35, 1.0, 1.0),
                                                (cons[4] - 1.15, YARD_Z + 1.6, 0.9, -2.0))):
        ph_ = pw_ * 1.4
        a = math.radians(rot_)
        ca_, sa_ = math.cos(a), math.sin(a)
        corners = [(-pw_ / 2, -ph_ / 2), (pw_ / 2, -ph_ / 2), (pw_ / 2, ph_ / 2), (-pw_ / 2, ph_ / 2)]
        pts = [(px_ + u * ca_ - v * sa_, wall_y - 0.1 - 0.002 * k, pz_ + ph_ / 2 + u * sa_ + v * ca_) for (u, v) in corners]
        cards.face(pts, (1, 1, 1), mat=k, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    cards.face([(74.0, wall_y - 0.12, YARD_Z), (110.0, wall_y - 0.12, YARD_Z), (110.0, wall_y - 0.12, tz - 0.9), (74.0, wall_y - 0.12, tz - 0.9)], (1, 1, 1), mat=4,
               uvs=[(0, 0), (4, 0), (4, 1), (0, 1)])
    ob = cards.build(s, 'a03_cards', pm + [sm], weld=False, shadow=False)
    return ob
