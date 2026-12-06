/**
 * Nur Filmexport (Anime-Schnitt, Stufe D1): Schwarmmutter Xyl'Tharra der Zyrr als ganze Filmfigur.
 * Film export only (anime cut, stage D1): Swarm Mother Xyl'Tharra of the Zyrr as a full film figure.
 *
 * Kein Mensch in Schminke: der Kopf (Stachelkrone, fliederfarbene Haut, Stirnstein, Implantat mit roter Linse), der
 * gegliederte Hals, die Kragenklingen, die Schulterschuppen mit ihren Spitzen und die Brust mit dem Reaktor sind die
 * Heldenbueste des Spiels (leaderZyrr.ts, unveraendert, nach Teilen getrennt). Neu darunter ein fremder Koerper:
 * Wespentaille aus ueberlappenden Chitinringen mit leuchtenden Adern, breites Becken mit Plattenschurz, zwei lange
 * Deckfluegel (wie die Deckschalen eines Kaefers) vom Ruecken bis zur Wade, lange duenne Glieder (Arme bis ueber das
 * Knie), Haende mit langen Fingern und dunklen Krallen, Chitin-Schienen an Unterarm und Bein, Fuesse wie Vogelfuesse
 * mit drei Zehen, Krallen und Sporn. Gross: 2,15 m.
 * No human in make-up: the head (crown of spikes, lilac skin, forehead gem, implant with the red lens), the segmented
 * neck, the collar blades, the shoulder scales with their points and the chest with the reactor are the game's hero
 * bust (leaderZyrr.ts, unchanged, split into pieces). New below is an alien body: a wasp waist of overlapping chitin
 * rings with glowing veins, a wide pelvis with a skirt of plates, two long wing cases (like a beetle's elytra) from the
 * back down to the calf, long thin limbs (arms reaching past the knee), hands with long fingers and dark claws, chitin
 * greaves on forearm and leg, feet like bird feet with three toes, claws and a spur. Tall: 2.15 m.
 */
import * as THREE from 'three';
import { primitives, semantic } from '../../../src/design/tokens';
import { col, mix, rng, shade } from '../../../src/render/models/kit';
import { look, mat } from '../../../src/render/models/look';
import { spline, type Cell, type Pen, type Pt } from '../../../src/render/models/inked/atlas';
import { zyrr } from '../../../src/render/models/inked/leaderZyrr';
import { sheet, type TorsoSpec } from '../../../src/render/models/inked/leaderKit';
import { fold, lineScale, moodArt, type MoodArt } from '../../../src/render/models/inked/leaderPaint';
import { UvBuilder, type AtlasLayout } from '../../../src/render/models/inked/uvkit';
import { limb, Skinner, smooth, type Rig } from './figureKit';
import { arms, boots, floorY, hands, HERO, humanRig, legs, trunk, trunkPoint, type Human, type HumanProp, type TrunkRow } from './figureHuman';
import { finish } from './figureKorvat';
import { addKeepingFx, atlasOnlyModel, Bust, defineHeadAtlas, drape, heroAtlas, noFade, paintSkinFinger, plate, rowsBetween, scaled, tiny, type BustPiece } from './figureLead';

const Lk = look('zyrr');
const P_ = primitives.color;
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
/** Oberkoerper der Bueste (Abschrift von T in leaderZyrr.ts) / the bust's torso (copy of T in leaderZyrr.ts) */
const T: TorsoSpec = { w: 0.43, d: 0.2, h: 0.325, slope: 0.105, neckR: 0.092, rise: 0.06, square: 0.24, z: -0.01, chest: 0.022 };
const E = 2 + T.square! * 4;
const SKIN = shade(mix(P_.alienMoon300, P_.rock400, 0.28), 0.93);
const SKIN_DARK = mix(P_.xeno600, P_.alienMoon300, 0.35);
const MAG = col(semantic.caveGlowMagenta);
const ARMOUR = mix(Lk.primary, mat.dark, 0.62);
const ARMOUR_LIGHT = mix(Lk.primary, mat.darkMid, 0.3);
const ARMOUR_DARK = mix(Lk.primary, mat.ink, 0.82);
const CLAW = mix(mat.ink, P_.xeno600, 0.3);
const GOLD = mat.gold;
/** Flughaut: duennes Violett, heller als der Panzer, Adern in der Leuchtfarbe / flight membrane: thin violet, lighter than the armour, veins in the glow colour */
const VEIL = mix(Lk.primary, P_.alienMoon300, 0.42);
const VEIL_IN = mix(Lk.primary, P_.xeno600, 0.5);

