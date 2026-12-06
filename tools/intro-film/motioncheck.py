"""
Bewegungspruefung einer gerenderten Einstellung (nur Pillow und numpy): nicht nur Standbilder ansehen.
Motion check of a rendered shot (Pillow and numpy only): do not judge stills alone.

  python3 tools/intro-film/motioncheck.py --frames .cache/world/frames/anime.b01 --out DIR [--name b01]

Schreibt <name>-motion.jpg mit / writes <name>-motion.jpg with:
- Kurve der mittleren Bildaenderung je Bildpaar (Ruckeln zeigt sich als Zacken, ein Sprung als einzelne Spitze),
  darunter die Kurve des Flackerns (Bildpunkte, die sich aendern und im naechsten Bild zurueckspringen);
- einem Streifen aus sechs aufeinanderfolgenden Bildern um die groesste Spitze und ihren verstaerkten Differenzen;
- einem Streifen aus der Mitte der Einstellung als 1:1-Ausschnitt (Tuschelinien, Fenster);
- der Flackerkarte ueber die ganze Einstellung (wo springt etwas hin und her).
- a curve of the mean frame change per frame pair (judder shows as a zigzag, a pop as a single spike), below it the
  curve of flicker (pixels that change and jump back in the next frame);
- a strip of six consecutive frames around the largest spike with their amplified differences;
- a strip from the middle of the shot as a 1:1 crop (ink lines, windows);
- the flicker map across the whole shot (where does something jump back and forth).
Dazu Zahlen auf der Konsole: Mittel, groesste Spitze (Verhaeltnis zum Median der Nachbarn), Flackeranteil.
Plus figures on the console: mean, largest spike (ratio to the neighbours' median), share of flicker.
"""
import argparse
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def font(n):
    try:
        return ImageFont.load_default(size=n)
    except TypeError:
        return ImageFont.load_default()


