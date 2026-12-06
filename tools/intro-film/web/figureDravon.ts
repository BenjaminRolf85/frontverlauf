/**
 * Nur Filmexport (Anime-Schnitt, Stufe B1): Kommandant Sarek Voss der Dravon als ganze Filmfigur.
 * Film export only (anime cut, stage B1): Commander Sarek Voss of the Dravon as a full film figure.
 *
 * Kopf (Panzerhelm, Atemmaske, Augenstreifen mit Narbe), Brust mit Taschen und Goldpaspeln, Stehkragen und die
 * Schulterstuecke aus Stahlschuppen sind die Heldenbueste des Spiels (leaderDravon.ts, unveraendert, nach Teilen
 * getrennt). Darunter neu: der schwere Uniformmantel (Rumpf bis zum Koppel, der lange Schoss als Tuch, vorn geschlitzt),
 * breites schwarzes Koppel mit dem Schloss der Blockfaust, Pistolentasche und Patronentaschen, weite Hose mit Goldbiese,
 * Kniekacheln aus Stahl, hohe Stiefel mit Schnallenriemen und Stahlkappe, schwarze Handschuhe mit Knoechelschutz und der
 * Kommandostab in der Rechten. Schwerer Mann: breite Taille, kraeftige Glieder. Posen in fv/poses_leaders.py.
 * Head (armoured helmet, breathing mask, eye strip with the scar), chest with pockets and gold piping, standing collar
 * and the shoulder pieces of steel scales are the game's hero bust (leaderDravon.ts, unchanged, split into pieces).
 * New below: the heavy uniform coat (trunk down to the belt, the long skirt as cloth, slit at the front), a wide black
 * belt with the block fist buckle, pistol holster and ammunition pouches, wide trousers with a gold stripe, steel knee
 * cops, tall boots with buckled straps and a steel toe cap, black gloves with knuckle guards and the command baton in
 * the right hand. A heavy man: broad waist, strong limbs. Poses are in fv/poses_leaders.py.
 */
import * as THREE from 'three';
import { mix, rng, shade } from '../../../src/render/models/kit';
import { look, mat } from '../../../src/render/models/look';
import { arc, rrect, spline, type Cell, type Pen, type Pt } from '../../../src/render/models/inked/atlas';
import { paintEmblem } from '../../../src/render/models/inked/emblem';
import { dravon } from '../../../src/render/models/inked/leaderDravon';
import { sheet, stud, type TorsoSpec } from '../../../src/render/models/inked/leaderKit';
import { fold, GOLD, GOLD_DARK, GOLD_LIGHT, goldDisc, lineScale, moodArt, type MoodArt } from '../../../src/render/models/inked/leaderPaint';
import { UvBuilder, type AtlasLayout } from '../../../src/render/models/inked/uvkit';
import { Skinner, type Rig } from './figureKit';
import { arms, belt, boots, floorY, hands, HERO, humanRig, legs, trunk, trunkAt, trunkPoint, type Human, type HumanProp, type TrunkRow } from './figureHuman';
import { finish } from './figureKorvat';
import { addKeepingFx, atlasOnlyModel, Bust, defineHeadAtlas, drape, heroAtlas, paintBootFootBase, paintBootShaftBase, paintDrapeFolds, paintFingerBase, paintGloveBase, paintLegBase, paintSleeveBase, plate, pouch, rod, rowsBetween, noFade, scaled, tiny, type BustPiece } from './figureLead';

const L = look('dravon');
/** Oberkoerper der Bueste (Abschrift von T in leaderDravon.ts) / the bust's torso (copy of T in leaderDravon.ts) */
const T: TorsoSpec = { w: 0.45, d: 0.22, h: 0.355, slope: 0.075, neckR: 0.115, rise: 0.05, square: 0.32, z: -0.01, chest: 0.015 };
const E = 2 + T.square! * 4;
const COAT = shade(L.primary, 0.8);
const PANTS = shade(L.primary, 0.56);
const BLACK = mix(L.helmet, mat.darkMid, 0.45);
const LEATHER = mix(L.helmet, mat.darkMid, 0.7);
const EDGE = mix(mat.darkMid, mat.metal, 0.55);
const STEEL = mix(mat.metal, mat.darkMid, 0.6);
const BOOT = mix(mat.dark, mat.darkMid, 0.25);
const STRAP = mix(mat.dark, mat.darkMid, 0.85);
const LINING = mix(shade(L.primary, 0.42), mat.dark, 0.35);
/** schwerer Mann: die Masse der Heldenfigur, etwas laengere Beine fuer den Helm / a heavy man: the hero figure's sizes, slightly longer legs for the helmet */
const P: HumanProp = { ...HERO, thigh: 0.78, shin: 0.7 };
export const FLOOR = floorY(P);

