/**
 * Nur Filmexport (Anime-Schnitt, Stufe D1): Prophet Malachar des Kults der Letzten Stunde als ganze Filmfigur und die
 * knienden Glaeubigen in roten Kutten mit Knochenmasken.
 * Film export only (anime cut, stage D1): Prophet Malachar of the Cult of the Last Hour as a full film figure and the
 * kneeling faithful in red robes with bone masks.
 *
 * Malachar: Kopf (spitze rote Kapuze mit Goldsaum, Porzellangesicht, gluehende Augen), Stehkragen, Schultermantel mit
 * der Perlenreihe, Spange und der gluehende Reliquienkasten sind die Heldenbueste des Spiels (leaderVesper.ts,
 * unveraendert, nach Teilen getrennt). Neu darunter: ein schmaler hoher Koerper, der rote Talar bis zum Boden als Tuch
 * (vorn geschlitzt, Goldborte mit dem Zeichen der Glut am Saum), das dunkle Untergewand im Schlitz, eine Kordel mit
 * Quasten, weite Aermel mit Goldstulpen, lange bleiche Haende, Sandalen. Der Schultermantel folgt den Armen ein Stueck,
 * damit er bei erhobenen Armen nicht durchstossen wird.
 * Malachar: head (pointed red hood with a gold hem, porcelain face, glowing eyes), standing collar, shoulder mantle with
 * the row of beads, clasp and the glowing reliquary are the game's hero bust (leaderVesper.ts, unchanged, split into
 * pieces). New below: a slender tall body, the red robe to the floor as cloth (slit at the front, a gold border with
 * the ember sign at the hem), the dark undergown in the slit, a cord with tassels, wide sleeves with gold cuffs, long
 * pale hands, sandals. The shoulder mantle follows the arms a little so raised arms do not pierce it.
 *
 * Glaeubiger (fig_cult_kneel): gebaut in der knienden Haltung (auf den Fersen sitzend): die Kutte faellt als Huegel
 * ueber Schenkel und Fersen auf den Boden, darueber Rumpf, Arme und Kopf am Skelett (verbeugen, Arme heben). Spitze
 * Kapuze, Knochenmaske mit dunklen Augenhoehlen, in denen die Glut steht. Ein Atlas 'fig-cult' fuer alle.
 * Faithful (fig_cult_kneel): built in the kneeling posture (sitting on the heels): the robe falls as a mound over thighs
 * and heels onto the ground, above it trunk, arms and head on the skeleton (bowing, raising the arms). A pointed hood, a
 * bone mask with dark eye sockets holding the ember. One atlas 'fig-cult' for all.
 */
import * as THREE from 'three';
import { mix, rng, shade } from '../../../src/render/models/kit';
import { look, mat } from '../../../src/render/models/look';
import { atlasDef, defineAtlas, hasAtlas, spline, type Cell, type Pen, type Pt } from '../../../src/render/models/inked/atlas';
import { paintEmblem } from '../../../src/render/models/inked/emblem';
import { vesper } from '../../../src/render/models/inked/leaderVesper';
import { sheet, type TorsoSpec } from '../../../src/render/models/inked/leaderKit';
import { fold, GOLD, GOLD_DARK, GOLD_LIGHT, lineScale, moodArt, type MoodArt } from '../../../src/render/models/inked/leaderPaint';
import { UvBuilder, type AtlasLayout } from '../../../src/render/models/inked/uvkit';
import { limb, Skinner, smooth, ell, type Rig, type SkinFn } from './figureKit';
import { arms, boots, floorY, hands, HERO, humanRig, legs, trunk, trunkPoint, type Human, type HumanProp, type TrunkRow } from './figureHuman';
import { finish } from './figureKorvat';
import {
  addKeepingFx, atlasOnlyModel, Bust, defineHeadAtlas, drape, heroAtlas, noFade, paintBootFootBase, paintBootShaftBase, paintDrapeFolds, paintLegBase, paintSkinFinger,
  paintSkinHand, paintSleeveBase, rowsBetween, scaled, shellPoint, tiny, type BustPiece,
} from './figureLead';

