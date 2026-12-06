/**
 * Nur Filmexport (Anime-Schnitt, Stufe H3): Gesichtsvarianten der Soldaten. Bisher trug jeder Soldat eines Volkes
 * dasselbe Gesicht; jetzt gibt es je Volk drei weitere Zeichnungen in eigenen Atlanten mit gleicher Anordnung
 * ('fig-<volk>-army-f1' .. '-f3', nur die Gesichtszelle ist anders). Blender waehlt je Soldat eine davon (fv/troops.py,
 * fv/korvat.py). Die Varianten aendern Brauen (Dicke, Hoehe, Bogen, Farbe), Augen (Form, Neigung, Iris), Nase, Mund
 * und setzen Merkmale, die auch klein noch lesbar sind: Schnurrbart, Stoppeln, Narbe, Falten, Sommersprossen.
 * Film export only (anime cut, stage H3): face variants of the soldiers. So far every soldier of a people wore the same
 * face; now each people has three more drawings in atlases of their own with the same layout ('fig-<people>-army-f1' ..
 * '-f3', only the face cell differs). Blender picks one per soldier (fv/troops.py, fv/korvat.py). The variants change
 * brows (thickness, height, arch, colour), eyes (shape, tilt, iris), nose, mouth and add features that still read when
 * small: moustache, stubble, scar, lines, freckles.
 */
import { mat } from '../../../src/render/models/look';
import { mix, shade } from '../../../src/render/models/kit';
import { spline, type Pen } from '../../../src/render/models/inked/atlas';
import type { FaceMap } from '../../../src/render/models/inked/leaderKit';
import { drawBrow, drawEye, drawMouth, drawNose, type BrowArt, type EyeArt, type MouthArt, type NoseArt } from '../../../src/render/models/inked/leaderPaint';

export interface FaceVar {
  eye?: Partial<EyeArt>;
  brow?: Partial<BrowArt>;
  nose?: Partial<NoseArt>;
  mouth?: Partial<MouthArt>;
  moustache?: 'full' | 'thin';
  stubble?: boolean;
  scar?: boolean;
  lines?: boolean;
  freckles?: boolean;
}
/** Anzahl der Varianten neben dem Grundgesicht / number of variants beside the base face */
export const FACE_COUNT = 3;
const DARK_HAIR = shade(mat.wood, 0.42), FAIR_HAIR = shade(mix(mat.wood, mat.sand, 0.5), 0.95);
/** Varianten 1..3 (0 = Grundgesicht) / variants 1..3 (0 = base face) */
export const FACE_VARIANTS: FaceVar[] = [
  {},
  // der Veteran: tiefe, dicke Brauen, schmale Augen, Schnurrbart, Falten / the veteran: low thick brows, narrow eyes, moustache, lines
  { brow: { y0: 0.215, y1: 0.245, arch: 0.008, thick: 0.1, colour: DARK_HAIR, wild: 0.45 }, eye: { h: 0.066, upper: 0.32, tilt: -0.01 }, nose: { w: 1.15 }, mouth: { w: 0.15, smile: -0.025 }, moustache: 'full', lines: true },
  // der Junge: hohe, feine, helle Brauen, runde Augen, Sommersprossen, ein Laecheln / the young one: high, fine, fair brows, round eyes, freckles, a smile
  { brow: { y0: 0.26, y1: 0.32, arch: 0.05, thick: 0.052, colour: FAIR_HAIR, wild: 0.1 }, eye: { h: 0.1, w: 0.155, upper: 0.16, iris: shade(mat.water, 0.75) }, nose: { w: 0.88 }, mouth: { w: 0.16, smile: 0.03 }, freckles: true },
  // der Harte: gerade, schraege Brauen, Narbe, Stoppeln, breite Nase, kleiner Mund / the hard one: straight slanted brows, scar, stubble, broad nose, small mouth
  { brow: { y0: 0.21, y1: 0.29, arch: -0.012, thick: 0.085, colour: DARK_HAIR, wild: 0.3 }, eye: { h: 0.075, upper: 0.27, tilt: 0.035 }, nose: { w: 1.28, top: 0.12 }, mouth: { w: 0.13, smile: -0.015, lipL: 0.03 }, stubble: true, scar: true, moustache: 'thin' },
];

