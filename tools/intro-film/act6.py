"""
Akt VI des Anime-Schnitts (Wettlauf, Front, Titel; F01-F04, 20 s) schneiden: nur ffmpeg, Pillow und numpy.
- F01: 2D-Montage aus den fuenf gerenderten Nahaufnahmen (fv/shots/anime/f01.py): diagonale Comicfelder mit
  Tuscherahmen schlagen im Takt (alle 0,5 s) ein, gezeichnete Speedlines, harter Wechsel der Mimik, dann alle fuenf.
- F02: die gerenderte Einstellung.
- F03: Kartentisch (f03), Ueberblendung in die Wueste (f04, erste 1,4 s).
- F04: die Wueste (f04) mit dem Titel FRONTVERLAUF (Bangers, Tuscherand), der mit einem Aufprallbild einschlaegt.
Ergebnis: act6.mp4 (1080p, 24 fps, ohne Ton), f01.png ... f04.png, f04-impact.png, Bilder je Sekunde fuer den Bogen.

Cut act VI of the anime cut (race, front, title; F01-F04, 20 s): ffmpeg, Pillow and numpy only.
- F01: a 2D montage of the five rendered close-ups (fv/shots/anime/f01.py): diagonal comic panels with ink frames slam
  in on the beat (every 0.5 s), drawn speed lines, a hard change of expression, then all five.
- F02: the rendered shot.
- F03: the map table (f03), a dissolve into the desert (f04, first 1.4 s).
- F04: the desert (f04) with the title FRONTVERLAUF (Bangers, ink edge) slamming in with an impact frame.
Result: act6.mp4 (1080p, 24 fps, no sound), f01.png ... f04.png, f04-impact.png, one frame per second for the sheet.

  python3 tools/intro-film/act6.py --frames tools/intro-film/.cache/world/frames --out DIR [--only f01] [--preview]
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FPS = 24
W, H = 1920, 1080
HERE = os.path.dirname(os.path.abspath(__file__))
PEOPLES = ['korvat', 'dravon', 'velkar', 'alvenia', 'meridon']
# Reihenfolge der Felder von links nach rechts und Reihenfolge des Einschlagens (aussen nach innen, die Korvat zuletzt
# in der Mitte) / order of the panels left to right and the order of slamming in (outside in, the Korvat last, centre)
SLOTS = ['dravon', 'alvenia', 'korvat', 'velkar', 'meridon']
HITS = ['dravon', 'meridon', 'alvenia', 'velkar', 'korvat']
F01_N, F02_N, F03_N, F04_N = 96, 120, 96, 168
F03_TABLE = 77      # Bilder der Tischeinstellung / frames of the table shot
F03_MIX = 62        # ab hier Ueberblendung / the dissolve starts here
F04_LEAD = 34       # Bilder von f04, die zu F03 gehoeren / frames of f04 that belong to F03
TITLE_HIT = 24      # Bild in F04, in dem der Titel einschlaegt (1,0 s: Takt bei 130 s) / frame in F04 where the title lands


def tokens():
    for p in ('.cache/world/tokens.json', '.cache/tokens.json'):
        f = os.path.join(HERE, p)
        if os.path.exists(f):
            t = json.load(open(f))
            out = {}
            for grp in ('color', 'semantic', 'intro'):
                out.update({k: v for k, v in t[grp].items() if isinstance(v, str) and v.startswith('#')})
            return out
    raise SystemExit('tokens.json missing: run export-models.mjs')


TOK = None


def col(name, alpha=255):
    v = TOK[name]
    return (int(v[1:3], 16), int(v[3:5], 16), int(v[5:7], 16), alpha)


def mix(a, b, t):
    ca, cb = col(a), col(b)
    return tuple(int(round(ca[i] + (cb[i] - ca[i]) * t)) for i in range(3)) + (255,)


def ease_out(p):
    p = min(1.0, max(0.0, p))
    return 1 - (1 - p) ** 3


def ease_back(p, s=1.9):
    p = min(1.0, max(0.0, p)) - 1
    return p * p * ((s + 1) * p + s) + 1


# ---------- F01: Comicfelder / comic panels ----------
LEAN = 190          # Schraege der Felder ueber die Bildhoehe (Bildpunkte) / the panels' slant over the frame height (pixels)
GUT = 9             # halbe Fuge / half the gutter
TINT = {'korvat': 'korvatRed', 'dravon': 'dravonGold', 'velkar': 'velkarTeal', 'alvenia': 'alveniaBlue', 'meridon': 'meridonOrange'}
# Bildmitte des Gesichts im Hochformatbild (Anteil x, y) und Massstab je Anfuehrer / the face's centre in the portrait picture and scale per leader
FACE = {'korvat': (0.5, 0.47, 1.0), 'dravon': (0.5, 0.47, 1.0), 'velkar': (0.5, 0.47, 1.0), 'alvenia': (0.5, 0.47, 1.0), 'meridon': (0.5, 0.47, 1.0)}


def panel_poly(k, grow=0.0):
    """Ecken des Felds k (0..4): Parallelogramm, oben nach rechts geneigt / corners of panel k: a parallelogram leaning right at the top"""
    w = (W + LEAN) / 5.0
    x0, x1 = -LEAN + k * w, -LEAN + (k + 1) * w
    g = GUT - grow
    return [(x0 + LEAN + g, -2), (x1 + LEAN - g, -2), (x1 - g, H + 2), (x0 + g, H + 2)]


def speed_lines(size, centre, seed, n, inner, color, width=(0.008, 0.03)):
    """Gezeichnete Speedlines: spitze Keile vom Rand zur Mitte, die Mitte bleibt frei / drawn speed lines: pointed wedges from the edge towards the centre, the centre stays free"""
    im = Image.new('RGBA', size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    R = np.random.default_rng(seed)
    rad = math.hypot(*size)
    for i in range(n):
        a = (i + R.uniform(-0.4, 0.4)) / n * 2 * math.pi
        wd = R.uniform(*width)
        r0 = rad * inner * R.uniform(0.75, 1.5)
        p0 = (centre[0] + math.cos(a) * r0, centre[1] + math.sin(a) * r0)
        p1 = (centre[0] + math.cos(a - wd) * rad, centre[1] + math.sin(a - wd) * rad)
        p2 = (centre[0] + math.cos(a + wd) * rad, centre[1] + math.sin(a + wd) * rad)
        d.polygon([p0, p1, p2], fill=color)
    return im


class Panels:
    def __init__(self, frames):
        self.src = {}
        for who in PEOPLES:
            d = os.path.join(frames, 'anime.f01_' + who)
            a, b = os.path.join(d, 'still_0.png'), os.path.join(d, 'still_0_9.png')
            if not (os.path.exists(a) and os.path.exists(b)):
                self.src = None
                return
            self.src[who] = (Image.open(a).convert('RGB'), Image.open(b).convert('RGB'))
        self.back = self._back()
        self.lines = {}

    def _back(self):
        """Grund vor dem ersten Feld: Tusche mit dunklen diagonalen Strichen / the ground before the first panel: ink with dark diagonal strokes"""
        im = Image.new('RGB', (W, H), col('ink900')[:3])
        d = ImageDraw.Draw(im)
        R = np.random.default_rng(3)
        for i in range(70):
            x = R.uniform(-200, W + 200)
            wd = R.uniform(2, 14)
            y0 = R.uniform(-100, H * 0.6)
            ln = R.uniform(200, 700)
            k = LEAN / H
            d.polygon([(x + k * (H - y0), y0), (x + k * (H - y0) + wd, y0), (x + k * (H - y0 - ln), y0 + ln)], fill=mix('ink900', 'ink700', R.uniform(0.3, 1.0))[:3])
        return im

    def face(self, who, which, zoom, shift=(0, 0)):
        """Gesicht auf Feldgroesse: deckt das Feld, Gesichtsmitte in der Feldmitte / the face at panel size: covers the panel, face centre at the panel centre"""
        src = self.src[who][which]
        fx, fy, fs = FACE[who]
        pw = int((W + LEAN) / 5.0 + LEAN) + 40
        sc = H / src.height * 1.04 * fs * zoom
        im = src.resize((int(src.width * sc), int(src.height * sc)), Image.LANCZOS)
        cx, cy = fx * im.width, fy * im.height
        x0, y0 = int(cx - pw / 2 - shift[0]), int(cy - H * 0.47 - shift[1])
        out = Image.new('RGB', (pw, H), col('ink900')[:3])
        out.paste(im, (-x0, -y0))
        return out

    def frame(self, i):
        t = i / FPS
        im = self.back.copy()
        d = ImageDraw.Draw(im)
        pw = (W + LEAN) / 5.0
        # Schlag aller Felder bei 3,0 s (Takt): kurzer Ruck nach vorn / a punch of all panels at 3.0 s (beat)
        punch = 0.0
        if t >= 3.0:
            punch = 0.05 * math.exp(-(t - 3.0) * 9.0)
        shake_all = (0, 0)
        for k, who in enumerate(SLOTS):
            th = HITS.index(who) * 0.5
            if t < th:
                continue
            a = t - th
            fi = int(round(a * FPS))
            # Einschlag: in 3 Bildern entlang der Schraege herein, mit Ueberschwingen / slam: in within 3 frames along the slant, with overshoot
            p = ease_back(a / 0.125)
            sign = -1 if HITS.index(who) % 2 == 0 else 1
            off = (1 - p) * H * 1.05 * sign
            ox, oy = -off * LEAN / H, off
            # Wackeln nach dem Aufschlag (zwei Bilder gehalten) / shake after the hit (held for two frames)
            if 3 <= fi < 11:
                R = np.random.default_rng(100 * k + fi // 2)
                amp = 14.0 * (1 - (fi - 3) / 8.0)
                ox += R.uniform(-amp, amp)
                oy += R.uniform(-amp, amp)
            which = 0 if fi < 7 else 1
            zoom = 1.0 + 0.06 * math.exp(-max(0.0, a - 7 / FPS) * 7.0) * (fi >= 7) + 0.012 * a + punch
            # Randfelder: das Gesicht in die sichtbare Haelfte ruecken / edge panels: move the face into the visible half
            sx = {0: 64, 4: -54}.get(k, 0)
            face = self.face(who, which, zoom, shift=(sx, 0))
            x_left = -LEAN + k * pw - 20
            layer = Image.new('RGB', (W, H), (0, 0, 0))
            layer.paste(face, (int(x_left), 0))
            # Speedlines im Feld: wechseln alle zwei Bilder (drei Zeichnungen) / speed lines in the panel: change every two frames (three drawings)
            cxp, cyp = x_left + face.width / 2 + sx, H * 0.47
            key = (who, (i // 2) % 3, fi >= 7)
            if key not in self.lines:
                sl = speed_lines((W, H), (cxp, cyp), 17 * k + key[1], 46 if key[2] else 30, 0.2 if key[2] else 0.27, col('white', 235))
                sd = speed_lines((W, H), (cxp, cyp), 31 * k + key[1] + 5, 22, 0.25, col('ink900', 235), width=(0.004, 0.014))
                self.lines[key] = Image.alpha_composite(sl, sd)
            layer.paste(self.lines[key], (0, 0), self.lines[key])
            # Aufprallbild des Felds: ein Bild schwarz-weiss umgekehrt, davor ein Bild weiss (nur dieses Feld)
            # the panel's impact frame: one frame inverted black and white, one white frame before it (this panel only)
            if fi == 2:
                layer = Image.new('RGB', (W, H), col('white')[:3])
            elif fi == 3:
                g = layer.convert('L').point(lambda v: 255 if v < 110 else 0)
                layer = Image.merge('RGB', (g, g, g))
            mask = Image.new('L', (W, H), 0)
            poly = [(x + ox, y + oy) for x, y in panel_poly(k)]
            ImageDraw.Draw(mask).polygon(poly, fill=255)
            im.paste(layer, (0, 0), mask)
            d = ImageDraw.Draw(im)
            # Rahmen: Tusche aussen, schmale helle Linie, Tusche innen / frame: ink outside, a narrow light line, ink inside
            ring = poly + [poly[0]]
            d.line(ring, fill=col('ink900')[:3], width=20, joint='curve')
            d.line(ring, fill=col('paper50')[:3], width=7, joint='curve')
        return im


# ---------- F04: Titel / title ----------
class Title:
    def __init__(self):
        font = None
        for p in ('.cache/bangers.ttf', '.cache/world/bangers.ttf'):
            f = os.path.join(HERE, p)
            if os.path.exists(f):
                font = f
        if font is None:
            raise SystemExit('bangers.ttf missing in tools/intro-film/.cache')
        size = 100
        f = ImageFont.truetype(font, size)
        # Schriftgroesse so, dass der Titel 66 % der Bildbreite fuellt / font size so that the title fills 66 % of the frame width
        bb = f.getbbox('FRONTVERLAUF')
        size = int(size * (W * 0.66) / (bb[2] - bb[0]))
        f = ImageFont.truetype(font, size)
        bb = f.getbbox('FRONTVERLAUF')
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        pad = 90
        cw, ch = tw + 2 * pad, th + 2 * pad
        base = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        d = ImageDraw.Draw(base)
        org = (pad - bb[0], pad - bb[1])
        # Schatten in Stempelrot mit Tuscherand, versetzt / shadow in stamp red with an ink edge, offset
        d.text((org[0] + 13, org[1] + 15), 'FRONTVERLAUF', font=f, fill=col('stamp'), stroke_width=13, stroke_fill=col('ink900'))
        # Buchstaben: Papier mit dickem Tuscherand / letters: paper with a thick ink edge
        d.text(org, 'FRONTVERLAUF', font=f, fill=col('paper50'), stroke_width=13, stroke_fill=col('ink900'))
        # flacher zweiter Ton in der unteren Haelfte der Buchstaben (wie die Tonstufen der Figuren) / a flat second tone in the letters' lower half
        m = Image.new('L', (cw, ch), 0)
        ImageDraw.Draw(m).text(org, 'FRONTVERLAUF', font=f, fill=255)
        tone = Image.new('RGBA', (cw, ch), col('paper200'))
        cut = Image.new('L', (cw, ch), 0)
        ImageDraw.Draw(cut).polygon([(0, ch * 0.62), (cw, ch * 0.5), (cw, ch), (0, ch)], fill=255)
        base.paste(tone, (0, 0), ImageChops.multiply(m, cut))
        self.img = base.rotate(2.6, resample=Image.BICUBIC, expand=True)
        # schwarz-weisse Fassung fuer das Aufprallbild / a black and white version for the impact frame
        # (Buchstaben weiss, Rand und Schatten schwarz: der Titel bleibt im Aufprallbild lesbar)
        # (letters white, edge and shadow black: the title stays readable in the impact frame)
        a = self.img.split()[3]
        g = self.img.convert('L').point(lambda v: 255 if v > 150 else 0)
        self.black = Image.merge('RGBA', (g, g, g, a))
        self.centre = (W // 2, int(H * 0.335))
        self.lines = [speed_lines((W, H), self.centre, 40 + k, 60, 0.42, col('paper50', 255), width=(0.004, 0.016)) for k in range(3)]
        self.lines_bw = speed_lines((W, H), self.centre, 77, 80, 0.36, (0, 0, 0, 255), width=(0.004, 0.02))

    def put(self, im, scale, alpha=1.0, off=(0, 0), black=False):
        src = self.black if black else self.img
        t = src if abs(scale - 1.0) < 1e-3 else src.resize((max(2, int(src.width * scale)), max(2, int(src.height * scale))), Image.BICUBIC)
        if alpha < 1.0:
            a = t.split()[3].point(lambda v: int(v * alpha))
            t = t.copy()
            t.putalpha(a)
        im.paste(t, (int(self.centre[0] - t.width / 2 + off[0]), int(self.centre[1] - t.height / 2 + off[1])), t)

    def frame(self, im, i):
        """Titel auf Bild i von F04 legen (i ab 0) / put the title onto frame i of F04 (i from 0)"""
        k = i - TITLE_HIT
        if k < -4:
            return im, None
        if k < 0:
            # Anflug: von 3,4-facher Groesse in vier Bildern, halb durchsichtig / approach: from 3.4 times the size within four frames
            p = (k + 4) / 4.0
            self.put(im, 3.4 - 2.3 * p, alpha=0.35 + 0.5 * p)
            return im, None
        if k == 0:
            return Image.new('RGB', (W, H), col('white')[:3]), 'white'
        if k == 1:
            # Aufprallbild: Schwarz auf Weiss mit Speedlines / impact frame: black on white with speed lines
            g = im.convert('L').point(lambda v: 255 if v > 150 else 0)
            out = Image.merge('RGB', (g, g, g))
            out.paste(self.lines_bw, (0, 0), self.lines_bw)
            self.put(out, 1.08, black=True)
            return out, 'bw'
        off = (0, 0)
        if k < 12:
            R = np.random.default_rng(900 + k // 2)
            amp = 16.0 * (1 - (k - 2) / 10.0)
            off = (R.uniform(-amp, amp), R.uniform(-amp, amp))
            im = ImageChops.offset(im, int(off[0] * 0.5), int(off[1] * 0.5))
        if k < 8:
            ln = self.lines[(k // 2) % 3]
            if k >= 4:
                ln = ln.copy()
                ln.putalpha(ln.split()[3].point(lambda v: int(v * (1 - (k - 4) / 4.0))))
            im.paste(ln, (0, 0), ln)
        sc = 1.0 + 0.08 * math.exp(-(k - 2) * 0.6) if k < 14 else 1.0
        self.put(im, sc, off=off)
        return im, None


def load(frames, shot, n):
    p = os.path.join(frames, shot, '%04d.png' % n)
    return Image.open(p).convert('RGB') if os.path.exists(p) else None


def placeholder(label):
    im = Image.new('RGB', (W, H), (0, 0, 0))
    ImageDraw.Draw(im).text((W // 2, H // 2), label, fill=(200, 200, 200), font=ImageFont.load_default(size=120), anchor='mm')
    return im


def frames(frame_dir, only=None, every=1, on_impact=None):
    """
    Alle Bilder von Akt VI in Reihenfolge: liefert (Einstellung, Bildnummer ab 0, Bild oder None, wenn Bilder fehlen).
    final.py schneidet damit den ganzen Film. / all frames of act VI in order: yields (shot, frame index from 0, picture
    or None if frames are missing). final.py cuts the whole film with it.
    """
    global TOK
    if TOK is None:
        TOK = tokens()
    panels = Panels(frame_dir)
    title = Title()
    for shot, count in (('f01', F01_N), ('f02', F02_N), ('f03', F03_N), ('f04', F04_N)):
        if only and shot not in only:
            continue
        for i in range(0, count, every):
            im = None
            if shot == 'f01':
                im = panels.frame(i) if panels.src else None
            elif shot == 'f02':
                im = load(frame_dir, 'anime.f02', i + 1)
            elif shot == 'f03':
                ta = load(frame_dir, 'anime.f03', i + 1) if i < F03_TABLE else None
                de = load(frame_dir, 'anime.f04', i - F03_MIX + 1) if i >= F03_MIX else None
                if i < F03_MIX:
                    im = ta
                elif i >= F03_TABLE:
                    im = de
                elif ta is not None and de is not None:
                    p = (i - F03_MIX + 1) / (F03_TABLE - F03_MIX + 1)
                    p = p * p * (3 - 2 * p)
                    im = Image.blend(ta, de, p)
            else:
                im = load(frame_dir, 'anime.f04', F04_LEAD + i + 1)
                if im is not None:
                    im, kind = title.frame(im, i)
                    if kind == 'bw' and on_impact:
                        on_impact(im)
            yield shot, i, im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--only', default='')
    ap.add_argument('--every', type=int, default=1)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='fvact6_')
    only = set(a.only.split(',')) if a.only else None
    n = 0
    sheet_dir = os.path.join(a.out, 'seconds')
    os.makedirs(sheet_dir, exist_ok=True)
    stills = {'f01': 84, 'f02': 84, 'f03': 54, 'f04': 120}
    missing = set()
    for shot, i, im in frames(a.frames, only, a.every, lambda im: im.save(os.path.join(a.out, 'f04-impact.png'))):
        if im is None:
            missing.add(shot)
            im = placeholder(shot.upper())
        im.save(os.path.join(tmp, '%05d.png' % n), compress_level=1)
        if i % FPS == FPS // 2:
            im.resize((384, 216), Image.LANCZOS).save(os.path.join(sheet_dir, 'act6_%s_%02d.jpg' % (shot, 116 + n // FPS)), quality=92)
        if i == stills[shot]:
            im.save(os.path.join(a.out, shot + '.png'))
        n += 1
    out = os.path.join(a.out, 'act6.mp4' if not only else 'act6_%s.mp4' % '_'.join(sorted(only)))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS / a.every), '-i', os.path.join(tmp, '%05d.png'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '15',
                    '-pix_fmt', 'yuv420p', '-r', str(FPS), '-movflags', '+faststart', out], check=True)
    shutil.rmtree(tmp)
    print('act6', n, 'frames ->', out, '; missing:', sorted(missing) or 'none')


if __name__ == '__main__':
    main()
