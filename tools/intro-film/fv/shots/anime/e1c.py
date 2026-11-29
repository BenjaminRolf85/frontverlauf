"""
Anime-Schnitt E1c (1 s): Gross. Die Augen des Marschalls unter dem Muetzenschirm verengen sich (ueber ein gezeichnetes
Zwischenbild zur zweiten Gesichtszeichnung), dazu ein kaum merkliches Heranfahren. Gleiche Pose, gleiches Licht
wie E1b; hinter ihm der Abendhimmel.
Anime cut E1c (1 s): close-up. The marshal's eyes narrow below the cap peak (through a drawn in-between to the second
face drawing), with a barely noticeable push-in. Same pose, same light as E1b; the evening sky behind him.
"""
import math
import os

from mathutils import Vector

from ... import anime as A
from ... import korvat as K
from ... import lib as L
from ... import poses as P
from . import e1b

DUR = 1.0
# Kamera: Abstand von den Augen, Azimut der Blickrichtung, Hoehe gegen die Augen / camera: distance from the eyes, view azimuth, height against the eyes
CAM = (0.8, 4.0, -0.06)


def build():
    s = L.Shot(DUR)
    # Hauptlicht fuer das Gesicht weiter nach vorn gedreht / key turned further to the front for the face
    # Hauptlicht fast von vorn und hoeher: der Schatten des Muetzenschirms liegt als ruhiges Band auf der Stirn, nicht als
    # Fleck auf Schlaefe und Haar. Schattenton fuer die Nahaufnahme weniger rosa (graues Haar wurde im Schattenband rosa).
    # key almost from the front and higher: the cap peak's shadow lies as a calm band on the forehead, not as a patch on
    # temple and hair. Shadow tone for the close-up less pink (grey hair turned pink in the shadow band).
    sdir = K.lights(s, az=float(os.environ.get('FV_E1C_AZ', '168')), el=float(os.environ.get('FV_E1C_EL', '30')))
    s.toon.set_light(A.lin(A.cmix(A.cmix('skyMid', 'sky700', 0.3), A.cmix('sunDusk', 'rock400', 0.45), 0.6)),
                     A.lin(A.cmix('sunDusk', 'skyMid', 0.32)), A.lin(A.cmix('paper50', 'sunDusk', 0.35)))
    s.cam.data.lens = 85
    s.cam.data.clip_start = 0.05
    s.cam.data.clip_end = 6000
    top = K.hz(*K.M) + 0.6
    fig = e1b.marshal(s, top)
    fig.layer(P.breathe(0.6, phase=0.4))
    # Augen verengen sich ueber ein gezeichnetes Zwischenbild (zwei Bilder lang), harte Wechsel wie im Zeichentrick
    # the eyes narrow through a drawn in-between (two frames long), hard changes as in cel animation
    half = 'fig-korvat-head-narrowhalf'
    fig.face_setup('fig_korvat_head', e1b.FACES + [half])
    fig.face([(0.0, half, 0.0), (0.3, half, 1.0), (0.385, e1b.FACES[1], 1.0)], step=True)
    eyes = fig.world('eyes')
    a = math.radians(CAM[1])
    view = Vector((math.sin(a), math.cos(a), 0))
    cam0 = eyes - view * CAM[0] + Vector((0, 0, CAM[2]))
    K.sky(s, cam0)
    K.land(s, (K.M[0], K.M[1]))
    K.finish_light(s, sdir)
    # zweites Randlicht aus der tiefen Abendsonne rechts (Stufe H3): ein heller Saum an Wange, Ohr und Bartkante gibt dem
    # Gesicht Form, ohne das Schattenband (und die rosa Flecken) zurueckzuholen
    # a second rim light from the low evening sun on the right (stage H3): a light fringe on cheek, ear and moustache
    # edge models the face without bringing back the shadow band (and the pink patches)
    if os.environ.get('FV_E1C_RIM2', '1') == '1':
        import bpy
        _rot, sun_dir = A.sun_rot(K.SUN_AZ, K.SUN_EL)
        for m in bpy.data.materials:
            if m.name.startswith('inked_') and m.get('fv_rim'):
                del m['fv_rim']
        A.rim_units(s, sun_dir, A.cmix('flash100', 'sunDusk', 0.3), width=float(os.environ.get('FV_E1C_RIMW', '0.42')))

    @s.on
    def update(t):
        fig.update(t)
        p = L.ease_out(L.seg(t, 0, DUR))
        e = fig.world('eyes')
        s.look(cam0 + view * (0.05 * p), e + Vector((0, 0, -0.012)))

    update(0)
    return s
