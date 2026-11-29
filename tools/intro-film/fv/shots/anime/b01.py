"""
B01 (19-23 s): Nacht, Kaelte. Vor dem geschlossenen Tor der Bank steht eine Menge; das Bronzetor ist vergittert und mit
einer Kette verschlossen, Zettel kleben an den Saeulen, die Laterne ist erloschen, Atem steht in der Luft, es schneit
duenn. Kamera: Halbtotale von hinten ueber die Menge, langsamer Schwenk vom dunklen Giebel hinab auf das Tor.
B01 (19-23 s): night, cold. A crowd stands at the bank's shut gate; the bronze gate is barred and chained, notices
stick to the columns, the street lamp is dead, breath hangs in the air, thin snow falls. Camera: medium wide from
behind over the crowd, a slow tilt from the dark pediment down to the gate.

Die Menge sind Figuren aus dem Figuren-Baukasten (fv/people.py): vorn bewegliche Figuren von hinten (eine Mutter mit
Kind, das sich umsieht, ein alter Mann am Stock, erhobene Faeuste), auf der Treppe gebackene Kopien in zwei
Entfernungsklassen, am Tor wird geklopft. / the crowd are figures from the character kit (fv/people.py): movable figures
from behind in front (a mother with a child that looks back, an old man with a stick, raised fists), baked copies in two
distance classes on the stairs, knocking at the gate.
"""
import math
import os

import numpy as np

from ... import anime as A
from ... import arch as AR
from ... import atmo as AT
from ... import figure as F
from ... import lib as L
from ... import people as PE
from ... import poses_people as PP
from ... import props as P
from ... import scenery as S
from ... import world as W

DUR = 4.0
CAM = (2.2, -58.6, 1.85)
PITCH = (36.0, 10.5)
AZ = (-3.5, -4.5)
SKY_SCALE = float(os.environ.get('FV_SKY', '1.0'))


def cold_sky(s, centre, name='sky_b01'):
    c = A.cmix
    w = int(3072 * SKY_SCALE)
    bands = [
        {'el': 26.0, 'az': (-60, 60), 'n': 7, 'len': (30, 70), 'thick': (3.0, 7.0), 'jitter': 5.0, 'seed': 4, 'rim': 0.0,
         'cols': (c('sky900', 'ink900', 0.6), c('sky900', 'sky800', 0.5), c('sky900', 'sky800', 0.5)), 'split': 0.25},
        {'el': 46.0, 'az': (-60, 60), 'n': 6, 'len': (36, 80), 'thick': (5.0, 10.0), 'jitter': 6.0, 'seed': 9, 'rim': 0.0,
         'cols': (c('sky900', 'ink900', 0.75), c('sky900', 'sky800', 0.3), c('sky900', 'sky800', 0.3)), 'split': 0.3},
    ]
    # ein fahler Riss in der Wolkendecke links oben: von dort kommt das Mondlicht / a pale rift in the cloud deck upper left: the moonlight comes from there
    return AT.sky(s, name, centre, radius=3000.0, bands=bands, w=w, h=int(w * 0.8), az=(-62.0, 62.0), el=(-6.0, 66.0), sun=(-34.0, 50.0),
                  grad=[(-6, c('sky800', 'sky700', 0.4)), (4, c('sky800', 'sky900', 0.3)), (20, c('sky900', 'sky800', 0.4)), (45, c('sky900', 'ink900', 0.35)),
                        (66, c('ink900', 'sky900', 0.4))], seed=7, glow=(c('sky700', 'moon300', 0.25), c('moon300', 'sky700', 0.35)),
                  clouds=[{'at': (-20, 34.0), 'w': 70, 'h': 16.0, 'size': 6.0, 'tone': 0.6}, {'at': (30, 22.0), 'w': 70, 'h': 14.0, 'size': 6.0, 'tone': 0.5},
                          {'at': (-36, 54.0), 'w': 50, 'h': 14.0, 'size': 6.0, 'tone': 0.9}],
                  cloud_cols=(c('sky900', 'ink900', 0.6), c('sky900', 'sky800', 0.35), c('sky800', 'sky700', 0.3), c('sky700', 'moon300', 0.3)))