/** gross, schmal, lange Glieder / tall, narrow, long limbs */
const P: HumanProp = {
  ...HERO, hipX: 0.125, thigh: 0.88, shin: 0.86, ankle: 0.11, waistY: -0.24,
  shoulder: [0.33, 0.225, -0.012], clav: [0.1, 0.34, -0.012], upperArm: 0.58, foreArm: 0.55, hand: 1.2,
};
export const FLOOR = floorY(P);
const HEM = -0.64;
/** Wespentaille: schmal bei -0.24, Becken breit / wasp waist: narrow at -0.24, wide pelvis */
const ROWS: TrunkRow[] = [
  [0, T.w * 0.84, T.d * 0.9, -0.01, E], [-0.08, 0.27, 0.16, -0.01, 2.6], [-0.16, 0.2, 0.13, -0.01, 2.4], [-0.24, 0.17, 0.12, -0.01, 2.3], [-0.33, 0.22, 0.14, -0.01, 2.4],
  [-0.45, 0.31, 0.17, -0.01, 2.5], [-0.55, 0.33, 0.18, -0.01, 2.5], [HEM, 0.31, 0.18, -0.01, 2.4],
];

const HEAD_CELLS = new Set(['face', 'scalp', 'crownSpike', 'implantA', 'implantB', 'implantC', 'lensMount', 'ear']);
const TORSO_CELLS = new Set(['chest', 'back', 'side', 'top', 'neck', 'pauldron', 'blade', 'reactor', 'chestPlate']);
function rule(p: BustPiece): string {
  if (p.has(...HEAD_CELLS)) return 'head';
  if (p.has('neck')) return 'neck';
  if (p.has('pauldron')) return p.c.x > 0 ? 'epL' : 'epR';
  if (p.has('blade') && Math.abs(p.c.x) > 0.3) return p.c.x > 0 ? 'epL' : 'epR';
  return p.c.y > 0.56 ? 'head' : 'chest';
}

// ---------- Zeichnung / drawing ----------

