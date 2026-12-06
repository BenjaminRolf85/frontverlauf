"""
Tonspur des Introfilms mischen: Musik aus den Stuecken des Spiels (public/music) nach music.json auf die Zeitleiste
schneiden (je Stueck Einsatz, Ein- und Ausblendung, Pegel), die ganze Musik an einzelnen Stellen absenken (duck), auf
einen Lautheitspegel bringen und die Geraeusche (soundtrack.mjs, Bus 'sfx') darueberlegen. Ergebnis:
.cache/soundtrack.wav, das final.py als Tonspur nimmt. ffmpeg und numpy.
Mix the intro film's soundtrack: cut music from the game's tracks (public/music) onto the timeline as listed in
music.json (per piece entry, fades, level), dip the whole music at single places (duck), bring it to one loudness level
and lay the sound effects (soundtrack.mjs, bus 'sfx') on top. Result: .cache/soundtrack.wav, which final.py takes as
the audio track. ffmpeg and numpy.

python3 tools/intro-film/music.py [--sfx .cache/sfx.wav] [--out .cache/soundtrack.wav] [--music-only] [--voice de]

Sprecher / narration: --voice LANG legt die Sprecherspur der Sprache (voice/LANG.flac, Zeiten voice/LANG.json, siehe
voice.py) als eigene Spur darueber und schreibt soundtrack-LANG.wav. Musik und Geraeusche werden unter jeder Zeile
abgesenkt (music.json: voice.duckDb, weiche Rampen), die Stimme fuehrt. Die Fassung ohne Sprecher (soundtrack.wav)
bleibt unveraendert und steckt im Video; ihr Gesamtpegel gilt auch fuer die Fassungen mit Sprecher, damit Musik und
Geraeusche in allen Sprachen gleich laut sind.
--voice LANG lays the language's narration stem (voice/LANG.flac, times voice/LANG.json, see voice.py) on top as its
own stem and writes soundtrack-LANG.wav. Music and effects are dipped under every line (music.json: voice.duckDb, soft
ramps), the voice leads. The version without narration (soundtrack.wav) stays unchanged and is part of the video; its
overall gain also applies to the versions with narration, so music and effects are equally loud in all languages.
"""
import argparse
import json
import os
import re
import subprocess

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SR = 48000


def run(args, **kw):
    return subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error'] + args, check=True, **kw)


def decode(path, start=0.0, length=None):
    """Ausschnitt als float32-Stereo bei 48 kHz / an excerpt as float32 stereo at 48 kHz"""
    cmd = ['-ss', '%.4f' % start] + (['-t', '%.4f' % length] if length else []) + ['-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()


def lufs(samples):
    """Integrierte Lautheit (EBU R128) eines Puffers / integrated loudness of a buffer"""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'],
                       input=samples.astype(np.float32).tobytes(), capture_output=True)
    m = re.findall(r'I:\s+(-?[0-9.]+) LUFS', r.stderr.decode('utf-8', 'replace'))
    return float(m[-1]) if m else None


