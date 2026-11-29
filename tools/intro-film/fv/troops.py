"""
Fusstruppen der Voelker als Heer (Anime-Schnitt, Stufe H1): Bloecke in Reih und Glied aus den Soldaten von
web/figureTroops.ts ('fig_<volk>_<ausruestung>_crowd'). Wie beim Heer der Korvat (fv/army.py) wird jede Haltung einmal
gebacken und von allen Kopien geteilt; neu sind vier Entfernungsklassen bis zur reinen Flaeche, mehrere Standhaltungen
je Ausruestung (Abwechslung im Glied), der Gleichschritt mit 24 Phasen bei einem Schrittzyklus je Sekunde (jedes Bild
hat seine Phase: kein Ruckeln) und das Tempo aus der Schrittlaenge der Pose (die Fuesse rutschen nicht).
Foot troops of the peoples as an army (anime cut, stage H1): blocks in rank and file built from the soldiers of
web/figureTroops.ts ('fig_<people>_<kit>_crowd'). As with the Korvat army (fv/army.py) every stance is baked once and
shared by all copies; new are four distance classes down to a bare fill, several standing stances per kit (variation in
the ranks), marching in step with 24 phases at one stride cycle per second (every frame has its phase: no judder) and
the pace taken from the pose's stride length (feet do not slide).
"""
import math
import random

import numpy as np
from mathutils import Vector

from . import army as AR
from . import figure as F
from . import leaders as LD
from . import lib as L
from . import poses as P
from . import poses_leaders as PL

# Entfernungsklassen: (bis Meter, Bezugsentfernung der Linienbreite, Anteil der Dreiecke, Tusche)
# distance classes: (up to metres, reference distance of the line width, share of the triangles, ink)
CLASSES = ((22.0, 12.0, None, True), (58.0, 36.0, 0.5, True), (120.0, 85.0, 0.16, True), (1e9, 200.0, 0.045, False))
# 24 Phasen bei einem Schrittzyklus je Sekunde: jedes Bild hat seine eigene Phase (kein Halten, kein Rutschen)
# 24 phases at one stride cycle per second: every frame has its own phase (no holds, no sliding)
PHASES = 24
RATE = 1.0


def _leg(u):
    """
    Ein Bein im Schrittzyklus: (Lage -1 hinten .. +1 vorn, Schwunganteil 0..1). In der Standphase laeuft die Lage
    gleichmaessig von vorn nach hinten (der Fuss steht am Boden still, der Koerper zieht darueber), im Schwung weich
    zurueck nach vorn.
    One leg in the stride cycle: (place -1 back .. +1 front, swing share 0..1). During stance the place runs evenly
    from front to back (the foot rests on the ground while the body passes over it), in swing it returns softly.
    """
    u = u % 1.0
    if 0.25 <= u <= 0.75:
        return 1.0 - 4.0 * (u - 0.25), 0.0
    v = ((u - 0.75) % 1.0) / 0.5
    return -math.cos(math.pi * v), math.sin(math.pi * v)


def drill(phase, swing=30.0, arm=30.0, knee=22.0):
    """
    Exerzierschritt, phase 0..1: gestreckte Beine, die Arme schwingen gerade und weit; strenger als poses.march.
    Drill step, phase 0..1: straight legs, the arms swing straight and wide; stricter than poses.march.
    """
    a = math.sin(phase * 2 * math.pi)
    xl, ll = _leg(phase)
    xr, lr = _leg(phase + 0.5)
    return {
        'root': [2, 0, 2 * a], 'spine': [0, 0, -4 * a], 'chest': [-5, 0, -5 * a], 'head': [-3, 0, 3 * a],
        'legL': [swing * xl, 3, 6], 'kneeL': [3 + knee * ll], 'footL': [9 * xl, 4, 0], 'legR': [swing * xr, 3, 6], 'kneeR': [3 + knee * lr], 'footR': [9 * xr, 4, 0],
        'armL': [-arm * a, 7, -10], 'elbowL': [8 + 6 * max(0.0, -a)], 'fingersL': 'fist',
        'armR': [arm * a, 7, -10], 'elbowR': [8 + 6 * max(0.0, a)], 'fingersR': 'fist',
    }


