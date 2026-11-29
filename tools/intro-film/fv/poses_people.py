"""
Posen und kurze Schleifen der Zivilisten und Soldaten der alten Welt (Anime-Schnitt, Stufe A3). Aufbau wie fv/poses.py:
eine Pose nennt je Knochen die Gelenkwinkel in Grad. Dazu Knochen fuer Requisiten: propR / propL (das Gehaltene; 'up'
stellt es lotrecht, Winkel [Nicken, Drehen, Rollen] richten es frei aus) und load (Kiste auf der Schulter).
Schleifen sind Funktionen t -> Winkelzugaben (Figure.layer) oder t -> Pose (loop()).
Poses and short loops of the civilians and soldiers of the old world (anime cut, stage A3). Built as fv/poses.py: a
pose lists the joint angles in degrees per bone. Plus bones for props: propR / propL (the held thing; 'up' stands it
plumb, angles [pitch, yaw, roll] aim it freely) and load (crate on the shoulder). Loops are functions t -> angle offsets
(Figure.layer) or t -> pose (loop()).
"""
import math

from . import poses as P

STAND = P.STAND
# ---------- Warten / waiting ----------
# Gewicht auf dem rechten Bein, Haende in den Taschen, Schultern hochgezogen (Kaelte)
# weight on the right leg, hands in the pockets, shoulders pulled up (cold)
WAIT_COLD = {
    'root': [2, 0, 3], 'spine': [6, 3, 0], 'chest': [8, 0, 0], 'neck': [10, 0, 0], 'head': [-6, 0, 0],
    'clavL': [10, 6], 'clavR': [10, 6],
    'armL': [-10, 12, -16], 'elbowL': [46], 'handL': [6, 0, 0], 'fingersL': 'fist',
    'armR': [-10, 12, -16], 'elbowR': [46], 'handR': [6, 0, 0], 'fingersR': 'fist',
    'legL': [4, 6, 12], 'kneeL': [10], 'footL': 'flat:8', 'legR': [-2, 3, 8], 'kneeR': [2], 'footR': 'flat:4',
}
# Haende auf dem Ruecken / hands behind the back
WAIT_ARMS = {**P.AT_EASE, 'head': [-6, 0, 0], 'legL': [0, 6, 10], 'legR': [0, 7, 12]}
# auf Zehenspitzen, der Hals gereckt (ueber die Menge sehen) / on tiptoe, neck craned (looking over the crowd)
WAIT_CRANE = {
    **P.STAND, 'spine': [-4, 0, 0], 'chest': [-6, 0, 0], 'neck': [-8, 0, 0], 'head': [-10, 0, 0],
    'footL': [-28, 4, 0], 'footR': [-28, 4, 0], 'armL': [-4, 12, -8], 'armR': [-4, 12, -8],
}
# gebeugt, den Kopf gesenkt / bowed, head down
WAIT_BOWED = {
    **P.STAND, 'spine': [8, 0, 0], 'chest': [10, 0, 0], 'neck': [16, 0, 0], 'head': [14, 0, 0],
    'armL': [4, 6, -4], 'elbowL': [8], 'armR': [4, 6, -4], 'elbowR': [8],
}
# die Hand am Mund (rufen) / a hand at the mouth (calling)
CALL = {
    **P.STAND, 'spine': [-4, 0, -4], 'chest': [-8, 0, -4], 'neck': [-4, 0, 0], 'head': [-12, 0, 0],
    'clavR': [8, 6], 'armR': [62, 26, 30], 'elbowR': [128], 'handR': [-10, 0, -40], 'fingersR': 'open',
    'armL': [-6, 12, -10], 'elbowL': [20], 'fingersL': 'fist',
}
# ---------- Protest / protest ----------
# Faust hoch (rechts) / fist up (right)
FIST = {
    'root': [-2, 0, 0], 'spine': [-3, 2, -4], 'chest': [-6, 2, -6], 'neck': [-2, 0, 0], 'head': [-10, 0, 4],
    'clavR': [16, 0], 'armR': [165, 16, 10], 'elbowR': [38], 'handR': [-10, 0, -20], 'fingersR': 'fist',
    'armL': [-8, 12, -14], 'elbowL': [34], 'handL': [8, 0, 0], 'fingersL': 'fist',
    'legL': [6, 7, 10], 'kneeL': [6], 'footL': 'flat:8', 'legR': [-6, 6, 10], 'kneeR': [3], 'footR': 'flat:8',
}
# am Tor: beide Faeuste gegen das Gitter / at the gate: both fists against the bars
KNOCK = {
    'root': [6, 0, 0], 'spine': [4, 0, 0], 'chest': [4, 0, 0], 'neck': [-4, 0, 0], 'head': [-8, 0, 0],
    'clavL': [10, 8], 'clavR': [10, 8],
    'armL': [112, 14, 0], 'elbowL': [58], 'handL': [-20, 0, -30], 'fingersL': 'fist',
    'armR': [126, 12, 0], 'elbowR': [40], 'handR': [-20, 0, -30], 'fingersR': 'fist',
    'legL': [14, 6, 8], 'kneeL': [12], 'footL': 'flat:6', 'legR': [-14, 5, 8], 'kneeR': [6], 'footR': [-12, 6, 0],
}
# die Haende um Gitterstaebe / hands around the bars
BARS = {
    **KNOCK, 'armL': [86, 20, 0], 'elbowL': [70], 'handL': [0, 0, 0], 'fingersL': 'grip', 'armR': [88, 20, 0], 'elbowR': [66], 'handR': [0, 0, 0], 'fingersR': 'grip',
    'head': [10, 0, 0], 'neck': [8, 0, 0],
}
# ---------- Arbeit / work ----------
# Kiste auf der rechten Schulter, die Rechte haelt sie, Schritt / crate on the right shoulder, the right hand steadies it, a step
CARRY = {
    'root': [4, 0, -3], 'spine': [3, -5, 0], 'chest': [2, -4, 0], 'neck': [4, 8, 6], 'head': [0, 6, 4],
    'clavR': [22, -4], 'armR': [112, 70, 20], 'elbowR': [84], 'handR': [-62, 0, 20], 'fingersR': 'relaxed',
    'armL': [-14, 12, -10], 'elbowL': [22], 'handL': [6, 0, 0], 'fingersL': 'relaxed',
    'legL': [22, 4, 6], 'kneeL': [16], 'footL': 'flat:6', 'legR': [-16, 4, 6], 'kneeR': [10], 'footR': [-10, 4, 0],
    'load': [0, 0, -8],
}
# Kiste vor dem Bauch mit beiden Haenden (ohne Requisit: die Kiste steht in der Welt)
# a crate in front of the belly with both hands (no prop: the crate is a world object)
LIFT = {
    'root': [10, 0, 0], 'spine': [10, 0, 0], 'chest': [6, 0, 0], 'neck': [-6, 0, 0], 'head': [-6, 0, 0],
    'armL': [34, 12, 20], 'elbowL': [70], 'handL': [0, 0, -10], 'fingersL': 'grip',
    'armR': [34, 12, 20], 'elbowR': [70], 'handR': [0, 0, -10], 'fingersR': 'grip',
    'legL': [16, 8, 8], 'kneeL': [28], 'footL': 'flat:8', 'legR': [-8, 8, 8], 'kneeR': [22], 'footR': 'flat:8',
}
# Karren schieben: weit vorgebeugt, beide Arme gestreckt nach vorn, Schritt
# pushing a cart: leaning far forward, both arms stretched forward, a step
PUSH = {
    'root': [20, 0, 0], 'spine': [8, 0, 0], 'chest': [4, 0, 0], 'neck': [-12, 0, 0], 'head': [-10, 0, 0],
    'clavL': [6, 14], 'clavR': [6, 14],
    'armL': [74, 8, 0], 'elbowL': [16], 'handL': [0, 0, -50], 'fingersL': 'grip',
    'armR': [74, 8, 0], 'elbowR': [16], 'handR': [0, 0, -50], 'fingersR': 'grip',
    'legL': [30, 3, 4], 'kneeL': [42], 'footL': 'flat:4', 'legR': [-24, 3, 4], 'kneeR': [14], 'footR': [-26, 4, 0],
}
# ---------- Balkon / balcony ----------
# Glas in der Rechten vor der Brust, die Linke in der Tasche / glass in the right hand before the chest, the left in the pocket
GLASS = {
    **P.STAND, 'spine': [-3, 0, 0], 'chest': [-5, 0, 0], 'head': [-2, 0, 0],
    'armR': [26, 10, -10], 'elbowR': [96], 'handR': [0, 0, -8], 'fingersR': 'grip', 'propR': 'up',
    'armL': [6, 10, 16], 'elbowL': [54], 'handL': [10, 0, 30], 'fingersL': 'fist',
    'legL': [0, 7, 12], 'legR': [0, 5, 8],
}
# anstossen: das Glas erhoben / a toast: the glass raised
TOAST = {
    **GLASS, 'chest': [-8, 0, -4], 'head': [-8, 0, 4], 'clavR': [10, 0], 'armR': [86, 22, -6], 'elbowR': [64], 'handR': [0, 0, -8], 'propR': 'up',
}
# Dame: Glas in der Linken, die Rechte auf dem Gelaender / lady: glass in the left hand, the right on the rail
LADY_GLASS = {
    **P.STAND, 'spine': [-3, 2, 0], 'chest': [-5, 0, 6], 'neck': [2, 0, 6], 'head': [-2, 2, 10],
    'armL': [30, 8, -6], 'elbowL': [104], 'handL': [0, 0, -8], 'fingersL': 'grip', 'propL': 'up',
    'armR': [34, 16, 0], 'elbowR': [40], 'handR': [-30, 0, -70], 'fingersR': 'open',
}
LADY_TOAST = {**LADY_GLASS, 'clavL': [10, 0], 'armL': [84, 24, -6], 'elbowL': [70], 'head': [-8, 2, -6], 'propL': 'up'}
# beide Haende auf dem Gelaender, vorgebeugt (hinabsehen) / both hands on the rail, leaning forward (looking down)
RAIL = {
    'root': [6, 0, 0], 'spine': [8, 0, 0], 'chest': [6, 0, 0], 'neck': [10, 0, 0], 'head': [14, 0, 0],
    'armL': [36, 16, 0], 'elbowL': [34], 'handL': [-34, 0, -70], 'fingersL': 'open',
    'armR': [36, 16, 0], 'elbowR': [34], 'handR': [-34, 0, -70], 'fingersR': 'open',
    'legL': [-4, 6, 10], 'kneeL': [4], 'footL': 'flat:6', 'legR': [-4, 6, 10], 'kneeR': [4], 'footR': 'flat:6',
}
# ---------- Alter Mann / old man ----------
# auf den Stock gestuetzt / leaning on the stick
STICK = {
    'root': [6, 0, -2], 'spine': [12, -2, 0], 'chest': [12, 0, 0], 'neck': [8, 0, 0], 'head': [-10, 0, 0],
    'clavR': [4, 8], 'armR': [34, 12, 0], 'elbowR': [52], 'handR': [0, 0, -20], 'fingersR': 'grip', 'propR': 'up',
    'armL': [-4, 8, -6], 'elbowL': [26], 'fingersL': 'relaxed',
    'legL': [8, 5, 10], 'kneeL': [14], 'footL': 'flat:8', 'legR': [2, 5, 10], 'kneeR': [10], 'footR': 'flat:8',
}
# ---------- Mutter und Kind / mother and child ----------
# die Rechte haelt die Hand des Kindes, die Linke am Tuch / the right hand holds the child's hand, the left at the shawl
MOTHER = {
    **P.STAND, 'spine': [2, -2, 0], 'chest': [2, 0, 0], 'neck': [6, 0, 0], 'head': [2, 0, -8],
    'armR': [4, 22, -10], 'elbowR': [14], 'handR': [0, 0, 0], 'fingersR': 'grip',
    'armL': [18, 2, 44], 'elbowL': [104], 'handL': [10, 0, 20], 'fingersL': 'fist',
}
# Kind an der Hand: der linke Arm hoch zur Mutter, Blick nach oben / child by the hand: the left arm up to the mother, looking up
CHILD_HELD = {
    **P.STAND, 'spine': [-2, 4, 0], 'chest': [-4, 0, 0], 'neck': [-8, 0, 0], 'head': [-14, 0, 14],
    'clavL': [14, 0], 'armL': [20, 112, 0], 'elbowL': [30], 'handL': [0, 0, 0], 'fingersL': 'grip',
    'armR': [0, 10, -8], 'elbowR': [18], 'fingersR': 'relaxed',
}
# ---------- Kind in der Ruine / the child in the ruin ----------
# hocken: tief in den Knien, die Rechte streckt sich zum Boden / crouching: deep in the knees, the right hand reaches to the ground
CROUCH = {
    'root': [18, 0, 0], 'spine': [16, 0, 0], 'chest': [12, 0, 0], 'neck': [-2, 0, 0], 'head': [6, 0, 0],
    'legL': [112, 16, 6], 'kneeL': [136], 'footL': [-20, 8, 0], 'legR': [104, 14, 6], 'kneeR': [134], 'footR': [-22, 8, 0],
    'armL': [48, 8, 20], 'elbowL': [66], 'handL': [10, 0, 0], 'fingersL': 'relaxed',
    'armR': [50, 6, 0], 'elbowR': [22], 'handR': [0, 0, -40], 'fingersR': 'open',
}
# greifen: die Rechte am Boden, Finger schliessen sich / reaching: the right hand at the ground, the fingers close
CROUCH_REACH = {**CROUCH, 'root': [30, 0, 0], 'spine': [28, 0, -6], 'chest': [18, 0, -8], 'neck': [-10, 0, 0], 'head': [4, 0, -6], 'armR': [40, 4, 0], 'elbowR': [8], 'handR': [10, 0, -50], 'fingersR': 'open',
                'legL': [118, 18, 6], 'kneeL': [140], 'legR': [112, 16, 6], 'kneeR': [140]}