const L = look('vesper');
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
/** Oberkoerper der Bueste (Abschrift von T in leaderVesper.ts) / the bust's torso (copy of T in leaderVesper.ts) */
const T: TorsoSpec = { w: 0.43, d: 0.21, h: 0.33, slope: 0.1, neckR: 0.1, rise: 0.055, square: 0.24, z: -0.01, chest: 0.018 };
const E = 2 + T.square! * 4;
const SKIN = mix(mat.bone, mat.paper, 0.35);
/** Haende: bleich wie das Gesicht, etwas waermer, damit sie nicht wie Handschuhe wirken / hands: pale as the face, a little warmer so they do not read as gloves */
const HAND = mix(SKIN, mat.skin, 0.4);
const RED = L.primary;
const RED_DEEP = mix(L.primary, mat.ink, 0.62);
const ROBE = shade(L.primary, 0.92);
const ROBE_IN = mix(L.primary, mat.ink, 0.5);
const UNDER = mix(mat.dark, RED_DEEP, 0.55);
const EMBER = mix(mat.gold, L.secondary, 0.3);
const CORD = mix(mat.gold, L.secondary, 0.15);
const SANDAL = shade(mat.wood, 0.6);

/** hoher schmaler Mann: lange Beine, schmale Hueften / a tall slender man: long legs, narrow hips */
const P: HumanProp = { ...HERO, hipX: 0.13, thigh: 0.8, shin: 0.72, shoulder: [0.31, 0.2, -0.012], clav: [0.09, 0.32, -0.012], upperArm: 0.5, foreArm: 0.44, hand: 1.02 };
export const FLOOR = floorY(P);
const HEM = -0.6;
const ROWS: TrunkRow[] = [
  [0, T.w * 0.86, T.d * 0.92, -0.01, E], [-0.1, 0.33, 0.19, -0.01, 2.8], [-0.2, 0.3, 0.18, -0.01, 2.6], [-0.3, 0.3, 0.18, -0.008, 2.5], [-0.45, 0.32, 0.19, -0.008, 2.5], [HEM, 0.33, 0.2, -0.01, 2.5],
];
const CORD_Y = -0.24;
/** Talar: Ansatz an der Schale der Bueste (unter dem Mantel), Saum knapp ueber dem Boden / robe: attached at the bust's shell (below the mantle), hem just above the floor */
const ROBE_HEM = FLOOR + 0.05, ROBE_FOLDS = 11, ROBE_G = 0.16;

const HEAD_CELLS = new Set(['face', 'scalp', 'hood', 'hoodIn']);
const TORSO_CELLS = new Set(['chest', 'back', 'side', 'top', 'neck', 'mantle', 'collar', 'clasp', 'stud', 'lantern', 'pane']);
function rule(p: BustPiece): string {
  if (p.has(...HEAD_CELLS)) return 'head';
  if (p.has('neck')) return 'neck';
  if (p.has('mantle')) return 'mantle';
  if (p.has('collar')) return 'collar';
  return p.c.y > 0.55 ? 'head' : 'chest';
}

// ---------- Zeichnung / drawing ----------

