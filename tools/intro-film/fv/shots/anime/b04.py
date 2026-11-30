"""
B04 (31-35 s): "Millionen verloren alles, was sie hatten." Ein Aschefeld in einer Ruine. An der Mauer eine
Kinderzeichnung in Kreide (Haus, Sonne, Menschen), davor im Schutt ein Holzpferd, in der Asche ein Stueck Kreide in
einem Lichtfleck; Asche faellt. Ein Junge hockt davor, streckt die Hand nach der Kreide aus und sieht in den Himmel.
Zwei Bilder: nah (das Kind, die Zeichnung), dann gross (die Hand schliesst sich um die Kreide und hebt sie auf).
B04 (31-35 s): "Millions lost everything they had." An ash field in a ruin. On the wall a child's chalk drawing (house,
sun, people), a wooden horse in the rubble before it, a piece of chalk in the ash in a patch of light; ash falls. A boy
crouches before it, reaches for the chalk and looks up into the sky. Two pictures: close (the child, the drawing), then
a detail (the hand closes around the chalk and lifts it).

Der Junge ist eine Figur aus dem Figuren-Baukasten (Koerper und Kopf getrennt, drei Gesichtszeichnungen); seine Hand
wird mit PE.reach auf die Kreide gestellt. / the boy is a figure from the character kit (body and head separate, three
face drawings); PE.reach puts his hand onto the chalk.
"""
import math

import numpy as np
from mathutils import Vector

from ... import anime as A
from ... import atmo as AT
from ... import figure as F
from ... import lib as L
from ... import people as PE
from ... import poses as PO
from ... import poses_people as PP
from ... import props as P
from ... import scenery as S
from ... import world as W
from . import b03 as B03

DUR = 4.0
CHALK = (0.55, 0.0, 0.0)
CHILD = (1.0, 0.42, 0.0)    # Standpunkt des Kindes (Sohlen), rechts der Kreide / where the child stands (soles), right of the chalk
CUT = 2.25                  # Schnitt vom nahen Bild auf die Hand / the cut from the close picture to the hand
FACES = ['fig-civil-boy-head', 'fig-civil-boy-head-blink', 'fig-civil-boy-head-up']


def chalk_wall(name='b04_wall'):
    """Mauerstueck mit Putz, Rissen und der Kreidezeichnung / a piece of wall with render, cracks and the chalk drawing"""
    c = A.cmix
    area = (-4.0, 0.0, 4.0, 3.2)
    cv = S.Canvas(area, 2048, c('mud700', 'smoke400', 0.45))
    cv.wash(c('smoke700', 'mud700', 0.5), 0.6, 0.8, 3, thr=0.55)
    cv.wash(c('smoke400', 'dust300', 0.4), 0.5, 1.3, 7, thr=0.6)
    # Ziegel, wo der Putz fehlt / bricks where the render is gone
    for (x0, y0, x1, y1) in ((-4.0, 0.0, -2.6, 0.9), (2.3, 1.9, 4.0, 3.2), (1.2, 0.0, 2.2, 0.5)):
        cv.rect(x0, y0, x1, y1, c('rust', 'mud700', 0.5), 0.9)
        for j, y in enumerate(np.arange(y0, y1, 0.14)):
            cv.rect(x0, y, x1, y + 0.02, c('mud700', 'scorch900', 0.4), 0.8)
            for x in np.arange(x0 + (0.16 if j % 2 else 0.0), x1, 0.32):
                cv.rect(x, y, x + 0.02, y + 0.14, c('mud700', 'scorch900', 0.4), 0.8)
    for (p0, p1) in (((-1.9, 3.2), (-1.5, 2.3)), ((-1.5, 2.3), (-1.7, 1.6)), ((3.1, 0.0), (2.8, 0.9)), ((2.8, 0.9), (3.0, 1.5))):
        cv.line(p0, p1, 0.03, c('scorch900', 'mud700', 0.3), 0.9)
    cv.wash(c('scorch900', 'mud700', 0.3), 0.55, 1.0, 13, thr=0.5, area=(-4.0, 0.0, 4.0, 0.7))
    ch = A.cmix('chalk', 'paper50', 0.5)
    w = 0.035
    # Haus / house
    cv.poly([(-1.0, 0.75), (-1.0, 1.5), (0.0, 1.5), (0.0, 0.75), (-1.0, 0.75)], w, ch, 0.92)
    cv.poly([(-1.12, 1.48), (-0.5, 2.0), (0.12, 1.48)], w, ch, 0.92)
    cv.poly([(-0.62, 0.75), (-0.62, 1.15), (-0.38, 1.15), (-0.38, 0.75)], w, ch, 0.9)
    cv.poly([(-0.9, 1.15), (-0.9, 1.35), (-0.72, 1.35), (-0.72, 1.15), (-0.9, 1.15)], w * 0.8, ch, 0.9)
    cv.poly([(-0.25, 1.82), (-0.25, 2.1), (-0.12, 2.1), (-0.12, 1.7)], w * 0.8, ch, 0.9)
    # Sonne / sun
    cv.disc((1.3, 2.35), 0.24, ch, 0.92, ring=0.035)
    for k in range(10):
        a = k * math.pi / 5
        cv.line((1.3 + 0.32 * math.cos(a), 2.35 + 0.32 * math.sin(a)), (1.3 + 0.5 * math.cos(a), 2.35 + 0.5 * math.sin(a)), w * 0.8, ch, 0.9)
    # drei Menschen, Hand in Hand / three people, hand in hand
    for (x, hgt) in ((0.55, 0.62), (0.95, 0.72), (1.38, 0.44)):
        y0 = 0.75
        cv.disc((x, y0 + hgt), 0.085, ch, 0.92, ring=0.03)
        cv.line((x, y0 + hgt - 0.085), (x, y0 + hgt * 0.42), w * 0.8, ch, 0.9)
        cv.line((x, y0 + hgt * 0.42), (x - 0.09, y0), w * 0.8, ch, 0.9)
        cv.line((x, y0 + hgt * 0.42), (x + 0.09, y0), w * 0.8, ch, 0.9)
        cv.line((x - 0.2, y0 + hgt * 0.62), (x + 0.2, y0 + hgt * 0.62), w * 0.8, ch, 0.9)
    cv.line((-1.6, 0.74), (1.9, 0.74), w, ch, 0.8)
    return cv.image(name), area


