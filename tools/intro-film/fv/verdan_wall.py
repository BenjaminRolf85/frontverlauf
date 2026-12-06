"""
A03-Nacharbeit (Stufe C2): die untere Haelfte der Hofwand der Bank. Der Sockel war trotz Bossenwerk eine grosse lila
Flaeche (die Fugen hatten den Ton der Wand, im Schattenband verschwand der Unterschied der Steine). Jetzt: ein dunkler
Fugengrund hinter den Quadern (jede Fuge ist ein Strich), Kassetten mit Rosetten auf der Stirn der Terrasse, ein
beleuchteter Kontorladen mit Schild und Markise zwischen den Pfeilern, Fallrohre mit Kopf, Schellen und Schuh, eine
Gasleitung zu den Laternen, Lichtflecken der Laternen auf Wand und Pflaster, weitere Plakate.
A03 polish (stage C2): the lower half of the bank's yard wall. Despite the rustication the podium was a large lilac
plane (the joints had the wall's tone, in the shade band the stones' differences vanished). Now: a dark joint ground
behind the blocks (every joint is a stroke), coffers with rosettes on the terrace front, a lit counting-house shop with
sign and awning between the piers, downpipes with head, clamps and shoe, a gas pipe to the lanterns, the lanterns'
pools of light on wall and paving, more posters.
"""
import math

from mathutils import Vector

from . import anime as A
from . import verdan_props as VP
from . import world as W


def wall_disc(mb, p, r, color, mat, alpha=1.0, hsh=0.5):
    """Stehende Scheibe auf einer Wand (Blick nach -y): Lichtfleck einer Laterne / an upright disc on a wall (facing -y): a lantern's light patch"""
    P = mb.m @ Vector(p)
    k = len(mb.v)
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        mb.v.append((P.x + sx * r, P.y, P.z + sz * r * 1.15))
        mb.iw.append(0.0)
    mb.f.append((k, k + 1, k + 2, k + 3))
    c = W.col(color)
    for uvp in ((0, 0), (1, 0), (1, 1), (0, 1)):
        mb.c.append((c[0], c[1], c[2], alpha))
        mb.uv.append(uvp)
        mb.a.append((mb.off, hsh, 1.0))
    mb.mi.append(mat)
    mb.sm.append(False)


