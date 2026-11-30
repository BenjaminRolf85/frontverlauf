"""
Akt IV des Anime-Schnitts (Sternfall, D01-D08, 27 s) aus den gerenderten Einstellungen schneiden (nur ffmpeg und
Pillow): act4.mp4 (1080p, 24 fps, ohne Ton), sheet.jpg (ein Bild je Sekunde), je Einstellung ein Standbild, fuer D02-D04
dazu das Aufprallbild. Fehlende Einstellungen stehen als schwarzes Bild mit ihrer Kennung.
Cut act IV of the anime cut (Starfall, D01-D08, 27 s) from the rendered shots (ffmpeg and Pillow only): act4.mp4
(1080p, 24 fps, no sound), sheet.jpg (one frame per second), one still per shot, for D02-D04 also the impact frame.
Missing shots stand in as a black frame with their id.

  python3 tools/intro-film/act4.py --frames tools/intro-film/.cache/world/frames --out DIR
"""
import argparse
import os
import shutil
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

FPS = 24
W, H = 1920, 1080
# (Kennung, Sekunden, Ordner, Standbild-Sekunde, Datei, Aufprallbild-Sekunde) / (id, seconds, folder, still second, file, impact frame second)
SHOTS = [
    ('D01', 3.0, 'anime.d01', 2.6, 'd01.png', None),
    ('D02', 3.0, 'anime.d02', 1.6, 'd02.png', 1 / 24),  # Bild 1 weiss, Bild 2 invertiert / frame 1 white, frame 2 inverted
    ('D03', 3.0, 'anime.d03', 1.25, 'd03.png', 34 / 24),  # Bild 35: schwarz auf weiss (eine Platte reisst ab) / frame 35: black on white
    ('D04', 3.0, 'anime.d04', 1.2, 'd04.png', 0.0),
    ('D05', 5.0, 'anime.d05', 4.2, 'd05.png', None),
    ('D06', 3.0, 'anime.d06', 1.85, 'd06.png', None),
    ('D07', 3.0, 'anime.d07', 2.9, 'd07.png', None),
    ('D08', 4.0, 'anime.d08', 3.7, 'd08.png', None),
]


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='fvact4_')
    sheet, n = [], 0
    for ident, secs, folder, still_t, name, imp in SHOTS:
        want = int(round(secs * FPS))
        src = os.path.join(a.frames, folder)
        have = all(os.path.exists(os.path.join(src, '%04d.png' % (i + 1))) for i in range(want))
        ph = os.path.join(tmp, 'ph_%s.png' % ident)
        if not have:
            im = Image.new('RGB', (W, H), (0, 0, 0))
            ImageDraw.Draw(im).text((W // 2, H // 2), ident, fill=(200, 200, 200), font=font(120), anchor='mm')
            im.save(ph)
        for i in range(want):
            f = os.path.join(src, '%04d.png' % (i + 1)) if have else ph
            os.symlink(os.path.abspath(f), os.path.join(tmp, '%05d.png' % n))
            if n % FPS == FPS // 2:
                sheet.append((Image.open(f).convert('RGB').resize((384, 216), Image.LANCZOS), 'act4 %s %ds' % (ident, n // FPS)))
            n += 1
        if have:
            shutil.copyfile(os.path.join(src, '%04d.png' % (int(round(still_t * FPS)) + 1)), os.path.join(a.out, name))
            if imp is not None:
                shutil.copyfile(os.path.join(src, '%04d.png' % (int(round(imp * FPS)) + 1)), os.path.join(a.out, name.replace('.png', '-impact.png')))
    out = os.path.join(a.out, 'act4.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(tmp, '%05d.png'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '15',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], check=True)
    shutil.rmtree(tmp)
    cols, tw, th = 7, 384, 216
    rows = (len(sheet) + cols - 1) // cols
    im = Image.new('RGB', (cols * tw, rows * (th + 22)), (21, 19, 31))
    d = ImageDraw.Draw(im)
    for k, (f, label) in enumerate(sheet):
        x, y = (k % cols) * tw, (k // cols) * (th + 22)
        im.paste(f, (x, y))
        d.text((x + 6, y + th + 3), label, fill=(239, 230, 198), font=font(14))
    im.save(os.path.join(a.out, 'sheet.jpg'), quality=90)
    print('act4', n, 'frames ->', out, '; sheet', len(sheet))


main()
