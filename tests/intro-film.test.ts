// Introfilm (Anime-Schnitt, 136 s, sechs Akte): Zeitleiste lueckenlos und gemeinsam mit den Blender-Skripten, Untertitel
// vollstaendig in beiden Sprachen, lesbar, ohne Ueberlappung und innerhalb des Films, Einblendungen, Wahl zwischen Film,
// 2D-Intro und Diashow, Videoquellen (gross und klein), Ton nach den Einstellungen, deterministische Geraeuschspur mit
// den Schluesselmomenten auf dem Bild.
// Intro film (anime cut, 136 s, six acts): timeline contiguous and shared with the Blender scripts, captions complete
// in both languages, readable, without overlap and inside the film, overlays, the choice between film, 2D intro and
// slideshow, video sources (large and small), sound following the settings, a deterministic sound effect track with
// the key moments on the picture.
import { describe, expect, it } from 'vitest';
import de from '../src/i18n/de.json';
import en from '../src/i18n/en.json';
import { FILM, FILM_FILES, FILM_PANELS, FILM_SMALL_MAX, captionAt, chooseIntro, filmAudio, filmMix, filmSmall, filmSources, overlayAt, overlayKey, shotStart } from '../src/intro/film';
import { KEY, buildFilmScore } from '../src/intro/filmScore';

const lookup = (d: unknown, key: string) => key.split('.').reduce<unknown>((o, k) => (o && typeof o === 'object' ? (o as Record<string, unknown>)[k] : undefined), d);
// ohne @types/node: Dateisystem dynamisch laden / without @types/node: load the file system dynamically
type Fs = { existsSync: (p: string) => boolean; statSync: (p: string) => { size: number }; readFileSync: (p: string, enc: string) => string };
const FS_MODULE = 'node:fs';
const { existsSync, statSync, readFileSync } = (await import(/* @vite-ignore */ FS_MODULE)) as Fs;
const ACT_SHOTS = ['a01 a02 a03 a04a a04', 'b01 b02 b03 b04', 'c01 c02 c03', 'd01 d02 d03 d04 d05 d06 d07 d08',
  'e1a e1b e1c e2a e2b e2c e3a e3b e3c e4a e4b e4c e5a e5b e5c', 'f01 f02 f03 f04'];

describe('Introfilm-Zeitleiste / intro film timeline', () => {
  it('dauert 136 Sekunden bei 24 Bildern, Einstellungen lueckenlos / lasts 136 seconds at 24 frames, shots contiguous', () => {
    expect(FILM.duration).toBe(136);
    expect(FILM.fps).toBe(24);
    expect(FILM.renderFps).toBe(24);
    expect(FILM.shots[0].start).toBe(0);
    for (let i = 1; i < FILM.shots.length; i++) expect(FILM.shots[i].start).toBe(FILM.shots[i - 1].end);
    expect(FILM.shots[FILM.shots.length - 1].end).toBe(FILM.duration);
    // ganze Einzelbilder / whole frames
    for (const s of FILM.shots) expect(Number.isInteger((s.end - s.start) * FILM.fps)).toBe(true);
    expect(new Set(FILM.shots.map((s) => s.id)).size).toBe(FILM.shots.length);
  });

  it('sechs Akte, lueckenlos, jede Einstellung in ihrem Akt / six acts, contiguous, every shot inside its act', () => {
    expect(FILM.acts.map((a) => a.id)).toEqual([1, 2, 3, 4, 5, 6]);
    expect(FILM.acts[0].start).toBe(0);
    for (let i = 1; i < FILM.acts.length; i++) expect(FILM.acts[i].start).toBe(FILM.acts[i - 1].end);
    expect(FILM.acts[5].end).toBe(FILM.duration);
    FILM.acts.forEach((a, i) => {
      const mine = FILM.shots.filter((s) => s.act === a.id);
      expect(mine.map((s) => s.id).join(' ')).toBe(ACT_SHOTS[i]);
      expect(mine[0].start).toBe(a.start);
      expect(mine[mine.length - 1].end).toBe(a.end);
    });
  });

  it('jede Einstellung hat ein Blender-Skript / every shot has a Blender script', () => {
    for (const s of FILM.shots) expect(existsSync(`tools/intro-film/fv/shots/anime/${s.id}.py`), s.id).toBe(true);
    // fuenf Comicfelder in F01, alle vor dem gemeinsamen Schlag bei 3 s / five comic panels in F01, all before the common hit at 3 s
    expect(FILM_PANELS).toHaveLength(5);
    for (const p of FILM_PANELS) expect(p).toBeLessThan(3);
    // der Schnitt (tools/intro-film/act6.py) nennt dieselben Zeiten / the cut (tools/intro-film/act6.py) names the same times
    const act6 = readFileSync('tools/intro-film/act6.py', 'utf8');
    expect(act6).toContain('th = HITS.index(who) * 0.5');
    expect(act6).toMatch(/TITLE_HIT = 24\b/);
  });
});

