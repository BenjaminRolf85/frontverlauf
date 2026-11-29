"""
D01 (49-52 s): "Bis zum Sternfall." Wuestennacht unter Sternen. Gross: die Augen eines alten Hirten, das Kopftuch im
Schein seines Feuers. Er sieht zu den Sternen auf; ein Licht erscheint in seinen Augen, klein, dann gross: es faellt.
Zuletzt kippt das warme Feuerlicht auf seinem Gesicht in ein kaltes violettes Weiss von oben. Kamera: gross, gehalten,
kaum merkliche Zufahrt.
D01 (49-52 s): "Until the Starfall." Desert night under the stars. Close: the eyes of an old shepherd, his headscarf
in the glow of his fire. He looks up to the stars; a light appears in his eyes, small, then large: it is falling. At
the end the warm firelight on his face turns into a cold violet white from above. Camera: close, held, a barely
noticeable push in.

Mienen hart gewechselt (gezeichnete Zeichnungen, kein Ueberblenden): Blick nach oben, Blinzeln, das Licht klein
(star), das Licht gross mit geweiteten Augen (flare). / expressions switched hard (drawn drawings, no cross-fade):
looking up, a blink, the light small (star), the light large with widened eyes (flare).
"""
import math

import numpy as np
from mathutils import Vector

from ... import anime as A
from ... import atmo as AT
from ... import figure as F
from ... import lib as L
from ... import poses as P
from ... import world as W

DUR = 3.0
PIECES = ['fig_civil_shepherd_head']
FACES = ['fig-civil-shepherd-head-up', 'fig-civil-shepherd-head-blink', 'fig-civil-shepherd-head-star', 'fig-civil-shepherd-head-flare']
T_STAR, T_FLARE, T_LIGHT = 1.2, 2.05, 2.2
LOOK_UP = {'neck': [-10, 0, 4], 'head': [-14, 2, 8], 'chest': [-3, 0, 0]}


def build():
    s = L.Shot(DUR)
    c = A.cmix
    s.cam.data.lens = 95
    s.cam.data.clip_start, s.cam.data.clip_end = 0.05, 9000.0
    # Feuer links unten (warm), Mond rechts oben (kalt) / fire low left (warm), moon high right (cold)
    key_f, df = A.sun_rot(-120.0, -4.0)
    key_v, dv = A.sun_rot(-20.0, 58.0)
    s.sunlight(rot=tuple(key_f))
    fire_l = (A.lin(c('sky900', 'ink900', 0.35)), A.lin(c('sky800', 'rust600', 0.35)), tuple(v * 1.08 for v in A.lin(c('fire400', 'sunDusk', 0.55))[:3]) + (1,))
    flash_l = (A.lin(c('xeno600', 'sky900', 0.5)), A.lin(c('zyrrViolet', 'alienMoon300', 0.55)), tuple(v * 1.15 for v in A.lin(c('alienMoon100', 'flash100', 0.5))[:3]) + (1,))
    s.toon.set_light(*fire_l)
    s.toon.t1.default_value, s.toon.t2.default_value = 0.1, 0.45
    # Nachthimmel: schmaler Ausschnitt, damit die Sterne scharf bleiben / night sky: a narrow range so the stars stay sharp
    sky, spec = AT.sky(s, 'sky_d01', (0.0, 0.0, 0.0), radius=6000.0, w=4096, h=2560, az=(-40.0, 40.0), el=(-6.0, 44.0), sun=(0.0, -30.0),
                       grad=[(-6, c('sky900', 'ink900', 0.5)), (0.0, c('sky800', 'rust600', 0.15)), (4.0, c('sky900', 'sky800', 0.5)), (16.0, c('sky900', 'ink900', 0.3)), (44.0, c('ink900', 'space900', 0.4))],
                       stars=(2600, A.hexc('starWarm'), 7, 2.0), clouds=[], cloud_cols=(A.hexc('sky900'), A.hexc('sky800'), A.hexc('sky700'), A.hexc('sky700')),
                       land=[{'el': 1.2, 'amp': 2.4, 'waves': 3, 'seed': 4, 'col': c('ink900', 'sky900', 0.4), 'rim': c('sky800', 'rust600', 0.3)}])
    fig = F.Figure(s, PIECES, loc=(0, 0, 0), rot=-24, height=1.74, crease_k=1.5, name='shepherd')
    fig.set_pose({**P.STAND, **LOOK_UP})
    fig.layer(P.breathe(0.6, phase=0.2))
    fig.face_setup('fig_civil_shepherd_head', FACES)
    fig.face([(0.0, FACES[0], 0.0), (0.52, FACES[1], 1.0), (0.64, FACES[1], 0.0), (T_STAR, FACES[2], 1.0), (T_FLARE, FACES[3], 1.0)], step=True)
    fig.update(0.0)
    eyes = fig.world('eyes')
    sky.location = (eyes.x, eyes.y, 0.0)
    cam0 = eyes + Vector((math.sin(math.radians(-18)) * 1.02, -math.cos(math.radians(-18)) * 1.02, -0.16))
    # Glut vom Feuer, Atem in der kalten Nacht / embers from the fire, breath in the cold night
    embers = AT.Particles(s, 'd01_embers', 26, ((eyes.x - 1.6, eyes.y - 0.4, eyes.z - 0.9), (eyes.x + 0.4, eyes.y + 0.9, eyes.z + 0.6)), (0.25, 0.05, 0.42), (0.006, 0.014),
                          c('fire400', 'flash100', 0.4), mode='ember', seed=3, sway=0.1)
    mouth = fig.bone_world('head', (0.0, -0.06, 0.2))
    breath = AT.Particles(s, 'd01_breath', 6, ((0, 0, 0), (1, 1, 1)), (0.06, -0.03, 0.08), (0.03, 0.06), c('moon300', 'paper50', 0.3), mode='puff', seed=5, alpha=0.18,
                          life=1.8, origins=[tuple(mouth)])
    W.haze(s, c('sky900', 'ink900', 0.3), start=4.0, dist=60.0, amount=0.4, hfloor=1.0, hscale=60.0, ink=0.3, others=False)

    def update(t):
        fig.update(t)
        e = fig.world('eyes')
        p = L.ease_out(L.seg(t, 0.0, DUR))
        s.look(cam0 + (e - cam0) * (0.06 * p), e + Vector((0.0, 0.0, -0.035)))
        # Feuer flackert in den Lichtbaendern / the fire flickers in the light bands
        if t < T_LIGHT:
            fl = 1.0 + 0.05 * math.sin(t * 23.0) + 0.04 * math.sin(t * 37.0 + 1.3)
            s.sunlight(rot=tuple(key_f))
            s.toon.set_light(fire_l[0], tuple(v * fl for v in fire_l[1][:3]) + (1,), tuple(v * fl for v in fire_l[2][:3]) + (1,))
            AT.sky_tint(sky, (1, 1, 1))
        else:
            # das fallende Licht: kalt von oben, wird heller / the falling light: cold from above, growing brighter
            k = L.ease_in(L.seg(t, T_LIGHT, DUR))
            s.sunlight(rot=tuple(key_v))
            s.toon.set_light(flash_l[0], tuple(v * (0.9 + 0.3 * k) for v in flash_l[1][:3]) + (1,), tuple(v * (1.0 + 0.4 * k) for v in flash_l[2][:3]) + (1,))
            AT.sky_tint(sky, (1 + 0.8 * k, 1 + 0.5 * k, 1 + 1.2 * k))
        embers.update(t)
        breath.update(t)
    s.on(update)
    update(0.0)
    return s