const HEM = -0.64;
const ROWS: TrunkRow[] = [
  [0, T.w * 0.86, T.d * 0.92, -0.01, E], [-0.08, 0.385, 0.21, -0.01, 3.1], [-0.16, 0.376, 0.216, -0.01, 3], [-0.22, 0.37, 0.218, -0.01, 2.9], [-0.3, 0.376, 0.222, -0.01, 2.8],
  [-0.42, 0.392, 0.23, -0.01, 2.7], [-0.54, 0.405, 0.236, -0.01, 2.6], [HEM, 0.41, 0.24, -0.01, 2.6],
];
const BELT_Y: [number, number] = [-0.27, -0.185];
const TUNIC_END = -0.275;
/** Mantelschoss: vom Koppel bis zur halben Wade / coat skirt: from the belt to mid calf */
const COAT_Y = { top: -0.215, hem: -1.5 };
const COAT_FOLDS = 9;

const HEAD_CELLS = new Set(['face', 'helmet', 'ridge', 'mask', 'earcup', 'filter', 'badge']);
const TORSO_CELLS = new Set(['chest', 'back', 'side', 'top', 'neck', 'collar', 'plate', 'plateGold', 'button']);
function rule(p: BustPiece): string {
  if (p.has(...HEAD_CELLS)) return 'head';
  if (p.has('neck')) return 'neck';
  if (p.has('collar')) return 'collar';
  if (p.has('plate', 'plateGold')) return p.c.x > 0 ? 'epL' : 'epR';
  if (p.has('chest', 'back', 'side', 'top', 'button')) return 'chest';
  return p.c.y > 0.5 ? 'head' : 'chest';
}

// ---------- Zeichnung / drawing ----------

