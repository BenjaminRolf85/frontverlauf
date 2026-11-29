"""
Bausteine fuer Akt III (Verdan, Anime-Schnitt): die Soldaten der fuenf Voelker (Zivilsoldat aus figureCivil.ts, je Volk
umgefaerbt), ihre Banner (web/figureVerdan.ts) an der Stange in zwei Haenden, das Reichsbanner an der Leine des Mastes,
Wind, der zwischen schlaffem Haengen und vollem Wehen mischt (das Tuch entfaltet sich), Seile als duenne Schlaeuche,
Posen fuer Hissen, Ziehen und Schlafen, das gemeinsame Land (Felder, Fluss, Doerfer) als Maler an Weltkoordinaten.
Parts for act III (Verdan, anime cut): the soldiers of the five peoples (the civil soldier from figureCivil.ts,
recoloured per people), their banners (web/figureVerdan.ts) on a pole in two hands, the realm banner on the mast's
halyard, wind that blends between hanging limp and flying fully (the cloth unfurls), ropes as thin tubes, poses for
hoisting, hauling and sleeping, the shared land (fields, river, villages) as a painter at world coordinates.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from . import anime as A
from . import figure as F
from . import lib as L
from . import people as PE
from . import poses as P
from . import world as W

# Reihenfolge der Fahnentraeger von links / the bearers' order from the left
PEOPLES = ('dravon', 'velkar', 'korvat', 'alvenia', 'meridon')


def uniform(f):
    """
    Uniform je Volk fuer den umgefaerbten Zivilsoldaten (Rock, Hose, Helm, Ausruestung), nur aus Tokens gemischt.
    Uniform per people for the recoloured civil soldier (coat, trousers, helmet, gear), mixed from tokens only.
    """
    c = A.cmix
    return {
        'korvat': {'top': c('korvatRed', 'red700', 0.35), 'bottom': c('korvatOlive', 'ink700', 0.35), 'hat': c('korvatOlive', 'olive600', 0.3), 'second': c('khaki500', 'korvatOlive', 0.4)},
        'dravon': {'top': c('dravonCamo', 'olive600', 0.25), 'bottom': c('dravonCamo', 'ink800', 0.45), 'hat': c('dravonBlack', 'ink800', 0.2), 'second': c('dravonGold', 'timber600', 0.45)},
        'velkar': {'top': c('velkarFrost', 'velkarIce', 0.3), 'bottom': c('velkarTealDeep', 'ink700', 0.3), 'hat': c('velkarTeal', 'velkarIce', 0.35), 'second': c('velkarTealDeep', 'smoke700', 0.2)},
        'alvenia': {'top': c('alveniaRoyal', 'alveniaBlue', 0.25), 'bottom': c('alveniaRoyalDeep', 'ink700', 0.2), 'hat': c('alveniaPlate', 'alveniaWhite', 0.3), 'second': c('alveniaGold', 'timber600', 0.25)},
        'meridon': {'top': c('meridonTeal', 'ink700', 0.25), 'bottom': c('ink700', 'meridonTeal', 0.25), 'hat': c('meridonOrange', 'red700', 0.2), 'second': c('meridonOrange', 'timber600', 0.4)},
        'verdan': {'top': c('verdanRed', 'red700', 0.3), 'bottom': c('verdanStoneDark', 'ink700', 0.3), 'hat': c('verdanWhite', 'verdanStone', 0.35), 'second': c('verdanWhite', 'paper200', 0.3)},
    }[f]


# ---------- Wind / wind ----------
class WindMix:
    """
    Tuch zwischen Haengen (k = 0: das Tuch faellt an der Stange herab) und Wehen (k = 1). Beide Richtungen liegen in
    Modellkoordinaten der Fahne und werden je Bild aus der Welt umgerechnet (die Stange kippt beim Hissen).
    Cloth between hanging (k = 0: the cloth falls down along the pole) and flying (k = 1). Both directions are in the
    flag's model coordinates and are converted from the world per frame (the pole tilts while hoisting).
    """

    def __init__(self, fly, hang_len, phase=0.0, strength=0.34, wave=0.2):
        self.fly = F.Wind((-1, 0, 0.1), strength, wave, speed=1.5, phase=phase)
        self.hang = F.Wind((1, -1, 0), hang_len * 1.4, 0.06, speed=0.9, gust=0.0, lift=0.0, phase=phase + 1.3)
        self.k = 1.0
        self.world_fly = Vector(fly).normalized()

    def orient(self, rot3):
        """rot3: Drehung Modell-Ort -> Welt (3x3); setzt beide Windrichtungen / rot3: rotation model place -> world (3x3); sets both wind directions"""
        inv = rot3.transposed()

        def model(v):
            lv = inv @ Vector(v)
            # Blender (x, y, z) -> Modell (x, z, -y) / Blender -> model
            return np.array([lv.x, lv.z, -lv.y], np.float64)
        for wnd, d in ((self.fly, model(self.world_fly)), (self.hang, model((0, 0, -1)) + np.array([1.0, 0, 0]))):
            n = np.linalg.norm(d)
            if n < 1e-6:
                continue
            wnd.d = d / n
            side = np.cross(wnd.d, (0, 1, 0))
            wnd.side = side / max(np.linalg.norm(side), 1e-9)

    def disp(self, Pm, cloth, t):
        k = L.clamp(self.k)
        if k >= 0.999:
            return self.fly.disp(Pm, cloth, t)
        if k <= 0.001:
            return self.hang.disp(Pm, cloth, t)
        # im Uebergang schlaegt das Tuch aus: der Wind zieht es in Wellen auf / in the transition the cloth swings out: the wind pulls it open in waves
        a = self.hang.disp(Pm, cloth, t)
        b = self.fly.disp(Pm, cloth, t)
        kk = k * k * (3 - 2 * k)
        return a * (1 - kk) + b * kk


def frame_from_axis(axis, side=(1.0, 0.0, 0.0)):
    """Drehung, die die Modell-Hochachse (Blender z) auf axis legt und x moeglichst nach side / rotation putting the model's up axis (Blender z) onto axis, x towards side"""
    z = Vector(axis).normalized()
    x = Vector(side) - z * Vector(side).dot(z)
    if x.length < 1e-6:
        x = Vector((0, 1, 0)) - z * z.y
    x.normalize()
    y = z.cross(x)
    return Matrix((x, y, z)).transposed()


