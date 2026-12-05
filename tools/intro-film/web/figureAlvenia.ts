/**
 * Nur Filmexport (Anime-Schnitt, Stufe B1): Hohepriesterin Liora Valen der Alvenia als ganze Filmfigur.
 * Film export only (anime cut, stage B1): High Priestess Liora Valen of the Alvenia as a full film figure.
 *
 * Kopf (weissgoldener Helm mit Stirnschild, Wangenklappen, Sonnenkranz), Halsberge, der weisse Schulterumhang mit den
 * goldenen Schulterscheiben, der blaue Wappenrock mit dem Medaillon sind die Heldenbueste des Spiels
 * (leaderAlvenia.ts, unveraendert, nach Teilen getrennt). Darunter neu: schmale Taille im Wappenrock, goldener Guertel
 * mit Schloss, Schoss aus weissen Plattenreifen, Beine in Platten (Schenkelplatte, Kniekachel, Beinroehre, geschobener
 * Eisenschuh), Arme in Platten mit Ellbogenkachel und weiten Stulpen, Panzerhandschuhe, das grosse Schwert mit
 * leuchtender Hohlkehle. Eigenes Teil aus Tuch: der lange koenigsblaue Umhang mit dem Stern im Sonnenkranz und der
 * vordere Wappenstreifen. Frau in schwerer Ruestung: breite Schultern durch die Ruestung, schmale Taille, Hueften,
 * schlankere Glieder. Das Schwert haengt an einem eigenen Knochen der rechten Hand ('sword'; Pose 'up' stellt es
 * lotrecht). Posen in fv/poses_leaders.py.
 * Head (white and gold helmet with brow shield, cheek guards, sun halo), gorget, the white shoulder cape with the
 * golden shoulder discs, the blue tabard with the medallion are the game's hero bust (leaderAlvenia.ts, unchanged,
 * split into pieces). New below: a narrow waist in the tabard, golden belt with a buckle, a skirt of white plate hoops,
 * legs in plate (cuisse, knee cop, greave, laminated sabaton), arms in plate with elbow cop and wide cuffs, gauntlets,
 * the great sword with a glowing fuller. A piece of cloth of its own: the long royal blue cape with the star in the
 * sun halo and the front tabard strip. A woman in heavy armour: broad shoulders from the armour, narrow waist, hips,
 * slimmer limbs. The sword hangs on a bone of its own on the right hand ('sword'; pose 'up' stands it plumb). Poses
 * are in fv/poses_leaders.py.
 */
import * as THREE from 'three';
import { col, mix, rng, shade } from '../../../src/render/models/kit';
import { FAITH } from '../../../src/render/models/alveniaFaith';
import { mat } from '../../../src/render/models/look';
import { arc, rrect, spline, type Cell, type Pen, type Pt } from '../../../src/render/models/inked/atlas';
import { paintEmblem } from '../../../src/render/models/inked/emblem';
import { alvenia } from '../../../src/render/models/inked/leaderAlvenia';
import { gemDome, sheet, stud, torsoPoint, type TorsoSpec } from '../../../src/render/models/inked/leaderKit';
import { fold, goldDisc, leafBraid, lineScale, moodArt, patch, starPts, type MoodArt } from '../../../src/render/models/inked/leaderPaint';
import { UvBuilder, type AtlasLayout } from '../../../src/render/models/inked/uvkit';
import { limb, Skinner, smooth, type Rig } from './figureKit';
import { arms, belt, boots, floorY, hands, HERO, humanRig, legs, trunk, trunkAt, type Human, type HumanProp, type TrunkRow } from './figureHuman';
import { finish } from './figureKorvat';
import { addKeepingFx, atlasOnlyModel, Bust, defineHeadAtlas, drape, heroAtlas, noFade, paintBootFootBase, paintBootShaftBase, paintDrapeFolds, paintGloveBase, plate, rod, rowsBetween, scaled, tiny, trunkS, type BustPiece } from './figureLead';

/** Oberkoerper der Bueste (Abschrift von T in leaderAlvenia.ts) / the bust's torso (copy of T in leaderAlvenia.ts) */
const T: TorsoSpec = { w: 0.44, d: 0.21, h: 0.34, slope: 0.09, neckR: 0.105, rise: 0.055, square: 0.26, z: -0.01, chest: 0.022 };
const E = 2 + T.square! * 4;
const WHITE = FAITH.plate, GOLDF = FAITH.gold, GOLD_D = FAITH.goldDark, GOLD_L = FAITH.goldLight, BLUE = FAITH.cloth, BLUE_D = FAITH.clothDeep, TECH = FAITH.tech;
const STEEL = mix(FAITH.plate, mat.metalLight, 0.35);
const LINING = mix(FAITH.plate, FAITH.cloth, 0.4);

/** Frau in Ruestung: schmalere Schultergelenke als die Platten, lange Beine, kleinere Haende / a woman in armour: shoulder joints narrower than the plates, long legs, smaller hands */
const P: HumanProp = { ...HERO, hipX: 0.15, thigh: 0.78, shin: 0.69, shoulder: [0.322, 0.2, -0.012], clav: [0.095, 0.325, -0.012], upperArm: 0.48, foreArm: 0.42, hand: 0.92 };
export const FLOOR = floorY(P);

const HEM = -0.6;
const ROWS: TrunkRow[] = [
  [0, T.w * 0.86, T.d * 0.92, -0.01, E], [-0.08, 0.338, 0.186, -0.01, 2.9], [-0.16, 0.292, 0.174, -0.01, 2.7], [-0.23, 0.282, 0.172, -0.01, 2.6], [-0.3, 0.31, 0.188, -0.01, 2.6],
  [-0.4, 0.362, 0.214, -0.01, 2.6], [-0.5, 0.386, 0.226, -0.01, 2.6], [HEM, 0.396, 0.232, -0.01, 2.6],
];
const BELT_Y: [number, number] = [-0.262, -0.198];
const TUNIC_END = -0.27;
const CAPE_Y = { top: T.h * 0.97, hem: -1.86 }, CAPE_FOLDS = 7;
/** Schwert: Masse im Rahmen des Schwertknochens (y nach oben, Klinge nach unten) / sword: sizes in the sword bone's frame (y up, blade down) */
const SWORD = { guard: -0.085, tip: -1.99, grip: 0.2, half: 0.062, thick: 0.015 };

const HEAD_CELLS = new Set(['face', 'helmet', 'crest', 'cheek', 'hair', 'earpiece']);
const TORSO_CELLS = new Set(['cape', 'chest', 'back', 'side', 'top', 'neck', 'collar', 'bevor', 'disc', 'medallion', 'star4']);
function rule(p: BustPiece): string {
  if (p.has(...HEAD_CELLS)) return 'head';
  if (p.has('neck')) return 'neck';
  if (p.has('collar', 'bevor')) return 'collar';
  if (p.has('cape', 'disc')) return 'mantle';
  if (p.has('chest', 'back', 'side', 'top', 'medallion', 'star4')) return 'chest';
  if (p.c.y > 0.5) return 'head';
  return Math.abs(p.c.x) > 0.3 ? 'mantle' : 'chest';
}

