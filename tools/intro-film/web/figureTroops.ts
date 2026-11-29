/**
 * Nur Filmexport (Anime-Schnitt, Stufe B1): die Soldaten der Dravon, Velkar, Alvenia und Meridon als Filmfiguren und
 * ihre Banner. Derselbe Mensch wie die Soldaten der Korvat (figureArmy.ts), je Volk eigene Farben, Kopfbedeckung,
 * Ausruestung und Waffe, angelehnt an die gezeichnete Infanterie des Spiels:
 * - Dravon: schwarze Sturmhaube, graues Barett, olivgraue Jacke mit goldenen Schulterklappen und Brustschild.
 *   rifle = Gewehr auf dem Ruecken (Marsch), guard = Gewehr bei Fuss, officer = Schirmloses Barett mit Goldschild, Stab.
 * - Velkar: weisser Helm mit Visierband und Antenne, grauer Anzug mit weisser Brustplatte und Leuchtstreifen.
 *   trooper = Karabiner auf dem Ruecken, tech = Funkgeraet mit Spule auf dem Ruecken, Messgeraet in der Hand.
 * - Alvenia: weisser Helm mit Goldband, Kamm und Sonnenkranz, blaue Uniform mit weisser Brustplatte und Stern.
 *   paladin = Umhang und grosses Schwert (kniet), warden = Lichtgewehr bei Fuss.
 * - Meridon: sailor = orangefarbenes Barett, Sonnenbrille, tuerkiser Anzug, Schwimmweste; marine = dunkler Helm,
 *   dunkelblauer Anzug, Weste und Rucksack. Beide mit Gewehr (auf dem Ruecken / bei Fuss).
 * Je Volk ein Atlas ('fig-<volk>-army') fuer Soldaten und Banner. Ein Gegenstand in der Hand haengt an einem eigenen
 * Knochen 'prop' der rechten Hand (Pose 'up' stellt ihn lotrecht).
 * Film export only (anime cut, stage B1): the soldiers of the Dravon, Velkar, Alvenia and Meridon as film figures and
 * their banners. The same human as the Korvat soldiers (figureArmy.ts), per people their own colours, headgear, gear
 * and weapon, following the game's inked infantry (see the list above). One atlas per people ('fig-<people>-army')
 * for soldiers and banner. A hand-held item hangs on a bone of its own, 'prop', on the right hand (pose 'up' stands
 * it plumb).
 */
import * as THREE from 'three';
import type { FactionId } from '../../../src/data/balance';
import { semantic } from '../../../src/design/tokens';
import { col, mix, rng, shade, type ColorLike } from '../../../src/render/models/kit';
import { FAITH } from '../../../src/render/models/alveniaFaith';
import { look, mat } from '../../../src/render/models/look';
import { Sculpt } from '../../../src/render/models/sculpt';
import { arc, rrect, spline, type Cell, type Pen, type Pt } from '../../../src/render/models/inked/atlas';
import { paintEmblem } from '../../../src/render/models/inked/emblem';
import { earGeometry, faceMap, headGeometry, revolve, scalpMap, sheet } from '../../../src/render/models/inked/leaderKit';
import { fold, GOLD, GOLD_DARK, goldDisc, lineScale, shadow, starPts } from '../../../src/render/models/inked/leaderPaint';
import { UvBuilder, type AtlasLayout } from '../../../src/render/models/inked/uvkit';
import { ell, limb, lod, Rig, Skinner, smooth } from './figureKit';
import { arms, belt, boots, floorY, hands, HERO, humanRig, legs, trunk, type Human, type HumanProp, type TrunkRow } from './figureHuman';
import { finish } from './figureKorvat';
import { paintFeatures } from './figureFaces';
import { heroAtlas, plate, pouch, rod } from './figureLead';

export type TroopFaction = 'dravon' | 'velkar' | 'alvenia' | 'meridon';
export const TROOP_KITS: Record<TroopFaction, string[]> = {
  dravon: ['rifle', 'guard', 'officer'], velkar: ['trooper', 'tech'], alvenia: ['paladin', 'warden'], meridon: ['sailor', 'marine'],
};

interface Style {
  f: FactionId;
  coat: THREE.Color; pants: THREE.Color; boot: THREE.Color; hand: THREE.Color; belt: THREE.Color; skin: THREE.Color;
  head: THREE.Color; trim: THREE.Color; gun: THREE.Color; gunTrim: THREE.Color; flag: THREE.Color; flagMark: THREE.Color;
}
const SKIN = shade(mix(mat.skin, mat.orange, 0.12), 0.98);
const LD = look('dravon'), LV = look('velkar'), LM = look('meridon');
const BLACK = mix(LD.helmet, mat.darkMid, 0.5);
const TEAL = col(semantic.velkarTechGlow);
const NAVY = mix(LM.primary, mat.window, 0.62);
const STYLES: Record<string, Style> = {
  dravon: { f: 'dravon', coat: LD.jacket, pants: LD.pants, boot: mat.dark, hand: BLACK, belt: BLACK, skin: SKIN, head: mat.concrete, trim: GOLD, gun: mat.gunmetal, gunTrim: shade(mat.sand, 0.9), flag: BLACK, flagMark: GOLD },
  velkar: { f: 'velkar', coat: mix(LV.primary, mat.concrete, 0.25), pants: shade(LV.primary, 0.82), boot: mat.dark, hand: mat.darkMid, belt: mat.darkMid, skin: SKIN, head: mat.white, trim: TEAL, gun: mat.gunmetal, gunTrim: TEAL, flag: mix(mat.white, LV.primary, 0.3), flagMark: LV.secondary },
  alvenia: { f: 'alvenia', coat: FAITH.cloth, pants: FAITH.clothDeep, boot: mat.dark, hand: FAITH.plate, belt: FAITH.gold, skin: SKIN, head: FAITH.plate, trim: FAITH.gold, gun: mat.gunmetal, gunTrim: FAITH.gold, flag: FAITH.cloth, flagMark: FAITH.gold },
  meridon: { f: 'meridon', coat: LM.primary, pants: shade(LM.primary, 0.82), boot: mat.dark, hand: SKIN, belt: LM.secondary, skin: SKIN, head: LM.secondary, trim: LM.secondary, gun: mat.gunmetal, gunTrim: shade(mat.sand, 0.9), flag: LM.primary, flagMark: mat.paper },
  marine: { f: 'meridon', coat: NAVY, pants: shade(NAVY, 0.85), boot: mat.dark, hand: mat.darkMid, belt: mat.darkMid, skin: SKIN, head: shade(NAVY, 1.15), trim: LM.secondary, gun: mat.gunmetal, gunTrim: shade(mat.sand, 0.9), flag: LM.primary, flagMark: mat.paper },
};
// Stufe H1: Offiziere der Dravon in Schwarz mit Gold (im Glied vom Mannschaftsgrau zu unterscheiden), dunkles Schaftholz
// stage H1: Dravon officers in black with gold (told apart from the ranks' grey in a formation), dark stock wood
STYLES.dravonOfficer = { ...STYLES.dravon, coat: mix(BLACK, LD.jacket, 0.22), pants: mix(BLACK, LD.pants, 0.3), head: BLACK };
const WOOD = shade(mix(mat.wood, mat.dark, 0.2), 0.8);
for (const k of ['dravon', 'dravonOfficer', 'meridon', 'marine']) STYLES[k].gunTrim = WOOD;
/** Stahlhelm der Dravon-Schuetzen / steel helmet of the Dravon riflemen */
const D_HELMET = mix(LD.helmet, mat.concrete, 0.22);
const styleOf = (f: TroopFaction, kit: string): Style => (kit === 'marine' ? STYLES.marine : f === 'dravon' && kit === 'officer' ? STYLES.dravonOfficer : STYLES[f]);

// ---------- Zeichnung / drawing ----------

const HEAD_C: [number, number, number] = [0, 0.665, 0.03], HEAD_R: [number, number, number] = [0.162, 0.186, 0.165];
const S_TOP = 0.365, S_HEM = -0.6;

