/**
 * Introfilm "Die Vorgeschichte": Zeitleiste (src/intro/film.json, gemeinsam mit den Blender-Skripten in tools/intro-film),
 * Untertitel und Einblendungen je Zeitpunkt, Videoquellen und die Wahl zwischen Film, 2D-Intro und Diashow.
 * Reine Daten und Funktionen ohne DOM, damit sie testbar sind.
 * Intro film "The backstory": timeline (src/intro/film.json, shared with the Blender scripts in tools/intro-film),
 * captions and overlays per moment, video sources and the choice between film, 2D intro and slideshow.
 * Pure data and functions without DOM so they are testable.
 */
import data from './film.json';

/** Einstellung des Schnitts; act = Akt (1 bis 6) / a shot of the cut; act = its act (1 to 6) */
export interface FilmShot { id: string; act: number; start: number; end: number }
export interface FilmAct { id: number; start: number; end: number }
export interface FilmCue { key: string; start: number; end: number }
export interface Film {
  fps: number;
  renderFps: number;
  duration: number;
  /** die sechs Akte, lueckenlos von 0 bis duration / the six acts, gapless from 0 to duration */
  acts: readonly FilmAct[];
  shots: readonly FilmShot[];
  captions: readonly FilmCue[];
  /** Einschlagen der fuenf Comicfelder in der Einstellung "f01" (Sekunden ab Einstellungsbeginn) / the five comic panels slamming in during shot "f01" (seconds from shot start) */
  panels: readonly number[];
  /**
   * Sprachabhaengige Einblendungen ueber dem Bild: Erzaehlerkarte (narrator: intro.film.narrator), Lautmalerei, Slogan.
   * Language-dependent overlays on the picture: narrator card (narrator: intro.film.narrator), onomatopoeia, tagline.
   */
  overlays: readonly FilmCue[];
}

export const FILM: Film = data;
export const FILM_PANELS = FILM.panels;

/** Beginn einer Einstellung in Sekunden / start of a shot in seconds */
export function shotStart(id: string): number {
  const s = FILM.shots.find((x) => x.id === id);
  if (!s) throw new Error(`unknown film shot ${id}`);
  return s.start;
}

const cueAt = (list: readonly FilmCue[], t: number) => list.find((c) => t >= c.start && t < c.end) ?? null;
/** Untertitel zur Zeit t (Schluessel unter intro.film.sub) / caption at time t (key under intro.film.sub) */
export const captionAt = (t: number) => cueAt(FILM.captions, t);
/** Einblendung zur Zeit t (narrator: intro.film.narrator, boom: intro.boom, tagline: intro.tagline) / overlay at time t */
export const overlayAt = (t: number) => cueAt(FILM.overlays, t);

/** Sprachschluessel einer Einblendung / language key of an overlay */
export const overlayKey = (key: string) => (key === 'boom' ? 'intro.boom' : key === 'tagline' ? 'intro.tagline' : `intro.film.${key}`);

/**
 * Videodateien unter public/intro: der Film in 1080p (WebM mit VP9 zuerst, MP4 mit H.264 als Ersatz) und eine kleine
 * Fassung in 720p (MP4) fuer Telefone und fuer den Datensparmodus.
 * Video files under public/intro: the film in 1080p (WebM with VP9 first, MP4 with H.264 as fallback) and a small
 * version in 720p (MP4) for phones and for data saver mode.
 */
export const FILM_FILES = {
  webm: 'intro/frontverlauf-intro.webm',
  mp4: 'intro/frontverlauf-intro.mp4',
  small: 'intro/frontverlauf-intro-720.mp4',
  poster: 'intro/frontverlauf-intro-poster.webp',
} as const;

const MP4 = 'video/mp4; codecs="avc1.640028, mp4a.40.2"';
const MP4_SMALL = 'video/mp4; codecs="avc1.64001f, mp4a.40.2"';

/** Laengere Seite des Fensters in CSS-Bildpunkten, bis zu der die kleine Fassung reicht / longer side of the window in CSS pixels up to which the small version is enough */
export const FILM_SMALL_MAX = 960;
export interface FilmScreen { width: number; height: number; saveData?: boolean }
/** Kleine Fassung? Telefone (kurze laengere Seite) und Datensparmodus / the small version? phones (a short longer side) and data saver mode */
export function filmSmall(screen?: FilmScreen): boolean {
  return !!screen && (screen.saveData === true || Math.max(screen.width, screen.height) <= FILM_SMALL_MAX);
}

export interface FilmSource { src: string; type: string }
/** Quellen in der Reihenfolge, in der der Browser sie versucht / the sources in the order the browser tries them */
export function filmSources(base: string, small = false): FilmSource[] {
  if (small) return [{ src: `${base}${FILM_FILES.small}`, type: MP4_SMALL }, { src: `${base}${FILM_FILES.mp4}`, type: MP4 }];
  return [
    { src: `${base}${FILM_FILES.webm}`, type: 'video/webm; codecs="vp9, opus"' },
    { src: `${base}${FILM_FILES.mp4}`, type: MP4 },
  ];
}

/**
 * Ton des Films aus den Einstellungen des Spiels: stumm, wenn Musik und Effekte aus sind; leiser, wenn nur eines an ist
 * (der Ton steckt im Video, Musik und Geraeusche lassen sich dort nicht trennen).
 * The film's sound from the game's settings: muted if music and effects are off; quieter if only one is on (the sound
 * is part of the video, music and effects cannot be separated there).
 */
export function filmAudio(opts: { music: boolean; effects: boolean }): { muted: boolean; volume: number } {
  return { muted: !(opts.music || opts.effects), volume: opts.music && opts.effects ? 1 : 0.8 };
}

export type IntroMode = 'film' | 'canvas' | 'slides';
export interface IntroEnv {
  /** Einstellung Animationen / animations setting */
  animations: boolean;
  /** prefers-reduced-motion des Systems / the system's prefers-reduced-motion */
  reducedMotion: boolean;
  /** HTMLMediaElement.canPlayType ('' | 'maybe' | 'probably'); fehlt ohne Video-Unterstuetzung / missing without video support */
  canPlayType?: (type: string) => string;
  /** Der Film ist in dieser Sitzung schon einmal gescheitert / the film already failed once in this session */
  filmFailed?: boolean;
}

/**
 * Welches Intro? Ohne Animationen oder mit reduzierter Bewegung die Diashow (Standbilder, eigenes Tempo); sonst der Film,
 * wenn der Browser eine der Videoquellen abspielen kann; sonst (oder nach einem Fehler) das 2D-Intro auf dem Canvas.
 * Which intro? Without animations or with reduced motion the slideshow (stills, own pace); otherwise the film if the
 * browser can play one of the video sources; otherwise (or after an error) the 2D intro on the canvas.
 */
export function chooseIntro(env: IntroEnv): IntroMode {
  if (!env.animations || env.reducedMotion) return 'slides';
  if (env.filmFailed || !env.canPlayType) return 'canvas';
  return filmSources('').some((s) => env.canPlayType!(s.type) !== '') ? 'film' : 'canvas';
}