class Standard:
    """
    Banner eines Volkes an der Stange (fig_verdan_banner_<volk>, Stange 4,6 Einheiten): die Stange laeuft durch beide
    Haende des Traegers (untere Hand gripL, obere Hand gripR), der Fuss der Stange liegt foot_below Meter unter der
    unteren Hand. unfurl(t) -> 0..1 mischt Haengen und Wehen.
    A people's banner on its pole (fig_verdan_banner_<people>, pole 4.6 units): the pole runs through both of the
    bearer's hands (lower hand gripL, upper hand gripR), the pole's foot lies foot_below metres under the lower hand.
    unfurl(t) -> 0..1 blends hanging and flying.
    """

    def __init__(self, shot, people, bearer, height=3.4, foot_below=0.75, wind=(-1, 0, 0.1), unfurl=None, phase=0.0, lower='gripL', upper='gripR'):
        self.wind = WindMix(wind, 2.25, phase=phase)
        self.fig = F.Figure(shot, ['fig_verdan_banner_%s' % people], height=height, wind=self.wind, ground=(), crease_k=1.2, name='banner_%s' % people)
        self.fig.no_rim('fig_verdan_banner_%s' % people)
        self.bearer, self.lower, self.upper = bearer, lower, upper
        self.foot_below = foot_below
        self.unfurl = unfurl or (lambda t: 1.0)
        self.root = self.fig.root

    def update(self, t):
        a = self.bearer.world(self.lower)
        b = self.bearer.world(self.upper)
        axis = (b - a)
        if axis.length < 1e-4:
            axis = Vector((0, 0, 1))
        axis.normalize()
        if axis.z < 0:
            axis = -axis
        rot = frame_from_axis(axis)
        self.root.rotation_euler = rot.to_euler()
        self.root.location = a - axis * self.foot_below
        self.wind.orient(rot)
        self.wind.k = self.unfurl(t)
        self.fig.update(t)

    def top(self):
        return self.fig.world('top')


class Realm:
    """
    Reichsbanner an der Leine (fig_verdan_realm): die Liek steht senkrecht am Mast, ihr Fuss auf Hoehe z(t).
    The realm banner on the halyard (fig_verdan_realm): the hoist stands plumb at the mast, its foot at height z(t).
    """

    def __init__(self, shot, at, height=1.5, wind=(-1, 0, 0.1), z=None, unfurl=None, phase=0.0):
        self.wind = WindMix(wind, 3.0, phase=phase, strength=0.42, wave=0.24)
        self.fig = F.Figure(shot, ['fig_verdan_realm'], height=height, wind=self.wind, ground=(), crease_k=1.2, name='realm')
        self.fig.no_rim('fig_verdan_realm')
        self.at = Vector(at)
        self.z = z or (lambda t: self.at.z)
        self.unfurl = unfurl or (lambda t: 1.0)
        self.root = self.fig.root
        self.h = height

    def update(self, t):
        rot = frame_from_axis((0, 0, 1))
        self.root.rotation_euler = rot.to_euler()
        self.root.location = (self.at.x, self.at.y, self.z(t))
        self.wind.orient(rot)
        self.wind.k = self.unfurl(t)
        self.fig.update(t)