/** Chitinringe der Taille: Baender mit dunkler Unterkante, Glanz oben, Mittelgrat, Adern / chitin rings of the waist */
function paintCarapace(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.0), ty = (y: number) => (y / HEM) * H;
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.0, 0.85);
  for (const y of [-0.06, -0.13, -0.2, -0.27, -0.34, -0.42, -0.5, -0.58]) {
    const a = ty(y);
    p.shade([[0, a - 7], [W, a - 7], [W, a], [0, a]], 0.62, 0.95);
    p.line([[0, a], [W, a]], lw(1.6), { taper: 0.02, wobble: 0.35 });
    p.fill([[0, a + 2], [W, a + 2], [W, a + 6], [0, a + 6]], mat.white, 0.18);
  }
  // Mittelgrat vorn und hinten / centre ridge front and back
  for (const x of [0.5, 0.0, 1.0]) p.band([[W * x, -3], [W * x, H + 3]], 6, ARMOUR_LIGHT, lw(1.1));
  // Adern an den Flanken / veins on the flanks
  for (const x of [0.27, 0.73]) p.mark(spline([[W * x, 2], [W * x + 6, H * 0.4], [W * x - 4, H * 0.75], [W * x + 3, H - 2]], 5), lw(2.0), MAG, 0.95, { taper: 0.2, wobble: 0.5 });
}
/** Deckfluegel: Chitin mit Laengsadern, Glanzbahn, dunkler Rand / wing case: chitin with long veins, a gloss lane, a dark edge */
function paintElytra(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.7), R = rng(61);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.05, 0.8);
  p.fill(spline([[W * 0.2, H * 0.04], [W * 0.34, H * 0.04], [W * 0.32, H * 0.9], [W * 0.24, H * 0.92]], 5, true), mat.white, 0.16);
  for (let i = 0; i < 6; i++) {
    const x = W * (0.12 + 0.15 * i);
    p.line(spline([[x, H * 0.03], [x + (R() - 0.5) * 6, H * 0.5], [x + (R() - 0.5) * 10, H * 0.97]], 5), lw(1.2), { taper: 0.3, wobble: 0.4 });
  }
  // Querrippen nahe dem Ansatz, leuchtende Naht in der Mitte / cross ribs near the root, a glowing seam in the middle
  for (let i = 0; i < 4; i++) p.line([[W * 0.06, H * (0.06 + 0.04 * i)], [W * 0.94, H * (0.07 + 0.04 * i)]], lw(1.1), { taper: 0.2 });
  p.mark(spline([[W * 0.55, H * 0.12], [W * 0.58, H * 0.5], [W * 0.52, H * 0.9]], 5), lw(1.6), MAG, 0.9, { taper: 0.3, wobble: 0.4 });
  for (const x of [3, W - 3]) p.band([[x, -3], [x, H + 3]], 6, ARMOUR_DARK, lw(1.2));
  p.band([[-3, H - 4], [W + 3, H - 4]], 6, GOLD, lw(1.2));
}
function paintElytraIn(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.7);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 0.8, 0.6);
  for (let i = 0; i < 9; i++) p.line([[W * (i / 8), 0], [W * (0.5 + (i / 8 - 0.5) * 0.7), H]], lw(1), { taper: 0.4, wobble: 0.3 });
}
/** Haut der Arme mit Adern und Chitinflecken / skin of the arms with veins and chitin patches */
function paintArmSkin(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.3), R = rng(63);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.02, 0.88);
  // Innenseite (t = 0 / 1) dunkler / the inner side darker
  p.shade([[0, 0], [W, 0], [W, H * 0.12], [0, H * 0.12]], 0.84, 0.9);
  p.shade([[0, H * 0.88], [W, H * 0.88], [W, H], [0, H]], 0.84, 0.9);
  for (let i = 0; i < 3; i++) { const y = H * (0.3 + 0.2 * i); p.mark(spline([[0, y], [W * 0.3, y + (R() - 0.5) * 10], [W * 0.6, y + (R() - 0.5) * 12], [W, y + (R() - 0.5) * 8]], 6), lw(1.4), MAG, 0.7, { taper: 0.4, wobble: 0.5 }); }
  for (let i = 0; i < 7; i++) { const x = W * (0.1 + R() * 0.8), y = H * (0.42 + R() * 0.2); p.fill(spline([[x, y], [x + 9, y - 4], [x + 16, y + 3], [x + 6, y + 7]], 3, true), ARMOUR_LIGHT, 0.85); }
}
/** Chitin-Stulpe, Schienen: Schuppenreihen / chitin gauntlet, greaves: rows of scales */
function paintScales(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.2);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.1, 0.8);
  for (let r = 0; r < 4; r++) for (let i = 0; i < 9; i++) {
    const x = W * ((i + (r % 2) * 0.5) / 9), y = H * (0.12 + r * 0.24);
    const sc: Pt[] = spline([[x - 10, y], [x, y - 8], [x + 10, y], [x, y + 14]], 3, true);
    p.shade(sc.map((q): Pt => [q[0], q[1] + 3]), 0.7, 0.85);
    p.line(sc, lw(1.1), { closed: true, wobble: 0.2 });
  }
  p.mark([[W * 0.5, 4], [W * 0.5, H - 4]], lw(1.8), MAG, 0.85, { taper: 0.2 });
}
/** Vogelfuss: Schuppen quer, dunkle Kralle an der Spitze / bird foot: cross scales, a dark claw at the tip */
function paintTalon(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.4);
  p.gradient(0, 0, W, H, [0, 0], [W, 0], 1.0, 0.82);
  for (let i = 1; i < 9; i++) p.line([[W * (i / 10), 2], [W * (i / 10) - 3, H - 2]], lw(1), { taper: 0.3 });
  p.fill([[W * 0.86, 0], [W, 0], [W, H], [W * 0.86, H]], CLAW, 1);
}
function paintPelvis(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.0);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 0.9, 0.75);
  for (let i = 0; i < 10; i++) { const x = W * (i / 10); p.line([[x, 0], [x + 4, H]], lw(1.2), { taper: 0.2, wobble: 0.3 }); }
}