describe('Untertitel und Einblendungen / captions and overlays', () => {
  it('beide Sprachen vollstaendig, dieselben Schluessel wie die Zeitleiste / both languages complete, the same keys as the timeline', () => {
    const keys = FILM.captions.map((c) => c.key);
    expect(new Set(keys).size).toBe(keys.length);
    for (const lang of [de, en]) {
      const sub = lookup(lang, 'intro.film.sub') as Record<string, string>;
      expect(Object.keys(sub).sort()).toEqual([...keys].sort());
      for (const k of keys) { expect(typeof sub[k]).toBe('string'); expect(sub[k].trim().length).toBeGreaterThan(5); }
    }
    // die Sprachen unterscheiden sich wirklich / the languages really differ
    for (const k of keys) expect(lookup(de, `intro.film.sub.${k}`)).not.toBe(lookup(en, `intro.film.sub.${k}`));
  });

  it('Zeiten: innerhalb 0 bis 136 s, in Reihenfolge, ohne Ueberlappung, in einem Akt / timings: inside 0 to 136 s, in order, no overlap, inside one act', () => {
    FILM.captions.forEach((c, i) => {
      expect(c.start).toBeGreaterThanOrEqual(0);
      expect(c.end).toBeLessThanOrEqual(FILM.duration);
      expect(c.end).toBeGreaterThan(c.start);
      if (i > 0) expect(c.start).toBeGreaterThanOrEqual(FILM.captions[i - 1].end);
      // kein Untertitel haengt ueber einen Aktwechsel / no caption hangs across a change of act
      expect(FILM.acts.some((a) => c.start >= a.start && c.end <= a.end), c.key).toBe(true);
    });
  });

  it('Untertitel liegen auf den Zeilen des Sprechers / the captions sit on the narrator\'s lines', () => {
    type Cue = { line: number; start: number; end: number; parts?: number[][] };
    const cues = JSON.parse(readFileSync('tools/intro-film/voice/de.json', 'utf8')) as Cue[];
    expect(cues).toHaveLength(27);
    cues.forEach((c, i) => {
      expect(c.start).toBeGreaterThanOrEqual(0);
      expect(c.end).toBeLessThanOrEqual(FILM.duration);
      if (i > 0) expect(c.start).toBeGreaterThanOrEqual(cues[i - 1].end);
    });
    // Zeile 1 ist die Erzaehlerkarte, Zeile 27 Titel und Slogan; Zeile 4 traegt zwei Untertitel (Stillstand, NEXUS)
    // line 1 is the narrator card, line 27 title and tagline; line 4 carries two captions (standstill, NEXUS)
    const lineOf = (i: number) => (i < 2 ? i + 2 : i === 2 || i === 3 ? 4 : i + 1);
    FILM.captions.forEach((c, i) => {
      const cue = cues.find((q) => q.line === lineOf(i))!;
      // der Untertitel steht, waehrend die Zeile gesprochen wird: hoechstens 0,2 s vorher da, nie vor dem Ende weg
      // the caption is up while the line is spoken: there at most 0.2 s early, never gone before the end
      if (c.key !== 'nexusLit') { expect(c.start, c.key).toBeLessThanOrEqual(cue.start); expect(cue.start - c.start, c.key).toBeLessThanOrEqual(0.2 + 1e-9); }
      if (c.key !== 'standstill') expect(c.end, c.key).toBeGreaterThanOrEqual(cue.end - 0.05);
      else expect(c.end).toBeGreaterThan(cue.start + 2);
    });
    const narrator = FILM.overlays.find((o) => o.key === 'narrator')!, tagline = FILM.overlays.find((o) => o.key === 'tagline')!;
    expect(narrator.start).toBeLessThanOrEqual(cues[0].start);
    expect(narrator.end).toBeGreaterThanOrEqual(cues[0].end);
    // Titel nach dem Titelschlag gesprochen, Slogan mit seiner Einblendung / the title spoken after the title hit, the tagline with its overlay
    expect(cues[26].parts![0][0]).toBeGreaterThanOrEqual(KEY.title + 0.5);
    expect(Math.abs(cues[26].parts![1][0] - tagline.start)).toBeLessThanOrEqual(0.25);
    // keine Zeile beginnt in der Stille vor dem Einschlag oder auf einem der lauten Schlaege
    // no line starts in the silence before the impact or on one of the loud hits
    for (const c of cues) for (const hit of [KEY.barrier, KEY.flash, KEY.impact, KEY.title]) expect(c.start < hit - 0.05 && c.end > hit + 0.02, `line ${c.line}`).toBe(false);
  });

  it('lesbar: mindestens 1,8 s, hoechstens 17 Zeichen je Sekunde, kurze Zeilen / readable: at least 1.8 s, at most 17 characters per second, short lines', () => {
    for (const c of FILM.captions) {
      expect(c.end - c.start, c.key).toBeGreaterThanOrEqual(1.8 - 1e-9);
      for (const lang of [de, en]) {
        const text = lookup(lang, `intro.film.sub.${c.key}`) as string;
        expect(text.length / (c.end - c.start), c.key).toBeLessThanOrEqual(17);
        expect(text.length, c.key).toBeLessThanOrEqual(84);
      }
    }
  });

  it('Untertitel und Einblendungen zur Zeit t / captions and overlays at time t', () => {
    expect(captionAt(0.2)).toBeNull();
    expect(captionAt(5)?.key).toBe('meridon');
    expect(captionAt(shotStart('e3a') + 1)?.key).toBe('velkar');
    expect(captionAt(shotStart('e3b') + 1)?.key).toBe('velkar');
    expect(captionAt(FILM.duration - 0.5)).toBeNull();
    // Erzaehlerkarte ab der ersten Sekunde, Lautmalerei beim Einschlag, Slogan am Schluss
    // narrator card from the first second, onomatopoeia at the impact, tagline at the end
    expect(overlayAt(0.5)?.key).toBe('narrator');
    expect(overlayAt(shotStart('d04') + 0.5)?.key).toBe('boom');
    expect(overlayAt(shotStart('d04') - 0.1)).toBeNull();
    expect(overlayAt(FILM.duration - 0.5)?.key).toBe('tagline');
    expect(overlayAt(100)).toBeNull();
    // der Slogan erscheint erst nach dem Titelschlag und nie zugleich mit einem Untertitel
    // the tagline only appears after the title hit and never together with a caption
    const tag = FILM.overlays.find((o) => o.key === 'tagline')!;
    expect(tag.start).toBeGreaterThan(KEY.title + 1);
    expect(FILM.captions.every((c) => c.end <= tag.start)).toBe(true);
    FILM.overlays.forEach((o, i) => {
      expect(o.start).toBeGreaterThanOrEqual(0);
      expect(o.end).toBeLessThanOrEqual(FILM.duration);
      if (i > 0) expect(o.start).toBeGreaterThanOrEqual(FILM.overlays[i - 1].end);
      expect(typeof lookup(de, overlayKey(o.key))).toBe('string');
      expect(typeof lookup(en, overlayKey(o.key))).toBe('string');
    });
    expect(overlayKey('narrator')).toBe('intro.film.narrator');
    expect(() => shotStart('nope')).toThrow();
  });

  it('die ganze Vorgeschichte in beiden Sprachen, in der Reihenfolge der Chronik (docs/lore.md) / the whole backstory in both languages, in the order of the chronicle (docs/lore.md)', () => {
    const all = (d: unknown) => FILM.captions.map((c) => lookup(d, `intro.film.sub.${c.key}`) as string).join(' ');
    const inOrder = (text: string, words: string[]) => {
      let at = -1;
      for (const w of words) {
        const i = text.indexOf(w, at + 1);
        expect(i, w).toBeGreaterThan(at);
        at = i;
      }
    };
    // alte Welt, Stillstand, Verteilungskriege, Gruendung Verdans, Sternfall, die Fremden, die fuenf Voelker, Wettlauf
    // old world, standstill, distribution wars, founding of Verdan, Starfall, the strangers, the five peoples, the race
    inOrder(all(de), ['Weltrepublik Meridon', 'Besitz', 'Große Stillstand', 'NEXUS', 'Grenzen', 'Verteilungskriege', 'fünf Völker', 'Verdan', 'Frieden', 'fünfhundert Jahren',
      'Abhängigkeit', 'Sternfall', 'Blitz', 'Wüste', 'Raumschiff', 'Kult', 'NEXUS', 'wartet', 'Zyrr', 'zweite Heimat',
      'Korvat', 'Dravon', 'Velkar', 'Alvenia', 'Meridon', 'Rivalen', 'Wettlauf zum Wrack', 'Front wandert wieder']);
    inOrder(all(en), ['world republic of Meridon', 'Property', 'Great Standstill', 'NEXUS', 'Borders', 'distribution wars', 'five peoples', 'Verdan', 'peace', 'five hundred years',
      'dependence', 'Starfall', 'flash', 'desert', 'alien ship', 'cult', 'NEXUS', 'waits', 'Zyrr', 'second home',
      'Korvat', 'Dravon', 'Velkar', 'Alvenia', 'Meridon', 'rivals', 'race to the wreck', 'front is moving again']);
    // wer erzaehlt / who narrates
    expect(lookup(de, 'intro.film.narrator')).toBe('Aus der Chronik von Verdan');
    expect(lookup(en, 'intro.film.narrator')).toBe('From the Chronicle of Verdan');
  });
});

