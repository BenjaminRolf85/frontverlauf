"""
Menschen der alten Welt (Anime-Schnitt, Stufe A3): Zivilisten und Soldaten aus web/figureCivil.ts als Filmfiguren.
People of the old world (anime cut, stage A3): civilians and soldiers from web/figureCivil.ts as film figures.

- CAST: Personen (Modell, Koerperhoehe in Metern). person() stellt eine bewegliche Figur auf, recolour() faerbt ihre
  Kleidung um (die Farben der Kleidung sind Eckenfarben; der Export nennt sie in meta.palette).
- Posen und kurze Schleifen als Tabellen (fv/poses_people.py): tragen, Karren schieben, Glas heben, ans Tor klopfen,
  Faust heben, warten, rennen, Fahne halten, schreiben, hocken.
- Crowd: eine Menge in drei Entfernungsklassen. Nah: bewegliche Figuren (Atmen, Gewicht verlagern, Kopf drehen). Mittel
  und fern: gebackene Kopien (halbe Dreiecke nur mit Umriss; fern ohne Tusche und ohne Schattenwurf), die als Ganzes
  leicht schwanken.
- CAST: people (model, body height in metres). person() sets up a movable figure, recolour() recolours its clothes (the
  clothes' colours are vertex colours; the export names them in meta.palette).
- poses and short loops as tables (fv/poses_people.py): carrying, pushing a cart, raising a glass, knocking at the gate,
  raising a fist, waiting, running, holding a flag, writing, crouching.
- Crowd: a crowd in three distance classes. Near: movable figures (breathing, shifting weight, turning the head). Mid
  and far: baked copies (half the triangles with the silhouette only; far without ink and without cast shadows) that
  sway slightly as a whole.
"""
import math

import numpy as np
from mathutils import Vector

from . import figure as F
from . import lib as L
from . import poses as P
from . import world as W

ATLAS = 'fig-civil'
# Person -> (Modell, Koerperhoehe in Metern) / person -> (model, body height in metres)
CAST = {
    'worker': ('fig_civil_worker', 1.78), 'docker': ('fig_civil_docker', 1.8), 'banker': ('fig_civil_banker', 1.72), 'gent': ('fig_civil_gent', 1.76),
    'clerk': ('fig_civil_clerk', 1.74), 'oldman': ('fig_civil_oldman_stick', 1.68), 'lady': ('fig_civil_lady', 1.66), 'mother': ('fig_civil_mother', 1.63),
    'boy': ('fig_civil_boy', 1.2), 'girl': ('fig_civil_girl', 1.1), 'soldier': ('fig_civil_soldier_rifle', 1.78),
    'banker_glass': ('fig_civil_banker_glass', 1.72), 'gent_glass': ('fig_civil_gent_glass', 1.76), 'lady_glass': ('fig_civil_lady_glass', 1.66),
    'soldier_plain': ('fig_civil_soldier', 1.78), 'oldman_plain': ('fig_civil_oldman', 1.68),
    'porter': ('fig_civil_porter', 1.8), 'citizen': ('fig_civil_citizen', 1.73), 'matron': ('fig_civil_matron', 1.6),
}


def person(shot, who, loc=(0, 0, 0), rot=0.0, height=None, pose=None, wind=None, crowd=False, colours=None, name=None, pieces=None, **kw):
    """
    Eine Person als bewegliche Figur. who = Name aus CAST; crowd = vereinfachtes Netz (Menge); colours = {Teil: Farbe}
    fuer recolour(); pieces = eigene Teilliste (Koerper und Kopf getrennt fuer Nahaufnahmen).
    One person as a movable figure. who = a name from CAST; crowd = the simplified mesh (crowds); colours = {part: colour}
    for recolour(); pieces = an own piece list (body and head separate for close-ups).
    """
    model, h = CAST[who]
    if pieces is None:
        pieces = [model + ('_c' if crowd else '')]
    fig = F.Figure(shot, pieces, loc=loc, rot=rot, height=height or h, wind=wind, name=name or who, crease_k=kw.pop('crease_k', 1.3), **kw)
    if colours:
        recolour(fig, colours)
    if pose is not None:
        fig.set_pose(pose)
        fig.update(0.0)
    return fig


