"""
A04a (13-15 s): "Dann der Grosse Stillstand." Gross: das Gesicht des Bankiers auf der Terrasse. In seinen Brillenglaesern
spiegelt sich die erleuchtete Stadt, hinter ihm stehen ihre Lichter als weiche Scheiben in der Daemmerung. Das Licht
flackert zweimal, dann faellt es aus: die Scheiben verloeschen in Gruppen, die Glaeser werden dunkel, die Augen dahinter
sind weit aufgerissen, und der einzige Glanz, der bleibt, ist kalt und cyan (NEXUS). Kamera: gross, langsame Zufahrt.
A04a (13-15 s): "Then the Great Standstill." Close: the banker's face on the terrace. His spectacles mirror the lit
city, behind him its lights stand as soft discs in the dusk. The light flickers twice, then it fails: the discs die in
groups, the lenses turn dark, the eyes behind them are wide open, and the only gleam that stays is cold and cyan
(NEXUS). Camera: close, a slow push in.

Die Wechsel sind hart wie im Zeichentrick (kein Ueberblenden): Brillenglaeser als drei Teile (alle Fenster, wenige,
dunkel), das Gesicht ueber ein gezeichnetes Zwischenbild.
The changes are hard as in cel animation (no cross-fades): the lenses as three pieces (all windows, few, dark), the
face through a drawn in-between.
"""
import numpy as np
from mathutils import Vector

from ... import anime as A
from ... import lib as L
from ... import people as PE
from ... import poses as P
from ... import poses_people as PP
from ... import world as W

DUR = 2.0
PIECES = ['fig_civil_banker_body', 'fig_civil_banker_head', 'fig_civil_banker_lensA', 'fig_civil_banker_lensB', 'fig_civil_banker_lensC']
FACES = ['fig-civil-banker-head', 'fig-civil-banker-head-widehalf', 'fig-civil-banker-head-wide']
# Zeiten: erstes Flackern, zweites Flackern, Ausfall / times: first flicker, second flicker, failure
T1, T2, T3 = 0.72, 0.98, 1.17


def level(t):
    """Helligkeit des Lichts 0..1 und Zustand der Glaeser (A, B, C) / brightness of the light 0..1 and the lenses' state (A, B, C)"""
    if t < T1:
        return 1.0, 'A'
    if t < T1 + 0.085:
        return 0.42, 'B'
    if t < T2:
        return 0.9, 'A'
    if t < T2 + 0.085:
        return 0.3, 'B'
    if t < T3:
        return 0.62, 'B'
    return 0.0, 'C'


