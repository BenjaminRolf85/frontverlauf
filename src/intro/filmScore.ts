/**
 * Geraeuschspur des Introfilms auf der Zeitleiste des Schnitts (src/intro/film.json, 136 s, sechs Akte). Klaenge aus der
 * Audio-Engine des Spiels, dazu die eigenen Geraeusche des Films (filmFx.ts). Sie wird nur in der Entwicklung offline
 * gerechnet (export.ts, tools/intro-film/soundtrack.mjs) und von tools/intro-film/music.py mit der Musik aus den
 * Stuecken des Spiels in das Video gemischt; im Spiel spielt das Video sie ab. Deterministisch: gleiche Saat, gleiche
 * Liste. Die Zeiten der Schluesselmomente stehen in KEY und werden von den Tests gegen film.json geprueft.
 * Sound effect track of the intro film on the cut's timeline (src/intro/film.json, 136 s, six acts). Sounds from the
 * game's audio engine plus the film's own sounds (filmFx.ts). It is only rendered offline in development (export.ts,
 * tools/intro-film/soundtrack.mjs) and mixed into the video by tools/intro-film/music.py together with the music from
 * the game's tracks; in the game the video plays it. Deterministic: same seed, same list. The times of the key moments
 * are in KEY and the tests check them against film.json.
 */
import { AudioEngine, type ScoreCue } from '../audio/audio';
import type { FactionId } from '../data/balance';
import { FILM, FILM_PANELS, shotStart } from './film';
import { FilmFx } from './filmFx';
import type { ScoreBus } from './score';
import { output, SEED } from './sound';
import { rng } from './timeline';

export interface FilmEvent { at: number; bus: ScoreBus; label: string; play(e: AudioEngine, when: number, fx: FilmFx): void }

const S = shotStart;
/**
 * Schluesselmomente (Sekunden im Film), an denen Bild und Ton zusammenfallen muessen. Bildgenau aus den Einstellungen:
 * Schlagbaum B02 (Bild 11 von 23,0 s), Blitz D02 (erstes Bild), Stille vor dem Einschlag und Einschlag D04 (erstes
 * Bild), Schlaege der fuenf Comicfelder F01 (Aufprallbild zwei Bilder nach dem Erscheinen) und ihr gemeinsamer Schlag,
 * Titelschlag F04 (Bild 24 der Einstellung, act6.TITLE_HIT).
 * Key moments (seconds in the film) where picture and sound must coincide. Frame accurate from the shots: barrier B02
 * (frame 11 from 23.0 s), flash D02 (first frame), the silence before the impact and the impact D04 (first frame), the
 * hits of the five comic panels F01 (impact frame two frames after they appear) and their common hit, the title hit
 * F04 (frame 24 of the shot, act6.TITLE_HIT).
 */
export const KEY = {
  barrier: S('b02') + 10 / 24,
  flash: S('d02'),
  silence: [S('d04') - 0.42, S('d04')] as const,
  impact: S('d04'),
  panels: FILM_PANELS.map((p) => S('f01') + p + 2 / 24),
  punch: S('f01') + 3,
  title: S('f04') + 1,
};