/**
 * Flughaut: Adern faechern vom Ansatz nach unten, Queradern in drei Boegen, dunkler gezackter Saum.
 * flight membrane: veins fan out from the root downwards, cross veins in three arcs, a dark jagged hem.
 */
function paintVeil(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.6), R = rng(67);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.08, 0.86);
  const n = 16;
  const xs: number[][] = [];
  for (let i = 0; i <= n; i++) {
    const x0 = W * (i / n), drift = (R() - 0.5) * W * 0.03;
    const col = [x0, x0 + drift, x0 + drift * 2.2];
    xs.push(col);
    p.mark(spline([[x0, 0], [x0 + drift, H * 0.5], [x0 + drift * 2.2, H]], 5), lw(i % 2 ? 1.2 : 1.9), i % 2 ? shade(VEIL, 0.55) : MAG, i % 2 ? 0.8 : 0.85, { taper: 0.2, wobble: 0.4 });
  }
  // Queradern / cross veins
  for (const v of [0.3, 0.55, 0.78]) {
    for (let i = 0; i < n; i++) {
      const y = H * v + Math.sin(i * 1.7) * H * 0.02, a = xs[i][1], b = xs[i + 1][1];
      p.line(spline([[a, y], [(a + b) / 2, y + H * 0.025], [b, y]], 4), lw(0.9), { taper: 0.3, wobble: 0.3 });
    }
  }
  // Saum: dunkle Zacken / hem: dark points
  for (let i = 0; i < n * 2; i++) {
    const x = W * (i / (n * 2)), w = W / (n * 2);
    p.fill([[x, H], [x + w * 0.5, H - 10 - R() * 12], [x + w, H]], shade(VEIL, 0.45), 0.95);
  }
  p.shade([[0, H - 8], [W, H - 8], [W, H], [0, H]], 0.6, 0.9);
}
function paintVeilIn(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.6);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 0.85, 0.7);
  for (let i = 0; i <= 16; i++) p.line([[W * (i / 16), 0], [W * (i / 16), H]], lw(1.0), { taper: 0.3, wobble: 0.3 });
}
const veilCells = (): Cell[] => [
  { name: 'veil', w: 896, h: 448, paint: paintVeil },
  { name: 'veilIn', w: 512, h: 256, paint: paintVeilIn },
];

/**
 * Flughaut am Ruecken: von den Schulterblaettern hinter den Deckfluegeln bis fast zum Boden, nach unten weit
 * ausgestellt, Kanten hoeher (zwei Lappen wie Fluegel); Tuch im Wind.
 * flight membrane on the back: from the shoulder blades behind the wing cases almost to the ground, flaring wide
 * towards the bottom, the edges higher (two lobes like wings); cloth in the wind.
 */
function veil(H: Human, A: AtlasLayout): void {
  const spine = H.sk.chain(['root', 'spine', 'chest'], 0.07);
  drape(H, {
    top: (a) => { const q = trunkPoint(ROWS, a, -0.02); return V(q.x * 1.08, 0.14 - 0.06 * Math.abs(Math.cos(a)), (q.z + 0.01) * 1.08 - 0.06); },
    a0: Math.PI / 2 + 1.25, a1: 2.5 * Math.PI - 1.25, open: -0.35, yHem: -1.78,
    spread: (v) => 0.06 + 0.5 * Math.pow(v, 1.15), folds: 8, ripple: 0.05, kx: 1.25, kz: 0.9, back: 0.16, lift: 0.34,
    nu: 96, nv: 48, region: A.get('veil'), inner: A.get('veilIn'), thick: 0.008, color: VEIL, innerColor: VEIL_IN, crease: 0.45, gloss: 0.3,
    bone: 'chest', clothTop: -0.05, power: 1.1, skin: spine,
  });
}

