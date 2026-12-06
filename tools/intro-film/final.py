"""
Der ganze Anime-Schnitt (sechs Akte, 136 s) aus den gerenderten Einstellungen: nur ffmpeg, Pillow und numpy.
Liest die Zeitleiste aus src/intro/film.json, die Bilder je Einstellung aus einem oder mehreren Bildordnern (der erste,
der die Einstellung hat, gewinnt), Akt VI ueber act6.py (Comicfelder, Ueberblendung, Titel). Schreibt
- master.mp4: 1080p, 24 fps, fast verlustfrei, ohne Ton (Quelle fuer encode),
- sheet.jpg: ein Bild alle zwei Sekunden mit eingebranntem Untertitel (--lang),
- seconds.jpg: ein Bild je Sekunde (Kontrolle),
- report.json: Uebergaenge der Einstellungen und Akte (kein schwarzes Bild, kein doppeltes Bild), Luecken und
  Ueberlappungen der Untertitel, Blitzmessung (hoechstens drei Blitze ueber das ganze Bild in jeder Sekunde).
Mit --encode entstehen aus master.mp4 und der Tonspur (music.py) die Dateien fuer public/intro: 1080p und 720p (Telefone)
als MP4 (H.264, AAC; Tonspur: Musik und Geraeusche ohne Sprecher), je Sprache mit Sprecher die fertige Mischung als
M4A (--voices), dazu das Standbild; in --out liegt zur Abnahme film-<lang>.mp4 (Film mit Sprecher).

The whole anime cut (six acts, 136 s) from the rendered shots: ffmpeg, Pillow and numpy only. Reads the timeline from
src/intro/film.json, the frames per shot from one or more frame folders (the first that has the shot wins), act VI
through act6.py (comic panels, dissolve, title). Writes
- master.mp4: 1080p, 24 fps, near lossless, no sound (the source for encode),
- sheet.jpg: one frame every two seconds with the caption burnt in (--lang),
- seconds.jpg: one frame per second (for checking),
- report.json: the joins of shots and acts (no black frame, no doubled frame), gaps and overlaps of the captions, the
  flash measurement (at most three full-frame flashes in any one second).
With --encode the files for public/intro are made from master.mp4 and the soundtrack (music.py): 1080p and 720p (phones)
as MP4 (H.264, AAC; audio track: music and effects without narration), for every language with a narrator the finished
mix as M4A (--voices), plus the poster; for review --out gets film-<lang>.mp4 (the film with narration).

  python3 tools/intro-film/final.py --frames DIR[,DIR...] --out DIR [--lang de]
  python3 tools/intro-film/final.py --out DIR --encode --audio soundtrack.wav [--public public/intro]

Blitzmessung / flash measurement: je Bild die relative Leuchtdichte auf 96 x 54 Feldern. Ein Wechsel zaehlt, wenn sich
mindestens ein Viertel des Bildes um mindestens 10 % der vollen Leuchtdichte in dieselbe Richtung aendert und das
dunklere Bild dort unter 0,8 liegt (WCAG 2.3.1, allgemeiner Blitz). Ein Blitz ist ein Paar gegenlaeufiger Wechsel;
gezaehlt wird im gleitenden Fenster von einer Sekunde. / per frame the relative luminance on 96 x 54 cells. A
transition counts if at least a quarter of the frame changes by at least 10 % of full luminance in the same direction
and the darker frame is below 0.8 there (WCAG 2.3.1, general flash). A flash is a pair of opposing transitions; counted
in a sliding window of one second.
"""
import argparse
import json
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import act6

FPS = 24
W, H = 1920, 1080
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FILM = json.load(open(os.path.join(ROOT, 'src', 'intro', 'film.json')))