export function buildFilmScore(): FilmEvent[] {
  const ev: FilmEvent[] = [];
  const cue = (at: number, kind: ScoreCue, vol?: number, f?: FactionId) =>
    ev.push({ at, bus: 'sfx', label: kind, play: (e, w) => e.scoreCue(kind, w, f, vol) });
  /** eigenes Geraeusch des Films / one of the film's own sounds */
  const fx = (at: number, label: string, play: (x: FilmFx, w: number) => void) =>
    ev.push({ at, bus: 'sfx', label, play: (_e, w, x) => play(x, w) });

  // ---- Akt I: die alte Welt Meridons, der Grosse Stillstand / act I: Meridon's old world, the Great Standstill ----
  const a1 = S('a01');
  fx(a1 + 1.2, 'page', (x, w) => x.page(w, 1.7));                       // die Seite schlaegt um / the page turns
  fx(a1 + 2.2, 'quill', (x, w) => x.chalk(w, 1.6, 0.9, 4600));     // die Feder schreibt / the quill writes
  const a2 = S('a02');
  cue(a2 + 0.5, 'horn', 0.55); cue(a2 + 1.8, 'engine', 0.3); cue(a2 + 4.3, 'bell', 0.3);
  fx(a2, 'wind', (x, w) => x.wind(w, 6.2, 0.5, 300));
  const a3 = S('a03');
  fx(a3, 'crowd', (x, w) => x.crowd(w, 3.1, 0.55));
  fx(a3 + 0.7, 'glass', (x, w) => x.coin(w, 0.5)); fx(a3 + 1.75, 'glass', (x, w) => x.coin(w, 0.4));
  // A04a: das Licht flackert zweimal (0,72 und 0,98 s) und faellt aus (1,17 s) / the light flickers twice and fails
  const a4 = S('a04a');
  cue(a4 + 0.72, 'beep', 0.4); cue(a4 + 0.98, 'beep', 0.4); cue(a4 + 1.17, 'powerDown');
  // A04: Viertel fuer Viertel schalten ab (0,55 bis 2,75 s), dann summt nur noch NEXUS / district by district switches off, then only NEXUS hums
  const a5 = S('a04');
  for (let k = 0; k < 5; k++) cue(a5 + 0.55 + k * 0.55, 'kick', 0.3 + k * 0.1);
  fx(a5 + 2.9, 'nexusHum', (x, w) => x.hum(w, 1.3, 0.9, 65));
  cue(a5 + 3.3, 'beep', 0.4);

  // ---- Akt II: Zusammenbruch und Verteilungskriege / act II: collapse and the distribution wars ----
  const b1 = S('b01');
  fx(b1, 'crowd', (x, w) => x.crowd(w, 4.2, 0.9));
  fx(b1, 'wind', (x, w) => x.wind(w, 4.3, 0.8, 380));
  fx(KEY.barrier, 'slam', (x, w) => x.slam(w));
  const b3 = S('b03');
  fx(b3, 'wind', (x, w) => x.wind(w, 6.2, 0.9, 340));
  for (const [at, v] of [[0.9, 0.3], [1.5, 0.22], [2.8, 0.3], [3.3, 0.2], [4.6, 0.28]] as const) cue(b3 + at, 'gunshot', v);
  cue(b3 + 2.0, 'mg', 0.25); cue(b3 + 3.9, 'boom', 0.35);
  const b4 = S('b04');
  fx(b4 + 0.5, 'tone', (x, w) => x.ping(w, 3.3, 0.5, 784));           // Stille, ein Ton / silence, one tone
  fx(b4 + 3.1, 'chalkLift', (x, w) => x.chalk(w, 0.22, 0.4));        // die Hand hebt die Kreide auf / the hand lifts the chalk

  // ---- Akt III: Verdan / act III: Verdan ----
  const c1 = S('c01');
  fx(c1 + 0.5, 'flags', (x, w) => x.flag(w, 5.4, 2.2));
  fx(c1, 'wind', (x, w) => x.wind(w, 6.1, 0.5, 520));
  // C02: die Kreidegrenze zieht sich (0,2 bis 3,35 s), fuenf Figuren werden gesetzt / the chalk border draws itself, five pieces are set
  const c2 = S('c02');
  fx(c2 + 0.2, 'chalk', (x, w) => x.chalk(w, 3.15, 1.1));
  for (const at of [1.197, 1.757, 2.317, 2.877, 3.437]) fx(c2 + at, 'piece', (x, w) => x.tap(w, 1.5));
  const c3 = S('c03');
  fx(c3 + 0.1, 'crickets', (x, w) => x.crickets(w, 3.9, 2.6));
  fx(c3, 'wind', (x, w) => x.wind(w, 4.1, 0.45, 460));

  // ---- Akt IV: Sternfall / act IV: Starfall ----
  const d1 = S('d01');
  fx(d1 + 0.1, 'crickets', (x, w) => x.crickets(w, 2.6, 0.5));       // fast Stille / nearly silence
  fx(KEY.flash, 'thunder', (x, w) => x.thunder(w, 0.8));
  for (const at of [0.6, 1.3, 2.1]) cue(KEY.flash + at, 'whistle', 0.7);
  cue(KEY.flash + 0.9, 'heavyEngine', 0.7);
  // D03: das Brausen steigt und reisst ab, Stille bis zum Einschlag / the roar rises and breaks off, silence until the impact
  const d3 = S('d03');
  fx(d3, 'roar', (x, w) => x.roar(w, KEY.silence[0] - d3));
  fx(KEY.impact, 'impact', (x, w) => x.impact(w));
  cue(KEY.impact, 'explosion', 1.1); cue(KEY.impact + 0.02, 'boom');
  const d5 = S('d05');
  fx(d5, 'wind', (x, w) => x.wind(w, 5.2, 0.8, 360));
  cue(d5 + 0.3, 'crackle', 0.5); cue(d5 + 2.8, 'crackle', 0.4);
  const d6 = S('d06');
  for (const at of [0.5, 1.6, 2.6]) cue(d6 + at, 'bell', 0.5);
  fx(d6, 'crowd', (x, w) => x.crowd(w, 3.1, 0.6));
  // D07: das Auge leuchtet auf (0,35 s), der Kopf hebt sich (0,7 bis 1,7 s), der Schirm erwacht (1,55 s)
  // D07: the eye lights up (0.35 s), the head rises (0.7 to 1.7 s), the screen wakes (1.55 s)
  const d7 = S('d07');
  fx(d7, 'hall', (x, w) => x.hum(w, 3.1, 0.25, 55, 'square'));
  cue(d7 + 0.35, 'beep', 0.5);
  fx(d7 + 0.7, 'servo', (x, w) => x.servo(w, 0.9, 1.6, 260));
  fx(d7 + 1.55, 'screen', (x, w) => x.ping(w, 1.4, 0.6, 1318));
  const d8 = S('d08');
  fx(d8, 'zyrrHum', (x, w) => x.hum(w, 4.1, 0.4, 73.4));
  fx(d8, 'zyrrBreath', (x, w) => x.wind(w, 4.1, 0.5, 240));

  // ---- Akt V: die fuenf Voelker (je 8 s: Heimat, Anfuehrer, Nahaufnahme) / act V: the five peoples (8 s each: homeland, leader, close-up) ----
  const e1 = S('e1a');
  cue(e1 + 0.3, 'heavyEngine', 0.45); cue(e1 + 0.6, 'hooves', 0.55); cue(e1 + 2.0, 'hooves', 0.45);
  fx(e1 + 3, 'flags', (x, w) => x.flag(w, 4.2, 0.8)); fx(e1 + 3, 'wind', (x, w) => x.wind(w, 5, 0.6, 420));
  cue(S('e1c'), 'kick', 0.45);
  const e2 = S('e2a');
  fx(e2, 'rain', (x, w) => x.rain(w, 8, 0.5));
  for (let k = 0; k < 5; k++) cue(e2 + 0.5 + k * 0.5, 'snare', 0.22);      // Exerzieren / drill
  cue(e2 + 1.2, 'cry', 0.5, 'dravon');
  fx(S('e2c') + 0.15, 'valve', (x, w) => x.hiss(w, 0.7));
  const e3 = S('e3a');
  fx(e3, 'wind', (x, w) => x.wind(w, 8, 0.9, 640));
  cue(e3 + 1.0, 'charge', 0.45);
  fx(e3 + 3, 'coils', (x, w) => x.hum(w, 4, 0.22, 196, 'sine'));
  fx(S('e3c'), 'goggles', (x, w) => x.hum(w, 0.95, 0.4, 392, 'sine')); cue(S('e3c') + 0.15, 'beep', 0.4);
  const e4 = S('e4a');
  fx(e4 + 0.2, 'choir', (x, w) => { x.hum(w, 6.6, 0.2, 220, 'sine'); x.hum(w, 6.6, 0.14, 329.6, 'sine'); });
  cue(e4 + 1.0, 'bell', 0.35);
  fx(e4 + 3.2, 'flags', (x, w) => x.flag(w, 3.6, 0.45));
  fx(S('e4c') + 0.1, 'blade', (x, w) => x.blade(w));
  const e5 = S('e5a');
  cue(e5 + 0.6, 'horn', 0.65);
  fx(e5, 'sea', (x, w) => { x.wind(w, 7.8, 0.8, 190); x.wind(w, 7.8, 0.5, 520); });
  fx(e5 + 3.2, 'flags', (x, w) => x.flag(w, 3.6, 0.5));
  fx(S('e5c') + 0.3, 'coin', (x, w) => x.coin(w)); fx(S('e5c') + 0.62, 'coin', (x, w) => x.coin(w, 0.7));

  // ---- Akt VI: Rivalen, Wettlauf, Front, Titel / act VI: rivals, race, front, title ----
  KEY.panels.forEach((at, k) => fx(at, 'panelHit', (x, w) => x.hit(w, 0.75, 104 + k * 9)));
  fx(KEY.punch, 'panelHit', (x, w) => x.hit(w, 1.15, 84)); cue(KEY.punch, 'crash', 0.55);
  const f2 = S('f02');
  fx(f2, 'engines', (x, w) => x.engines(w, 5.3, 0.4));
  fx(f2, 'wind', (x, w) => x.wind(w, 5.2, 0.5, 400));
  fx(f2 + 0.4, 'flags', (x, w) => x.flag(w, 4.4, 1.2));
  cue(f2 + 0.2, 'heavyEngine', 0.55); cue(f2 + 2.6, 'heavyEngine', 0.5);
  // F03: der Finger verschmiert die Kreide (0,2 bis 1,15 s), die Front zieht sich (1,25 bis 3,05 s), dann die Wueste
  // F03: the finger smears the chalk (0.2 to 1.15 s), the front draws itself (1.25 to 3.05 s), then the desert
  const f3 = S('f03');
  fx(f3 + 0.2, 'smear', (x, w) => x.smear(w, 0.95, 2.4));
  fx(f3 + 1.25, 'chalk', (x, w) => x.chalk(w, 1.8, 2.8, 3000));
  fx(f3 + 2.4, 'wind', (x, w) => x.wind(w, 3.4, 0.6, 380));
  fx(KEY.title, 'titleHit', (x, w) => x.titleHit(w));
  fx(KEY.title + 0.7, 'engines', (x, w) => x.engines(w, 4.2, 0.22));

  return ev.filter((e) => e.at >= 0 && e.at < FILM.duration).map((e, i) => ({ e, i })).sort((a, z) => a.e.at - z.e.at || a.i - z.i).map((x) => x.e);
}

/**
 * Geraeuschspur des Films offline rechnen; `buses` waehlt die Spuren (ohne Angabe alle; der Film hat nur 'sfx', die
 * Musik kommt aus den Stuecken des Spiels, tools/intro-film/music.json).
 * Render the film's sound effect track offline; `buses` picks the tracks (all if omitted; the film only has 'sfx', the
 * music comes from the game's tracks, tools/intro-film/music.json).
 */
export async function renderFilmSoundtrack(sampleRate = 48000, buses?: readonly ScoreBus[]): Promise<AudioBuffer> {
  const D = FILM.duration;
  const ctx = new OfflineAudioContext(2, Math.ceil(D * sampleRate), sampleRate);
  const out = output(ctx);
  out.fade.gain.setValueAtTime(1, D - 1.2);
  out.fade.gain.linearRampToValueAtTime(0, D);
  const eng = new AudioEngine();
  eng.attach(ctx, out, { rnd: rng(SEED), music: 0.42 });
  const fx = new FilmFx(ctx, out, rng(SEED + 1));
  for (const e of buildFilmScore()) if (!buses || buses.includes(e.bus)) e.play(eng, e.at, fx);
  return ctx.startRendering();
}
