"""
Kontrollboegen der Zivilisten (Anime-Schnitt, Stufe A3). FV_SHEET waehlt den Bogen:
  cast    alle Personen nebeneinander im wahren Massstab (Grundstellung)
  one     eine Person ganz (FV_WHO, FV_POSE = Name aus fv/poses_people.py, FV_ROT)
  face    Kopf einer Person nah (FV_WHO), hands die Haende
Check sheets of the civilians (anime cut, stage A3). FV_SHEET picks the sheet:
  cast    all people side by side at true scale (at ease)
  one     one full person (FV_WHO, FV_POSE = a name from fv/poses_people.py, FV_ROT)
  face    one person's head close (FV_WHO), hands the hands
"""
import os

from mathutils import Vector

from ... import anime as A
from ... import figure as F
from ... import lib as L
from ... import people as PE
from ... import poses as P

KIND = os.environ.get('FV_SHEET', 'cast')
WHO = os.environ.get('FV_WHO', 'worker')
ORDER = ['docker', 'worker', 'soldier', 'clerk', 'banker_glass', 'lady_glass', 'gent', 'mother', 'girl', 'boy', 'oldman']


def stage(dur=1.0):
    s = L.Shot(dur)
    s.toon.day()
    rot, sdir = A.sun_rot(140.0, 42.0)
    s.sunlight(rot=tuple(rot))
    L.sky(s, [(-1, 'paper100'), (1, 'paper50')])
    L.ground(s, 'paper100', size=60, sub=2)
    return s


def pose_named(name):
    from ... import poses_people as PP
    return getattr(PP, name, None) or getattr(P, name)


def build():
    s = stage()
    wind = F.Wind(direction=(-0.7, 0, -0.7), strength=0.05, wave=0.02)
    if KIND == 'cast':
        rots = [18, -14, 10, -8, 14, -16, 8, 12, -10, 16, -12]
        for i, who in enumerate(ORDER):
            f = PE.person(s, who, loc=((i - (len(ORDER) - 1) / 2) * 1.02, 0, 0), rot=rots[i % len(rots)], wind=wind)
            f.set_pose(P.STAND)
            f.update(0.3)
        s.cam.data.lens = 70
        s.look((0, -22.0, 1.05), (0, 0, 0.92))
    elif KIND.startswith('poses'):
        # Posenbogen: (Person, Pose, Drehung) / pose sheet: (person, pose, rotation)
        from ... import poses_people as PP
        rows = {
            'poses1': [('docker', 'CARRY', -60), ('worker', 'PUSH', -75), ('worker', 'LIFT', -40), ('banker_glass', 'GLASS', 20), ('gent_glass', 'TOAST', -20), ('lady_glass', 'LADY_GLASS', 15), ('lady_glass', 'LADY_TOAST', -25),
                       ('gent', 'RAIL', 40)],
            'poses2': [('clerk', 'FIST', 160), ('worker', 'KNOCK', 200), ('mother', 'BARS', 150), ('clerk', 'WAIT_COLD', 200), ('gent', 'WAIT_ARMS', 30), ('mother', 'WAIT_CRANE', 170), ('worker', 'CALL', -30), ('oldman', 'STICK', -30)],
            'poses3': [('soldier', 'CHARGE', -70), ('soldier', 'AIM', -80), ('soldier', 'AIM_KNEEL', -80), ('soldier', 'ORDER', 20), ('soldier_plain', 'BEARER', -20), ('soldier_plain', 'BEARER_HIGH', 20), ('soldier_plain', 'HIT', -60),
                       ('soldier', 'POINT', -60)],
            'poses4': [('mother', 'MOTHER', 10), ('girl', 'CHILD_HELD', 10), ('boy', 'CROUCH', -50), ('boy', 'CROUCH_REACH', -70), ('boy', 'CROUCH_UP', -30), ('boy', 'LOOK_UP', 30), ('soldier_plain', 'run:0.1', -80), ('worker', 'walk:0.2', -70)],
        }[KIND]
        for i, (who, pose, rot) in enumerate(rows):
            f = PE.person(s, who, loc=((i - (len(rows) - 1) / 2) * 1.35, 0, 0), rot=rot, wind=wind)
            if ':' in pose:
                fn, ph = pose.split(':')
                f.set_pose(getattr(PP, fn)(float(ph)))
            else:
                f.set_pose(getattr(PP, pose))
            f.update(0.3)
        s.cam.data.lens = 70
        s.look((0, -21.0, 1.1), (0, 0, 0.95))
    elif KIND in ('busts1', 'busts2'):
        # Koepfe auf gleicher Augenhoehe, nah / heads at the same eye level, close
        who = ORDER[:6] if KIND == 'busts1' else ORDER[5:]
        for i, w in enumerate(who):
            f = PE.person(s, w, loc=((i - (len(who) - 1) / 2) * 0.46, 0, 0), rot=(-22, 14, -8, 20, -16, 6)[i % 6], wind=wind)
            f.set_pose(P.STAND)
            f.update(0.3)
            e = f.bone_world('head', (0, 0.16, 0.16))
            f.root.location.z -= e.z - 1.6
        s.cam.data.lens = 85
        s.look((0, -6.4, 1.6), (0, 0, 1.56))
    else:
        f = PE.person(s, WHO, loc=(0, 0, 0), rot=float(os.environ.get('FV_ROT', '-20')), wind=wind)
        f.set_pose(pose_named(os.environ.get('FV_POSE', 'STAND')))
        f.update(0.3)
        s.cam.data.lens = 85
        if KIND == 'face':
            e = f.bone_world('head', (0, 0.16, 0.16))
            s.look(e + Vector((0.12, -1.5, 0.0)), e + Vector((0, 0, -0.01)))
        elif KIND == 'hands':
            tip = f.world('grip' + os.environ.get('FV_SIDE', 'L'))
            s.look(tip + Vector((0.4, -1.6, 0.2)), tip)
        else:
            s.cam.data.lens = 70
            h = f.scale * f.model_h * L.TILE
            s.look((0.3, -7.6 * h / 1.8, h * 0.62), (0, 0, h * 0.54))
    return s
