"""
Posen der vier weiteren Anfuehrer (Anime-Schnitt, Stufe B1) als Tabellen wie fv/poses.py: je Knochen die Gelenkwinkel
in Grad, nicht genannte Knochen bleiben in der Bindehaltung. Bedeutung der Winkel: fv/poses.py und FILM-GUIDE.md.
Poses of the four further leaders (anime cut, stage B1) as tables like fv/poses.py: joint angles in degrees per bone,
bones not named stay in the bind pose. Meaning of the angles: fv/poses.py and FILM-GUIDE.md.
"""
from .poses import STAND

# ---------- Dravon: Kommandant Voss / Commander Voss ----------
# Auf der Mauerkrone: breitbeinig, die Haende auf dem Ruecken (die Rechte haelt den Kommandostab quer), Brust heraus,
# der Kopf leicht gesenkt zum Hof / on the wall top: legs apart, hands behind the back (the right holds the command baton
# across), chest out, the head lowered slightly towards the yard
DRAVON_WALL = {
    **STAND, 'root': [-1, 0, 0], 'spine': [-3, 0, 0], 'chest': [-7, 0, 0], 'neck': [5, 0, 0], 'head': [3, 0, 0],
    'clavL': [-2, -8], 'armL': [-36, 19, -89], 'elbowL': [93], 'handL': [16, 0, 0], 'fingersL': 'grip',
    'clavR': [-2, -8], 'armR': [-34, 16, -87], 'elbowR': [77], 'handR': [10, 0, -45], 'fingersR': 'fist',
    'legL': [0, 13, 12], 'kneeL': [2], 'footL': 'flat:4', 'legR': [0, 13, 12], 'kneeR': [2], 'footR': 'flat:4',
}
# derselbe Stand, der Kopf zur Seite gedreht und gesenkt (er mustert die Reihen im Hof) / the same stance, the head turned
# to the side and lowered (he inspects the ranks in the yard)
DRAVON_WATCH = {**DRAVON_WALL, 'spine': [-2, 0, 2], 'chest': [-6, 0, 3], 'neck': [7, 0, 12], 'head': [8, -2, 22]}
# Befehl: die Rechte hebt den Kommandostab aufrecht vor die Schulter und neigt ihn zum Hof, die Linke bleibt auf dem
# Ruecken / order: the right hand raises the command baton upright in front of the shoulder and tips it towards the
# yard, the left stays behind the back
DRAVON_ORDER = {
    **DRAVON_WALL, 'spine': [-2, 0, -3], 'chest': [-6, 0, -6], 'neck': [4, 0, 4], 'head': [1, 0, 6],
    'clavR': [3, 4], 'armR': [16, 34, -2], 'elbowR': [88], 'handR': [0, -30, 40], 'fingersR': 'fist',
}

# ---------- Velkar: Direktor Kesh / Director Kesh ----------
# Auf der Glasbruecke: leicht vorgebeugt, die Linke flach auf dem Gelaender, die Rechte hebt das leuchtende Probenglas
# neben den Kopf, der Blick folgt dem Glas / on the glass bridge: leaning forward a little, the left hand flat on the
# rail, the right raises the glowing sample vial beside the head, the eyes follow the vial
KESH_BRIDGE = {
    **STAND, 'root': [2, 0, 0], 'spine': [4, 0, -3], 'chest': [2, 0, -6], 'neck': [8, 0, -8], 'head': [-13, 3, -18],
    'clavL': [0, 6], 'armL': [-5, 25, -4], 'elbowL': [98], 'handL': [10, 0, -90], 'fingersL': 'relaxed',
    'clavR': [10, 0], 'armR': [49, 52, -13], 'elbowR': [129], 'handR': [-28, -25, 58], 'fingersR': 'grip',
    'legL': [5, 5, 10], 'kneeL': [8], 'footL': 'flat:6', 'legR': [-4, 5, 12], 'kneeR': [2], 'footR': 'flat:8',
}
# davor: das Glas tief vor der Brust, der Kopf gesenkt (er prueft die Probe) / before: the vial low in front of the
# chest, the head lowered (he examines the sample)
KESH_STUDY = {
    **KESH_BRIDGE, 'spine': [6, 0, -1], 'chest': [4, 0, -2], 'neck': [10, 0, -2], 'head': [10, 0, -6],
    'armL': [2, 22, -7], 'elbowL': [98],
    'clavR': [0, 4], 'armR': [25, -16, -12], 'elbowR': [115], 'handR': [6, -25, -11],
}