CROUCH_GRASP = {**CROUCH_REACH, 'fingersR': 'grip'}
# aufsehen: die Kreide vor der Brust, der Blick in den Himmel / looking up: the chalk before the chest, eyes to the sky
CROUCH_UP = {**CROUCH, 'spine': [4, 0, 0], 'chest': [-4, 0, 0], 'neck': [-16, 0, 0], 'head': [-26, 0, 6], 'armR': [44, 10, 20], 'elbowR': [112], 'handR': [0, 0, -30], 'fingersR': 'grip'}
# stehen, nach oben sehen / standing, looking up
LOOK_UP = {**P.STAND, 'spine': [-4, 0, 0], 'chest': [-8, 0, 0], 'neck': [-16, 0, 0], 'head': [-22, 0, 0]}
# ---------- Soldat / soldier ----------
# Sturm: weit vorgebeugt im Lauf, Gewehr quer vor dem Leib / charging: leaning far forward at a run, rifle across the body
CHARGE = {
    'root': [20, 0, 0], 'spine': [6, 0, 8], 'chest': [4, 0, 10], 'neck': [-10, 0, -6], 'head': [-12, 0, -8],
    'armR': [-8, 14, 0], 'elbowR': [84], 'handR': [0, 0, 0], 'fingersR': 'grip', 'propR': [180, 0, 0],
    'armL': [46, 4, 26], 'elbowL': [58], 'handL': [0, 0, 0], 'fingersL': 'grip',
    'legL': [62, 4, 4], 'kneeL': [70], 'footL': [10, 4, 0], 'legR': [-34, 4, 4], 'kneeR': [28], 'footR': [-34, 4, 0],
}
# anlegen im Stehen: Gewehr an der Schulter, nach vorn / aiming, standing: rifle at the shoulder, to the front
AIM = {
    'root': [4, -24, 0], 'spine': [2, 0, 10], 'chest': [0, 0, 12], 'neck': [4, -6, 2], 'head': [4, -8, 0],
    'clavR': [4, 4], 'armR': [-8, 16, 0], 'elbowR': [96], 'handR': [0, 0, 0], 'fingersR': 'grip', 'propR': [180, 0, 0],
    'armL': [52, 2, 30], 'elbowL': [50], 'handL': [0, 0, 0], 'fingersL': 'grip',
    'legL': [18, 8, 20], 'kneeL': [14], 'footL': 'flat:10', 'legR': [-14, 8, 10], 'kneeR': [6], 'footR': 'flat:30',
}
# knien und anlegen / kneeling and aiming
AIM_KNEEL = {
    **AIM, 'root': [0, -24, 0], 'legL': [84, 8, 10], 'kneeL': [92], 'footL': 'flat:6', 'legR': [-4, 8, 8], 'kneeR': [112], 'footR': [-50, 0, 0],
}
# Gewehr bei Fuss, wachen / rifle at the order, on guard
ORDER = {
    **P.STAND, 'armR': [6, 10, 0], 'elbowR': [30], 'handR': [0, 0, 0], 'fingersR': 'grip', 'propR': 'up', 'head': [-3, 0, 12],
}
# Fahnentraeger: die Stange in beiden Faeusten vor dem Leib, Kopf erhoben
# standard bearer: the pole in both fists before the body, head raised
BEARER = {
    'root': [-2, 0, 0], 'spine': [-4, 0, 0], 'chest': [-8, 0, 0], 'neck': [-4, 0, 0], 'head': [-10, 0, 0],
    'clavR': [10, 6], 'armR': [88, 6, 30], 'elbowR': [84], 'handR': [0, 0, 0], 'fingersR': 'grip',
    'clavL': [4, 8], 'armL': [40, 2, 34], 'elbowL': [86], 'handL': [0, 0, 0], 'fingersL': 'grip',
    'legL': [8, 10, 12], 'kneeL': [6], 'footL': 'flat:10', 'legR': [-8, 10, 12], 'kneeR': [4], 'footR': 'flat:12',
}
# Fahne mit einer Hand hochgereckt, die andere Faust geballt / the flag thrust up with one hand, the other fist clenched
BEARER_HIGH = {
    **BEARER, 'chest': [-10, 0, -6], 'head': [-16, 0, 6], 'clavR': [18, 0], 'armR': [150, 18, 20], 'elbowR': [30],
    'armL': [-10, 20, -20], 'elbowL': [50], 'fingersL': 'fist',
}
# getroffen: nach hinten gerissen / hit: thrown backward
HIT = {
    'root': [-22, 0, 6], 'spine': [-14, 4, 0], 'chest': [-16, 0, 0], 'neck': [-10, 0, 0], 'head': [-20, 0, 10],
    'armL': [-30, 60, 0], 'elbowL': [40], 'fingersL': 'open', 'armR': [20, 70, 0], 'elbowR': [50], 'fingersR': 'open',
    'legL': [30, 8, 6], 'kneeL': [50], 'footL': [10, 0, 0], 'legR': [-10, 8, 6], 'kneeR': [20], 'footR': 'flat:10',
}
# werfen / zeigen: der rechte Arm weit nach vorn oben / throwing / pointing: the right arm far forward and up
POINT = {
    **P.STAND, 'spine': [-2, 0, -6], 'chest': [-4, 0, -10], 'head': [-6, 0, 0],
    'clavR': [10, 10], 'armR': [96, 10, 0], 'elbowR': [8], 'handR': [0, 0, -60], 'fingersR': 'point',
    'legL': [10, 8, 10], 'kneeL': [8], 'legR': [-10, 8, 12], 'kneeR': [3],
}
# schreiben: der rechte Unterarm liegt auf dem Tisch, die Feder in drei Fingern
# writing: the right forearm rests on the table, the quill in three fingers
WRITE = {
    'spine': [30, 0, 0], 'chest': [18, 0, 0],
    'clavR': [0, 10], 'armR': [22, 14, -38], 'elbowR': [104], 'handR': [-18, 0, -52], 'propR': [50, 0, 90],
    'fingersR': {'thumb1': [-30, 62, 16], 'thumb2': [22], 'thumb3': [26], 'index1': [44, 4], 'index2': [50], 'index3': [26], 'middle1': [56, 0], 'middle2': [62], 'middle3': [34],
                 'ring1': [70, -2], 'ring2': [84], 'ring3': [50], 'pinky1': [76, -6], 'pinky2': [88], 'pinky3': [52]},
    # die linke Hand bleibt unter dem Tisch (ausserhalb des Bilds) / the left hand stays below the table (out of frame)
    'armL': [-30, 10, 0], 'elbowL': [10],
}