// ---------- Zeichnung / drawing ----------

/** Plattenflaeche: zwei harte Toene, Goldrand, Glanzkante / plate surface: two hard tones, gold rim, shine edge */
function plateShade(p: Pen, x0: number, y0: number, x1: number, y1: number, lw: (n: number) => number): void {
  p.shade([[x0, y0 + (y1 - y0) * 0.62], [x1, y0 + (y1 - y0) * 0.56], [x1, y1], [x0, y1]], 0.84, 0.9);
  p.fill([[x0 + (x1 - x0) * 0.08, y0 + (y1 - y0) * 0.16], [x0 + (x1 - x0) * 0.6, y0 + (y1 - y0) * 0.12], [x0 + (x1 - x0) * 0.56, y0 + (y1 - y0) * 0.24], [x0 + (x1 - x0) * 0.08, y0 + (y1 - y0) * 0.28]], mat.white, 0.5);
  void lw;
}

/** Wappenrock unter dem Brustkorb (s rundum, 0.5 = vorn; t von y = 0 bis TUNIC_END): die Bahnen der Bueste laufen zur Taille / tabard below the rib cage: the bust's panels run on to the waist */
function paintTunic(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.3);
  const ty = (y: number) => (y / TUNIC_END) * H;
  const X = (x: number, y: number) => W * trunkS(ROWS, x * (0.72 + 0.28 * (1 + y / 0.24)), y);
  const col2 = (x0: number, x1: number): Pt[] => [[X(x0, 0), 0], [X(x1, 0), 0], [X(x1, -0.24), H], [X(x0, -0.24), H]];
  for (const s of [-1, 1]) {
    p.fill(col2(s * 0.06, s * 0.13), WHITE);
    p.line(col2(s * 0.06, s * 0.13), lw(1.4), { closed: true, wobble: 0.2 });
    for (const x of [0.066, 0.126]) p.band([[X(s * x, 0), -3], [X(s * x, -0.24), H + 3]], 3.2, GOLDF, lw(1));
    p.fill(col2(s * 0.31, s * 0.385), WHITE);
    p.line(col2(s * 0.31, s * 0.385), lw(1.4), { closed: true, wobble: 0.2 });
    p.band([[X(s * 0.318, 0), -3], [X(s * 0.318, -0.24), H + 3]], 3.2, GOLDF, lw(1));
    p.line(spline([[X(s * 0.175, 0), 0], [X(s * 0.18, -0.12), ty(-0.12)], [X(s * 0.175, -0.24), H]], 4), lw(1.1), { taper: 0.1, wobble: 0.3 });
    // vierzackige Sterne auf dem Blau / four-pointed stars on the blue
    patch(p, starPts(X(s * 0.215, -0.1), ty(-0.1), 4, 9, 2.6), WHITE, lw(1.1));
  }
  p.band([[X(0, 0), -3], [X(0, -0.24), H + 3]], 5.4, GOLDF, lw(1.2));
  // Ruecken: Mittelnaht, zwei Sterne / back: centre seam, two stars
  for (const x of [0.004, 0.996]) p.line([[W * x, 0], [W * x, H]], lw(1.6), { taper: 0 });
  for (const x of [0.1, 0.9]) patch(p, starPts(W * x, H * 0.4, 4, 9, 2.6), WHITE, lw(1.1));
  for (const x of [0.25, 0.75]) p.line(spline([[W * x, 2], [W * x + 2, H * 0.5], [W * x, H - 2]], 4), lw(1.3), { taper: 0.1, wobble: 0.4 });
  // Falten zur Taille, Schatten unter Brust und ueber dem Guertel / folds towards the waist, shade below the chest and above the belt
  const R = rng(73);
  for (let i = 0; i < 12; i++) { const x = W * (0.04 + 0.92 * (i / 11)) + (R() - 0.5) * 8; if (Math.abs(x - W * 0.5) > 22) fold(p, spline([[x, ty(-0.1)], [x + (R() - 0.5) * 5, ty(-0.15)], [x, ty(-0.19)]], 4), lw(1.1), 4, 0.78, i % 2 ? 1 : -1); }
  p.shade([[0, ty(-0.2)], [W, ty(-0.2)], [W, H], [0, H]], 0.74, 0.9);
}
/** Schoss aus drei weissen Plattenreifen (s rundum, t vom Guertel zum Saum): Goldkanten, Nieten, vorn offen unter dem Wappenstreifen / skirt of three white plate hoops: gold edges, rivets, open at the front below the tabard strip */
function paintFauld(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.4);
  p.shade([[0, 0], [W, 0], [W, H * 0.08], [0, H * 0.08]], 0.72, 0.9);
  const y = [0.06, 0.38, 0.69, 1.0];
  for (let i = 0; i < 3; i++) {
    const y0 = H * y[i], y1 = H * y[i + 1];
    // jeder Reifen: oben im Schatten des oberen, unten Goldkante / every hoop: its top in the shade of the one above, a gold edge below
    p.shade([[0, y0], [W, y0], [W, y0 + (y1 - y0) * 0.22], [0, y0 + (y1 - y0) * 0.22]], 0.8, 0.9);
    p.band([[-4, y1 - 5], [W + 4, y1 - 5]], 5, GOLDF, lw(1.2));
    p.line([[0, y1 - 0.5], [W, y1 - 0.5]], lw(1.6), { taper: 0, wobble: 0.2 });
    for (let k = 0; k < 14; k++) { const x = W * ((k + 0.5) / 14); if (Math.abs(x - W * 0.5) > 20) p.rivet(x, y1 - 14, lw(1.5)); }
    for (const s of [0.2, 0.34, 0.66, 0.8]) p.fill([[W * s, y0 + (y1 - y0) * 0.32], [W * (s + 0.05), y0 + (y1 - y0) * 0.3], [W * (s + 0.045), y0 + (y1 - y0) * 0.42], [W * s, y0 + (y1 - y0) * 0.46]], mat.white, 0.45);
  }
  // Spalt vorn und hinten, Scharniere an den Seiten / gap at front and back, hinges at the sides
  p.line([[W * 0.5, 0], [W * 0.5, H]], lw(1.8), { taper: 0 });
  p.shade([[W * 0.5 - 7, 0], [W * 0.5 + 7, 0], [W * 0.5 + 7, H], [W * 0.5 - 7, H]], 0.7, 0.9);
  for (const x of [0.004, 0.996]) p.line([[W * x, 0], [W * x, H]], lw(1.8), { taper: 0 });
  for (const x of [0.25, 0.75]) p.line([[W * x, H * 0.06], [W * x, H]], lw(1.2), { taper: 0, wobble: 0.2 });
}
/** Guertel: Gold mit Lorbeer, Nieten / belt: gold with laurel, rivets */
function paintBelt(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.3);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.15, 0.78);
  for (const y of [0.14, 0.86]) p.line([[0, H * y], [W, H * y]], lw(1), { taper: 0 });
  for (const s of [-1, 1]) leafBraid(p, spline([[W * (0.5 + s * 0.05), H * 0.5], [W * (0.5 + s * 0.25), H * 0.5], [W * (0.5 + s * 0.46), H * 0.5]], 6), 16, 9, 5, GOLD_L, lw(0.9), { spread: 0.6 });
}
function paintBuckle(p: Pen): void {
  const W = p.w, c = W / 2, lw = lineScale(W / 0.15);
  goldDisc(p, c, c, W * 0.48, lw(1.5), GOLDF);
  p.line(arc(c, c, W * 0.36, W * 0.36, 0, Math.PI * 2, 24), lw(1.1), { closed: true, wobble: 0.1 });
  p.fill(starPts(c, c, 4, W * 0.34, W * 0.1), GOLD_L);
  p.line(starPts(c, c, 4, W * 0.34, W * 0.1), lw(1), { closed: true, wobble: 0.1 });
}
/**
 * Arm in Platten (s von der Schulter zum Handgelenk, t rundum, 0.5 = aussen): Oberarmplatte, blaues Tuch in der Beuge,
 * Unterarmroehre mit Leuchtstreifen; die Innenseite zeigt das blaue Untergewand.
 * Arm in plate (s shoulder to wrist, t around, 0.5 = outside): rerebrace, blue cloth in the bend, vambrace with a light
 * strip; the inner side shows the blue arming coat.
 */