function bodyCells(m: MoodArt): Cell[] {
  const K = 1.4;
  return [
    ...zyrr.cells(m).map((c) => (HEAD_CELLS.has(c.name) ? tiny(c) : noFade(['chest', 'back', 'side'])(c))),
    ...([
      { name: 'carapace', w: 360, h: 200, paint: paintCarapace },
      { name: 'pelvis', w: 288, h: 64, paint: paintPelvis },
      { name: 'armskin', w: 192, h: 96, paint: paintArmSkin },
      { name: 'scales', w: 176, h: 96, paint: paintScales },
      { name: 'hand', w: 64, h: 72, design: [48, 56], paint: (p: Pen) => { p.gradient(0, 0, p.w, p.h, [0, 0], [0, p.h], 1.0, 0.86); } },
      { name: 'finger', w: 56, h: 32, design: [40, 24], paint: (p: Pen) => { paintSkinFinger(p, SKIN); p.fill([[p.w * 0.84, 0], [p.w, 0], [p.w, p.h], [p.w * 0.84, p.h]], CLAW, 1); } },
      { name: 'greave', w: 208, h: 112, paint: paintScales },
      { name: 'talon', w: 96, h: 40, paint: paintTalon },
      { name: 'elytra', w: 256, h: 512, paint: paintElytra },
      { name: 'elytraIn', w: 160, h: 320, paint: paintElytraIn },
    ] as Cell[]).map((c) => scaled(c, c.name.startsWith('elytra') ? 1 : K)),
  ];
}

// ---------- Mimik / expressions ----------

const NEUTRAL = moodArt('neutral', zyrr.side ?? -1);
export const FACES: Record<string, MoodArt> = {
  neutral: NEUTRAL,
  // entschlossen: Brauenwulst innen tiefer, Lider etwas enger / resolute: brow ridge lower inside, lids slightly narrower
  resolve: { ...NEUTRAL, browIn: () => -0.07, browOut: () => 0.02, upper: () => 0.22, lower: () => 0.14, frown: 1.0, smile: -0.025 },
};
export const headAtlas = (face: string): string => (face === 'neutral' ? 'fig-zyrr-head' : `fig-zyrr-head-${face}`);
const BODY_ATLAS = 'fig-zyrr-body', VEIL_ATLAS = 'fig-zyrr-veil';
const defineHead = (face: string): AtlasLayout => defineHeadAtlas(headAtlas(face), zyrr.cells(FACES[face]), TORSO_CELLS);

// ---------- Aufbau / build ----------

const SIDES: [string, 1 | -1][] = [['L', 1], ['R', -1]];