/** Mantel unter dem Brustkorb bis unter das Koppel: s rundum (0.5 = vorn), t von y = 0 bis TUNIC_END / coat below the rib cage to below the belt */
function paintTunic(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.6), u1 = W / 2.64;
  const ty = (y: number) => (y / TUNIC_END) * H;
  // die Leiste der Bueste laeuft weiter: zwei Goldpaspeln mit der Naht dazwischen / the bust's placket runs on: two gold pipings with the seam between
  for (const s of [-1, 1]) p.band([[W * 0.5 + s * u1 * 0.013, -3], [W * 0.5 + s * u1 * 0.013, H + 3]], u1 * 0.011, GOLD, lw(1.2));
  p.line([[W * 0.5, 0], [W * 0.5, H]], lw(1.2), { taper: 0, wobble: 0.2 });
  for (const y of [-0.035, -0.125]) for (const s of [-1, 1]) p.dab(W * 0.5 + (s * 0.05 + 0.006) * u1, ty(y - 0.008), u1 * 0.02, 0.66, 0.9);
  // die Paspeln von der Schulter laufen an den Vorderkanten zum Koppel / the pipings from the shoulders run down the front edges to the belt
  for (const x of [0.345, 0.655]) p.band(spline([[W * x, -3], [W * x + (x < 0.5 ? 2 : -2), H * 0.5], [W * x, H + 3]], 4), u1 * 0.009, GOLD, lw(1.1));
  for (const x of [0.25, 0.75]) p.line(spline([[W * x, 2], [W * x + 2, H * 0.5], [W * x, H - 2]], 4), lw(1.4), { taper: 0.1, wobble: 0.4 });
  p.line([[W * 0.004, 0], [W * 0.004, H]], lw(1.6), { taper: 0 });
  // Formschatten unter der Brust, Falten ueber dem Koppel / form shade below the chest, folds above the belt
  for (const s of [-1, 1]) p.shade(spline([[W * (0.5 + s * 0.12), 0], [W * (0.5 + s * 0.13), ty(-0.1)], [W * (0.5 + s * 0.122), ty(-0.185)]], 4).concat([[W * (0.5 + s * 0.2), ty(-0.185)], [W * (0.5 + s * 0.2), 0]]), 0.84, 0.9);
  const R = rng(41);
  for (let i = 0; i < 13; i++) {
    const x = W * (0.03 + 0.94 * (i / 12)) + (R() - 0.5) * 10;
    if (Math.abs(x - W * 0.5) < 30 || Math.abs(x - W * 0.345) < 9 || Math.abs(x - W * 0.655) < 9) continue;
    fold(p, spline([[x, ty(-0.06)], [x + (R() - 0.5) * 5, ty(-0.12)], [x + (R() - 0.5) * 4, ty(-0.18)]], 4), lw(1.1), 4, 0.8, i % 2 ? 1 : -1);
  }
  p.shade([[0, ty(-0.255)], [W, ty(-0.255)], [W, H], [0, H]], 0.72, 0.9);
  p.scratches(0, 0, W, H * 0.6, 5, 311, 16);
}
/** Hose um das Becken (unter dem Mantelschoss): Schlitz, Tascheneingriffe, Falten zum Schritt / trousers around the pelvis (below the coat skirt): fly, pocket openings, folds towards the crotch */
function paintPelvis(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.6);
  p.shade([[0, 0], [W, 0], [W, H * 0.24], [0, H * 0.2]], 0.7, 0.9);
  p.line(spline([[W * 0.5, 0], [W * 0.5 + 2, H * 0.5], [W * 0.5, H]], 4), lw(1.4), { taper: 0.05, wobble: 0.3 });
  p.stitch([[W * 0.515, H * 0.1], [W * 0.515, H * 0.62], [W * 0.5, H * 0.7]], 3, 2.6, 0.9, 0.6);
  for (const s of [-1, 1]) {
    p.line(spline([[W * (0.5 + s * 0.11), H * 0.16], [W * (0.5 + s * 0.14), H * 0.34], [W * (0.5 + s * 0.2), H * 0.44]], 4), lw(1.3), { taper: 0.2, wobble: 0.3 });
    for (let i = 0; i < 3; i++) fold(p, spline([[W * (0.5 + s * 0.02), H * (0.72 + 0.07 * i)], [W * (0.5 + s * 0.07), H * (0.62 + 0.07 * i)], [W * (0.5 + s * (0.13 + 0.02 * i)), H * (0.56 + 0.07 * i)]], 4), lw(1.1), 4 * s, 0.8);
  }
  for (const x of [0.25, 0.75]) p.line([[W * x, 0], [W * x, H]], lw(1.2), { taper: 0.1, wobble: 0.4 });
}
/** Koppel: schwarzes Leder, helle Steppnaht, Schlaufen / belt: black leather, light stitching, keepers */
function paintBelt(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.6);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.25, 0.8);
  for (const y of [0.18, 0.82]) p.mark([[0, H * y], [W, H * y]], lw(1), EDGE, 0.7, { taper: 0 });
  p.fill([[0, H * 0.36], [W, H * 0.36], [W, H * 0.48], [0, H * 0.48]], mat.white, 0.13);
  for (const x of [0.4, 0.6, 0.27, 0.73, 0.12, 0.88]) { p.mark([[W * x, 1], [W * x, H - 1]], lw(1.4), EDGE, 0.8, { taper: 0 }); p.line([[W * x + lw(1.4), 1], [W * x + lw(1.4), H - 1]], lw(1)); }
  // Oesen hinten / eyelets at the back
  for (const x of [0.03, 0.06, 0.94, 0.97]) goldDisc(p, W * x, H * 0.5, H * 0.1, lw(0.8));
}
/** Koppelschloss: Goldplatte mit der Blockfaust / belt buckle: gold plate with the block fist */
function paintBuckle(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.16);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.15, 0.78);
  p.line(rrect(3, 3, W - 6, H - 6, 5), lw(1.4), { closed: true, wobble: 0.1 });
  p.fill(arc(W / 2, H / 2, H * 0.36, H * 0.36, 0, Math.PI * 2, 22), GOLD_LIGHT, 0.85);
  p.line(arc(W / 2, H / 2, H * 0.36, H * 0.36, 0, Math.PI * 2, 22), lw(1.1), { closed: true, wobble: 0.1 });
  paintEmblem(p, 'dravon', W / 2, H / 2, H * 0.25, BLACK, 0);
  for (const x of [0.09, 0.91]) for (const y of [0.2, 0.8]) p.dot(W * x, H * y, lw(1.2));
}
/** Aermel: Falten, drei goldene Winkel am Oberarm / sleeve: folds, three gold chevrons on the upper arm */
function paintSleeve(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.0);
  paintSleeveBase(p);
  for (let i = 0; i < 3; i++) {
    const x = W * (0.2 + i * 0.038);
    p.band([[x + W * 0.03, H * 0.38], [x, H * 0.5], [x + W * 0.03, H * 0.62]], W * 0.011, GOLD, lw(1));
  }
  p.scratches(W * 0.4, H * 0.3, W * 0.5, H * 0.4, 3, 97, 14);
}
/** Aufschlag: zwei Goldpaspeln, Stahlknopf aussen / cuff: two gold pipings, a steel button on the outside */
function paintCuff(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.14);
  p.gradient(0, 0, W, H, [0, 0], [W, 0], 1.0, 0.86);
  p.band([[W * 0.14, -4], [W * 0.14, H + 4]], W * 0.1, GOLD, lw(1.2));
  p.band([[W * 0.34, -4], [W * 0.34, H + 4]], W * 0.055, GOLD, lw(1));
  for (const y of [0.44, 0.56]) { p.spot(W * 0.68, H * y, W * 0.075, STEEL); p.line(arc(W * 0.68, H * y, W * 0.075, W * 0.075, 0, Math.PI * 2, 12), lw(0.9), { closed: true }); p.spot(W * 0.66, H * y - W * 0.02, W * 0.022, mat.white, 0.7); }
  p.line([[W - 2, 0], [W - 2, H]], lw(1.5), { taper: 0 });
}
/** Handschuh: schwarzes Leder, helle Naehte, Stahlschienen ueber den Knoecheln / glove: black leather, light seams, steel bars over the knuckles */
function paintGlove(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.22);
  paintGloveBase(p, { line: EDGE, tone: 0.8 });
  for (const y of [0.34, 0.45, 0.56, 0.66]) {
    const r = rrect(W * 0.8, H * (y - 0.04), W * 0.15, H * 0.08, 3);
    p.fill(r, STEEL);
    p.line(r, lw(1), { closed: true, wobble: 0.1 });
    p.fill([[W * 0.82, H * (y - 0.03)], [W * 0.9, H * (y - 0.03)], [W * 0.9, H * (y - 0.012)], [W * 0.82, H * (y - 0.012)]], mat.white, 0.35);
  }
  // Riemen am Handgelenk mit Goldschnalle / wrist strap with a gold buckle
  p.mark([[W * 0.36, 0], [W * 0.36, H]], lw(3.4), EDGE, 0.55, { taper: 0 });
  goldDisc(p, W * 0.36, H * 0.5, W * 0.04, lw(0.9));
  p.fill(spline([[W * 0.5, H * 0.4], [W * 0.66, H * 0.38], [W * 0.7, H * 0.44], [W * 0.52, H * 0.46]], 3, true), mat.white, 0.16);
}
function paintFinger(p: Pen): void {
  paintFingerBase(p, { line: EDGE, tone: 0.8 });
  p.fill([[p.w * 0.1, p.h * 0.42], [p.w * 0.4, p.h * 0.42], [p.w * 0.4, p.h * 0.5], [p.w * 0.1, p.h * 0.5]], mat.white, 0.14);
}
/** Hose: Goldbiese, Falten der weiten Hose / trousers: gold stripe, folds of the wide trousers */
function paintTrousers(p: Pen): void {
  paintLegBase(p, { stripe: GOLD, stripeW: 0.034, seed: 23 });
  p.scratches(p.w * 0.2, 0, p.w * 0.5, p.h, 4, 51, 14);
}
/** Kniekachel: Stahlplatte mit Grat, Nieten, Goldrand unten / knee cop: steel plate with a ridge, rivets, a gold rim below */
function paintKnee(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.2);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.1, 0.8);
  p.fill([[0, H * 0.84], [W, H * 0.84], [W, H], [0, H]], GOLD);
  p.line([[-2, H * 0.84], [W + 2, H * 0.84]], lw(1.1), { taper: 0 });
  p.mark(rrect(4, 4, W - 8, H - 8, 5), lw(1), EDGE, 0.8, { closed: true, wobble: 0.1 });
  p.line(spline([[W * 0.5, H * 0.06], [W * 0.52, H * 0.45], [W * 0.5, H * 0.82]], 4), lw(1.2), { taper: 0.3, wobble: 0.2 });
  p.shade([[W * 0.5, H * 0.06], [W * 0.62, H * 0.1], [W * 0.62, H * 0.8], [W * 0.5, H * 0.82]], 0.84, 0.8);
  for (const x of [0.16, 0.84]) for (const y of [0.18, 0.66]) p.rivet(W * x, H * y, lw(1.7));
  p.fill([[W * 0.14, H * 0.3], [W * 0.38, H * 0.26], [W * 0.36, H * 0.44], [W * 0.14, H * 0.5]], mat.white, 0.18);
}
/** Stiefelschaft: mattes Leder, zwei Schnallenriemen, Naht / boot shaft: dull leather, two buckled straps, seam */
function paintBootShaft(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.6);
  paintBootShaftBase(p, { cuff: STRAP, cuffW: 0.07, shine: 0.55 });
  for (const x of [0.2, 0.62]) {
    p.fill([[W * x, 0], [W * (x + 0.075), 0], [W * (x + 0.075), H], [W * x, H]], STRAP);
    p.line([[W * x, 0], [W * x, H]], lw(1.1), { taper: 0 });
    p.line([[W * (x + 0.075), 0], [W * (x + 0.075), H]], lw(1.1), { taper: 0 });
    // Schnalle aussen vorn / buckle at the outer front
    const b = rrect(W * (x - 0.008), H * 0.56, W * 0.09, H * 0.085, 2);
    p.fill(b, GOLD);
    p.line(b, lw(1), { closed: true, wobble: 0.1 });
    p.line([[W * (x + 0.037), H * 0.565], [W * (x + 0.037), H * 0.64]], lw(0.9));
  }
}
/** Stiefelfuss: Stahlkappe, grobe Naht / boot foot: steel toe cap, coarse seam */
function paintBootFoot(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.4);
  paintBootFootBase(p, { shine: 0.6, cap: STEEL });
  p.fill(spline([[W * 0.76, H * 0.4], [W * 0.9, H * 0.42], [W * 0.9, H * 0.48], [W * 0.76, H * 0.47]], 3, true), mat.white, 0.4);
  for (const y of [0.3, 0.7]) p.rivet(W * 0.73, H * y, lw(1.5));
}
/** Pistolentasche: Klappe mit Goldknopf, helle Naht / holster: flap with a gold stud, light seam */
function paintHolster(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.34);
  // s entlang (oben -> unten), t rundum (0.5 = aussen) / s along (top -> bottom), t around (0.5 = outside)
  p.gradient(0, 0, W, H, [0, 0], [W, 0], 1.2, 0.82);
  const flap: Pt[] = [[0, H * 0.24], [W * 0.34, H * 0.24], [W * 0.46, H * 0.5], [W * 0.34, H * 0.76], [0, H * 0.76]];
  p.shade(flap.map((q): Pt => [q[0] + 3, q[1] + 2]), 0.6, 0.9);
  p.shade(flap, 1.25, 0.9);
  p.mark(flap, lw(1.1), EDGE, 0.8, { wobble: 0.2 });
  p.line(flap.map((q): Pt => [q[0] + lw(1.1), q[1]]), lw(1), { wobble: 0.2 });
  goldDisc(p, W * 0.36, H * 0.5, W * 0.035, lw(0.9));
  p.mark([[W * 0.5, H * 0.3], [W * 0.95, H * 0.34]], lw(0.9), EDGE, 0.6, { taper: 0.1 });
  p.mark([[W * 0.5, H * 0.7], [W * 0.95, H * 0.66]], lw(0.9), EDGE, 0.6, { taper: 0.1 });
}