function paintArm(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.0);
  const cloth = (x0: number, x1: number, y0 = 0, y1 = 1) => p.fill([[W * x0, H * y0], [W * x1, H * y0], [W * x1, H * y1], [W * x0, H * y1]], BLUE);
  // Untergewand: oben unter dem Schulterumhang, in der Ellbogenbeuge, innen entlang / arming coat: at the top below the shoulder cape, in the bend of the elbow, along the inside
  cloth(0, 0.2); cloth(0.5, 0.66); cloth(0.2, 0.5, 0, 0.14); cloth(0.2, 0.5, 0.86, 1); cloth(0.66, 1, 0, 0.1); cloth(0.66, 1, 0.9, 1);
  for (const x of [0.54, 0.58, 0.62]) p.line(spline([[W * x, H * 0.16], [W * (x + 0.01), H * 0.5], [W * x, H * 0.84]], 4), lw(1.1), { taper: 0.3, wobble: 0.4 });
  for (const x of [0.06, 0.13]) p.line(spline([[W * x, H * 0.2], [W * (x + 0.01), H * 0.5], [W * x, H * 0.8]], 4), lw(1), { taper: 0.35, wobble: 0.4 });
  // Oberarmplatte und Unterarmroehre: Umriss, Goldkanten, Schatten, Glanz / rerebrace and vambrace: outline, gold edges, shade, shine
  for (const [x0, x1, y0, y1] of [[0.2, 0.5, 0.14, 0.86], [0.66, 1.0, 0.1, 0.9]] as [number, number, number, number][]) {
    plateShade(p, W * x0, H * y0, W * x1, H * y1, lw);
    p.band([[W * (x0 + 0.012), H * y0], [W * (x0 + 0.012), H * y1]], 4, GOLDF, lw(1.1));
    p.band([[W * (x1 - 0.014), H * y0], [W * (x1 - 0.014), H * y1]], 4, GOLDF, lw(1.1));
    p.line([[W * x0, H * y0], [W * x1, H * y0]], lw(1.6), { taper: 0, wobble: 0.2 });
    p.line([[W * x0, H * y1], [W * x1, H * y1]], lw(1.6), { taper: 0, wobble: 0.2 });
    p.line(spline([[W * (x0 + 0.03), H * 0.5], [W * (x0 + x1) / 2, H * 0.505], [W * (x1 - 0.03), H * 0.5]], 3), lw(1), { taper: 0.2, wobble: 0.2 });
  }
  // Leuchtstreifen auf der Unterarmroehre (aussen), Nieten / light strip on the vambrace (outside), rivets
  const strip = rrect(W * 0.74, H * 0.455, W * 0.16, H * 0.09, 3);
  p.fill(strip, TECH);
  p.line(strip, lw(1), { closed: true, wobble: 0.1 });
  for (const x of [0.24, 0.46, 0.7, 0.95]) for (const y of [0.22, 0.78]) p.rivet(W * x, H * y, lw(1.4));
}
/** Stulpe des Panzerhandschuhs: weisse Platte, breiter Goldrand, Lorbeer / the gauntlet's cuff: white plate, a wide gold rim, laurel */
function paintCuff(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.2);
  p.gradient(0, 0, W, H, [0, 0], [W, 0], 0.9, 1.04);
  // der Rand am Unterarmende (die ersten Texel bilden die Stirnflaeche) in dunklem Gold / the rim at the forearm end (the first texels form its face) in dark gold
  p.fill([[0, 0], [W * 0.07, 0], [W * 0.07, H], [0, H]], GOLD_D);
  p.band([[W * 0.13, -4], [W * 0.13, H + 4]], W * 0.11, GOLDF, lw(1.2));
  p.band([[W - 6, -4], [W - 6, H + 4]], W * 0.07, GOLDF, lw(1.1));
  leafBraid(p, [[W * 0.52, H * 0.3], [W * 0.52, H * 0.5], [W * 0.52, H * 0.7]], 5, 9, 5, GOLDF, lw(0.9), { spread: 0.6 });
  p.shade([[W * 0.2, 0], [W, 0], [W, H * 0.16], [W * 0.2, H * 0.16]], 0.82, 0.9);
  p.shade([[W * 0.2, H * 0.84], [W, H * 0.84], [W, H], [W * 0.2, H]], 0.82, 0.9);
}
/** Panzerhandschuh, Handruecken: geschobene Platten, Goldkante an den Knoecheln / gauntlet, back of the hand: laminated plates, a gold edge at the knuckles */
function paintGauntlet(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.22);
  paintGloveBase(p, { seams: false, tone: 0.82 });
  for (const x of [0.42, 0.6, 0.78]) { p.line(spline([[W * x, H * 0.22], [W * (x + 0.03), H * 0.5], [W * x, H * 0.78]], 4), lw(1.2), { taper: 0.1, wobble: 0.2 }); p.shade(spline([[W * x, H * 0.22], [W * (x + 0.03), H * 0.5], [W * x, H * 0.78]], 4).concat([[W * (x + 0.05), H * 0.78], [W * (x + 0.08), H * 0.5], [W * (x + 0.05), H * 0.22]]), 0.84, 0.9); }
  p.band(spline([[W * 0.93, H * 0.24], [W * 0.955, H * 0.5], [W * 0.93, H * 0.76]], 4), W * 0.05, GOLDF, lw(1));
  p.fill([[W * 0.46, H * 0.36], [W * 0.56, H * 0.35], [W * 0.56, H * 0.42], [W * 0.46, H * 0.44]], mat.white, 0.5);
}
function paintFinger(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.16);
  // geschobene Fingerglieder: feine Linien, Schatten hinter jeder Kante / laminated finger plates: fine lines, a shade behind every edge
  p.shade([[0, 0], [W, 0], [W, H * 0.22], [0, H * 0.22]], 0.84, 0.95);
  p.shade([[0, H * 0.78], [W, H * 0.78], [W, H], [0, H]], 0.84, 0.95);
  for (const x of [0.3, 0.52, 0.76]) {
    p.line(spline([[W * x, H * 0.28], [W * (x + 0.012), H * 0.5], [W * x, H * 0.72]], 3), lw(0.7), { taper: 0.25 });
    p.shade([[W * x, H * 0.28], [W * (x + 0.05), H * 0.28], [W * (x + 0.05), H * 0.72], [W * x, H * 0.72]], 0.88, 0.8);
  }
}
/**
 * Bein in Platten (s von der Huefte abwaerts, t rundum, 0.5 = aussen, 0.75 = vorn): Schenkelplatte vorn und aussen,
 * blaues Tuch innen, hinten und in der Kniekehle.
 * Leg in plate (s from the hip down, t around, 0.5 = outside, 0.75 = front): the cuisse at the front and outside, blue
 * cloth inside, at the back and in the hollow of the knee.
 */