/** Gesicht: einfacher junger Kopf; mask = Sturmhaube mit Augenstreifen, shades = Sonnenbrille, visor = Schatten des Visiers / face: a simple young head; mask = balaclava with an eye strip, shades = sunglasses, visor = shade of the visor */
function paintFace(p: Pen, kind: 'plain' | 'mask' | 'shades' | 'visor', v = 0): void {
  const M = faceMap(p.w, p.h), P = M.P, lw = lineScale(M.u(1) / HEAD_R[0]);
  p.shade(spline([P(-0.95, 0.36), P(-0.5, 0.43), P(0, 0.45), P(0.5, 0.43), P(0.95, 0.36)], 6).concat([P(0.95, 0.95), P(-0.95, 0.95)]), 0.72, 0.95);
  if (kind === 'mask') {
    // Haut nur im Augenstreifen / skin only in the eye strip
    const open = spline([P(-0.78, 0.13), P(-0.64, 0.34), P(0, 0.4), P(0.64, 0.34), P(0.78, 0.13), P(0.7, -0.08), P(0, -0.12), P(-0.7, -0.08)], 8, true);
    p.fill(open, SKIN);
    p.line(open, lw(2), { closed: true, wobble: 0.4 });
    p.shade(spline([P(-0.78, 0.2), P(0, 0.42), P(0.78, 0.2)], 5).concat([P(0.78, 0.3), P(0, 0.34), P(-0.78, 0.3)]), 0.7, 0.9);
  } else {
    shadow(p, M, [[0.52, 0.0], [0.6, -0.3], [0.46, -0.66], [0.3, -0.9], [0.62, -0.84], [0.88, -0.4], [0.88, 0.1]], 0.82, 0.9, false);
    p.gradient(0, P(0, -0.84)[1], p.w, p.h - P(0, -0.84)[1], P(0, -0.84), P(0, -1), 1, 0.68);
  }
  if (kind === 'shades') {
    for (const s of [-1, 1]) {
      const g = spline([P(s * 0.12, 0.2), P(s * 0.4, 0.23), P(s * 0.66, 0.18), P(s * 0.62, 0.02), P(s * 0.36, -0.03), P(s * 0.13, 0.03)], 5, true);
      p.fill(g, mat.dark);
      p.line(g, lw(1.6), { closed: true, wobble: 0.2 });
      p.fill([P(s * 0.2, 0.17), P(s * 0.36, 0.19), P(s * 0.34, 0.13), P(s * 0.2, 0.12)], mat.white, 0.35);
    }
    p.line([P(-0.13, 0.15), P(0.13, 0.15)], lw(1.6), { taper: 0 });
  }
  // Augen, Brauen, Nase, Mund; v > 0: Gesichtsvariante (Stufe H3, figureFaces.ts) / eyes, brows, nose, mouth; v > 0: face variant (stage H3)
  paintFeatures(p, M, lw, v, {
    eye: { x: 0.36, y: 0.1, w: 0.15, h: 0.085, tilt: 0.02, upper: 0.22, lower: 0.1, iris: shade(mat.wood, 0.8), irisR: 0.072, look: [0, 0.03], crease: 0.04, lid: 4 },
    brow: { x0: 0.1, y0: 0.235, x1: 0.66, y1: 0.285, arch: 0.025, thick: 0.075, colour: shade(mat.wood, 0.5), strands: 3, wild: 0.2 },
    nose: { y: -0.2, w: 1.0, top: 0.15, shade: 0.84 },
    mouth: { y: -0.57, w: 0.17, smile: -0.01, lipU: 0.016, lipL: 0.04, tint: [1, 0.82, 0.78], open: 0, line: 2.2 },
  }, { mask: kind === 'mask', eyes: kind !== 'shades' });
  if (kind === 'visor') p.shade([P(-0.95, 0.02), P(0.95, 0.02), P(0.95, 0.5), P(-0.95, 0.5)], 0.62, 0.9);
}
function paintScalp(p: Pen): void {
  const B = scalpMap(p.w, p.h);
  const pts: Pt[] = [];
  for (let i = 0; i <= 24; i++) { const a = -2.2 + (i / 24) * 4.4, y = -0.36 + (i % 2 ? 0.04 : 0), c = Math.sqrt(1 - y * y); pts.push(B(Math.sin(a) * c, y, -Math.cos(a) * c)); }
  p.fill([...pts, [p.w, 0], [0, 0]], shade(mat.wood, 0.5));
  // (Stufe H2) der ganze Hinterkopf traegt kurzes Haar: von hinten gesehen (Marschkolonnen) war er sonst kahl
  // (stage H2) the whole back of the head carries short hair: seen from behind (marching columns) it was bald otherwise
  p.fill([[0, 0], [p.w, 0], [p.w, p.h], [0, p.h]], shade(mat.wood, 0.5));
  for (let i = 0; i < 5; i++) p.shade([[p.w * (0.08 + 0.18 * i), p.h * 0.2], [p.w * (0.2 + 0.18 * i), p.h * 0.25], [p.w * (0.15 + 0.18 * i), p.h * 0.85]], 0.8, 0.9);
}
/** Kopfbedeckung (gespiegelte Abwicklung: vorn Mitte am linken Rand, t vom Rand zum Scheitel) / headgear (mirrored unwrap: front centre at the left edge, t from the rim to the crown) */
function paintHat(p: Pen, f: TroopFaction, marine = false): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.7), S = STYLES[f];
  p.gradient(0, 0, W, H, [0, 0], [0, H], 0.9, 1.06);
  if (f === 'dravon' && marine) {
    // Stahlhelm (Stufe H1): Randwulst, Kinnriemenniete, goldene Faust vorn, Glanzstreif / steel helmet (stage H1): rim bead, chin strap rivet, a golden fist at the front, a gleam
    p.fill([[0, 0], [W, 0], [W, H * 0.13], [0, H * 0.13]], BLACK);
    p.line([[0, H * 0.13], [W, H * 0.13]], lw(1.3), { taper: 0 });
    paintEmblem(p, 'dravon', W * 0.035, H * 0.5, H * 0.2, GOLD, 0);
    p.fill([[W * 0.28, H * 0.5], [W * 0.56, H * 0.47], [W * 0.54, H * 0.6], [W * 0.28, H * 0.63]], mat.white, 0.4);
    for (const x of [0.2, 0.7]) p.line(spline([[W * x, H * 0.18], [W * (x + 0.02), H * 0.6], [W * x, H * 0.95]], 3), lw(1), { taper: 0.3, wobble: 0.2 });
    p.spot(W * 0.5, H * 0.22, H * 0.045, GOLD);
  } else if (f === 'dravon') {
    // Barett: Schweissband, Goldschild vorn / beret: band, a gold shield at the front
    p.fill([[0, 0], [W, 0], [W, H * 0.16], [0, H * 0.16]], BLACK);
    p.line([[0, H * 0.16], [W, H * 0.16]], lw(1.2), { taper: 0 });
    const b: Pt[] = [[0, H * 0.24], [W * 0.09, H * 0.24], [W * 0.09, H * 0.5], [0, H * 0.6]];
    p.fill(b, GOLD);
    p.line(b, lw(1), { wobble: 0.1 });
    paintEmblem(p, 'dravon', W * 0.02, H * 0.38, H * 0.1, BLACK, 0);
    for (const x of [0.3, 0.55, 0.8]) p.line(spline([[W * x, H * 0.2], [W * (x + 0.04), H * 0.55], [W * x, H * 0.9]], 3), lw(1), { taper: 0.4, wobble: 0.3 });
  } else if (f === 'velkar') {
    // Helm: Plattenfugen, gruenes Sechseck vorn, Leuchtstreifen am Rand / helmet: plate joints, a green hexagon at the front, a light strip at the rim
    p.band([[-4, H * 0.1], [W + 4, H * 0.1]], H * 0.1, TEAL, lw(1.1));
    paintEmblem(p, 'velkar', W * 0.03, H * 0.48, H * 0.17, LV.secondary, lw(0.9));
    for (const x of [0.22, 0.6]) p.line(spline([[W * x, H * 0.2], [W * (x + 0.02), H * 0.6], [W * x, H * 0.95]], 3), lw(1.1), { taper: 0.1, wobble: 0.2 });
    p.fill([[W * 0.3, H * 0.52], [W * 0.52, H * 0.5], [W * 0.5, H * 0.6], [W * 0.3, H * 0.62]], mat.white, 0.5);
  } else if (f === 'alvenia') {
    // Helm: Goldband am Rand, goldener Stern vorn / helmet: gold band at the rim, a golden star at the front
    p.band([[-4, H * 0.12], [W + 4, H * 0.12]], H * 0.13, FAITH.gold, lw(1.2));
    p.fill(starPts(W * 0.02, H * 0.52, 4, H * 0.24, H * 0.07), FAITH.gold);
    p.line(starPts(W * 0.02, H * 0.52, 4, H * 0.24, H * 0.07), lw(1), { closed: true, wobble: 0.1 });
    p.fill([[W * 0.3, H * 0.5], [W * 0.6, H * 0.48], [W * 0.58, H * 0.58], [W * 0.3, H * 0.6]], mat.white, 0.5);
    for (const x of [0.4, 0.75]) p.line(spline([[W * x, H * 0.22], [W * (x + 0.02), H * 0.6], [W * x, H * 0.95]], 3), lw(1), { taper: 0.2, wobble: 0.2 });
  } else if (!marine) {
    // Barett: Band, tuerkises Abzeichen mit Kompassrose / beret: band, a teal badge with the compass rose
    p.fill([[0, 0], [W, 0], [W, H * 0.15], [0, H * 0.15]], shade(S.head, 0.7));
    p.line([[0, H * 0.15], [W, H * 0.15]], lw(1.2), { taper: 0 });
    p.spot(W * 0.035, H * 0.42, H * 0.17, LM.primary);
    p.line(arc(W * 0.035, H * 0.42, H * 0.17, H * 0.17, 0, Math.PI * 2, 16), lw(1), { closed: true });
    paintEmblem(p, 'meridon', W * 0.035, H * 0.42, H * 0.13, mat.paper, 0);
    for (const x of [0.3, 0.55, 0.8]) p.line(spline([[W * x, H * 0.2], [W * (x + 0.04), H * 0.55], [W * x, H * 0.9]], 3), lw(1), { taper: 0.4, wobble: 0.3 });
  } else {
    // Helm der Marine: orangefarbenes Band, Brillenriemen / marine helmet: an orange band, goggle strap
    p.band([[-4, H * 0.14], [W + 4, H * 0.14]], H * 0.1, LM.secondary, lw(1.1));
    p.band([[-4, H * 0.42], [W + 4, H * 0.42]], H * 0.07, mat.dark, lw(1));
    p.fill([[W * 0.3, H * 0.56], [W * 0.55, H * 0.54], [W * 0.53, H * 0.64], [W * 0.3, H * 0.66]], mat.white, 0.3);
  }
}
/** Rock: s rundum (0.5 = vorn), t von der Schulter zum Saum / coat: s around (0.5 = front), t shoulder to hem */
function paintCoat(p: Pen, f: TroopFaction, marine = false): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.3), S = marine ? STYLES.marine : STYLES[f];
  const ty = (y: number) => ((S_TOP - y) / (S_TOP - S_HEM)) * H;
  p.gradient(0, ty(-0.3), W, H - ty(-0.3), [0, ty(-0.3)], [0, H], 1, 0.88);
  const R = rng(7 + f.length);
  // Seitennaehte, Falten ueber dem Koppel, Rockschoss / side seams, folds above the belt, skirt
  for (const x of [0.25, 0.75]) p.line(spline([[W * x, ty(0.2)], [W * x + 2, H * 0.6], [W * x, H - 4]], 4), lw(1.3), { taper: 0.2, wobble: 0.4 });
  for (let i = 0; i < 10; i++) {
    const x = W * (0.05 + 0.9 * (i / 9)) + (R() - 0.5) * 8;
    if (Math.abs(x - W * 0.5) < 26) continue;
    fold(p, spline([[x, ty(-0.08)], [x + (R() - 0.5) * 5, ty(-0.14)], [x, ty(-0.19)]], 4), lw(1.1), 4, 0.8, i % 2 ? 1 : -1);
    fold(p, spline([[x, ty(-0.27)], [x + (R() - 0.5) * 8, ty(-0.42)], [x + (R() - 0.5) * 10, H - 5]], 4), lw(1.2), 6, 0.78, i % 2 ? 1 : -1);
  }
  p.shade([[0, ty(-0.255)], [W, ty(-0.255)], [W, ty(-0.285)], [0, ty(-0.285)]], 0.72, 0.9);
  // Kragen / collar
  p.fill([[0, 0], [W, 0], [W, ty(0.325)], [0, ty(0.325)]], shade(S.coat, 0.78));
  p.line([[0, ty(0.325)], [W, ty(0.325)]], lw(1.2), { taper: 0 });
  const front = (x0: number, x1: number, y0: number, y1: number): Pt[] => [[W * (0.5 + x0), ty(y0)], [W * (0.5 + x1), ty(y0)], [W * (0.5 + x1), ty(y1)], [W * (0.5 + x0), ty(y1)]];
  if (f === 'dravon') {
    // Knopfleiste, Brusttaschen, goldener Brustschild links, Gurtzeug / button front, breast pockets, a gold chest shield on the left, webbing
    p.line(spline([[W * 0.5 + 5, ty(0.3)], [W * 0.5 + 5, ty(-0.2)], [W * 0.5 + 4, H - 4]], 4), lw(1.4), { taper: 0.05, wobble: 0.3 });
    for (const y of [0.22, 0.1, -0.02, -0.14]) goldDisc(p, W * 0.5, ty(y), 4.4, lw(1));
    for (const s of [-1, 1]) {
      const cx = W * (0.5 + s * 0.085), y0 = ty(0.16), w = W * 0.036, h = H * 0.07;
      const flap: Pt[] = [[cx - w, y0], [cx + w, y0], [cx + w, y0 + h], [cx, y0 + h * 1.3], [cx - w, y0 + h]];
      p.shade(flap.map((q): Pt => [q[0] + 2, q[1] + 3]), 0.72, 0.9);
      p.line(flap, lw(1.3), { closed: true, wobble: 0.2 });
    }
    const sh = rrect(W * 0.555, ty(0.26), W * 0.075, H * 0.09, 3);
    p.fill(sh, GOLD);
    p.line(sh, lw(1.1), { closed: true, wobble: 0.1 });
    paintEmblem(p, 'dravon', W * 0.5925, ty(0.26) + H * 0.045, H * 0.03, BLACK, 0);
    for (const s of [-1, 1]) p.band(spline([[W * (0.5 + s * 0.11), ty(0.3)], [W * (0.5 + s * 0.12), ty(0)], [W * (0.5 + s * 0.11), ty(-0.2)]], 4), W * 0.018, BLACK, lw(1.1));
  } else if (f === 'velkar') {
    // weisse Brustplatte mit Leuchtstreifen, Reissverschluss, Aermelabzeichen / white chest plate with a light strip, zip, sleeve badge
    const pl = front(-0.1, 0.1, 0.27, 0.02);
    p.shade(pl.map((q): Pt => [q[0] + 2, q[1] + 4]), 0.7, 0.9);
    p.fill(pl, mat.white);
    p.line(pl, lw(1.4), { closed: true, wobble: 0.2 });
    const st = rrect(W * 0.455, ty(0.2), W * 0.09, H * 0.035, 3);
    p.fill(st, TEAL);
    p.line(st, lw(1), { closed: true, wobble: 0.1 });
    p.shade(front(-0.1, 0.1, 0.1, 0.02), 0.86, 0.9);
    p.line([[W * 0.5, ty(0.02)], [W * 0.5, H - 4]], lw(1.2), { taper: 0.05 });
    for (const s of [-1, 1]) p.line(spline([[W * (0.5 + s * 0.13), ty(0.02)], [W * (0.5 + s * 0.14), ty(-0.1)], [W * (0.5 + s * 0.12), ty(-0.2)]], 3), lw(1), { taper: 0.3 });
    // Rueckenplatte fuer das Geraet / back plate for the pack
    for (const x of [0.0, 1.0]) { const bp: Pt[] = [[W * x - W * 0.09, ty(0.26)], [W * x + W * 0.09, ty(0.26)], [W * x + W * 0.09, ty(-0.05)], [W * x - W * 0.09, ty(-0.05)]]; p.fill(bp, mat.white); p.line(bp, lw(1.2), { closed: true }); }
  } else if (f === 'alvenia') {
    // weisse Brustplatte mit goldenem Stern und Goldborten, Wappenstreifen am Rockschoss / white chest plate with a golden star and gold trims, tabard strip on the skirt
    const pl = front(-0.11, 0.11, 0.26, 0.0);
    p.shade(pl.map((q): Pt => [q[0] + 2, q[1] + 4]), 0.7, 0.9);
    p.fill(pl, FAITH.plate);
    p.line(pl, lw(1.4), { closed: true, wobble: 0.2 });
    for (const y of [0.245, 0.015]) p.band([[W * 0.39, ty(y)], [W * 0.61, ty(y)]], 4, FAITH.gold, lw(1));
    p.fill(starPts(W * 0.5, ty(0.13), 4, H * 0.075, H * 0.022), FAITH.gold);
    p.line(starPts(W * 0.5, ty(0.13), 4, H * 0.075, H * 0.022), lw(1), { closed: true, wobble: 0.1 });
    p.spot(W * 0.5, ty(0.045), 4, FAITH.tech);
    const tab: Pt[] = [[W * 0.44, ty(-0.28)], [W * 0.56, ty(-0.28)], [W * 0.56, H - 3], [W * 0.44, H - 3]];
    p.shade(tab.map((q): Pt => [q[0] + 2, q[1]]), 0.74, 0.9);
    p.fill(tab, FAITH.cloth);
    p.line(tab, lw(1.2), { closed: true, wobble: 0.2 });
    p.band([[W * 0.44, H - 8], [W * 0.56, H - 8]], 4, FAITH.gold, lw(1));
    p.fill(starPts(W * 0.5, ty(-0.44), 4, H * 0.04, H * 0.012), FAITH.gold);
  } else {
    // Schwimmweste: orangefarbene Felder vorn und hinten, Gurte, Taschen / life vest: orange panels front and back, straps, pockets
    const vest = (pts: Pt[]) => { p.shade(pts.map((q): Pt => [q[0] + 2, q[1] + 4]), 0.7, 0.9); p.fill(pts, LM.secondary); p.line(pts, lw(1.4), { closed: true, wobble: 0.2 }); };
    vest([[W * 0.38, ty(0.3)], [W * 0.485, ty(0.3)], [W * 0.485, ty(-0.16)], [W * 0.37, ty(-0.16)]]);
    vest([[W * 0.515, ty(0.3)], [W * 0.62, ty(0.3)], [W * 0.63, ty(-0.16)], [W * 0.515, ty(-0.16)]]);
    for (const x of [0.0, 1.0]) vest([[W * x - W * 0.12, ty(0.3)], [W * x + W * 0.12, ty(0.3)], [W * x + W * 0.13, ty(-0.16)], [W * x - W * 0.13, ty(-0.16)]]);
    for (const y of [0.16, -0.04]) p.band([[W * 0.37, ty(y)], [W * 0.63, ty(y)]], 5, mat.dark, lw(1));
    for (const s of [-1, 1]) { const pk = rrect(W * (0.5 + s * 0.065) - W * 0.035, ty(0.1), W * 0.07, H * 0.07, 2); p.shade(pk, 0.86, 0.9); p.line(pk, lw(1.1), { closed: true, wobble: 0.2 }); }
    p.line([[W * 0.5, ty(0.3)], [W * 0.5, H - 4]], lw(1.2), { taper: 0.05 });
  }
  p.shade([[0, H - 6], [W, H - 6], [W, H], [0, H]], 0.72, 0.9);
}
function paintSleeve(p: Pen, f: TroopFaction, marine = false): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.0), EL = 0.585, S = marine ? STYLES.marine : STYLES[f];
  p.shade(spline([[0, H * 0.1], [W * 0.5, H * 0.12], [W, H * 0.1]], 4).concat([[W, 0], [0, 0]]), 0.8, 0.95);
  p.shade(spline([[0, H * 0.9], [W * 0.5, H * 0.88], [W, H * 0.9]], 4).concat([[W, H], [0, H]]), 0.8, 0.95);
  p.line(spline([[W * 0.085, 0], [W * 0.1, H * 0.5], [W * 0.085, H]], 5), lw(1.4), { taper: 0, wobble: 0.3 });
  for (let i = 0; i < 4; i++) { const k = (i - 1.5) / 1.5, x = W * (EL + k * 0.045); fold(p, spline([[x - k * 5, H * 0.62], [x, H * 0.76], [x + k * 8, H * 0.92]], 4), lw(1.2), 4, 0.78, k < 0 ? -1 : 1); }
  fold(p, spline([[W * 0.2, H * 0.4], [W * 0.32, H * 0.36], [W * 0.42, H * 0.4]], 4), lw(1), 4, 0.82, -1);
  fold(p, spline([[W * 0.68, H * 0.66], [W * 0.78, H * 0.6], [W * 0.9, H * 0.64]], 4), lw(1), 4, 0.8);
  // Winkel am Oberarm, Aufschlag / chevrons on the upper arm, cuff
  for (let i = 0; i < 2; i++) { const x = W * (0.22 + i * 0.045); p.band([[x + W * 0.035, H * 0.38], [x, H * 0.5], [x + W * 0.035, H * 0.62]], W * 0.013, f === 'velkar' ? mat.white : S.trim, lw(0.9)); }
  p.fill([[W * 0.9, 0], [W, 0], [W, H], [W * 0.9, H]], f === 'alvenia' ? FAITH.gold : shade(S.coat, 0.72));
  p.line([[W * 0.9, 0], [W * 0.9, H]], lw(1.2), { taper: 0 });
}
function paintTrouser(p: Pen, f: TroopFaction): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.07);
  p.shade(spline([[0, H * 0.1], [W * 0.5, H * 0.12], [W, H * 0.1]], 4).concat([[W, 0], [0, 0]]), 0.8, 0.95);
  p.shade(spline([[0, H * 0.9], [W * 0.5, H * 0.88], [W, H * 0.9]], 4).concat([[W, H], [0, H]]), 0.8, 0.95);
  p.line([[0, H * 0.5], [W, H * 0.5]], lw(0.9), { taper: 0, wobble: 0.3 });
  // Schenkeltasche aussen, Knieschoner vorn / thigh pocket on the outside, knee pad at the front
  const pk = rrect(W * 0.3, H * 0.38, W * 0.2, H * 0.24, 3);
  p.shade(pk.map((q): Pt => [q[0] + 2, q[1] + 2]), 0.76, 0.9);
  p.line(pk, lw(1.2), { closed: true, wobble: 0.2 });
  p.line([[W * 0.3, H * 0.44], [W * 0.5, H * 0.44]], lw(1), { taper: 0.05 });
  const kn = rrect(W * 0.7, H * 0.64, W * 0.14, H * 0.22, 4);
  p.shade(kn, f === 'alvenia' ? 1.3 : 0.8, 0.9);
  p.line(kn, lw(1.2), { closed: true, wobble: 0.2 });
  for (let i = 0; i < 4; i++) { const y = H * (0.6 + 0.08 * i), x0 = W * (0.1 + 0.03 * i); fold(p, spline([[x0, y], [x0 + W * 0.1, y + 2], [x0 + W * 0.18, y - 3]], 4), lw(1.1), 4, 0.8); }
}
function paintBoot(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.6);
  p.fill(spline([[W * 0.1, H * 0.6], [W * 0.45, H * 0.585], [W * 0.78, H * 0.6], [W * 0.78, H * 0.66], [W * 0.1, H * 0.66]], 4, true), mat.white, 0.32);
  // Schnuerung vorn / lacing at the front
  for (let i = 0; i < 6; i++) { const x = W * (0.16 + i * 0.13); p.mark([[x, H * 0.7], [x + W * 0.05, H * 0.8]], lw(1.2), mat.sand, 0.9, { taper: 0.1 }); p.mark([[x, H * 0.8], [x + W * 0.05, H * 0.7]], lw(1.2), mat.sand, 0.9, { taper: 0.1 }); }
  p.fill([[0, 0], [W * 0.07, 0], [W * 0.07, H], [0, H]], mat.darkMid);
  p.line([[W * 0.07, 0], [W * 0.07, H]], lw(1.3), { taper: 0 });
}
function paintFoot(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.4);
  p.fill(spline([[W * 0.74, H * 0.44], [W * 0.88, H * 0.44], [W * 0.92, H * 0.5], [W * 0.88, H * 0.56], [W * 0.74, H * 0.56]], 4, true), mat.white, 0.36);
  p.line(spline([[W * 0.69, H * 0.14], [W * 0.66, H * 0.5], [W * 0.69, H * 0.86]], 4), lw(1.1), { taper: 0.1, wobble: 0.3 });
  for (let i = 0; i < 3; i++) { const x = W * (0.34 + i * 0.1); p.mark([[x, H * 0.42], [x + W * 0.05, H * 0.58]], lw(1.1), mat.sand, 0.9, { taper: 0.1 }); p.mark([[x, H * 0.58], [x + W * 0.05, H * 0.42]], lw(1.1), mat.sand, 0.9, { taper: 0.1 }); }
}
function paintHand(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.22);
  p.shade([[0, 0], [W, 0], [W, H * 0.2], [0, H * 0.2]], 0.84, 0.95);
  p.shade([[0, H * 0.8], [W, H * 0.8], [W, H], [0, H]], 0.84, 0.95);
  for (const y of [0.42, 0.58]) p.line(spline([[W * 0.6, H * y], [W * 0.9, H * (y + (y - 0.5) * 0.4)]], 3), lw(0.9), { taper: 0.4 });
}
function paintBelt(p: Pen, f: TroopFaction): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.3);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.1, 0.82);
  p.fill([[W * 0.475, 0], [W * 0.525, 0], [W * 0.525, H], [W * 0.475, H]], f === 'velkar' ? mat.metalLight : GOLD);
  p.line([[W * 0.475, 0], [W * 0.525, 0], [W * 0.525, H], [W * 0.475, H]], lw(1.1), { closed: true });
  for (const x of [0.36, 0.41, 0.59, 0.64]) p.line([[W * x, 1], [W * x, H - 1]], lw(1));
}
/** Umhang der Paladine aussen und innen / the paladins' cape outside and inside */
function paintCloak(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.2);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.04, 0.86);
  for (let j = 0; j < 5; j++) { const x = W * ((j + 0.75) / 5); const valley = spline([[x, H * 0.1], [x - 3, H * 0.5], [x + 4, H - 8]], 5); p.shade([...valley, ...spline([[x + W * 0.035, H * 0.16], [x + W * 0.05, H * 0.55], [x + W * 0.07, H - 8]], 5).reverse()], 0.76, 0.92); p.line(valley, lw(1.3), { taper: 0.45, wobble: 0.6 }); }
  p.band([[-4, H - 8], [W + 4, H - 8]], 7, FAITH.gold, lw(1.2));
  p.fill(starPts(W * 0.5, H * 0.38, 4, H * 0.13, H * 0.04), FAITH.gold);
  p.line(starPts(W * 0.5, H * 0.38, 4, H * 0.13, H * 0.04), lw(1), { closed: true, wobble: 0.1 });
}
/** Banner: Tuch in der Farbe des Volkes, Emblem im Strahlenkranz, Rand und Fransen / banner: cloth in the people's colour, the emblem in a ring of rays, border and fringe */
function paintBanner(p: Pen, f: TroopFaction): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.9), S = STYLES[f], mark = S.flagMark;
  p.gradient(0, 0, W, H, [0, 0], [W, 0], 1.04, 0.94);
  const b = 12;
  p.band([[b, b], [W - b, b], [W - b, H - b * 1.9], [b, H - b * 1.9], [b, b]], 6, f === 'velkar' ? TEAL : f === 'meridon' ? LM.secondary : GOLD, lw(1.2));
  if (f === 'meridon') { p.fill([[b + 4, H * 0.62], [W - b - 4, H * 0.62], [W - b - 4, H - b * 2.3], [b + 4, H - b * 2.3]], LM.secondary); p.line([[b + 4, H * 0.62], [W - b - 4, H * 0.62]], lw(1.1), { taper: 0 }); }
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * Math.PI * 2, r0 = H * 0.3, r1 = H * (i % 2 ? 0.345 : 0.385);
    p.mark([[W * 0.5 + Math.cos(a) * r0, H * 0.44 + Math.sin(a) * r0], [W * 0.5 + Math.cos(a) * r1, H * 0.44 + Math.sin(a) * r1]], 4.5, mark, 1, { taper: 0.5 });
  }
  paintEmblem(p, f, W * 0.5, H * 0.44, H * 0.25, mark, 2.2);
  p.fill([[0, H - b * 1.2], [W, H - b * 1.2], [W, H], [0, H]], f === 'velkar' ? shade(TEAL, 0.7) : GOLD_DARK);
  for (let i = 0; i < 40; i++) { const x = (W * (i + 0.5)) / 40; p.line([[x, H - b * 1.2], [x, H - 1]], lw(0.9), { taper: 0.1 }); }
  p.line([[0, H - b * 1.2], [W, H - b * 1.2]], lw(1.2), { taper: 0 });
  for (const x of [0.2, 0.47, 0.76]) p.shade(spline([[W * x, 0], [W * (x + 0.03), H * 0.5], [W * x, H]], 4).concat(spline([[W * (x + 0.07), H], [W * (x + 0.09), H * 0.5], [W * (x + 0.06), 0]], 4)), 0.84, 0.85);
}

