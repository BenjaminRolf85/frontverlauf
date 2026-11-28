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
    'clavR': [3, 4], 'armR': [22, 12, -6], 'elbowR': [92], 'handR': [0, -26, 4], 'fingersR': 'fist',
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
