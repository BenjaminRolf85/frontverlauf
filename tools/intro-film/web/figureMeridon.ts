/**
 * Nur Filmexport (Anime-Schnitt, Stufe B1): Admiralin Coralie Nerezza der Meridon als ganze Filmfigur.
 * Film export only (anime cut, stage B1): Admiral Coralie Nerezza of the Meridon as a full film figure.
 *
 * Kopf (breiter Hut mit Messingbrille, Haar, Monokel, Ohrgehaenge), der hochgestellte Mantelkragen, Hemdkragen,
 * Halstuch, Schulterklappen, der Brustriemen mit dem Kompass-Medaillon und der Zopf sind die Heldenbueste des Spiels
 * (leaderMeridon.ts, unveraendert, nach Teilen getrennt). Darunter neu: der taillierte gruene Mantel mit Goldstickerei
 * und Messingknoepfen, breiter Lederguertel mit Kompass-Schloss, helle Kniehose, hohe Stulpenstiefel, weite
 * Aermelaufschlaege mit Borte, blosse Haende (Haut mit Knoecheln und Naegeln), das Messingfernrohr in der Linken und der
 * Entersaebel an der Huefte. Eigenes Teil aus Tuch: der weite Mantelschoss mit orangefarbenem Futter und die
 * Hutfedern. Die Goldmuenze ist ein eigenes kleines Modell. Schlanke Frau: schmale Taille, Hueften, lange Beine,
 * kleine Haende und Fuesse. Posen in fv/poses_leaders.py.
 * Head (wide hat with brass goggles, hair, monocle, earrings), the raised coat collar, shirt collar, neckerchief,
 * shoulder caps, the chest strap with the compass medallion and the braid are the game's hero bust
 * (leaderMeridon.ts, unchanged, split into pieces). New below: the fitted green coat with gold embroidery and brass
 * buttons, a wide leather belt with a compass buckle, light breeches, tall cuffed boots, wide sleeve cuffs with braid,
 * bare hands (skin with knuckles and nails), the brass telescope in the left hand and the cutlass at the hip. A piece
 * of cloth of its own: the wide coat skirt with an orange lining and the hat feathers. The gold coin is a small model
 * of its own. A slender woman: narrow waist, hips, long legs, small hands and feet. Poses are in fv/poses_leaders.py.
 */
import * as THREE from 'three';
import { mix, rng, shade } from '../../../src/render/models/kit';
import { look, mat } from '../../../src/render/models/look';
import { arc, rrect, spline, type Cell, type Pen, type Pt } from '../../../src/render/models/inked/atlas';
import { paintEmblem } from '../../../src/render/models/inked/emblem';
import { meridon } from '../../../src/render/models/inked/leaderMeridon';
import { sheet, stud, type TorsoSpec } from '../../../src/render/models/inked/leaderKit';
import { fold, goldDisc, leafBraid, lineScale, moodArt, type MoodArt } from '../../../src/render/models/inked/leaderPaint';
import { UvBuilder, type AtlasLayout } from '../../../src/render/models/inked/uvkit';
import { limb, Rig, Skinner, smooth } from './figureKit';
import { arms, belt, boots, floorY, hands, HERO, humanRig, legs, trunk, trunkAt, trunkPoint, type Human, type HumanProp, type TrunkRow } from './figureHuman';
import { finish } from './figureKorvat';
import { addKeepingFx, atlasOnlyModel, Bust, defineHeadAtlas, drape, heroAtlas, noFade, paintBootFootBase, paintBootShaftBase, paintDrapeFolds, paintLeatherBand, paintLegBase, paintSkinFinger, paintSkinHand, paintSleeveBase, rod, rowsBetween, scaled, tiny, trunkS, type BustPiece } from './figureLead';

const L = look('meridon');
/** Oberkoerper der Bueste (Abschrift von T in leaderMeridon.ts) / the bust's torso (copy of T in leaderMeridon.ts) */
const T: TorsoSpec = { w: 0.44, d: 0.21, h: 0.335, slope: 0.095, neckR: 0.1, rise: 0.055, square: 0.26, z: -0.01, chest: 0.024 };
const E = 2 + T.square! * 4;
const SKIN = shade(mix(mat.skin, mat.orange, 0.16), 1);
const GREEN = shade(mix(L.primary, mat.green, 0.5), 0.5);
const GREEN_LIGHT = shade(mix(L.primary, mat.green, 0.5), 0.72);
const BRASS = mix(mat.gold, mat.wood, 0.28);
const BRASS_DARK = shade(BRASS, 0.6);
const BRASS_LIGHT = mix(BRASS, mat.white, 0.55);
const LEATHER = mat.wood;
const LEATHER_DARK = shade(mat.wood, 0.7);
const BOOT = mix(mat.wood, mat.rust, 0.6);
const ORANGE = L.secondary;
const BREECH = mix(mat.paper, mat.sand, 0.3);
const LENS = mix(mat.blue, mat.glass, 0.45);

/** schlanke Frau: schmale Schultergelenke, schmale Hueften, lange Beine, kleine Haende / a slender woman: narrow shoulder joints, narrow hips, long legs, small hands */
const P: HumanProp = { ...HERO, hipX: 0.138, thigh: 0.79, shin: 0.7, shoulder: [0.316, 0.19, -0.012], clav: [0.09, 0.32, -0.012], upperArm: 0.47, foreArm: 0.41, hand: 0.88 };
export const FLOOR = floorY(P);

const HEM = -0.6;
const ROWS: TrunkRow[] = [
  [0, T.w * 0.86, T.d * 0.92, -0.01, E], [-0.08, 0.33, 0.183, -0.01, 2.9], [-0.16, 0.276, 0.166, -0.01, 2.7], [-0.225, 0.262, 0.162, -0.01, 2.6], [-0.3, 0.298, 0.184, -0.01, 2.6],
  [-0.4, 0.348, 0.21, -0.01, 2.6], [-0.5, 0.368, 0.22, -0.01, 2.6], [HEM, 0.374, 0.222, -0.01, 2.6],
];
const BELT_Y: [number, number] = [-0.27, -0.19];
const COAT_END = -0.28;
/** Mantelschoss: vom Guertel bis ans Knie / coat skirt: from the belt to the knee */
const SKIRT_Y = { top: -0.215, hem: -1.3 }, SKIRT_FOLDS = 9;