/** Mantelschoss aussen: s rundum (0 und 1 = Vorderkanten, 0.5 = hinten), t vom Koppel zum Saum / coat skirt outside: s around (0 and 1 = front edges, 0.5 = back), t from the belt to the hem */
function paintCoat(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 3.2);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.04, 0.84);
  p.shade([[0, 0], [W, 0], [W, H * 0.05], [0, H * 0.05]], 0.7, 0.9);
  paintDrapeFolds(p, COAT_FOLDS, { top: 0.14, tone: 0.78, width: 0.6, line: 1.4 });
  // Goldpaspel an beiden Vorderkanten und am Saum, darueber eine feine Linie / gold piping at both front edges and at the hem, a fine line above it
  for (const x of [5, W - 5]) p.band([[x, -4], [x, H + 4]], 7, GOLD, lw(1.2));
  for (const x of [15, W - 15]) p.line([[x, 4], [x, H - 16]], lw(0.9), { taper: 0.02, wobble: 0.3 });
  p.band([[-4, H - 8], [W + 4, H - 8]], 6, GOLD, lw(1.2));
  p.line([[14, H - 17], [W - 14, H - 17]], lw(0.9), { taper: 0.02, wobble: 0.3 });
  // Rueckenschlitz mit drei Goldknoepfen / back vent with three gold buttons
  p.line(spline([[W * 0.5, H * 0.3], [W * 0.5 + 2, H * 0.6], [W * 0.5, H - 10]], 4), lw(1.7), { taper: 0.05, wobble: 0.3 });
  p.shade([[W * 0.5, H * 0.3], [W * 0.515, H * 0.3], [W * 0.52, H - 10], [W * 0.5, H - 10]], 0.72, 0.9);
  for (const y of [0.34, 0.44, 0.54]) goldDisc(p, W * 0.488, H * y, 4.2, lw(1));
  // grosse Taschen mit Klappe und Goldknopf an beiden Hueften / large pockets with a flap and a gold button at both hips
  for (const x of [0.2, 0.8]) {
    const cx = W * x, y0 = H * 0.13, w = W * 0.052, h = H * 0.2;
    const body: Pt[] = [[cx - w, y0], [cx + w, y0], [cx + w, y0 + h], [cx - w, y0 + h]];
    p.shade(body, 0.93, 0.9);
    p.line(body, lw(1.4), { closed: true, wobble: 0.3 });
    p.stitch([[cx - w + 4, y0 + 5], [cx - w + 4, y0 + h - 4], [cx + w - 4, y0 + h - 4], [cx + w - 4, y0 + 5]], 4, 3.2, 1, 0.62);
    const flap: Pt[] = [[cx - w - 3, y0 - 2], [cx + w + 3, y0 - 2], [cx + w + 3, y0 + h * 0.3], [cx, y0 + h * 0.42], [cx - w - 3, y0 + h * 0.3]];
    p.shade(flap.map((q): Pt => [q[0] + 2, q[1] + 4]), 0.66, 0.9);
    p.shade(flap, 1.1, 0.9);
    p.line(flap, lw(1.5), { closed: true, wobble: 0.3 });
    goldDisc(p, cx, y0 + h * 0.27, 4.4, lw(1));
  }
  // Naesse: schmale Glanzstreifen auf den Faltenruecken, Spritzer am Saum / wet: narrow shine streaks on the fold ridges, splashes at the hem
  for (let j = 0; j < COAT_FOLDS; j++) {
    const x = W * ((j + 0.3) / COAT_FOLDS);
    p.fill(spline([[x, H * 0.36], [x + 5, H * 0.5], [x + 4, H * 0.74], [x - 2, H * 0.6]], 4, true), mat.white, 0.1);
  }
  p.splatter(0, H * 0.84, W, H * 0.13, 70, shade(L.primary, 0.42), 17, { size: 2.4, alpha: 0.8 });
}
/** Mantelschoss innen: dunkles Futter, Falten / coat skirt inside: dark lining, folds */
function paintCoatIn(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 3.2);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 0.8, 1.05);
  paintDrapeFolds(p, COAT_FOLDS, { phase: 0.25, side: -1, top: 0.16, tone: 0.74, width: 0.6, line: 1.2 });
  for (const x of [5, W - 5]) p.band([[x, -4], [x, H + 4]], 6, shade(COAT, 0.8), lw(1.1));
  p.band([[-4, H - 6], [W + 4, H - 6]], 6, shade(COAT, 0.8), lw(1.1));
}