def _vary(pose, k):
    """Standhaltungen fuer das Glied: Kopf leicht gedreht, Gewicht verlagert / standing stances for the ranks: head turned a little, weight shifted"""
    p = dict(pose)
    hd = list(p.get('head', [0, 0, 0]))
    if k == 1:
        p['head'] = [hd[0] + 2, hd[1], hd[2] + 9]
        p['root'] = [0, 0, 1.5]
        p['chest'] = [-4, 1, 0]
    elif k == 2:
        p['head'] = [hd[0] - 2, hd[1] - 2, hd[2] - 8]
        p['spine'] = [1, -1, 0]
        p['chest'] = [-6, -1, 0]
    return p


# Standhaltung je Ausruestung (Gewehr bei Fuss braucht den Knochen 'prop') / standing stance per kit (order arms needs the 'prop' bone)
STANCE = {
    'fig_dravon_rifle_crowd': PL.TROOP_EASE, 'fig_dravon_guard_crowd': PL.TROOP_ORDER, 'fig_dravon_officer_crowd': PL.TROOP_OFFICER,
    'fig_velkar_trooper_crowd': PL.TROOP_EASE, 'fig_velkar_tech_crowd': PL.TROOP_TECH,
    'fig_alvenia_warden_crowd': PL.TROOP_ORDER, 'fig_alvenia_paladin_crowd': PL.TROOP_SWORD,
    'fig_meridon_sailor_crowd': PL.TROOP_EASE, 'fig_meridon_marine_crowd': PL.TROOP_ORDER,
}


def stride(kit, gait=drill, height=1.8):
    """
    Weg je Schrittzyklus in Metern: der Fuss am Boden wandert in der Standphase gegen den Koerper zurueck; zweimal diese
    Strecke ist ein Zyklus. Aus der Pose gerechnet, damit Tempo und Schritt zusammenpassen.
    Distance per stride cycle in metres: during stance the planted foot travels back against the body; twice that is
    one cycle. Computed from the pose so pace and step match.
    """
    rig = F.Rig(L.unit_data(kit)['figure'])
    model_h = float(rig.meta.get('height', 0.855 - float(rig.meta.get('floor', 0.0))))
    zs = []
    for ph in (0.25, 0.75):
        R, p = rig.fk(F.expand(gait(ph)), None, None)
        zs.append(rig.mark('ballL', R, p)[2] - p[rig.index['root']][2])
    return 2.0 * abs(zs[0] - zs[1]) * height / model_h