/** Zeichen der Glut als Goldstickerei / the ember sign as gold embroidery */
function emberSign(p: Pen, x: number, y: number, r: number, lw: (n: number) => number): void {
  paintEmblem(p, 'vesper', x, y, r, GOLD_DARK, lw(0.9));
}
/** Talar aussen: Faltentaeler, Goldborte am Saum mit Zeichen, Borte an den Vorderkanten / robe outside: fold valleys, gold border at the hem with signs, border at the front edges */
function paintRobe(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 3.2);
  p.gradient(0, 0, W, H * 0.25, [0, 0], [0, H * 0.25], 0.82, 1);
  paintDrapeFolds(p, ROBE_FOLDS, { tone: 0.74, top: 0.08 });
  p.band([[-4, H - 26], [W + 4, H - 26]], 22, GOLD, lw(1.4));
  p.fill([[-4, H - 14], [W + 4, H - 14], [W + 4, H + 4], [-4, H + 4]], RED_DEEP, 0.95);
  for (let i = 0; i < 22; i++) emberSign(p, ((i + 0.5) / 22) * W, H - 26, 7, lw);
  for (const x of [8, W - 8]) p.band([[x, -4], [x, H + 4]], 12, GOLD, lw(1.3));
  // Saum vom Boden beschmutzt / hem soiled by the ground
  p.shade([[0, H - 6], [W, H - 6], [W, H], [0, H]], 0.7, 0.9);
}
function paintRobeIn(p: Pen): void {
  const W = p.w, H = p.h;
  p.gradient(0, 0, W, H, [0, 0], [0, H], 0.7, 0.9);
  paintDrapeFolds(p, ROBE_FOLDS, { tone: 0.8, top: 0.1, line: 1.1 });
}
/** Untergewand: dunkel, zwei Goldbahnen und Zeichen auf der Mitte / undergown: dark, two gold lanes and signs on the centre */
function paintUnder(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.6), cx = W * 0.5;
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.0, 0.82);
  for (const s of [-1, 1]) p.band([[cx + s * W * 0.06, -4], [cx + s * W * 0.065, H + 4]], 9, GOLD_DARK, lw(1.1));
  for (let i = 0; i < 6; i++) emberSign(p, cx, H * (0.2 + i * 0.13), 9, lw);
  const R = rng(17);
  for (let i = 0; i < 9; i++) { const x = W * (0.06 + 0.88 * i / 8); if (Math.abs(x - cx) < W * 0.1) continue; fold(p, spline([[x, H * 0.05], [x + (R() - 0.5) * 8, H * 0.5], [x + (R() - 0.5) * 12, H * 0.97]], 4), lw(1.2), 6, 0.78, i % 2 ? 1 : -1); }
}
/** Rumpf unter der Bueste: rotes Gewand, Mittelnaht mit Borte, Falten zur Kordel / trunk below the bust: red gown, centre seam with a border, folds towards the cord */
function paintTunic(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.6), ty = (y: number) => (y / HEM) * H;
  for (const s of [-1, 1]) p.band([[W * 0.5 + s * W * 0.04, -3], [W * 0.5 + s * W * 0.04, H + 3]], 7, GOLD_DARK, lw(1.1));
  const R = rng(23);
  for (let i = 0; i < 12; i++) {
    const x = W * (0.03 + 0.94 * (i / 11)) + (R() - 0.5) * 8;
    if (Math.abs(x - W * 0.5) < 26) continue;
    fold(p, spline([[x, ty(-0.06)], [x + (R() - 0.5) * 5, ty(-0.14)], [x, ty(CORD_Y + 0.02)]], 4), lw(1.1), 4, 0.8, i % 2 ? 1 : -1);
    fold(p, spline([[x, ty(CORD_Y - 0.04)], [x + (R() - 0.5) * 6, ty(-0.45)], [x + (R() - 0.5) * 8, H - 2]], 4), lw(1.2), 5, 0.8, i % 2 ? 1 : -1);
  }
  p.shade([[0, 0], [W, 0], [W, ty(-0.03)], [0, ty(-0.03)]], 0.72, 0.85);
}
function paintCord(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.6);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.2, 0.8);
  for (let i = 0; i < 40; i++) { const x = (i / 40) * W; p.line([[x, 1], [x + H * 0.6, H - 1]], lw(1), { taper: 0.1 }); }
}
function paintSleeve(p: Pen): void {
  paintSleeveBase(p, {});
  const W = p.w, H = p.h, lw = lineScale(W / 1.1);
  p.band([[W - 18, -4], [W - 18, H + 4]], 8, GOLD_DARK, lw(1.1));
}
/** Stulpe: Goldbrokat mit Zeichen / cuff: gold brocade with signs */
function paintCuff(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.5);
  p.fill([[0, 0], [W, 0], [W, H], [0, H]], GOLD, 1);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.1, 0.78);
  for (let i = 0; i < 6; i++) emberSign(p, ((i + 0.5) / 6) * W, H * 0.5, H * 0.24, lw);
  for (const y of [5, H - 5]) p.line([[0, y], [W, y]], lw(1.2), { taper: 0 });
}
function paintTrousers(p: Pen): void { paintLegBase(p, { folds: 5, tone: 0.9 }); }
function paintSandal(p: Pen): void { paintBootFootBase(p, { shine: 0.2 }); }
function paintStrap(p: Pen): void { paintBootShaftBase(p, { shine: 0.1 }); }

function bodyCells(m: MoodArt): Cell[] {
  const K = 1.4;
  return [
    ...vesper.cells(m).map((c) => (HEAD_CELLS.has(c.name) ? tiny(c) : noFade(['chest', 'back', 'side'])(c))),
    ...([
      { name: 'tunic', w: 400, h: 200, paint: paintTunic },
      { name: 'cord', w: 256, h: 24, paint: paintCord },
      { name: 'sleeve', w: 176, h: 96, paint: paintSleeve },
      { name: 'cuff', w: 176, h: 64, paint: paintCuff },
      { name: 'hand', w: 64, h: 72, design: [48, 56], paint: paintSkinHand },
      { name: 'finger', w: 56, h: 32, design: [40, 24], paint: (p: Pen) => paintSkinFinger(p, HAND) },
      { name: 'trousers', w: 144, h: 80, paint: paintTrousers },
      { name: 'bootShaft', w: 96, h: 64, paint: paintStrap },
      { name: 'bootFoot', w: 112, h: 80, paint: paintSandal },
    ] as Cell[]).map((c) => scaled(c, K)),
  ];
}
function robeCells(): Cell[] {
  return [
    { name: 'robe', w: 992, h: 440, paint: paintRobe },
    { name: 'robeIn', w: 704, h: 264, paint: paintRobeIn },
    { name: 'under', w: 256, h: 264, paint: paintUnder },
  ];
}

// ---------- Mimik / expressions ----------

