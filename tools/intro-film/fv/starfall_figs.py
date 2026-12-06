"""
Die Figuren des Sternfalls (Anime-Schnitt, Stufe D1): Teile, Koerperhoehe, Gesichtszeichnungen, Wind und Ausweichen
des Tuchs, wie fv/leaders.py fuer die Anfuehrer der Menschen. make() stellt eine Figur auf, cultist() einen knienden
Glaeubigen.
The figures of the Starfall (anime cut, stage D1): pieces, body height, face drawings, wind and cloth collision, as
fv/leaders.py for the human leaders. make() places a figure, cultist() a kneeling faithful.
"""
from . import figure as F
from . import lib as L
from . import leaders as LD
from . import poses_starfall as PS

FIGS = {
    'vesper': {
        'pieces': ['fig_vesper_body', 'fig_vesper_head', 'fig_vesper_robe'], 'head': 'fig_vesper_head', 'cloth': ['fig_vesper_robe'],
        'faces': {'neutral': 'fig-vesper-head', 'rapture': 'fig-vesper-head-rapture'},
        'height': 1.92, 'wind': dict(direction=(-0.85, 0, -0.5), strength=0.22, wave=0.06, speed=0.8), 'stand': PS.MALACHAR_STAND, 'hero': PS.MALACHAR_RAISE, 'hero_rot': 0,
        'collide': {'fig_vesper_robe': LD.LEGS + LD.BODY},
    },
    'zyrr': {
        'pieces': ['fig_zyrr_body', 'fig_zyrr_head', 'fig_zyrr_veil'], 'head': 'fig_zyrr_head', 'cloth': ['fig_zyrr_veil'],
        'faces': {'neutral': 'fig-zyrr-head', 'resolve': 'fig-zyrr-head-resolve'},
        'height': 2.15, 'wind': dict(direction=(-0.8, 0, -0.6), strength=0.3, wave=0.09, speed=0.9), 'stand': PS.XYL_STAND, 'hero': PS.XYL_REACH, 'hero_rot': 10,
        'collide': {'fig_zyrr_veil': LD.LEGS + LD.BODY},
    },
    'nexus': {
        'pieces': ['fig_nexus_body', 'fig_nexus_head', 'fig_nexus_eye'], 'head': 'fig_nexus_head', 'cloth': [],
        'height': 1.95, 'stand': PS.NEXUS_SLEEP, 'hero': PS.NEXUS_WAKE, 'hero_rot': 0,
    },
}


def make(shot, key, loc=(0, 0, 0), rot=0.0, wind=None, pose=None, t=0.0, height=None):
    sp = FIGS[key]
    w = wind if wind is not None else (F.Wind(**sp['wind']) if sp.get('wind') else None)
    fig = F.Figure(shot, sp['pieces'], loc=loc, rot=rot, height=height or sp['height'], wind=w, name=key, ground=sp.get('ground', ('ballL', 'heelL', 'ballR', 'heelR')))
    for c in sp.get('cloth', []):
        fig.no_rim(c)
    for piece, caps in sp.get('collide', {}).items():
        fig.collide(piece, caps)
    LD.glow_keys(fig)
    fig.set_pose(pose if pose is not None else sp['stand'])
    fig.update(t)
    return fig


# Modellhoehe eines stehenden Mannes der Menge (Sohle bis Scheitel, Modelleinheiten) / model height of a standing man of the crowd
MAN_MODEL_H = 2.896


def cultist(shot, loc=(0, 0, 0), rot=0.0, pose=None, crowd=True, height=1.74, name='cultist'):
    """
    Kniender Glaeubiger (Kuttenhuegel auf dem Boden); height = Koerperhoehe stehend, daraus der Massstab.
    Kneeling faithful (robe mound on the ground); height = standing body height, the scale follows from it.
    """
    piece = 'fig_cult_kneel_c' if crowd else 'fig_cult_kneel'
    mh = float(L.unit_data(piece)['figure']['meta']['height'])
    fig = F.Figure(shot, [piece], loc=loc, rot=rot, height=height * mh / MAN_MODEL_H, ground=(), name=name)
    fig.set_pose(pose if pose is not None else PS.CULT_PRAY)
    fig.update(0.0)
    return fig
