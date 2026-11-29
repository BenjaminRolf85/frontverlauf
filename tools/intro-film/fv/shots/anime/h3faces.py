"""
Kontrollbogen der Stufe H3: die Gesichtsvarianten der Soldaten. FV_PEOPLE = korvat, dravon oder alvenia: vier Soldaten
nebeneinander (Grundgesicht und die drei Varianten aus den Atlanten '<atlas>-f1' .. '-f3'), Kopf und Schultern im Licht
der Bogen.
Check sheet of stage H3: the soldiers' face variants. FV_PEOPLE = korvat, dravon or alvenia: four soldiers side by side
(base face and the three variants from the atlases '<atlas>-f1' .. '-f3'), head and shoulders in the sheets' light.
"""
import os

from ... import figure as F
from ... import lib as L
from ... import poses_leaders as PL
from .leadsheet import stage

KITS = {'korvat': ('fig_korvat_guard', 'fig-korvat-army'), 'dravon': ('fig_dravon_guard', 'fig-dravon-army'), 'alvenia': ('fig_alvenia_warden', 'fig-alvenia-army')}


def build():
    who = os.environ.get('FV_PEOPLE', 'korvat')
    kit, atlas = KITS[who]
    s = stage()
    gap = 0.62
    for v in range(4):
        f = F.Figure(s, [kit], loc=((v - 1.5) * gap, 0, 0), rot=8.0 - 5.0 * v, height=1.8, name='face%d' % v)
        f.set_pose(PL.TROOP_ORDER if 'guard' in kit or 'warden' in kit else PL.TROOP_EASE)
        f.update(0.0)
        if v:
            fill = f.obs[kit][0]
            fill.material_slots[0].link = 'OBJECT'
            fill.material_slots[0].material = L.inked_mat(s, '%s-f%d' % (atlas, v))
    s.cam.data.lens = 70
    s.look((0, -5.8, 1.62), (0, 0, 1.5))
    return s