const NEUTRAL = moodArt('neutral', vesper.side ?? 1);
export const FACES: Record<string, MoodArt> = {
  neutral: NEUTRAL,
  // Verzueckung: Lider weit, Brauen hoch, Mund leicht offen / rapture: lids wide, brows up, mouth slightly open
  rapture: { ...NEUTRAL, browIn: () => 0.05, browOut: () => 0.03, upper: () => -0.18, lower: () => -0.1, open: 0.35, frown: 0, forehead: 0.7 },
};
export const headAtlas = (face: string): string => (face === 'neutral' ? 'fig-vesper-head' : `fig-vesper-head-${face}`);
const BODY_ATLAS = 'fig-vesper-body', ROBE_ATLAS = 'fig-vesper-robe';
const defineHead = (face: string): AtlasLayout => defineHeadAtlas(headAtlas(face), vesper.cells(FACES[face]), TORSO_CELLS);

// ---------- Aufbau / build ----------

/** Gewichte des Schultermantels: aussen folgt er dem Oberarm ein Stueck / weights of the shoulder mantle: on the outside it follows the upper arm a little */
function mantleSkin(H: Human): SkinFn {
  const { rig } = H, chest = rig.id('chest');
  return (p) => {
    const ax = Math.abs(p.x), w = 0.55 * smooth(0.16, 0.36, ax) * smooth(0.1, 0.3, p.y);
    if (w < 0.02) return [chest, 1, 0];
    return [rig.id(p.x > 0 ? 'armL' : 'armR'), w, 0];
  };
}

function body(H: Human, A: AtlasLayout): void {
  const { b, sk, rig } = H;
  const bust = new Bust(vesper, A, NEUTRAL, rule);
  const spine = sk.chain(['root', 'spine', 'chest'], 0.07);
  sk.part(spine, () => addKeepingFx(b, bust.part('chest')));
  sk.part('chest', () => addKeepingFx(b, bust.part('collar')));
  sk.part(mantleSkin(H), () => addKeepingFx(b, bust.part('mantle')));
  sk.part(sk.chain(['chest', 'neck', 'head'], [0.05, 0.045, 0.05]), () => addKeepingFx(b, bust.part('neck')));
  trunk(H, { region: A.get('tunic'), color: RED_DEEP, rows: rowsBetween(ROWS, 0, HEM), beltY: CORD_Y, follow: 0.5 });
  // Kordel um die Taille mit zwei haengenden Enden und Quasten / cord around the waist with two hanging ends and tassels
  sk.part(spine, () => {
    b.add(sheet((u, v) => {
      const a = 1.5 * Math.PI - u * 2 * Math.PI, q = trunkPoint(ROWS, a, CORD_Y - 0.02 * v), r = Math.hypot(q.x, q.z + 0.01) || 1;
      return V(q.x * (1 + 0.016 / r), q.y, (q.z + 0.01) * (1 + 0.016 / r) - 0.01);
    }, { nu: 48, nv: 2, region: A.get('cord'), closedU: true, color: CORD }), null, { crease: 0.8, gloss: 0.4 });
  });
  sk.part((p) => [rig.id('root'), 1, 0.5 * smooth(CORD_Y, CORD_Y - 0.5, p.y)], () => {
    for (const [x, len] of [[0.07, 0.5], [0.13, 0.42]] as [number, number][]) {
      const q = trunkPoint(ROWS, Math.acos(Math.min(0.95, x / 0.3)), CORD_Y);
      const top = V(q.x, CORD_Y - 0.02, q.z + 0.03), bot = V(q.x + 0.02, CORD_Y - len, q.z + 0.05);
      b.add(limb([top, bot], () => 0.011, { seg: 8, step: 0.04, region: A.get('blank'), out: V(0, 0, 1), color: CORD }), null, { crease: 0.8 });
      b.add(limb([bot, bot.clone().add(V(0, -0.09, 0.005))], (d) => 0.014 + 0.022 * smooth(0.0, 0.09, d), { seg: 10, step: 0.015, region: A.get('blank'), out: V(0, 0, 1), color: GOLD, cap0: 0.01, cap1: 0.01 }), null, { crease: 0.8, gloss: 0.4 });
    }
  });
  legs(H, { trouser: A.get('trousers'), color: UNDER, flare: 0.1, bulk: 0.86 });
  boots(H, { shaft: A.get('bootShaft'), foot: A.get('bootFoot'), color: SANDAL, soleColor: shade(SANDAL, 0.6), gloss: 0.15, height: 0.18, size: 0.98, sole: 1.2 });
  arms(H, { sleeve: A.get('sleeve'), cuff: A.get('cuff'), color: ROBE, cuffColor: GOLD, bulk: 1.0, cuffLen: 0.15, cuffGrow: 0.014, cuffFlare: 0.035 });
  hands(H, { back: A.get('hand'), finger: A.get('finger'), color: HAND });
}

