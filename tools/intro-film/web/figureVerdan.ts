/**
 * Nur Filmexport (Anime-Schnitt, Akt III Verdan): die Banner der fuenf Voelker und das Reichsbanner Verdans. Jede
 * Fahne ist eine Stange mit Knauf in der Metallfarbe ihres Volkes und einem Tuch mit gemaltem Feld, Borte und Emblem
 * (Formen aus emblems.ts, wie im Spiel); die Form des Tuchs unterscheidet die Voelker schon als Umriss (Rechteck mit
 * Fransen, Schwalbenschwanz, Wimpelspitzen). Das Reichsbanner haengt ohne Stange an der Leine des Mastes: Feld in
 * verdanRed, ein weisser Ring mit fuenf Sternen (fuenf Voelker, ein Reich). Alle teilen sich einen Atlas ('fig-verdan').
 * Das Spiel ruft nichts davon auf.
 * Film export only (anime cut, act III Verdan): the banners of the five peoples and the realm banner of Verdan. Every
 * flag is a pole with a finial in its people's metal and a cloth with a painted field, border and emblem (shapes from
 * emblems.ts, as in the game); the cloth's shape tells the peoples apart even as a silhouette (rectangle with fringe,
 * swallowtail, pennant points). The realm banner hangs without a pole on the mast's halyard: a field in verdanRed, a
 * white ring with five stars (five peoples, one realm). They all share one atlas ('fig-verdan'). The game calls none of
 * this.
 */
import * as THREE from 'three';
import { mix, shade, type ColorLike } from '../../../src/render/models/kit';
import { look, mat } from '../../../src/render/models/look';
import { primitives } from '../../../src/design/tokens';
import type { FactionId } from '../../../src/data/balance';
import { atlasDef, defineAtlas, hasAtlas, spline, type Cell, type Pen, type Pt } from '../../../src/render/models/inked/atlas';
import { paintEmblem } from '../../../src/render/models/inked/emblem';
import { sheet } from '../../../src/render/models/inked/leaderKit';
import { GOLD, GOLD_DARK, lineScale } from '../../../src/render/models/inked/leaderPaint';
import { UvBuilder, type AtlasLayout } from '../../../src/render/models/inked/uvkit';
import { limb, Rig, Skinner, smooth } from './figureKit';
import { finish } from './figureKorvat';

const C = primitives.color;
export const VERDAN_ATLAS = 'fig-verdan';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

/** Die fuenf Voelker in der Reihenfolge der Fahnentraeger (von links) / the five peoples in the bearers' order (from the left) */
export const PEOPLES = ['dravon', 'velkar', 'korvat', 'alvenia', 'meridon'] as const;
export type People = (typeof PEOPLES)[number];
type Shape = 'fringe' | 'swallow' | 'points' | 'plain' | 'pennant';

interface BannerSpec {
  field: ColorLike; border: ColorLike; emblem: ColorLike; metal: ColorLike; shape: Shape;
  /** zweites Feld (Querbalken unten) / second field (cross band at the bottom) */
  band?: ColorLike;
}
function spec(f: People): BannerSpec {
  const L = look(f as FactionId);
  switch (f) {
    case 'korvat': return { field: L.primary, border: GOLD, emblem: GOLD, metal: GOLD, shape: 'fringe' };
    case 'dravon': return { field: mix(C.dravonBlack, C.ink800, 0.3), border: C.dravonGold, emblem: C.dravonGold, metal: C.dravonGold, shape: 'swallow', band: shade(L.primary, 0.9) };
    case 'velkar': return { field: mix(C.velkarTealDeep, C.velkarTeal, 0.35), border: C.velkarIce, emblem: C.velkarGreen, metal: mix(C.velkarIce, C.smoke400, 0.3), shape: 'plain', band: C.velkarIce };
    case 'alvenia': return { field: C.alveniaWhite, border: C.alveniaGold, emblem: C.alveniaGold, metal: C.alveniaGold, shape: 'points', band: C.alveniaRoyal };
    case 'meridon': return { field: C.meridonTeal, border: C.meridonOrange, emblem: C.paper50, metal: C.brass400, shape: 'pennant' };
  }
}

// ---------- Zeichnung / drawing ----------

/** Faltenschatten quer zur Stange (vom Wind geworfen) / fold shades across the pole (thrown by the wind) */
function folds(p: Pen, xs: number[]): void {
  const W = p.w, H = p.h;
  for (const x of xs) p.shade(spline([[W * x, 0], [W * (x + 0.03), H * 0.5], [W * x, H]], 4).concat(spline([[W * (x + 0.07), H], [W * (x + 0.09), H * 0.5], [W * (x + 0.06), 0]], 4)), 0.84, 0.85);
}