function paintCuisse(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.07);
  const cloth = (pts: Pt[]) => p.fill(pts, BLUE_D);
  cloth([[0, 0], [W, 0], [W, H * 0.36], [0, H * 0.36]]);
  cloth([[0, H * 0.97], [W, H * 0.97], [W, H], [0, H]]);
  cloth([[W * 0.7, 0], [W, 0], [W, H], [W * 0.7, H]]);
  cloth([[0, 0], [W * 0.14, 0], [W * 0.14, H], [0, H]]);
  for (let i = 0; i < 4; i++) p.line(spline([[W * (0.2 + i * 0.12), H * 0.08], [W * (0.24 + i * 0.12), H * 0.2], [W * (0.2 + i * 0.12), H * 0.32]], 4), lw(1), { taper: 0.35, wobble: 0.4 });
  for (let i = 0; i < 3; i++) p.line(spline([[W * (0.74 + i * 0.07), H * 0.4], [W * (0.76 + i * 0.07), H * 0.66], [W * (0.74 + i * 0.07), H * 0.9]], 4), lw(1), { taper: 0.35, wobble: 0.4 });
  // Schenkelplatte / cuisse
  const x0 = W * 0.14, x1 = W * 0.7, y0 = H * 0.36, y1 = H * 0.97;
  plateShade(p, x0, y0, x1, y1, lw);
  p.line([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], lw(1.6), { closed: true, wobble: 0.2 });
  p.band([[x1 - 6, y0], [x1 - 6, y1]], 5, GOLDF, lw(1.1));
  p.band([[x0 + 5, y0], [x0 + 5, y1]], 4, GOLDF, lw(1.1));
  // Grat entlang der Vorderseite, Riemen mit Goldschnalle / ridge along the front, strap with a gold buckle
  p.line(spline([[x0 + 12, H * 0.75], [W * 0.4, H * 0.752], [x1 - 12, H * 0.75]], 3), lw(1.1), { taper: 0.15, wobble: 0.2 });
  p.shade([[x0 + 10, H * 0.75], [x1 - 10, H * 0.75], [x1 - 10, H * 0.8], [x0 + 10, H * 0.8]], 0.86, 0.8);
  for (const y of [0.42, 0.92]) for (const x of [0.2, 0.42, 0.64]) p.rivet(W * x, H * y, lw(1.4));
}
/** Kniekachel: weisse Platte mit Grat, Goldrand, Leuchte / knee cop: white plate with a ridge, gold rim, a lamp */
function paintKnee(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.2);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.04, 0.84);
  p.band(rrect(4, 4, W - 8, H - 8, 6).concat([[4, 10]]), 4.5, GOLDF, lw(1.1));
  p.line(spline([[W * 0.5, H * 0.1], [W * 0.52, H * 0.5], [W * 0.5, H * 0.9]], 4), lw(1.1), { taper: 0.3, wobble: 0.2 });
  p.shade([[W * 0.5, H * 0.1], [W * 0.66, H * 0.14], [W * 0.66, H * 0.86], [W * 0.5, H * 0.9]], 0.86, 0.85);
  p.fill(starPts(W * 0.5, H * 0.5, 4, W * 0.17, W * 0.05), GOLDF);
  p.line(starPts(W * 0.5, H * 0.5, 4, W * 0.17, W * 0.05), lw(0.9), { closed: true, wobble: 0.1 });
  p.fill([[W * 0.16, H * 0.2], [W * 0.36, H * 0.18], [W * 0.34, H * 0.32], [W * 0.16, H * 0.36]], mat.white, 0.5);
}
/** Beinroehre (Stiefelschaft): weisse Platte, Goldraender, Grat vorn, Wadenspange / greave (boot shaft): white plate, gold rims, a ridge at the front, calf clasp */
function paintGreave(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.6);
  paintBootShaftBase(p, { shine: 0, seam: false });
  p.band([[W * 0.035, -4], [W * 0.035, H + 4]], W * 0.05, GOLDF, lw(1.2));
  p.band([[W * 0.9, -4], [W * 0.9, H + 4]], W * 0.035, GOLDF, lw(1.1));
  p.line(spline([[W * 0.07, H * 0.75], [W * 0.5, H * 0.752], [W * 0.88, H * 0.75]], 3), lw(1.2), { taper: 0.1, wobble: 0.2 });
  p.shade([[W * 0.07, H * 0.75], [W * 0.88, H * 0.75], [W * 0.88, H * 0.84], [W * 0.07, H * 0.84]], 0.86, 0.85);
  p.shade([[W * 0.07, 0], [W * 0.88, 0], [W * 0.88, H * 0.12], [W * 0.07, H * 0.12]], 0.82, 0.9);
  p.shade([[W * 0.07, H * 0.4], [W * 0.88, H * 0.4], [W * 0.88, H * 0.5], [W * 0.07, H * 0.5]], 0.84, 0.9);
  p.fill(spline([[W * 0.12, H * 0.6], [W * 0.5, H * 0.585], [W * 0.8, H * 0.6], [W * 0.8, H * 0.65], [W * 0.5, H * 0.64], [W * 0.12, H * 0.65]], 4, true), mat.white, 0.55);
  // Naht der hinteren Schale mit zwei Goldspangen / seam of the rear shell with two gold clasps
  p.line([[W * 0.07, H * 0.25], [W * 0.88, H * 0.25]], lw(1.2), { taper: 0 });
  for (const x of [0.3, 0.64]) { const b = rrect(W * (x - 0.03), H * 0.2, W * 0.06, H * 0.1, 2); p.fill(b, GOLDF); p.line(b, lw(0.9), { closed: true, wobble: 0.1 }); }
  const strip = rrect(W * 0.2, H * 0.71, W * 0.2, H * 0.03, 2);
  p.fill(strip, TECH);
  p.line(strip, lw(0.8), { closed: true });
}
/** Eisenschuh: geschobene Reifen, goldene Kappe / sabaton: laminated hoops, a golden cap */
function paintSabaton(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.4);
  paintBootFootBase(p, { shine: 0, cap: GOLDF });
  for (let i = 0; i < 4; i++) { const x = W * (0.3 + i * 0.1); p.line(spline([[x, H * 0.1], [x + 6, H * 0.5], [x, H * 0.9]], 4), lw(1.2), { taper: 0.1, wobble: 0.2 }); p.shade(spline([[x, H * 0.1], [x + 6, H * 0.5], [x, H * 0.9]], 4).concat([[x + 9, H * 0.9], [x + 15, H * 0.5], [x + 9, H * 0.1]]), 0.84, 0.9); }
  p.fill(spline([[W * 0.76, H * 0.42], [W * 0.9, H * 0.44], [W * 0.9, H * 0.5], [W * 0.76, H * 0.49]], 3, true), mat.white, 0.5);
}
/** Ellbogenkachel / elbow cop */
function paintElbow(p: Pen): void {
  const W = p.w, c = W / 2, lw = lineScale(W / 0.16);
  goldDisc(p, c, c, W * 0.47, lw(1.4), GOLDF);
  p.spot(c, c, W * 0.34, WHITE);
  p.line(arc(c, c, W * 0.34, W * 0.34, 0, Math.PI * 2, 22), lw(1.1), { closed: true, wobble: 0.1 });
  p.fill(starPts(c, c, 4, W * 0.24, W * 0.07), GOLDF);
  p.line(starPts(c, c, 4, W * 0.24, W * 0.07), lw(0.8), { closed: true });
}
/** Klinge (s von der Parierstange zur Spitze, t rundum; Grate bei 0 und 0.5, Schneiden bei 0.25 und 0.75): je Seite eine helle und eine dunkle Facette, Lorbeer am Ansatz / blade: one light and one dark facet per side, laurel at the root */
function paintBlade(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.9);
  for (const [y0, y1] of [[0, 0.25], [0.5, 0.75]]) p.shade([[0, H * y0], [W, H * y0], [W, H * y1], [0, H * y1]], 0.8, 0.95);
  for (const y of [0.002, 0.5, 0.998]) p.line([[W * 0.01, H * y], [W * 0.985, H * y]], lw(1), { taper: 0.1 });
  for (const y of [0.125, 0.625]) leafBraid(p, [[W * 0.02, H * y], [W * 0.09, H * y], [W * 0.16, H * y]], 5, 6, 3.4, GOLDF, lw(0.8), { spread: 0.6 });
  for (const y of [0.375, 0.875]) { p.fill([[W * 0.3, H * (y - 0.04)], [W * 0.62, H * (y - 0.05)], [W * 0.6, H * (y + 0.02)], [W * 0.3, H * (y + 0.03)]], mat.white, 0.6); p.fill([[W * 0.66, H * (y - 0.045)], [W * 0.72, H * (y - 0.05)], [W * 0.71, H * (y + 0.015)], [W * 0.66, H * (y + 0.02)]], mat.white, 0.6); }
  p.line([[2, 0], [2, H]], lw(1.4), { taper: 0 });
}