def dress_lower(s, R, cam, cons, tz, city, ter, yard_z):
    c = A.cmix
    x0, x1, y0, y1 = ter
    wall_y = 95.04
    pal = city.pal
    iron = c('ink800', 'rock600', 0.3)
    stone2 = c('paper100', 'paper200', 0.6)
    mb = W.MeshB()
    # Fugengrund: dunkel hinter dem Bossenwerk / joint ground: dark behind the rustication
    mb.face([(74.0, wall_y - 0.01, yard_z), (110.0, wall_y - 0.01, yard_z), (110.0, wall_y - 0.01, tz - 0.9), (74.0, wall_y - 0.01, tz - 0.9)], c('rock600', 'ink800', 0.45))
    # Kassetten auf der Stirn der Terrasse: Rahmenleisten, vertieftes Feld, Rosette / coffers on the terrace front: frame mouldings, sunk field, rosette
    fy = y0 - 0.005
    z_a, z_b = tz - 0.56, tz - 0.04
    n = int((x1 - x0) / 1.55)
    step = (x1 - x0) / n
    mb.ink = 0.5
    mb.box(x0, fy - 0.05, z_b - 0.05, x1, fy, z_b + 0.02, stone2, sides='s')
    mb.box(x0, fy - 0.05, z_a - 0.02, x1, fy, z_a + 0.05, stone2, sides='s')
    for i in range(n + 1):
        xx = x0 + i * step
        mb.box(xx - 0.06, fy - 0.05, z_a, xx + 0.06, fy, z_b, stone2, sides='sew')
        if i < n:
            cx = xx + step / 2
            mb.face([(xx + 0.14, fy - 0.01, z_a + 0.1), (xx + step - 0.14, fy - 0.01, z_a + 0.1), (xx + step - 0.14, fy - 0.01, z_b - 0.1), (xx + 0.14, fy - 0.01, z_b - 0.1)], c('paper200', 'rock400', 0.5))
            for (rr, dy, col_) in ((0.17, 0.03, c('rock400', 'paper200', 0.4)), (0.12, 0.05, stone2), (0.05, 0.07, c('gold', 'paper100', 0.4))):
                zc = (z_a + z_b) / 2
                mb.face([(cx + math.cos(2 * math.pi * k / 12) * rr, fy - dy, zc + math.sin(2 * math.pi * k / 12) * rr) for k in range(12)], col_)
    mb.ink = 1.0
    # Kontorladen zwischen dem dritten und vierten Pfeiler / counting-house shop between the third and fourth pier
    sx0, sx1 = cons[2] + 0.95, cons[3] - 0.95
    sy = wall_y - 0.1
    sz0, sz1 = yard_z + 0.5, yard_z + 2.35
    wood = c('timber600', 'ink700', 0.35)
    green = c('meridonTeal', 'ink800', 0.55)
    mb.box(sx0 - 0.12, sy - 0.08, yard_z, sx1 + 0.12, sy, sz1 + 0.12, wood, sides='sew')
    mb.box(sx0 - 0.2, sy - 0.22, sz0 - 0.1, sx1 + 0.2, sy - 0.04, sz0, stone2)
    for k in range(4):
        xx = sx0 + k * (sx1 - sx0) / 3
        mb.box(xx - 0.035, sy - 0.12, sz0, xx + 0.035, sy - 0.07, sz1, wood)
    mb.box(sx0, sy - 0.12, sz0 + 1.45, sx1, sy - 0.07, sz0 + 1.51, wood)
    # Schild: dunkelgruen mit Goldkante und Schriftzug als Striche / sign: dark green with a gold edge and lettering as strokes
    gz0, gz1 = sz1 + 0.16, sz1 + 0.52
    mb.box(sx0 + 0.1, sy - 0.12, gz0, sx1 - 0.1, sy - 0.04, gz1, green)
    mb.box(sx0 + 0.06, sy - 0.1, gz0 - 0.04, sx1 - 0.06, sy - 0.06, gz0, c('gold', 'timber', 0.3))
    mb.box(sx0 + 0.06, sy - 0.1, gz1, sx1 - 0.06, sy - 0.06, gz1 + 0.04, c('gold', 'timber', 0.3))
    mb.ink = 0.2
    xx = sx0 + 0.3
    while xx < sx1 - 0.35:
        w_ = float(R.uniform(0.08, 0.16))
        mb.face([(xx, sy - 0.125, gz0 + 0.12), (xx + w_, sy - 0.125, gz0 + 0.12), (xx + w_, sy - 0.125, gz1 - 0.12), (xx, sy - 0.125, gz1 - 0.12)], c('gold', 'paper100', 0.35))
        xx += w_ + float(R.uniform(0.04, 0.1)) + (0.12 if R.random() < 0.2 else 0.0)
    mb.ink = 1.0
    # Markise: Streifen, schraeg nach vorn, Volant / awning: stripes, slanting forward, valance
    nst = 9
    for k in range(nst):
        a_, b_ = sx0 - 0.15 + k * (sx1 - sx0 + 0.3) / nst, sx0 - 0.15 + (k + 1) * (sx1 - sx0 + 0.3) / nst
        col_ = c('paper50', 'sunDusk', 0.2) if k % 2 else c('red700', 'meridonOrange', 0.25)
        mb.face([(a_, sy - 0.05, sz1 + 0.12), (b_, sy - 0.05, sz1 + 0.12), (b_, sy - 0.95, sz1 - 0.38), (a_, sy - 0.95, sz1 - 0.38)][::-1], col_)
        mb.face([((a_ + b_) / 2, sy - 0.96, sz1 - 0.6), (b_, sy - 0.95, sz1 - 0.38), (a_, sy - 0.95, sz1 - 0.38)], col_)
    # Fallrohre: Kopf, Schellen, Schuh / downpipes: head, clamps, shoe
    for px in (81.6, 100.9):
        py = wall_y - 0.2
        mb.box(px - 0.2, py - 0.18, tz - 1.35, px + 0.2, py + 0.15, tz - 0.95, iron)
        mb.tube((px, py, tz - 1.35), (px, py, yard_z + 0.3), 0.07, iron, n=8)
        mb.tube((px, py, yard_z + 0.32), (px, py - 0.32, yard_z + 0.06), 0.075, iron, n=8)
        zz = yard_z + 0.8
        while zz < tz - 1.5:
            mb.tube((px, py, zz), (px, py, zz + 0.07), 0.095, iron, n=8)
            mb.box(px - 0.03, py, zz, px + 0.03, wall_y - 0.08, zz + 0.07, iron)
            zz += 1.05
    # Gasleitung ueber den Boegen zu den Laternen, mit Schellen / gas pipe above the arches to the lanterns, with clamps
    gz = yard_z + 3.72
    mb.tube((76.0, wall_y - 0.16, gz), (108.0, wall_y - 0.16, gz), 0.04, c('brass400', 'ink700', 0.55), n=6)
    for xx in [76.5 + 1.2 * k for k in range(27)]:
        mb.box(xx - 0.025, wall_y - 0.22, gz - 0.06, xx + 0.025, wall_y - 0.08, gz + 0.06, iron)
    for lx in (cons[1] - 0.95, cons[2] + 0.95, cons[3] - 0.95, cons[4] + 0.95):
        mb.tube((lx, wall_y - 0.16, gz), (lx, wall_y - 0.16, yard_z + 3.45), 0.03, c('brass400', 'ink700', 0.55), n=5)
    ob = mb.build(s, 'a03_lower', city.mats, ink=1.3, cam=cam)
    # Licht: Schaufenster leuchtet, Lichtflecken der Laternen auf Wand und Boden / light: the shop window glows, the lanterns' patches on wall and ground
    lt = W.MeshB()
    warm = c('window300', 'sunDusk', 0.3)
    lt.face([(sx0, sy - 0.05, sz0), (sx1, sy - 0.05, sz0), (sx1, sy - 0.05, sz1), (sx0, sy - 0.05, sz1)], warm, emit=1.0)
    # Waren im Fenster als dunkle Schattenrisse / goods in the window as dark silhouettes
    for k in range(6):
        gx = sx0 + 0.2 + k * (sx1 - sx0 - 0.4) / 5
        hh = float(R.uniform(0.25, 0.6))
        ww = float(R.uniform(0.12, 0.3))
        lt.face([(gx - ww / 2, sy - 0.06, sz0 + 0.02), (gx + ww / 2, sy - 0.06, sz0 + 0.02), (gx + ww / 2, sy - 0.06, sz0 + 0.02 + hh), (gx - ww / 2, sy - 0.06, sz0 + 0.02 + hh)],
                c('timber600', 'ink800', 0.5))
    lt.card(((sx0 + sx1) / 2, sy - 0.5, (sz0 + sz1) / 2), 4.6, 3.6, cam, warm, mat=1, alpha=0.35, hsh=0.5)
    from . import scenery as S
    S.flat_disc(lt, ((sx0 + sx1) / 2, sy - 1.7, yard_z + 0.05), 2.4, warm, 2, alpha=0.55, hsh=0.5)
    for lx in (cons[1] - 0.95, cons[2] + 0.95, cons[3] - 0.95, cons[4] + 0.95):
        wall_disc(lt, (lx, wall_y - 0.2, yard_z + 2.9), 1.7, pal.lamp, 2, alpha=0.45)
        S.flat_disc(lt, (lx, wall_y - 1.6, yard_z + 0.05), 1.9, pal.lamp, 2, alpha=0.4, hsh=0.5)
    lt.build(s, 'a03_lower_light', [city.mats[0], city.halo, city.pool], weld=False, shadow=False)
    # weitere Plakate: auf den Pfeilersockeln, uebereinander geklebt / more posters: on the pier plinths, pasted over each other
    pm = [W.sprite_mat('a03_poster%d' % k, tex=VP.poster_image('a03_poster_img%d' % k, 11 + k, kind=k)) for k in range(4)]
    cards = W.MeshB()
    for k, (px_, pz_, pw_, rot_) in enumerate(((cons[0] - 0.05, yard_z + 0.9, 0.62, -3.0), (cons[1] + 0.08, yard_z + 1.05, 0.6, 2.5), (cons[1] - 0.2, yard_z + 0.7, 0.58, -1.5),
                                                (cons[3] + 0.1, yard_z + 0.95, 0.62, 3.0), (cons[4] - 0.1, yard_z + 1.0, 0.6, -2.0))):
        ph_ = pw_ * 1.4
        a = math.radians(rot_)
        ca_, sa_ = math.cos(a), math.sin(a)
        py = 94.255 - 0.003 * k
        pts = [(px_ + u * ca_ - v * sa_, py, pz_ + ph_ / 2 + u * sa_ + v * ca_) for (u, v) in ((-pw_ / 2, -ph_ / 2), (pw_ / 2, -ph_ / 2), (pw_ / 2, ph_ / 2), (-pw_ / 2, ph_ / 2))]
        cards.face(pts, (1, 1, 1), mat=k % 4, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    cards.build(s, 'a03_posters2', pm, weld=False, shadow=False)
    return ob