# ---------- Seile / ropes ----------
class Rope:
    """
    Seil als duenner Schlauch durch eine Punktfolge, je Bild neu gesetzt; dunkle flache Farbe (liest sich wie ein
    Tuschestrich). / A rope as a thin tube through a sequence of points, reset per frame; a dark flat colour (reads like
    an ink stroke).
    """

    def __init__(self, shot, name, n, radius, color, sides=5):
        self.n, self.r, self.s = n, radius, sides
        verts = [(0.0, 0.0, 0.0)] * (n * sides)
        faces = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(n - 1) for j in range(sides)]
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        me.materials.append(W.flat_mat(name + '_m', color, shadow=True))
        ob = bpy.data.objects.new(name, me)
        shot.sc.collection.objects.link(ob)
        self.me, self.ob = me, ob

    def set(self, pts):
        """pts: Liste von Punkten; wird auf n Punkte gleichmaessig verteilt / pts: list of points, resampled to n points evenly"""
        P_ = np.asarray([tuple(p) for p in pts], np.float64)
        seg = np.linalg.norm(np.diff(P_, axis=0), axis=1)
        s = np.concatenate([[0], np.cumsum(seg)])
        u = np.linspace(0, s[-1], self.n)
        Q = np.stack([np.interp(u, s, P_[:, k]) for k in range(3)], 1)
        out = []
        for i in range(self.n):
            d = Q[min(i + 1, self.n - 1)] - Q[max(i - 1, 0)]
            d = d / max(np.linalg.norm(d), 1e-9)
            a = np.cross(d, (0, 0, 1)) if abs(d[2]) < 0.9 else np.cross(d, (1, 0, 0))
            a /= np.linalg.norm(a)
            b = np.cross(d, a)
            for j in range(self.s):
                ang = j / self.s * 2 * math.pi
                out.append(Q[i] + (a * math.cos(ang) + b * math.sin(ang)) * self.r)
        self.me.vertices.foreach_set('co', np.asarray(out, np.float32).ravel())
        self.me.update()


def sag(a, b, drop, n=12):
    """Durchhang zwischen zwei Punkten (Kettenlinie genaehert) / sag between two points (approximate catenary)"""
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, i / (n - 1)) - Vector((0, 0, drop * 4 * (i / (n - 1)) * (1 - i / (n - 1)))) for i in range(n)]


# ---------- Posen / poses ----------
# Hissen: die Stange liegt schraeg vor dem Leib (Fuss am Boden vorn), die rechte Hand unten, die linke oben
# hoisting: the pole lies slanted before the body (foot on the ground in front), the right hand low, the left hand high
HOIST_LOW = {
    'root': [14, 0, 0], 'spine': [12, 0, 0], 'chest': [8, 0, 0], 'neck': [-4, 0, 0], 'head': [-10, 0, 0],
    'clavR': [4, 8], 'armR': [42, 10, 20], 'elbowR': [40], 'handR': [0, 0, 0], 'fingersR': 'grip',
    'clavL': [8, 10], 'armL': [78, 4, 30], 'elbowL': [30], 'handL': [0, 0, 0], 'fingersL': 'grip',
    'legL': [34, 8, 10], 'kneeL': [30], 'footL': 'flat:8', 'legR': [-16, 8, 12], 'kneeR': [12], 'footR': 'flat:14',
    'pos': (0, -0.06, 0),
}
# Stemmen: halb hoch, der Koerper legt sich nach hinten / heaving: half way up, the body leans back
HOIST_HEAVE = {
    'root': [-4, 0, 0], 'spine': [-6, 0, 0], 'chest': [-6, 0, 0], 'neck': [-6, 0, 0], 'head': [-16, 0, 0],
    'clavR': [6, 6], 'armR': [52, 8, 26], 'elbowR': [70], 'handR': [0, 0, 0], 'fingersR': 'grip',
    'clavL': [14, 8], 'armL': [118, 6, 24], 'elbowL': [34], 'handL': [0, 0, 0], 'fingersL': 'grip',
    'legL': [24, 8, 10], 'kneeL': [22], 'footL': 'flat:8', 'legR': [-14, 8, 12], 'kneeR': [10], 'footR': 'flat:14',
    'pos': (0, -0.04, 0),
}
# Stehen mit der senkrechten Stange: die rechte Faust vor dem Bauch, die linke ueber dem Kopf, Blick hinauf
# standing with the plumb pole: the right fist before the belly, the left above the head, eyes up
HOIST_HIGH = {
    'root': [-2, 0, 0], 'spine': [-4, 0, 0], 'chest': [-8, 0, 0], 'neck': [-6, 0, 0], 'head': [-14, 0, 0],
    'clavR': [8, 6], 'armR': [56, 6, 30], 'elbowR': [84], 'handR': [0, 0, 0], 'fingersR': 'grip',
    'clavL': [16, 6], 'armL': [146, 10, 20], 'elbowL': [18], 'handL': [0, 0, 0], 'fingersL': 'grip',
    'legL': [10, 10, 12], 'kneeL': [6], 'footL': 'flat:10', 'legR': [-8, 10, 12], 'kneeR': [4], 'footR': 'flat:12',
}
# Ziehen an der Leine, Hand ueber Hand: A = links oben greift, rechts zieht nach unten; B gegengleich
# hauling the halyard hand over hand: A = left reaches up, right pulls down; B the other way round
HAUL_A = {
    'root': [-14, 0, 0], 'spine': [-6, 0, 0], 'chest': [-4, 0, 0], 'neck': [-8, 0, 0], 'head': [-18, 0, 0],
    'clavL': [18, 6], 'armL': [150, 4, 10], 'elbowL': [14], 'handL': [0, 0, -20], 'fingersL': 'grip',
    'clavR': [2, 4], 'armR': [40, 6, 20], 'elbowR': [70], 'handR': [0, 0, -10], 'fingersR': 'grip',
    'legL': [34, 8, 6], 'kneeL': [36], 'footL': 'flat:8', 'legR': [-22, 8, 10], 'kneeR': [26], 'footR': 'flat:12',
    'pos': (0, -0.1, -0.06),
}
HAUL_B = {
    **HAUL_A, 'root': [-20, 0, 0], 'spine': [-8, 0, 0], 'head': [-14, 0, 0],
    'clavL': [2, 4], 'armL': [44, 6, 20], 'elbowL': [66], 'handL': [0, 0, -10],
    'clavR': [18, 6], 'armR': [148, 4, 10], 'elbowR': [16], 'handR': [0, 0, -20],
    'legL': [38, 8, 6], 'kneeL': [44], 'pos': (0, -0.13, -0.1),
}