/** Schulterumhang und Ruecken der Bueste, ergaenzt / the bust's back cell, extended: gold seam */
function paintBackExtra(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.9);
  p.band([[W / 2, H * 0.2], [W / 2, H + 3]], 3, GOLDF, lw(1));
}

/** Umhang aussen (s rundum, t vom Kragen zum Saum): Koenigsblau, Goldborte, der Stern im Sonnenkranz, Lorbeer, Sterne zum Saum / cape outside: royal blue, gold border, the star in the sun halo, laurel, stars towards the hem */
function paintCape(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.5);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.05, 0.86);
  paintDrapeFolds(p, CAPE_FOLDS, { top: 0.12, tone: 0.76, width: 1, line: 1.5 });
  p.shade([[0, 0], [W, 0], [W, H * 0.07], [0, H * 0.1]], 0.7, 0.9);
  // Borte an Saum und Kanten, innen eine feine Linie / border at hem and edges, a fine line inside
  p.band([[-4, H - 9], [W + 4, H - 9]], 9, GOLDF, lw(1.3));
  for (const x of [6, W - 6]) p.band([[x, -4], [x, H + 4]], 8, GOLDF, lw(1.3));
  p.line([[20, 6], [20, H - 22], [W - 20, H - 22], [W - 20, 6]], lw(1), { taper: 0.02, wobble: 0.3 });
  // Stern im Sonnenkranz, darunter Lorbeer / star in the sun halo, laurel below
  const cx = W * 0.5, cy = H * 0.4, r = H * 0.13;
  for (let i = 0; i < 24; i++) { const a = (i / 24) * Math.PI * 2, r0 = r * 1.5, r1 = r * (i % 2 ? 1.78 : 2.1); p.mark([[cx + Math.cos(a) * r0, cy + Math.sin(a) * r0], [cx + Math.cos(a) * r1, cy + Math.sin(a) * r1]], lw(3.4), GOLDF, 1, { taper: 0.45 }); }
  paintEmblem(p, 'alvenia', cx, cy, r * 1.3, GOLDF, lw(1.1));
  p.fill(starPts(cx, cy, 4, r * 0.62, r * 0.17), WHITE);
  p.line(starPts(cx, cy, 4, r * 0.62, r * 0.17), lw(1), { closed: true, wobble: 0.1 });
  for (const s of [-1, 1]) leafBraid(p, spline([[cx + s * r * 0.5, cy + r * 2.5], [cx + s * r * 1.8, cy + r * 2.2], [cx + s * r * 2.6, cy + r * 1.2]], 8), 9, 15, 8, GOLDF, lw(1.1), { spread: 0.66 });
  const R = rng(11);
  for (let i = 0; i < 16; i++) { const x = W * (0.07 + 0.86 * R()), y = H * (0.7 + 0.2 * R()); patch(p, starPts(x, y, 4, 6 + 4 * R(), 1.8), GOLD_L, lw(0.8)); }
}
/** Umhang innen: helles Futter mit Falten / cape inside: light lining with folds */
function paintCapeIn(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.5);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 0.8, 1.02);
  paintDrapeFolds(p, CAPE_FOLDS, { phase: 0.25, side: -1, top: 0.16, tone: 0.8, width: 1, line: 1.2 });
  p.band([[-4, H - 6], [W + 4, H - 6]], 7, GOLDF, lw(1.2));
  for (const x of [5, W - 5]) p.band([[x, -4], [x, H + 4]], 6, GOLDF, lw(1.1));
}
/** Wappenstreifen vorn (s quer, t vom Guertel zur Spitze): Blau, Goldborte, weisser Stern im Kranz, Quaste / tabard strip at the front: blue, gold border, a white star in a ring, tassel */
function paintStrip(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.3);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.02, 0.88);
  p.shade([[0, 0], [W, 0], [W, H * 0.06], [0, H * 0.06]], 0.7, 0.9);
  for (const x of [5, W - 5]) p.band([[x, -4], [x, H * 0.84]], 6, GOLDF, lw(1.2));
  p.band([[5, H * 0.84], [W / 2, H - 6], [W - 5, H * 0.84]], 6, GOLDF, lw(1.2));
  p.band([[W / 2, -3], [W / 2, H * 0.22]], 4, GOLDF, lw(1));
  const cx = W / 2, cy = H * 0.42, r = W * 0.26;
  p.mark(arc(cx, cy, r, r, 0, Math.PI * 2, 30), lw(3), GOLDF, 1, { closed: true, wobble: 0.1 });
  p.line(arc(cx, cy, r + lw(1.6), r + lw(1.6), 0, Math.PI * 2, 30), lw(0.9), { closed: true, wobble: 0.1 });
  p.fill(starPts(cx, cy, 4, r * 0.82, r * 0.22), WHITE);
  p.line(starPts(cx, cy, 4, r * 0.82, r * 0.22), lw(1.1), { closed: true, wobble: 0.1 });
  for (const s of [-1, 1]) fold(p, spline([[cx + s * W * 0.2, H * 0.08], [cx + s * W * 0.24, H * 0.4], [cx + s * W * 0.18, H * 0.78]], 4), lw(1.1), 4 * s, 0.8);
  for (const y of [0.62, 0.7]) patch(p, starPts(cx, H * y, 4, 5, 1.6), GOLD_L, lw(0.8));
}