function cells(f: TroopFaction, v = 0): Cell[] {
  const face: 'plain' | 'mask' | 'shades' | 'visor' = f === 'dravon' ? 'mask' : f === 'velkar' ? 'visor' : f === 'meridon' ? 'shades' : 'plain';
  const out: Cell[] = [
    { name: 'tFace', w: 168, h: 168, design: [512, 512], paint: (p) => paintFace(p, face, v) },
    { name: 'tScalp', w: 64, h: 64, paint: paintScalp },
    { name: 'tEar', w: 24, h: 36, paint: () => {} },
    { name: 'tHat', w: 176, h: 72, paint: (p) => paintHat(p, f) },
    { name: 'tCoat', w: 336, h: 216, paint: (p) => paintCoat(p, f) },
    { name: 'tSleeve', w: 176, h: 96, paint: (p) => paintSleeve(p, f) },
    { name: 'tTrouser', w: 176, h: 104, paint: (p) => paintTrouser(p, f) },
    { name: 'tBoot', w: 120, h: 88, paint: paintBoot },
    { name: 'tFoot', w: 80, h: 64, paint: paintFoot },
    { name: 'tHand', w: 48, h: 56, paint: paintHand },
    { name: 'tBelt', w: 224, h: 16, paint: (p) => paintBelt(p, f) },
    { name: 'banner', w: 368, h: 256, paint: (p) => paintBanner(p, f) },
  ];
  if (f === 'alvenia') out.push({ name: 'tCloak', w: 256, h: 240, paint: paintCloak });
  if (f === 'dravon') out.push({ name: 'tHat2', w: 176, h: 72, paint: (p) => paintHat(p, f, true) });
  if (f === 'meridon') out.push({ name: 'tFace2', w: 168, h: 168, design: [512, 512], paint: (p) => paintFace(p, 'plain', v) }, { name: 'tHat2', w: 176, h: 72, paint: (p) => paintHat(p, f, true) }, { name: 'tCoat2', w: 336, h: 216, paint: (p) => paintCoat(p, f, true) }, { name: 'tSleeve2', w: 176, h: 96, paint: (p) => paintSleeve(p, f, true) });
  return out;
}
export const troopAtlas = (f: TroopFaction): string => `fig-${f}-army`;
const layout = (f: TroopFaction): AtlasLayout => heroAtlas(troopAtlas(f), () => cells(f));
/** Atlas einer Gesichtsvariante: dieselbe Anordnung, nur die Gesichtszelle anders (Stufe H3) / atlas of a face variant: the same layout, only the face cell differs (stage H3) */
export const troopFaceAtlas = (f: TroopFaction, v: number): string => `${troopAtlas(f)}-f${v}`;
export const troopFaceLayout = (f: TroopFaction, v: number): AtlasLayout => heroAtlas(troopFaceAtlas(f, v), () => cells(f, v));

