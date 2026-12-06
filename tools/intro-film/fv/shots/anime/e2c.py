"""
Anime-Schnitt E2c (1 s): Gross. Voss blickt auf uns herab: aus dem Goldventil der Atemmaske stoesst Dampf, die Augen
unter dem Helmrand verengen sich (ueber ein gezeichnetes Zwischenbild), die Narbe laeuft ueber das linke Auge. Hinter
dem Helm Regen, ein Scheinwerferkegel und das Gebirge; dazu ein kaum merkliches Heranfahren. Gleiche Haltung wie am
Ende von E2b, das Hauptlicht ist zum Gesicht gedreht.
Anime cut E2c (1 s): close-up. Voss looks down on us: vapour bursts from the gold valve of the breathing mask, the eyes
narrow below the helmet's rim (through a drawn in-between), the scar runs across the left eye. Behind the helmet rain,
a searchlight cone and the mountains; with a barely noticeable push-in. The same stance as at the end of E2b, the key
turned to the face.
"""
import math

from mathutils import Vector

from ... import dravon as D
from ... import leaders as LD
from ... import lib as L
from ... import poses as P
from . import e2b

DUR = 1.0
# Kamera: Abstand von den Augen, Winkel gegen die Blickrichtung des Kopfs, Hoehe gegen die Augen
# camera: distance from the eyes, angle against the head's facing, height against the eyes
CAM = (0.95, -9.0, -0.08)
# Blickrichtung des Kopfs am Ende von E2b (wie rot der Figur) / the head's facing at the end of E2b (as the figure's rot)
HEAD = e2b.FACING + 34.0
PLAN = [D._arc(142.0, 80, 10, 14, kit='guard'), D._arc(144.0, 69, 10, 14, kit='rifle'), D._arc(186.0, 78, 10, 16, kit='rifle'), D._arc(188.0, 69, 10, 16, kit='guard')]
BEAMS = [
    ('north0', D.sweep((-300.0, 300.0), (30.0, 20.0), 21.0, 0.6, z=170.0), dict(alpha=0.2, spread=0.05, spot=False, fade=0.0, reach=0.92)),
    ('gate1', D.sweep((240.0, 520.0), (120.0, 60.0), 27.0, 2.2, z=420.0), dict(alpha=0.13, spread=0.04, spot=False, fade=0.0, reach=0.9)),
]


def build():
    s = L.Shot(DUR)
    s.cam.data.lens = 85
    s.cam.data.clip_start, s.cam.data.clip_end = 0.05, 12000.0
    a = math.radians(HEAD + CAM[1])
    # Hauptlicht zum Gesicht gedreht (wie am Set) / the key turned to the face (as on a set)
    sdir = D.lights(s, math.degrees(math.atan2(math.sin(a), -math.cos(a))) - 48.0, 18.0)
    fig = e2b.commander(s, pose=e2b.DOWN)
    fig.layer(P.breathe(0.6, phase=0.3))
    sp = LD.LEADERS['dravon']
    # die Augen verengen sich ueber ein gezeichnetes Zwischenbild, harte Wechsel wie im Zeichentrick
    # the eyes narrow through a drawn in-between, hard changes as in cel animation
    LD.face_keys(fig, sp, [(0.0, 'narrowhalf', 0.0), (0.42, 'narrowhalf', 1.0), (0.5, 'narrow', 1.0)], step=True)
    fig.update(0.0)
    eyes = fig.world('eyes')
    view = Vector((-math.sin(a), math.cos(a), 0.0))
    cam0 = eyes - view * CAM[0] + Vector((0, 0, CAM[2]))
    s.look(cam0, eyes + Vector((0, 0, -0.045)))
    place = D.Dravon(s, cam0, plan=PLAN, near=None, beams=BEAMS, rain=0.5, vehicles=False)
    puffs = D.Breath(s, fig)
    D.sky(s, cam0)
    D.finish(s, sdir)

    @s.on
    def update(t):
        fig.update(t)
        puffs.update(t)
        place.update(t)
        p = L.ease_out(L.seg(t, 0, DUR))
        e = fig.world('eyes')
        s.look(cam0 + (e - cam0).normalized() * (0.04 * p), e + Vector((0, 0, -0.045)))

    update(0.0)
    return s