def recolour(fig, colours, tol=0.004):
    """
    Kleidung umfaerben: colours = {Name aus meta.palette (top, bottom, hat, second, skin, hair, a, b): Farbe (Token,
    Hex oder linear)}. Wirkt auf alle Teile der Figur; vor bake() aufrufen.
    Recolour the clothes: colours = {a name from meta.palette (top, bottom, hat, second, skin, hair, a, b): colour (token,
    hex or linear)}. Applies to all pieces of the figure; call it before bake().
    """
    for pc in fig.pieces:
        pal = pc.data['figure'].get('meta', {}).get('palette') or {}
        if not pal:
            continue
        att = pc.fill_me.color_attributes['Col']
        n = len(att.data)
        col = np.empty(n * 4, np.float32)
        att.data.foreach_get('color', col)
        col = col.reshape(-1, 4)
        src = col[:, :3].copy()
        for key, new in colours.items():
            if key not in pal:
                continue
            old = np.asarray(pal[key], np.float32)
            m = np.abs(src - old[None, :]).max(axis=1) < tol
            # Abschattungen derselben Farbe (Kragen, Aufschlag) bleiben im Verhaeltnis / shades of the same colour (collar, cuff) keep their ratio
            col[m, :3] = np.asarray(W.col(new)[:3], np.float32)[None, :]
        att.data.foreach_set('color', col.ravel())
        pc.fill_me.update()
    return fig


def _drop(shot, fig):
    """Die Vorlage aus der Linienpflege nehmen (sie ist versteckt) / take the template out of the line upkeep (it is hidden)"""
    obs = {fill for fill, _line in fig.obs.values()}
    shot.units[:] = [r for r in shot.units if r['parts'][0][0] not in obs]


def _key(d):
    return tuple(sorted((k, str(v)) for k, v in (d or {}).items()))


