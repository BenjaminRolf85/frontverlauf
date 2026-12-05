"""
F01 (116-120 s): "Verbuendete werden Rivalen." Die fuenf Gesichter fuer die Comicfelder: je Anfuehrer eine Nahaufnahme
des Filmkopfs in der Zeichnung 'order' (der Befehl im Zorn: Brauen tief, Zornesfalten, Mund offen) im Licht und in den
Farben seiner Heimat, von unten gesehen, der Kopf zur Bildmitte gedreht. FV_F01 waehlt den Anfuehrer; act6.py setzt die
fuenf Bilder als diagonale Felder mit Tuscherahmen und Speedlines zusammen und laesst sie auf die Takte einschlagen.
F01 (116-120 s): "Allies become rivals." The five faces for the comic panels: per leader a close-up of the film head in
the 'order' drawing (the order given in anger: brows low, frown lines, mouth open) in the light and colours of the
homeland, seen from below, the head turned towards the frame's centre. FV_F01 picks the leader; act6.py assembles the
five pictures as diagonal panels with ink frames and speed lines and slams them in on the beats.

Hochformat 1200 x 1500 (ein Feld ist schmal und hoch); zwei Zeichnungen je Gesicht (0 s: 'narrow', 0,5 s: 'order') fuer
den harten Wechsel im Feld. / portrait 1200 x 1500 (a panel is narrow and tall); two drawings per face (0 s: 'narrow',
0.5 s: 'order') for the hard change inside the panel.
"""
import os

from mathutils import Vector

from ... import anime as A
from ... import korvat as K
from ... import leaders as LD
from ... import lib as L
from ... import poses as P

WHO = os.environ.get('FV_F01', 'korvat')
DUR = 1.0
lin = LD.lin
# je Anfuehrer: Lichtbaender, Sonne (Azimut, Hoehe), Himmelsverlauf, Dunst / Randlicht / Bodenlicht, Kamera (Abstand,
# Azimut, Hoehe), Kopfdrehung, Blickhoehe
# per leader: light bands, sun (azimuth, elevation), sky gradient, haze / rim / bounce, camera (distance, azimuth,
# height), head turn, aim height
SPEC = {
    'korvat': dict(
        bands=(A.lin(A.cmix('skyMid', 'sky700', 0.3) * 0.42 + A.cmix('sunDusk', 'paper100', 0.5) * 0.58), A.lin(A.cmix('sunDusk', 'skyMid', 0.32)), A.lin(A.cmix('paper50', 'sunDusk', 0.35))),
        sun=(146.0, 20.0), sky=[(-1, lin('korvatRed', 'sky800', 0.35)), (-0.1, lin('korvatRed', 'sunDusk', 0.25)), (0.1, lin('sunDusk', 'yellow400', 0.3)), (0.45, lin('korvatRed', 'sunDusk', 0.35)), (1, lin('red700', 'sky800', 0.3))],
        fin=(lin('hazeDusk', 'sunDusk', 0.25), lin('flash100', 'sunDusk', 0.4), lin('sunDusk', 'steppe300', 0.5)), cam=(1.2, -16.0, -0.2), turn=-20.0, aim=-0.02, rim=0.3),
    'dravon': dict(
        bands=(lin('dravonAnthracite', 'sky700', 0.35, 1.75), lin('rock400', 'dravonGold', 0.2, 0.98), lin('paper50', 'dravonGold', 0.3)),
        sun=(128.0, 18.0), sky=[(-1, lin('dravonBlack')), (-0.1, lin('dravonBlack', 'dravonAnthracite', 0.5)), (0.1, lin('dravonGold', 'dravonAnthracite', 0.35)), (0.4, lin('dravonAnthracite', 'dravonGold', 0.25)), (1, lin('ink900'))],
        fin=(lin('dravonAnthracite', 'dravonGold', 0.18), lin('paper50', 'dravonGold', 0.35), lin('dravonGold', 'dravonAnthracite', 0.4)), cam=(1.22, 12.0, -0.2), turn=16.0, aim=-0.05, rim=0.5),
    'velkar': dict(
        bands=(lin('sky700', 'velkarTealDeep', 0.4, 1.35), lin('velkarIce', 'paper100', 0.3, 0.96), lin('velkarFrost', 'paper50', 0.35)),
        sun=(140.0, 22.0), sky=[(-1, lin('sky800', 'velkarTealDeep', 0.3, 0.7)), (-0.1, lin('velkarTealDeep', 'sky800', 0.35)), (0.1, lin('velkarTeal', 'velkarTealDeep', 0.45)), (0.45, lin('velkarTealDeep', 'velkarGreen', 0.3)), (1, lin('sky800', 'ink900', 0.4))],
        fin=(lin('velkarTealDeep', 'velkarFrost', 0.3), lin('velkarFrost', 'velkarGreen', 0.3), lin('velkarTeal', 'velkarFrost', 0.4)), cam=(1.34, -6.0, -0.22), turn=-8.0, aim=-0.02, rim=0.34),
    'alvenia': dict(
        bands=(lin('alveniaBlue', 'paper50', 0.5, 0.86), lin('paper50', 'alveniaGoldLight', 0.16, 0.96), lin('white', 'alveniaBeam', 0.3)),
        sun=(208.0, 34.0), sky=[(-1, lin('alveniaRoyal', 'alveniaBlue', 0.5)), (-0.1, lin('alveniaBlue', 'white', 0.25)), (0.1, lin('alveniaBeam', 'white', 0.3)), (0.4, lin('alveniaBlue', 'alveniaBeam', 0.3)), (1, lin('alveniaRoyal', 'alveniaBlue', 0.3))],
        fin=(lin('alveniaBeam', 'white', 0.4), lin('white', 'alveniaBeam', 0.4), lin('alveniaGoldLight', 'white', 0.4)), cam=(1.3, 14.0, -0.2), turn=18.0, aim=0.0, rim=0.3),
    'meridon': dict(
        bands=(lin('sky700', 'paper200', 0.6, 0.98), lin('paper100', 'meridonOrange', 0.3, 0.98), lin('paper50', 'yellow400', 0.2)),
        sun=(232.0, 16.0), sky=[(-1, lin('meridonTeal', 'sky800', 0.55)), (-0.1, lin('meridonTeal', 'sky700', 0.3)), (0.1, lin('meridonOrange', 'yellow400', 0.3)), (0.4, lin('meridonTeal', 'meridonOrange', 0.4)), (1, lin('meridonTeal', 'sky800', 0.5))],
        fin=(lin('meridonOrange', 'paper100', 0.4), lin('yellow400', 'paper50', 0.35), lin('meridonOrange', 'yellow400', 0.4)), cam=(1.5, 18.0, -0.24), turn=22.0, aim=0.02, rim=0.36),
}