def run(phase, lean=14.0, arms=1.0):
    """Lauf, phase 0..1: weite Schritte, Flugphase, Arme gewinkelt gegengleich / run, phase 0..1: long strides, a flight phase, bent arms in opposition"""
    a = math.sin(phase * 2 * math.pi)
    c = math.cos(phase * 2 * math.pi)
    return {
        'root': [lean, 0, 3 * a], 'spine': [4, 0, -8 * a], 'chest': [2, 0, -10 * a], 'neck': [-8, 0, 4 * a], 'head': [-8, 0, 4 * a],
        'legL': [46 * a + 10, 3, 6], 'kneeL': [max(0.0, c) * 86 + 18 + 24 * max(0.0, -a)], 'footL': [-14 * a - 10, 4, 0],
        'legR': [-46 * a + 10, 3, 6], 'kneeR': [max(0.0, -c) * 86 + 18 + 24 * max(0.0, a)], 'footR': [14 * a - 10, 4, 0],
        'armL': [-44 * a * arms, 10, -6], 'elbowL': [84], 'fingersL': 'fist',
        'armR': [44 * a * arms, 10, -6], 'elbowR': [84], 'fingersR': 'fist',
        'pos': (0, 0.07 * abs(a), 0),
    }


def walk(phase, stride=1.0, base=None):
    """Gehen, phase 0..1; base = Pose fuer den Oberkoerper (Tragen, Schieben) / walking, phase 0..1; base = a pose for the upper body (carrying, pushing)"""
    a = math.sin(phase * 2 * math.pi)
    c = math.cos(phase * 2 * math.pi)
    w = {
        'legL': [22 * a * stride, 3, 6], 'kneeL': [max(0.0, c) * 40 * stride + 5], 'footL': [8 * a, 4, 0],
        'legR': [-22 * a * stride, 3, 6], 'kneeR': [max(0.0, -c) * 40 * stride + 5], 'footR': [-8 * a, 4, 0],
        'pos': (0, -0.03 * abs(a), 0),
    }
    if base is None:
        w.update({'root': [3, 0, 2 * a], 'spine': [1, 0, -4 * a], 'chest': [-2, 0, -5 * a], 'head': [-2, 0, 3 * a],
                  'armL': [-16 * a, 8, -8], 'elbowL': [18 + 8 * max(0.0, -a)], 'fingersL': 'relaxed', 'armR': [16 * a, 8, -8], 'elbowR': [18 + 8 * max(0.0, a)], 'fingersR': 'relaxed'})
        return w
    out = dict(base)
    r = list(base.get('root', [0, 0, 0]))
    w['root'] = [r[0], r[1], r[2] + 2 * a]
    if 'legL' in base:
        # die Beine der Grundpose geben die Schrittlage vor: nur der Schwung kommt dazu / the base pose's legs set the stance: only the swing is added
        ll, lr = list(base['legL']), list(base['legR'])
        w['legL'] = [ll[0] * 0.3 + 26 * a * stride + 8, ll[1], ll[2]]
        w['legR'] = [lr[0] * 0.3 - 26 * a * stride + 8, lr[1], lr[2]]
        w['kneeL'] = [max(0.0, c) * 46 * stride + 12]
        w['kneeR'] = [max(0.0, -c) * 46 * stride + 12]
        w['footL'] = [8 * a - 6, 4, 0]
        w['footR'] = [-8 * a - 6, 4, 0]
    out.update(w)
    return out