function bodyCells(m: MoodArt): Cell[] {
  const fix = noFade(['chest', 'back', 'side'], { back: paintBackExtra });
  return [
    ...alvenia.cells(m).map((c) => (HEAD_CELLS.has(c.name) ? tiny(c) : fix(c))),
    // doppelte Dichte: der Wappenrock steht in der Nahaufnahme der Haende direkt unter den scharfen Bahnen der Bueste
    // double density: in the close-up of the hands the tabard sits right below the bust's crisp panels
    scaled({ name: 'tunic', w: 440, h: 96, paint: paintTunic }, 2),
    { name: 'fauld', w: 440, h: 120, paint: paintFauld },
    { name: 'belt', w: 352, h: 28, paint: paintBelt },
    { name: 'buckle', w: 64, h: 64, paint: paintBuckle },
    { name: 'sleeve', w: 304, h: 144, paint: paintArm },
    { name: 'cuff', w: 64, h: 144, paint: paintCuff },
    scaled({ name: 'glove', w: 96, h: 112, paint: paintGauntlet }, 1.3),
    scaled({ name: 'finger', w: 64, h: 32, paint: paintFinger }, 1.3),
    { name: 'cuisse', w: 296, h: 160, paint: paintCuisse },
    { name: 'knee', w: 72, h: 80, paint: paintKnee },
    { name: 'elbow', w: 64, h: 64, paint: paintElbow },
    { name: 'greave', w: 208, h: 144, paint: paintGreave },
    { name: 'sabaton', w: 144, h: 112, paint: paintSabaton },
    { name: 'blade', w: 400, h: 48, paint: paintBlade },
  ];
}
function capeCells(): Cell[] {
  return [
    { name: 'cape', w: 784, h: 520, design: [560, 800], paint: paintCape },
    { name: 'capeIn', w: 640, h: 336, paint: paintCapeIn },
    { name: 'strip', w: 144, h: 400, paint: paintStrip },
  ];
}

// ---------- Mimik / expressions ----------

const NEUTRAL = moodArt('neutral', alvenia.side ?? 1);
export const FACES: Record<string, MoodArt> = {
  neutral: NEUTRAL,
  // Akt VI (F01): der Befehl im Zorn, die Zeichnung der Bueste in der Stimmung 'angry' (Brauen tief, Zornesfalten, Mund offen)
  // act VI (F01): the order given in anger, the bust's drawing in the 'angry' mood (brows low, frown lines, mouth open)
  order: moodArt('angry', alvenia.side ?? 1),
  // streng: Lider schmal, Brauen innen tief / stern: lids narrow, brows low inside
  narrow: { ...NEUTRAL, browIn: () => -0.045, browOut: () => 0.015, upper: () => 0.2, lower: () => 0.2, iris: 0.97, frown: 0.9, forehead: 0.4 },
  narrowhalf: { ...NEUTRAL, browIn: () => -0.022, browOut: () => 0.008, upper: () => 0.1, lower: () => 0.1, iris: 0.985, frown: 0.55, forehead: 0.38 },
  // Augen geschlossen (Gebet, Blinzeln) / eyes closed (prayer, blink)
  blink: { ...NEUTRAL, upper: () => 0.66, lower: () => 0.24, browIn: () => -0.01, browOut: () => -0.006 },
};
export const headAtlas = (face: string): string => (face === 'neutral' ? 'fig-alvenia-head' : `fig-alvenia-head-${face}`);
const BODY_ATLAS = 'fig-alvenia-body', CAPE_ATLAS = 'fig-alvenia-cape';
const defineHead = (face: string): AtlasLayout => defineHeadAtlas(headAtlas(face), alvenia.cells(FACES[face]), TORSO_CELLS);

// ---------- Aufbau / build ----------

