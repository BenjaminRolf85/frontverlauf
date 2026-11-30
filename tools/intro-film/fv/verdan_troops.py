"""
Akt III (Stufe C2): die Soldaten der fuenf Voelker als echte Truppenfiguren (web/figureArmy.ts fuer die Korvat,
web/figureTroops.ts fuer Dravon, Velkar, Alvenia, Meridon) statt des umgefaerbten Zivilsoldaten. Je Figur waehlbar:
Gesichtsvariante (Atlas '<atlas>-f1..3' der Stufe H3), Koerperbau (Massstab je Knochen: breiter, schmaler), der
Gegenstand in der Hand verschwindet (Knochen 'prop' auf fast null), wenn die Haende frei sein muessen (Banner, Leine).
Dazu Zugposen mit Gewicht (Fuesse gestemmt, Koerper in die Leine gelegt) fuer zwei verschieden gebaute Zieher.
Act III (stage C2): the soldiers of the five peoples as real troop figures (web/figureArmy.ts for the Korvat,
web/figureTroops.ts for Dravon, Velkar, Alvenia, Meridon) instead of the recoloured civil soldier. Per figure: a face
variant (atlas '<atlas>-f1..3' of stage H3), a build (scale per bone: broader, slimmer), the hand-held item vanishes
(bone 'prop' scaled to almost zero) when the hands must be free (banner, halyard). Plus hauling poses with weight (feet
braced, the body laid into the line) for two differently built haulers.
"""
import hashlib
import json
import os

from mathutils import Vector

from . import anime as A

from . import figure as F
from . import lib as L
from . import people as PE

# Volk -> (Teil, Atlas) der Fahnentraeger: Ausruestungen mit dem Gewehr auf dem Ruecken (die Haende sind frei)
# people -> (piece, atlas) of the bearers: kits with the rifle on the back (the hands are free)
BEARER_KIT = {
    'korvat': ('fig_korvat_guard', 'fig-korvat-army'),
    'dravon': ('fig_dravon_rifle', 'fig-dravon-army'),
    'velkar': ('fig_velkar_trooper', 'fig-velkar-army'),
    'alvenia': ('fig_alvenia_paladin', 'fig-alvenia-army'),
    'meridon': ('fig_meridon_sailor', 'fig-meridon-army'),
}
# Teile mit einem Gegenstand am Knochen 'prop' / pieces with an item on the bone 'prop'
HELD = ('fig_alvenia_paladin', 'fig_alvenia_warden', 'fig_meridon_marine', 'fig_dravon_guard', 'fig_velkar_tech')
# Koerperbau als Massstab je Knochen (in dessen Bindeachsen) / build as scale per bone (in its bind axes)
BUILDS = {
    'plain': {},
    # breit und schwer: Brust und Becken breiter, Arme kraeftiger / broad and heavy: chest and pelvis wider, stronger arms
    'heavy': {'chest': (1.12, 1.02, 1.1), 'spine': (1.1, 1.0, 1.08), 'root': (1.08, 1.0, 1.06), 'armL': (1.08, 1.0, 1.08), 'armR': (1.08, 1.0, 1.08),
              'legL': (1.06, 1.0, 1.06), 'legR': (1.06, 1.0, 1.06)},
    # lang und sehnig / long and wiry
    'lean': {'chest': (0.93, 1.0, 0.94), 'spine': (0.94, 1.0, 0.95), 'root': (0.95, 1.0, 0.96), 'armL': (0.94, 1.0, 0.94), 'armR': (0.94, 1.0, 0.94)},
}
HIDE = (0.001, 0.001, 0.001)
# Umhang des Paladins weicht den Beinen aus (wie leaders.soldier) / the paladin's cape gives way to the legs (as leaders.soldier)
LEGS = [('legL', 'kneeL', 0.165, 0.125), ('legR', 'kneeR', 0.165, 0.125), ('kneeL', 'footL', 0.125, 0.1), ('kneeR', 'footR', 0.125, 0.1)]
BODY = [('legL', 'armL', 0.2, 0.2), ('legR', 'armR', 0.2, 0.2)]


def body_scale(piece, build='plain'):
    """Massstabstabelle fuer die Pose: Koerperbau, dazu der versteckte Gegenstand / scale table for the pose: the build plus the hidden item"""
    sc = dict(BUILDS[build])
    if piece in HELD:
        sc['prop'] = HIDE
    return sc


