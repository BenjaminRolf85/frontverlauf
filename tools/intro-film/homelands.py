"""
Die Heimat-Einstellungen von Akt V schneiden und pruefen (nur ffmpeg, Pillow, numpy): je Volk ein MP4 aus seinen drei
Einstellungen (8 s, 1080p, 24 fps, ohne Ton), Standbilder, ein Kontaktbogen mit einem Bild je Sekunde, Ausschnitte der
Glieder in voller Aufloesung und die Bewegungspruefung: je Einstellung die mittlere Aenderung zwischen aufeinander
folgenden Bildern (Ausreisser = Ruckeln, Springen, Flackern) und Streifen aus aufeinander folgenden Ausschnitten.
Cut and check the homeland shots of act V (ffmpeg, Pillow and numpy only): one MP4 per people from its three shots (8 s,
1080p, 24 fps, no sound), stills, a contact sheet with one frame per second, crops of the ranks at full resolution and
the motion check: per shot the mean change between consecutive frames (outliers = judder, popping, flicker) and strips
of consecutive crops.

  python3 tools/intro-film/homelands.py --frames tools/intro-film/.cache/anime/frames --out DIR [--only dravon]
"""
import argparse
import os
import shutil
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS = 24
# Volk -> [(Kennung, Ordner, Sekunden, Standbild-Sekunde)] / people -> [(id, folder, seconds, still second)]
LANDS = {
    'korvat': [('e1a', 'anime.e1a', 3.0, 2.0), ('e1b', 'anime.e1b', 4.0, 2.6), ('e1c', 'anime.e1c', 1.0, 0.8)],
    'dravon': [('e2a', 'anime.e2a', 3.0, 2.2), ('e2b', 'anime.e2b', 4.0, 3.0), ('e2c', 'anime.e2c', 1.0, 0.8)],
    'velkar': [('e3a', 'anime.e3a', 3.0, 2.0), ('e3b', 'anime.e3b', 4.0, 3.0), ('e3c', 'anime.e3c', 1.0, 0.8)],
    'alvenia': [('e4a', 'anime.e4a', 3.0, 2.0), ('e4b', 'anime.e4b', 4.0, 3.0), ('e4c', 'anime.e4c', 1.0, 0.75)],
    'meridon': [('e5a', 'anime.e5a', 3.0, 0.5), ('e5b', 'anime.e5b', 4.0, 3.2), ('e5c', 'anime.e5c', 1.0, 0.5)],
}
# Akt V in der Reihenfolge des Drehbuchs / act V in the script's order
ACT5 = ['korvat', 'dravon', 'velkar', 'alvenia', 'meridon']
HERO = {'korvat': 'e1b', 'dravon': 'e2b', 'velkar': 'e3b', 'alvenia': 'e4b', 'meridon': 'e5b'}
# Ausschnitte der Glieder: (Einstellung, Sekunde, linke obere Ecke) / crops of the ranks: (shot, second, top left corner)
CROPS = {
    'alvenia': [('e4a', 2.0, (560, 560)), ('e4b', 3.0, (1240, 700)), ('e4b', 3.0, (0, 620))],
    'meridon': [('e5a', 2.0, (520, 520)), ('e5a', 2.0, (1100, 420)), ('e5b', 3.2, (1240, 560))],
    'korvat': [('e1a', 2.0, (380, 560)), ('e1b', 3.0, (1000, 600)), ('e1b', 3.0, (1240, 640))],
    'dravon': [('e2a', 2.2, (1180, 600)), ('e2b', 3.0, (60, 760)), ('e2b', 3.0, (880, 760))],
    'velkar': [('e3a', 2.0, (40, 560)), ('e3b', 3.0, (300, 760)), ('e3b', 3.0, (1180, 760))],
}
CROP = (640, 300)


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def frame(root, folder, k):
    return os.path.join(root, folder, '%04d.png' % k)