def idle(seed=0.0, breath=1.0, sway=1.0, look=1.0):
    """
    Kleine Bewegung fuer Wartende: Atmen, Gewicht verlagern, der Kopf wandert langsam (jede Figur mit eigener Phase).
    Small motion for people waiting: breathing, shifting the weight, the head drifts slowly (each figure with its own phase).
    """
    ph = (seed * 0.6180339) % 1.0
    r1, r2 = 0.21 + 0.07 * ((seed * 0.37) % 1.0), 0.13 + 0.05 * ((seed * 0.73) % 1.0)

    def fn(t):
        k = (0.5 - 0.5 * math.cos((t * 0.34 + ph) * 2 * math.pi)) * breath
        a = math.sin((t * r2 + ph) * 2 * math.pi) * sway
        b = math.sin((t * r1 + ph * 1.7) * 2 * math.pi) * look
        b2 = math.sin((t * r1 * 0.53 + ph * 0.4) * 2 * math.pi) * look
        return {'chest': [-1.4 * k, -0.5 * a, 0.6 * a], 'clavL': [2.0 * k, 0], 'clavR': [2.0 * k, 0], 'spine': [0.4 * a, 1.2 * a, 0.5 * a], 'root': [0, 0, -0.9 * a],
                'neck': [0.8 * k + 1.5 * b2, 0, 3.0 * b], 'head': [2.0 * b2, 0.8 * a, 7.0 * b + 3.0 * b2],
                'scale': {'chest': (1 + 0.016 * k, 1 + 0.006 * k, 1 + 0.028 * k)}}
    return fn