const HEAD_CELLS = new Set(['face', 'scalp', 'ear', 'brim', 'brimUnder', 'crown', 'lensBlue', 'lock']);
const TORSO_CELLS = new Set(['chest', 'back', 'side', 'top', 'neck', 'collar', 'collarIn', 'shirt', 'scarf', 'scarfDrape', 'medallion', 'strap', 'shoulder', 'braid', 'feather']);
function rule(p: BustPiece): string {
  if (p.has('feather')) return 'feather';
  if (p.has('braid')) return 'braid';
  if (p.has(...HEAD_CELLS)) return 'head';
  if (p.has('neck')) return 'neck';
  if (p.has('shoulder')) return p.c.x > 0 ? 'epL' : 'epR';
  if (p.has('chest', 'back', 'side', 'top', 'collar', 'collarIn', 'shirt', 'scarf', 'scarfDrape', 'medallion', 'strap')) return 'chest';
  return p.c.y > 0.5 ? 'head' : 'chest';
}

// ---------- Zeichnung / drawing ----------

/** Goldene Wellenborte entlang eines Wegs / golden wave braid along a path */
function waveBraid(p: Pen, a: Pt, b: Pt, n: number, amp: number, lw: (n: number) => number): void {
  const pts: Pt[] = [], dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy) || 1, nx = -dy / len, ny = dx / len;
  for (let i = 0; i <= n * 8; i++) { const t = i / (n * 8), w = Math.sin(t * n * Math.PI * 2) * amp; pts.push([a[0] + dx * t + nx * w, a[1] + dy * t + ny * w]); }
  p.mark(pts, lw(1.7), BRASS, 1, { taper: 0.02, wobble: 0.1 });
}