def build():
    sp = LD.LEADERS[WHO]
    q = SPEC[WHO]
    # Hochformat: 800 x 1000 Bezugspunkte (x 1,5 in der Filmstufe) / portrait: 800 x 1000 reference pixels
    s = L.Shot(DUR, w=800, h=1000)
    sdir = LD.light(s, *q['bands'], *q['sun'])
    L.sky(s, q['sky'])
    # Befehl: Brust heraus, Kinn vor, der Kopf zur Bildmitte gedreht und leicht geneigt
    # the order: chest out, chin forward, the head turned towards the frame's centre and tilted a little
    t = q['turn']
    pose = {**P.STAND, 'spine': [-3, 0, t * 0.15], 'chest': [-7, 0, t * 0.25], 'neck': [6, t * 0.12, t * 0.3], 'head': [7, -t * 0.2, t * 0.45]}
    faces = dict(sp['faces'])
    faces['order'] = sp['faces']['neutral'] + '-order'
    spf = {**sp, 'faces': faces}
    fig = LD.make(s, WHO, rot=0.0, pose=pose)
    fig.layer(P.breathe(0.5, phase=0.3))
    LD.face_keys(fig, spf, [(0.0, 'narrow', 1.0), (0.38, 'narrow', 1.0), (0.42, 'order', 1.0)], step=True)
    fig.update(0.0)
    e = fig.world('eyes')
    d, az, hgt = q['cam']
    cam0 = LD.camera(s, e + Vector((0, 0, q['aim'])), d, az, hgt, 85)
    LD.finish(s, sdir, q['fin'][0], q['fin'][1], q['fin'][2], rim_width=q['rim'])
    halos = None
    if WHO == 'velkar':
        halos = LD.Halos(s, fig, sp['head'], lin('velkarGreen', 'velkarFrost', 0.35))
        LD.glow(fig, sp['head'], 1.0)
        halos.update(1.0)

    @s.on
    def update(tt):
        fig.update(tt)
        ee = fig.world('eyes')
        s.look(cam0, ee + Vector((0, 0, q['aim'])))
        if halos:
            halos.update(1.0)
    update(0.0)
    return s