# Lage der Stange beim Hissen, im Ort der Figur (vorn = -y, rechts = -x, Meter): (untere Hand, Neigung nach vorn und
# nach rechts in Grad, Abstand der oberen Hand entlang der Stange)
# the pole while hoisting, in the figure's frame (front = -y, right = -x, metres): (lower hand, tilt forward and to the
# right in degrees, distance of the upper hand along the pole)
HOIST_POLE = {
    'low': ((-0.14, -0.34, 0.9), 38.0, -30.0, 0.5),
    'heave': ((-0.16, -0.34, 1.0), 18.0, -10.0, 0.6),
    'high': ((-0.2, -0.3, 1.04), 2.0, 2.0, 0.68),
}


def pole_axis(tilt_f, tilt_r):
    a, b = math.radians(tilt_f), math.radians(tilt_r)
    v = Vector((-math.tan(b), -math.tan(a), 1.0))
    return v.normalized()


def hoist_poses(fig):
    """
    Schluesselposen des Hissens: beide Haende werden mit reach() auf die Stange gestellt (rechts unten, links oben).
    Die Winkel gelten fuer alle Traeger desselben Modells; fig steht dafuer kurz am Ursprung ohne Drehung.
    Key poses of the hoist: both hands are put onto the pole with reach() (right low, left high). The angles hold for
    all bearers of the same model; fig stands at the origin without rotation for this moment.
    """
    loc, rot = fig.root.location.copy(), fig.root.rotation_euler.copy()
    fig.root.location = (0.0, 0.0, 0.0)
    fig.root.rotation_euler = (0.0, 0.0, 0.0)
    out = {}
    for key, base in (('low', HOIST_LOW), ('heave', HOIST_HEAVE), ('high', HOIST_HIGH)):
        lo, tf, tr, gap = HOIST_POLE[key]
        lo = Vector(lo)
        up = lo + pole_axis(tf, tr) * gap
        # die rechte Hand oben (die Stange steht rechts vom Traeger, das Tuch weht von ihm weg), die linke greift unten
        # quer vor dem Leib: so bleibt das Gesicht frei / the right hand high (the pole stands right of the bearer, the
        # cloth flies away from him), the left grips low across the body: the face stays clear
        from . import poses_people as PP
        pose, e1 = PE.reach(fig, PP.mirror(base), lo, mark='gripL', side='L', lean=False)
        pose, e2 = PE.reach(fig, pose, up, mark='gripR', side='R', lean=False)
        fig.set_pose(pose)
        fig.update(0.0)
        e1 = (fig.world('gripL') - lo).length
        print('HOIST %s reach R %.3f L %.3f' % (key, e1, e2), flush=True)
        out[key] = pose
    fig.root.location, fig.root.rotation_euler = loc, rot
    return out