def shot_frames(roots, acts=None):
    """Alle Bilder des Films in Reihenfolge: (Einstellung, Bildnummer ab 0, Bild) / all frames of the film in order: (shot, frame index from 0, picture)"""
    six = None
    for s in FILM['shots']:
        n = int(round((s['end'] - s['start']) * FPS))
        if acts and s['act'] not in acts:
            continue
        if s['act'] == 6:
            if six is None:
                # Akt VI liegt in einem Ordner: der erste, der den Titel (anime.f04) enthaelt / act VI lives in one folder: the first that holds the title (anime.f04)
                six = act6.frames(next((r for r in roots if os.path.isdir(os.path.join(r, 'anime.f04'))), roots[0]))
            for _ in range(n):
                shot, i, im = next(six)
                if shot != s['id'] or im is None:
                    raise SystemExit('act 6: frame %d of %s missing (got %s)' % (i, s['id'], shot))
                yield shot, i, im
            continue
        folder = next((os.path.join(r, 'anime.' + s['id']) for r in roots if os.path.exists(os.path.join(r, 'anime.' + s['id'], '%04d.png' % n))), None)
        if folder is None:
            raise SystemExit('shot %s: %d frames not found in %s' % (s['id'], n, roots))
        for i in range(n):
            im = Image.open(os.path.join(folder, '%04d.png' % (i + 1))).convert('RGB')
            if im.size != (W, H):
                raise SystemExit('shot %s frame %d: size %s' % (s['id'], i + 1, im.size))
            yield s['id'], i, im


def luminance(im):
    """Relative Leuchtdichte (linear) auf 96 x 54 Feldern / relative luminance (linear) on 96 x 54 cells"""
    a = np.asarray(im.resize((96, 54), Image.BOX), np.float32) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return lin @ np.array([0.2126, 0.7152, 0.0722], np.float32)


def flashes(lum):
    """Wechsel je Bild (+1 heller, -1 dunkler, 0 keiner) und die hoechste Zahl von Blitzen in einer Sekunde / transitions per frame and the highest number of flashes within one second"""
    tr = [0]
    for a, b in zip(lum, lum[1:]):
        d = b - a
        dark = np.minimum(a, b) < 0.8
        up, down = float(np.mean((d >= 0.1) & dark)), float(np.mean((d <= -0.1) & dark))
        tr.append(1 if up >= 0.25 and up >= down else (-1 if down >= 0.25 else 0))
    worst, at, per = 0, 0, []
    for i in range(len(tr)):
        # Paare gegenlaeufiger Wechsel im Fenster [i, i + FPS) / pairs of opposing transitions in the window
        n, last = 0, 0
        for v in tr[i:i + FPS]:
            if v and last and v != last:
                n, last = n + 1, 0
            elif v:
                last = v
        per.append(n)
        if n > worst:
            worst, at = n, i
    return tr, worst, at, per


def caption_at(t):
    return next((c['key'] for c in FILM['captions'] if c['start'] <= t < c['end']), None)


def font(size):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size=size)


def tile(im, t, shot, text, size=(480, 270)):
    """Kleines Bild fuer den Bogen: Zeit und Einstellung oben, Untertitel unten / a small picture for the sheet: time and shot on top, the caption below"""
    out = im.resize(size, Image.LANCZOS)
    d = ImageDraw.Draw(out)
    f = font(13)
    d.rectangle([0, 0, 92, 18], fill=(0, 0, 0))
    d.text((4, 2), '%5.1f %s' % (t, shot), fill=(255, 255, 255), font=f)
    if text:
        words, lines, cur = text.split(), [], ''
        for w in words:
            if d.textlength((cur + ' ' + w).strip(), font=f) > size[0] - 40:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + ' ' + w).strip()
        lines.append(cur)
        y = size[1] - 10 - 17 * len(lines)
        wd = max(d.textlength(ln, font=f) for ln in lines)
        d.rectangle([size[0] / 2 - wd / 2 - 8, y - 4, size[0] / 2 + wd / 2 + 8, size[1] - 8], fill=(20, 18, 16), outline=(240, 190, 40))
        for k, ln in enumerate(lines):
            d.text((size[0] / 2, y + 17 * k), ln, fill=(250, 244, 230), font=f, anchor='ma')
    return out


