"""
Anime-Schnitt E5c (1 s): Detail. Nerezza laesst eine Goldmuenze ueber die Finger der Rechten laufen: die Muenze kippt
von Finger zu Finger um ihre Kante und blitzt im Abendlicht auf. Hinter der Hand der gruene Mantel, das Deck der
Plattform und das Hafenbecken mit einem Zerstoerer; dazu ein kaum merkliches Heranfahren. Gleicher Standort wie E5b.
Anime cut E5c (1 s): detail. Nerezza walks a gold coin across the fingers of her right hand: the coin tips over its
edge from finger to finger and glints in the evening light. Behind the hand the green coat, the platform's deck and the
harbour basin with a destroyer; with a barely noticeable push-in. The same place as in E5b.
"""
import math

from mathutils import Vector

from ... import anime as A
from ... import leaders as LD
from ... import lib as L
from ... import meridon_now as MN
from ... import poses as P
from ... import poses_leaders as PL
from ... import world as W
from . import e5b

DUR = 1.0
# Kamera: Abstand von der Hand, Winkel gegen die Blickrichtung der Figur (- = von ihrer rechten Seite), Hoehe gegen die Hand
# camera: distance from the hand, angle against the figure's facing (- = from her right side), height against the hand
CAM = (0.8, -40.0, 0.36)


def build():
    s = L.Shot(DUR)
    s.cam.data.lens = 85
    s.cam.data.clip_start, s.cam.data.clip_end = 0.05, 16000.0
    fig = e5b.admiral(s, pose=PL.NEREZZA_COIN)
    fig.layer(P.breathe(0.5, phase=0.2))
    fig.update(0.0)
    coin = LD.CoinWalk(s, fig, 'R', rate=3.0, surface=True)
    hand = fig.bone_world('middle1R')
    a = math.radians(e5b.facing() + CAM[1])
    cam0 = hand + Vector((math.sin(a) * CAM[0], -math.cos(a) * CAM[0], CAM[2]))
    aim = Vector((0.03, 0, -0.01))
    s.look(cam0, hand + aim)
    view_az = math.degrees(math.atan2(hand.x - cam0.x, hand.y - cam0.y))
    # Hauptlicht zur Kamera gedreht / the key turned to the camera
    sdir = MN.lights(s, 180.0 + view_az - 30.0, 34.0)
    place = MN.MeridonNow(s, cam0, fleet=e5b.fleet()[:4], wing=e5b.WING, gulls=False, balloons=False)
    MN.sky(s, cam0, az=(-44.0, 36.0))
    MN.finish(s, sdir)
    # Lichtblitz auf der Muenze: weiche additive Scheibe mit Strahlenkreuz / glint on the coin: a soft additive disc with a ray cross
    gm = W.MeshB()
    gcol = A.cmix('flash100', 'yellow400', 0.3)
    gm.card((0, 0, 0), 1.0, 1.0, tuple(cam0), gcol, mat=0, alpha=0.9)
    gm.card((0, 0, 0), 3.2, 0.15, tuple(cam0), gcol, mat=0, alpha=0.9)
    gm.card((0, 0, 0), 0.15, 3.2, tuple(cam0), gcol, mat=0, alpha=0.9)
    glint = gm.build(s, 'now_glint', [W.sprite_mat('now_glint', attr_col=True, add=True, shape='disc', keep=1.0)], weld=False, shadow=False)

    @s.on
    def update(t):
        fig.update(t)
        coin.update(t)
        place.update(t)
        # die Muenze blitzt, wenn sie flach zur Kamera liegt (zweimal in der Sekunde) / the coin glints when it lies flat to the camera (twice in the second)
        g = max(0.0, math.sin(t * 3.0 * math.pi + 0.35)) ** 6
        glint.location = coin.coin.root.matrix_world.translation + (cam0 - hand).normalized() * 0.04
        gs = max(1e-4, 0.085 * g)
        glint.scale = (gs, gs, gs)
        p = L.ease_out(L.seg(t, 0, DUR))
        h = fig.bone_world('middle1R')
        s.look(cam0 + (h - cam0).normalized() * (0.04 * p), h + aim)

    update(0.0)
    return s