# Ziehen: Haende auf der Leine im Ort der Figur (vorn = -y): obere Hand, untere Hand / hauling: hands on the line in the figure's frame
HAUL_HANDS = ((0.02, -0.4, 1.74), (-0.02, -0.3, 1.0))


def haul_poses(fig):
    """HAUL_A / HAUL_B mit reach(): A = links oben, rechts unten; B umgekehrt / HAUL_A / HAUL_B with reach(): A = left high, right low; B the other way"""
    loc, rot = fig.root.location.copy(), fig.root.rotation_euler.copy()
    fig.root.location = (0.0, 0.0, 0.0)
    fig.root.rotation_euler = (0.0, 0.0, 0.0)
    out = []
    for base, (up_side, lo_side) in ((HAUL_A, ('L', 'R')), (HAUL_B, ('R', 'L'))):
        hi, lo = Vector(HAUL_HANDS[0]), Vector(HAUL_HANDS[1])
        hi.x *= 1 if up_side == 'L' else -1
        lo.x *= 1 if up_side == 'L' else -1
        pose, e1 = PE.reach(fig, base, hi, mark='grip' + up_side, side=up_side, lean=False)
        pose, e2 = PE.reach(fig, pose, lo, mark='grip' + lo_side, side=lo_side, lean=False)
        print('HAUL reach %.3f %.3f' % (e1, e2), flush=True)
        out.append(pose)
    fig.root.location, fig.root.rotation_euler = loc, rot
    return out


def haul(poses, rate=0.9, phase=0.0):
    """Pose fuer den Zug zur Zeit t: Hand ueber Hand, der Zug ruckt, das Greifen geht schneller / pose of the haul at time t: hand over hand, the pull jerks, the reach is quicker"""
    a, b = poses

    def fn(t):
        u = (t * rate + phase) % 1.0
        # erste Haelfte: A -> B (ziehen, langsam), zweite: B -> A (greifen) / first half: A -> B (pull), second: B -> A (reach)
        k = L.ease_io(u / 0.62) if u < 0.62 else 1.0 - L.ease_io((u - 0.62) / 0.38)
        return _mix(a, b, k)
    return fn


def _mix(a, b, k):
    out = {}
    for key in set(a) | set(b):
        va, vb = a.get(key, b.get(key)), b.get(key, a.get(key))
        if isinstance(va, str) or isinstance(vb, str):
            out[key] = va if k < 0.5 else vb
        elif key == 'pos':
            out[key] = tuple(x + (y - x) * k for x, y in zip(va, vb))
        else:
            out[key] = [x + (y - x) * k for x, y in zip(va, vb)]
    return out


# schlafende Wache: auf dem Stuhl zurueckgelehnt, Kinn auf der Brust, Haende im Schoss, Beine ausgestreckt
# the sleeping guard: leaning back on the chair, chin on the chest, hands in the lap, legs stretched out
SLEEP_SIT = {
    'root': [-12, 0, 0], 'spine': [-6, 0, 2], 'chest': [4, 0, 0], 'neck': [26, 0, 0], 'head': [18, 8, 10],
    'clavL': [0, 4], 'armL': [26, 16, -34], 'elbowL': [104], 'handL': [10, 0, 30], 'fingersL': 'relaxed',
    'clavR': [0, 4], 'armR': [22, 18, -30], 'elbowR': [108], 'handR': [10, 0, 30], 'fingersR': 'relaxed',
    'legL': [74, 6, 8], 'kneeL': [34], 'footL': [18, 8, 0], 'legR': [68, 12, 14], 'kneeR': [52], 'footR': [14, 14, 0],
}


def snore(rate=0.28, amount=1.0):
    """Tiefes Atmen im Schlaf, der Kopf sinkt nach / deep breathing in sleep, the head sinks"""
    def fn(t):
        k = (0.5 - 0.5 * math.cos(t * rate * 2 * math.pi)) * amount
        return {'chest': [-3 * k, 0, 0], 'clavL': [3 * k, 0], 'clavR': [3 * k, 0], 'neck': [-3 * k, 0, 0], 'head': [2 * k, 0, 0],
                'scale': {'chest': (1 + 0.02 * k, 1 + 0.008 * k, 1 + 0.035 * k)}}
    return fn


# ---------- Das gemeinsame Land / the shared land ----------
# Version der gemalten Bilder dieses Lands (erhoehen, wenn sich der Maler aendert) / version of this land's painted pictures
LV = 1
VALLEY_Z = -70.0