def hsin(n, rising=True):
    """Blende gleicher Leistung / an equal-power fade"""
    t = np.linspace(0.0, 1.0, max(1, n), dtype=np.float32)
    return np.sin(t * np.pi / 2) if rising else np.cos(t * np.pi / 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sfx', default=os.path.join(HERE, '.cache', 'sfx.wav'))
    ap.add_argument('--out', default=os.path.join(HERE, '.cache', 'soundtrack.wav'))
    ap.add_argument('--music-only', action='store_true')
    ap.add_argument('--score', default='', help='which music from music.json scores (default: its "score"); --score game = the earlier cut from the game tracks')
    ap.add_argument('--voice', default='', help='language of the narration stem, e.g. de')
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(HERE, 'music.json')))
    score = cfg['scores'][a.score or cfg['score']]
    D = json.load(open(os.path.join(ROOT, 'src', 'intro', 'film.json')))['duration']
    N = int(round(D * SR))
    music = np.zeros((N, 2), np.float32)
    for c in score['cues']:
        at, end = float(c['at']), min(float(D), float(c['end']))
        # 'file': eigene Datei des Films (relativ zu tools/intro-film); 'track': Stueck des Spiels / the film's own file; a track of the game
        path = os.path.join(HERE, c['file']) if c.get('file') else os.path.join(ROOT, 'public', 'music', c['track'] + '.mp3')
        seg = decode(path, c['from'], end - at)
        # jedes Stueck einzeln auf denselben Pegel, damit kein Sprung am Uebergang entsteht
        # each piece on its own to the same level, so there is no jump at the transition
        level = c['level'] if 'level' in c else lufs(seg)
        seg *= 10 ** (((score['musicLufs'] - level if level is not None else 0.0) + c.get('gain', 0)) / 20)
        fi, fo = int(c.get('fadeIn', 0) * SR), int(c.get('fadeOut', 0) * SR)
        if fi:
            seg[:fi] *= hsin(fi)[:, None]
        if fo:
            seg[-fo:] *= hsin(fo, False)[:, None]
        i0 = int(round(at * SR))
        n = min(len(seg), N - i0)
        music[i0:i0 + n] += seg[:n]
        print('%-26s %6.2f-%6.2f from %6.2f  %s LUFS' % (os.path.basename(c.get('file') or c['track']), at, end, c['from'], level))
    # Absenkungen: Verstaerkung in dB, linear ueber 'ramp' hinein und heraus / dips: gain in dB, linear over 'ramp' in and out
    env = np.zeros(N, np.float32)
    t = np.arange(N, dtype=np.float32) / SR
    for d in score.get('duck', []):
        r = max(1e-3, float(d.get('ramp', 0.05)))
        ro = max(1e-3, float(d.get('rampOut', r)))
        k = np.clip(np.minimum((t - d['at']) / r, (d['end'] - t) / ro), 0.0, 1.0)
        env += k * float(d['gain'])
    music *= (10 ** (env / 20))[:, None]
    mix = music
    if not a.music_only:
        fx = decode(a.sfx)
        n = min(len(fx), N)
        mix = music.copy()
        mix[:n] += fx[:n] * 10 ** (cfg['sfxGainDb'] / 20)
    # Schluss ausblenden wie das Bild / fade the end out like the picture
    ef = int(float(cfg.get('endFade', 2.0)) * SR)
    mix[-ef:] *= np.linspace(1.0, 0.0, ef, dtype=np.float32)[:, None]
    # Gesamtpegel in einem Schritt: feste Verstaerkung auf masterLufs, Spitzen begrenzt (kein Pumpen); gemessen an der
    # Fassung ohne Sprecher / overall level in one step: fixed gain to masterLufs, peaks limited (no pumping); measured
    # on the version without narration
    level = lufs(mix)
    gain = (cfg['masterLufs'] - level) if level is not None else 0.0
    out = a.out
    if a.voice:
        vc = cfg['voice']
        stem = decode(os.path.join(HERE, 'voice', a.voice + '.flac'))[:N]
        cues = json.load(open(os.path.join(HERE, 'voice', a.voice + '.json')))
        # Absenkung unter jeder Zeile: Rampe vor dem ersten Wort hinein, nach dem letzten heraus; kurze Pausen bleiben unten
        # the dip under every line: a ramp in before the first word, out after the last; short pauses stay down
        r, pre, post = float(vc['ramp']), float(vc['pre']), float(vc['post'])
        dip = np.zeros(N, np.float32)
        for c in cues:
            for s0, s1 in c.get('parts', [[c['start'], c['end']]]):
                k = np.clip(np.minimum((t - (s0 - pre - r)) / r, ((s1 + post + r) - t) / r), 0.0, 1.0)
                dip = np.minimum(dip, k * k * (3 - 2 * k) * float(c.get('duck', vc['duckDb'])))
        mix = mix * (10 ** (dip / 20))[:, None]
        spoken = np.concatenate([stem[int(c['start'] * SR):int(c['end'] * SR)] for c in cues])
        vl = lufs(spoken)
        # Stimme auf ihren Pegel relativ zum fertigen Gesamtpegel / the voice at its level relative to the finished master level
        mix[:len(stem)] += stem * 10 ** ((vc['lufs'] - vl - gain) / 20)
        out = a.out.replace('.wav', '-%s.wav' % a.voice)
        print('voice %s: %d lines, %.1f LUFS -> %.1f LUFS, bed %.0f dB under it' % (a.voice, len(cues), vl, vc['lufs'], vc['duckDb']))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    run(['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'volume=%.2fdB,alimiter=limit=0.84:level=false:attack=5:release=80' % gain,
         '-ar', str(SR), '-c:a', 'pcm_s16le', out], input=mix.astype(np.float32).tobytes())
    print('%s  mix %.1f LUFS -> %.1f LUFS' % (out, level, cfg['masterLufs']))


if __name__ == '__main__':
    main()