/** Rueckenzelle der Bueste, ergaenzt: die Blockfaust im Strahlenkranz in Gold gestickt, Mittelnaht / the bust's back cell, extended: the block fist in a ring of rays embroidered in gold, centre seam */
function paintBackExtra(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.9), cx = W / 2, cy = H * 0.5, r = H * 0.25;
  p.line(spline([[cx, H * 0.16], [cx + 1, H * 0.6], [cx, H]], 4), lw(1.2), { taper: 0.2, wobble: 0.4 });
  for (const s of [-1, 1]) p.line(spline([[cx + s * W * 0.37, H * 0.3], [cx + s * W * 0.41, H * 0.62], [cx + s * W * 0.43, H]], 4), lw(1.3), { taper: 0.2, wobble: 0.4 });
  for (let i = 0; i < 20; i++) {
    const a = (i / 20) * Math.PI * 2, r0 = r * 1.32, r1 = r * (i % 2 ? 1.62 : 1.9);
    p.mark([[cx + Math.cos(a) * r0, cy + Math.sin(a) * r0], [cx + Math.cos(a) * r1, cy + Math.sin(a) * r1]], lw(2.6), GOLD, 1, { taper: 0.45 });
  }
  p.spot(cx, cy, r * 1.18, GOLD);
  p.line(arc(cx, cy, r * 1.18, r * 1.18, 0, Math.PI * 2, 28), lw(1.2), { closed: true, wobble: 0.1 });
  p.spot(cx, cy, r * 0.98, COAT);
  p.line(arc(cx, cy, r * 0.98, r * 0.98, 0, Math.PI * 2, 28), lw(1), { closed: true, wobble: 0.1 });
  paintEmblem(p, 'dravon', cx, cy, r * 0.66, GOLD, lw(0.9));
}