def pump(rate=1.6, amount=1.0, phase=0.0, side='R'):
    """Die erhobene Faust stoesst im Takt nach oben / the raised fist punches upward in time"""
    def fn(t):
        u = (t * rate + phase) % 1.0
        k = (math.sin(min(1.0, u / 0.35) * math.pi) ** 2 if u < 0.35 else 0.0) * amount
        return {'arm' + side: [6 * k, 0, 0], 'elbow' + side: [-26 * k], 'clav' + side: [5 * k, 0], 'chest': [-2 * k, 0, 0], 'head': [-3 * k, 0, 0]}
    return fn


def knock(rate=2.2, amount=1.0, phase=0.0):
    """Klopfen: die rechte Faust schlaegt gegen das Tor, der Koerper geht mit / knocking: the right fist beats the gate, the body follows"""
    def fn(t):
        u = (t * rate + phase) % 1.0
        k = (math.sin(min(1.0, u / 0.4) * math.pi) if u < 0.4 else 0.0) * amount
        return {'elbowR': [34 * k], 'armR': [-10 * k, 0, 0], 'chest': [-3 * k, 0, 4 * k], 'elbowL': [10 * (1 - k)], 'head': [2 * k, 0, 0]}
    return fn


def mirror(pose):
    """
    Pose spiegeln (links <-> rechts): Knochen mit L / R tauschen, seitliche Winkel der Mitte (neigen, drehen, rollen)
    umkehren. / mirror a pose (left <-> right): swap the bones with L / R, flip the lateral angles of the centre line
    (lean, turn, roll).
    """
    out = {}
    for k, v in pose.items():
        if k in ('fingersL', 'fingersR'):
            out['fingers' + ('R' if k.endswith('L') else 'L')] = v
        elif k in ('root', 'spine', 'chest', 'neck', 'head') and not isinstance(v, str):
            v = list(v) + [0.0] * (3 - len(v))
            out[k] = [v[0], -v[1], -v[2]]
        elif k == 'pos':
            out[k] = (-v[0], v[1], v[2])
        elif k.endswith('L') or k.endswith('R'):
            out[k[:-1] + ('R' if k.endswith('L') else 'L')] = v
        else:
            out[k] = v
    return out