class Troop(F.Figure):
    """
    Truppenfigur: wie F.Figure, aber jede Pose bekommt den Koerperbau und das Verstecken des Gegenstands dazu (auch in
    set_pose / track, damit reach() mit demselben Koerper rechnet).
    Troop figure: like F.Figure, but every pose gets the build and the hidden item added (also in set_pose / track, so
    reach() computes with the same body).
    """

    def __init__(self, shot, piece, build='plain', face=0, atlas=None, **kw):
        self.piece = piece
        self.sc = body_scale(piece, build)
        super().__init__(shot, [piece], **kw)
        if face and atlas:
            fill = self.obs[piece][0]
            fill.material_slots[0].link = 'OBJECT'
            fill.material_slots[0].material = L.inked_mat(shot, '%s-f%d' % (atlas, face))
        if piece == 'fig_alvenia_paladin':
            self.collide(piece, LEGS + BODY)

    def _with(self, pose):
        p = dict(pose)
        if self.sc:
            sc = dict(p.get('scale', {}))
            for k, v in self.sc.items():
                sc.setdefault(k, v)
            p['scale'] = sc
        return p

    def set_pose(self, pose):
        return super().set_pose(self._with(pose))

    def track(self, keys):
        return super().track([(k[0], self._with(k[1])) + tuple(k[2:]) for k in keys])


def troop(shot, people, loc, rot, height=1.8, build='plain', face=0, piece=None, wind=None, name=None):
    pc, atlas = BEARER_KIT[people]
    pc = piece or pc
    atlas = 'fig-%s-army' % people
    w = wind or F.Wind(direction=(-0.8, 0, -0.5), strength=0.34, wave=0.1, speed=1.2, lift=0.4)
    return Troop(shot, pc, build=build, face=face, atlas=atlas, loc=loc, rot=rot, height=height, wind=w, name=name or pc, crease_k=1.2)


# ---------- Ziehen mit Gewicht / hauling with weight ----------
# Schwer (A): tief in die Leine gelegt, das vordere Bein lang gestemmt (Ferse im Boden), das hintere gebeugt dahinter;
# die Beinwinkel zaehlen zur Neigung des Beckens hinzu / heavy (A): laid deep into the line, the front leg long and
# braced (heel dug in), the back leg bent behind; the leg angles add to the pelvis' tilt
HEAVY_GRAB = {
    'root': [-12, 0, 0], 'spine': [4, 0, 0], 'chest': [4, 0, 0], 'neck': [-6, 0, 0], 'head': [-10, 0, 0],
    'clavL': [12, 6], 'armL': [80, 6, 14], 'elbowL': [20], 'handL': [0, 0, -14], 'fingersL': 'grip',
    'clavR': [8, 4], 'armR': [60, 8, 18], 'elbowR': [40], 'handR': [0, 0, -10], 'fingersR': 'grip',
    'legL': [18, 8, 6], 'kneeL': [8], 'footL': 'flat:6', 'legR': [-28, 10, 12], 'kneeR': [24], 'footR': 'flat:14',
    'pos': (0, -0.02, -0.03),
}
HEAVY_PULL = {
    'root': [-26, 0, 0], 'spine': [-4, 0, 0], 'chest': [2, 0, 0], 'neck': [-2, 0, 0], 'head': [-6, 0, 0],
    'clavL': [4, 4], 'armL': [40, 8, 16], 'elbowL': [70], 'handL': [0, 0, -14], 'fingersL': 'grip',
    'clavR': [2, 4], 'armR': [30, 8, 20], 'elbowR': [84], 'handR': [0, 0, -10], 'fingersR': 'grip',
    'legL': [8, 8, 6], 'kneeL': [4], 'footL': 'flat:4', 'legR': [-40, 10, 12], 'kneeR': [42], 'footR': 'flat:16',
    'pos': (0, 0.06, -0.08),
}
# Schlank (B): steiler, greift hoch ueber den Kopf, zieht mit dem ganzen Gewicht nach unten (in die Knie)
# lean (B): steeper, reaches high above the head, pulls down with the whole weight (into the knees)
LEAN_GRAB = {
    'root': [-4, 0, 0], 'spine': [-4, 0, 0], 'chest': [-8, 0, 0], 'neck': [-14, 0, 0], 'head': [-20, 0, 0],
    'clavR': [20, 6], 'armR': [160, 4, 8], 'elbowR': [10], 'handR': [0, 0, -20], 'fingersR': 'grip',
    'clavL': [14, 6], 'armL': [134, 6, 10], 'elbowL': [24], 'handL': [0, 0, -20], 'fingersL': 'grip',
    'legL': [16, 8, 8], 'kneeL': [12], 'footL': 'flat:8', 'legR': [-14, 8, 12], 'kneeR': [8], 'footR': 'flat:12',
}
LEAN_PULL = {
    'root': [-14, 0, 0], 'spine': [4, 0, 0], 'chest': [6, 0, 0], 'neck': [-6, 0, 0], 'head': [-10, 0, 0],
    'clavR': [8, 4], 'armR': [92, 6, 16], 'elbowR': [52], 'handR': [0, 0, -14], 'fingersR': 'grip',
    'clavL': [4, 4], 'armL': [64, 8, 18], 'elbowL': [70], 'handL': [0, 0, -10], 'fingersL': 'grip',
    'legL': [30, 8, 8], 'kneeL': [44], 'footL': 'flat:8', 'legR': [-20, 8, 12], 'kneeR': [34], 'footR': 'flat:14',
    'pos': (0, -0.1, -0.16),
}
# Haende auf der Leine im Ort der Figur (vorn = -y): (obere Hand, untere Hand) je Pose
# hands on the line in the figure's frame (front = -y): (upper hand, lower hand) per pose
HANDS = {
    'heavy': {'grab': ((0.0, -0.44, 1.32), (0.0, -0.22, 1.2)), 'pull': ((0.0, -0.2, 1.06), (0.0, -0.04, 0.98))},
    'lean': {'grab': ((0.0, -0.22, 1.96), (0.0, -0.26, 1.62)), 'pull': ((0.0, -0.3, 1.3), (0.0, -0.26, 1.0))},
}