def aim(pos, az, el, dist=60.0):
    a, e = math.radians(az), math.radians(el)
    return (pos[0] + math.sin(a) * math.cos(e) * dist, pos[1] + math.cos(a) * math.cos(e) * dist, pos[2] + math.sin(e) * dist)


def build():
    s = L.Shot(DUR)
    c = A.cmix
    R = np.random.default_rng(23)
    s.cam.data.lens = 27
    s.cam.data.clip_start, s.cam.data.clip_end = 0.3, 8000.0
    s.look(CAM, aim(CAM, AZ[0], PITCH[0]))
    # Mondlicht von links vorn oben / moonlight from the upper front left
    rot, d = A.sun_rot(-146.0, 40.0)
    s.sunlight(rot=tuple(rot))
    # feine Schatten: die Schlagschatten der Menge fallen dicht vor der Kamera auf die Stufen / fine shadows: the crowd's cast shadows fall on the steps right before the camera
    s.sun.data.shadow_maximum_resolution = 0.03
    s.sun.data.shadow_filter_radius = 1.0
    s.sc.eevee.shadow_resolution_scale = 1.0
    s.toon.set_light(A.lin(c('sky800', 'sky900', 0.35)), A.lin(c('sky700', 'skyNight', 0.3)), A.lin(c('moon300', 'paper50', 0.2)))
    s.toon.t1.default_value, s.toon.t2.default_value = 0.08, 0.4
    pal = AR.meridon_palette()
    mats = S.facade_mats(s, glass=c('sky900', 'sky800', 0.35))
    cam = CAM

    # ----- die Bank, alles erloschen / the bank, everything dead -----
    mb = W.MeshB()
    mb.off = -10.0
    b = AR.bank(mb, pal, lit=0.0, gate='shut', flutes=True)
    base, gy, py = b['base'], b['gate'][1], b['portico']
    mb.push(0.0, gy - 1.72, base)
    g = P.bank_gate(mb)
    P.chain(mb, g['chain'], r=0.15, link=0.4)
    # Vorhaengeschloss / padlock
    lx, ly, lz = g['lock']
    mb.box(lx - 0.34, ly - 0.14, lz - 0.2, lx + 0.34, ly + 0.14, lz + 0.42, A.cmix('goldDark', 'smoke700', 0.5), bottom=True)
    mb.tube((lx - 0.2, ly, lz + 0.42), (lx - 0.2, ly, lz + 0.72), 0.05, A.cmix('smoke700', 'ink700', 0.3), n=5)
    mb.tube((lx + 0.2, ly, lz + 0.42), (lx + 0.2, ly, lz + 0.72), 0.05, A.cmix('smoke700', 'ink700', 0.3), n=5)
    mb.pop()
    # Zettel an Saeulen und Tor / notices on the columns and the gate
    paper = A.cmix('paper50', 'sky700', 0.35)
    for (x, z, w, hh, tilt) in ((-9.6, base + 2.4, 0.55, 0.75, 4), (-3.2, base + 2.0, 0.5, 0.7, -5), (3.2, base + 2.6, 0.6, 0.8, 3), (9.6, base + 2.2, 0.5, 0.7, -3),
                                (-16.0, base + 2.5, 0.55, 0.75, 6), (16.0, base + 2.1, 0.5, 0.7, -6), (3.2, base + 3.6, 0.5, 0.65, -8), (-9.6, base + 3.4, 0.45, 0.6, 7)):
        mb.push(x, py - 1.52, z, rot=0)
        t = math.radians(tilt)
        q = [(-w / 2 * math.cos(t), 0, -w / 2 * math.sin(t)), (w / 2 * math.cos(t), 0, w / 2 * math.sin(t)),
             (w / 2 * math.cos(t) - hh * math.sin(t), 0, w / 2 * math.sin(t) + hh * math.cos(t)), (-w / 2 * math.cos(t) - hh * math.sin(t), 0, -w / 2 * math.sin(t) + hh * math.cos(t))]
        mb.face(q, paper)
        for k in range(4):
            u0, u1 = 0.15, 0.85 - 0.2 * (k % 2)
            v = 0.25 + k * 0.16
            ln = [((-w / 2 + w * u) * math.cos(t) - hh * v * math.sin(t), -0.03, (-w / 2 + w * u) * math.sin(t) + hh * v * math.cos(t)) for u in (u0, u1)]
            mb.tube(ln[0], ln[1], 0.022, A.cmix('ink700', 'sky800', 0.3), n=4)
        mb.pop()
    mb.build(s, 'bank', mats, ink=1.5, cam=cam)

    # ----- Platz: Pflaster, Reif, verstreute Zettel / the square: paving, frost, scattered papers -----
    area = (-70.0, -110.0, 70.0, -40.0)
    cv = S.Canvas(area, 3072, c('rock600', 'sky800', 0.45))
    joint, frost = c('ink700', 'sky900', 0.4), c('moon300', 'sky700', 0.55)
    for x in np.arange(-70, 70, 2.4):
        cv.rect(x, -110, x + 0.12, -40, joint, 0.7)
    for y in np.arange(-110, -40, 2.4):
        cv.rect(-70, y, 70, y + 0.12, joint, 0.7)
    cv.wash(frost, 0.5, 5.0, 3, thr=0.6)
    cv.wash(c('sky900', 'ink900', 0.3), 0.45, 9.0, 8, thr=0.62)
    for _ in range(46):
        x, y = float(R.uniform(-22, 26)), float(R.uniform(-80, -56))
        a = float(R.uniform(0, 3.14))
        cv.line((x, y), (x + 0.5 * math.cos(a), y + 0.5 * math.sin(a)), 0.36, A.cmix('paper50', 'sky700', 0.4), 0.9)
    S.ground(s, lambda x, y: 0.0, (140.0, 70.0), (4, 4), cv.image('b01_ground'), area, name='b01_ground', loc=(0.0, -75.0, 0))

    # ----- erloschene Laternen / dead street lamps -----
    lamps = W.MeshB()
    for (x, y, tilt) in ((-1.3, -52.0, 0.2), (11.5, -51.6, -0.1)):
        lamps.push(x, y, max(0.0, base * (10 - math.floor((py - 3 - y) / 1.15)) / 10))
        P.dead_lamp(lamps, pal, h=5.6, arm=1.3 if x < 0 else -1.3, tilt=tilt)
        lamps.pop()
    lamps.build(s, 'lamps', mats, ink=1.6, cam=cam)

    # ----- die Menge / the crowd -----
    nst = 10

    def floor(y):
        """Hoehe der Freitreppe bei y / height of the stairs at y"""
        y0 = py - 3
        # Stufe i reicht von y0 - (i + 1) * 1.15 bis y0 - i * 1.15 und ist base * (nst - i) / nst hoch / step i spans y0 - (i + 1) * 1.15 to y0 - i * 1.15 and is base * (nst - i) / nst high
        return base if y > y0 else max(0.0, base * (nst - math.floor((y0 - y) / 1.15)) / nst)

    tok = A.cmix
    coats = [tok('ink800', 'sky800', 0.35), tok('ink700', 'smoke700', 0.3), tok('olive900', 'smoke700', 0.35), tok('timber600', 'ink800', 0.65), tok('char800', 'sky900', 0.3),
             tok('rust600', 'ink800', 0.7), tok('sky900', 'ink700', 0.4)]
    skirts = [tok('sky900', 'ink700', 0.4), tok('ink800', 'timber600', 0.25), tok('olive900', 'ink700', 0.4)]
    warm = [tok('red700', 'ink700', 0.3), tok('rust600', 'red700', 0.4), tok('brass400', 'timber600', 0.5)]
    kinds = ['clerk'] * 4 + ['worker'] * 3 + ['porter'] * 4 + ['citizen'] * 4 + ['mother'] * 3 + ['matron'] * 3 + ['gent'] * 2 + ['oldman'] * 2 + ['boy', 'girl']
    hairs = [tok('ink800', 'timber600', 0.3), tok('timber600', 'ink700', 0.3), tok('smoke400', 'paper200', 0.3), tok('rust600', 'timber600', 0.5), tok('sand300', 'timber600', 0.45)]
    waits = [('STAND', PP.STAND), ('COLD', PP.WAIT_COLD), ('ARMS', PP.WAIT_ARMS), ('CRANE', PP.WAIT_CRANE), ('BOWED', PP.WAIT_BOWED)]
    crowd = PE.Crowd(s, CAM, near=9.0, mid=19.0, full=5.0, mid_lod=0.32, far_ratio=0.3, mid_shadow=13.0)
    heads = []

    def colours(who, i):
        c = {'top': coats[i % len(coats)], 'bottom': coats[(i * 3 + 2) % len(coats)], 'hat': coats[(i * 5 + 1) % len(coats)], 'hair': hairs[(i * 7 + 3) % len(hairs)]}
        if who in ('porter', 'citizen'):
            c['second'] = warm[i % 3] if i % 3 == 0 else coats[(i + 4) % len(coats)]
        if who in ('mother', 'girl', 'matron'):
            c = {'top': coats[(i + 3) % len(coats)], 'bottom': skirts[i % 3], 'hat': warm[i % 3] if i % 2 else coats[i % len(coats)], 'second': tok('paper200', 'sky700', 0.35), 'hair': hairs[(i * 7 + 3) % len(hairs)]}
        if who in ('girl', 'boy'):
            c.pop('hair')
        if who == 'matron':
            c.pop('hat')
            c['bottom'] = warm[i % 3] if i % 4 == 0 else skirts[i % 3]
        if who == 'oldman':
            c['second'] = warm[i % 3]
        return c

    def put(who, x, y, rot, pose, key, i, layers=None, hk=1.0, live=None, idle=1.0):
        h = PE.CAST[who][1] * hk
        crowd.add(who, (x, y, floor(y)), rot=rot, pose=pose, key=key, height=h, colours=colours(who, i), layers=layers, live=live, idle=idle)
        heads.append((x, y - 0.22, floor(y) + h * 0.9))

    # vorn auf dem Platz und den ersten Stufen: Ruecken dicht vor der Kamera / in front on the square and the first steps: backs close to the camera
    front = [('clerk', 0.5, -55.6, 176, PP.WAIT_COLD, 'COLD', []), ('worker', 5.6, -54.6, 188, PP.FIST, 'FIST', [PP.pump(1.3, 1.0, 0.2)]), ('mother', 1.3, -51.5, 186, PP.MOTHER, 'MOTHER', []),
             ('girl', 0.7, -51.45, 160, PP.CHILD_HELD, 'HELD', []), ('oldman', 6.6, -53.6, 196, PP.STICK, 'STICK', []), ('gent', -3.4, -55.0, 190, PP.WAIT_ARMS, 'ARMS', []),
             ('worker', 3.4, -52.6, 176, PP.CALL, 'CALL', []), ('clerk', 8.6, -55.0, 200, PP.STAND, 'STAND', []), ('mother', 3.4, -55.6, 184, PP.WAIT_BOWED, 'BOWED', []),
             ('boy', 6.6, -54.9, 190, PP.LOOK_UP, 'UP', [])]
    for i, (who, x, y, rot, pose, key, layers) in enumerate(front):
        put(who, x, y, rot, pose, key, i + 2, layers, live=True)
    taken = [(f[1], f[2]) for f in front]
    n = 0
    for i in range(2400):
        x = float(R.normal(0.5, 7.6))
        y = float(R.uniform(-52.2, gy - 0.4))
        if abs(x) > 22 or (y < -47 and abs(x - 1.5) > 10) or (abs(x + 1.3) < 0.8 and abs(y + 52.0) < 0.9):
            continue
        # nicht in einer Saeule, nicht in der Nische neben dem Tor / not inside a column, not inside the wall beside the gate
        if abs(y - py) < 2.4 and min(abs(x - (-31 + 2.2 + k * (62 - 4.4) / 9)) for k in range(10)) < 2.3:
            continue
        if y > gy - 2.0 and abs(x) > 4.9:
            continue
        # Stufenkante meiden, Abstand halten / keep off the step edges, keep a distance
        if y < py - 3 and ((py - 3 - y) % 1.15) < 0.3:
            continue
        if min((x - a) ** 2 + (y - b_) ** 2 for a, b_ in taken) < 0.62 ** 2:
            continue
        # freie Sicht von der Kamera auf Mutter und Kind / a clear view from the camera to mother and child
        if y < -50.6 and abs(x - (1.0 + (y + 51.5) * -0.17)) < 1.25:
            continue
        taken.append((x, y))
        who = kinds[int(R.integers(0, len(kinds)))]
        at_gate = y > gy - 3.2
        u = float(R.random())
        rot = 180.0 + math.degrees(math.atan2(x - 0.0, (gy + 6.0) - y)) * 0.6 + float(R.normal(0, 9))
        layers = []
        if at_gate and who not in ('girl', 'boy', 'oldman', 'matron'):
            key, pose = ('KNOCK', PP.KNOCK) if u < 0.6 else ('FIST', PP.FIST)
            layers = [PP.knock(1.6 + R.random(), 1.0, float(R.random()))] if key == 'KNOCK' else [PP.pump(1.2 + 0.5 * R.random(), 1.0, float(R.random()))]
        elif u < 0.12 and who in ('clerk', 'worker', 'porter'):
            key, pose = 'FIST', PP.FIST
            layers = [PP.pump(1.1 + 0.5 * R.random(), 1.0, float(R.random()))]
        elif u < 0.17 and who in ('clerk', 'worker', 'mother', 'citizen'):
            key, pose = 'CALL', PP.CALL
        elif who == 'oldman':
            key, pose = 'STICK', PP.STICK
        else:
            key, pose = waits[int(R.integers(0, len(waits)))]
        put(who, x, y, rot, pose, key, n, layers, hk=float(R.uniform(0.95, 1.05)), live=True if (at_gate and key == 'KNOCK' and n % 2 == 0) else None)
        n += 1
        if n >= 270:
            break
    crowd.build()
    # das Maedchen sieht sich um: der Kopf dreht sich zur Kamera / the girl looks back: the head turns to the camera
    girl = crowd.figure(3)
    girl.track([(0.0, PP.CHILD_HELD), (1.5, PP.CHILD_HELD), (2.5, {**PP.CHILD_HELD, 'chest': [-4, 0, -30], 'neck': [-2, 0, -40], 'head': [-2, 0, -62]}, L.ease_io)])
    A.rim_units(s, d, c('moon300', 'sky700', 0.4), width=0.22, amount=0.8)
    breath = AT.Particles(s, 'breath', min(110, len(heads)), ((0, 0, 0), (1, 1, 1)), (0.1, -0.04, 0.26), (0.08, 0.17), c('moon300', 'paper50', 0.35), mode='puff', seed=3, alpha=0.42,
                          sway=0.25, life=2.6, origins=heads[:110])
    snow = AT.Particles(s, 'snow', 900, ((-24, -58, 0), (28, -30, 34)), (0.5, -0.2, -1.4), (0.016, 0.04), c('moon300', 'paper50', 0.7), mode='flake', seed=5, alpha=0.95, sway=0.5, shape='disc')
    snow2 = AT.Particles(s, 'snow2', 60, ((-3, -58.2, 0.6), (7, -55.5, 4.2)), (0.4, -0.1, -1.1), (0.012, 0.022), c('moon300', 'paper50', 0.6), mode='flake', seed=9, alpha=0.75, sway=0.3, shape='disc')

    cold_sky(s, (CAM[0], CAM[1], 0.0))
    W.haze(s, c('sky700', 'skyNight', 0.3), start=3.0, dist=36.0, amount=0.5, hfloor=0.8, hscale=60.0, ink=0.4)

    def update(t):
        u = L.clamp(t / DUR)
        p = 0.35 * u + 0.65 * L.ease_io(u)
        s.look(CAM, aim(CAM, L.lerp(AZ[0], AZ[1], p), L.lerp(PITCH[0], PITCH[1], p)))
        W.clock(t)
        crowd.update(t)
        breath.update(t)
        snow.update(t)
        snow2.update(t)
    s.on(update)
    return s
