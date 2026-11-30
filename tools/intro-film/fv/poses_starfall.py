"""
Posen des Sternfalls (Anime-Schnitt, Stufe D1) als Tabellen wie fv/poses.py: Prophet Malachar, die knienden
Glaeubigen, die Schwarmmutter Xyl'Tharra und der Android von NEXUS. Bedeutung der Winkel: fv/poses.py, FILM-GUIDE.md.
Poses of the Starfall (anime cut, stage D1) as tables like fv/poses.py: Prophet Malachar, the kneeling faithful, the
Swarm Mother Xyl'Tharra and the NEXUS android. Meaning of the angles: fv/poses.py, FILM-GUIDE.md.
"""
from .poses import STAND


def mirror(pose):
    """Links und rechts tauschen (Drehungen um die Hochachse umkehren) / swap left and right"""
    out = {}
    for k, v in pose.items():
        if k.endswith('L'):
            k2 = k[:-1] + 'R'
        elif k.endswith('R'):
            k2 = k[:-1] + 'L'
        else:
            k2 = k
        if isinstance(v, list) and k in ('root', 'spine', 'chest', 'neck', 'head'):
            v = [v[0], -v[1], -v[2]] if len(v) == 3 else v
        out[k2] = v
    return out


# ---------- Malachar ----------
# Ruhe vor dem Ruf: Haende vor dem Leib gefaltet, Kopf gesenkt / at rest before the call: hands folded before the body, head lowered
MALACHAR_STAND = {
    **STAND, 'spine': [-1, 0, 0], 'chest': [-2, 0, 0], 'neck': [8, 0, 0], 'head': [10, 0, 0],
    'clavL': [0, 6], 'armL': [12, 10, -30], 'elbowL': [62], 'handL': [10, 0, -60], 'fingersL': 'relaxed',
    'clavR': [0, 6], 'armR': [12, 10, -30], 'elbowR': [62], 'handR': [10, 0, -60], 'fingersR': 'relaxed',
    'legL': [0, 3, 6], 'legR': [0, 3, 6],
}
# Der Ruf: beide Arme hoch und weit (ein V gegen den Himmel), Handflaechen nach oben, der Kopf im Nacken, die Brust
# offen / the call: both arms high and wide (a V against the sky), palms up, the head thrown back, the chest open
MALACHAR_RAISE = {
    **STAND, 'root': [-2, 0, 0], 'spine': [-5, 0, 0], 'chest': [-9, 0, 0], 'neck': [-6, 0, 0], 'head': [-14, 0, 0],
    'clavL': [24, 4], 'armL': [16, 136, 8], 'elbowL': [20], 'handL': [-26, 6, 70], 'fingersL': 'open',
    'clavR': [24, 4], 'armR': [16, 136, 8], 'elbowR': [20], 'handR': [-26, 6, 70], 'fingersR': 'open',
    'legL': [0, 5, 8], 'kneeL': [2], 'legR': [0, 5, 8], 'kneeR': [2],
}
# halb erhoben (Zwischenpose) / half raised (in-between)
MALACHAR_LIFT = {
    **MALACHAR_RAISE, 'chest': [-5, 0, 0], 'neck': [0, 0, 0], 'head': [-4, 0, 0],
    'clavL': [12, 4], 'armL': [30, 82, 0], 'elbowL': [42], 'handL': [-10, 0, 40],
    'clavR': [12, 4], 'armR': [30, 82, 0], 'elbowR': [42], 'handR': [-10, 0, 40],
}