def sheet(tiles, cols, path):
    w, h = tiles[0].size
    rows = (len(tiles) + cols - 1) // cols
    out = Image.new('RGB', (cols * w, rows * h), (12, 12, 12))
    for k, t in enumerate(tiles):
        out.paste(t, ((k % cols) * w, (k // cols) * h))
    out.save(path, quality=88)


def cut(a):
    roots = [os.path.abspath(r) for r in a.frames.split(',')]
    os.makedirs(a.out, exist_ok=True)
    subs = json.load(open(os.path.join(ROOT, 'src', 'i18n', a.lang + '.json')))['intro']['film']['sub']
    master = os.path.join(a.out, 'master.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-framerate', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'fast', '-crf', '12', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                           '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-movflags', '+faststart', master], stdin=subprocess.PIPE)
    lum, shots, two, one = [], [], [], []
    prev_small, joins, black, same = None, [], [], []
    n = 0
    acts = [int(x) for x in a.acts.split(',')] if a.acts else None
    t0 = min(act['start'] for act in FILM['acts'] if not acts or act['id'] in acts)
    for shot, i, im in shot_frames(roots, acts):
        t = t0 + n / FPS
        ff.stdin.write(im.tobytes())
        lu = luminance(im)
        lum.append(lu)
        shots.append(shot)
        small = np.asarray(im.resize((96, 54), Image.BOX), np.float32)
        if small.mean() < 4.0:
            black.append(n)
        if prev_small is not None:
            diff = float(np.abs(small - prev_small).mean())
            if i == 0:
                joins.append({'at': round(t, 3), 'to': shot, 'from': shots[-2], 'diff': round(diff, 2), 'mean_before': round(float(prev_small.mean()), 1), 'mean_after': round(float(small.mean()), 1)})
            if diff < 0.02:
                same.append(n)
        prev_small = small
        if n % FPS == FPS // 2:
            key = caption_at(t)
            one.append(tile(im, t, shot, None, (320, 180)))
            if (n // FPS) % 2 == 0:
                two.append(tile(im, t, shot, subs[key] if key else None))
        if a.stills and ('%s:%d' % (shot, i)) in a.stills.split(','):
            im.save(os.path.join(a.out, '%s_%03d.png' % (shot, i)))
        n += 1
        if n % 240 == 0:
            print('cut %5.1f s %s' % (t, shot), flush=True)
    ff.stdin.close()
    if ff.wait() != 0:
        raise SystemExit('ffmpeg failed')
    sheet(two, 6, os.path.join(a.out, 'sheet.jpg'))
    sheet(one, 12, os.path.join(a.out, 'seconds.jpg'))
    tr, worst, at, per = flashes(lum)
    caps = FILM['captions']
    rep = {
        'frames': n, 'seconds': n / FPS, 'expected_frames': int(FILM['duration'] * FPS),
        'black_frames': black,
        # zwei gleiche Bilder hintereinander (gehaltene Bilder der 2D-Montage und Standbilder zaehlen mit) / two equal frames in a row (held frames of the 2D montage count too)
        'identical_to_previous': {s: sum(1 for k in same if shots[k] == s) for s in sorted(set(shots[k] for k in same))},
        'joins': joins,
        'act_joins': [j for j in joins if any(abs(j['at'] - act['start']) < 1e-6 for act in FILM['acts'])],
        'captions': {
            'count': len(caps), 'lang': a.lang,
            'overlap': [[x['key'], y['key']] for x, y in zip(caps, caps[1:]) if y['start'] < x['end']],
            'outside': [c['key'] for c in caps if c['start'] < 0 or c['end'] > FILM['duration']],
            'across_act': [c['key'] for c in caps if not any(act['start'] <= c['start'] and c['end'] <= act['end'] for act in FILM['acts'])],
        },
        'flash': {
            'rule': 'transition: >= 25 % of the frame changes by >= 0.1 relative luminance, darker state < 0.8; flash = pair of opposing transitions; window 1 s',
            'transitions': [{'at': round(t0 + k / FPS, 3), 'shot': shots[k], 'dir': tr[k]} for k in range(n) if tr[k]],
            'max_flashes_per_second': worst, 'window_start': round(t0 + at / FPS, 3), 'limit': 3, 'ok': worst <= 3,
            'windows_with_flashes': sorted({(round(t0 + k / FPS, 2), per[k]) for k in range(n) if per[k] >= 2}),
        },
    }
    json.dump(rep, open(os.path.join(a.out, 'report.json'), 'w'), indent=1)
    print('frames', n, 'of', rep['expected_frames'], '| black', black, '| flashes max', worst, 'per second at', rep['flash']['window_start'], 's | ->', master)


def run(args):
    print(' '.join(args[:8]), '...', flush=True)
    subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error'] + args, check=True)


def encode(a):
    """master.mp4 + Tonspur -> public/intro (zwei Durchgaenge mit Zielbitrate, damit die Groessen feststehen) / two passes with a target bitrate so the sizes are fixed"""
    master = os.path.join(a.out, 'master.mp4')
    pub = a.public or os.path.join(ROOT, 'public', 'intro')
    os.makedirs(pub, exist_ok=True)
    log = os.path.join(a.out, 'pass')
    gop = ['-g', str(FPS * 4), '-keyint_min', str(FPS)]
    col = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709']
    # 1080p MP4 (H.264 High, AAC)
    x = ['-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-level', '4.0', '-pix_fmt', 'yuv420p', '-b:v', a.vb_mp4, '-maxrate', '6000k', '-bufsize', '12000k'] + gop + col
    run(['-i', master] + x + ['-pass', '1', '-passlogfile', log + 'm', '-an', '-f', 'null', os.devnull])
    run(['-i', master, '-i', a.audio] + x + ['-pass', '2', '-passlogfile', log + 'm', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', os.path.join(pub, 'frontverlauf-intro.mp4')])
    # 720p MP4 fuer Telefone / for phones
    s = ['-vf', 'scale=1280:720:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-level', '3.1', '-pix_fmt', 'yuv420p', '-b:v', a.vb_small, '-maxrate', '3000k', '-bufsize', '6000k'] + gop + col
    run(['-i', master] + s + ['-pass', '1', '-passlogfile', log + 's', '-an', '-f', 'null', os.devnull])
    run(['-i', master, '-i', a.audio] + s + ['-pass', '2', '-passlogfile', log + 's', '-c:a', 'aac', '-b:a', '96k', '-shortest', '-movflags', '+faststart', os.path.join(pub, 'frontverlauf-intro-720.mp4')])
    # Mischung mit Sprecher je Sprache (soundtrack-<lang>.wav neben der Tonspur, music.py --voice) als eigene Tondatei;
    # dazu fuer die Abnahme der Film mit dieser Mischung / the mix with narration per language (soundtrack-<lang>.wav
    # beside the soundtrack, music.py --voice) as its own audio file; plus, for review, the film with that mix
    for lang in [x for x in a.voices.split(',') if x]:
        wav = a.audio.replace('.wav', '-%s.wav' % lang)
        run(['-i', wav, '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', os.path.join(pub, 'frontverlauf-intro-mix-%s.m4a' % lang)])
        run(['-i', os.path.join(pub, 'frontverlauf-intro.mp4'), '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart',
             os.path.join(a.out, 'film-%s.mp4' % lang)])
    # Standbild: der Titel nach dem Einschlag / poster: the title after it has landed
    run(['-ss', str(a.poster_at), '-i', master, '-frames:v', '1', '-vf', 'scale=1280:720:flags=lanczos', '-c:v', 'libwebp', '-quality', '82', os.path.join(pub, 'frontverlauf-intro-poster.webp')])
    for f in sorted(os.listdir(pub)):
        print('%-36s %8.2f MB' % (f, os.path.getsize(os.path.join(pub, f)) / 1e6))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames', default=os.path.join(HERE, '.cache', 'world', 'frames'))
    ap.add_argument('--out', required=True)
    ap.add_argument('--lang', default='de')
    ap.add_argument('--stills', default='', help='shot:frame,... saved as PNG')
    ap.add_argument('--acts', default='', help='only these acts, e.g. 1,2,3 (for checks; they must be consecutive)')
    ap.add_argument('--encode', action='store_true')
    ap.add_argument('--audio', default=os.path.join(HERE, '.cache', 'soundtrack.wav'))
    ap.add_argument('--public', default=None)
    ap.add_argument('--vb-mp4', default='2300k')
    ap.add_argument('--voices', default='de', help='languages with a narration mix, comma separated')
    ap.add_argument('--vb-small', default='1000k')
    ap.add_argument('--poster-at', type=float, default=133.0)
    a = ap.parse_args()
    if a.encode:
        encode(a)
    else:
        cut(a)


if __name__ == '__main__':
    main()