function paintBanner(p: Pen, f: People): void {
  const S = spec(f), W = p.w, H = p.h, lw = lineScale(W / 1.9);
  p.fill([[0, 0], [W, 0], [W, H], [0, H]], S.field);
  p.gradient(0, 0, W, H, [0, 0], [W, 0], 1.04, 0.92);
  const b = H * 0.055;
  if (S.band) p.fill([[0, H * 0.78], [W, H * 0.78], [W, H], [0, H]], S.band);
  if (S.band) p.line([[0, H * 0.78], [W, H * 0.78]], lw(1), { taper: 0 });
  // Borte: ein Band um das Feld; an der Stange ein Saum (Hohlsaum fuer die Stange) / border: a band round the field; a sleeve at the pole
  p.band([[b, b], [W - b, b], [W - b, H - b], [b, H - b], [b, b]], b * 0.55, S.border, lw(1.1));
  p.fill([[0, 0], [b * 0.6, 0], [b * 0.6, H], [0, H]], shade(S.field, 0.7));
  const cx = W * 0.44, cy = H * (S.band ? 0.42 : 0.5), r = H * 0.26;
  // Medaillon hinter dem Emblem / medallion behind the emblem
  p.fill(spline([[cx - r * 1.25, cy], [cx, cy - r * 1.25], [cx + r * 1.25, cy], [cx, cy + r * 1.25]], 10, true), shade(S.field, 0.82));
  p.line(spline([[cx - r * 1.25, cy], [cx, cy - r * 1.25], [cx + r * 1.25, cy], [cx, cy + r * 1.25]], 10, true), lw(1.2), { closed: true });
  paintEmblem(p, f as FactionId, cx, cy, r, S.emblem, lw(2.2));
  if (f === 'korvat') {
    for (let i = 0; i < 16; i++) {
      const a = (i / 16) * Math.PI * 2, r0 = r * 1.3, r1 = r * (i % 2 ? 1.5 : 1.65);
      p.mark([[cx + Math.cos(a) * r0, cy + Math.sin(a) * r0], [cx + Math.cos(a) * r1, cy + Math.sin(a) * r1]], 4, GOLD, 1, { taper: 0.5 });
    }
  }
  if (S.shape === 'fringe') {
    p.fill([[0, H - b * 1.2], [W, H - b * 1.2], [W, H], [0, H]], GOLD_DARK);
    for (let i = 0; i < 40; i++) { const x = (W * (i + 0.5)) / 40; p.line([[x, H - b * 1.2], [x, H - 1]], lw(0.8), { taper: 0.1 }); }
  }
  // Sterne an den Ecken (Alvenia), Wellenlinien (Meridon), Keile (Dravon) / stars at the corners, wave lines, wedges
  if (f === 'alvenia') for (const [x, y] of [[0.14, 0.18], [0.74, 0.18], [0.14, 0.66], [0.74, 0.66]] as Pt[]) star(p, W * x, H * y, H * 0.05, S.border, lw(0.9));
  if (f === 'meridon') for (const y of [0.8, 0.88]) p.band(spline(Array.from({ length: 9 }, (_, i): Pt => [W * (0.06 + i * 0.11), H * (y + (i % 2 ? 0.025 : -0.025))]), 4), H * 0.025, S.border, lw(0.8));
  if (f === 'dravon') for (const s of [-1, 1]) p.fill([[W * 0.7, H * 0.5 + s * H * 0.08], [W * 0.95, H * 0.5 + s * H * 0.3], [W * 0.95, H * 0.5 + s * H * 0.2]], S.border);
  if (f === 'velkar') for (let i = 0; i < 5; i++) p.mark([[W * (0.72 + i * 0.045), H * 0.2], [W * (0.72 + i * 0.045), H * 0.66]], 3, S.border, 0.85, { taper: 0.2 });
  folds(p, [0.18, 0.43, 0.66, 0.86]);
  p.line([[2, 2], [W - 2, 2], [W - 2, H - 2], [2, H - 2]], lw(1.2), { closed: true, wobble: 0.4 });
}

function star(p: Pen, x: number, y: number, r: number, c: ColorLike, w: number): void {
  const pts: Pt[] = [];
  for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * Math.PI) / 5, rr = i % 2 ? r * 0.42 : r; pts.push([x + Math.cos(a) * rr, y + Math.sin(a) * rr]); }
  p.fill(pts, c);
  p.line(pts, w, { closed: true });
}