/** Mantel unter dem Brustkorb bis unter den Guertel (s rundum, 0.5 = vorn; t von y = 0 bis COAT_END): Hemdspitze, Vorderkanten mit Messingpaspel, Knoepfe, der Riemen laeuft zur linken Huefte / coat below the rib cage: tip of the shirt, front edges with brass piping, buttons, the strap runs on to the left hip */
function paintCoatBody(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.2);
  const ty = (y: number) => (y / COAT_END) * H;
  const X = (x: number, y: number) => W * trunkS(ROWS, x, y);
  // Hemd laeuft spitz aus, die Mantelkanten treffen sich / the shirt ends in a point, the coat edges meet
  p.fill([[X(-0.03, 0), 0], [X(0.03, 0), 0], [X(0.004, -0.07), ty(-0.07)]], mat.paper);
  p.line([[X(0, 0), 0], [X(0.003, -0.06), ty(-0.06)]], lw(1.1), { taper: 0.2 });
  for (const s of [-1, 1]) p.band(spline([[X(s * 0.032, 0), -2], [X(s * 0.016, -0.04), ty(-0.04)], [X(0.006, -0.075), ty(-0.075)]], 4), 3.4, BRASS, lw(1.1));
  p.band(spline([[X(0.006, -0.075), ty(-0.075)], [X(0.012, -0.16), ty(-0.16)], [X(0.014, -0.28), H + 3]], 4), 3.4, BRASS, lw(1.1));
  p.line(spline([[X(0.03, -0.085), ty(-0.085)], [X(0.036, -0.16), ty(-0.16)], [X(0.038, -0.28), H]], 4), lw(1), { taper: 0.05, wobble: 0.3 });
  for (const y of [-0.035, -0.125]) goldDisc(p, X(0.1, y), ty(y), 5, lw(1), BRASS);
  for (const y of [-0.125]) goldDisc(p, X(-0.085, y), ty(y), 5, lw(1), BRASS);
  // der Brustriemen laeuft weiter zur linken Huefte / the chest strap runs on to the left hip
  const strap: Pt[] = [[X(-0.09, 0), -3], [X(-0.05, 0), -3], [X(0.2, -0.25), ty(-0.25)], [X(0.16, -0.25), ty(-0.25)]];
  p.shade(strap.map((q): Pt => [q[0] + 4, q[1] + 4]), 0.64, 0.9);
  p.fill(strap, LEATHER);
  p.line(strap, lw(1.3), { closed: true, wobble: 0.2 });
  p.stitch([[X(-0.083, 0), 0], [X(0.167, -0.25), ty(-0.25)]], 4, 3.2, 1, 0.55);
  p.stitch([[X(-0.057, 0), 0], [X(0.193, -0.25), ty(-0.25)]], 4, 3.2, 1, 0.55);
  // Seitennaehte der Bueste, Taillenabnaeher, Falten zur Taille / the bust's side seams, waist darts, folds towards the waist
  for (const s of [-1, 1]) p.line(spline([[X(s * 0.33, 0), 0], [X(s * 0.24, -0.14), ty(-0.14)], [X(s * 0.215, -0.24), ty(-0.24)]], 4), lw(1.3), { taper: 0.1, wobble: 0.3 });
  for (const s of [-1, 1]) p.line(spline([[X(s * 0.17, -0.03), ty(-0.03)], [X(s * 0.14, -0.14), ty(-0.14)], [X(s * 0.135, -0.23), ty(-0.23)]], 4), lw(1), { taper: 0.3, wobble: 0.3 });
  for (const x of [0.004, 0.996]) p.line([[W * x, 0], [W * x, H]], lw(1.5), { taper: 0 });
  for (const x of [0.12, 0.88]) p.line(spline([[W * x, H * 0.08], [W * (x + (x < 0.5 ? 0.02 : -0.02)), H * 0.5], [W * x, H * 0.84]], 4), lw(1), { taper: 0.3, wobble: 0.3 });
  const R = rng(83);
  for (let i = 0; i < 10; i++) { const x = W * (0.05 + 0.9 * (i / 9)) + (R() - 0.5) * 8; if (Math.abs(x - W * 0.5) > 40) fold(p, spline([[x, ty(-0.12)], [x + (R() - 0.5) * 5, ty(-0.17)], [x, ty(-0.2)]], 4), lw(1.1), 4, 0.78, i % 2 ? 1 : -1); }
  for (const s of [-1, 1]) p.shade(spline([[W * (0.5 + s * 0.1), 0], [W * (0.5 + s * 0.105), ty(-0.08)], [W * (0.5 + s * 0.09), ty(-0.17)]], 4).concat([[W * (0.5 + s * 0.18), ty(-0.17)], [W * (0.5 + s * 0.18), 0]]), 0.84, 0.9);
  p.shade([[0, ty(-0.2)], [W, ty(-0.2)], [W, H], [0, H]], 0.74, 0.9);
}
/** Kniehose um das Becken / breeches around the pelvis */
function paintPelvis(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.2);
  p.shade([[0, 0], [W, 0], [W, H * 0.2], [0, H * 0.18]], 0.74, 0.9);
  p.line(spline([[W * 0.5, 0], [W * 0.5 + 2, H * 0.5], [W * 0.5, H]], 4), lw(1.3), { taper: 0.05, wobble: 0.3 });
  for (const s of [-1, 1]) {
    for (const y of [0.3, 0.42, 0.54]) goldDisc(p, W * (0.5 + s * 0.045), H * y, 3.4, lw(0.9), BRASS);
    p.line(spline([[W * (0.5 + s * 0.07), H * 0.2], [W * (0.5 + s * 0.075), H * 0.45], [W * (0.5 + s * 0.06), H * 0.66]], 4), lw(1.1), { taper: 0.1, wobble: 0.3 });
    for (let i = 0; i < 3; i++) fold(p, spline([[W * (0.5 + s * 0.02), H * (0.74 + 0.07 * i)], [W * (0.5 + s * 0.07), H * (0.64 + 0.07 * i)], [W * (0.5 + s * (0.13 + 0.02 * i)), H * (0.58 + 0.07 * i)]], 4), lw(1.1), 4 * s, 0.82);
  }
}
/** Guertelschloss: Messingscheibe mit der Kompassrose / belt buckle: brass disc with the compass rose */
function paintBuckle(p: Pen): void {
  const W = p.w, c = W / 2, lw = lineScale(W / 0.17);
  goldDisc(p, c, c, W * 0.48, lw(1.5), BRASS);
  p.spot(c, c, W * 0.37, BRASS_DARK);
  p.line(arc(c, c, W * 0.37, W * 0.37, 0, Math.PI * 2, 24), lw(1.2), { closed: true, wobble: 0.1 });
  paintEmblem(p, 'meridon', c, c, W * 0.33, BRASS_LIGHT, lw(1));
}
/** Aermel: Mantelgruen, Falten, Goldranke ueber dem Aufschlag / sleeve: coat green, folds, a gold vine above the cuff */
function paintSleeve(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.95);
  paintSleeveBase(p, { folds: 0.9 });
  leafBraid(p, spline([[W * 0.7, H * 0.44], [W * 0.78, H * 0.5], [W * 0.88, H * 0.47]], 5), 5, 10, 5.5, BRASS, lw(1), { spread: 0.62 });
}
/** Aufschlag: weit umgeschlagen, helleres Gruen, Messingborte, drei Knoepfe, Hemdruesche am Handgelenk / cuff: turned back wide, lighter green, brass braid, three buttons, a shirt frill at the wrist */
function paintCuff(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.19);
  p.gradient(0, 0, W, H, [0, 0], [W, 0], 0.9, 1.04);
  p.fill([[0, 0], [W * 0.07, 0], [W * 0.07, H], [0, H]], shade(GREEN, 0.7));
  p.band([[W * 0.13, -4], [W * 0.13, H + 4]], W * 0.08, BRASS, lw(1.2));
  waveBraid(p, [W * 0.27, 0], [W * 0.27, H], 7, W * 0.045, lw);
  for (const y of [0.4, 0.5, 0.6]) goldDisc(p, W * 0.52, H * y, W * 0.06, lw(1), BRASS);
  // Hemdruesche: heller Rand mit Faeltchen / shirt frill: a light rim with tiny pleats
  // (ruhige Zeichnung: weiche Schattenkeile der Faeltchen, nur wenige kurze Linien am Saum; viele lange Striche
  // flimmern in der Nahaufnahme) / (a calm drawing: soft shade wedges of the pleats, only a few short lines at the hem;
  // many long strokes shimmer in the close-up)
  p.fill([[W * 0.8, 0], [W, 0], [W, H], [W * 0.8, H]], mat.paper);
  for (let i = 0; i < 8; i++) { const y = (H * (i + 0.5)) / 8, h = H / 16; p.shade([[W * 0.83, y - h * 0.15], [W * 0.99, y - h * 0.9], [W * 0.99, y + h * 0.5]], 0.86, 0.9); }
  p.line([[W * 0.8, 0], [W * 0.8, H]], lw(1.2), { taper: 0, wobble: 0.2 });
  for (let i = 0; i < 4; i++) { const y = (H * (i + 0.5)) / 4; p.line([[W * 0.9, y], [W * 0.985, y + 2]], lw(0.6), { taper: 0.5 }); }
}
/** Kniehose: hell, Falten, Knopfleiste am Knie aussen / breeches: light, folds, a button row at the outer knee */
function paintBreeches(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.07);
  paintLegBase(p, { folds: 0.85, seed: 37, tone: 0.84 });
  for (const x of [0.8, 0.86, 0.92]) goldDisc(p, W * x, H * 0.5, 3.2, lw(0.9), BRASS);
}
/** Stiefelschaft: braunes Leder, Naht hinten, Glanz, Riemen mit Messingschnalle am Knoechel / boot shaft: brown leather, back seam, shine, a strap with a brass buckle at the ankle */
function paintBootShaft(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.6);
  paintBootShaftBase(p, { shine: 0.5 });
  p.fill([[W * 0.84, 0], [W * 0.915, 0], [W * 0.915, H], [W * 0.84, H]], shade(BOOT, 0.7));
  p.line([[W * 0.84, 0], [W * 0.84, H]], lw(1.1), { taper: 0 });
  p.line([[W * 0.915, 0], [W * 0.915, H]], lw(1.1), { taper: 0 });
  const b = rrect(W * 0.83, H * 0.56, W * 0.095, H * 0.09, 2);
  p.fill(b, BRASS);
  p.line(b, lw(1), { closed: true, wobble: 0.1 });
  p.stitch([[W * 0.05, H * 0.2], [W * 0.8, H * 0.2]], 3, 2.6, 0.9, 0.6);
  p.stitch([[W * 0.05, H * 0.3], [W * 0.8, H * 0.3]], 3, 2.6, 0.9, 0.6);
}
function paintBootFoot(p: Pen): void {
  const W = p.w, H = p.h;
  paintBootFootBase(p, { shine: 0.5, cap: shade(BOOT, 0.72) });
  p.stitch([[W * 0.3, H * 0.28], [W * 0.5, H * 0.25], [W * 0.62, H * 0.3]], 3, 2.6, 0.9, 0.6);
}
/** Stiefelstulpe (s rundum, t von oben nach unten): umgeschlagenes Leder, Naht, Messingknopf aussen / boot cuff: turned-down leather, seam, a brass button on the outside */
function paintBootCuff(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.7);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.12, 0.84);
  p.stitch([[0, H * 0.2], [W, H * 0.2]], 3, 2.6, 0.9, 0.6);
  p.stitch([[0, H * 0.84], [W, H * 0.84]], 3, 2.6, 0.9, 0.6);
  goldDisc(p, W * 0.5, H * 0.52, H * 0.14, lw(1), BRASS);
  for (const x of [0.2, 0.8]) p.line(spline([[W * x, H * 0.24], [W * x + 3, H * 0.5], [W * x, H * 0.8]], 3), lw(1), { taper: 0.3, wobble: 0.3 });
  p.fill([[W * 0.3, H * 0.34], [W * 0.44, H * 0.33], [W * 0.44, H * 0.4], [W * 0.3, H * 0.42]], mat.white, 0.3);
}
/** Fernrohr (s vom Okular zum Objektiv, t rundum): Messingzuege, Lederhuelle am Hauptrohr, Glanz / telescope (s eyepiece to objective, t around): brass draws, a leather sleeve on the main tube, shine */
function paintScope(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.62);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.1, 0.82);
  p.fill([[W * 0.52, 0], [W * 0.9, 0], [W * 0.9, H], [W * 0.52, H]], LEATHER_DARK);
  for (const x of [0.52, 0.9]) p.line([[W * x, 0], [W * x, H]], lw(1.2), { taper: 0 });
  p.stitch([[W * 0.54, H * 0.5], [W * 0.88, H * 0.5]], 3, 2.6, 0.9, 0.6);
  for (const x of [0.04, 0.24, 0.27, 0.49, 0.93, 0.985]) p.line([[W * x, 0], [W * x, H]], lw(1), { taper: 0 });
  for (const [x0, x1] of [[0.06, 0.22], [0.3, 0.47]]) p.fill([[W * x0, H * 0.3], [W * x1, H * 0.3], [W * x1, H * 0.38], [W * x0, H * 0.38]], mat.white, 0.5);
  p.fill([[W * 0.56, H * 0.3], [W * 0.86, H * 0.3], [W * 0.86, H * 0.36], [W * 0.56, H * 0.36]], mat.white, 0.2);
}
/** Scheide des Entersaebels / the cutlass's scabbard */
function paintScabbard(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.9);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.05, 0.84);
  for (const x of [0.05, 0.3, 0.95]) { p.fill([[W * x - 7, 0], [W * x + 7, 0], [W * x + 7, H], [W * x - 7, H]], BRASS); p.line([[W * x - 7, 0], [W * x - 7, H]], lw(1)); p.line([[W * x + 7, 0], [W * x + 7, H]], lw(1)); }
  p.stitch([[W * 0.1, H * 0.5], [W * 0.9, H * 0.5]], 3, 2.6, 0.9, 0.6);
}
/** Muenze, Vorderseite: Kompassrose im Perlrand / coin, obverse: compass rose in a beaded rim */
function paintCoin(p: Pen, back: boolean): void {
  const W = p.w, c = W / 2, lw = lineScale(W / 0.12);
  goldDisc(p, c, c, W * 0.49, lw(1.4), mat.gold);
  p.line(arc(c, c, W * 0.4, W * 0.4, 0, Math.PI * 2, 30), lw(1), { closed: true, wobble: 0.05 });
  for (let i = 0; i < 28; i++) { const a = (i / 28) * Math.PI * 2; p.dot(c + Math.cos(a) * W * 0.445, c + Math.sin(a) * W * 0.445, lw(0.7)); }
  if (!back) paintEmblem(p, 'meridon', c, c, W * 0.33, mix(mat.gold, mat.white, 0.5), lw(0.9));
  else {
    // Rueckseite: Segelschiff als einfache Form / reverse: a sailing ship as a simple shape
    const hull: Pt[] = [[c - W * 0.24, c + W * 0.1], [c + W * 0.24, c + W * 0.1], [c + W * 0.16, c + W * 0.22], [c - W * 0.16, c + W * 0.22]];
    p.fill(hull, mix(mat.gold, mat.white, 0.5));
    p.line(hull, lw(0.9), { closed: true });
    for (const s of [-1, 1]) { const sail: Pt[] = [[c + s * W * 0.02, c - W * 0.26], [c + s * W * 0.2, c + W * 0.05], [c + s * W * 0.02, c + W * 0.05]]; p.fill(sail, mix(mat.gold, mat.white, 0.5)); p.line(sail, lw(0.9), { closed: true }); }
    p.line([[c, c - W * 0.3], [c, c + W * 0.1]], lw(1), { taper: 0 });
  }
  p.fill(arc(c - W * 0.16, c - W * 0.2, W * 0.12, W * 0.05, 0, Math.PI * 2, 10), mat.white, 0.5);
}