// ---------- Aufbau / build ----------

/** Soldat: etwas kleiner und schlanker als die Anfuehrer / soldier: a little smaller and slimmer than the leaders */
const SP: HumanProp = { ...HERO, thigh: 0.74, shin: 0.67, shoulder: [0.3, 0.235, -0.012], clav: [0.09, 0.33, -0.012], hand: 0.95 };
export const TROOP_FLOOR = floorY(SP);
const S_ROWS: TrunkRow[] = [
  [S_TOP, 0.105, 0.1, -0.012, 2], [0.335, 0.2, 0.125, -0.012, 2.2], [0.3, 0.3, 0.15, -0.012, 2.5], [0.24, 0.335, 0.175, -0.01, 2.7], [0.1, 0.33, 0.19, -0.006, 2.7],
  [-0.08, 0.305, 0.185, -0.004, 2.6], [-0.22, 0.285, 0.18, -0.002, 2.5], [-0.3, 0.3, 0.185, -0.004, 2.5], [-0.45, 0.335, 0.2, -0.008, 2.5], [S_HEM, 0.355, 0.21, -0.01, 2.5],
];
const S_BELT: [number, number] = [-0.255, -0.195];
/** Gewehr entlang einer Achse: Kolben, Gehaeuse mit Magazin, Lauf / rifle along an axis: stock, receiver with magazine, barrel */
function rifle(b: UvBuilder, A: AtlasLayout, at: (d: number) => THREE.Vector3, out: THREE.Vector3, S: Style, len: number, glow = false, bayonet = 0): void {
  // Stufe H1: schlanker Schaft in dunklem Holz, duenner Lauf mit Korn, optional ein Bajonett (Reihen von Klingen ueber den Gliedern)
  // stage H1: a slim stock in dark wood, a thin barrel with a front sight, optionally a bayonet (rows of blades above the ranks)
  const flat = 0.5;
  b.add(rod(at(0), at(len * 0.27), (_d, t) => 0.046 - 0.016 * t, A.get('blank'), S.gunTrim, { out, flat, seg: 10, step: 0.05, cap0: 0.016 }), null, { crease: 0.8 });
  b.add(rod(at(len * 0.25), at(len * 0.5), 0.033, A.get('blank'), S.gun, { out, flat: 0.55, seg: 10, step: 0.05 }), null, { crease: 0.9, gloss: 0.3 });
  b.add(rod(at(len * 0.48), at(len * 0.74), (_d, t) => 0.027 - 0.005 * t, A.get('blank'), S.gunTrim, { out, flat: 0.7, seg: 10, step: 0.05 }), null, { crease: 0.9 });
  b.add(rod(at(len * 0.72), at(len), 0.0125, A.get('blank'), glow ? S.trim : S.gun, { out, seg: 8, step: 0.08, cap1: 0.008 }), null, { crease: 0.8, gloss: 0.4 });
  // Magazin, Visier und Korn quer zur Achse / magazine, rear sight and front sight across the axis
  const a = at(len * 0.4), c = at(len * 0.44), dir = c.clone().sub(a).normalize(), down = new THREE.Vector3().crossVectors(dir, out).normalize();
  b.add(pouch(a.clone().addScaledVector(down, 0.025), a.clone().addScaledVector(down, 0.14).addScaledVector(dir, 0.035), 0.024, 0.014, out, A.get('blank'), S.gun), null, { crease: 0.9, gloss: 0.3 });
  b.add(rod(at(len * 0.3).addScaledVector(down, -0.04), at(len * 0.44).addScaledVector(down, -0.04), 0.011, A.get('blank'), S.gun, { out, seg: 8, step: 0.05, cap0: 0.005, cap1: 0.005 }), null, { crease: 0.8, gloss: 0.5 });
  b.add(rod(at(len * 0.965), at(len * 0.965).addScaledVector(down, -0.036), 0.007, A.get('blank'), S.gun, { out, seg: 6, step: 0.02 }), null, { crease: 0.6 });
  b.add(rod(at(len * 0.6), at(len * 0.63), 0.031, A.get('blank'), S.gun, { out, seg: 8, step: 0.02 }), null, { crease: 0.7, gloss: 0.4 });
  if (bayonet > 0) {
    // Klinge: flach, laeuft spitz aus / blade: flat, tapering to a point
    b.add(limb([at(len - 0.01), at(len + bayonet)], (d, an) => Math.max(0.1, 1 - d / (bayonet + 0.01)) ** 0.6 / (Math.abs(Math.cos(an)) / 0.019 + Math.abs(Math.sin(an)) / 0.005),
      { seg: 6, step: 0.06, region: A.get('blank'), out: down, color: mat.metalLight }), null, { crease: 0.8, gloss: 0.9 });
    b.add(rod(at(len - 0.05), at(len - 0.02), 0.019, A.get('blank'), S.gun, { out, seg: 8, step: 0.02 }), null, { crease: 0.7 });
  }
}