function body(H: Human, A: AtlasLayout): void {
  const { b, sk, rig } = H;
  const bust = new Bust(zyrr, A, NEUTRAL, rule);
  const spine = sk.chain(['root', 'spine', 'chest'], 0.07);
  sk.part(spine, () => addKeepingFx(b, bust.part('chest')));
  sk.part(sk.chain(['chest', 'neck', 'head'], [0.05, 0.045, 0.05]), () => addKeepingFx(b, bust.part('neck')));
  sk.part('clavL', () => addKeepingFx(b, bust.part('epL')));
  sk.part('clavR', () => addKeepingFx(b, bust.part('epR')));
  trunk(H, { region: A.get('carapace'), color: ARMOUR, rows: rowsBetween(ROWS, 0, HEM), beltY: -0.42, follow: 0.6 });
  // Leuchtadern als erhabene Faeden an den Flanken (Leuchtfarbe der Maske) / glowing veins as raised threads on the flanks (glow colour of the mask)
  sk.part(spine, () => {
    for (const s of [-1, 1]) {
      const pts: THREE.Vector3[] = [];
      for (const y of [-0.02, -0.12, -0.24, -0.36, -0.5]) {
        const q = trunkPoint(ROWS, Math.PI / 2 - s * 0.62, y), r = Math.hypot(q.x, q.z + 0.01) || 1;
        pts.push(V(q.x * (1 + 0.006 / r), y, (q.z + 0.01) * (1 + 0.006 / r) - 0.01));
      }
      b.add(limb(pts, () => 0.007, { seg: 6, step: 0.03, region: A.get('blank'), out: V(s, 0, 0), color: MAG }), null, { crease: 0.3 });
    }
  });
  // Plattenschurz um das Becken: zwoelf ueberlappende Schuppen / plate skirt around the pelvis: twelve overlapping scales
  sk.part((p) => [rig.id('root'), 1, 0.12 * smooth(-0.5, -0.95, p.y)], () => {
    for (let i = 0; i < 12; i++) {
      const a = Math.PI / 2 + (i / 12) * 2 * Math.PI, w = 0.36;
      b.add(sheet((u, v) => {
        const aa = a + (u - 0.5) * w, q = trunkPoint(ROWS, aa, -0.5), r = Math.hypot(q.x, q.z + 0.01) || 1;
        const out = 0.02 + 0.1 * v + 0.012 * Math.sin(Math.PI * u), k = (r + out) / r;
        return V(q.x * k, -0.48 - 0.42 * v * (1 - 0.35 * Math.abs(Math.sin(aa))), (q.z + 0.01) * k - 0.01);
      }, { nu: 6, nv: 6, region: A.get('scales'), back: A.get('blank'), thick: 0.012, color: i % 2 ? ARMOUR_LIGHT : ARMOUR, backColor: ARMOUR_DARK }), null, { crease: 0.9, gloss: 0.5 });
    }
  });
  // Deckfluegel vom Ruecken bis zur Wade / wing cases from the back to the calf
  sk.part((p) => [rig.id('chest'), 1, 0.18 * smooth(-0.2, -1.9, p.y)], () => {
    for (const s of [-1, 1]) {
      b.add(sheet((u, v) => {
        const y = 0.3 - 2.1 * v, x = s * (0.05 + 0.2 * u + 0.12 * v + 0.06 * v * v);
        const z = -T.d - 0.03 - 0.1 * v - 0.06 * Math.sin(Math.PI * u) * (0.6 + 0.4 * v) - 0.05 * Math.pow(v, 2.2);
        // Spitze am Ende / pointed tip
        const tip = Math.pow(v, 6) * Math.abs(u - 0.5) * 0.5;
        return V(x, y + tip, z);
      }, { nu: 8, nv: 30, region: A.get('elytra'), back: A.get('elytraIn'), thick: 0.016, color: ARMOUR_LIGHT, backColor: SKIN_DARK, flip: s < 0 }), null, { crease: 0.6, gloss: 0.6 });
    }
  });
  arms(H, { sleeve: A.get('armskin'), cuff: A.get('scales'), color: SKIN, cuffColor: ARMOUR, bulk: 0.74, cuffLen: 0.3, cuffGrow: 0.012, cuffFlare: 0.03 });
  hands(H, { back: A.get('hand'), finger: A.get('finger'), color: SKIN });
  // Ellbogendorn / elbow spike
  for (const [S, s] of SIDES) {
    sk.part(`elbow${S}`, () => {
      const c = rig.point(`elbow${S}`, [0, 0.0, -0.075]), n = rig.dir(`elbow${S}`, [0, 0.4, -1]), up = rig.dir(`elbow${S}`, [0, 1, 0]);
      b.add(plate(c, n, up, 0.12, 0.2, 0.08, { region: A.get('scales'), back: A.get('blank'), color: ARMOUR_LIGHT, thick: 0.014, bulge: 0.02, point: 0.6 }), null, { crease: 1, gloss: 0.5 });
      void s;
    });
    // Krallen an den Fingerspitzen / claws at the fingertips
    for (const f of ['index', 'middle', 'ring', 'pinky', 'thumb']) {
      const bone = f === 'thumb' ? `thumb3${S}` : `${f}3${S}`;
      sk.part(bone, () => {
        const a = rig.point(bone, [0, -0.02 * P.hand, 0]), c = rig.point(bone, [0, -0.07 * P.hand, -0.008]);
        b.add(limb([a, c], (d) => 0.011 * (1 - d / 0.05) + 0.001, { seg: 8, step: 0.008, region: A.get('blank'), out: rig.dir(bone, [0, 0, 1]), color: CLAW, cap0: 0.004, cap1: 0.002 }), null, { crease: 0.8, gloss: 0.7 });
      });
    }
  }
  legs(H, { trouser: A.get('greave'), color: ARMOUR, flare: 0.0, bulk: 0.7 });
  // Schienbein und Fuss: hohe Chitinschiene, schmaler Fuss; darauf Zehen, Krallen und Sporn / shin and foot: a tall chitin greave, a narrow foot; toes, claws and spur on top
  boots(H, { shaft: A.get('greave'), foot: A.get('talon'), color: ARMOUR_LIGHT, soleColor: CLAW, gloss: 0.5, height: 0.72, size: 0.9, sole: 1.0 });
  // Fuesse: drei Zehen nach vorn, Sporn nach hinten (Vogelfuss), am Fussknochen / feet: three toes forward, a spur back (bird foot), on the foot bone
  for (const [S, s] of SIDES) {
    sk.part(`foot${S}`, () => {
      const ank = rig.head(`foot${S}`), down = -P.ankle;
      for (const [ang, len] of [[-0.42, 0.16], [0, 0.2], [0.42, 0.16]] as [number, number][]) {
        const base = ank.clone().add(V(0, down + 0.05, 0.16));
        const dir = V(Math.sin(ang) * s, -0.12, Math.cos(ang)).normalize();
        const tip = base.clone().addScaledVector(dir, len).setY(ank.y + down + 0.012);
        b.add(limb([base, base.clone().lerp(tip, 0.55).add(V(0, 0.02, 0)), tip], (d) => 0.03 * (1 - 0.7 * d / len) + 0.004, { seg: 10, step: 0.02, region: A.get('talon'), out: V(0, 1, 0), color: ARMOUR_LIGHT, cap0: 0.02, cap1: 0.006 }), null, { crease: 0.8, gloss: 0.5 });
      }
      const sb = ank.clone().add(V(0, down + 0.06, -0.03));
      b.add(limb([sb, sb.clone().add(V(0, 0.04, -0.16))], (d) => 0.022 * (1 - d / 0.17) + 0.003, { seg: 8, step: 0.02, region: A.get('blank'), out: V(0, 1, 0), color: CLAW, cap0: 0.01, cap1: 0.003 }), null, { crease: 0.8, gloss: 0.6 });
    });
  }
}