# ---------- Alvenia: Hohepriesterin Valen / High Priestess Valen ----------
# Grundstellung: das Schwert haengt lotrecht in der rechten Faust / at ease: the sword hangs plumb in the right fist
VALEN_STAND = {**STAND, 'sword': 'up', 'fingersR': 'fist', 'armR': [6, 12, -8], 'elbowR': [30], 'handR': [0, 0, -50]}
# Wache: das Schwert vor sich auf den Boden gestuetzt, beide Haende am Griff (die Linke ueber der Rechten), Brust
# heraus, der Blick nach oben / vigil: the sword planted on the ground in front of her, both hands on the grip (the
# left above the right), chest out, the eyes raised
VALEN_VIGIL = {
    **STAND, 'sword': 'up', 'root': [-1, 0, 0], 'spine': [-3, 0, 0], 'chest': [-6, 0, 0], 'neck': [-4, 0, 0], 'head': [-13, 0, 0],
    'clavL': [2, 8], 'armL': [14, 8, -35], 'elbowL': [107], 'handL': [-2, -25, 23], 'fingersL': 'grip',
    'clavR': [2, 8], 'armR': [5, 5, -32], 'elbowR': [97], 'handR': [5, -13, 15], 'fingersR': 'grip',
    'legL': [0, 9, 10], 'kneeL': [2], 'footL': 'flat:6', 'legR': [0, 9, 10], 'kneeR': [2], 'footR': 'flat:6',
}
# Gebet davor: derselbe Stand, der Kopf gesenkt (die Augen geschlossen), die Haende locker am Griff
# prayer before: the same stance, the head bowed (eyes closed), the hands loose on the grip
VALEN_PRAY = {**VALEN_VIGIL, 'neck': [8, 0, 0], 'head': [15, 0, 0], 'fingersL': 'relaxed', 'fingersR': 'relaxed'}

# ---------- Meridon: Admiralin Nerezza / Admiral Nerezza ----------
# Auf der Brueckennock: Gewicht auf dem linken Bein, die rechte Faust in der Huefte, die Linke haelt das Fernrohr gesenkt,
# der Kopf zum Horizont gedreht, Kinn gehoben / on the bridge wing: weight on the left leg, the right fist on the hip,
# the left hand holds the telescope lowered, the head turned to the horizon, chin raised
NEREZZA_DECK = {
    **STAND, 'root': [-1, 0, 3], 'spine': [-3, 3, -3], 'chest': [-6, 2, -6], 'neck': [0, 0, -8], 'head': [-6, -2, -16],
    'clavR': [4, -4], 'armR': [-40, 56, -26], 'elbowR': [112], 'handR': [44, 22, -3], 'fingersR': 'fist',
    'clavL': [0, 0], 'armL': [14, 14, -6], 'elbowL': [34], 'handL': [0, -10, -30], 'fingersL': 'grip',
    'legL': [-2, 3, 8], 'kneeL': [2], 'footL': 'flat:6', 'legR': [10, 12, 22], 'kneeR': [14], 'footR': 'flat:18',
}
# Ausschau: das Fernrohr am linken Auge, der Kopf geradeaus / look-out: the telescope at the left eye, the head straight
NEREZZA_SPY = {
    **NEREZZA_DECK, 'spine': [-2, 1, 2], 'chest': [-4, 0, 4], 'neck': [0, 0, 0], 'head': [-2, 0, 0],
    'clavL': [10, 6], 'armL': [89, 2, -18], 'elbowL': [96], 'handL': [-5, -10, 4], 'fingersL': 'grip',
}
# Muenzspiel: die Rechte waagerecht vor der Brust, Handruecken oben, die Finger leicht gebeugt
# coin play: the right hand level in front of the chest, back of the hand up, the fingers slightly bent
NEREZZA_COIN = {
    **NEREZZA_DECK, 'head': [6, -2, -10],
    'clavR': [2, 6], 'armR': [22, 3, -29], 'elbowR': [101], 'handR': [36, 10, -60],
    'fingersR': {'thumb1': [-30, 50, 0], 'thumb2': [12], 'thumb3': [14], 'index1': [16, 6], 'index2': [22], 'index3': [14], 'middle1': [12, 1], 'middle2': [20], 'middle3': [12],
                 'ring1': [16, -4], 'ring2': [22], 'ring3': [14], 'pinky1': [22, -10], 'pinky2': [26], 'pinky3': [16]},
}