/** Rueckenzelle der Bueste, ergaenzt: Mittelnaht, Kompassrose in Gold gestickt, Riemen / the bust's back cell, extended: centre seam, the compass rose embroidered in gold, the strap */
function paintBackExtra(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.9), cx = W / 2, cy = H * 0.56, r = H * 0.2;
  p.line(spline([[cx, H * 0.16], [cx + 1, H * 0.6], [cx, H]], 4), lw(1.2), { taper: 0.2, wobble: 0.4 });
  p.mark(arc(cx, cy, r * 1.25, r * 1.25, 0, Math.PI * 2, 30), lw(2.2), BRASS, 1, { closed: true, wobble: 0.1 });
  paintEmblem(p, 'meridon', cx, cy, r, BRASS, lw(0.9));
  for (const s of [-1, 1]) leafBraid(p, spline([[cx + s * r * 1.5, cy + r * 0.9], [cx + s * r * 2.2, cy + r * 0.2], [cx + s * r * 2.3, cy - r * 0.8]], 6), 6, 10, 5.5, BRASS, lw(1), { spread: 0.62 });
}

/** Mantelschoss aussen (s rundum, 0 und 1 = Vorderkanten; t vom Guertel zum Saum): Messingpaspel, Wellenborte, Rueckenfalte, Taschenklappen / coat skirt outside: brass piping, wave braid, back pleat, pocket flaps */
function paintSkirt(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 3.0);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.04, 0.86);
  p.shade([[0, 0], [W, 0], [W, H * 0.06], [0, H * 0.06]], 0.7, 0.9);
  paintDrapeFolds(p, SKIRT_FOLDS, { top: 0.12, tone: 0.78, width: 0.7, line: 1.4 });
  for (const x of [5, W - 5]) p.band([[x, -4], [x, H + 4]], 7, BRASS, lw(1.2));
  p.band([[-4, H - 8], [W + 4, H - 8]], 7, BRASS, lw(1.2));
  waveBraid(p, [22, H - 30], [W - 22, H - 30], 26, 7, lw);
  for (const x of [26, W - 26]) waveBraid(p, [x, H * 0.08], [x, H - 44], 9, 7, lw);
  // Rueckenfalte mit Knoepfen / back pleat with buttons
  p.line(spline([[W * 0.5, H * 0.04], [W * 0.5 + 2, H * 0.5], [W * 0.5, H - 12]], 4), lw(1.6), { taper: 0.05, wobble: 0.3 });
  p.shade([[W * 0.5, H * 0.04], [W * 0.514, H * 0.04], [W * 0.52, H - 12], [W * 0.5, H - 12]], 0.74, 0.9);
  for (const s of [-1, 1]) for (const y of [0.08, 0.2]) goldDisc(p, W * (0.5 + s * 0.022), H * y, 4.4, lw(1), BRASS);
  for (const x of [0.2, 0.8]) {
    const cx = W * x, y0 = H * 0.16, w = W * 0.055, h = H * 0.09;
    const flap: Pt[] = [[cx - w, y0], [cx + w, y0], [cx + w, y0 + h * 0.7], [cx + w * 0.5, y0 + h], [cx, y0 + h * 0.75], [cx - w * 0.5, y0 + h], [cx - w, y0 + h * 0.7]];
    p.shade(flap.map((q): Pt => [q[0] + 2, q[1] + 4]), 0.68, 0.9);
    p.shade(flap, 1.12, 0.9);
    p.line(flap, lw(1.4), { closed: true, wobble: 0.3 });
    p.band(flap.slice(2), 3, BRASS, lw(0.9));
    for (const dx of [-0.5, 0, 0.5]) goldDisc(p, cx + dx * w, y0 + h * 0.4, 3.6, lw(0.9), BRASS);
  }
}
/** Mantelschoss innen: orangefarbenes Futter / coat skirt inside: orange lining */
function paintSkirtIn(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 3.0);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 0.78, 1.04);
  paintDrapeFolds(p, SKIRT_FOLDS, { phase: 0.25, side: -1, top: 0.14, tone: 0.76, width: 0.7, line: 1.2 });
  for (const x of [5, W - 5]) p.band([[x, -4], [x, H + 4]], 7, GREEN_LIGHT, lw(1.1));
  p.band([[-4, H - 6], [W + 4, H - 6]], 7, GREEN_LIGHT, lw(1.1));
}

