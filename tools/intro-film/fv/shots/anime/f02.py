"""
F02 (120-125 s): "Der Wettlauf zum Wrack hat begonnen." Von hoch oben ueber der Wueste am hellen Tag: fuenf Kolonnen
aus fuenf Richtungen laufen auf das rauchende Wrack zu. Vorn unter uns die Korvat (Film-Panzer, rote Banner), links
Dravon, rechts Velkar, weiter hinten von links Alvenia und von rechts Meridon; jede zieht eine lange Staubfahne mit
Schatten ueber die Duenen und frische Fahrspuren. Die Kamera steigt und zieht mit.
F02 (120-125 s): "The race to the wreck has begun." From high above the desert in bright daylight: five columns from
five directions run towards the smoking wreck. Below us in front the Korvat (film tanks, red banners), Dravon on the
left, Velkar on the right, further back Alvenia from the left and Meridon from the right; each drags a long dust plume
with its shadow across the dunes and fresh tracks. The camera rises and travels along.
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
# Kamera: (x0, y0, Hoehe0, x1, y1, Hoehe1, Brennweite) / camera: (x0, y0, height0, x1, y1, height1, lens)
_V = [float(v) for v in os.environ.get('FV_F02', '17,-948,10,2,-926,40,24').split(',')]
# Kolonnen: (Volk, Start der Spitze, Richtung in Grad, m/s, Anzahl, Staubfaktor fern) / columns
PLAN = [
    ('korvat', (5.0, -906.0), 90.0, 11.5, 8, 1.0),
    ('dravon', (-46.0, -868.0), 82.0, 11.0, 10, 1.1),
    ('velkar', (50.0, -858.0), 99.0, 11.5, 10, 1.1),
    ('alvenia', (-100.0, -790.0), 68.0, 10.5, 10, 1.35),
    ('meridon', (104.0, -778.0), 113.0, 11.0, 10, 1.35),
]
AIM0 = Vector((0.0, -830.0, 6.0))
AIM1 = Vector((0.0, -760.0, 2.0))


def cam_pos(p):
    x, y = _V[0] + (_V[3] - _V[0]) * p, _V[1] + (_V[4] - _V[1]) * p
    return Vector((x, y, H(x, y) + _V[2] + (_V[5] - _V[2]) * p))


def build():
    s = L.Shot(DUR)
    s.cam.data.lens = _V[6]
    s.cam.data.clip_start, s.cam.data.clip_end = 2.0, 16000.0
    cam0 = cam_pos(0.0)
    s.look(cam0, AIM0)
    RC.lights(s)
    RC.day_sky(s, (cam0.x, cam0.y, 0.0), scale=SKY_SCALE)
    near = (-170.0, -1010.0, 170.0, -760.0)
    RC.ground(s, cam0, near=near, tag='f02')
    obs, plumes = RC.wreck(s, cam0)
    cols = []
    for k, (people, start, heading, speed, n, far) in enumerate(PLAN):
        cols.append(RC.Column(s, people, start, heading, speed, cam0, n=n, seed=3 + k, banner_h=7.0))
    sources, far = [], []
    for col_, pl in zip(cols, PLAN):
        em = col_.emitters()
        sources += em
        far += [pl[5]] * len(em)
    tracks = RC.Tracks(s, 'f02_tracks', cols, DUR)
    dust = RC.Dust(s, 'f02_dust', sources, far=far, dur=DUR + 0.5, life=9.0, step=0.3, size=(1.6, 12.0), shadow=0.55)
    birds = AT.Birds(s, 'f02_birds', 6, (-60.0, -640.0, 150.0), 80.0, RC.c('ink800', 'sandBurnt700', 0.3), size=(2.0, 2.8), speed=11.0, seed=5, spread_z=20.0)
    RC.haze(s)

    def update(t):
        p = L.ease_io(L.clamp(t / DUR))
        pos = cam_pos(p)
        s.look(pos, AIM0 + (AIM1 - AIM0) * p)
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