/** Zellen des Koerpers: die der Bueste (Kopfzellen winzig) und das Kostuem / cells of the body: the bust's (head cells tiny) and the costume */
function bodyCells(m: MoodArt): Cell[] {
  const fix = noFade(['chest', 'back', 'side'], { back: paintBackExtra });
  const K = 1.4;
  return [
    ...dravon.cells(m).map((c) => (HEAD_CELLS.has(c.name) ? tiny(c) : c.name === 'back' ? scaled(fix(c), 1.5) : fix(c))),
    ...([
      { name: 'tunic', w: 472, h: 80, paint: paintTunic },
      { name: 'belt', w: 352, h: 28, paint: paintBelt },
      { name: 'buckle', w: 64, h: 44, paint: paintBuckle },
      { name: 'sleeve', w: 304, h: 144, paint: paintSleeve },
      { name: 'cuff', w: 48, h: 144, paint: paintCuff },
      { name: 'glove', w: 96, h: 112, paint: paintGlove },
      { name: 'finger', w: 64, h: 32, paint: paintFinger },
      { name: 'trousers', w: 296, h: 160, paint: paintTrousers },
      { name: 'knee', w: 72, h: 80, paint: paintKnee },
      { name: 'bootShaft', w: 208, h: 144, paint: paintBootShaft },
      { name: 'bootFoot', w: 144, h: 112, paint: paintBootFoot },
      { name: 'holster', w: 112, h: 72, paint: paintHolster },
    ] as Cell[]).map((c) => scaled(c, K)),
    { name: 'pelvis', w: 320, h: 88, paint: paintPelvis },
  ];
}
function coatCells(): Cell[] {
  return [
    { name: 'coat', w: 992, h: 448, paint: paintCoat },
    { name: 'coatIn', w: 992, h: 336, paint: paintCoatIn },
  ];
}

// ---------- Mimik / expressions ----------

const NEUTRAL = moodArt('neutral', dravon.side ?? 1);
export const FACES: Record<string, MoodArt> = {
  neutral: NEUTRAL,
  // Akt VI (F01): der Befehl im Zorn, die Zeichnung der Bueste in der Stimmung 'angry' (Brauen tief, Zornesfalten, Mund offen)
  // act VI (F01): the order given in anger, the bust's drawing in the 'angry' mood (brows low, frown lines, mouth open)
  order: moodArt('angry', dravon.side ?? 1),
  // verengte Augen: Lider halb zu, Brauen innen tief / narrowed eyes: lids half closed, brows low inside
  narrow: { ...NEUTRAL, browIn: () => -0.06, browOut: () => 0.02, upper: () => 0.24, lower: () => 0.26, iris: 0.96, frown: 0.95, forehead: 0.5 },
  narrowhalf: { ...NEUTRAL, browIn: () => -0.03, browOut: () => 0.01, upper: () => 0.12, lower: () => 0.13, iris: 0.98, frown: 0.6, forehead: 0.42 },
  blink: { ...NEUTRAL, upper: () => 0.62, lower: () => 0.28, browIn: () => -0.012, browOut: () => -0.008 },
};
export const headAtlas = (face: string): string => (face === 'neutral' ? 'fig-dravon-head' : `fig-dravon-head-${face}`);
const BODY_ATLAS = 'fig-dravon-body', COAT_ATLAS = 'fig-dravon-coat';
const defineHead = (face: string): AtlasLayout => defineHeadAtlas(headAtlas(face), dravon.cells(FACES[face]), TORSO_CELLS);