def load(path, size=None):
    im = Image.open(path).convert('RGB')
    if size:
        im = im.resize(size, Image.BILINEAR)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--name', default=None)
    ap.add_argument('--crop', default=None, help='x,y of the 1:1 crop centre (default: picture centre)')
    a = ap.parse_args()
    name = a.name or os.path.basename(a.frames.rstrip('/')).split('.')[-1]
    files = sorted(f for f in os.listdir(a.frames) if f.endswith('.png') and f[:4].isdigit())
    n = len(files)
    small = (480, 270)
    prev = prev2 = None
    change, flick = [], []
    fmap = np.zeros((small[1], small[0]), np.float32)
    for f in files:
        cur = np.asarray(load(os.path.join(a.frames, f), small), np.float32) / 255.0
        if prev is not None:
            change.append(float(np.abs(cur - prev).mean()))
        if prev2 is not None:
            # Flackern: a -> b -> c mit b weit von a und c, aber a nahe c / flicker: a -> b -> c with b far from a and c, but a near c
            ab, bc, ac = np.abs(prev - prev2).max(2), np.abs(cur - prev).max(2), np.abs(cur - prev2).max(2)
            fl = np.clip(np.minimum(ab, bc) - ac - 0.06, 0, 1)
            flick.append(float((fl > 0).mean()))
            fmap += (fl > 0)
        prev2, prev = prev, cur
    ch = np.asarray(change)
    # Spitze: Aenderung gegen den Median der vier Nachbarn / spike: change against the median of the four neighbours
    ratio = np.ones_like(ch)
    for i in range(len(ch)):
        nb = [ch[j] for j in (i - 2, i - 1, i + 1, i + 2) if 0 <= j < len(ch)]
        ratio[i] = ch[i] / max(1e-6, float(np.median(nb)))
    worst = int(np.argmax(ratio))
    print('%s: %d frames, mean change %.4f, largest spike x%.2f at pair %d-%d, flicker share mean %.5f max %.5f at %d' % (
        name, n, ch.mean(), ratio[worst], worst + 1, worst + 2, float(np.mean(flick)) if flick else 0.0, float(np.max(flick)) if flick else 0.0, (int(np.argmax(flick)) + 2) if flick else 0))
    # ----- Blatt / sheet -----
    tw, th = 320, 180
    Wd = 6 * tw
    sheet = Image.new('RGB', (Wd, 150 + 3 * (th + 4) + 20 + th + 24 + 280), (21, 19, 31))
    d = ImageDraw.Draw(sheet)
    d.text((8, 4), '%s: Bildaenderung je Bildpaar (gelb) und Flackeranteil (cyan) / frame change per pair (yellow) and flicker share (cyan); Spitze / spike x%.2f bei / at %d-%d' % (
        name, ratio[worst], worst + 1, worst + 2), fill=(239, 230, 198), font=font(14))
    y0, hgt = 26, 116
    for series, col, mx in ((ch, (255, 210, 80), max(1e-6, float(ch.max()))), (np.asarray(flick) if flick else np.zeros(1), (90, 220, 230), max(1e-6, float(np.max(flick)) if flick else 1.0))):
        pts = [(8 + (Wd - 16) * i / max(1, len(series) - 1), y0 + hgt - hgt * float(v) / mx) for i, v in enumerate(series)]
        if len(pts) > 1:
            d.line(pts, fill=col, width=2)
    d.line([(8 + (Wd - 16) * worst / max(1, len(ch) - 1), y0), (8 + (Wd - 16) * worst / max(1, len(ch) - 1), y0 + hgt)], fill=(200, 60, 60), width=1)

    def strip(first, y, label, crop=None):
        d.text((8, y), label, fill=(239, 230, 198), font=font(13))
        ims = []
        for k in range(6):
            i = min(n - 1, max(0, first + k))
            im = Image.open(os.path.join(a.frames, files[i])).convert('RGB')
            if crop:
                im = im.crop(crop)
            ims.append(im.resize((tw, th), Image.BILINEAR if not crop else Image.NEAREST) if im.size != (tw, th) else im)
            sheet.paste(ims[-1], (k * tw, y + 16))
            d.text((k * tw + 4, y + 18), files[i][:4], fill=(255, 255, 255), font=font(12))
        for k in range(5):
            df = np.abs(np.asarray(ims[k + 1], np.float32) - np.asarray(ims[k], np.float32))
            sheet.paste(Image.fromarray(np.clip(df * 4.0, 0, 255).astype(np.uint8)), (k * tw + tw // 2, y + 16 + th + 4))
    strip(worst - 2, 150, 'sechs Bilder um die groesste Spitze, darunter die Differenzen x4 / six frames around the largest spike, their differences x4 below')
    fw, fh = Image.open(os.path.join(a.frames, files[0])).size
    cx, cy = (fw // 2, fh // 2) if not a.crop else [int(v) for v in a.crop.split(',')]
    mid = n // 2 - 3
    y2 = 150 + 2 * (th + 4) + 20
    d.text((8, y2), '1:1-Ausschnitt aus der Mitte der Einstellung / 1:1 crop from the middle of the shot', fill=(239, 230, 198), font=font(13))
    for k in range(6):
        im = Image.open(os.path.join(a.frames, files[min(n - 1, mid + k)])).convert('RGB').crop((cx - tw // 2, cy - th // 2, cx + tw // 2, cy + th // 2))
        sheet.paste(im, (k * tw, y2 + 16))
    y3 = y2 + 16 + th + 8
    d.text((8, y3), 'Flackerkarte (Anzahl der Bilder, in denen ein Bildpunkt hin- und zurueckspringt) / flicker map (number of frames in which a pixel jumps there and back)', fill=(239, 230, 198), font=font(13))
    fm = np.clip(fmap / max(1.0, n * 0.08), 0, 1)
    heat = np.stack([fm * 255, fm * 180, 40 + fm * 60], 2).astype(np.uint8)
    sheet.paste(Image.fromarray(heat), (0, y3 + 16))
    sheet.paste(load(os.path.join(a.frames, files[n // 2]), small), (small[0] + 8, y3 + 16))
    os.makedirs(a.out, exist_ok=True)
    out = os.path.join(a.out, name + '-motion.jpg')
    sheet.save(out, quality=88)
    print('->', out)


main()