def motion(root, folder, n, out, ident):
    """Mittlere Aenderung je Bildwechsel (0..255) und ein Streifen aus 8 aufeinander folgenden Ausschnitten / mean change per frame step and a strip of 8 consecutive crops"""
    prev, diffs = None, []
    for k in range(1, n + 1):
        a = np.asarray(Image.open(frame(root, folder, k)).convert('L').resize((480, 270), Image.BILINEAR), np.float32)
        if prev is not None:
            diffs.append(float(np.abs(a - prev).mean()))
        prev = a
    d = np.asarray(diffs)
    med = float(np.median(d)) if len(d) else 0.0
    # Ausreisser: mehr als das Dreifache des Medians und des Nachbarn / outliers: more than three times the median and the neighbour
    bad = [i + 2 for i in range(len(d)) if d[i] > 3.0 * med + 0.4 and d[i] > 2.0 * d[max(0, i - 1)]]
    k0 = max(1, n // 2 - 4)
    strip = Image.new('RGB', (8 * 480, 270), (0, 0, 0))
    for i in range(8):
        im = Image.open(frame(root, folder, min(n, k0 + i))).convert('RGB')
        w, h = im.size
        strip.paste(im.crop((w // 2 - 240, h // 2 - 135 + 200, w // 2 + 240, h // 2 + 135 + 200)), (i * 480, 0))
    strip.save(os.path.join(out, 'motion-%s.jpg' % ident), quality=88)
    return med, float(d.max()) if len(d) else 0.0, float(d.min()) if len(d) else 0.0, bad


def act5(a):
    """Akt V: die fuenf Heimaten hintereinander (40 s) und die fuenf Heldenbilder nebeneinander / act V: the five homelands in a row (40 s) and the five hero stills side by side"""
    tmp = tempfile.mkdtemp(prefix='fvact5_')
    n = 0
    for land in ACT5:
        for ident, folder, secs, _t in LANDS[land]:
            for k in range(1, int(round(secs * FPS)) + 1):
                os.symlink(os.path.abspath(frame(a.frames, folder, k)), os.path.join(tmp, '%05d.png' % n))
                n += 1
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(tmp, '%05d.png'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(a.out, 'act5.mp4')], check=True)
    shutil.rmtree(tmp)
    print('act5', n, 'frames')
    tw, th = 768, 432
    im = Image.new('RGB', (5 * tw, th + 26), (21, 19, 31))
    d = ImageDraw.Draw(im)
    for i, land in enumerate(ACT5):
        ident = HERO[land]
        folder, t = [(s[1], s[3]) for s in LANDS[land] if s[0] == ident][0]
        im.paste(Image.open(frame(a.frames, folder, int(round(t * FPS)) + 1)).convert('RGB').resize((tw, th), Image.LANCZOS), (i * tw, 0))
        d.text((i * tw + 8, th + 5), '%s %s' % (land, ident), fill=(239, 230, 198), font=font(16))
    im.save(os.path.join(a.out, 'act5-sheet.jpg'), quality=90)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--only', default='dravon,velkar')
    ap.add_argument('--act5', action='store_true', help='nur act5.mp4 und act5-sheet.jpg aus den MP4 und Standbildern in --out / only act5.mp4 and act5-sheet.jpg')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.act5:
        act5(a)
        return
    sheet, crops = [], []
    for land in a.only.split(','):
        tmp = tempfile.mkdtemp(prefix='fvland_')
        n = 0
        for ident, folder, secs, still_t in LANDS[land]:
            want = int(round(secs * FPS))
            missing = [k for k in range(1, want + 1) if not os.path.exists(frame(a.frames, folder, k))]
            if missing:
                print('%s: %d Bilder fehlen / frames missing (%d..)' % (ident, len(missing), missing[0]))
                continue
            for k in range(1, want + 1):
                os.symlink(os.path.abspath(frame(a.frames, folder, k)), os.path.join(tmp, '%05d.png' % n))
                if (n % FPS) == FPS // 2:
                    sheet.append((Image.open(frame(a.frames, folder, k)).convert('RGB').resize((384, 216), Image.LANCZOS), '%s %s %ds' % (land, ident, n // FPS)))
                n += 1
            shutil.copyfile(frame(a.frames, folder, int(round(still_t * FPS)) + 1), os.path.join(a.out, '%s-%s.png' % (land, ident)))
            med, mx, mn, bad = motion(a.frames, folder, want, a.out, ident)
            print('%s: Aenderung je Bild / change per frame: median %.2f, min %.2f, max %.2f; Ausreisser / outliers: %s' % (ident, med, mn, mx, bad or 'keine / none'))
        if n:
            out = os.path.join(a.out, land + '.mp4')
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(tmp, '%05d.png'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '15',
                            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], check=True)
            print(land, n, 'frames ->', out)
        shutil.rmtree(tmp)
        for ident, t, (x, y) in CROPS.get(land, []):
            folder = [s for s in LANDS[land] if s[0] == ident][0][1]
            f = frame(a.frames, folder, int(round(t * FPS)) + 1)
            if os.path.exists(f):
                crops.append((Image.open(f).convert('RGB').crop((x, y, x + CROP[0], y + CROP[1])), '%s %s %.1fs' % (land, ident, t)))
    if sheet:
        cols, tw, th = 8, 384, 216
        rows = (len(sheet) + cols - 1) // cols
        im = Image.new('RGB', (cols * tw, rows * (th + 22)), (21, 19, 31))
        d = ImageDraw.Draw(im)
        for k, (f, label) in enumerate(sheet):
            x, y = (k % cols) * tw, (k // cols) * (th + 22)
            im.paste(f, (x, y))
            d.text((x + 6, y + th + 3), label, fill=(239, 230, 198), font=font(14))
        im.save(os.path.join(a.out, 'sheet.jpg'), quality=90)
    if crops:
        cols = 3
        rows = (len(crops) + cols - 1) // cols
        im = Image.new('RGB', (cols * CROP[0], rows * (CROP[1] + 24)), (21, 19, 31))
        d = ImageDraw.Draw(im)
        for k, (f, label) in enumerate(crops):
            x, y = (k % cols) * CROP[0], (k // cols) * (CROP[1] + 24)
            im.paste(f, (x, y))
            d.text((x + 6, y + CROP[1] + 4), label + ' (1:1)', fill=(239, 230, 198), font=font(14))
        im.save(os.path.join(a.out, 'army-crops.png'))


main()