/** Reichsbanner: verdanRed, weisser Ring mit fuenf Sternen, doppelte weisse Borte / realm banner: verdanRed, white ring with five stars, double white border */
function paintRealm(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.6), red = C.verdanRed, white = C.verdanWhite;
  p.fill([[0, 0], [W, 0], [W, H], [0, H]], red);
  p.gradient(0, 0, W, H, [0, 0], [W, 0], 1.04, 0.9);
  const b = H * 0.05;
  p.band([[b, b], [W - b, b], [W - b, H - b], [b, H - b], [b, b]], b * 0.5, white, lw(1.1));
  p.band([[b * 2.2, b * 2.2], [W - b * 2.2, b * 2.2], [W - b * 2.2, H - b * 2.2], [b * 2.2, H - b * 2.2], [b * 2.2, b * 2.2]], b * 0.18, white, lw(0.8));
  const cx = W * 0.46, cy = H * 0.5, r = H * 0.27;
  const ring = (rr: number): Pt[] => Array.from({ length: 48 }, (_, i): Pt => [cx + Math.cos((i / 48) * Math.PI * 2) * rr, cy + Math.sin((i / 48) * Math.PI * 2) * rr]);
  p.fill(ring(r * 1.12), white);
  p.fill(ring(r * 0.86), red);
  p.line(ring(r * 1.12), lw(1.3), { closed: true });
  p.line(ring(r * 0.86), lw(1.1), { closed: true });
  // fuenf Sterne auf dem Ring, ein grosser in der Mitte / five stars on the ring, a large one in the middle
  for (let i = 0; i < 5; i++) { const a = -Math.PI / 2 + (i / 5) * Math.PI * 2; star(p, cx + Math.cos(a) * r * 0.99, cy + Math.sin(a) * r * 0.99, r * 0.2, red, lw(1)); }
  star(p, cx, cy, r * 0.5, white, lw(1.3));
  p.fill([[0, 0], [b * 0.7, 0], [b * 0.7, H], [0, H]], shade(white, 0.85));
  folds(p, [0.15, 0.37, 0.6, 0.82]);
  p.line([[2, 2], [W - 2, 2], [W - 2, H - 2], [2, H - 2]], lw(1.2), { closed: true, wobble: 0.4 });
}

function cells(): Cell[] {
  const out: Cell[] = PEOPLES.map((f): Cell => ({ name: `banner_${f}`, w: 400, h: 264, paint: (p) => paintBanner(p, f) }));
  out.push({ name: 'realm', w: 560, h: 368, paint: paintRealm });
  return out;
}
function layout(): AtlasLayout {
  if (!hasAtlas(VERDAN_ATLAS)) defineAtlas(VERDAN_ATLAS, cells(), { hero: true });
  return atlasDef(VERDAN_ATLAS).layout;
}

// ---------- Fahnen / flags ----------

/** Breite des Tuchs je Hoehe v (0 oben, 1 unten) als Anteil: die Form des freien Endes / the cloth's width per height v as a share: the shape of the fly */
function flyEdge(shape: Shape, v: number): number {
  switch (shape) {
    case 'swallow': return 1 - 0.3 * (1 - Math.abs(2 * v - 1)) ** 1.4;
    case 'points': return 1 - 0.18 * Math.sin(v * Math.PI * 2) ** 2 * (v > 0.5 ? 1 : 0.6) - 0.1 * (1 - Math.abs(2 * v - 1));
    case 'pennant': return 1 - 0.32 * Math.abs(2 * v - 1) ** 1.3;
    default: return 1;
  }
}

let FRIG: Rig | null = null;
/**
 * Fahne eines Volkes: Stange (Fuss im Ursprung, 4,6 Einheiten), Knauf, Tuch weht nach -x. Marken: top, grip.
 * A people's flag: pole (foot at the origin, 4.6 units), finial, the cloth flies towards -x. Marks: top, grip.
 */
