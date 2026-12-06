"""
Sprecherspur des Introfilms auf die Zeitleiste legen: nimmt die Aufnahme, die schon grob auf 136 s liegt (eine WAV, Zeilen
nach cues.json), verschiebt einzelne Zeilen (MOVES) und schreibt die Spur je Sprache als FLAC (mono) nach
tools/intro-film/voice/<lang>.flac und die Zeiten nach voice/<lang>.json. music.py mischt sie als eigene, austauschbare
Spur ueber Musik und Geraeusche. Eine weitere Sprache: Aufnahme und Zeiten liefern, hier laufen lassen, in
src/intro/film.ts (FILM_FILES.mix) eintragen.
Put the intro film's narration onto the timeline: takes the recording that already lies roughly on 136 s (one WAV, lines
as in cues.json), shifts single lines (MOVES) and writes the track per language as FLAC (mono) to
tools/intro-film/voice/<lang>.flac and the times to voice/<lang>.json. music.py mixes it as its own, exchangeable stem
over music and effects. Another language: supply the recording and the times, run this, add it in src/intro/film.ts
(FILM_FILES.mix).

  python3 tools/intro-film/voice.py --lang de --wav sprecher-de-136.wav --cues sprecher-de-cues.json [--write-cues OUT.json]
"""
import argparse
import json
import os
import subprocess

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
# Zeile -> neuer Beginn in Filmsekunden, mit Grund / line -> new start in film seconds, with the reason
MOVES = {
    'de': {
        6: (23.6, 'nach dem Schlag des Schlagbaums (23,42 s) und den weissen Bildern / after the barrier hit and the white frames'),
        13: (52.7, 'nach dem Donnerschlag bei 52,0 s / after the thunder crack at 52.0 s'),
        14: (58.8, 'endet mit der Einstellung D04 (61,0 s) / ends with shot D04'),
        16: (66.05, 'endet vor dem Schnitt auf D07 / ends before the cut to D07'),
        17: (68.95, 'endet mit der Einstellung D07 (72,0 s) / ends with shot D07'),
    },
}
# Zeile -> (Schnittstelle in der Quelle, neuer Beginn des zweiten Teils): der Titel wird nach dem Titelschlag (130,0 s)
# gesprochen, der Slogan mit seiner Einblendung und dem Schlussakkord (132,4 s)
# line -> (cut point in the source, new start of the second part): the title is spoken after the title hit (130.0 s),
# the tagline with its overlay and the final chord (132.4 s)
SPLITS = {'de': {27: (130.6, 131.47, 132.22)}}
# Zeile -> eigene Absenkung in dB statt music.json voice.duckDb: die Zeile liegt ueber den Schlaegen der Comicfelder
# line -> its own dip in dB instead of music.json voice.duckDb: the line lies over the hits of the comic panels
DUCK = {'de': {24: -14}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--lang', default='de')
    ap.add_argument('--wav', required=True)
    ap.add_argument('--cues', required=True)
    ap.add_argument('--write-cues', default=None)
    a = ap.parse_args()
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', a.wav, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    src = np.frombuffer(raw, np.float32)
    cues = json.load(open(a.cues))
    out = np.zeros(136 * SR, np.float32)
    parts = []
    for k, c in enumerate(cues):
        s0, s1 = c['start'], c['end']
        if c['line'] in SPLITS.get(a.lang, {}):
            first, cut, second = SPLITS[a.lang][c['line']]
            parts += [(c['line'], s0, cut, first), (c['line'], cut, s1, second)]
        else:
            parts.append((c['line'], s0, s1, MOVES.get(a.lang, {}).get(c['line'], (s0,))[0]))
    res = {}
    for k, (line, s0, s1, at) in enumerate(parts):
        # Rand um die Zeile, hoechstens die halbe Luecke zum Nachbarn / a margin round the line, at most half the gap to the neighbour
        pre = min(0.05, (s0 - parts[k - 1][2]) / 2) if k else min(0.05, s0, at)
        post = min(0.1, (parts[k + 1][1] - s1) / 2) if k + 1 < len(parts) else 0.1
        seg = src[int((s0 - pre) * SR):int((s1 + post) * SR)].copy()
        f = int(0.012 * SR)
        seg[:f] *= np.linspace(0, 1, f, dtype=np.float32)
        seg[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
        i0 = int((at - pre) * SR)
        out[i0:i0 + len(seg)] += seg
        r = res.setdefault(line, {'line': line, 'start': round(at, 3), 'end': round(at + s1 - s0, 3)})
        r['end'] = round(at + s1 - s0, 3)
        if line in SPLITS.get(a.lang, {}):
            r.setdefault('parts', []).append([round(at, 3), round(at + s1 - s0, 3)])
    new = [res[c['line']] for c in cues]
    for n in new:
        if n['line'] in DUCK.get(a.lang, {}):
            n['duck'] = DUCK[a.lang][n['line']]
    for x, y in zip(new, new[1:]):
        assert y['start'] >= x['end'], ('overlap', x, y)
    os.makedirs(os.path.join(HERE, 'voice'), exist_ok=True)
    flac = os.path.join(HERE, 'voice', a.lang + '.flac')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'flac', '-sample_fmt', 's16', flac], input=out.tobytes(), check=True)
    for p in [os.path.join(HERE, 'voice', a.lang + '.json')] + ([a.write_cues] if a.write_cues else []):
        json.dump(new, open(p, 'w'), indent=1)
    for o, n in zip(cues, new):
        if abs(o['start'] - n['start']) > 1e-6 or 'parts' in n:
            print('line %2d  %.2f-%.2f -> %.2f-%.2f %s' % (o['line'], o['start'], o['end'], n['start'], n['end'], n.get('parts', '')))
    print(flac, '%.2f MB' % (os.path.getsize(flac) / 1e6))


if __name__ == '__main__':
    main()
