"""
F02 (120-125 s): "Der Wettlauf zum Wrack hat begonnen." Tief ueber dem Sand am hellen Tag, dicht hinter dem
Fuehrungspanzer der Korvat (Film-Panzer, rotes Banner): die Kamera faehrt mit und steigt leicht. Links voraus die Vorhut,
dahinter Dravon, rechts Velkar, weiter hinten Alvenia und Meridon; alle laufen auf das rauchende Wrack zu. Jede zieht
eine Staubfahne mit hartem Schatten ueber die Duenen und frische Fahrspuren. Schichten: naher Panzer und Staub,
Duenen der Mitte mit den Kolonnen, ferner Dunst mit dem Wrack.
F02 (120-125 s): "The race to the wreck has begun." Low above the sand in bright daylight, close behind the
Korvat lead tank (film tank, red banner): the camera travels along and rises a little. Ahead on the left the vanguard,
behind it Dravon, Velkar on the right, further back Alvenia and Meridon; all run towards the smoking wreck. Each drags a
dust plume with a hard shadow across the dunes and fresh tracks. Layers: the near tank and dust, the middle dunes with
the columns, the far haze with the wreck.
"""
import os

from mathutils import Vector

from ... import atmo as AT
from ... import lib as L
from ... import race as RC
from ... import world as W

DUR = 5.0
SKY_SCALE = float(os.environ.get('FV_SKY', '1.0'))
H = RC.H
# Die Korvat-Spitze, der die Kamera folgt: Ort bei t = 0, m/s / the Korvat head the camera follows: place at t = 0, m/s
KX, KY, KV = 10.0, -934.0, 11.5
# Kamera relativ zur Spitze: (seitlich0, zurueck0, Hoehe0, seitlich1, zurueck1, Hoehe1, Brennweite, Blick seitlich, Blick hoch0, Blick hoch1)
# camera relative to the head: (side0, back0, height0, side1, back1, height1, lens, aim side, aim up0, aim up1)
_V = [float(v) for v in os.environ.get('FV_F02', '-7,15,2.4,-8.5,19,5.6,28,50,13,-4').split(',')]
# Kolonnen: (Volk, Start der Spitze, Richtung in Grad, m/s, Anzahl, Staubfaktor fern, Abstaende, Bannerhoehe)
# columns: (people, head start, heading in degrees, m/s, count, far dust factor, gaps, banner height)
PLAN = [
    ('korvat', (KX, KY), 90.0, KV, 5, 1.0, (24.0, 13.0), 6.0),
    # die anderen laufen schraeg zusammen: ihre Staubfahnen ziehen von der Kamera weg / the others converge at an angle: their plumes trail away from the camera
    ('dravon', (-24.0, -881.0), 72.0, 11.2, 6, 1.0, (17.0, 8.5), 7.0),
    ('velkar', (43.0, -879.0), 110.0, 11.6, 6, 1.0, (17.0, 8.5), 7.0),
    ('alvenia', (-59.0, -789.0), 70.0, 10.5, 10, 1.35, (17.0, 8.5), 8.0),
    ('meridon', (85.0, -779.0), 110.0, 11.0, 10, 1.35, (17.0, 8.5), 8.0),
]


def cam_pos(t):
    p = L.ease_io(L.clamp(t / DUR))
    x, y = KX + _V[0] + (_V[3] - _V[0]) * p, KY + KV * t - (_V[1] + (_V[4] - _V[1]) * p)
    return Vector((x, y, H(x, y) + _V[2] + (_V[5] - _V[2]) * p))


def cam_aim(t):
    p = L.ease_io(L.clamp(t / DUR))
    c = cam_pos(t)
    return Vector((c.x + _V[7], c.y + 300.0, c.z + _V[8] + (_V[9] - _V[8]) * p))


def build():
    s = L.Shot(DUR)
    s.cam.data.lens = _V[6]
    s.cam.data.clip_start, s.cam.data.clip_end = 1.0, 16000.0
    cam0 = cam_pos(0.0)
    s.look(cam0, cam_aim(0.0))
    RC.lights(s)
    RC.day_sky(s, (cam0.x, cam0.y, 0.0), scale=SKY_SCALE)
    near = (-100.0, -1000.0, 120.0, -770.0)
    RC.ground(s, cam0, near=near, tag='f02', near_res=int(os.environ.get('FV_F02_NEAR', '4096')), near_cell=0.75)
    obs, plumes = RC.wreck(s, cam0)
    cols = []
    for k, (people, start, heading, speed, n, far, gap, bh) in enumerate(PLAN):
        cols.append(RC.Column(s, people, start, heading, speed, cam0, n=n, seed=3 + k, banner_h=bh, gap=gap))
    sources, far = [], []
    for col_, pl in zip(cols, PLAN):
        em = col_.emitters()
        sources += em
        far += [pl[5]] * len(em)
    tracks = RC.Tracks(s, 'f02_tracks', cols, DUR)
    dust = RC.Dust(s, 'f02_dust', sources, far=far, dur=DUR + 0.5, life=9.0, step=0.3, size=(1.6, 12.0), shadow=float(os.environ.get('FV_F02_SH', '0.34')), hard=True, near=(12.0, 30.0), tile=768)
    birds = AT.Birds(s, 'f02_birds', 6, (-60.0, -640.0, 150.0), 80.0, RC.c('ink800', 'sandBurnt700', 0.3), size=(2.0, 2.8), speed=11.0, seed=5, spread_z=20.0)
    RC.haze(s, start=float(os.environ.get('FV_F02_HZ', '45')), dist=1500.0)

    def update(t):
        s.look(cam_pos(t), cam_aim(t))
        W.clock(t)
        for col_ in cols:
            col_.update(t)
        tracks.update(t)
        dust.update(t)
        for pl in plumes:
            pl.update(t)
        birds.update(t)
    s.on(update)
    update(0.0)
    return s