function bodyCells(m: MoodArt): Cell[] {
  const fix = noFade(['chest', 'back', 'side'], { back: paintBackExtra });
  return [
    ...meridon.cells(m).map((c) => (HEAD_CELLS.has(c.name) || c.name === 'feather' ? tiny(c) : c.name === 'back' ? scaled(fix(c), 1.4) : fix(c))),
    { name: 'coatBody', w: 440, h: 104, paint: paintCoatBody },
    { name: 'pelvis', w: 288, h: 80, paint: paintPelvis },
    { name: 'belt', w: 352, h: 32, paint: (p: Pen) => paintLeatherBand(p, { seed: 5, keepers: [0.4, 0.6, 0.25, 0.75] }) },
    { name: 'buckle', w: 72, h: 72, paint: paintBuckle },
    { name: 'sleeve', w: 304, h: 144, paint: paintSleeve },
    { name: 'cuff', w: 72, h: 144, paint: paintCuff },
    scaled({ name: 'hand', w: 96, h: 112, paint: paintSkinHand }, 1.5),
    scaled({ name: 'finger', w: 64, h: 32, paint: (p: Pen) => paintSkinFinger(p, SKIN) }, 1.5),
    { name: 'breeches', w: 280, h: 152, paint: paintBreeches },
    { name: 'bootShaft', w: 208, h: 144, paint: paintBootShaft },
    { name: 'bootFoot', w: 144, h: 112, paint: paintBootFoot },
    { name: 'bootCuff', w: 176, h: 48, paint: paintBootCuff },
    { name: 'scope', w: 240, h: 48, paint: paintScope },
    { name: 'scabbard', w: 192, h: 24, paint: paintScabbard },
    { name: 'coinA', w: 160, h: 160, design: [80, 80], paint: (p: Pen) => paintCoin(p, false) },
    { name: 'coinB', w: 160, h: 160, design: [80, 80], paint: (p: Pen) => paintCoin(p, true) },
  ];
}
function coatCells(): Cell[] {
  return [
    ...meridon.cells(NEUTRAL).map((c) => (c.name === 'feather' ? scaled(c, 1.3) : tiny(c))),
    { name: 'skirt', w: 960, h: 400, paint: paintSkirt },
    { name: 'skirtIn', w: 960, h: 288, paint: paintSkirtIn },
  ];
}

