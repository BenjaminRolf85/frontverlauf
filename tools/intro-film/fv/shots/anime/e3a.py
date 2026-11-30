"""
Anime-Schnitt E3a (3 s): die Forschungsstadt der Velkar im ewigen Eis unter dem Polarlicht. Die Kamera steht tief am
Rand des Versuchsfelds und schwenkt nach rechts: vorn ein Proto-Laeufer und Schneewehen auf dem blanken Eis, in dem
sich Kuppeln und Polarlicht spiegeln; dahinter die Teslaspulen mit ihren Lichtboegen, Tesla-Panzer und die Bloecke der
Soldaten, ein Schwarm Oktokopter zieht vorbei; dann die gruen leuchtenden Glaskuppeln, Algentuerme und Labortuerme,
ueber ihnen schwebt die Akademie in ihrem Lichtschacht.
Anime cut E3a (3 s): the Velkar research city in the eternal ice under the aurora. The camera stands low at the edge of
the test field and pans right: in front a proto walker and snow drifts on the bare ice mirroring domes and aurora;
behind them the Tesla coils with their arcs, Tesla tanks and the soldiers' blocks, a swarm of octocopters passes; then
the glass domes glowing green, algae towers and lab towers, above them the Academy floats in its shaft of light.

FV_E3_ARMY=0: ohne Heer (schnelle Probe) / without the army (quick test).
"""
import math
import os

from mathutils import Vector

from ... import lib as L
from ... import velkar as V

DUR = 3.0
LENS = 30.0
CAM = (150.0, 40.0, 6.5)
AZ = (-52.0, -28.0)
PITCH = (3.5, 5.0)
SUN = (205.0, 28.0)
DRONES = [((152.0, 104.0, 13.0), (-14.0, 5.0, 0.3), 7, 4.5, 0.5), ((40.0, 250.0, 46.0), (-9.0, -3.0, 0.0), 9, 7.0, 0.5), ((-220.0, 330.0, 70.0), (8.0, 1.0, 0.0), 9, 8.0, 0.55)]
PLAN = V.PLAN + [('walkers', 127.0, 60.0, 1, (0.0, 0.0), 150.0), ('walkers', 84.0, 104.0, 2, (-13.0, 12.0), 120.0)]


def aim(pos, az, el, dist=100.0):
    a, e = math.radians(az), math.radians(el)
    return Vector(pos) + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * dist


def build():
    s = L.Shot(DUR)
    s.cam.data.lens = LENS
    s.cam.data.clip_start, s.cam.data.clip_end = 0.8, 14000.0
    cam0 = Vector(CAM)
    s.look(cam0, aim(cam0, AZ[0], PITCH[0]))
    sdir = V.lights(s, *SUN)
    place = V.Velkar(s, cam0, army=os.environ.get('FV_E3_ARMY', '1') == '1', plan=PLAN, near=(-110.0, 40.0, 50.0, 200.0), drones=DRONES, snow=1.6, turn=-30.0)
    V.sky(s, cam0, turn=-30.0)
    V.finish(s, sdir)

    @s.on
    def update(t):
        place.update(t)
        # Schwenk nach rechts, weich an- und auslaufend, mit leichtem Steigen / pan right, eased in and out, rising slightly
        u = L.clamp(t / DUR)
        p = 0.3 * u + 0.7 * L.ease_io(u)
        cam = cam0 + Vector((0, 0, 1.2 * p))
        s.look(cam, aim(cam, L.lerp(AZ[0], AZ[1], p), L.lerp(PITCH[0], PITCH[1], p)))

    update(0.0)
    return s