class Crowd:
    """
    Eine Menge in drei Entfernungsklassen (Abstand zur Kamera cam): naeher als near bewegliche Figuren mit kleiner
    Bewegung (Atmen, Gewicht, Kopf), bis mid gebackene Kopien mit halben Dreiecken und nur dem Umriss, dahinter Kopien
    ohne Tusche und ohne Schattenwurf. Gebackene Kopien gleicher Person, Pose und Farben teilen ein Netz; jede schwankt
    als Ganzes ein wenig um ihre Fuesse.
    A crowd in three distance classes (distance to the camera cam): nearer than near movable figures with small motion
    (breathing, weight, head), up to mid baked copies with half the triangles and the silhouette only, beyond that copies
    without ink and without cast shadows. Baked copies of the same person, pose and colours share a mesh; each sways a
    little about its feet as a whole.
    """

    def __init__(self, shot, cam, near=9.0, mid=28.0, wind=None, atlas=2048, mid_lod=0.5, far_ratio=0.3, full=0.0, sway=1.0, mid_shadow=None):
        # mid_shadow: bis zu dieser Entfernung werfen gebackene Kopien Schatten (None = alle der mittleren Klasse)
        # mid_shadow: baked copies cast shadows up to this distance (None = all of the mid class)
        self.shot, self.cam = shot, Vector(cam)
        self.near, self.mid, self.wind = near, mid, wind
        self.atlas, self.mid_lod, self.far_ratio, self.full, self.sway, self.mid_shadow = atlas, mid_lod, far_ratio, full, sway, mid_shadow
        self.plan = []
        self.live = []
        self.baked = []
        # Flaechenobjekte der gebackenen Kopien (z. B. fuer Spiegelbilder im Wasser) / fill objects of the baked copies (e.g. for mirror images in water)
        self.objects = []

    def add(self, who, loc, rot=0.0, pose=None, height=None, colours=None, key=None, layers=None, idle=1.0, live=None, scale=None, track=None):
        """
        Person vormerken. pose = Tabelle; key = Name der Pose fuers Teilen gebackener Netze (sonst die Tabelle selbst);
        layers = Schleifen fuer bewegliche Figuren; live = True / False erzwingt die Klasse; scale = {Knochen: Massstab}
        (Koerperbau); track = Schluesselposen statt pose.
        Queue a person. pose = table; key = the pose's name for sharing baked meshes (the table itself otherwise);
        layers = loops for movable figures; live = True / False forces the class; scale = {bone: scale} (build); track =
        key poses instead of pose.
        """
        self.plan.append({'who': who, 'loc': Vector(loc), 'rot': rot, 'pose': pose or P.STAND, 'h': height or CAST[who][1], 'colours': colours, 'key': key,
                          'layers': layers or [], 'idle': idle, 'live': live, 'scale': scale, 'track': track})
        return self

    def build(self):
        from . import poses_people as PP
        shot = self.shot
        order = sorted(range(len(self.plan)), key=lambda i: (self.plan[i]['loc'] - self.cam).length)
        cache = {}

        def frames(it, cls, dist):
            k = (it['who'], it['key'] or _key(it['pose']), _key(it['colours']), _key(it['scale']), cls, round(dist, 1))
            if k not in cache:
                if cls == 'far':
                    mid = frames(it, 'mid', dist)
                    cache[k] = ([[(F.decimate(f, self.far_ratio), None, d, 0.5) for f, _i, d, _w in mid[0][0]]], mid[1])
                else:
                    fig = person(shot, it['who'], crowd=True, colours=it['colours'], wind=self.wind, height=CAST[it['who']][1])
                    pose = dict(it['pose'])
                    if it['scale']:
                        pose['scale'] = it['scale']
                    fig.set_pose(pose)
                    fig.update(0.0)
                    cache[k] = ([fig.bake(ink_px=(shot.px(dist), shot.px_out(dist)), lod=self.mid_lod)], fig.scale)
                    fig.hide()
                    _drop(shot, fig)
            return cache[k]

        todo = []
        for n, i in enumerate(order):
            it = self.plan[i]
            d = (it['loc'] - self.cam).length
            live = it['live'] if it['live'] is not None else d < self.near
            if live:
                continue
            cls = 'mid' if d < self.mid else 'far'
            # Linienbreite fuer zwei Entfernungen backen / bake the line width for two distances
            ref = self.near * 1.1 if d < (self.near + self.mid) * 0.5 else (self.near + self.mid) * 0.55
            if self.near <= 0.0:
                # ohne Nahbereich (alles gebacken, z. B. ferne Figuren am Steg): Linienbreite fuer die eigene Entfernung, auf 10 m gerundet
                # without a near range (everything baked, e.g. far figures on a jetty): line width for the figure's own distance, rounded to 10 m
                ref = max(10.0, round(d / 10.0) * 10.0)
            todo.append((it, cls, ref if cls == 'mid' else (self.near + self.mid) * 0.55, n))
        # erst backen (das Vereinfachen wertet die Szene aus), dann die Kopien aufstellen / bake first (simplifying evaluates the scene), then place the copies
        for it, cls, ref, n in todo:
            frames(it, cls, ref)
        for it, cls, ref, n in todo:
            fr, sc = frames(it, cls, ref)
            b = F.Baked(shot, fr, loc=it['loc'], rot=it['rot'], scale=sc * it['h'] / CAST[it['who']][1], name='crowd_%s_%d' % (it['who'], n))
            self.baked.append((b.root, math.radians(it['rot']), n * 0.6180339 % 1.0))
            self.objects += [fill for fill, _line in b.parts]
            if self.mid_shadow is not None and (it['loc'] - self.cam).length > self.mid_shadow:
                for fill, _line in b.parts:
                    fill.visible_shadow = False
        for n, i in enumerate(order):
            it = self.plan[i]
            d = (it['loc'] - self.cam).length
            live = it['live'] if it['live'] is not None else d < self.near
            if not live:
                continue
            fig = person(shot, it['who'], loc=it['loc'], rot=it['rot'], height=it['h'], crowd=d > self.full, colours=it['colours'], wind=self.wind, name='near_%s_%d' % (it['who'], n))
            if it['track']:
                fig.track(it['track'])
            else:
                pose = dict(it['pose'])
                if it['scale']:
                    pose['scale'] = it['scale']
                fig.set_pose(pose)
            if it['idle']:
                fig.layer(PP.idle(seed=n * 1.7 + 0.3, breath=it['idle'], sway=it['idle'], look=it['idle']))
            for fn in it['layers']:
                fig.layer(fn)
            fig.update(0.0)
            it['fig'] = fig
            self.live.append(fig)
        nm = sum(1 for t in todo if t[1] == 'mid')
        print('CROWD live %d (full %d), mid %d, far %d, baked sets %d' % (len(self.live), sum(1 for i in self.plan if (i['loc'] - self.cam).length <= self.full and i.get('fig')), nm, len(todo) - nm, len(cache)), flush=True)
        if self.atlas:
            for img in L.atlas_images(ATLAS):
                if img.size[0] > self.atlas:
                    img.scale(self.atlas, self.atlas)
        return self

    def figure(self, index):
        """Die bewegliche Figur des index-ten add() (oder None) / the movable figure of the index-th add() (or None)"""
        return self.plan[index].get('fig')

    def update(self, t):
        for fig in self.live:
            fig.update(t)
        k = self.sway
        for root, rz, ph in self.baked:
            a = math.sin((t * 0.17 + ph) * 2 * math.pi)
            b = math.sin((t * 0.11 + ph * 1.9) * 2 * math.pi)
            root.rotation_euler = (math.radians(0.7 * b * k), math.radians(0.9 * a * k), rz + math.radians(1.6 * b * k))


