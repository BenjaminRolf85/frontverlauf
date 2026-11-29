"""
Anime-Schnitt E4c (1 s): Detail. Valens Haende schliessen sich um den Griff des aufgestuetzten Schwerts (aus der
gelockerten Gebetshaltung in den festen Griff), ein Lichtstreif laeuft die Klinge hinab und die Hohlkehle leuchtet auf.
Hinter den Haenden der Platz mit den Knienden und die Kathedrale; dazu ein kaum merkliches Heranfahren. Gleicher
Standort wie E4b, das Hauptlicht ist zur Kamera gedreht.
Anime cut E4c (1 s): detail. Valen's hands close on the grip of the planted sword (from the loosened hold of the prayer
into a firm grip), a streak of light runs down the blade and the fuller lights up. Behind the hands the square with the
kneeling ranks and the cathedral; with a barely noticeable push-in. The same place as in E4b, the key turned to the
camera.
"""
import math
import os

from mathutils import Vector

from ... import alvenia as AV
from ... import anime as A
from ... import leaders as LD
from ... import lib as L
from ... import poses as P
from ... import poses_leaders as PL
from ... import world as W
from . import e4b

DUR = 1.0
# Kamera: Abstand vom Griff, Winkel gegen die Blickrichtung der Figur (+ = von ihrer linken Seite), Hoehe gegen den Griff
# camera: distance from the grip, angle against the figure's facing (+ = from her left side), height against the grip
CAM = (1.3, -30.0, 0.08)
PLAN_VIEW = 26.0


def build():
    s = L.Shot(DUR)
    s.cam.data.lens = 85
    s.cam.data.clip_start, s.cam.data.clip_end = 0.05, 14000.0
    fig = e4b.priestess(s, pose=PL.VALEN_PRAY)
    fig.track([(0.0, PL.VALEN_PRAY), (0.16, PL.VALEN_PRAY), (0.5, PL.VALEN_VIGIL, L.ease_io), (DUR, PL.VALEN_VIGIL)])
    fig.layer(P.breathe(0.5, phase=0.2))
    fig.update(0.0)
    hilt = fig.bone_world('sword', (0, 0.03, 0))
    # Kamera um die Figur gedreht wie in der Probe: vorn, etwas von ihrer rechten Seite / camera turned about the figure as in the proof: in front, slightly from her right
    a = math.radians(e4b.FACING + CAM[1])
    cam0 = hilt + Vector((math.sin(a) * CAM[0], -math.cos(a) * CAM[0], CAM[2]))
    aim = Vector((0, 0, -0.05))
    s.look(cam0, hilt + aim)
    view_az = math.degrees(math.atan2(hilt.x - cam0.x, hilt.y - cam0.y))
    # Hauptlicht zur Kamera gedreht / the key turned to the camera
    sdir = AV.lights(s, 180.0 + view_az - 14.0, 30.0)
    army = os.environ.get('FV_E4_ARMY', '1') == '1'
    place = AV.Alvenia(s, cam0, plan=AV.plan(e4b.in_view(cam0, view_az, half=14.0), guard=False), army=army, near=(-24.0, -6.0, 24.0, 42.0), shafts=[], vehicles=False, birds=False)
    AV.sky(s, cam0)
    AV.finish(s, sdir)
    flash = L.mesh_obj(s, 'flash', [(0, 0, 0)] * 4, [(0, 1, 2, 3)], L.flat(LD.lin('white'), name='blade_flash', alpha=0.85))
    flash.visible_shadow = False
    # Lichtblitz am Stein der Parierstange: weiche additive Scheibe mit Strahlenkreuz zur Kamera
    # glint on the cross-guard's gem: a soft additive disc with a ray cross facing the camera
    gm = W.MeshB()
    gcol = A.cmix('white', 'alveniaBeam', 0.4)
    gm.card((0, 0, 0), 1.0, 1.0, tuple(cam0), gcol, mat=0, alpha=0.9)
    gm.card((0, 0, 0), 3.4, 0.16, tuple(cam0), gcol, mat=0, alpha=0.9)
    gm.card((0, 0, 0), 0.16, 3.4, tuple(cam0), gcol, mat=0, alpha=0.9)
    glint = gm.build(s, 'av_glint', [W.sprite_mat('av_glint', attr_col=True, add=True, shape='disc', keep=1.0)], weld=False, shadow=False)

    @s.on
    def update(t):
        fig.update(t)
        place.update(t)
        # Lichtstreif: schmales schraeges Band, das von der Parierstange zur Spitze wandert / streak: a narrow slanted band travelling from the guard to the tip
        k = L.seg(t, 0.42, 0.92)
        p0 = fig.bone_world('sword', (0, -0.1, 0))
        p1 = fig.bone_world('sword', (0, -1.9, 0))
        sx = fig.bone_world('sword', (1, 0, 0)) - fig.bone_world('sword', (0, 0, 0))
        sz = (fig.bone_world('sword', (0, 0, 1)) - fig.bone_world('sword', (0, 0, 0))).normalized()
        if (cam0 - p0).dot(sz) < 0:
            sz = -sz
        ax = p1 - p0
        cc = p0 + ax * (-0.03 + 0.2 * k) + sz * 0.012
        w = sx.normalized() * 0.03
        ln = ax.normalized() * (0.07 if 0.0 < k < 1.0 else 0.0)
        for i, v in enumerate((cc - w - ln * 0.4, cc + w + ln * 0.6, cc + w + ln * 1.6, cc - w + ln * 0.6)):
            flash.data.vertices[i].co = v
        flash.data.update()
        # die Hohlkehle leuchtet mit dem festen Griff auf / the fuller lights up with the firm grip
        LD.glow(fig, 'fig_alvenia_body', 0.35 + 0.65 * L.ease_io(L.seg(t, 0.3, 0.7)))
        g = L.seg(t, 0.5, 0.62) * (1.0 - 0.75 * L.ease_io(L.seg(t, 0.62, 0.95)))
        glint.location = fig.bone_world('sword', (0, -0.07, 0)) + (cam0 - hilt).normalized() * 0.05
        gs = max(1e-4, 0.11 * g)
        glint.scale = (gs, gs, gs)
        p = L.ease_out(L.seg(t, 0, DUR))
        h = fig.bone_world('sword', (0, 0.03, 0))
        s.look(cam0 + (h - cam0).normalized() * (0.05 * p), h + aim)

    update(0.0)
    return s