// ---------- Aufbau / build ----------

function body(H: Human, A: AtlasLayout): void {
  const { b, sk, rig } = H;
  const bust = new Bust(dravon, A, NEUTRAL, rule);
  const spine = sk.chain(['root', 'spine', 'chest'], 0.07);
  sk.part(spine, () => addKeepingFx(b, bust.part('chest')));
  sk.part('chest', () => addKeepingFx(b, bust.part('collar')));
  sk.part(sk.chain(['chest', 'neck', 'head'], [0.05, 0.045, 0.05]), () => addKeepingFx(b, bust.part('neck')));
  sk.part('clavL', () => addKeepingFx(b, bust.part('epL')));
  sk.part('clavR', () => addKeepingFx(b, bust.part('epR')));

  trunk(H, { region: A.get('tunic'), color: COAT, rows: rowsBetween(ROWS, 0, TUNIC_END), beltY: -9 });
  trunk(H, { region: A.get('pelvis'), color: PANTS, rows: rowsBetween(ROWS, -0.24, HEM), beltY: BELT_Y[0], follow: 0.6 });
  belt(H, ROWS, BELT_Y[0], BELT_Y[1], A.get('belt'), LEATHER, 0.026, 0.3);
  sk.part(spine, () => {
    // Koppelschloss, zwei weitere Knopfpaare der Leiste / belt buckle, two more button pairs of the placket
    const q = trunkAt(ROWS, 0, (BELT_Y[0] + BELT_Y[1]) / 2);
    b.add(sheet((u, v) => new THREE.Vector3((u - 0.5) * 0.16, BELT_Y[0] - 0.012 + v * (BELT_Y[1] - BELT_Y[0] + 0.024), q.p.z + 0.036 + 0.008 * Math.sin(Math.PI * u)),
      { nu: 6, nv: 3, region: A.get('buckle'), back: A.get('blank'), thick: 0.014, color: GOLD, backColor: GOLD_DARK, flip: true }), null, { gloss: 0.7, crease: 1 });
    for (const y of [-0.035, -0.125]) for (const x of [-0.05, 0.05]) { const s = trunkAt(ROWS, x, y); stud(b, A, s.p, s.n, 0.012, 0.006, 'button', GOLD); }
  });
  // Pistolentasche rechts vorn, zwei Patronentaschen links vorn (am Koppel, ueber dem Mantel) / holster at the right front, two ammunition pouches at the left front (on the belt, above the coat)
  sk.part('root', () => {
    const at = (a: number, y: number, lift: number) => { const q = trunkPoint(ROWS, a, y); const r = Math.hypot(q.x, q.z + 0.01) || 1; return new THREE.Vector3(q.x * (1 + lift / r), y, (q.z + 0.01) * (1 + lift / r) - 0.01); };
    const aR = Math.PI * 0.74, n = new THREE.Vector3(Math.cos(aR), 0, Math.sin(aR));
    b.add(pouch(at(aR, -0.2, 0.05), at(aR, -0.5, 0.075), 0.062, 0.036, n, A.get('holster'), LEATHER), null, { crease: 0.9, gloss: 0.3 });
    // Pistolengriff ragt oben heraus / the pistol grip sticks out at the top
    b.add(rod(at(aR, -0.215, 0.055), at(aR, -0.1, 0.075).add(new THREE.Vector3(0, 0, -0.045)), (_d, t) => 0.024 - 0.004 * t, A.get('blank'), BLACK, { flat: 0.55, out: n, cap1: 0.015 }), null, { crease: 0.9, gloss: 0.3 });
    for (const a of [Math.PI * 0.2, Math.PI * 0.3]) {
      const m = new THREE.Vector3(Math.cos(a), 0, Math.sin(a));
      b.add(pouch(at(a, -0.19, 0.04), at(a, -0.33, 0.045), 0.05, 0.03, m, A.get('blank'), LEATHER), null, { crease: 0.9, gloss: 0.3 });
      stud(b, A, at(a, -0.275, 0.078), m, 0.011, 0.005, 'button', GOLD);
    }
  });

  legs(H, { trouser: A.get('trousers'), color: PANTS, flare: 0.55, bulk: 1.05 });
  boots(H, { shaft: A.get('bootShaft'), foot: A.get('bootFoot'), color: BOOT, soleColor: shade(BOOT, 0.5), gloss: 0.35, sole: 1.7 });
  // Kniekacheln: am Unterschenkel, decken die Kniescheibe / knee cops: on the lower leg, covering the kneecap
  for (const [S, s] of [['L', 1], ['R', -1]] as [string, number][]) {
    sk.part(`knee${S}`, () => {
      const c = rig.point(`knee${S}`, [0, -0.015, 0.118]), n = rig.dir(`knee${S}`, [0, 0.05, 1]), up = rig.dir(`knee${S}`, [0, 1, 0]);
      // Stufe H1: dunkler Stahl, schmaler und unten spitz: im Mantelschlitz stand sonst ein graues Kaestchen
      // stage H1: dark steel, narrower and pointed below: otherwise a grey box stood in the coat opening
      b.add(plate(c, n, up, 0.165, 0.2, 0.105, { region: A.get('knee'), back: A.get('blank'), color: shade(mix(STEEL, BOOT, 0.55), 0.8), thick: 0.016, bulge: 0.024, point: 0.62 }), null, { crease: 1, gloss: 0.5 });
      void s;
    });
  }
  arms(H, { sleeve: A.get('sleeve'), cuff: A.get('cuff'), color: COAT, cuffColor: COAT, bulk: 1.05, cuffLen: 0.13 });
  hands(H, { back: A.get('glove'), finger: A.get('finger'), color: LEATHER });
  // Kommandostab in der rechten Faust (Griffachse = z der Hand) / command baton in the right fist (grip axis = the hand's z)
  sk.part('handR', () => {
    const at = (z: number) => rig.point('handR', [0.045 * P.hand, -0.108 * P.hand, 0.01 + z]);
    const out = rig.dir('handR', [1, 0, 0]);
    b.add(rod(at(-0.2), at(0.46), 0.017, A.get('blank'), BLACK, { out, seg: 12, step: 0.05 }), null, { crease: 0.8, gloss: 0.4 });
    for (const [z0, z1, r] of [[-0.235, -0.19, 0.024], [0.44, 0.5, 0.026], [0.09, 0.105, 0.021]] as [number, number, number][]) b.add(rod(at(z0), at(z1), r, A.get('blank'), GOLD, { out, seg: 12, step: 0.02, cap0: 0.008, cap1: 0.008 }), null, { crease: 0.8, gloss: 0.7 });
  });
}