/** Talar: an der Schale der Bueste, vorn geschlitzt; darunter das Untergewand / robe: at the bust's shell, slit at the front; below it the undergown */
function robe(H: Human, A: AtlasLayout): void {
  const spine = H.sk.chain(['root', 'spine', 'chest'], 0.07);
  drape(H, {
    top: (a) => shellPoint(T, a, 0.02, 0.012),
    a0: Math.PI / 2 + ROBE_G, a1: 2.5 * Math.PI - ROBE_G, open: 0.22, yHem: ROBE_HEM,
    spread: (v) => 0.012 + 0.27 * Math.pow(v, 1.3), folds: ROBE_FOLDS, ripple: 0.034, kx: 0.96, kz: 1.02, back: 0.07, lift: 0.0,
    nu: 120, nv: 56, region: A.get('robe'), inner: A.get('robeIn'), thick: 0.014, color: ROBE, innerColor: ROBE_IN, crease: 0.5,
    bone: 'root', clothTop: -0.25, power: 1.2, skin: spine,
  });
  // Untergewand im Schlitz: schmale Bahn vorn vom Rumpf bis zum Boden / undergown in the slit: a narrow lane in front from the trunk to the floor
  drape(H, {
    top: (a) => { const q = trunkPoint(ROWS, a, -0.1); return V(q.x, -0.1, q.z + 0.004); },
    a0: Math.PI / 2 - 0.85, a1: Math.PI / 2 + 0.85, open: -0.1, yHem: ROBE_HEM + 0.02,
    spread: (v) => 0.004 + 0.2 * Math.pow(v, 1.2), folds: 4, ripple: 0.018, kx: 1.0, kz: 1.0, back: 0.0,
    nu: 36, nv: 40, region: A.get('under'), inner: A.get('blank'), thick: 0.01, color: UNDER, innerColor: shade(UNDER, 0.7), crease: 0.5,
    bone: 'root', clothTop: -0.3, power: 1.2, skin: spine,
  });
}

export type VesperPart = 'body' | 'head' | 'robe';
let RIG: Rig | null = null;
export function vesperRig(): Rig { return (RIG ??= humanRig(P)); }

/** Ein Teil der Figur nach dem Vertrag der gezeichneten Einheiten / one piece of the figure following the inked units' contract */
export function buildVesper(part: VesperPart): THREE.BufferGeometry {
  const id = part === 'body' ? BODY_ATLAS : part === 'robe' ? ROBE_ATLAS : headAtlas('neutral');
  const A = part === 'head' ? defineHead('neutral') : heroAtlas(id, part === 'body' ? () => bodyCells(NEUTRAL) : robeCells);
  const rig = vesperRig();
  const b = new UvBuilder(A.get('blank')), sk = new Skinner(b, rig);
  const H: Human = { b, sk, rig, P };
  if (part === 'body') body(H, A);
  else if (part === 'head') sk.part('head', () => addKeepingFx(b, new Bust(vesper, A, NEUTRAL, rule).part('head')));
  else robe(H, A);
  return finish(b, sk, id, part === 'head' ? 'head' : 'root', { faction: 'vesper', part, floor: FLOOR, faces: Object.keys(FACES).map(headAtlas), glow: [[EMBER.r, EMBER.g, EMBER.b]] });
}
export const vesperFaceAtlas = (face: string): THREE.BufferGeometry => atlasOnlyModel(headAtlas(face), defineHead(face));

// ---------- Glaeubige / the faithful ----------

export const CULT_ATLAS = 'fig-cult';
/** Mann der Menge (wie figureCivil.MAN) / a man of the crowd */
const CP: HumanProp = { ...HERO, thigh: 0.74, shin: 0.67, shoulder: [0.3, 0.235, -0.012], clav: [0.09, 0.33, -0.012], hand: 0.95 };
/** kniend auf den Fersen: Hueftgelenk 0,78 ueber dem Boden / kneeling on the heels: hip joint 0.78 above the floor */
export const CULT_FLOOR = CP.hipY - 0.78;
const BONE = mix(mat.bone, mat.paper, 0.2);
const KUTTE = mix(L.primary, mat.red, 0.25);
const KUTTE_DARK = mix(L.primary, mat.ink, 0.45);
const ASH_SKIN = mix(mix(mat.skin, mat.bone, 0.4), mat.ink, 0.12);
const C_ROWS: TrunkRow[] = [[0.365, 0.105, 0.1, -0.012, 2], [0.335, 0.2, 0.125, -0.012, 2.2], [0.3, 0.3, 0.15, -0.012, 2.5], [0.24, 0.33, 0.175, -0.01, 2.7], [0.1, 0.32, 0.19, -0.006, 2.7],
  [-0.08, 0.3, 0.186, -0.004, 2.6], [-0.22, 0.29, 0.182, -0.002, 2.5], [-0.34, 0.31, 0.19, -0.004, 2.5]];