class Ranks:
    """
    Truppen in Bloecken. block() stellt einen Block auf (stehend oder im Gleichschritt), update(t) bewegt die
    marschierenden und wechselt ihre Phasen. cam = Kamerastandpunkt (waehlt die Entfernungsklasse je Soldat),
    ground(x, y) = Bodenhoehe.
    Troops in blocks. block() places a block (standing or marching in step), update(t) moves the marching ones and
    switches their phases. cam = camera position (picks the distance class per soldier), ground(x, y) = ground height.
    """

    def __init__(self, shot, cam, ground=None, seed=3, classes=CLASSES, atlas=None, atlas_size=2048, banner=None, banner_h=3.4, tint=None, faces=0):
        self.shot, self.cam, self.classes = shot, Vector(cam), classes
        self.ground = ground or (lambda x, y: 0.0)
        self.R = random.Random(seed)
        self.sets = {}
        self.march = []
        self.count = 0
        self.per_class = [0] * len(classes)
        self.banner_piece, self.banner_h = banner, banner_h
        # ab dieser Klasse kein Schattenwurf (spart den Schattendurchgang fuer tausende kleine Gestalten)
        # from this class on no cast shadows (saves the shadow pass for thousands of small figures)
        self.no_shadow = 2
        self.banners = []
        # stehende Figuren je Block und Klasse (fuer merge()) / standing figures per block and class (for merge())
        self.static = {}
        self.nblocks = 0
        # tint = (Farbe, Anteil): das ganze Heer eingefaerbt (Nacht: dunkle Gestalten mit Lichtkante); die Banner bleiben
        # tint = (colour, share): the whole army tinted (night: dark figures with a light edge); the banners stay
        self.mat = L.inked_mat(shot, atlas, tint) if (tint and atlas) else None
        if atlas:
            AR.shrink_atlas(atlas, atlas_size)
        # Gesichtsvarianten (Stufe H3): faces = Anzahl der Atlanten '<atlas>-f1' .. '-fN' (nur die Gesichtszelle ist
        # anders); jeder nahe Soldat bekommt nach einem eigenen Zufallsstrom eines davon oder das Grundgesicht
        # face variants (stage H3): faces = number of atlases '<atlas>-f1' .. '-fN' (only the face cell differs); every
        # near soldier gets one of them or the base face from a random stream of its own
        self.face_mats = []
        self.RF = random.Random(seed * 7 + 1)
        if faces and atlas:
            for v in range(1, faces + 1):
                AR.shrink_atlas('%s-f%d' % (atlas, v), atlas_size)
                self.face_mats.append(L.inked_mat(shot, '%s-f%d' % (atlas, v), tint))

    # --- Backen / baking ---
    def _bake(self, kit, key, poses, need):
        """
        Posensatz fuer die Klassen in need backen (nur was fehlt): {Klasse: [Netzsatz je Pose]}. Eine Klasse ohne Tusche
        entsteht aus der Flaeche der naechsten Klasse mit Tusche davor.
        Bake a pose set for the classes in need (only what is missing): {class: [mesh set per pose]}. A class without
        ink is derived from the fill of the nearest inked class before it.
        """
        rec = self.sets.setdefault((kit, key), {'cls': {}, 'scale': None})
        todo = set()
        for c in need:
            if c not in rec['cls']:
                todo.add(c)
                if not self.classes[c][3]:
                    src = max(k for k in range(c) if self.classes[k][3])
                    if src not in rec['cls']:
                        todo.add(src)
        if not todo:
            return rec['cls'], rec['scale']
        f = F.Figure(self.shot, [kit], height=1.8, crease_k=1.2, name='soldier')
        f.collide(kit, LD.LEGS + LD.BODY)
        rec['scale'] = f.scale
        for c in sorted(todo):
            rec['cls'][c] = []
        for pi, pose in enumerate(poses):
            f.set_pose(pose)
            f.update(0.0)
            for c in sorted(todo):
                _far, ref, lod, ink = self.classes[c]
                if ink:
                    rec['cls'][c].append(f.bake(ink_px=AR.ink_px(self.shot, ref), lod=lod))
                else:
                    src = max(k for k in range(c) if self.classes[k][3])
                    rel = lod / (self.classes[src][2] or 1.0)
                    rec['cls'][c].append([(F.decimate(m, rel), None, d, 0.5) for m, _i, d, _w in rec['cls'][src][pi]])
        f.hide()
        AR._drop(self.shot, f)
        return rec['cls'], rec['scale']

    def _class(self, x, y):
        d = math.hypot(x - self.cam.x, y - self.cam.y)
        for c, cl in enumerate(self.classes):
            if d < cl[0]:
                return c
        return len(self.classes) - 1

    # --- Aufstellen / placing ---
    def block(self, kit, at, heading, ranks, files, gap=(1.35, 1.05), march=None, officer=None, banner=False, jitter=0.05, stance=None, gait=drill, mix=None,
              face=None, keep=None):
        """
        Block aufstellen: at = Mitte des ersten Glieds, heading = Blick- und Marschrichtung (Azimut in Grad, 0 = +y,
        90 = +x), ranks x files, gap = (Gliederabstand, Rottenabstand). march = None (steht) oder Vorlauf in Metern bei
        t = 0 (der Block marschiert im Gleichschritt). officer = Ausruestung des Offiziers vor der Mitte, banner = ein
        Fahnentraeger rechts neben ihm. mix = (zweite Ausruestung, Anteil) fuer gemischte Glieder. face = Blickpunkt
        (x, y): stehende Soldaten drehen sich dorthin. keep(x, y) -> bool laesst Plaetze aus.
        Place a block: at = centre of the first rank, heading = facing and marching direction (azimuth in degrees, 0 =
        +y, 90 = +x), ranks x files, gap = (rank distance, file distance). march = None (standing) or the head start in
        metres at t = 0 (the block marches in step). officer = kit of the officer in front of the centre, banner = a
        standard bearer to his right. mix = (second kit, share) for mixed ranks. face = point (x, y) standing soldiers
        turn to. keep(x, y) -> bool leaves places out.
        """
        R = self.R
        a = math.radians(heading)
        fwd = Vector((math.sin(a), math.cos(a), 0.0))
        side = Vector((fwd.y, -fwd.x, 0.0))
        rot0 = 180.0 - heading
        people = []
        for i in range(ranks):
            for j in range(files):
                p = Vector((at[0], at[1], 0.0)) - fwd * (i * gap[0]) + side * ((j - (files - 1) / 2) * gap[1])
                k = kit if not mix or R.random() >= mix[1] else mix[0]
                people.append((p, k, False))
        if officer:
            people.append((Vector((at[0], at[1], 0.0)) + fwd * 2.6, officer, True))
        if banner and self.banner_piece:
            people.append((Vector((at[0], at[1], 0.0)) + fwd * 1.3 + side * 1.6, kit, 'banner'))
        speed = 0.0
        if march is not None:
            speed = stride(kit, gait) * RATE
        # erst Plaetze und Klassen bestimmen, dann nur die noetigen Klassen backen / first settle places and classes, then bake only the classes needed
        placed = []
        for p, k, special in people:
            if keep and not keep(p.x, p.y):
                continue
            p = p + Vector((R.uniform(-jitter, jitter), R.uniform(-jitter, jitter), 0.0))
            if march is None:
                placed.append((p, k, special, self._class(p.x, p.y)))
            else:
                q = p + fwd * march
                placed.append((q, k, special, self._class(q.x + fwd.x * speed * 1.5, q.y + fwd.y * speed * 1.5)))
        # eigene Haltung (z. B. kniend): eigener Netzsatz neben der Standhaltung derselben Ausruestung
        # an own stance (e.g. kneeling): a mesh set of its own beside the same kit's standing stance
        skey = 'stand' if stance is None else 'stand%d' % id(stance)
        for k in sorted({x[1] for x in placed}):
            need = {x[3] for x in placed if x[1] == k}
            if march is None:
                self._bake(k, skey, [_vary(stance or STANCE.get(k, PL.TROOP_EASE), v) for v in range(3)], need)
            else:
                self._bake(k, gait.__name__, [gait(i / PHASES) for i in range(PHASES)], need)
        for p, k, special, c in placed:
            sc_k = R.uniform(0.965, 1.035)
            if march is None:
                sets, sc = self._bake(k, skey, None, {c})
                rot = rot0
                if face is not None:
                    rot = 180.0 - math.degrees(math.atan2(face[0] - p.x, face[1] - p.y))
                bk = F.Baked(self.shot, [sets[c][R.randrange(3)]], loc=(p.x, p.y, self.ground(p.x, p.y)), rot=rot + R.uniform(-2.5, 2.5), scale=sc * sc_k, name='rank')
            else:
                sets, sc = self._bake(k, gait.__name__, None, {c})
                # im Gleichschritt: alle dieselbe Phase / in step: everyone on the same phase
                bk = F.Baked(self.shot, sets[c], loc=(p.x, p.y, self.ground(p.x, p.y)), rot=rot0 + R.uniform(-1.0, 1.0), scale=sc * sc_k, name='march', offset=0.02, rate=RATE)
                self.march.append((bk, Vector((p.x, p.y, 0.0)), fwd, speed))
            if c >= self.no_shadow:
                for fill, _line in bk.parts:
                    fill.visible_shadow = False
            mat = self.mat
            if self.face_mats and c <= 1:
                v = self.RF.randrange(len(self.face_mats) + 1)
                if v:
                    mat = self.face_mats[v - 1]
            if mat is not None:
                for fill, _line in bk.parts:
                    fill.material_slots[0].link = 'OBJECT'
                    fill.material_slots[0].material = mat
            self.per_class[c] += 1
            self.count += 1
            if special == 'banner':
                self._banner(bk, R)
            elif march is None:
                self.static.setdefault((self.nblocks, c), []).append(bk)
        self.nblocks += 1
        return self

    def merge(self, from_class=2):
        """
        Stehende Figuren der fernen Klassen je Block zu einem Objekt verbinden (Flaechen und Tuschehuellen getrennt): aus
        tausenden Objekten werden wenige Dutzend, das Bild bleibt gleich, das Rendern wird deutlich schneller. Nach allen
        block()-Aufrufen rufen; Fahnentraeger und marschierende Bloecke bleiben einzeln.
        Join the standing figures of the far classes per block into one object (fills and ink hulls separately):
        thousands of objects become a few dozen, the picture stays the same, rendering gets clearly faster. Call after
        all block() calls; standard bearers and marching blocks stay single.
        """
        import bpy
        bpy.context.view_layer.update()
        joined = 0
        for (_blk, c), bks in sorted(self.static.items()):
            if c < from_class or len(bks) < 2:
                continue
            for slot in (1, 0):
                obs = [bk.parts[k][slot] for bk in bks for k in range(len(bk.parts)) if bk.parts[k][slot] is not None]
                if len(obs) < 2:
                    continue
                # das geteilte Netz darf nicht veraendert werden: das Ziel bekommt eine Kopie / the shared mesh must stay untouched: the target gets a copy
                obs[0].data = obs[0].data.copy()
                with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_editable_objects=obs, selected_objects=obs):
                    bpy.ops.object.join()
                joined += len(obs) - 1
            for bk in bks[1:]:
                bpy.data.objects.remove(bk.root)
        self.static = {}
        return joined

    def _banner(self, bk, R):
        """Banner neben dem Traeger: die ersten drei bewegen ihr Tuch, weitere teilen deren Netze / banner beside the bearer: the first three move their cloth, further ones share those meshes"""
        if len(self.banners) < 3:
            b = F.Figure(self.shot, [self.banner_piece], height=self.banner_h, wind=F.Wind((-1, 0, 0.12), strength=0.3, wave=0.16, speed=1.4, phase=R.uniform(0, 6)), ground=(), crease_k=1.2, name='banner')
            self.banners.append(b)
            root = b.root
            k = (self.banner_h / (b.model_h * L.TILE)) / bk.root.scale[0]
        else:
            src = self.banners[R.randrange(3)]
            b = F.Baked(self.shot, [src.bake_shared()], scale=1.0, name='banner')
            root = b.root
            k = src.scale / bk.root.scale[0]
        root.parent = bk.root
        root.location = Vector((-0.36, -0.12, 0.0)) * L.TILE
        root.rotation_euler = (0, 0, math.radians(R.uniform(-25, 25)))
        root.scale = (k, k, k)

    def update(self, t):
        for bk, p0, fwd, v in self.march:
            p = p0 + fwd * (v * t)
            bk.root.location = Vector((p.x, p.y, self.ground(p.x, p.y)))
            bk.update(t)
        for b in self.banners:
            b.update(t)