describe('Spieler: Wahl des Intros, Quellen, Ton / player: choice of the intro, sources, sound', () => {
  const can = (answer: string) => () => answer;
  it('ohne Animationen oder mit reduzierter Bewegung die Diashow / without animations or with reduced motion the slideshow', () => {
    expect(chooseIntro({ animations: false, reducedMotion: false, canPlayType: can('probably') })).toBe('slides');
    expect(chooseIntro({ animations: true, reducedMotion: true, canPlayType: can('probably') })).toBe('slides');
  });
  it('Film, wenn eine Quelle abspielbar ist, sonst 2D-Intro / film if a source is playable, otherwise the 2D intro', () => {
    expect(chooseIntro({ animations: true, reducedMotion: false, canPlayType: can('maybe') })).toBe('film');
    expect(chooseIntro({ animations: true, reducedMotion: false, canPlayType: (t) => (t.startsWith('video/mp4') ? 'probably' : '') })).toBe('film');
    expect(chooseIntro({ animations: true, reducedMotion: false, canPlayType: can('') })).toBe('canvas');
    expect(chooseIntro({ animations: true, reducedMotion: false })).toBe('canvas');
    expect(chooseIntro({ animations: true, reducedMotion: false, canPlayType: can('probably'), filmFailed: true })).toBe('canvas');
  });
  it('gross: 1080p zuerst, 720p als Ersatz; klein: 720p zuerst, 1080p als Ersatz / large: 1080p first, 720p as fallback; small: 720p first, 1080p as fallback', () => {
    const s = filmSources('./');
    expect(s.map((x) => x.src)).toEqual([`./${FILM_FILES.mp4}`, `./${FILM_FILES.small}`]);
    // ein Geraet, das nur die kleine Fassung abspielt, bekommt trotzdem den Film / a device that only plays the small version still gets the film
    expect(chooseIntro({ animations: true, reducedMotion: false, canPlayType: (t) => (t.includes('64001f') ? 'probably' : '') })).toBe('film');
    const k = filmSources('./', true);
    expect(k.map((x) => x.src)).toEqual([`./${FILM_FILES.small}`, `./${FILM_FILES.mp4}`]);
    for (const x of [...s, ...k]) { expect(x.src.startsWith('./intro/')).toBe(true); expect(x.type.startsWith('video/mp4')).toBe(true); }
  });
  it('Sprecher je Sprache: Deutsch hat eine Mischung, Englisch (noch) keine und bekommt nie die deutsche / narration per language: German has a mix, English has none (yet) and never gets the German one', () => {
    expect(filmMix('./', 'de')?.src).toBe('./intro/frontverlauf-intro-mix-de.m4a');
    expect(filmMix('./', 'de')?.type.startsWith('audio/mp4')).toBe(true);
    expect(filmMix('./', 'en')).toBeNull();
    expect(filmMix('./', 'fr')).toBeNull();
    // jede Mischung hat ihre Quelle im Werkzeug (Sprecherspur und Zeiten) / every mix has its source in the tools (stem and times)
    for (const lang of Object.keys(FILM_FILES.mix)) {
      expect(existsSync(`tools/intro-film/voice/${lang}.flac`), lang).toBe(true);
      expect(existsSync(`tools/intro-film/voice/${lang}.json`), lang).toBe(true);
    }
    const src = readFileSync('src/intro/filmPlayer.ts', 'utf8');
    for (const part of ['filmMix(BASE, getLanguage())', 'video.muted = true', 'FILM_MIX_DRIFT']) expect(src, part).toContain(part);
  });
  it('kleine Fassung fuer Telefone (hoch und quer) und im Datensparmodus / the small version for phones (portrait and landscape) and in data saver mode', () => {
    expect(filmSmall({ width: 390, height: 844 })).toBe(true);
    expect(filmSmall({ width: 844, height: 390 })).toBe(true);
    expect(filmSmall({ width: FILM_SMALL_MAX, height: 400 })).toBe(true);
    expect(filmSmall({ width: 1280, height: 720 })).toBe(false);
    expect(filmSmall({ width: 1024, height: 1366 })).toBe(false);
    expect(filmSmall({ width: 1920, height: 1080, saveData: true })).toBe(true);
    expect(filmSmall()).toBe(false);
  });
  it('Ton folgt den Einstellungen Musik und Effekte / the sound follows the music and effects settings', () => {
    expect(filmAudio({ music: false, effects: false })).toEqual({ muted: true, volume: 0.8 });
    expect(filmAudio({ music: true, effects: true })).toEqual({ muted: false, volume: 1 });
    expect(filmAudio({ music: true, effects: false }).muted).toBe(false);
    expect(filmAudio({ music: false, effects: true }).volume).toBeLessThan(1);
  });
  it('der Spieler behaelt Ueberspringen, Nochmal, Ersatz-Intro und die Spielsprache / the player keeps skip, replay, the fallback intro and the game language', () => {
    const src = readFileSync('src/intro/filmPlayer.ts', 'utf8');
    for (const part of ['data-action="skip"', 'data-action="replay"', "t('intro.skip')", "t('intro.replay')", 't(`intro.film.sub.${cap.key}`)', 'filmAudio(opts)', 'filmSmall(', "import('./player')", 'HOLD_MS'])
      expect(src, part).toContain(part);
    for (const key of ['intro.skip', 'intro.replay', 'intro.skipHint', 'intro.loading', 'intro.film.title']) {
      expect(typeof lookup(de, key)).toBe('string');
      expect(typeof lookup(en, key)).toBe('string');
    }
  });
  it('Dateien liegen vor und bleiben unter den Grenzen / the files exist and stay below the limits', () => {
    const size = (f: string) => { const file = `public/${f}`; expect(existsSync(file), file).toBe(true); return statSync(file).size; };
    const mp4 = size(FILM_FILES.mp4), small = size(FILM_FILES.small), poster = size(FILM_FILES.poster);
    // jede Datei unter 50 MB (ab da warnt GitHub), die kleine unter 25 MB, alles zusammen unter 70 MB
    // every file below 50 MB (GitHub warns from there), the small one below 25 MB, everything together below 70 MB
    for (const n of [mp4, small]) { expect(n).toBeGreaterThan(1_000_000); expect(n).toBeLessThan(50_000_000); }
    expect(small).toBeLessThan(25_000_000);
    expect(small).toBeLessThan(mp4);
    expect(poster).toBeLessThan(400_000);
    let mixes = 0;
    for (const f of Object.values(FILM_FILES.mix)) { const n = size(f!); expect(n).toBeGreaterThan(500_000); expect(n).toBeLessThan(4_000_000); mixes += n; }
    expect(mp4 + small + poster + mixes).toBeLessThan(70_000_000);
  });
});