const C_HEAD: [number, number, number] = [0, 0.665, 0.03], C_HR: [number, number, number] = [0.162, 0.186, 0.165];

/** Kutte am Rumpf: grobes Tuch, Naehte, Flicken / robe on the trunk: coarse cloth, seams, patches */
function paintKutte(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.3), R = rng(41);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.04, 0.86);
  for (let i = 0; i < 12; i++) { const x = W * (0.04 + 0.92 * i / 11) + (R() - 0.5) * 8; fold(p, spline([[x, H * 0.1], [x + (R() - 0.5) * 6, H * 0.55], [x + (R() - 0.5) * 9, H * 0.98]], 4), lw(1.2), 5, 0.78, i % 2 ? 1 : -1); }
  p.stitch([[W * 0.5, 2], [W * 0.5, H - 2]], 4, 3.2, 1.1, 0.55);
  const q: Pt[] = [[W * 0.2, H * 0.45], [W * 0.29, H * 0.44], [W * 0.3, H * 0.6], [W * 0.21, H * 0.61]];
  p.shade(q, 0.82, 0.9);
  p.stitch([...q, q[0]], 3, 2.6, 1, 0.5);
  // Seilguertel / rope belt
  p.band([[-4, H * 0.82], [W + 4, H * 0.84]], 9, mix(mat.sand, mat.wood, 0.4), lw(1.1));
}
/** Kuttenhuegel ueber Schenkeln und Fersen: s rundum, t von der Taille zum Boden; Falten laufen radial / robe mound over thighs and heels */
function paintMound(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 3.0), R = rng(43);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.0, 0.8);
  for (let i = 0; i < 16; i++) {
    const x = W * ((i + 0.5) / 16) + (R() - 0.5) * 10;
    fold(p, spline([[x, H * (0.15 + R() * 0.2)], [x + (R() - 0.5) * 10, H * 0.6], [x + (R() - 0.5) * 16, H * 0.96]], 4), lw(1.3), 7, 0.76, i % 2 ? 1 : -1);
  }
  p.shade([[0, H - 10], [W, H - 10], [W, H], [0, H]], 0.66, 0.9);
  p.line([[0, H - 10], [W, H - 10]], lw(1.1), { taper: 0, wobble: 0.6 });
}
function paintHood(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.0), R = rng(45);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.05, 0.82);
  for (let i = 0; i < 9; i++) { const x = W * ((i + 0.5) / 9); fold(p, spline([[x, H * 0.1], [x + (R() - 0.5) * 6, H * 0.5], [x + (R() - 0.5) * 8, H * 0.95]], 4), lw(1.1), 4, 0.8, i % 2 ? 1 : -1); }
  p.band([[-4, 5], [W + 4, 5]], 6, KUTTE_DARK, lw(1));
}
/**
 * Knochenmaske (u quer, v von der Stirn zum Kinn): bleicher Knochen mit Rissen, tiefe Augenhoehlen mit Glut, Nasenloch,
 * Zahnreihe, ein gemaltes Zeichen der Glut auf der Stirn.
 * Bone mask (u across, v from the forehead to the chin): pale bone with cracks, deep eye sockets with an ember, nasal
 * hole, a row of teeth, a painted ember sign on the forehead.
 */