// ---------- Mimik / expressions ----------

const SIDE = meridon.side ?? 1;
const NEUTRAL = moodArt('neutral', SIDE);
export const FACES: Record<string, MoodArt> = {
  neutral: NEUTRAL,
  // Akt VI (F01): der Befehl im Zorn, die Zeichnung der Bueste in der Stimmung 'angry' (Brauen tief, Zornesfalten, Mund offen)
  // act VI (F01): the order given in anger, the bust's drawing in the 'angry' mood (brows low, frown lines, mouth open)
  order: moodArt('angry', SIDE),
  // kuehles Laecheln: ein Mundwinkel hoeher, eine Braue gehoben, die Lider etwas schmaler / a cool smile: one corner of the mouth higher, one brow raised, the lids a little narrower
  smirk: { ...NEUTRAL, smile: 0.03, asym: SIDE * 0.06, browIn: (s) => (s === SIDE ? 0.035 : -0.025), browOut: (s) => (s === SIDE ? 0.055 : -0.006), upper: (s) => (s === SIDE ? 0.1 : 0.22), lower: (s) => (s === SIDE ? 0.08 : 0.14), forehead: 0.3 },
  smirkhalf: { ...NEUTRAL, smile: 0.015, asym: SIDE * 0.03, browIn: (s) => (s === SIDE ? 0.018 : -0.012), browOut: (s) => (s === SIDE ? 0.028 : -0.003), upper: (s) => (s === SIDE ? 0.05 : 0.11), lower: (s) => (s === SIDE ? 0.04 : 0.07), forehead: 0.3 },
  narrow: { ...NEUTRAL, browIn: () => -0.045, browOut: () => 0.015, upper: () => 0.2, lower: () => 0.2, iris: 0.97, frown: 0.9, forehead: 0.4 },
  blink: { ...NEUTRAL, upper: () => 0.66, lower: () => 0.24, browIn: () => -0.01, browOut: () => -0.006 },
};
export const headAtlas = (face: string): string => (face === 'neutral' ? 'fig-meridon-head' : `fig-meridon-head-${face}`);
const BODY_ATLAS = 'fig-meridon-body', COAT_ATLAS = 'fig-meridon-coat';
const defineHead = (face: string): AtlasLayout => defineHeadAtlas(headAtlas(face), meridon.cells(FACES[face]), TORSO_CELLS);

// ---------- Aufbau / build ----------