const RIGS = new Map<string, Rig>();
/** Skelett eines Soldaten; mit prop haengt ein Gegenstand an der rechten Hand / a soldier's skeleton; with prop an item hangs on the right hand */
function troopRig(prop: boolean): Rig {
  const key = prop ? 'prop' : 'plain';
  let rig = RIGS.get(key);
  if (!rig) {
    rig = humanRig(SP);
    if (prop) rig.add({ name: 'prop', parent: 'handR', offset: [0.045 * SP.hand, -0.108 * SP.hand, 0.01 * SP.hand], kind: 'free', bind: [90, 0, 0] });
    RIGS.set(key, rig);
  }
  return rig;
}
/** Welche Ausruestungen einen Gegenstand in der Hand fuehren / which kits carry an item in the hand */
const HELD: Record<string, 'rifle' | 'sword' | 'meter' | 'baton'> = { 'dravon:guard': 'rifle', 'dravon:officer': 'baton', 'velkar:tech': 'meter', 'alvenia:paladin': 'sword', 'alvenia:warden': 'rifle', 'meridon:marine': 'rifle' };

export function buildTroop(f: TroopFaction, kit: string): THREE.BufferGeometry {
  const A = layout(f), S = styleOf(f, kit), held = HELD[`${f}:${kit}`];
  const rig = troopRig(!!held), marine = kit === 'marine';
  const b = new UvBuilder(A.get('blank')), sk = new Skinner(b, rig);
  const H: Human = { b, sk, rig, P: SP };
  // Dravon (Stufe H1): Schuetzen tragen Stahlhelm und Tornister, Posten und Offiziere das Barett / Dravon (stage H1): riflemen wear a steel helmet and a pack, guards and officers the beret
  const helmeted = f === 'dravon' && kit === 'rifle';
  const cell = (n: string) => A.get((marine && ['tFace', 'tHat', 'tCoat', 'tSleeve'].includes(n)) || (helmeted && n === 'tHat') ? `${n}2` : n);
  trunk(H, { region: cell('tCoat'), color: S.coat, rows: S_ROWS, beltY: S_BELT[0], follow: 0.55, cols: lod() < 1 ? 28 : 44 });
  belt(H, S_ROWS, S_BELT[0], S_BELT[1], A.get('tBelt'), S.belt, 0.01);
  legs(H, { trouser: A.get('tTrouser'), color: S.pants, flare: 0.35, bulk: 0.94 });
  boots(H, { shaft: A.get('tBoot'), foot: A.get('tFoot'), color: S.boot, soleColor: shade(S.boot, 0.55), gloss: 0.3, height: 0.36, sole: 1.5 });
  arms(H, { sleeve: cell('tSleeve'), cuff: A.get('blank'), color: S.coat, cuffColor: f === 'alvenia' ? FAITH.gold : shade(S.coat, 0.72), bulk: 0.88, cuffLen: 0.09, cuffGrow: 0.008 });
  hands(H, { back: A.get('tHand'), finger: A.get('blank'), color: S.hand });
  const masked = f === 'dravon';
  sk.part(sk.chain(['chest', 'neck', 'head'], [0.05, 0.045, 0.05]), () => {
    b.add(limb([new THREE.Vector3(0, 0.32, -0.012), new THREE.Vector3(0, 0.46, -0.004), new THREE.Vector3(0, 0.6, 0.012)], (_d, a) => ell(0.074, 0.08, a), { seg: 18, step: 0.03, region: A.get('blank'), out: new THREE.Vector3(0, 0, 1), color: masked ? BLACK : S.skin }), null, { crease: 0 });
  });
  sk.part('chest', () => {
    b.add(limb([new THREE.Vector3(0, 0.345, -0.012), new THREE.Vector3(0, 0.425, -0.008)], (_d, a) => ell(0.092, 0.1, a) + 0.004, { seg: 20, step: 0.02, region: A.get('blank'), out: new THREE.Vector3(0, 0, 1), color: shade(S.coat, 0.78), cap1: 0.008 }), null, { crease: 1 });
    // Schulterklappen (Dravon gold, Offizier breiter) oder Schulterplatten (Velkar, Alvenia) / shoulder straps (Dravon gold, officer wider) or shoulder plates (Velkar, Alvenia)
    for (const s of [-1, 1]) {
      if (f === 'dravon') b.add(sheet((u, v) => new THREE.Vector3(s * (0.13 + 0.17 * u), 0.335 - 0.05 * u * u + 0.004, -0.012 + (v - 0.5) * (kit === 'officer' ? 0.12 : 0.085)), { nu: 4, nv: 2, region: A.get('blank'), thick: 0.012, color: GOLD, backColor: GOLD_DARK, flip: s > 0 }), null, { crease: 1, gloss: 0.4 });
      else if (f !== 'meridon') b.add(plate(new THREE.Vector3(s * 0.31, 0.27, -0.012), new THREE.Vector3(s * 0.8, 0.6, 0), new THREE.Vector3(0, 0, 1), 0.2, 0.2, 0.11, { region: A.get('blank'), back: A.get('blank'), color: f === 'velkar' ? mat.white : FAITH.plate, thick: 0.014, bulge: 0.02 }), null, { crease: 1, gloss: 0.4 });
    }
    // Rueckenlast: Gewehr quer (rifle, trooper, sailor), Geraet (tech), Rucksack (marine, sailor) / load on the back: rifle across (rifle, trooper, sailor), radio set (tech), pack (marine, sailor)
    const slung = ['rifle', 'trooper', 'sailor'].includes(kit);
    if (slung) {
      // Dravon: steiler getragen, das Bajonett ragt ueber den Helm / Dravon: slung steeper, the bayonet rises above the helmet
      const a0 = f === 'dravon' ? new THREE.Vector3(-0.22, -0.5, -0.225) : new THREE.Vector3(-0.3, -0.42, -0.21);
      const dir = (f === 'dravon' ? new THREE.Vector3(0.3, 0.95, -0.02) : new THREE.Vector3(0.42, 0.9, -0.02)).normalize();
      rifle(b, A, (d) => a0.clone().addScaledVector(dir, d), new THREE.Vector3(0, 0, -1), S, 1.3, f === 'velkar', f === 'dravon' ? 0.3 : 0);
    }
    if (kit === 'tech') {
      // Funkgeraet mit Spule und Antenne / radio set with a coil and an antenna
      b.add(pouch(new THREE.Vector3(0, 0.26, -0.26), new THREE.Vector3(0, -0.12, -0.27), 0.17, 0.085, new THREE.Vector3(0, 0, -1), A.get('blank'), mat.white), null, { crease: 1, gloss: 0.3 });
      b.add(rod(new THREE.Vector3(0, 0.3, -0.27), new THREE.Vector3(0, 0.42, -0.27), 0.07, A.get('blank'), shade(TEAL, 0.6), { seg: 14, step: 0.02, cap1: 0.02 }), null, { crease: 0.8, gloss: 0.4 });
      for (const y of [0.33, 0.36, 0.39]) b.add(rod(new THREE.Vector3(0, y, -0.27), new THREE.Vector3(0, y + 0.012, -0.27), 0.078, A.get('blank'), TEAL, { seg: 14, step: 0.012 }), null, { crease: 0.5 });
      b.add(rod(new THREE.Vector3(0.13, 0.2, -0.3), new THREE.Vector3(0.16, 1.05, -0.33), 0.008, A.get('blank'), mat.gunmetal, { seg: 6, step: 0.2 }), null, { crease: 0.5 });
      b.add(rod(new THREE.Vector3(0.158, 1.03, -0.33), new THREE.Vector3(0.162, 1.08, -0.33), 0.022, A.get('blank'), TEAL, { seg: 10, step: 0.02, cap0: 0.02, cap1: 0.02 }), null, { crease: 0 });
    }
    if (marine || kit === 'sailor' || helmeted) {
      const c = marine ? shade(NAVY, 1.1) : helmeted ? shade(LD.pants, 0.9) : LM.secondary;
      b.add(pouch(new THREE.Vector3(marine ? 0 : 0.06, 0.25, -0.25), new THREE.Vector3(marine ? 0 : 0.06, -0.14, -0.26), marine ? 0.2 : 0.13, 0.1, new THREE.Vector3(0, 0, -1), A.get('blank'), c), null, { crease: 1 });
      if (marine) b.add(rod(new THREE.Vector3(-0.2, 0.3, -0.25), new THREE.Vector3(0.2, 0.3, -0.25), 0.06, A.get('blank'), LM.secondary, { seg: 12, step: 0.06, cap0: 0.03, cap1: 0.03 }), null, { crease: 0.8 });
      // gerollte Zeltbahn auf dem Tornister / a rolled shelter half on the pack
      if (helmeted) b.add(rod(new THREE.Vector3(-0.1, 0.31, -0.25), new THREE.Vector3(0.22, 0.31, -0.25), 0.055, A.get('blank'), mix(BLACK, LD.jacket, 0.4), { seg: 12, step: 0.06, cap0: 0.03, cap1: 0.03 }), null, { crease: 0.8 });
    }
  });
  if (f === 'alvenia' && kit === 'paladin') {
    // Umhang: Tuch von den Schultern bis zur Wade / cape: cloth from the shoulders to the calf
    const chest = rig.id('chest');
    sk.part((p) => [chest, 1, Math.pow(smooth(0.2, -1.4, p.y), 1.15)], () => {
      b.add(sheet((u, v) => {
        const a = Math.PI + 0.35 + (Math.PI - 0.7) * u, r = 0.34 + 0.2 * Math.pow(v, 1.1) + Math.sin(u * 5 * 2 * Math.PI) * 0.04 * Math.pow(v, 1.25);
        return new THREE.Vector3(Math.cos(a) * r * 1.02, 0.3 - 1.72 * Math.pow(v, 0.95), Math.sin(a) * r * 0.62 - 0.04 - 0.05 * v);
      }, { nu: lod() < 1 ? 30 : 48, nv: lod() < 1 ? 18 : 30, region: A.get('tCloak'), back: A.get('blank'), thick: 0.012, color: FAITH.cloth, backColor: FAITH.clothDeep }), null, { crease: 0.5 });
    });
  }
  if (held) {
    sk.part('prop', () => {
      const pt = (x: number, y: number, z = 0) => rig.point('prop', [x, y, z]);
      const out = rig.dir('prop', [0, 0, 1]);
      if (held === 'rifle') rifle(b, A, (d) => pt(0, -1.27 + d), out, S, 1.5, f === 'alvenia', f === 'dravon' ? 0.32 : 0);
      else if (held === 'sword') {
        b.add(limb([pt(0, -0.08), pt(0, -1.5)], (d, a) => (d > 1.2 ? Math.max(0.04, (1.42 - d) / 0.22) : 1) / (Math.abs(Math.cos(a)) / 0.013 + Math.abs(Math.sin(a)) / 0.05), { seg: 10, step: 0.1, region: A.get('blank'), out, color: mix(FAITH.plate, mat.metalLight, 0.35) }), null, { crease: 0.9, gloss: 0.9 });
        b.add(rod(pt(-0.18, -0.07), pt(0.18, -0.07), 0.02, A.get('blank'), FAITH.gold, { seg: 8, step: 0.06, cap0: 0.02, cap1: 0.02, out }), null, { crease: 0.7, gloss: 0.7 });
        b.add(rod(pt(0, -0.06), pt(0, 0.17), 0.02, A.get('blank'), FAITH.clothDeep, { seg: 8, step: 0.05, out }), null, { crease: 0.6 });
        b.add(rod(pt(0, 0.17), pt(0, 0.22), 0.034, A.get('blank'), FAITH.gold, { seg: 10, step: 0.02, cap0: 0.016, cap1: 0.02, out }), null, { crease: 0.7, gloss: 0.7 });
      } else if (held === 'meter') {
        b.add(pouch(pt(0, -0.02), pt(0, 0.2), 0.07, 0.022, out, A.get('blank'), mat.white), null, { crease: 1, gloss: 0.3 });
        b.add(sheet((u, v) => pt((u - 0.5) * 0.1, 0.05 + v * 0.11, 0.0235), { nu: 2, nv: 2, region: A.get('blank'), color: TEAL }), null, { crease: 0.6 });
        b.add(rod(pt(0.03, 0.2), pt(0.03, 0.34), 0.006, A.get('blank'), mat.gunmetal, { seg: 6, step: 0.07 }), null, { crease: 0.5 });
      } else {
        b.add(rod(pt(0, -0.2), pt(0, 0.42), 0.016, A.get('blank'), BLACK, { seg: 10, step: 0.08, out }), null, { crease: 0.8, gloss: 0.4 });
        for (const [y0, y1] of [[-0.23, -0.19], [0.4, 0.45]]) b.add(rod(pt(0, y0), pt(0, y1), 0.023, A.get('blank'), GOLD, { seg: 10, step: 0.02, cap0: 0.008, cap1: 0.008, out }), null, { crease: 0.8, gloss: 0.7 });
      }
    });
  }
  // Kopf und Kopfbedeckung / head and headgear
  sk.part('head', () => {
    const Sc = new Sculpt(HEAD_C, HEAD_R, { jaw: 0.12, chin: 0.16, cheek: 0.07, noseLen: 0.26, noseW: 1.0, noseY: -0.2, mouthW: 0.34, mouthY: -0.57, eyeY: 0.1, flat: 0.1 });
    b.add(headGeometry(Sc, { skin: masked ? BLACK : S.skin, face: cell('tFace'), scalp: masked ? A.get('blank') : A.get('tScalp'), ws: lod() < 1 ? 36 : 56, hs: lod() < 1 ? 28 : 42, cut: (p) => p.y > 0.62 }), null, { crease: 0 });
    if (!masked) b.mirrorX(() => { b.group({ p: Sc.dir([1, -0.06, -0.06], -0.03), r: [0, -0.62, 0.08] }, () => b.add(earGeometry(A.get('tEar'), 0.062, S.skin), null, { crease: 0.5 })); });
    const dome: [number, number][] = [[0.172, 0.76], [0.2, 0.756], [0.204, 0.772], [0.188, 0.782], [0.186, 0.84], [0.166, 0.9], [0.118, 0.945], [0.05, 0.966], [1e-4, 0.97]];
    const beret: [number, number][] = [[0.166, 0.775], [0.178, 0.782], [0.215, 0.81], [0.224, 0.845], [0.19, 0.878], [0.1, 0.9], [1e-4, 0.905]];
    const isBeret = (f === 'dravon' && !helmeted) || kit === 'sailor';
    b.add(revolve(isBeret ? beret : dome, { seg: 24, sub: 1, region: cell('tHat'), centre: [isBeret ? 0.02 : 0, 0.02], front: 1.06, mirror: true, color: helmeted ? D_HELMET : S.head, tilt: isBeret ? () => 0.1 : undefined, pivot: [0.8, 0] }), null, { crease: 0.9, gloss: isBeret ? 0 : 0.3 });
    if (f === 'velkar') {
      // Visierband ueber den Augen, Antenne mit Leuchtspitze / visor band over the eyes, antenna with a glowing tip
      b.add(revolve([[0.172, 0.64], [0.186, 0.65], [0.19, 0.75], [0.178, 0.762]], { seg: 24, region: A.get('blank'), centre: [0, 0.03], front: 1.1, color: mix(mat.window, mat.blue, 0.35) }), null, { crease: 0.9, gloss: 0.8 });
      b.add(revolve([[0.19, 0.69], [0.194, 0.694], [0.194, 0.708], [0.19, 0.712]], { seg: 24, region: A.get('blank'), centre: [0, 0.03], front: 1.08, color: TEAL }), null, { crease: 0.4 });
      b.add(rod(new THREE.Vector3(-0.17, 0.8, -0.04), new THREE.Vector3(-0.2, 1.16, -0.08), 0.007, A.get('blank'), mat.gunmetal, { seg: 6, step: 0.1 }), null, { crease: 0.5 });
      b.add(rod(new THREE.Vector3(-0.199, 1.15, -0.08), new THREE.Vector3(-0.202, 1.19, -0.08), 0.02, A.get('blank'), TEAL, { seg: 10, step: 0.02, cap0: 0.018, cap1: 0.018 }), null, { crease: 0 });
    }
    if (f === 'alvenia') {
      // Kamm ueber den Scheitel, Sonnenkranz an einem Stab / crest over the crown, sun halo on a stem
      b.add(sheet((u, v) => { const a = -0.9 + 1.9 * u, r = 0.2 + 0.035 * v; return new THREE.Vector3((v - 0.5) * 0.0, 0.775 + Math.cos(a) * r * 1.0, 0.02 + Math.sin(a) * r * 1.04); }, { nu: 12, nv: 1, region: A.get('blank'), thick: 0.022, color: FAITH.gold, backColor: FAITH.gold }), null, { crease: 1, gloss: 0.6 });
      const ring: THREE.Vector3[] = [];
      for (let i = 0; i <= 28; i++) { const a = (i / 28) * Math.PI * 2; ring.push(new THREE.Vector3(Math.cos(a) * 0.17, 1.1, 0.02 + Math.sin(a) * 0.17)); }
      b.add(limb(ring, () => 0.012, { seg: 6, step: 0.03, region: A.get('blank'), out: new THREE.Vector3(0, 1, 0), color: FAITH.halo }), null, { crease: 0 });
      b.add(rod(new THREE.Vector3(0, 0.96, -0.15), new THREE.Vector3(0, 1.1, -0.15), 0.008, A.get('blank'), FAITH.gold, { seg: 6, step: 0.05 }), null, { crease: 0.5 });
    }
    if (kit === 'sailor') b.add(rod(new THREE.Vector3(0.17, 0.66, 0.06), new THREE.Vector3(0.1, 0.56, 0.17), 0.008, A.get('blank'), mat.dark, { seg: 6, step: 0.05, cap1: 0.02 }), null, { crease: 0.5 });
    if (kit === 'officer') { const q = new THREE.Vector3(0, 0.85, 0.235); b.add(sheet((u, v) => new THREE.Vector3((u - 0.5) * 0.09, q.y + (v - 0.5) * 0.07, q.z - 0.01 * Math.abs(2 * u - 1)), { nu: 2, nv: 2, region: A.get('blank'), thick: 0.008, color: GOLD, backColor: GOLD_DARK, flip: true }), null, { crease: 1, gloss: 0.6 }); }
  });
  return finish(b, sk, troopAtlas(f), 'root', { faction: f, part: 'soldier', kit, floor: TROOP_FLOOR }, { voxel: 0.014, reach: 0.16 });
}