function paintMask(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.32), cx = W / 2;
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.05, 0.86);
  // Schatten an den Seiten (Woelbung) / shade at the sides (curvature)
  for (const s of [-1, 1]) p.shade(spline([[cx + s * W * 0.36, 0], [cx + s * W * 0.44, H * 0.5], [cx + s * W * 0.32, H]], 6).concat([[cx + s * W * 0.6, H], [cx + s * W * 0.6, 0]]), 0.8, 0.9);
  for (const s of [-1, 1]) {
    const ex = cx + s * W * 0.19, ey = H * 0.36;
    const sock = spline([[ex - W * 0.1, ey - H * 0.02], [ex - s * W * 0.02, ey - H * 0.08], [ex + W * 0.1, ey - H * 0.01], [ex + W * 0.07 * s, ey + H * 0.07], [ex - W * 0.05 * s, ey + H * 0.07]], 6, true);
    p.fill(sock, mat.dark);
    p.line(sock, lw(1.6), { closed: true, wobble: 0.3 });
    p.spot(ex, ey + H * 0.01, W * 0.022, EMBER);
    p.spot(ex, ey + H * 0.01, W * 0.01, mix(EMBER, mat.white, 0.6));
  }
  const nose: Pt[] = [[cx, H * 0.46], [cx + W * 0.04, H * 0.58], [cx - W * 0.04, H * 0.58]];
  p.fill(nose, mat.dark);
  p.line(nose, lw(1.3), { closed: true });
  // Zahnreihe / row of teeth
  p.line([[cx - W * 0.17, H * 0.74], [cx + W * 0.17, H * 0.74]], lw(1.4), { taper: 0.2 });
  for (let i = -4; i <= 4; i++) p.line([[cx + i * W * 0.038, H * 0.7], [cx + i * W * 0.036, H * 0.79]], lw(1.1), { taper: 0.3 });
  // Risse / cracks
  const R = rng(47);
  for (let i = 0; i < 4; i++) { const x = W * (0.25 + R() * 0.5); p.line(spline([[x, H * 0.02], [x + (R() - 0.5) * 18, H * 0.12], [x + (R() - 0.5) * 24, H * 0.22]], 3), lw(1), { taper: 0.5, wobble: 0.6 }); }
  paintEmblem(p, 'vesper', cx, H * 0.16, W * 0.06, mix(L.primary, mat.ink, 0.2), lw(0.9));
}
function cultCells(): Cell[] {
  return [
    { name: 'kutte', w: 288, h: 200, paint: paintKutte },
    { name: 'mound', w: 384, h: 192, paint: paintMound },
    { name: 'hood', w: 192, h: 128, paint: paintHood },
    { name: 'mask', w: 160, h: 192, paint: paintMask },
    { name: 'sleeve', w: 160, h: 80, paint: (p) => paintSleeveBase(p, {}) },
    { name: 'hand', w: 56, h: 64, design: [48, 56], paint: paintSkinHand },
    { name: 'finger', w: 48, h: 28, design: [40, 24], paint: (p) => paintSkinFinger(p, ASH_SKIN) },
  ];
}

/** Punkt auf der Kopfkugel (Kopfkoordinaten der Menschen) / point on the head ellipsoid */
function headAt(x: number, y: number, z: number): THREE.Vector3 { return V(C_HEAD[0] + x * C_HR[0], C_HEAD[1] + y * C_HR[1], C_HEAD[2] + z * C_HR[2]); }