def river_y(x):
    """Mittellinie des Flusses quer durch das Tal / the river's centre line across the valley"""
    return 760.0 + 150.0 * np.sin(x / 520.0 + 0.6) + 55.0 * np.sin(x / 190.0 + 2.1) + 0.06 * x


def hill(x, y):
    """
    Gelaende: flache Kuppe um den Fahnenplatz (Kamm bei y = 14), dahinter faellt der Hang 70 m ins Tal, das Tal wellt
    sich sanft, der Fluss liegt in einer flachen Rinne.
    Terrain: a flat crown round the banner place (crest at y = 14), behind it the slope falls 70 m into the valley, the
    valley rolls gently, the river lies in a shallow trough.
    """
    crest = 14.0 + 0.004 * x * x
    d = y - crest
    up = 0.9 * (1.0 - np.clip(-d / 16.0, 0, 1.3) ** 2)
    fall = 71.0 * (1.0 - np.exp(-np.clip(d / 95.0, 0, None) ** 1.6))
    side = 0.012 * np.clip(np.abs(x) - 26.0, 0, None) ** 1.55
    roll = (4.0 * np.sin(x * 0.0061 + 0.4) * np.cos(y * 0.0047) + 2.5 * np.sin(y * 0.011 + x * 0.003)) * np.clip((d - 120.0) / 300.0, 0, 1)
    ry = river_y(x)
    trough = -3.0 * np.exp(-((y - ry) / 70.0) ** 2) * np.clip((d - 200.0) / 200.0, 0, 1)
    small = 0.12 * np.sin(x * 0.41 + y * 0.23) * np.cos(y * 0.37 - x * 0.11)
    return up - fall - np.clip(side, 0, 40.0) * np.clip(1.0 - d / 300.0, 0, 1) + roll + trough + small * np.clip(1 - d / 40.0, 0, 1)


def hz(x, y):
    return float(hill(np.float64(x), np.float64(y)))


def _hash(ix, iy, seed):
    return np.abs(np.modf(np.sin(ix * 127.1 + iy * 311.7 + seed * 74.7) * 43758.5453)[0])


def paint_land(area, n):
    """
    Draufsicht des Lands an Weltkoordinaten (jede Schicht malt mit demselben Maler): auf der Kuppe Wiese mit Klee und
    Tritten, am Hang Weide mit Hecken und Feldwegen, im Tal ein Flickenteppich aus Feldern (Korn, Weide, Acker) mit
    Furchen und Heckenraendern, Waldstuecke mit hellem Saum, der Fluss mit Ufern und Himmelsspiegel, Strassen.
    Top view of the land at world coordinates (every layer paints with the same painter): on the crown a meadow with
    clover and trodden paths, on the slope pasture with hedges and tracks, in the valley a patchwork of fields (grain,
    pasture, ploughland) with furrows and hedge borders, woods with a light rim, the river with banks and a sky
    mirror, roads.
    """
    return np.concatenate([_land_rows(area, n, r, min(n, r + 256)) for r in range(0, n, 256)], 0)