def build():
    s = L.Shot(DUR)
    c = A.cmix
    R = np.random.default_rng(13)
    s.cam.data.lens = 90
    s.cam.data.clip_start, s.cam.data.clip_end = 0.05, 4000.0
    # Stufe C1: Hauptlicht von der Seite (vorher fast von vorn: das Gesicht lag als flache Scheibe im Licht); die
    # Grenze zwischen Licht und Schatten laeuft ueber Nase und Wange und gibt dem Kopf Form
    # stage C1: the key from the side (before almost frontal: the face lay in the light as a flat disc); the edge
    # between light and shade runs across nose and cheek and gives the head form
    key_w, dw = A.sun_rot(-108.0, 16.0)
    key_c, dc = A.sun_rot(-58.0, 26.0)
    s.sunlight(rot=tuple(key_w))
    L.sky(s, [(-1, 'ink900'), (-0.1, tuple(A.lin(c('sky900', 'ink900', 0.3)))), (0.25, tuple(A.lin(c('sky800', 'sunDusk', 0.12)))), (1, tuple(A.lin(c('sky900', 'ink900', 0.5))))])
    fig = PE.person(s, 'banker', loc=(0, 0, 0), rot=-26, pieces=PIECES, crease_k=1.5)
    fig.set_pose({**PP.GLASS, 'chest': [-4, 0, 6], 'neck': [2, 0, 4], 'head': [-1, 1, 6]})
    fig.track([(0.0, {**PP.GLASS, 'chest': [-4, 0, 6], 'neck': [2, 0, 4], 'head': [-1, 1, 6]}), (T3 - 0.02, {**PP.GLASS, 'chest': [-4, 0, 6], 'neck': [2, 0, 4], 'head': [-1, 1, 6]}),
               (T3 + 0.16, {**PP.GLASS, 'chest': [-5, 0, 6], 'neck': [1, 0, 4], 'head': [-2.5, 1, 6]}, L.ease_out)])
    fig.layer(P.breathe(0.7, phase=0.3))
    fig.face_setup('fig_civil_banker_head', FACES)
    fig.face([(0.0, FACES[1], 0.0), (T2, FACES[1], 1.0), (T3, FACES[2], 1.0)], step=True)
    fig.update(0.0)
    eyes0 = fig.bone_world('head', (0, 0.135, 0.17))

    # ----- die Lichter der Stadt als weiche Scheiben hinter ihm; jede hat ihre Abschaltzeit / the city's lights as soft discs behind him; each has its switch-off time -----
    halo = W.sprite_mat('a04a_bokeh', attr_col=True, add=True, shape='disc', switch=True, keep=1.0)
    cam0 = eyes0 + Vector((0.12, -0.86, -0.05))
    mb = W.MeshB()
    warm = [c('window300', 'yellow400', 0.3), c('sunDusk', 'window300', 0.4), c('yellow400', 'paper50', 0.3), c('meridonOrange', 'window300', 0.5)]
    for i in range(120):
        y = float(R.uniform(7.0, 16.0))
        x = float(R.uniform(-0.3, 0.3)) * y
        z = eyes0.z + float(R.uniform(-0.16, 0.16)) * y
        # die Viertel fallen von hinten nach vorn aus: ferne Scheiben zuerst / the districts fail from the back to the front: far discs first
        off = T1 + 0.03 + (T3 - T1 - 0.03) * (1.0 - (y - 7.0) / 9.0) * float(R.uniform(0.75, 1.0)) if i % 5 else T3
        sz = 0.034 * y * float(R.uniform(0.5, 1.4))
        mb.card((x, y, z), sz, sz, tuple(cam0), warm[i % 4], mat=0, alpha=float(R.uniform(0.35, 0.75)), off=off, hsh=0.5)
    # das Rechenzentrum: eine kalte Scheibe, die bleibt / the data centre: one cold disc that stays
    mb.card((-2.5, 12.0, eyes0.z + 1.0), 0.4, 0.4, tuple(cam0), 'nexusGlow', mat=0, alpha=0.9, off=W.NEVER, hsh=0.5)
    mb.card((-2.5, 12.0, eyes0.z + 1.0), 1.3, 1.3, tuple(cam0), 'nexusGlow', mat=0, alpha=0.3, off=W.NEVER, hsh=0.5)
    mb.build(s, 'bokeh', [halo], weld=False, shadow=False)

    warm_l = (A.lin(c(c('sky700', 'skyMid', 0.4), 'sunDusk', 0.3)), A.lin(c('sunDusk', 'paper50', 0.45) * 0.92), tuple(x * 1.06 for x in A.lin(c('paper50', 'yellow400', 0.14))[:3]) + (1,))
    cold_l = (A.lin(c('sky800', 'sky700', 0.35)), A.lin(c('sky700', 'moon300', 0.2)), A.lin(c('nexusGlow', 'sky700', 0.35)))
    lens = {k: fig.obs['fig_civil_banker_lens' + k] for k in 'ABC'}

    def update(t):
        k, st = level(t)
        fig.update(t)
        for name, (fill, line) in lens.items():
            # nach dem Ausfall sind die Glaeser klar: man sieht die aufgerissenen Augen / after the failure the lenses are clear: the wide eyes show
            L.hide(fill, name != st or st == 'C')
        # Lichtbaender: warm, im Flackern dunkler, nach dem Ausfall kalt mit schmalem Cyan-Saum von hinten links
        # light bands: warm, darker in the flicker, cold after the failure with a narrow cyan fringe from the back left
        if k > 0:
            mix = [tuple(cold_l[i][j] + (warm_l[i][j] - cold_l[i][j]) * (0.25 + 0.75 * k) for j in range(3)) + (1,) for i in range(3)]
            s.sunlight(rot=tuple(key_w))
            s.toon.set_light(*mix)
            s.toon.t1.default_value, s.toon.t2.default_value = 0.1, 0.42
        else:
            s.sunlight(rot=tuple(key_c))
            s.toon.set_light(*cold_l)
            s.toon.t1.default_value, s.toon.t2.default_value = 0.16, 0.74
        W.set_alpha(halo, 0.35 + 0.65 * k if k > 0 else 1.0)
        W.clock(t)
        p = L.ease_out(L.seg(t, 0, DUR))
        e = fig.bone_world('head', (0, 0.135, 0.17))
        s.look(cam0 + (eyes0 - cam0) * (0.12 * p), (e.x * 0.5 + eyes0.x * 0.5, e.y, e.z - 0.022))
    s.on(update)
    update(0.0)
    return s