function cultist(H: Human, A: AtlasLayout): void {
  const { b, sk, rig } = H;
  const root = rig.id('root');
  const y0 = -0.3, y1 = CULT_FLOOR;
  // Kuttenhuegel: Querschnitt um die Hochachse; vorn laufen die Schenkel flach zum Knie, hinten liegen die Fersen
  // robe mound: a cross-section about the vertical axis; in front the thighs run flat to the knee, at the back lie the heels
  const at = (u: number, v: number): THREE.Vector3 => {
    const a = 1.5 * Math.PI - u * 2 * Math.PI, ca = Math.cos(a), sa = Math.sin(a);
    const front = Math.max(0, sa) ** 2, back = Math.max(0, -sa) ** 2;
    // Hoehe: vorn faellt sie rasch auf die Schenkel, bleibt bis zum Knie und faellt dann zum Boden / height
    const lap = v < 0.4 ? (v / 0.4) * 0.55 : v < 0.78 ? 0.55 + (v - 0.4) * 0.15 : 0.607 + ((v - 0.78) / 0.22) * 0.393;
    const g = v * (1 - front) + lap * front;
    const y = y0 + (y1 - y0) * g;
    const rx = 0.29 + 0.16 * smooth(0.1, 0.9, v) + 0.04 * Math.pow(v, 3);
    const rz = 0.19 + front * 0.6 * smooth(0.05, 0.78, v) + back * 0.24 * smooth(0.3, 1.0, v) + 0.06 * Math.pow(v, 3);
    const rip = 1 + 0.05 * Math.sin(a * 14) * Math.pow(v, 1.4);
    return V(ca * rx * rip, y, sa * rz * rip + 0.02);
  };
  sk.part((p) => [root, 1, 0], () => {
    b.add(sheet(at, { nu: 72, nv: 26, region: A.get('mound'), closedU: true, color: KUTTE }), null, { crease: 0.5 });
  });
  // Fersen und Sohlen hinten / heels and soles at the back
  sk.part('root', () => {
    for (const s of [-1, 1]) {
      const h0 = V(s * 0.12, y1 + 0.06, -0.3), h1 = V(s * 0.1, y1 + 0.03, -0.12);
      b.add(limb([h0, h1], (d, a) => ell(0.05, 0.06, a), { seg: 12, step: 0.03, region: A.get('blank'), out: V(0, -1, 0), color: shade(mat.wood, 0.5), cap0: 0.03, cap1: 0.03 }), null, { crease: 0.7 });
    }
  });
  trunk(H, { region: A.get('kutte'), color: KUTTE, rows: rowsBetween(C_ROWS, 0.365, -0.32), beltY: -0.25, follow: 0.0, cols: 40 });
  arms(H, { sleeve: A.get('sleeve'), cuff: A.get('blank'), color: KUTTE, cuffColor: KUTTE_DARK, bulk: 0.95, cuffLen: 0.14, cuffGrow: 0.026, cuffFlare: 0.04 });
  hands(H, { back: A.get('hand'), finger: A.get('finger'), color: ASH_SKIN });
  // Kopf: Kugel unter der Kapuze, Knochenmaske davor / head: an ellipsoid below the hood, the bone mask in front
  sk.part(sk.chain(['chest', 'neck', 'head'], [0.05, 0.045, 0.05]), () => {
    b.add(limb([V(0, 0.34, -0.01), V(0, 0.5, 0.0)], (_d, a) => ell(0.085, 0.09, a), { seg: 16, step: 0.03, region: A.get('blank'), out: V(0, 0, 1), color: ASH_SKIN }), null, { crease: 0.2 });
  });
  sk.part('head', () => {
    b.add(sheet((u, v) => { const th = u * 2 * Math.PI, ph = v * Math.PI; return headAt(Math.sin(ph) * Math.cos(th), Math.cos(ph), Math.sin(ph) * Math.sin(th)); },
      { nu: 24, nv: 14, region: A.get('blank'), closedU: true, color: KUTTE_DARK, flip: true }), null, { crease: 0 });
    // Maske: gewoelbte Platte vor dem Gesicht / mask: a curved plate in front of the face
    b.add(sheet((u, v) => {
      const x = (u * 2 - 1) * 0.86, y = 0.72 - v * 1.62, z = Math.sqrt(Math.max(0.02, 1 - x * x * 0.92 - Math.max(0, Math.abs(y) - 0.1) ** 2 * 0.6));
      return headAt(x * 1.02, y, z * 1.08 + 0.05);
    }, { nu: 18, nv: 20, region: A.get('mask'), back: A.get('blank'), thick: 0.01, color: BONE, backColor: shade(BONE, 0.6) }), null, { crease: 0.6, gloss: 0.3 });
    // Kapuze: Oeffnung um die Maske, spitz nach oben, weit nach hinten / hood: opening around the mask, pointed on top, deep at the back
    const rimAt = (th: number) => { const cth = Math.cos(th); return headAt(1.22 * Math.sin(th), 0.2 + 0.95 * cth + 0.22 * Math.max(0, cth) ** 8, 0.98 + 0.12 * cth); };
    b.add(sheet((u, v) => {
      const th = (2 * u - 1) * 0.94 * Math.PI, a = rimAt(th), k = v * v;
      const bk = headAt(0.15 * Math.sin(th), 0.1 + 1.3 * Math.cos(th), -1.5);
      const p = a.clone().multiplyScalar(1 - k).addScaledVector(bk, k);
      const rad = V(a.x - C_HEAD[0], a.y - C_HEAD[1], 0).normalize();
      return p.addScaledVector(rad, (0.07 + 0.04 * Math.max(0, Math.cos(th)) ** 4) * Math.sin(Math.PI * v) ** 0.7);
    }, { nu: 36, nv: 12, region: A.get('hood'), back: A.get('blank'), thick: 0.012, color: KUTTE, backColor: mix(mat.dark, KUTTE_DARK, 0.5) }), null, { crease: 0.8 });
  });
}

let CRIG: Rig | null = null;
export function cultRig(): Rig {
  if (CRIG) return CRIG;
  CRIG = humanRig(CP);
  CRIG.mark('kneel', 'root', [0, CULT_FLOOR - CP.hipY, 0]);
  return CRIG;
}
export function buildCultist(): THREE.BufferGeometry {
  if (!hasAtlas(CULT_ATLAS)) defineAtlas(CULT_ATLAS, cultCells());
  const A = atlasDef(CULT_ATLAS).layout;
  const rig = cultRig();
  const b = new UvBuilder(A.get('blank')), sk = new Skinner(b, rig);
  const H: Human = { b, sk, rig, P: CP };
  cultist(H, A);
  const crown = C_HEAD[1] + C_HR[1] * 1.4;
  return finish(b, sk, CULT_ATLAS, 'root', { kind: 'cult', part: 'kneel', floor: CULT_FLOOR, height: crown - CULT_FLOOR });
}