def pull_poses(fig, kind):
    """
    Greifen und Ziehen fuer einen Zieher (kind = 'heavy' oder 'lean'); beide Haende werden mit reach() auf die Leine
    gestellt (schwer: links oben; schlank: rechts oben). Rueckgabe (greifen, ziehen).
    Grab and pull for one hauler (kind = 'heavy' or 'lean'); both hands are put onto the line with reach() (heavy: left
    on top; lean: right on top). Returns (grab, pull).
    """
    loc, rot = fig.root.location.copy(), fig.root.rotation_euler.copy()
    fig.root.location = (0.0, 0.0, 0.0)
    fig.root.rotation_euler = (0.0, 0.0, 0.0)
    up, lo = ('L', 'R') if kind == 'heavy' else ('R', 'L')
    out = []
    for key, base in (('grab', HEAVY_GRAB if kind == 'heavy' else LEAN_GRAB), ('pull', HEAVY_PULL if kind == 'heavy' else LEAN_PULL)):
        hi, low = (Vector(v) for v in HANDS[kind][key])
        pose, e1 = PE.reach(fig, fig._with(base), hi, mark='grip' + up, side=up, lean=False)
        pose, e2 = PE.reach(fig, pose, low, mark='grip' + lo, side=lo, lean=False)
        print('C2 PULL %s %s reach %.3f %.3f' % (kind, key, e1, e2), flush=True)
        out.append(pose)
    fig.root.location, fig.root.rotation_euler = loc, rot
    return out


def pull(poses, rate=0.8, phase=0.0, share=0.58):
    """
    Zugzyklus: Ziehen langsam und schwer (ease_in: der Zug setzt gegen das Gewicht an), Nachgreifen schnell.
    Pull cycle: the pull slow and heavy (ease_in: the pull starts against the weight), the regrip quick.
    """
    grab, pl = poses

    def fn(t):
        u = (t * rate + phase) % 1.0
        if u < share:
            k = L.ease_io(u / share) * 0.85 + 0.15 * (u / share)
        else:
            k = 1.0 - L.ease_io((u - share) / (1.0 - share))
        return _mix(grab, pl, k)
    return fn


def _mix(a, b, k):
    """Posen mischen ohne 'scale' (Troop.set_pose setzt ihn wieder) / blend poses without 'scale' (Troop.set_pose adds it again)"""
    from .verdan import _mix as vm
    return vm({kk: v for kk, v in a.items() if kk != 'scale'}, {kk: v for kk, v in b.items() if kk != 'scale'}, k)


def lift(poses, rate=0.8, phase=0.0, share=0.58):
    """Hubanteil 0..1 des Zyklus (fuer die Hoehe des Reichsbanners) / the cycle's lift share 0..1 (for the realm banner's height)"""
    def fn(t):
        u = (t * rate + phase) % 1.0
        n = int(t * rate + phase)
        return n + (L.ease_io(u / share) if u < share else 1.0)
    return fn




def cached(key, src, compute):
    """
    Posen, die reach() an den vollen Netzen sucht, kosten Minuten je Aufbau: einmal rechnen, im Malcache ablegen
    (Schluessel = Name + Pruefsumme der Eingaben src). / Poses that reach() searches on the full meshes cost minutes per
    build: compute once, keep in the paint cache (key = name + checksum of the inputs src).
    """
    h = hashlib.md5(repr(src).encode()).hexdigest()[:12]
    path = os.path.join(A.PAINT, 'poses_%s_%s.json' % (key, h))
    if os.path.exists(path):
        with open(path) as fh:
            return json.load(fh)
    out = compute()
    os.makedirs(A.PAINT, exist_ok=True)
    with open(path, 'w') as fh:
        json.dump(out, fh)
    return out