class Flag:
    """
    Schlichte Fahne an einer Stange (fig_civil_flag): bewegliches Tuch im Wind. colours = {'a': obere Bahn, 'b':
    untere Bahn}. follow(fn) fuehrt den Stangenfuss je Bild nach (Hand eines Traegers).
    A plain flag on a pole (fig_civil_flag): moving cloth in the wind. colours = {'a': upper band, 'b': lower band}.
    follow(fn) makes the pole's foot follow per frame (a bearer's hand).
    """

    def __init__(self, shot, loc=(0, 0, 0), rot=0.0, height=2.9, colours=None, wind=None, phase=0.0, tilt=(0.0, 0.0), glow=0.0):
        self.fig = F.Figure(shot, ['fig_civil_flag'], loc=loc, rot=rot, height=height, wind=wind or F.Wind((-1, 0, 0.15), 0.3, 0.16, speed=1.3, phase=phase), ground=(), crease_k=1.2, name='flag')
        if colours:
            recolour(self.fig, colours)
        self.root = self.fig.root
        self.rot = math.radians(rot)
        self.tilt = tilt
        self.root.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), self.rot)
        self.fn = None
        self.fig.no_rim('fig_civil_flag')
        if glow:
            # Tuch im Gegenlicht leuchtet durch: Eigenleuchten auf den Tuchecken (alles ausser Stange und Knauf)
            # cloth against the light glows through: self glow on the cloth corners (everything but pole and finial)
            pc = self.fig.pieces[0]
            cloth = pc.fskin.cloth[pc.loop_vert] > 1e-4
            att = pc.fill_me.attributes['glow']
            g = np.zeros(len(att.data) * 3, np.float32)
            att.data.foreach_get('vector', g)
            g = g.reshape(-1, 3)
            g[cloth, 0] = glow
            att.data.foreach_set('vector', g.ravel())

    def follow(self, fn):
        self.fn = fn
        return self

    def update(self, t):
        if self.fn is not None:
            self.root.location = Vector(self.fn(t))
        self.fig.update(t)


def reach(fig, pose, target, mark='gripR', side='R', iters=60, slide=False, lean=True):
    """
    Pose so anpassen, dass ein benannter Punkt der Hand ein Ziel in der Welt trifft: Schulter (nach vorn, abspreizen),
    Ellbogen und (lean) die Beugung von Ruecken und Brust werden schrittweise nachgestellt (kein Loeser, nur
    Koordinatenabstieg). slide = True: der Standpunkt der Figur rutscht waagerecht mit, nur die Hoehe wird gesucht.
    Rueckgabe: (neue Pose, Restfehler in Metern).
    Adjust a pose so a named point of the hand meets a target in the world: shoulder (forward, out), elbow and (lean) the
    bend of spine and chest are nudged step by step (no solver, plain coordinate descent). slide = True: the figure's
    standing point slides along horizontally, only the height is searched. Returns (new pose, remaining error in metres).
    """
    pose = dict(F.expand(pose))
    var = {'arm' + side: [0, 1], 'elbow' + side: [0]}
    if lean:
        var.update({'spine': [0], 'chest': [0]})
    lim = {'elbow' + side: (0.0, 140.0), 'spine': (-10.0, 46.0), 'chest': (-10.0, 30.0)}
    for k in var:
        base = list(pose.get(k, fig.rig.bind.get(k, [0, 0, 0])))
        pose[k] = base + [0.0] * (3 - len(base)) if k.startswith('arm') or k in ('spine', 'chest') else base
    tgt = Vector(target)

    def err():
        fig.set_pose(pose)
        fig.update(0.0)
        g = fig.world(mark)
        if slide:
            fig.root.location.x += tgt.x - g.x
            fig.root.location.y += tgt.y - g.y
            return abs(g.z - tgt.z)
        return (g - tgt).length

    best = err()
    step = 8.0
    for _ in range(iters):
        improved = False
        for k, idxs in var.items():
            for idx in idxs:
                for sgn in (1, -1):
                    old = pose[k][idx]
                    new = old + sgn * step
                    if k in lim:
                        new = min(lim[k][1], max(lim[k][0], new))
                    pose[k] = list(pose[k])
                    pose[k][idx] = new
                    d = err()
                    if d < best - 1e-5:
                        best, improved = d, True
                    else:
                        pose[k][idx] = old
        if not improved:
            step *= 0.5
            if step < 0.2:
                break
    best = err()
    return pose, best