def build():
    s = L.Shot(DUR)
    c = A.cmix
    R = np.random.default_rng(51)
    s.cam.data.lens = 40
    s.cam.data.clip_start, s.cam.data.clip_end = 0.1, 14000.0
    # nah: das Kind vor der Zeichnung; gross: die Hand an der Kreide / close: the child before the drawing; detail: the hand at the chalk
    cam0, cam1 = Vector((0.1, -2.75, 0.62)), Vector((0.22, -2.3, 0.56))
    look0, look1 = Vector((0.62, 0.6, 0.42)), Vector((0.7, 0.5, 0.4))
    cam2, cam3 = Vector((0.2, -0.7, 0.27)), Vector((0.25, -0.62, 0.27))
    look2, look3 = Vector((0.6, 0.02, 0.04)), Vector((0.61, 0.02, 0.1))
    s.look(cam0, look0)
    # das Licht faellt von links oben durch das offene Dach: es trifft das Gesicht, wenn der Junge aufsieht
    # the light falls from the upper left through the open roof: it meets the face when the boy looks up
    rot, d = A.sun_rot(-84.0, 52.0)
    s.sunlight(rot=tuple(rot))
    # feine Schatten: die Hand fuellt im zweiten Bild den halben Bildschirm / fine shadows: the hand fills half the screen in the second picture
    s.sun.data.shadow_maximum_resolution = 0.002
    s.sun.data.shadow_filter_radius = 1.0
    s.sc.eevee.shadow_resolution_scale = 1.0
    s.toon.set_light(A.lin(c('mud700', 'smoke700', 0.45)), A.lin(c('smoke400', 'mud500', 0.4)), tuple(v * 1.05 for v in A.lin(c('dust300', 'paper50', 0.4))[:3]) + (1,))
    s.toon.t1.default_value, s.toon.t2.default_value = 0.2, 0.45
    mats = S.facade_mats(s, glass='scorch900')

    # ----- Boden: Asche mit Spuren, Schutt, Lichtfleck / ground: ash with tracks, rubble, a patch of light -----
    area = (-14.0, -8.0, 14.0, 20.0)
    cv = S.Canvas(area, 4096, c('smoke400', 'smoke300', 0.45))
    cv.wash(c('ash600', 'smoke400', 0.4), 0.75, 1.6, 3, thr=0.55)
    cv.wash(c('smoke300', 'paper100', 0.3), 0.6, 2.4, 7, thr=0.62)
    cv.wash(c('ash600', 'scorch900', 0.3), 0.6, 0.7, 11, thr=0.68)
    # Aschekoerner fein und spaerlich: grosse runde Flecken lesen sich als Rasterpunkte / ash grains fine and sparse: large round spots read as halftone dots
    cv.flecks(650, (0.008, 0.03), c('scorch900', 'ash600', 0.3), 5, alpha=0.75, area=(-6, -6, 6, 6), squash=0.6)
    cv.flecks(350, (0.008, 0.024), c('smoke300', 'paper50', 0.3), 6, alpha=0.7, area=(-6, -6, 6, 6), squash=0.6)
    # kleine Fussspuren zur Mauer / small footprints towards the wall
    for i in range(9):
        t = i / 8.0
        x, y = -2.6 + 2.0 * t + 0.07 * (1 if i % 2 else -1), -4.6 + 4.9 * t
        cv.disc((x, y), 0.075, c('scorch900', 'ash600', 0.35), 0.75, squash=1.7)
    # Lichtfleck um die Kreide / the patch of light around the chalk
    cv.disc((CHALK[0], CHALK[1] + 0.1), 1.3, c('paper100', 'dust300', 0.3), 0.75, soft=0.8, squash=0.7)
    cv.disc((CHALK[0], CHALK[1] + 0.05), 0.55, c('paper50', 'paper100', 0.3), 0.7, soft=0.35, squash=0.7)
    # (die zerbrochene Schiefertafel ist ein Netz, siehe unten: im grossen Bild braucht sie scharfe Kanten)
    # (the broken slate is a mesh, see below: the detail picture needs crisp edges)
    h = P.war_height([(-6.5, 3.0, 2.6, 0.5), (6.0, -2.0, 2.2, 0.4)], [], amp=0.1, freq=0.4, seed=3, flat=(-3.0, 3.0))
    S.ground(s, h, (28.0, 28.0), (112, 112), cv.image('b04_ground'), area, name='b04_ground', loc=(0.0, 6.0, 0))
    fc = S.Canvas((-600.0, 20.0, 600.0, 1220.0), 512, c('ash600', 'mud500', 0.4))
    fc.wash(c('scorch900', 'ash600', 0.4), 0.7, 40, 3, thr=0.55)
    S.ground(s, lambda x, y: -0.1, (1200.0, 1200.0), (6, 6), fc.image('b04_far'), (-600.0, 20.0, 600.0, 1220.0), name='b04_far', loc=(0.0, 620.0, 0.0))

    # ----- Ruine: Mauer mit der Zeichnung, Fensterhoehlen, Balken / ruin: the wall with the drawing, window holes, beams -----
    wimg, warea = chalk_wall()
    mb = W.MeshB()
    stone = c('mud700', 'smoke400', 0.45)
    # die Zeichnungswand: eigene Flaeche mit gemaltem Bild / the drawing wall: its own face with the painted picture
    wy = 2.6
    mb.box(-4.0, wy, 0.0, 4.0, wy + 0.55, 3.2, stone, sides='new', g0=0.3, g1=1.0)
    jag = [(-4.0, 3.2), (-3.2, 3.9), (-2.4, 3.5), (-1.6, 4.6), (-0.6, 4.2), (0.3, 5.4), (1.0, 4.9), (1.8, 5.8), (2.6, 4.4), (3.3, 4.8), (4.0, 3.6)]
    for (xa, za), (xb, zb) in zip(jag[:-1], jag[1:]):
        mb.face([(xa, wy, 3.2), (xb, wy, 3.2), (xb, wy, zb), (xa, wy, za)], stone)
        mb.face([(xb, wy + 0.55, 3.2), (xa, wy + 0.55, 3.2), (xa, wy + 0.55, za), (xb, wy + 0.55, zb)], stone)
        mb.face([(xa, wy, za), (xb, wy, zb), (xb, wy + 0.55, zb), (xa, wy + 0.55, za)], c('smoke400', 'dust300', 0.4))
    mb.push(4.0, wy, 0.0, rot=90)
    P.ruin_wall(mb, R, 9.0, 3, stone, bay=3.0, fh=3.0, thick=0.55, damage=0.5, peak=0.15)
    mb.pop()
    mb.push(-12.5, wy + 5.0, 0.0, rot=4)
    P.ruin_wall(mb, R, 8.5, 2, stone, bay=2.8, fh=3.0, thick=0.55, damage=0.7, peak=0.9)
    mb.pop()
    # verkohlte Balken / charred beams
    beam = c('char800', 'scorch900', 0.4)
    for (a_, b_, r_) in (((-3.9, 2.2, 0.1), (-2.9, 2.5, 2.6), 0.11), ((3.2, 1.9, 0.05), (3.9, 2.5, 2.4), 0.1), ((-5.5, 0.6, 0.1), (-2.8, 1.6, 0.25), 0.1), ((2.0, 2.2, 0.08), (3.6, 1.4, 0.2), 0.09)):
        mb.tube(a_, b_, r_, beam, n=4)
    for (x, y, n, sp) in ((-3.2, 1.9, 16, 1.4), (2.9, 2.0, 14, 1.2), (-1.0, 2.3, 8, 0.8), (4.6, -0.6, 10, 1.4), (-5.6, -1.2, 10, 1.6), (0.6, 2.35, 6, 0.6)):
        P.rubble(mb, R, x, y, h(x, y), n, c('mud700', 'smoke400', 0.4), spread=sp, size=(0.07, 0.3))
    # Holzpferd im Schutt / wooden horse in the rubble
    hx, hy = -1.55, 1.45
    wood, wd2 = c('timber', 'paper300', 0.35), c('timber', 'ink700', 0.3)
    mb.push(hx, hy, h(hx, hy) + 0.02, rot=-28)
    mb.push(0, 0, 0.0, rot=0)
    mb.box(-0.2, -0.05, 0.2, 0.2, 0.05, 0.36, wood, bottom=True)
    for lx in (-0.16, 0.14):
        mb.box(lx, -0.04, 0.03, lx + 0.045, 0.04, 0.2, wood)
    mb.face([(0.12, -0.045, 0.34), (0.2, -0.045, 0.34), (0.3, -0.045, 0.55), (0.34, -0.045, 0.5), (0.26, -0.045, 0.62), (0.16, -0.045, 0.56)], wood)
    mb.face([(0.12, 0.045, 0.34), (0.16, 0.045, 0.56), (0.26, 0.045, 0.62), (0.34, 0.045, 0.5), (0.3, 0.045, 0.55), (0.2, 0.045, 0.34)], wood)
    mb.ink = 0.5
    mb.tube((-0.2, 0, 0.33), (-0.3, 0, 0.2), 0.012, wd2, n=4)
    for sy in (-0.07, 0.07):
        for wx in (-0.14, 0.16):
            ring = [(wx + 0.045 * math.cos(t), sy, 0.045 + 0.045 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9, endpoint=False)]
            mb.face(ring if sy < 0 else ring[::-1], 'red700')
    mb.ink = 1.0
    mb.box(-0.24, -0.07, 0.0, 0.26, 0.07, 0.035, wd2)
    mb.pop()
    mb.pop()
    # die Kreide: ein kurzes weisses Stueck / the chalk: a short white piece
    ob = mb.build(s, 'b04_ruin', mats, ink=1.5, cam=tuple(cam0))
    # zerbrochene Schiefertafel mit Kreidestrichen: darauf liegt die Kreide / a broken slate with chalk strokes: the chalk lies on it
    sl = W.MeshB()
    zs = h(CHALK[0], CHALK[1]) + 0.003
    slate = [(-0.27, -0.17), (0.2, -0.19), (0.29, -0.06), (0.24, 0.04), (0.3, 0.13), (0.08, 0.17), (-0.02, 0.1), (-0.2, 0.16), (-0.3, 0.02)]
    sl.push(CHALK[0], CHALK[1], zs, rot=6)
    sl.face([(x, y, 0.009) for x, y in slate[::-1]], c('smoke700', 'sky700', 0.3), emit=0.34)
    for (x0_, y0_), (x1_, y1_) in zip(slate, slate[1:] + slate[:1]):
        sl.face([(x0_, y0_, 0.0), (x1_, y1_, 0.0), (x1_, y1_, 0.009), (x0_, y0_, 0.009)], c('smoke400', 'smoke300', 0.3), emit=0.4)
    sl.ink = 0.0
    ch_ = A.cmix('chalk', 'paper50', 0.5)
    for k in range(4):
        sl.box(-0.17 + k * 0.045, 0.045, 0.009, -0.158 + k * 0.045, 0.13, 0.0096, ch_)
    sl.face([(-0.19, 0.064, 0.0098), (-0.01, 0.104, 0.0098), (-0.012, 0.115, 0.0098), (-0.192, 0.075, 0.0098)], ch_)
    sl.ink = 1.0
    sl.pop()
    sl.build(s, 'b04_slate', mats, ink=0.5, cam=(CHALK[0] - 0.4, CHALK[1] - 0.8, 0.3))
    # feiner Boden fuer das grosse Bild der Hand: derselbe Aschegrund, zehnmal so fein gemalt (nur dort sichtbar)
    # a fine ground for the detail of the hand: the same ash, painted ten times as fine (visible only there)
    parea = (CHALK[0] - 1.3, -1.2, CHALK[0] + 1.3, 1.4)
    pv = S.Canvas(parea, 3072, c('smoke400', 'smoke300', 0.45))
    pv.wash(c('ash600', 'smoke400', 0.4), 0.6, 0.5, 3, thr=0.55)
    pv.wash(c('smoke300', 'paper100', 0.3), 0.6, 0.8, 7, thr=0.6)
    pv.disc((CHALK[0], CHALK[1] + 0.1), 1.3, c('paper100', 'dust300', 0.3), 0.75, soft=0.8, squash=0.7)
    pv.disc((CHALK[0], CHALK[1] + 0.05), 0.55, c('paper50', 'paper100', 0.3), 0.7, soft=0.35, squash=0.7)
    pv.wash(c('ash600', 'scorch900', 0.3), 0.45, 0.12, 11, thr=0.66)
    pv.flecks(260, (0.003, 0.012), c('ash600', 'scorch900', 0.4), 5, alpha=0.6)
    pv.flecks(220, (0.003, 0.01), c('smoke300', 'paper50', 0.3), 6, alpha=0.7)
    pv.line((CHALK[0] - 0.16, 0.03), (CHALK[0] + 0.2, -0.05), 0.045, A.cmix('chalk', 'paper50', 0.5), 0.5, soft=0.03)
    patch = S.ground(s, lambda x, y: h(x, y) + 0.002, (2.6, 2.6), (8, 8), pv.image('b04_patch'), parea, name='b04_patch', loc=(CHALK[0], 0.1, 0))
    ck = W.MeshB()
    ck.push(CHALK[0], CHALK[1], h(CHALK[0], CHALK[1]) + 0.014, rot=24)
    # Stufe C1: ein gezeichnetes Kreidestueck (Bruchkante, abgeschriebenes Ende, Korn) statt eines leuchtenden Stabs
    # stage C1: a drawn piece of chalk (fracture, worn end, grain) instead of a glowing rod
    # Stufe C2: Korn, ausgebrochene Kanten, muschelige Bruchflaeche (verdan_chalk) / stage C2: grain, chipped edges, conchoidal fracture
    from ... import verdan_chalk as VC
    VC.chalk_stick(ck, np.random.default_rng(4), 0.1, 0.0125, A.cmix('chalk', 'white', 0.6), mat=1, emit=0.28)
    ck.pop()
    chalk = ck.build(s, 'b04_chalk', [mats[0], W.arch_mat(s, tex=VC.grain_image('b04_chalk_grain', 9), name='b04_chalk_grain')], ink=0.6, cam=(CHALK[0] + 0.2, CHALK[1] - 0.8, 0.3))
    rest = Vector((CHALK[0], CHALK[1], h(CHALK[0], CHALK[1]) + 0.014))

    # ----- der Junge / the boy -----
    boy = PE.person(s, 'boy', loc=(CHILD[0], CHILD[1], h(CHILD[0], CHILD[1])), rot=-56, pieces=['fig_civil_boy_body', 'fig_civil_boy_head'], crease_k=1.4,
                    colours={'top': c('olive600', 'dust300', 0.3), 'bottom': c('timber600', 'ink700', 0.3)})
    # er greift mit der linken Hand (zur Kamera hin); die Posen sind fuer rechts geschrieben und werden gespiegelt.
    # Die Hand auf die Kreide stellen: der Standpunkt rutscht mit, Schulter, Ellbogen und Ruecken werden nachgestellt
    # he reaches with the left hand (towards the camera); the poses are written for the right and get mirrored.
    # Put the hand onto the chalk: the standing point slides along, shoulder, elbow and back are nudged
    REACH, e1 = PE.reach(boy, PP.mirror(PP.CROUCH_REACH), rest + Vector((0.0, 0.0, 0.03)), mark='gripL', side='L', slide=True)
    GRASP = {**REACH, **F.expand({'fingersL': 'grip'}), 'handL': [18, 0, -50]}
    LIFT, e2 = PE.reach(boy, GRASP, rest + Vector((0.03, -0.01, 0.12)), mark='gripL', side='L', lean=False)
    START = {**REACH, 'root': [18, 0, 0], 'spine': [14, 0, 4], 'chest': [10, 0, 6], 'neck': [0, 0, 6], 'head': [12, 0, 10], 'armL': [48, 8, 20], 'elbowL': [70], 'handL': [10, 0, 0],
             **F.expand({'fingersL': 'relaxed'})}
    # aufsehen: der Oberkoerper richtet sich auf, das Gesicht dreht sich ins Licht / looking up: the trunk straightens, the face turns into the light
    UP = {**START, 'root': [8, 0, 0], 'spine': [4, 0, 6], 'chest': [-14, 0, 8], 'neck': [2, 0, -4], 'head': [-11, 3, -10], 'clavL': [30, 0], 'clavR': [30, 0],
          'armL': [36, 4, 10], 'elbowL': [24], 'handL': [10, 0, 0], 'armR': [38, 4, 10], 'elbowR': [28], 'handR': [10, 0, 0], **F.expand({'fingersR': 'relaxed'})}
    boy.track([(0.0, START), (0.4, START), (1.05, UP, L.ease_io), (1.7, UP), (CUT + 0.3, REACH, L.ease_io), (CUT + 0.75, GRASP, L.ease_io), (CUT + 0.95, GRASP),
               (CUT + 1.5, LIFT, L.ease_io), (DUR, LIFT)])
    boy.layer(PO.breathe(0.8, rate=0.4))
    boy.face_setup('fig_civil_boy_head', FACES)
    boy.face([(0.0, FACES[1], 0.0), (0.5, FACES[1], 1.0), (0.6, FACES[2], 1.0), (1.72, FACES[1], 1.0), (1.84, FACES[1], 0.0)], step=True)
    boy.update(0.0)
    print('B04 reach %.3f %.3f' % (e1, e2), flush=True)
    # Zeichnung als eigene Flaeche knapp vor der Mauer / the drawing as its own face just in front of the wall
    dw = W.MeshB()
    dw.card((0.0, wy - 0.012, 1.6), 8.0, 3.2, (0.0, wy - 100.0, 1.6), (1, 1, 1), mat=0, up=(0, 0, 1))
    dw.build(s, 'b04_drawing', [W.sprite_mat('b04_drawing', tex=wimg)], weld=False, shadow=False)
    # ferne Ruinen / far ruins
    far = W.MeshB()
    for (x, y, lnn, fl_, rt) in ((-40, 40, 30, 4, 8), (24, 54, 40, 5, -6), (-14, 90, 60, 6, 4), (70, 110, 70, 6, -10), (-90, 130, 80, 5, 12), (10, 190, 120, 7, 0)):
        far.push(x, y, -0.5, rot=rt, scale=1.0 + y / 220.0)
        P.ruin_wall(far, R, lnn, fl_, c('mud700', 'smoke700', 0.5), damage=0.55, thick=1.2)
        far.pop()
    for i in range(8):
        x, y = float(R.uniform(-40, 40)), float(R.uniform(16, 70))
        far.push(x, y, 0.0, scale=1.0 + y / 90.0)
        P.dead_tree(far, R, h=float(R.uniform(4, 7)))
        far.pop()
    far.build(s, 'b04_far', mats, ink=1.0, cam=tuple(cam0), ink_max=140)

    # ----- Licht, Rauch, Asche / light, smoke, ash -----
    AT.shafts(s, [((CHALK[0] - 5.4, 0.7, 7.5), (CHALK[0] + 0.1, 0.1, 0.0), 0.9, 1.8), ((CHALK[0] - 5.0, 1.2, 7.5), (CHALK[0] + 0.7, 0.5, 0.0), 0.5, 1.0)], c('dust300', 'paper50', 0.5),
              alpha=0.2)
    smoke_atlas = AT.puff_atlas('b04_smoke', (3, 8, 14, 21), c('ash600', 'scorch900', 0.3), c('smoke400', 'ash600', 0.4), size=(256, 192), n=8, flat_base=False, soft=3.0)
    wisps = []
    for k, (x, y, sz, rise, wind) in enumerate(((-3.0, 2.0, (0.1, 1.1), 5.0, (1.6, 0.2)), (3.2, 2.2, (0.1, 0.9), 4.5, (1.3, 0.3)), (-16.0, 34.0, (1.5, 9.0), 40.0, (16.0, 0.0)),
                                                 (22.0, 60.0, (2.5, 14.0), 60.0, (24.0, 0.0)))):
        tr = AT.Trail(s, 'wisp%d' % k, smoke_atlas, n=14 if k < 2 else 22, size=sz, wind=wind, rise=rise, life=9.0 if k < 2 else 40.0, alpha=0.5 if k < 2 else 0.9, seed=3 + k,
                      fade=1.0, keep=0.4)
        tr.origin = np.array([x, y, 0.2])
        wisps.append(tr)
    ash = AT.Particles(s, 'ash', 320, ((-5, -5.5, 0), (6, 6, 5.5)), (0.25, -0.05, -0.45), (0.006, 0.02), c('smoke300', 'ash600', 0.45), mode='flake', seed=5, sway=0.3, alpha=0.9, shape='disc')
    ash2 = AT.Particles(s, 'ash2', 120, ((-5, -5.5, 0), (6, 6, 5.5)), (0.25, -0.05, -0.4), (0.006, 0.016), c('scorch900', 'ash600', 0.3), mode='flake', seed=8, sway=0.3, alpha=0.9, shape='disc')
    sky, spec = B03.war_sky(s, (0.0, 0.0, 0.0), name='sky_b04')
    AT.sky_tint(sky, (0.8, 0.82, 0.86))
    W.haze(s, c('smoke400', 'dust300', 0.4), start=6.0, dist=70.0, amount=0.9, hfloor=0.7, hscale=40.0, ink=0.8)

    boy.update(CUT + 0.75)
    grip0 = boy.world('gripL').copy()
    boy.update(0.0)
    A.rim_units(s, d, c('dust300', 'paper50', 0.4), width=0.28, amount=0.8)
    # Kreidestaub an den Fingern nach dem Griff, Koerner fallen beim Anheben / chalk dust on the fingers after the grasp, grains fall when lifting
    dust = VC.Dust(s, 'b04_dust', A.cmix('chalk', 'paper50', 0.3), [('bone:index2L', (0.0, 0.0, 0.0), 0.007, 0.8), ('bone:middle2L', (0.0, 0.0, 0.0), 0.008, 0.75),
                                                                    ('bone:ring2L', (0.0, 0.0, 0.0), 0.006, 0.6), ('bone:thumb3L', (0.0, 0.0, 0.0), 0.007, 0.8),
                                                                    ('bone:index3L', (0.0, 0.0, 0.0), 0.005, 0.7), ('tipL', (0.0, 0.0, 0.0), 0.006, 0.8)],
                   t_on=CUT + 0.85, t_fall=CUT + 1.0, seed=5)

    def update(t):
        if t < CUT:
            u = L.clamp(t / CUT)
            p = 0.25 * u + 0.75 * L.ease_io(u)
            s.cam.data.lens = 40
            s.look(cam0.lerp(cam1, p), look0.lerp(look1, p))
        else:
            p = L.ease_out(L.seg(t, CUT, DUR))
            s.cam.data.lens = 66
            s.look(cam2.lerp(cam3, p), look2.lerp(look3, p))
        W.clock(t)
        boy.update(t)
        # die Kreide liegt, bis sich die Finger schliessen; dann geht sie mit dem Griff / the chalk lies until the fingers close; then it goes with the grip
        L.hide(patch, t < CUT)
        if t > CUT + 0.75:
            chalk.location = boy.world('gripL') - grip0
        else:
            chalk.location = (0, 0, 0)
        dust.update(t, boy, s.cam.location, lambda: rest + chalk.location)
        for tr in wisps:
            tr.update(t + 10.0)
        ash.update(t)
        ash2.update(t)
    s.on(update)
    return s
