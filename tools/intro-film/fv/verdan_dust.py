"""
Gezeichneter Staubstoss (Stufe C2, B02): statt runder Ballen mit hellem Saum (lasen wie Wattebaeusche) eine flache,
seitlich weggedrueckte Staubbank: viele kleine liegende Ellipsen auf einem niedrigen Kamm, ausgefranster Rand,
weggeschleuderte Brocken und Koerner, drei flache Toene (Fuss dunkel, Mitte, Kuppen hell), keine helle Kante.
Drawn dust burst (stage C2, B02): instead of round lumps with a bright fringe (they read as cotton balls) a flat dust
bank pushed out sideways: many small lying ellipses on a low ridge, a frayed edge, flung clods and grains, three flat
tones (dark foot, middle, light crowns), no bright edge.
"""
import math

import numpy as np

from . import anime as A
from . import world as W


def _bank(seed, dark, mid, light, size=(384, 160)):
    w, h = size
    R = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sdf = np.full((h, w), -1e6, np.float32)
    base = h * 0.9
    n = 26
    for i in range(n):
        u = R.uniform(0.04, 0.96)
        env = math.sin(math.pi * u) ** 0.8
        rx = w * R.uniform(0.035, 0.085) * (0.6 + 0.6 * env)
        ry = rx * R.uniform(0.45, 0.75)
        cx = w * u
        cy = base - ry * 0.6 - env * h * R.uniform(0.04, 0.42)
        np.maximum(sdf, ry - np.sqrt(((xx - cx) * ry / rx) ** 2 + (yy - cy) ** 2), out=sdf)
    sdf = np.minimum(sdf, base - yy + 2.0)
    # ausgefranster Rand / frayed edge
    sdf += (A.fbm(h, w, 16, seed + 3, 3) - 0.5) * 8.0
    # weggeschleuderte Brocken / flung clods
    for _ in range(14):
        cx, cy = w * R.uniform(0.02, 0.98), h * R.uniform(0.2, 0.85)
        r = h * R.uniform(0.012, 0.035)
        np.maximum(sdf, r - np.sqrt(((xx - cx) * 0.8) ** 2 + (yy - cy) ** 2), out=sdf)
    alpha = np.clip(sdf / 1.2 + 0.5, 0, 1)
    # Toene: Fuss dunkel, Kuppen hell (vom geglaetteten Umriss) / tones: dark foot, light crowns (from the smoothed outline)
    hf = A._blur((sdf > 0).astype(np.float32), h * 0.06, 3)
    gy, gx = np.gradient(hf)
    up = (-gy) * h * 0.06
    col = np.where((up > 0.06)[..., None], np.asarray(light, np.float32), np.asarray(mid, np.float32))
    foot = yy > base - h * (0.14 + 0.08 * A.fbm(h, w, 30, seed + 7, 2))
    col = np.where(foot[..., None], np.asarray(dark, np.float32), col)
    # Koerner: kleine dunkle Punkte unregelmaessig im Rand / grains: small dark dots irregular at the edge
    g = (A.fbm(h, w, 1.6, seed + 9, 1) > 0.88) & (sdf > -3) & (sdf < 1)
    col = np.where(g[..., None], np.asarray(dark, np.float32), col)
    alpha = np.maximum(alpha, g * 0.9)
    return np.concatenate([col, alpha[..., None]], 2)


def dust_atlas(name, seeds, dark, mid, light, size=(384, 160)):
    k = len(seeds)
    img = np.concatenate([_bank(sd, dark, mid, light, size) for sd in seeds], 1)
    return W.image(name, img), [(i / k + 0.004, 0.0, (i + 1) / k - 0.004, 1.0) for i in range(k)]