function body(H: Human, A: AtlasLayout): void {
  const { b, sk, rig } = H;
  const bust = new Bust(meridon, A, NEUTRAL, rule);
  const spine = sk.chain(['root', 'spine', 'chest'], 0.07);
  sk.part(spine, () => addKeepingFx(b, bust.part('chest')));
  const neck = sk.chain(['chest', 'neck', 'head'], [0.05, 0.045, 0.05]);
  sk.part(neck, () => addKeepingFx(b, bust.part('neck')));
  // Zopf: oben am Kopf, unten auf der Brust (weiche Kette ueber den Hals) / braid: at the head above, on the chest below (a soft chain across the neck)
  sk.part(sk.chain(['chest', 'neck', 'head'], [0.08, 0.06, 0.06]), () => addKeepingFx(b, bust.part('braid')));
  sk.part('clavL', () => addKeepingFx(b, bust.part('epL')));
  sk.part('clavR', () => addKeepingFx(b, bust.part('epR')));

  trunk(H, { region: A.get('coatBody'), color: GREEN, rows: rowsBetween(ROWS, 0, COAT_END), beltY: -9 });
  trunk(H, { region: A.get('pelvis'), color: BREECH, rows: rowsBetween(ROWS, -0.25, HEM), beltY: BELT_Y[0], follow: 0.6 });
  belt(H, ROWS, BELT_Y[0], BELT_Y[1], A.get('belt'), LEATHER, 0.022, 0.3);
  sk.part('root', () => {
    const q = trunkAt(ROWS, 0, (BELT_Y[0] + BELT_Y[1]) / 2);
    stud(b, A, q.p.clone().addScaledVector(q.n, 0.024), q.n, 0.07, 0.014, 'buckle', BRASS, 0.6, 22);
    // Entersaebel an der linken Huefte: Scheide leicht gebogen, Griff mit Muschelkorb / cutlass at the left hip: slightly curved scabbard, hilt with a shell guard
    const top = new THREE.Vector3(0.36, -0.3, 0.04), tip = new THREE.Vector3(0.47, -1.08, -0.3);
    const mid = top.clone().lerp(tip, 0.5).add(new THREE.Vector3(0.012, 0, 0.045)), dir = tip.clone().sub(top).normalize();
    b.add(limb([top, mid, tip], (d, a) => { const t = d / top.distanceTo(tip); return (0.034 - 0.008 * t) * (0.5 + 0.5 * Math.abs(Math.sin(a))); },
      { seg: 14, step: 0.03, region: A.get('scabbard'), out: new THREE.Vector3(1, 0, 0), color: LEATHER_DARK, cap0: 0.004, cap1: 0.03 }), null, { crease: 0.7, gloss: 0.35 });
    const h0 = top.clone().addScaledVector(dir, -0.012), h1 = top.clone().addScaledVector(dir, -0.19).add(new THREE.Vector3(-0.01, 0, 0.03));
    b.add(limb([h0, h0.clone().lerp(h1, 0.5), h1], (d) => 0.019 + 0.005 * Math.sin((d / 0.18) * Math.PI), { seg: 12, step: 0.012, region: A.get('blank'), out: new THREE.Vector3(1, 0, 0), color: LEATHER_DARK, cap1: 0.01 }), null, { crease: 0.8, gloss: 0.3 });
    // Muschelkorb: gewoelbte Messingschale vor dem Griff / shell guard: a domed brass shell in front of the grip
    // (schlank: ein flaches Stichblatt am Griffansatz und ein duenner Buegel zum Knauf statt der grossen Schale, die aus der
    // Naehe wie ein Klumpen wirkte) / (slender: a flat guard plate at the base of the grip and a thin knuckle bow to
    // the pommel instead of the big shell, which read as a lump close up)
    const gdir = h1.clone().sub(h0).normalize();
    b.add(rod(h0.clone().addScaledVector(gdir, 0.004), h0.clone().addScaledVector(gdir, 0.017), 0.046, A.get('blank'), BRASS, { seg: 14, step: 0.008, cap0: 0.006, cap1: 0.006 }), null, { crease: 0.8, gloss: 0.7 });
    const bow: THREE.Vector3[] = [];
    for (let i = 0; i <= 8; i++) {
      const t = i / 8, c = h0.clone().lerp(h1, 0.06 + 0.9 * t);
      bow.push(c.add(new THREE.Vector3(0.008, 0.004, 0.012 + 0.05 * Math.sin(Math.PI * Math.min(1, 0.1 + t * 0.9)))));
    }
    b.add(limb(bow, () => 0.0075, { seg: 8, step: 0.012, region: A.get('blank'), out: new THREE.Vector3(1, 0, 0), color: BRASS, cap0: 0.006, cap1: 0.006 }), null, { crease: 0.7, gloss: 0.7 });
    b.add(rod(h1.clone().addScaledVector(dir, 0.012), h1.clone().addScaledVector(dir, -0.03), 0.027, A.get('blank'), BRASS, { seg: 12, step: 0.01, cap0: 0.012, cap1: 0.014 }), null, { crease: 0.8, gloss: 0.7 });
    // Riemen vom Guertel zur Scheide / slings from the belt to the scabbard
    for (const [a, k] of [[Math.PI * 0.2, 0.05], [Math.PI * 0.02, 0.3]] as [number, number][]) {
      const q2 = trunkPoint(ROWS, a, BELT_Y[0] + 0.01), to = top.clone().lerp(tip, k);
      b.add(limb([q2, q2.clone().lerp(to, 0.5).add(new THREE.Vector3(0.012, -0.012, 0)), to], (_d, an) => 0.004 + 0.008 * Math.abs(Math.cos(an)), { seg: 8, step: 0.03, region: A.get('blank'), out: new THREE.Vector3(1, 0, 0.3).normalize(), color: LEATHER, cap0: 0.004, cap1: 0.004 }), null, { crease: 0.8, gloss: 0.3 });
    }
  });

  legs(H, { trouser: A.get('breeches'), color: BREECH, flare: 0.25, bulk: 0.86 });
  boots(H, { shaft: A.get('bootShaft'), foot: A.get('bootFoot'), color: BOOT, soleColor: shade(BOOT, 0.5), gloss: 0.4, size: 0.9 });
  for (const [S, s] of [['L', 1], ['R', -1]] as [string, number][]) {
    // Stulpe: umgeschlagener Rand unter dem Knie, nach oben weiter / cuff: the turned-down rim below the knee, wider towards the top
    sk.part(`knee${S}`, () => {
      const kn = rig.head(`knee${S}`), an = rig.head(`foot${S}`), d = an.clone().sub(kn).normalize();
      b.add(limb([kn.clone().addScaledVector(d, 0.045), kn.clone().addScaledVector(d, 0.2)], (dd, a) => (0.128 - 0.024 * (dd / 0.155)) * (1 + 0.05 * Math.cos(a)), { seg: 28, step: 0.02, region: A.get('bootCuff'), out: rig.dir(`knee${S}`, [s, 0, 0]), mirror: s < 0, color: mix(BOOT, mat.woodLight, 0.35), cap0: 0.012, cap1: 0.012, s0: 0, s1: 1 }), null, { crease: 0.8, gloss: 0.35 });
    });
  }
  arms(H, { sleeve: A.get('sleeve'), cuff: A.get('cuff'), color: GREEN, cuffColor: GREEN_LIGHT, bulk: 0.74, cuffLen: 0.2, cuffGrow: 0.012, cuffFlare: 0.045 });
  hands(H, { back: A.get('hand'), finger: A.get('finger'), color: SKIN, crease: 0.35 });
  // Fernrohr in der linken Hand (Griffachse = z der Hand): drei Zuege, Okular, Objektiv mit Glas
  // telescope in the left hand (grip axis = the hand's z): three draws, eyepiece, objective with glass
  sk.part('handL', () => {
    const at = (z: number) => rig.point('handL', [-0.045 * P.hand, -0.108 * P.hand, 0.01 + z]);
    // Okular an der Daumenseite (+z), Objektiv an der Kleinfingerseite / eyepiece at the thumb side (+z), objective at the little-finger side
    const out = rig.dir('handL', [1, 0, 0]), z0 = 0.2, len = 0.62, pt = (d: number) => at(z0 - d);
    b.add(limb([pt(0), pt(len)], (d) => (d < len * 0.25 ? 0.02 : d < len * 0.5 ? 0.0245 : 0.03), { seg: 16, step: 0.01, region: A.get('scope'), out, color: BRASS, cap0: 0.006 }), null, { crease: 0.9, gloss: 0.7 });
    for (const d of [0.005, len * 0.25, len * 0.5, len - 0.03]) b.add(rod(pt(d - 0.008), pt(d + 0.008), d > len * 0.4 ? 0.0345 : d > 0.1 ? 0.029 : 0.025, A.get('blank'), BRASS_LIGHT, { out, seg: 16, step: 0.008 }), null, { crease: 0.9, gloss: 0.8 });
    b.add(rod(pt(len - 0.004), pt(len + 0.004), 0.026, A.get('blank'), LENS, { out, seg: 16, step: 0.004, cap1: 0.004 }), null, { crease: 0.3, gloss: 1 });
  });
}