let BRIG: Rig | null = null;
/** Banner: Stange (Fuss im Ursprung), Tuch am oberen Ende, weht nach -x / banner: pole (foot at the origin), cloth at the top, flies towards -x */
export function buildFlag(f: TroopFaction): THREE.BufferGeometry {
  const A = layout(f), S = STYLES[f];
  const rig = (BRIG ??= new Rig().add({ name: 'pole', parent: null, offset: [0, 0, 0], kind: 'free' }).mark('top', 'pole', [0, 5.2, 0]).mark('grip', 'pole', [0, 1.9, 0]));
  const b = new UvBuilder(A.get('blank')), sk = new Skinner(b, rig);
  const top = 5.2, fw = 2.1, fh = 1.42, metal: ColorLike = f === 'velkar' ? mat.metalLight : GOLD;
  sk.part('pole', () => {
    b.add(limb([new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, top, 0)], () => 0.03, { seg: 8, step: 0.4, region: A.get('blank'), out: new THREE.Vector3(0, 0, 1), color: f === 'velkar' ? mat.gunmetal : shade(mat.wood, 0.9) }), null, { crease: 0.6 });
    b.add(limb([new THREE.Vector3(0, top - 0.02, 0), new THREE.Vector3(0, top + 0.42, 0)], (d, a) => (d < 0.14 ? 0.07 * Math.sin((d / 0.14) * Math.PI) ** 0.6 + 0.02 : 0.075 * Math.sin(Math.PI * Math.min(1, (d - 0.12) / 0.3)) * (0.45 + 0.55 * Math.abs(Math.cos(a))) + 0.004),
      { seg: 12, step: 0.02, region: A.get('blank'), out: new THREE.Vector3(1, 0, 0), color: metal }), null, { crease: 0.6, gloss: 0.7 });
  });
  sk.part((p) => [0, 1, Math.pow(smooth(0.0, fw, -p.x), 0.8)], () => {
    b.add(sheet((u, v) => new THREE.Vector3(-0.03 - fw * u, top - 0.08 - fh * v - 0.12 * u * u, 0.05 * Math.sin(u * 7) * u), { nu: 30, nv: 20, region: A.get('banner'), thick: 0.012, color: S.flag, backColor: S.flag }), null, { crease: 0.6 });
  });
  return finish(b, sk, troopAtlas(f), 'pole', { faction: f, part: 'banner', floor: 0, height: 5.2 }, { voxel: 0.03, reach: 0.1 });
}