def _land_rows(area, n, r0, r1):
    from . import korvat as K
    x0, y0, x1, y1 = area
    px = (x1 - x0) / n
    X, Y = np.meshgrid(np.linspace(x0, x1, n, dtype=np.float64), np.linspace(y1, y0, n, dtype=np.float64)[r0:r1])
    c = A.cmix
    crest = 14.0 + 0.004 * X * X
    d = Y - crest
    fine = lambda size: float(np.clip(size / (px * 2.5), 0, 1))  # noqa: E731
    # Wiese der Kuppe / meadow of the crown
    g1, g2, g3 = c('grass500', 'olive500', 0.25), c('grass400', 'steppe300', 0.3), c('grass600', 'forest700', 0.3)
    nz = K.wfbm(X, Y, 9.0, 3)
    img = g1[None, None, :] * np.ones(X.shape + (1,), np.float32)
    img = np.where((nz > 0.56)[..., None], g2, img)
    img = np.where((nz < 0.4)[..., None], g3, img)
    k2 = K.wfbm(X, Y, 1.4, 11)
    img = np.where(((k2 > 0.64) & (d < 40))[..., None] * fine(0.4), c('grass400', 'flowerYellow', 0.25), img)
    img = np.where(((k2 < 0.3) & (d < 40))[..., None] * fine(0.4), c('grass600', 'olive600', 0.35), img)
    # Trampelpfad vom Kamm hinab / a trodden path down from the crest
    path = np.abs(X - (6.0 + 0.06 * d + 9.0 * np.sin(d / 40.0))) < (0.7 + 0.004 * np.clip(d, 0, None))
    img = np.where((path & (d > -20) & (d < 260))[..., None], c('sand300', 'soil500', 0.45), img)
    # Tal: Felder als gedrehte Zellen / valley: fields as rotated cells
    valley = np.clip((d - 160.0) / 120.0, 0, 1)
    ang = 0.35 + 0.25 * np.sin(X / 900.0)
    U = X * np.cos(ang) + Y * np.sin(ang)
    Vv = -X * np.sin(ang) + Y * np.cos(ang)
    cw, ch = 140.0, 85.0
    iu, iv = np.floor(U / cw + 0.5 * np.floor(Vv / ch)), np.floor(Vv / ch)
    hsh = _hash(iu, iv, 5)
    fu, fv = U / cw + 0.5 * np.floor(Vv / ch) - iu, Vv / ch - iv
    fields = [c('steppe300', 'sunDawn', 0.25), c('khaki500', 'steppe300', 0.4), c('grass500', 'grass400', 0.4), c('grass600', 'olive500', 0.3),
              c('soil500', 'khaki500', 0.35), c('steppe500', 'grass500', 0.4), c('steppe300', 'yellow400', 0.2)]
    fc = np.zeros(X.shape + (3,), np.float32)
    for k, col_ in enumerate(fields):
        m = (hsh * len(fields)).astype(int) == k
        fc[m] = col_
    # Furchen je Feld in eigener Richtung / furrows per field in their own direction
    dirv = (_hash(iu, iv, 9) > 0.5)
    fur = np.sin(np.where(dirv, U, Vv) * (2 * math.pi / 4.5)) > 0.55
    fc = np.where((fur & (hsh < 0.75))[..., None] * fine(2.0), fc * 0.88, fc)
    edge = np.minimum(np.minimum(fu, 1 - fu) * cw, np.minimum(fv, 1 - fv) * ch)
    hedge = edge < 2.6 + 1.5 * K.wnoise(X, Y, 30.0, 4)
    fc = np.where(hedge[..., None], c('forest700', 'grass600', 0.25), fc)
    fc = np.where(((edge > 2.6) & (edge < 3.6))[..., None] * fine(1.0), c('forest700', 'grass600', 0.6) * 0.8 + fc * 0.2, fc)
    img = img * (1 - valley[..., None]) + fc * valley[..., None]
    # Hang: Weide mit einzelnen Hecken / slope: pasture with some hedges
    slope = np.clip((d - 10.0) / 40.0, 0, 1) * (1 - valley)
    sh = K.wfbm(X, Y, 40.0, 21)
    sc = np.where((sh > 0.55)[..., None], c('grass500', 'steppe300', 0.25), c('grass600', 'grass500', 0.5))
    img = img * (1 - slope[..., None] * 0.6) + sc * slope[..., None] * 0.6
    # Waldstuecke / woods
    wd = K.wfbm(X, Y, 260.0, 33, 3) + 0.12 * K.wnoise(X, Y, 40.0, 34)
    wood = (wd > 0.62) & (d > 60)
    img = np.where(wood[..., None], c('forest700', 'forest500', 0.35), img)
    rim = (wd > 0.605) & (wd <= 0.62) & (d > 60)
    img = np.where(rim[..., None], c('forest500', 'grass500', 0.4), img)
    crowns = (K.wnoise(X, Y, 9.0, 35) > 0.6) & wood
    img = np.where(crowns[..., None] * fine(3.0), c('forest500', 'grass600', 0.3), img)
    # Strassen / roads
    for (ax, ay, bx, by, wdt) in ((-2600.0, 520.0, 2600.0, 640.0, 7.0), (-300.0, 260.0, 900.0, 2600.0, 5.0), (-1800.0, 2200.0, 1400.0, 1000.0, 5.0)):
        dx, dy = bx - ax, by - ay
        ln = math.hypot(dx, dy)
        tt = np.clip(((X - ax) * dx + (Y - ay) * dy) / (ln * ln), 0, 1)
        dist = np.hypot(X - ax - tt * dx, Y - ay - tt * dy) + 6.0 * np.sin(tt * 17.0)
        img = np.where((dist < wdt)[..., None], c('sand300', 'khaki500', 0.4), img)
    # Fluss: dunkle Ufer, Wasser mit Himmelsspiegel, Glanzstriche / river: dark banks, water mirroring the sky, glints
    ry = river_y(X)
    wr = 26.0 + 8.0 * np.sin(X / 300.0)
    dr = np.abs(Y - ry)
    img = np.where((dr < wr + 6.0)[..., None], c('forest700', 'soil700', 0.35), img)
    water = c('skyDawn', 'water300', 0.45)
    img = np.where((dr < wr)[..., None], water, img)
    img = np.where(((dr < wr) & (dr > wr * 0.55))[..., None], c('water300', 'water500', 0.4), img)
    glint = (np.sin(X * 0.21 + Y * 0.05) > 0.92) & (dr < wr * 0.5)
    img = np.where(glint[..., None] * fine(2.0), c('paper50', 'sunDawn', 0.3), img)
    return np.clip(img, 0, 1).astype(np.float32)