export function buildPeopleBanner(f: People): THREE.BufferGeometry {
  const A = layout(), S = spec(f);
  const rig = (FRIG ??= new Rig().add({ name: 'pole', parent: null, offset: [0, 0, 0], kind: 'free' }).mark('top', 'pole', [0, 4.6, 0]).mark('grip', 'pole', [0, 1.9, 0]));
  const b = new UvBuilder(A.get('blank')), sk = new Skinner(b, rig);
  const top = 4.6, fw = 2.25, fh = 1.5;
  sk.part('pole', () => {
    b.add(limb([V(0, 0, 0), V(0, top, 0)], () => 0.03, { seg: 8, step: 0.4, region: A.get('blank'), out: V(0, 0, 1), color: shade(mat.wood, 0.78) }), null, { crease: 0.6 });
    // Knauf je Volk: Lanzenspitze (Korvat, Dravon), Kugel (Velkar, Meridon), Kreuzblume (Alvenia) / finial per people
    if (f === 'korvat' || f === 'dravon') {
      b.add(limb([V(0, top - 0.02, 0), V(0, top + 0.42, 0)], (d, a) => (d < 0.14 ? 0.07 * Math.sin((d / 0.14) * Math.PI) ** 0.6 + 0.02 : 0.075 * Math.sin(Math.PI * Math.min(1, (d - 0.12) / 0.3)) * (0.45 + 0.55 * Math.abs(Math.cos(a))) + 0.004),
        { seg: 12, step: 0.02, region: A.get('blank'), out: V(1, 0, 0), color: S.metal }), null, { crease: 0.6, gloss: 0.7 });
    } else if (f === 'alvenia') {
      b.add(limb([V(0, top - 0.02, 0), V(0, top + 0.5, 0)], () => 0.028, { seg: 8, step: 0.05, region: A.get('blank'), out: V(1, 0, 0), color: S.metal }), null, { crease: 0.6, gloss: 0.7 });
      b.add(limb([V(-0.17, top + 0.32, 0), V(0.17, top + 0.32, 0)], () => 0.026, { seg: 8, step: 0.05, region: A.get('blank'), out: V(0, 0, 1), color: S.metal }), null, { crease: 0.6, gloss: 0.7 });
    } else {
      b.add(limb([V(0, top - 0.02, 0), V(0, top + 0.24, 0)], (d) => 0.06 * Math.sqrt(Math.max(0.05, 1 - ((d - 0.12) / 0.12) ** 2)), { seg: 12, step: 0.02, region: A.get('blank'), out: V(1, 0, 0), color: S.metal }), null, { crease: 0.6, gloss: 0.7 });
    }
  });
  const region = A.get(`banner_${f}`);
  sk.part((p) => [0, 1, Math.pow(smooth(0.0, fw, -p.x), 0.8)], () => {
    // zwei einseitige Flaechen: das gemalte Feld auf beiden Seiten (hinten gespiegelt, wie bei echtem Tuch im Gegenlicht)
    // two one-sided faces: the painted field on both sides (mirrored at the back, as real cloth against the light)
    for (const side of [1, -1]) {
      b.add(sheet((u, v) => V(-0.03 - fw * u * flyEdge(S.shape, v) * (1 - 0.04 * Math.sin(v * 19) * u * (S.shape === 'fringe' ? 0 : 1)), top - 0.1 - fh * v - 0.1 * u * u, 0.05 * Math.sin(u * 7) * u + side * 0.006),
        { nu: 34, nv: 22, region, flip: side < 0, color: S.field }), null, { crease: 0.6 });
    }
  });
  return finish(b, sk, VERDAN_ATLAS, 'pole', { kind: 'verdan', part: 'banner', people: f, floor: 0, height: top }, { voxel: 0.03, reach: 0.1 });
}

let RRIG: Rig | null = null;
/**
 * Reichsbanner ohne Stange: die Liek (Kante an der Leine) laeuft vom Ursprung nach oben (fh Einheiten), das Tuch weht
 * nach -x. Marken: head (oberes Ende der Liek), foot (unteres Ende).
 * The realm banner without a pole: the hoist (edge on the line) runs up from the origin (fh units), the cloth flies
 * towards -x. Marks: head (upper end of the hoist), foot (lower end).
 */
export function buildRealmBanner(): THREE.BufferGeometry {
  const A = layout();
  const fw = 3.0, fh = 2.0;
  const rig = (RRIG ??= new Rig().add({ name: 'pole', parent: null, offset: [0, 0, 0], kind: 'free' }).mark('head', 'pole', [0, fh, 0]).mark('foot', 'pole', [0, 0, 0]));
  const b = new UvBuilder(A.get('blank')), sk = new Skinner(b, rig);
  sk.part('pole', () => {
    // Liek mit Ringen / hoist with rings
    b.add(limb([V(0, 0, 0), V(0, fh, 0)], () => 0.035, { seg: 8, step: 0.2, region: A.get('blank'), out: V(0, 0, 1), color: C.verdanWhite }), null, { crease: 0.6 });
  });
  sk.part((p) => [0, 1, Math.pow(smooth(0.0, fw, -p.x), 0.8)], () => {
    for (const side of [1, -1]) {
      b.add(sheet((u, v) => V(-0.04 - fw * u, fh - fh * v - 0.06 * u * u, 0.05 * Math.sin(u * 7) * u + side * 0.007), { nu: 40, nv: 26, region: A.get('realm'), flip: side < 0, color: C.verdanRed }), null, { crease: 0.6 });
    }
  });
  return finish(b, sk, VERDAN_ATLAS, 'pole', { kind: 'verdan', part: 'realm', floor: 0, height: fh }, { voxel: 0.03, reach: 0.1 });
}

/** Modelle fuer export-models.ts (ueber figures.ts) / models for export-models.ts (through figures.ts) */
export const VERDAN_FIGURES: Record<string, () => THREE.BufferGeometry> = {};
for (const f of PEOPLES) VERDAN_FIGURES[`fig_verdan_banner_${f}`] = () => buildPeopleBanner(f);
VERDAN_FIGURES.fig_verdan_realm = () => buildRealmBanner();