function body(H: Human, A: AtlasLayout): void {
  const { b, sk, rig } = H;
  const bust = new Bust(alvenia, A, NEUTRAL, rule);
  const spine = sk.chain(['root', 'spine', 'chest'], 0.07);
  sk.part(spine, () => addKeepingFx(b, bust.part('chest')));
  sk.part('chest', () => addKeepingFx(b, bust.part('collar')));
  sk.part(sk.chain(['chest', 'neck', 'head'], [0.05, 0.045, 0.05]), () => addKeepingFx(b, bust.part('neck')));
  // Schulterumhang: zur Mitte an der Brust, ueber der Schulter am Schluesselbein, aussen folgt er dem Oberarm
  // shoulder cape: at the chest towards the middle, on the clavicle over the shoulder, following the upper arm outside
  const ids = { cL: rig.id('clavL'), cR: rig.id('clavR'), aL: rig.id('armL'), aR: rig.id('armR') };
  sk.part((p) => {
    const ax = Math.abs(p.x), L = p.x > 0;
    if (ax < 0.3) return [L ? ids.cL : ids.cR, smooth(0.1, 0.22, ax), 0];
    return [L ? ids.aL : ids.aR, 0.72 * smooth(0.3, 0.44, ax) * smooth(0.36, 0.14, p.y), 0];
  }, () => addKeepingFx(b, bust.part('mantle')));

  trunk(H, { region: A.get('tunic'), color: BLUE, rows: rowsBetween(ROWS, 0, TUNIC_END), beltY: -9 });
  trunk(H, { region: A.get('fauld'), color: WHITE, rows: rowsBetween(ROWS, -0.24, HEM), beltY: BELT_Y[0], follow: 0.55, crease: 0.8 });
  belt(H, ROWS, BELT_Y[0], BELT_Y[1], A.get('belt'), GOLDF, 0.022, 0.6);
  sk.part('root', () => {
    const q = trunkAt(ROWS, 0, (BELT_Y[0] + BELT_Y[1]) / 2);
    stud(b, A, q.p.clone().addScaledVector(q.n, 0.024), q.n, 0.062, 0.014, 'buckle', GOLDF, 0.6, 22);
    gemDome(b, A, q.p.clone().addScaledVector(q.n, 0.04), q.n, 0.02, 0.012, TECH, 1);
  });

  legs(H, { trouser: A.get('cuisse'), color: WHITE, flare: 0.15, bulk: 0.94, crease: 0.5 });
  boots(H, { shaft: A.get('greave'), foot: A.get('sabaton'), color: WHITE, soleColor: GOLD_D, gloss: 0.5, size: 0.95 });
  arms(H, { sleeve: A.get('sleeve'), cuff: A.get('cuff'), color: WHITE, cuffColor: WHITE, bulk: 0.86, cuffLen: 0.19, cuffGrow: 0.012, cuffFlare: 0.04, crease: 0.5 });
  hands(H, { back: A.get('glove'), finger: A.get('finger'), color: WHITE });
  for (const [S, s] of [['L', 1], ['R', -1]] as [string, number][]) {
    // Kniekachel am Unterschenkel, Ellbogenkachel am Unterarm / knee cop on the lower leg, elbow cop on the forearm
    sk.part(`knee${S}`, () => {
      const c = rig.point(`knee${S}`, [0, -0.01, 0.112]), n = rig.dir(`knee${S}`, [0, 0.05, 1]), up = rig.dir(`knee${S}`, [0, 1, 0]);
      b.add(plate(c, n, up, 0.2, 0.2, 0.108, { region: A.get('knee'), back: A.get('blank'), color: WHITE, thick: 0.016, bulge: 0.024, point: 0.35 }), null, { crease: 1, gloss: 0.5 });
    });
    sk.part(`elbow${S}`, () => {
      const c = rig.point(`elbow${S}`, [s * 0.03, 0.0, -0.085]), n = rig.dir(`elbow${S}`, [s * 0.35, 0, -1]);
      stud(b, A, c, n, 0.062, 0.022, 'elbow', GOLDF, 0.6, 18);
    });
  }
  sword(H, A);
}

/** Schwert am Schwertknochen: Klinge mit Grat, Hohlkehle als Leuchtstreifen, Parierstange mit Stein, Griff, Scheibenknauf / sword on the sword bone: ridged blade, the fuller as a light strip, cross-guard with a gem, grip, wheel pommel */
function sword(H: Human, A: AtlasLayout): void {
  const { b, sk, rig } = H;
  const pt = (x: number, y: number, z = 0) => rig.point('sword', [x, y, z]);
  const out = rig.dir('sword', [0, 0, 1]), side = rig.dir('sword', [1, 0, 0]);
  sk.part('sword', () => {
    const len = SWORD.guard - SWORD.tip;
    b.add(limb([pt(0, SWORD.guard), pt(0, SWORD.tip)], (d, a) => {
      const k = d > len - 0.3 ? Math.max(0.03, (len - d) / 0.3) : 1 - 0.12 * (d / len);
      return k / (Math.abs(Math.cos(a)) / SWORD.thick + Math.abs(Math.sin(a)) / SWORD.half);
    }, { seg: 16, step: 0.04, region: A.get('blade'), out, color: STEEL }), null, { crease: 0.9, gloss: 0.9 });
    for (const s of [-1, 1]) b.add(rod(pt(0, SWORD.guard - 0.1, s * (SWORD.thick - 0.003)), pt(0, SWORD.guard - 1.25, s * (SWORD.thick * 0.86 - 0.003)), 0.0075, A.get('blank'), TECH, { seg: 6, step: 0.2, cap0: 0.01, cap1: 0.04, out: side }), null, { crease: 0, gloss: 0.2 });
    // Parierstange: schlank, zur Klinge geschwungen, in der Mitte ein kraeftiges Mittelstueck, die Enden laufen duenn aus und
    // tragen kleine Knaeufe / cross-guard: slender, curved towards the blade, a sturdy block in the middle, the arms
    // taper and carry small finials
    const guard: THREE.Vector3[] = [];
    for (let i = 0; i <= 16; i++) { const u = (i / 16) * 2 - 1; guard.push(pt(u * 0.25, SWORD.guard + 0.01 - 0.06 * u * u * (0.6 + 0.4 * Math.abs(u)))); }
    let glen = 0;
    for (let i = 1; i < guard.length; i++) glen += guard[i].distanceTo(guard[i - 1]);
    b.add(limb(guard, (d, a) => {
      const u = Math.min(1, Math.abs(d / (glen / 2) - 1));
      const core = 0.0062 + 0.0075 * Math.max(0, 1 - u * 5) + 0.0052 * smooth(0.86, 0.97, u);
      return core * (1 + 0.3 * Math.abs(Math.sin(a)));
    }, { seg: 14, step: 0.012, region: A.get('blank'), out, color: GOLDF, cap0: 0.008, cap1: 0.008 }), null, { crease: 0.7, gloss: 0.7 });
    for (const s of [-1, 1]) gemDome(b, A, pt(0, SWORD.guard + 0.014, s * 0.022), rig.dir('sword', [0, 0, s]), 0.026, 0.014, TECH, 1);
    b.add(rod(pt(0, SWORD.guard + 0.03), pt(0, SWORD.grip), (_d, t) => 0.024 - 0.003 * Math.sin(Math.PI * t), A.get('blank'), BLUE_D, { seg: 12, step: 0.03, out }), null, { crease: 0.6, gloss: 0.2 });
    for (const y of [0.0, 0.07, 0.14]) b.add(rod(pt(0, SWORD.guard + 0.045 + y), pt(0, SWORD.guard + 0.055 + y), 0.027, A.get('blank'), GOLDF, { seg: 12, step: 0.01, out }), null, { crease: 0.6, gloss: 0.7 });
    b.add(rod(pt(0, SWORD.grip + 0.04, -0.02), pt(0, SWORD.grip + 0.04, 0.02), 0.05, A.get('blank'), GOLDF, { seg: 18, step: 0.02, cap0: 0.008, cap1: 0.008, out: side }), null, { crease: 0.8, gloss: 0.7 });
    for (const s of [-1, 1]) gemDome(b, A, pt(0, SWORD.grip + 0.04, s * 0.02), rig.dir('sword', [0, 0, s]), 0.02, 0.01, TECH, 1);
  });
}

