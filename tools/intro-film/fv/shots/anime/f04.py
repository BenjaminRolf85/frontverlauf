"""
F03 Teil b und F04 (ab 127,6 s, zusammen 8,4 s): die Wueste vor dem Wrack am hellen Tag. Die Linie von der Karte laeuft
als leuchtende Front in Signalgelb quer ueber die Duenen (sie zieht sich in den ersten 1,3 s von links nach rechts);
dahinter das rauchende Wrack. In F04 fahren die fuenf Fuehrungsfahrzeuge der Voelker mit ihren Bannern unter uns ins
Bild und auf die Front zu, die mittlere Spitze voraus; der Titel FRONTVERLAUF schlaegt in act6.py ueber der Linie ein.
Die Bildmitte unten bleibt ruhig (dort blendet der Spieler den Slogan ein).
F03 part b and F04 (from 127.6 s, 8.4 s together): the desert before the wreck in bright daylight. The line from the
map runs across the dunes as a glowing front in signal yellow (it draws itself from left to right in the first 1.3 s);
the smoking wreck beyond. In F04 the peoples' five lead vehicles with their banners drive into frame below us and
towards the front, the centre one ahead; the title FRONTVERLAUF slams in above the line in act6.py. The lower centre
of the frame stays calm (the player fades the tagline in there).
"""
import math
import os

from mathutils import Vector

from ... import atmo as AT
from ... import lib as L
from ... import race as RC
from ... import world as W

LEAD = 1.4      # Teil b von F03 / part b of F03
DUR = LEAD + 7.0
SKY_SCALE = float(os.environ.get('FV_SKY', '1.0'))
H = RC.H
# Kamera: (x, y bei t = 0, Hoehe, Brennweite, Neigung nach unten in Grad, Fahrt in m/s)
# camera: (x, y at t = 0, height, lens, downward pitch in degrees, travel in m/s)
_V = [float(v) for v in os.environ.get('FV_F04', '0,-866.4,17,24,11.9,3.5').split(',')]
FRONT_Y = -777.0
# Fuehrungsfahrzeuge: (Volk, x, Abstand vor der Kamera am Ende, Abstand beim Beginn von F04): sie kommen schnell unter
# der Kamera hervor und halten dann fast ihr Tempo (Pfeilspitze, Korvat voraus)
# lead vehicles: (people, x, distance ahead of the camera at the end, distance at F04's start): they come out fast from
# below the camera and then nearly hold its pace (an arrowhead, Korvat ahead)
PLAN = [
    ('korvat', 0.0, 46.0, 15.0),
    ('dravon', -11.5, 41.0, 11.0),
    ('velkar', 11.5, 41.0, 9.0),
    ('alvenia', -21.5, 36.0, 5.0),
    ('meridon', 21.5, 36.0, 3.0),
]
SPEED = 10.0


def cam_pos(t):
    x, y = _V[0], _V[1] + _V[5] * t
    return Vector((x, y, CAM_Z))


def rel(t, d1, d0):
    """Abstand eines Fahrzeugs vor der Kamera zur Zeit t / a vehicle's distance ahead of the camera at time t"""
    u = (t - LEAD) / (DUR - LEAD)
    return d1 - (d1 - d0) * (1.0 - u) ** 2


CAM_Z = H(_V[0], _V[1] + _V[5] * DUR * 0.5) + _V[2]


def build():
    s = L.Shot(DUR)
    s.cam.data.lens = _V[3]
    s.cam.data.clip_start, s.cam.data.clip_end = 1.5, 16000.0
    cam0 = cam_pos(0.0)
    drop = Vector((0.0, 100.0, -100.0 * math.tan(math.radians(_V[4]))))
    s.look(cam0, cam0 + drop)
    RC.lights(s)
    RC.day_sky(s, (cam0.x, cam0.y, 0.0), scale=SKY_SCALE)
    near = (-130.0, -930.0, 130.0, -700.0)
    RC.ground(s, cam0, near=near, tag='f04')
    obs, plumes = RC.wreck(s, cam0)
    front = RC.Front(s, 'f04_front', RC.front_path(n=700, x0=-700.0, x1=700.0, y=FRONT_Y, amp=0.3), width=4.4, glow=22.0, lift=0.7)
    cols = []
    for k, (people, x, d1, d0) in enumerate(PLAN):
        units = ['film' if people == 'korvat' else 'tank_' + people]
        col_ = RC.Column(s, people, (x, cam0.y + rel(0.0, d1, d0)), 90.0, SPEED, cam0, n=1, seed=5 + k, banners=(0,), units=units, banner_h=5.6, ink=1.3)
        col_.warp = lambda t, d1=d1, d0=d0: (_V[5] * t + rel(t, d1, d0) - rel(0.0, d1, d0)) / SPEED
        cols.append(col_)
    sources = []
    for col_ in cols:
        sources += col_.emitters()
    tracks = RC.Tracks(s, 'f04_tracks', cols, DUR, back=60.0, step=2.0)
    # kurze, niedrige Fahnen: die Bildmitte unten bleibt ruhig fuer den Slogan / short, low plumes: the lower centre stays calm for the tagline
    dust = RC.Dust(s, 'f04_dust', sources, life=1.5, step=0.2, size=(0.9, 3.4), dur=DUR + 0.5, shadow=0.3)
    sand = AT.Particles(s, 'f04_sand', 140, ((cam0.x - 60, cam0.y + 10, cam0.z - 16), (cam0.x + 60, cam0.y + 120, cam0.z - 6)), (3.0, 0.8, 0.3), (0.03, 0.08),
                        RC.c('desert300', 'paper50', 0.5), mode='flake', seed=9, sway=0.5, alpha=0.6, shape='disc')
    birds = AT.Birds(s, 'f04_birds', 5, (120.0, -500.0, 110.0), 70.0, RC.c('ink800', 'sandBurnt700', 0.3), size=(2.0, 2.8), speed=11.0, seed=7, spread_z=20.0)
    RC.haze(s, start=120.0, dist=1900.0)

    def update(t):
        pos = cam_pos(t)
        s.look(pos, pos + drop)
        W.clock(t)
        q = L.seg(t, -0.5, 1.3)
        # die Linie zieht sich; danach pulsiert ihr Schein leicht / the line draws itself; then its glow pulses slightly
        front.set(0.08 + 0.94 * q, pulse=1.0)
        for col_ in cols:
            col_.update(t)
        tracks.update(t)
        dust.update(t)
        for pl in plumes:
            pl.update(t)
        sand.update(t)
        birds.update(t)
    s.on(update)
    update(0.0)
    return s