/** Mantelschoss: Tuch vom Koppel bis zur Wade, vorn geschlitzt / coat skirt: cloth from the belt to the calf, slit at the front */
function coat(H: Human, A: AtlasLayout): void {
  const g = 0.07;
  drape(H, {
    top: (a) => { const q = trunkPoint(ROWS, a, COAT_Y.top); const r = Math.hypot(q.x, q.z + 0.01) || 1, k = 1 + 0.008 / r; return new THREE.Vector3(q.x * k, COAT_Y.top, (q.z + 0.01) * k - 0.01); },
    a0: Math.PI / 2 + g, a1: 2.5 * Math.PI - g, open: 0.2, yHem: COAT_Y.hem,
    spread: (v) => 0.004 + 0.215 * Math.pow(v, 1.05), folds: COAT_FOLDS, ripple: 0.036, kx: 1.12, kz: 1.0, back: 0.02, lift: 0.03,
    nu: 108, nv: 46, region: A.get('coat'), inner: A.get('coatIn'), thick: 0.016, color: COAT, innerColor: LINING, crease: 0.5,
    bone: 'root', clothTop: -0.34, power: 1.1, skin: H.sk.chain(['root', 'spine', 'chest'], 0.07),
  });
}

export type DravonPart = 'body' | 'head' | 'coat';
let RIG: Rig | null = null;
export function dravonRig(): Rig { return (RIG ??= humanRig(P)); }

/** Ein Teil der Figur nach dem Vertrag der gezeichneten Einheiten / one piece of the figure following the inked units' contract */
export function buildDravon(part: DravonPart): THREE.BufferGeometry {
  const id = part === 'body' ? BODY_ATLAS : part === 'coat' ? COAT_ATLAS : headAtlas('neutral');
  const A = part === 'head' ? defineHead('neutral') : heroAtlas(id, part === 'body' ? () => bodyCells(NEUTRAL) : coatCells);
  const rig = dravonRig();
  const b = new UvBuilder(A.get('blank')), sk = new Skinner(b, rig);
  const H: Human = { b, sk, rig, P };
  if (part === 'body') body(H, A);
  else if (part === 'head') sk.part('head', () => addKeepingFx(b, new Bust(dravon, A, NEUTRAL, rule).part('head')));
  else coat(H, A);
  return finish(b, sk, id, part === 'head' ? 'head' : 'root', { faction: 'dravon', part, floor: FLOOR, faces: Object.keys(FACES).map(headAtlas) });
}
export const dravonFaceAtlas = (face: string): THREE.BufferGeometry => atlasOnlyModel(headAtlas(face), defineHead(face));