/** Umhang und Wappenstreifen / cape and tabard strip */
function cape(H: Human, A: AtlasLayout): void {
  const { b, sk, rig } = H;
  drape(H, {
    top: (a) => { const q = torsoPoint(T, a, 0.6); return new THREE.Vector3(q.x + Math.cos(a) * 0.028, CAPE_Y.top + 0.012, q.z + Math.sin(a) * 0.028); },
    a0: Math.PI + 0.22, a1: 2 * Math.PI - 0.22, open: -0.1, yHem: CAPE_Y.hem,
    spread: (v) => 0.012 + 0.3 * Math.pow(v, 1.1), folds: CAPE_FOLDS, ripple: 0.052, kx: 1.05, kz: 1.18, back: 0.07, lift: 0.06,
    nu: 78, nv: 50, region: A.get('cape'), inner: A.get('capeIn'), thick: 0.013, color: BLUE, innerColor: LINING, crease: 0.5,
    bone: 'chest', clothTop: CAPE_Y.top - 0.14, power: 1.15,
  });
  // Wappenstreifen: haengt vorn am Guertel, laeuft unten spitz zu / tabard strip: hangs from the belt at the front, ending in a point
  const y0 = BELT_Y[0] + 0.012, y1 = -1.3, root = rig.id('root');
  sk.part((p) => [root, 1, 0.55 * Math.pow(smooth(y0 - 0.08, y1, p.y), 1.1)], () => {
    b.add(sheet((u, v) => {
      const x = (u - 0.5) * 0.3, q = trunkAt(ROWS, x, y0), drop = Math.pow(v, 0.95);
      const end = 1 - 0.16 * Math.pow(Math.abs(2 * u - 1), 1.4);
      return new THREE.Vector3(x * (1 + 0.1 * v), y0 + (y1 - y0) * drop * end, q.p.z + 0.03 + 0.05 * Math.sin(Math.PI * Math.min(1, v * 1.6)) + 0.012 * Math.cos((2 * u - 1) * Math.PI) * v);
    }, { nu: 12, nv: 30, region: A.get('strip'), back: A.get('blank'), thick: 0.011, color: BLUE, backColor: BLUE_D, flip: true }), null, { crease: 0.6 });
  });
}

export type AlveniaPart = 'body' | 'head' | 'cape';
let RIG: Rig | null = null;

/**
 * Unterseite des Kiefers in Hautton: die Bueste faerbt alles hinter der Gesichtsmitte in Haarfarbe, auch die Unterseite
 * des Kinns; im Spiel sieht das niemand, in einer Nahaufnahme steht dort ein dunkler gezackter Rand wie Bartstoppeln.
 * skin tone on the underside of the jaw: the bust colours everything behind the middle of the face in hair colour,
 * the underside of the chin included; nobody sees that in the game, in a close-up it is a dark jagged edge like stubble.
 */
function skinUnderJaw(g: THREE.BufferGeometry): THREE.BufferGeometry {
  const pos = g.getAttribute('position') as THREE.BufferAttribute, colr = g.getAttribute('color') as THREE.BufferAttribute;
  const hair = col(mix(mat.dark, mat.window, 0.35)), skin = col(shade(mix(mat.skin, mat.orange, 0.24), 0.9 * 0.9));
  const isHair = (i: number) => Math.abs(colr.getX(i) - hair.r) + Math.abs(colr.getY(i) - hair.g) + Math.abs(colr.getZ(i) - hair.b) < 0.02;
  const box = new THREE.Box3();
  for (let t = 0; t < pos.count; t += 3) if (isHair(t)) for (let k = 0; k < 3; k++) box.expandByPoint(new THREE.Vector3().fromBufferAttribute(pos, t + k));
  const zc = (box.min.z + box.max.z) / 2, yLow = box.min.y + (box.max.y - box.min.y) * 0.4;
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3();
  for (let t = 0; t < pos.count; t += 3) {
    if (!isHair(t)) continue;
    a.fromBufferAttribute(pos, t); b.fromBufferAttribute(pos, t + 1); c.fromBufferAttribute(pos, t + 2);
    n.crossVectors(b.clone().sub(a), c.clone().sub(a)).normalize();
    const m = a.clone().add(b).add(c).multiplyScalar(1 / 3);
    if (n.y < -0.2 && m.z > zc && m.y < yLow) for (let k = 0; k < 3; k++) colr.setXYZ(t + k, skin.r, skin.g, skin.b);
  }
  return g;
}
/** Skelett: der Mensch und der Schwertknochen an der rechten Hand (Bindehaltung: Klinge an der Kleinfingerseite) / skeleton: the human plus the sword bone on the right hand (bind pose: blade at the little-finger side) */
export function alveniaRig(): Rig {
  if (RIG) return RIG;
  const rig = humanRig(P);
  rig.add({ name: 'sword', parent: 'handR', offset: [0.045 * P.hand, -0.108 * P.hand, 0.01 * P.hand], kind: 'free', bind: [90, 0, 0] });
  rig.mark('swordTip', 'sword', [0, SWORD.tip, 0]);
  rig.mark('pommel', 'sword', [0, SWORD.grip + 0.04, 0]);
  return (RIG = rig);
}

export function buildAlvenia(part: AlveniaPart): THREE.BufferGeometry {
  const id = part === 'body' ? BODY_ATLAS : part === 'cape' ? CAPE_ATLAS : headAtlas('neutral');
  const A = part === 'head' ? defineHead('neutral') : heroAtlas(id, part === 'body' ? () => bodyCells(NEUTRAL) : capeCells);
  const rig = alveniaRig();
  const b = new UvBuilder(A.get('blank')), sk = new Skinner(b, rig);
  const H: Human = { b, sk, rig, P };
  if (part === 'body') body(H, A);
  else if (part === 'head') sk.part('head', () => addKeepingFx(b, skinUnderJaw(new Bust(alvenia, A, NEUTRAL, rule).part('head'))));
  else cape(H, A);
  return finish(b, sk, id, part === 'head' ? 'head' : part === 'cape' ? 'chest' : 'root', { faction: 'alvenia', part, floor: FLOOR, faces: Object.keys(FACES).map(headAtlas) });
}
export const alveniaFaceAtlas = (face: string): THREE.BufferGeometry => atlasOnlyModel(headAtlas(face), defineHead(face));