export type ZyrrPart = 'body' | 'head' | 'veil';
let RIG: Rig | null = null;
export function zyrrRig(): Rig { return (RIG ??= humanRig(P)); }

export function buildZyrr(part: ZyrrPart): THREE.BufferGeometry {
  const id = part === 'body' ? BODY_ATLAS : part === 'veil' ? VEIL_ATLAS : headAtlas('neutral');
  const A = part === 'head' ? defineHead('neutral') : heroAtlas(id, part === 'veil' ? veilCells : () => bodyCells(NEUTRAL));
  const rig = zyrrRig();
  const b = new UvBuilder(A.get('blank')), sk = new Skinner(b, rig);
  const H: Human = { b, sk, rig, P };
  if (part === 'body') body(H, A);
  else if (part === 'veil') veil(H, A);
  else sk.part('head', () => addKeepingFx(b, new Bust(zyrr, A, NEUTRAL, rule).part('head')));
  return finish(b, sk, id, part === 'head' ? 'head' : 'root', { faction: 'zyrr', part, floor: FLOOR, faces: Object.keys(FACES).map(headAtlas), glow: [[MAG.r, MAG.g, MAG.b]] });
}
export const zyrrFaceAtlas = (face: string): THREE.BufferGeometry => atlasOnlyModel(headAtlas(face), defineHead(face));