def land(shot, near, mid, far, version=LV):
    """
    Drei Gelaendeschichten mit demselben Maler: near/mid/far = (Bereich, Netzteilung, Bildpunkte, Absenkung).
    Three terrain layers with the same painter: near/mid/far = (area, mesh subdivision, pixels, lowering).
    """
    from . import scenery as S
    out = []
    for name, (area, sub, res, drop) in (('near', near), ('mid', mid), ('far', far)):
        if area is None:
            continue
        tex = A.painted('verdan_land_%s_%d_%d_%d_%d_v%d' % (name, area[0], area[1], area[2], res, version), paint_land, area, res)
        ob = S.ground(shot, lambda x, y, dd=drop: hz(x, y) - dd, (area[2] - area[0], area[3] - area[1]), sub, tex, area, name='land_' + name,
                      loc=((area[0] + area[2]) / 2, (area[1] + area[3]) / 2))
        out.append(ob)
    return out


def village(mb, R, x, y, n, spread, church=True, roof=None, scale=1.0, height=None):
    """
    Dorf: Haeuser mit Satteldach (helle Waende, rote und braune Daecher), Scheunen, eine Kirche mit Turm und Spitze.
    A village: houses with gable roofs (light walls, red and brown roofs), barns, a church with a tower and a spire.
    """
    c = A.cmix
    hz_ = height or hz
    walls = [c('paper100', 'sand300', 0.3), c('paper200', 'khaki500', 0.25), c('paper50', 'skyDawn', 0.3)]
    roofs = roof or [c('red700', 'soil500', 0.4), c('rust600', 'soil700', 0.3), c('soil700', 'red700', 0.3), c('smoke700', 'sky700', 0.3)]
    for i in range(n):
        a = R.uniform(0, 2 * math.pi)
        r = spread * math.sqrt(R.random())
        hx, hy = x + math.cos(a) * r, y + math.sin(a) * r * 0.7
        w, d_ = R.uniform(7, 13) * scale, R.uniform(6, 9) * scale
        h = R.uniform(4, 7) * scale
        z = hz_(hx, hy) - 0.5
        mb.push(hx, hy, z, rot=float(R.uniform(-25, 25)))
        wc = walls[int(R.integers(0, len(walls)))]
        mb.box(-w / 2, -d_ / 2, 0, w / 2, d_ / 2, h, wc)
        mb.gable(-w / 2, -d_ / 2, w / 2, d_ / 2, h, d_ * 0.45, roofs[int(R.integers(0, len(roofs)))], wall=wc, over=0.4 * scale)
        mb.pop()
    if church:
        z = hz_(x, y) - 0.5
        mb.push(x, y, z, rot=float(R.uniform(-10, 10)))
        wc = c('paper50', 'paper200', 0.4)
        mb.box(-6 * scale, -10 * scale, 0, 6 * scale, 10 * scale, 9 * scale, wc)
        mb.gable(-6 * scale, -10 * scale, 6 * scale, 10 * scale, 9 * scale, 5 * scale, c('smoke700', 'sky700', 0.35), wall=wc, axis='y', over=0.4)
        mb.box(-3.2 * scale, -15 * scale, 0, 3.2 * scale, -9 * scale, 20 * scale, wc)
        mb.frustum(-3.2 * scale, -15 * scale, 3.2 * scale, -9 * scale, 20 * scale, 11 * scale, 3.1 * scale, c('smoke700', 'sky700', 0.35))
        mb.pop()


def trees(mb, R, pts, size=(5.0, 9.0), cols=None, height=None):
    """Baeume als runde Kronen (zwei Toene) auf kurzem Stamm / trees as round crowns (two tones) on a short trunk"""
    c = A.cmix
    cols = cols or [c('forest500', 'grass600', 0.3), c('forest700', 'forest500', 0.4), c('grass600', 'forest500', 0.5)]
    for (x, y) in pts:
        s = R.uniform(*size)
        z = (height or hz)(x, y) - 0.3
        mb.cyl(x, y, z, 0.12 * s, 0.35 * s, c('timber600', 'ink700', 0.3), n=5)
        # Krone aus mehreren runden Ballen in zwei Toenen (kein Lutscher) / a crown of several round lumps in two tones (no lollipop)
        from . import verdan_props as VP
        k0 = int(R.integers(0, len(cols)))
        VP.bush(mb, R, x, y, z + 0.18 * s, 0.36 * s, [cols[k0], cols[(k0 + 1) % len(cols)], cols[(k0 + 2) % len(cols)]], n=5, seg=10)