describe('Geraeuschspur des Films / the film\'s sound effect track', () => {
  const a = buildFilmScore();
  it('deterministisch, sortiert, innerhalb der Laufzeit, in jedem Akt / deterministic, sorted, within the runtime, in every act', () => {
    const b = buildFilmScore();
    expect(a.map((e) => `${e.at}:${e.bus}:${e.label}`)).toEqual(b.map((e) => `${e.at}:${e.bus}:${e.label}`));
    expect(a.length).toBeGreaterThan(100);
    for (const e of a) { expect(e.at).toBeGreaterThanOrEqual(0); expect(e.at).toBeLessThan(FILM.duration); expect(e.bus).toBe('sfx'); }
    for (let i = 1; i < a.length; i++) expect(a[i].at).toBeGreaterThanOrEqual(a[i - 1].at);
    for (const act of FILM.acts) expect(a.filter((e) => e.at >= act.start && e.at < act.end).length, `act ${act.id}`).toBeGreaterThanOrEqual(6);
  });
  it('Schluesselmomente liegen auf dem Bild / the key moments sit on the picture', () => {
    const has = (label: string, at: number) => a.some((e) => e.label === label && Math.abs(e.at - at) < 1e-9);
    // Schlagbaum, Blitz, Einschlag, Kreide, Banner, Motoren, Titelschlag / barrier, flash, impact, chalk, banners, engines, title hit
    expect(KEY.barrier).toBeCloseTo(23 + 10 / 24, 9);
    expect(has('slam', KEY.barrier)).toBe(true);
    expect(has('thunder', shotStart('d02'))).toBe(true);
    expect(has('impact', shotStart('d04'))).toBe(true);
    expect(has('explosion', shotStart('d04'))).toBe(true);
    expect(has('chalk', shotStart('c02') + 0.2)).toBe(true);
    expect(has('chalk', shotStart('f03') + 1.25)).toBe(true);
    expect(a.some((e) => e.label === 'flags' && e.at >= shotStart('c01') && e.at < shotStart('c02'))).toBe(true);
    expect(has('engines', shotStart('f02'))).toBe(true);
    expect(KEY.title).toBe(130);
    expect(has('titleHit', 130)).toBe(true);
    // fuenf Schlaege der Comicfelder im Abstand von 0,5 s, dann der gemeinsame / five hits of the comic panels 0.5 s apart, then the common one
    expect(KEY.panels).toHaveLength(5);
    KEY.panels.forEach((p, i) => { expect(p).toBeCloseTo(116 + i * 0.5 + 2 / 24, 9); expect(has('panelHit', p)).toBe(true); });
    expect(has('panelHit', 119)).toBe(true);
  });
  it('Stille vor dem Einschlag: kein Geraeusch beginnt in der Pause / silence before the impact: no sound starts in the pause', () => {
    expect(KEY.silence[1]).toBe(KEY.impact);
    expect(KEY.silence[1] - KEY.silence[0]).toBeGreaterThanOrEqual(0.4);
    expect(a.filter((e) => e.at > KEY.silence[0] - 0.9 && e.at < KEY.impact)).toHaveLength(0);
  });
});