# ---------- Soldaten der vier Voelker / soldiers of the four peoples ----------
# Gewehr bei Fuss: der Kolben neben dem rechten Fuss, die Rechte am Lauf ('prop' steht lotrecht), die Linke an der Hosennaht
# order arms: the butt beside the right foot, the right hand on the barrel ('prop' stands plumb), the left at the trouser seam
TROOP_ORDER = {
    **STAND, 'prop': 'up', 'chest': [-5, 0, 0], 'head': [-3, 0, 0],
    'armR': [8, 12, -4], 'elbowR': [20], 'handR': [0, 0, -30], 'fingersR': 'grip',
    'armL': [-2, 8, -8], 'elbowL': [10], 'fingersL': 'fist', 'legL': [0, 5, 10], 'legR': [0, 5, 10],
}
# Ruehrt euch: die Haende am Koppel / at ease: the hands at the belt
TROOP_EASE = {
    **STAND, 'head': [-3, 0, 0], 'armL': [-4, 12, -18], 'elbowL': [48], 'handL': [14, 0, 10], 'fingersL': 'fist',
    'armR': [-4, 12, -18], 'elbowR': [48], 'handR': [14, 0, 10], 'fingersR': 'fist', 'legL': [0, 7, 10], 'legR': [0, 7, 10],
}
# Offizier: die Linke auf dem Ruecken, die Rechte haelt den Stab aufrecht vor der Schulter
# officer: the left hand behind the back, the right holds the baton upright in front of the shoulder
TROOP_OFFICER = {
    **STAND, 'prop': 'up', 'chest': [-7, 0, 0], 'head': [-3, 0, 8],
    'armL': [-36, 19, -89], 'elbowL': [93], 'handL': [16, 0, 0], 'fingersL': 'fist',
    'armR': [20, 10, -6], 'elbowR': [96], 'handR': [0, -10, 0], 'fingersR': 'fist', 'legL': [0, 9, 10], 'legR': [0, 9, 10],
}
# Techniker: das Messgeraet vor der Brust, der Blick darauf / technician: the meter in front of the chest, eyes on it
TROOP_TECH = {
    **STAND, 'prop': 'up', 'chest': [2, 0, -4], 'neck': [8, 0, -6], 'head': [10, 0, -8],
    'armR': [24, 4, -24], 'elbowR': [104], 'handR': [0, -10, 0], 'fingersR': 'grip',
    'armL': [18, 2, -30], 'elbowL': [96], 'handL': [0, 0, -20], 'fingersL': 'point',
}
# Paladin kniet: rechtes Knie am Boden, linker Fuss vorn, das Schwert vor sich aufgestellt ('prop' lotrecht), die
# Linke auf dem linken Knie, der Kopf gesenkt / a paladin kneels: right knee on the ground, left foot in front, the
# sword stood up in front ('prop' plumb), the left hand on the left knee, the head bowed
TROOP_KNEEL = {
    'prop': 'up', 'root': [4, 0, 0], 'spine': [2, 0, 0], 'chest': [-2, 0, 0], 'neck': [8, 0, 0], 'head': [12, 0, 0],
    'legL': [86, 6, 4], 'kneeL': [92], 'footL': 'flat:4',
    'legR': [-6, 6, 4], 'kneeR': [98], 'footR': [-62, 0, 0],
    'clavR': [4, 6], 'armR': [62, 4, -30], 'elbowR': [92], 'handR': [0, -12, 20], 'fingersR': 'grip',
    'armL': [44, 6, -8], 'elbowL': [58], 'handL': [20, 0, -70], 'fingersL': 'relaxed',
}
# Paladin steht: das Schwert vor dem rechten Fuss aufgestellt, die Rechte am Griff / a paladin stands: the sword stood
# up in front of the right foot, the right hand on the grip
TROOP_SWORD = {**TROOP_ORDER, 'armR': [22, 8, -10], 'elbowR': [64], 'handR': [0, -8, 0]}