/** Mantelschoss und Hutfedern / coat skirt and hat feathers */
function coat(H: Human, A: AtlasLayout): void {
  const { b, sk, rig } = H;
  const g = 0.1;
  drape(H, {
    top: (a) => { const q = trunkPoint(ROWS, a, SKIRT_Y.top); const r = Math.hypot(q.x, q.z + 0.01) || 1, k = 1 + 0.008 / r; return new THREE.Vector3(q.x * k, SKIRT_Y.top, (q.z + 0.01) * k - 0.01); },
    a0: Math.PI / 2 + g, a1: 2.5 * Math.PI - g, open: 0.28, yHem: SKIRT_Y.hem,
    spread: (v) => 0.004 + 0.13 * smooth(0, 0.2, v) + 0.24 * Math.pow(v, 1.0), folds: SKIRT_FOLDS, ripple: 0.045, kx: 1.1, kz: 1.1, back: 0.05, lift: 0.05,
    nu: 108, nv: 44, region: A.get('skirt'), inner: A.get('skirtIn'), thick: 0.013, color: GREEN, innerColor: ORANGE, crease: 0.5,
    bone: 'root', clothTop: -0.3, power: 1.05, skin: sk.chain(['root', 'spine', 'chest'], 0.07),
  });
  // Hutfedern: am Kopf, zur Spitze frei im Wind / hat feathers: on the head, free in the wind towards the tip
  const head = rig.id('head'), root = new THREE.Vector3(0.17, 0.85, 0.03);
  sk.part((p) => [head, 1, 0.55 * smooth(0.04, 0.32, p.distanceTo(root))], () => addKeepingFx(b, new Bust(meridon, A, NEUTRAL, rule).part('feather')));
}

export type MeridonPart = 'body' | 'head' | 'coat';
let RIG: Rig | null = null;
export function meridonRig(): Rig { return (RIG ??= humanRig(P)); }

export function buildMeridon(part: MeridonPart): THREE.BufferGeometry {
  const id = part === 'body' ? BODY_ATLAS : part === 'coat' ? COAT_ATLAS : headAtlas('neutral');
  const A = part === 'head' ? defineHead('neutral') : heroAtlas(id, part === 'body' ? () => bodyCells(NEUTRAL) : coatCells);
  const rig = meridonRig();
  const b = new UvBuilder(A.get('blank')), sk = new Skinner(b, rig);
  const H: Human = { b, sk, rig, P };
  if (part === 'body') body(H, A);
  else if (part === 'head') sk.part('head', () => addKeepingFx(b, new Bust(meridon, A, NEUTRAL, rule).part('head')));
  else coat(H, A);
  return finish(b, sk, id, part === 'head' ? 'head' : 'root', { faction: 'meridon', part, floor: FLOOR, faces: Object.keys(FACES).map(headAtlas) });
}
export const meridonFaceAtlas = (face: string): THREE.BufferGeometry => atlasOnlyModel(headAtlas(face), defineHead(face));

let CRIG: Rig | null = null;
/** Goldmuenze: Scheibe mit gepraegten Seiten und Riffelrand, Mitte im Ursprung, Achse y / gold coin: a disc with struck faces and a reeded edge, centre at the origin, axis y */
export function buildCoin(): THREE.BufferGeometry {
  const A = heroAtlas(BODY_ATLAS, () => bodyCells(NEUTRAL));
  const rig = (CRIG ??= new Rig().add({ name: 'coin', parent: null, offset: [0, 0, 0], kind: 'free' }));
  const b = new UvBuilder(A.get('blank')), sk = new Skinner(b, rig);
  const r = 0.048, t = 0.006;
  sk.part('coin', () => {
    b.add(limb([new THREE.Vector3(0, -t, 0), new THREE.Vector3(0, t, 0)], (_d, a) => r * (1 + 0.012 * Math.cos(a * 40)), { seg: 40, step: t, region: A.get('blank'), out: new THREE.Vector3(0, 0, 1), color: shade(mat.gold, 0.8) }), null, { crease: 0.6, gloss: 0.7 });
    for (const [s, cell] of [[1, 'coinA'], [-1, 'coinB']] as [number, string][]) {
      b.add(sheet((u, v) => { const a = u * Math.PI * 2, rr = r * v; return new THREE.Vector3(Math.cos(a) * rr, s * (t + 0.0005), -s * Math.sin(a) * rr); },
        { nu: 40, nv: 3, region: A.get(cell), color: mat.gold, st: (u, v) => [0.5 + Math.cos(u * Math.PI * 2) * v * 0.5, 0.5 - Math.sin(u * Math.PI * 2) * v * 0.5], flip: true }), null, { crease: 0, gloss: 0.7 });
    }
  });
  return finish(b, sk, BODY_ATLAS, 'coin', { faction: 'meridon', part: 'coin', floor: 0, height: 0.096 }, { voxel: 0.004, reach: 0.02 });
}