# ---------- Glaeubige / the faithful ----------
# (Rumpf, Arme, Kopf; der Kuttenhuegel ist starr am Becken) / (trunk, arms, head; the robe mound is rigid on the pelvis)
CULT_BOW = {
    'spine': [28, 0, 0], 'chest': [22, 0, 0], 'neck': [12, 0, 0], 'head': [18, 0, 0],
    'clavL': [8, 10], 'armL': [70, 18, -10], 'elbowL': [28], 'handL': [40, 0, -80], 'fingersL': 'open',
    'clavR': [8, 10], 'armR': [70, 18, -10], 'elbowR': [28], 'handR': [40, 0, -80], 'fingersR': 'open',
}
CULT_UP = {
    'spine': [-4, 0, 0], 'chest': [-8, 0, 0], 'neck': [-4, 0, 0], 'head': [-16, 0, 0],
    'clavL': [20, 4], 'armL': [40, 110, 0], 'elbowL': [24], 'handL': [-20, 0, 60], 'fingersL': 'open',
    'clavR': [20, 4], 'armR': [40, 110, 0], 'elbowR': [24], 'handR': [-20, 0, 60], 'fingersR': 'open',
}
CULT_PRAY = {
    'spine': [6, 0, 0], 'chest': [4, 0, 0], 'neck': [10, 0, 0], 'head': [12, 0, 0],
    'clavL': [4, 10], 'armL': [44, 14, -40], 'elbowL': [96], 'handL': [6, 0, -70], 'fingersL': 'open',
    'clavR': [4, 10], 'armR': [44, 14, -40], 'elbowR': [96], 'handR': [6, 0, -70], 'fingersR': 'open',
}

# ---------- Xyl'Tharra ----------
# Kontrapost: Gewicht auf dem linken Standbein, die Huefte rechts gesenkt, Schultern gegengleich; der Kopf leicht
# gesenkt (sie sieht auf das Land herab), die Linke locker vom Koerper mit gespreizten Fingern, die Rechte schon halb
# zum Boden / contrapposto: weight on the left standing leg, the right hip lowered, the shoulders counter-tilted; the
# head slightly lowered (she looks down on the land), the left hand loose away from the body with spread fingers, the
# right already halfway to the ground
XYL_STAND = {
    **STAND, 'root': [-1, 4, 5], 'spine': [-3, -3, -2], 'chest': [-5, -5, -4], 'neck': [4, 2, 2], 'head': [9, 3, 4],
    'clavL': [0, -4], 'armL': [-6, 12, -10], 'elbowL': [32], 'handL': [8, -8, -18], 'fingersL': 'open',
    'clavR': [-2, 4], 'armR': [22, 14, -16], 'elbowR': [18], 'handR': [-24, 0, -50], 'fingersR': 'open',
    'legL': [-2, 2, 6], 'kneeL': [3], 'footL': 'flat:8', 'legR': [12, 13, 20], 'kneeR': [18], 'footR': 'flat:20',
}
# Die Hand senkt sich zum Boden: der rechte Arm streckt sich schraeg nach vorn unten, die Handflaeche zum Boden, der
# Oberkoerper neigt sich mit, der Blick folgt der Hand / the hand lowers to the ground: the right arm reaches forward
# and down, palm to the ground, the upper body leans with it, the eyes follow the hand
XYL_REACH = {
    **XYL_STAND, 'root': [3, 4, 5], 'spine': [7, -3, -4], 'chest': [10, -4, -8], 'neck': [8, 2, -4], 'head': [16, 2, -8],
    'clavR': [8, 10], 'armR': [58, 12, -20], 'elbowR': [10], 'handR': [-50, 0, -80], 'fingersR': 'open',
    'clavL': [0, -4], 'armL': [-6, 12, -10], 'elbowL': [36], 'handL': [10, -8, -20],
}

# ---------- Android / android ----------
# abgeschaltet: Kopf auf der Brust, Arme haengen, Knie leicht durch / switched off: head on the chest, arms hang, knees slightly bent
NEXUS_SLEEP = {
    **STAND, 'spine': [4, 0, 0], 'chest': [6, 0, 0], 'neck': [24, 0, 0], 'head': [22, 0, 4],
    'clavL': [-4, 2], 'armL': [2, 8, -6], 'elbowL': [10], 'fingersL': 'relaxed', 'clavR': [-4, 2], 'armR': [2, 8, -6], 'elbowR': [12], 'fingersR': 'relaxed',
    'kneeL': [6], 'kneeR': [6],
}
# erwacht: der Kopf hebt sich und sieht in die Kamera, die Schultern straffen sich / awake: the head rises and looks into the camera, the shoulders square
NEXUS_WAKE = {
    **NEXUS_SLEEP, 'spine': [-1, 0, 0], 'chest': [-3, 0, 0], 'neck': [-2, 0, 0], 'head': [-4, 0, 0], 'clavL': [2, 0], 'clavR': [2, 0],
    'fingersL': 'fist', 'fingersR': 'fist', 'kneeL': [3], 'kneeR': [3],
}