/**
 * Augen, Brauen, Nase und Mund mit den Werten der Variante zeichnen, danach die Merkmale. mask = nur der Augenstreifen
 * ist Haut (Sturmhaube der Dravon): dann keine Nase, kein Mund, keine Merkmale unter den Augen.
 * Draw eyes, brows, nose and mouth with the variant's values, then the features. mask = only the eye strip is skin
 * (the Dravon balaclava): then no nose, no mouth, no features below the eyes.
 */
export function paintFeatures(p: Pen, M: FaceMap, lw: (n: number) => number, v: number, base: { eye: EyeArt; brow: BrowArt; nose: NoseArt; mouth: MouthArt }, o: { mask?: boolean; eyes?: boolean } = {}): void {
  const V = FACE_VARIANTS[v] ?? {}, P = M.P;
  const eyes = o.eyes ?? true;
  if (eyes) {
    for (const s of [-1, 1] as const) {
      drawEye(p, M, s, { ...base.eye, ...V.eye } as EyeArt, lw);
      drawBrow(p, M, s, { ...base.brow, ...V.brow, seed: (base.brow.seed ?? 5) + s + v * 7 } as BrowArt, lw);
    }
  }
  if (V.scar) {
    p.line(spline([P(0.22, 0.42), P(0.36, 0.18), P(0.5, -0.08), P(0.58, -0.22)], 4), lw(1.5), { taper: 0.5, wobble: 0.2 });
    p.mark(spline([P(0.25, 0.38), P(0.38, 0.15), P(0.5, -0.06)], 3), lw(0.9), shade(mat.skin, 1.15), 0.8, { taper: 0.6 });
  }
  if (o.mask) return;
  if (V.stubble) {
    // Bartschatten als flache Tonstufe (keine Punkte) / beard shadow as a flat tone band (no dots)
    p.shade(spline([P(-0.78, -0.3), P(-0.5, -0.34), P(0, -0.36), P(0.5, -0.34), P(0.78, -0.3), P(0.62, -0.82), P(0, -1.0), P(-0.62, -0.82)], 8, true), 0.8, 0.9);
  }
  if (V.lines) {
    for (const s of [-1, 1]) p.line(spline([P(s * 0.17, -0.26), P(s * 0.27, -0.42), P(s * 0.3, -0.6)], 3), lw(1.2), { taper: 0.6, wobble: 0.2 });
    p.line(spline([P(-0.25, 0.5), P(0, 0.53), P(0.25, 0.5)], 3), lw(1), { taper: 0.6, wobble: 0.3 });
  }
  if (V.freckles) {
    for (let i = 0; i < 8; i++) {
      const s = i % 2 ? 1 : -1, x = s * (0.24 + ((i * 5) % 7) / 7 * 0.22), y = -0.06 - ((i * 3) % 5) / 5 * 0.12;
      p.spot(P(x, y)[0], P(x, y)[1], M.u(0.016), shade(mat.skin, 0.72), 0.8);
    }
  }
  drawNose(p, M, { ...base.nose, ...V.nose } as NoseArt, lw);
  drawMouth(p, M, { ...base.mouth, ...V.mouth } as MouthArt, lw);
  if (V.moustache) {
    const thin = V.moustache === 'thin', d = thin ? 0.035 : 0.075, w = thin ? 0.22 : 0.33;
    const m = spline([P(-w, -0.5 - d * 0.4), P(-w * 0.55, -0.4), P(0, -0.38), P(w * 0.55, -0.4), P(w, -0.5 - d * 0.4), P(w * 0.6, -0.42 - d), P(0, -0.38 - d), P(-w * 0.6, -0.42 - d)], 6, true);
    const col = V.brow?.colour ?? DARK_HAIR;
    p.fill(m, col);
    p.line(m, lw(1.4), { closed: true, wobble: 0.3 });
  }
}
