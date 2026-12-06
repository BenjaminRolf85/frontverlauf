/**
 * Nur Filmexport (Anime-Schnitt, Stufe B1): Direktor Aurel Kesh der Velkar als ganze Filmfigur.
 * Film export only (anime cut, stage B1): Director Aurel Kesh of the Velkar as a full film figure.
 *
 * Kopf (Haarzacken, Schutzbrille auf der Stirn, Kopfhoerer, Spitzbart), Rollkragen, Brust mit der Sechseckplatte,
 * Ausweis und Stifte sind die Heldenbueste des Spiels (leaderVelkar.ts, unveraendert, nach Teilen getrennt). Der
 * Laborkittel ist ein eigenes Teil: die Schale der Bueste um den Oberkoerper und daran, Ecke auf Ecke, der lange
 * Schoss bis unter das Knie als Tuch im Wind. Neu darunter: schmaler Rumpf im dunkelgruenen Pullover, Lederguertel mit
 * Messingschloss (Sechseck), Probenhalter mit leuchtenden Glaesern, Messuhr, schmale Hose, Polarstiefel mit
 * Messingschnallen, weisse Aermel mit gruener Kante, lange Gummihandschuhe und das leuchtende Probenglas in der Rechten.
 * Hagerer alter Mann: duenne Glieder, schmale Hueften. Posen in fv/poses_leaders.py.
 * Head (spikes of hair, goggles on the forehead, headphones, goatee), turtleneck, chest with the hexagon plate, ID
 * card and pens are the game's hero bust (leaderVelkar.ts, unchanged, split into pieces). The lab coat is a piece of
 * its own: the bust's shell around the torso and, vertex on vertex, the long skirt to below the knee as cloth in the
 * wind. New below: a narrow trunk in the dark green jumper, leather belt with a brass buckle (hexagon), a sample rack
 * with glowing vials, a gauge, slim trousers, polar boots with brass clasps, white sleeves with a green edge, long
 * rubber gloves and the glowing sample vial in the right hand. A gaunt old man: thin limbs, narrow hips. Poses are in
 * fv/poses_leaders.py.
 */
import * as THREE from 'three';
import { semantic } from '../../../src/design/tokens';
import { col, mix, rng, shade } from '../../../src/render/models/kit';
import { look, mat } from '../../../src/render/models/look';
import { arc, rrect, spline, type Cell, type Pen, type Pt } from '../../../src/render/models/inked/atlas';
import { paintEmblem } from '../../../src/render/models/inked/emblem';
import { velkar } from '../../../src/render/models/inked/leaderVelkar';
import { sheet, tube, type TorsoSpec } from '../../../src/render/models/inked/leaderKit';
import { fold, goldDisc, lineScale, moodArt, type MoodArt } from '../../../src/render/models/inked/leaderPaint';
import { UvBuilder, type AtlasLayout } from '../../../src/render/models/inked/uvkit';
import { limb, Skinner, type Rig } from './figureKit';
import { arms, belt, boots, floorY, hands, HERO, humanRig, legs, trunk, trunkAt, trunkPoint, type Human, type HumanProp, type TrunkRow } from './figureHuman';
import { finish } from './figureKorvat';
import { addKeepingFx, atlasOnlyModel, Bust, defineHeadAtlas, drape, heroAtlas, noFade, paintBootFootBase, paintBootShaftBase, paintDrapeFolds, paintFingerBase, paintGloveBase, paintLegBase, paintLeatherBand, paintSleeveBase, pouch, rod, rowsBetween, scaled, shellPoint, tiny, type BustPiece } from './figureLead';

const L = look('velkar');
/** Oberkoerper der Bueste (Abschrift von T in leaderVelkar.ts) / the bust's torso (copy of T in leaderVelkar.ts) */
const T: TorsoSpec = { w: 0.43, d: 0.21, h: 0.335, slope: 0.1, neckR: 0.1, rise: 0.055, square: 0.26, z: -0.01, chest: 0.012 };
const E = 2 + T.square! * 4;
const COAT = mix(mat.white, L.primary, 0.14);
const COAT_IN = mix(mat.white, L.primary, 0.42);
const VEST = shade(mix(L.secondary, mat.leafDark, 0.6), 0.34);
/** Leuchtgruen der Glaeser und der Proben (leuchtet im Film ueber meta.glow) / glowing green of lenses and samples (glows in the film through meta.glow) */
const GLOW = L.secondary;
const TRIM = shade(L.secondary, 0.74);
const BRASS = mix(mat.gold, mat.wood, 0.3);
const BRASS_DARK = shade(BRASS, 0.6);
const BRASS_LIGHT = mix(BRASS, mat.white, 0.55);
const SLATE = col(semantic.velkarTechGear);
const PANTS = shade(SLATE, 0.78);
const BOOT = mix(mat.dark, SLATE, 0.3);
const GLOVE = shade(mix(L.secondary, mat.leafDark, 0.5), 0.62);
const LEATHER = shade(mat.wood, 0.72);
const GLASS = mix(mat.glass, mat.white, 0.55);
const HAIR = mix(mat.snow, mat.concrete, 0.34);

/** hagerer Mann: schmale Schultern der Bueste, schmale Hueften, lange duenne Beine / a gaunt man: the bust's narrow shoulders, narrow hips, long thin legs */
const P: HumanProp = { ...HERO, hipX: 0.132, thigh: 0.78, shin: 0.7, shoulder: [0.318, 0.182, -0.012], clav: [0.095, 0.315, -0.012], upperArm: 0.5, foreArm: 0.43, hand: 0.96 };
export const FLOOR = floorY(P);

const HEM = -0.62;
const ROWS: TrunkRow[] = [
  [0, T.w * 0.86, T.d * 0.92, -0.01, E], [-0.08, 0.345, 0.186, -0.01, 2.9], [-0.16, 0.315, 0.178, -0.01, 2.8], [-0.23, 0.3, 0.174, -0.01, 2.7], [-0.3, 0.305, 0.178, -0.01, 2.6],
  [-0.42, 0.325, 0.188, -0.01, 2.5], [-0.54, 0.335, 0.196, -0.01, 2.5], [HEM, 0.338, 0.198, -0.01, 2.5],
];
const BELT_Y: [number, number] = [-0.285, -0.215];
const VEST_END = -0.29;
/** Kittelschoss: von der Unterkante der Schale bis unter das Knie / coat skirt: from the shell's lower edge to below the knee */
const TAIL_HEM = -1.4, TAIL_FOLDS = 8;
/** Oeffnung der Schale vorn (wie leaderVelkar.ts bei v = 0) und ihr Abstand / the shell's opening at the front (as leaderVelkar.ts at v = 0) and its distance */
const SHELL_G = 0.5, SHELL_GROW = 0.016;

const HEAD_CELLS = new Set(['face', 'scalp', 'spike', 'beard', 'lens', 'earcup']);
const TORSO_CELLS = new Set(['chest', 'back', 'side', 'top', 'neck', 'coat', 'collar', 'hex', 'mount', 'button', 'badge']);
function rule(p: BustPiece): string {
  if (p.has(...HEAD_CELLS)) return 'head';
  if (p.has('neck')) return 'neck';
  if (p.has('collar')) return 'collar';
  if (p.has('coat')) return 'coat';
  if (p.has('chest', 'back', 'side', 'top', 'hex', 'mount', 'button', 'badge')) return 'chest';
  return p.c.y > 0.52 ? 'head' : 'chest';
}

// ---------- Zeichnung / drawing ----------

/** Pullover unter dem Brustkorb: s rundum (0.5 = vorn), t von y = 0 bis VEST_END; Rippen, Bund / jumper below the rib cage: ribs, welt */
function paintVest(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.3);
  const ty = (y: number) => (y / VEST_END) * H;
  for (const s of [-1, 1]) p.shade(spline([[W * (0.5 + s * 0.1), 0], [W * (0.5 + s * 0.11), ty(-0.1)], [W * (0.5 + s * 0.1), ty(-0.2)]], 4).concat([[W * (0.5 + s * 0.19), ty(-0.2)], [W * (0.5 + s * 0.19), 0]]), 0.84, 0.9);
  // Naht der Weste laeuft von der Bueste weiter, feine Rippen / the vest's seam runs on from the bust, fine ribs
  for (const s of [-1, 1]) p.crease(spline([[W * (0.5 + s * 0.064), 0], [W * (0.5 + s * 0.066), H * 0.5], [W * (0.5 + s * 0.062), ty(-0.2)]], 4), lw(1.3), 1.8, 0.7, { taper: 0.1 });
  const R = rng(61);
  for (let i = 0; i < 26; i++) {
    const x = W * ((i + 0.5) / 26) + (R() - 0.5) * 3;
    p.crease(spline([[x, ty(-0.02)], [x + (R() - 0.5) * 3, ty(-0.1)], [x, ty(-0.2)]], 3), lw(1), i % 2 ? 1.5 : 0.7, 0.55, { taper: 0.2 });
  }
  for (let i = 0; i < 9; i++) { const x = W * (0.06 + 0.88 * (i / 8)) + (R() - 0.5) * 8; if (Math.abs(x - W * 0.5) > 30) fold(p, spline([[x, ty(-0.12)], [x + (R() - 0.5) * 6, ty(-0.17)], [x, ty(-0.21)]], 4), lw(1.1), 4, 0.78, i % 2 ? 1 : -1); }
  // Bund / welt
  p.crease([[-3, ty(-0.205)], [W + 3, ty(-0.205)]], lw(1.4), 0.6, 0.9, { taper: 0, wobble: 0.3 });
  for (let i = 0; i < 60; i++) { const x = (W * (i + 0.5)) / 60; p.line([[x, ty(-0.212)], [x, H - 2]], lw(0.8), { taper: 0.1 }); }
  p.shade([[0, ty(-0.2)], [W, ty(-0.2)], [W, H], [0, H]], 0.8, 0.9);
}
/** Hose um das Becken: Schlitz, Tascheneingriffe, Buegelfalte / trousers around the pelvis: fly, pocket openings, crease */
function paintPelvis(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.1);
  p.shade([[0, 0], [W, 0], [W, H * 0.2], [0, H * 0.18]], 0.72, 0.9);
  p.line(spline([[W * 0.5, 0], [W * 0.5 + 2, H * 0.5], [W * 0.5, H]], 4), lw(1.3), { taper: 0.05, wobble: 0.3 });
  p.stitch([[W * 0.515, H * 0.12], [W * 0.515, H * 0.6], [W * 0.5, H * 0.68]], 3, 2.6, 0.9, 0.6);
  for (const s of [-1, 1]) {
    p.line(spline([[W * (0.5 + s * 0.1), H * 0.14], [W * (0.5 + s * 0.13), H * 0.34], [W * (0.5 + s * 0.19), H * 0.44]], 4), lw(1.2), { taper: 0.2, wobble: 0.3 });
    for (let i = 0; i < 3; i++) fold(p, spline([[W * (0.5 + s * 0.02), H * (0.72 + 0.07 * i)], [W * (0.5 + s * 0.07), H * (0.62 + 0.07 * i)], [W * (0.5 + s * (0.13 + 0.02 * i)), H * (0.56 + 0.07 * i)]], 4), lw(1.1), 4 * s, 0.8);
  }
  for (const x of [0.25, 0.75]) p.line([[W * x, 0], [W * x, H]], lw(1.1), { taper: 0.1, wobble: 0.4 });
}
/** Guertelschloss: Messingplatte mit dem Sechseck der Velkar / belt buckle: brass plate with the Velkar hexagon */
function paintBuckle(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.13);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.18, 0.78);
  p.line(rrect(3, 3, W - 6, H - 6, 5), lw(1.3), { closed: true, wobble: 0.1 });
  paintEmblem(p, 'velkar', W / 2, H / 2, H * 0.32, VEST, lw(0.9));
  for (const x of [0.1, 0.9]) p.dot(W * x, H * 0.5, lw(1.2));
}
/** Aermel des Kittels: weiss, wenige klare Falten / the coat's sleeve: white, a few clear folds */
function paintSleeve(p: Pen): void {
  paintSleeveBase(p, { tone: 0.84 });
  const W = p.w, H = p.h, lw = lineScale(W / 1.0);
  // Naht entlang der Aussenseite / seam along the outside
  p.line(spline([[W * 0.12, H * 0.5], [W * 0.5, H * 0.51], [W * 0.98, H * 0.5]], 4), lw(0.9), { taper: 0.1, wobble: 0.3 });
}
/** Aufschlag: umgeschlagen, gruene Kante, Messingknopf / cuff: turned back, green edge, brass button */
function paintCuff(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.14);
  p.gradient(0, 0, W, H, [0, 0], [W, 0], 1.0, 0.88);
  p.band([[W * 0.1, -4], [W * 0.1, H + 4]], W * 0.12, TRIM, lw(1.2));
  p.band([[W - 5, -4], [W - 5, H + 4]], W * 0.1, TRIM, lw(1.1));
  goldDisc(p, W * 0.56, H * 0.5, W * 0.085, lw(1), BRASS);
  p.line([[W * 0.56 - W * 0.05, H * 0.5], [W * 0.56 + W * 0.05, H * 0.5]], lw(0.9), { taper: 0 });
}
/** Gummihandschuh: glatter Glanz, Wulst am Rand, wenige Falten / rubber glove: smooth shine, a roll at the rim, a few creases */
function paintGlove(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.22);
  paintGloveBase(p, { seams: false, tone: 0.8 });
  p.fill(spline([[W * 0.42, H * 0.4], [W * 0.7, H * 0.37], [W * 0.84, H * 0.42], [W * 0.7, H * 0.46], [W * 0.44, H * 0.47]], 4, true), mat.white, 0.3);
  p.fill(spline([[W * 0.46, H * 0.56], [W * 0.62, H * 0.555], [W * 0.62, H * 0.585], [W * 0.46, H * 0.59]], 3, true), mat.white, 0.18);
  for (const y of [0.34, 0.66]) p.line(spline([[W * 0.3, H * y], [W * 0.36, H * (y + 0.03)], [W * 0.44, H * y]], 3), lw(1), { taper: 0.4 });
  p.band([[W * 0.05, -3], [W * 0.05, H + 3]], W * 0.07, shade(GLOVE, 0.7), lw(1.1));
}
function paintFinger(p: Pen): void {
  paintFingerBase(p, { tone: 0.8 });
  p.fill(spline([[p.w * 0.14, p.h * 0.44], [p.w * 0.3, p.h * 0.425], [p.w * 0.42, p.h * 0.45], [p.w * 0.3, p.h * 0.49]], 3, true), mat.white, 0.2);
}
/** Stulpe des Handschuhs am Unterarm: Rippen, Messingschnalle / the glove's gauntlet on the forearm: ribs, brass clasp */
function paintTrousers(p: Pen): void {
  paintLegBase(p, { folds: 0.8, seed: 31 });
  const W = p.w, H = p.h, lw = lineScale(W / 1.07);
  // Buegelfalte vorn / pressed crease at the front
  p.line(spline([[W * 0.14, H * 0.75], [W * 0.5, H * 0.752], [W * 0.98, H * 0.75]], 4), lw(1.1), { taper: 0.15, wobble: 0.2 });
  p.shade([[W * 0.14, H * 0.75], [W, H * 0.75], [W, H * 0.79], [W * 0.14, H * 0.78]], 0.86, 0.8);
}
/** Polarstiefel: gefuetterter Rand, drei Messingschnallen, Steppnaehte / polar boot: lined rim, three brass clasps, quilting */
function paintBootShaft(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.45);
  paintBootShaftBase(p, { cuff: mix(mat.snow, L.primary, 0.3), cuffW: 0.13, shine: 0.45 });
  // Fellrand: Zacken in den Schaft / fur rim: jags into the shaft
  const jag: Pt[] = [];
  for (let i = 0; i <= 26; i++) jag.push([W * (0.13 + (i % 2 ? 0.035 : 0)), (H * i) / 26]);
  p.fill([...jag, [W * 0.1, H], [W * 0.1, 0]], mix(mat.snow, L.primary, 0.3));
  p.line(jag, lw(1), { wobble: 0.2 });
  for (const x of [0.3, 0.5, 0.7]) {
    p.fill([[W * x, 0], [W * (x + 0.06), 0], [W * (x + 0.06), H], [W * x, H]], shade(SLATE, 0.6));
    p.line([[W * x, 0], [W * x, H]], lw(1), { taper: 0 });
    p.line([[W * (x + 0.06), 0], [W * (x + 0.06), H]], lw(1), { taper: 0 });
    const b = rrect(W * (x - 0.012), H * 0.69, W * 0.085, H * 0.1, 2);
    p.fill(b, BRASS);
    p.line(b, lw(1), { closed: true, wobble: 0.1 });
    p.fill([[W * x, H * 0.7], [W * (x + 0.03), H * 0.7], [W * (x + 0.03), H * 0.725], [W * x, H * 0.725]], BRASS_LIGHT, 0.8);
  }
}
function paintBootFoot(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.4);
  paintBootFootBase(p, { shine: 0.45, cap: shade(SLATE, 0.62) });
  p.stitch([[W * 0.3, H * 0.3], [W * 0.5, H * 0.26], [W * 0.64, H * 0.3]], 3, 2.6, 0.9, 0.7);
  p.stitch([[W * 0.3, H * 0.7], [W * 0.5, H * 0.74], [W * 0.64, H * 0.7]], 3, 2.6, 0.9, 0.7);
  void lw;
}
/** Probenglas (s vom Boden zur Oeffnung, t rundum): Glanzstreifen, Spiegel der Fluessigkeit, Blasen, Teilstriche / sample vial: shine streak, the liquid's level, bubbles, graduation marks */
function paintVial(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.24);
  p.fill([[W * 0.04, H * 0.34], [W * 0.92, H * 0.34], [W * 0.92, H * 0.42], [W * 0.04, H * 0.42]], mat.white, 0.7);
  p.fill([[W * 0.1, H * 0.6], [W * 0.5, H * 0.6], [W * 0.5, H * 0.63], [W * 0.1, H * 0.63]], mat.white, 0.4);
  // Spiegel der Fluessigkeit bei s = 0.62 / the liquid's level at s = 0.62
  p.line([[W * 0.78, 0], [W * 0.78, H]], lw(1.1), { taper: 0, wobble: 0.1 });
  p.fill([[W * 0.745, 0], [W * 0.78, 0], [W * 0.78, H], [W * 0.745, H]], mat.white, 0.45);
  for (const [x, y, r] of [[0.2, 0.2, 2.6], [0.34, 0.74, 2], [0.46, 0.5, 1.6], [0.5, 0.16, 1.8]] as [number, number, number][]) { p.spot(W * x, H * y, lw(r), mat.white, 0.75); p.line(arc(W * x, H * y, lw(r), lw(r), 0, Math.PI * 2, 10), lw(0.6), { closed: true }); }
  for (let i = 0; i < 6; i++) p.line([[W * (0.3 + i * 0.08), H * 0.5], [W * (0.3 + i * 0.08), H * (i % 2 ? 0.6 : 0.68)]], lw(0.7), { taper: 0 });
  p.line([[W * 0.985, 0], [W * 0.985, H]], lw(1.2), { taper: 0 });
}
/** Messuhr: Messinggehaeuse, helles Zifferblatt mit Zeiger und gruenem Feld / gauge: brass case, light dial with needle and a green field */
function paintGauge(p: Pen): void {
  const W = p.w, c = W / 2, lw = lineScale(W / 0.11);
  goldDisc(p, c, c, W * 0.48, lw(1.4), BRASS);
  p.spot(c, c, W * 0.36, mat.paper);
  p.line(arc(c, c, W * 0.36, W * 0.36, 0, Math.PI * 2, 26), lw(1.2), { closed: true, wobble: 0.1 });
  p.fill([[c, c], ...arc(c, c, W * 0.33, W * 0.33, -0.5, 0.4, 8)], GLOW);
  for (let i = 0; i < 9; i++) { const a = Math.PI + 0.3 + (i / 8) * (Math.PI - 0.6); p.line([[c + Math.cos(a) * W * 0.27, c + Math.sin(a) * W * 0.27], [c + Math.cos(a) * W * 0.33, c + Math.sin(a) * W * 0.33]], lw(0.8), { taper: 0 }); }
  p.line([[c, c], [c + W * 0.24, c - W * 0.14]], lw(1.5), { taper: 0.3 });
  p.dot(c, c, lw(1.6));
}

/** Kittelschoss aussen: s rundum (0 und 1 = Vorderkanten, 0.5 = hinten), t von der Schale zum Saum / coat skirt outside: s around (0 and 1 = front edges, 0.5 = back), t from the shell to the hem */
function paintTail(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.9);
  p.gradient(0, H * 0.3, W, H * 0.7, [0, H * 0.3], [0, H], 1, 0.88);
  paintDrapeFolds(p, TAIL_FOLDS, { top: 0.24, tone: 0.82, width: 0.7, line: 1.3 });
  // gruene Kante an beiden Vorderkanten und am Saum / green edge at both front edges and at the hem
  for (const x of [5, W - 5]) p.band([[x, -4], [x, H + 4]], 9, TRIM, lw(1.3));
  p.band([[-4, H - 6], [W + 4, H - 6]], 8, TRIM, lw(1.2));
  // Seitennaehte (bei 0.2 und 0.8 wie an der Schale), Rueckennaht mit Schlitz / side seams (at 0.2 and 0.8 as on the shell), back seam with a vent
  for (const x of [0.2, 0.8]) p.line(spline([[W * x, 0], [W * x + 2, H * 0.5], [W * x, H - 10]], 4), lw(1.4), { taper: 0.05, wobble: 0.4 });
  p.line(spline([[W * 0.5, 0], [W * 0.5 + 1, H * 0.5], [W * 0.5, H - 10]], 4), lw(1.3), { taper: 0.05, wobble: 0.3 });
  p.shade([[W * 0.5, H * 0.46], [W * 0.512, H * 0.46], [W * 0.516, H - 10], [W * 0.5, H - 10]], 0.78, 0.9);
  // die Brusttasche der Schale endet hier; darunter grosse aufgesetzte Taschen / the shell's breast pocket ends here; large patch pockets below
  for (const s of [-1, 1]) {
    const x0 = W * (0.5 + s * 0.35), x1 = W * (0.5 + s * 0.46);
    p.line([[x0, -2], [x0 + 1, H * 0.035], [x1, H * 0.04], [x1, -2]], lw(1.3), { wobble: 0.3 });
    const cx = W * (0.5 + s * 0.385), y0 = H * 0.34, w = W * 0.05, h = H * 0.2;
    const body: Pt[] = [[cx - w, y0], [cx + w, y0], [cx + w, y0 + h], [cx - w, y0 + h]];
    p.shade(body.map((q): Pt => [q[0] + 2, q[1] + 4]), 0.8, 0.9);
    p.line(body, lw(1.4), { closed: true, wobble: 0.3 });
    p.stitch([[cx - w + 4, y0 + 6], [cx + w - 4, y0 + 6]], 4, 3.2, 1, 0.62);
    p.band([[cx - w, y0 + 2], [cx + w, y0 + 2]], 4, TRIM, lw(0.9));
  }
  // Rueckengurt mit zwei Messingknoepfen / half belt at the back with two brass buttons
  const hb: Pt[] = [[W * 0.41, H * 0.1], [W * 0.59, H * 0.1], [W * 0.59, H * 0.15], [W * 0.41, H * 0.15]];
  p.shade(hb.map((q): Pt => [q[0] + 2, q[1] + 3]), 0.78, 0.9);
  p.line(hb, lw(1.3), { closed: true, wobble: 0.2 });
  for (const x of [0.425, 0.575]) goldDisc(p, W * x, H * 0.125, 4, lw(0.9), BRASS);
  // Flecken vom Labor / stains from the lab
  p.splatter(W * 0.05, H * 0.6, W * 0.3, H * 0.3, 9, mix(GLOW, COAT, 0.45), 23, { size: 3.2, alpha: 0.8 });
}
/** Kittelschoss innen: Futter, Falten / coat skirt inside: lining, folds */
function paintTailIn(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.9);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 0.82, 1.04);
  paintDrapeFolds(p, TAIL_FOLDS, { phase: 0.25, side: -1, top: 0.2, tone: 0.78, width: 0.7, line: 1.1 });
  for (const x of [5, W - 5]) p.band([[x, -4], [x, H + 4]], 7, TRIM, lw(1.1));
  p.band([[-4, H - 6], [W + 4, H - 6]], 6, TRIM, lw(1.1));
}

/** Rueckenzelle der Bueste (unter dem Kittel verborgen) bleibt; Brust ohne Verlauf / the bust's back cell (hidden below the coat) stays; chest without the fade */
function bodyCells(m: MoodArt): Cell[] {
  const fix = noFade(['chest', 'back', 'side']);
  const K = 1.4;
  return [
    ...velkar.cells(m).map((c) => (HEAD_CELLS.has(c.name) || c.name === 'coat' ? tiny(c) : fix(c))),
    ...([
      { name: 'vest', w: 440, h: 88, paint: paintVest },
      { name: 'belt', w: 320, h: 24, paint: (p: Pen) => paintLeatherBand(p, { seed: 9 }) },
      { name: 'buckle', w: 56, h: 40, paint: paintBuckle },
      { name: 'sleeve', w: 304, h: 144, paint: paintSleeve },
      { name: 'cuff', w: 48, h: 144, paint: paintCuff },
      { name: 'glove', w: 96, h: 112, paint: paintGlove },
      { name: 'finger', w: 64, h: 32, paint: paintFinger },
      { name: 'trousers', w: 296, h: 152, paint: paintTrousers },
      { name: 'bootShaft', w: 176, h: 144, paint: paintBootShaft },
      { name: 'bootFoot', w: 144, h: 112, paint: paintBootFoot },
      { name: 'vial', w: 112, h: 56, paint: paintVial },
      { name: 'gauge', w: 64, h: 64, paint: paintGauge },
    ] as Cell[]).map((c) => scaled(c, K)),
    { name: 'pelvis', w: 304, h: 88, paint: paintPelvis },
  ];
}
function coatCells(): Cell[] {
  const fix = noFade(['coat']);
  return [
    ...velkar.cells(NEUTRAL).map((c) => (c.name === 'coat' ? scaled(fix(c), 1.15) : tiny(c))),
    { name: 'tail', w: 896, h: 400, paint: paintTail },
    { name: 'tailIn', w: 896, h: 264, paint: paintTailIn },
  ];
}

// ---------- Mimik / expressions ----------

const SIDE = velkar.side ?? 1;
const NEUTRAL = moodArt('neutral', SIDE);
export const FACES: Record<string, MoodArt> = {
  neutral: NEUTRAL,
  // Akt VI (F01): der Befehl im Zorn, die Zeichnung der Bueste in der Stimmung 'angry' (Brauen tief, Zornesfalten, Mund offen)
  // act VI (F01): the order given in anger, the bust's drawing in the 'angry' mood (brows low, frown lines, mouth open)
  order: moodArt('angry', SIDE),
  // duennes ueberlegenes Laecheln: ein Mundwinkel hoch, eine Braue gehoben, die Lider schmal / a thin superior smile: one corner of the mouth up, one brow raised, the lids narrow
  smile: { ...NEUTRAL, smile: 0.045, asym: SIDE * 0.07, browIn: (s) => (s === SIDE ? 0.04 : -0.03), browOut: (s) => (s === SIDE ? 0.06 : -0.008), upper: (s) => (s === SIDE ? 0.1 : 0.24), lower: (s) => (s === SIDE ? 0.1 : 0.18), forehead: 0.5 },
  smilehalf: { ...NEUTRAL, smile: 0.022, asym: SIDE * 0.035, browIn: (s) => (s === SIDE ? 0.02 : -0.015), browOut: (s) => (s === SIDE ? 0.03 : -0.004), upper: (s) => (s === SIDE ? 0.05 : 0.12), lower: (s) => (s === SIDE ? 0.05 : 0.09), forehead: 0.42 },
  narrow: { ...NEUTRAL, browIn: () => -0.05, browOut: () => 0.02, upper: () => 0.22, lower: () => 0.22, iris: 0.96, frown: 0.85, forehead: 0.5 },
  blink: { ...NEUTRAL, upper: () => 0.62, lower: () => 0.22, browIn: () => -0.012, browOut: () => -0.008 },
};
export const headAtlas = (face: string): string => (face === 'neutral' ? 'fig-velkar-head' : `fig-velkar-head-${face}`);
const BODY_ATLAS = 'fig-velkar-body', COAT_ATLAS = 'fig-velkar-coat';
const defineHead = (face: string): AtlasLayout => defineHeadAtlas(headAtlas(face), velkar.cells(FACES[face]), TORSO_CELLS);

// ---------- Aufbau / build ----------

function body(H: Human, A: AtlasLayout): void {
  const { b, sk, rig } = H;
  const bust = new Bust(velkar, A, NEUTRAL, rule);
  const spine = sk.chain(['root', 'spine', 'chest'], 0.07);
  sk.part(spine, () => addKeepingFx(b, bust.part('chest')));
  sk.part('chest', () => addKeepingFx(b, bust.part('collar')));
  sk.part(sk.chain(['chest', 'neck', 'head'], [0.05, 0.045, 0.05]), () => addKeepingFx(b, bust.part('neck')));

  trunk(H, { region: A.get('vest'), color: VEST, rows: rowsBetween(ROWS, 0, VEST_END), beltY: -9 });
  trunk(H, { region: A.get('pelvis'), color: PANTS, rows: rowsBetween(ROWS, -0.26, HEM), beltY: BELT_Y[0], follow: 0.6 });
  belt(H, ROWS, BELT_Y[0], BELT_Y[1], A.get('belt'), LEATHER, 0.02, 0.3);
  sk.part('root', () => {
    const q = trunkAt(ROWS, 0, (BELT_Y[0] + BELT_Y[1]) / 2);
    b.add(sheet((u, v) => new THREE.Vector3((u - 0.5) * 0.13, BELT_Y[0] - 0.01 + v * (BELT_Y[1] - BELT_Y[0] + 0.02), q.p.z + 0.03 + 0.007 * Math.sin(Math.PI * u)),
      { nu: 6, nv: 3, region: A.get('buckle'), back: A.get('blank'), thick: 0.012, color: BRASS, backColor: BRASS_DARK, flip: true }), null, { gloss: 0.6, crease: 1 });
    const at = (a: number, y: number, lift: number) => { const p = trunkPoint(ROWS, a, y); const r = Math.hypot(p.x, p.z + 0.01) || 1; return new THREE.Vector3(p.x * (1 + lift / r), y, (p.z + 0.01) * (1 + lift / r) - 0.01); };
    // Probenhalter links vorn: Lederlasche mit drei Glaesern (leuchten), Messingkappen / sample rack at the left front: leather flap with three vials (glowing), brass caps
    const aL = Math.PI * 0.27, n = new THREE.Vector3(Math.cos(aL), 0, Math.sin(aL)), side = new THREE.Vector3(-n.z, 0, n.x);
    b.add(pouch(at(aL, -0.235, 0.036), at(aL, -0.4, 0.04), 0.085, 0.016, n, A.get('blank'), LEATHER), null, { crease: 0.9, gloss: 0.3 });
    for (let i = -1; i <= 1; i++) {
      const c0 = at(aL, -0.215, 0.066).addScaledVector(side, i * 0.05), c1 = at(aL, -0.43, 0.07).addScaledVector(side, i * 0.05);
      b.add(rod(c0.clone().lerp(c1, 0.22), c1, 0.019, A.get('blank'), GLOW, { out: n, seg: 10, step: 0.04, cap1: 0.018 }), null, { crease: 0.5, gloss: 0.9 });
      b.add(rod(c0, c0.clone().lerp(c1, 0.24), 0.02, A.get('blank'), GLASS, { out: n, seg: 10, step: 0.03 }), null, { crease: 0.5, gloss: 1 });
      b.add(rod(c0.clone().lerp(c1, -0.07), c0.clone().lerp(c1, 0.03), 0.024, A.get('blank'), BRASS, { out: n, seg: 10, step: 0.02, cap0: 0.008 }), null, { crease: 0.8, gloss: 0.6 });
    }
    b.add(rod(at(aL, -0.3, 0.085).addScaledVector(side, -0.085), at(aL, -0.3, 0.085).addScaledVector(side, 0.085), 0.011, A.get('blank'), LEATHER, { out: n, flat: 0.5, seg: 8 }), null, { crease: 0.8 });
    // Messuhr rechts vorn an einer Lasche / gauge at the right front on a strap
    const aR = Math.PI * 0.73, m = new THREE.Vector3(Math.cos(aR), 0, Math.sin(aR));
    b.add(pouch(at(aR, -0.235, 0.03), at(aR, -0.35, 0.034), 0.03, 0.012, m, A.get('blank'), LEATHER), null, { crease: 0.9, gloss: 0.3 });
    const gc = at(aR, -0.385, 0.045);
    b.bone(gc.clone().addScaledVector(m, -0.008), gc.clone().addScaledVector(m, 0.02), new THREE.Vector3(0, 1, 0), () => {
      b.add(rod(new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, 0.024, 0), 0.058, A.get('blank'), BRASS, { seg: 20, step: 0.012 }), null, { crease: 0.9, gloss: 0.6 });
      b.add(sheet((u, v) => { const a = u * Math.PI * 2, r = 0.056 * v; return new THREE.Vector3(Math.cos(a) * r, 0.0255, -Math.sin(a) * r); }, { nu: 20, nv: 2, region: A.get('gauge'), color: BRASS, st: (u, v) => [0.5 + Math.cos(u * Math.PI * 2) * v * 0.5, 0.5 - Math.sin(u * Math.PI * 2) * v * 0.5], flip: true }), null, { crease: 0, gloss: 0.5 });
    });
  });

  legs(H, { trouser: A.get('trousers'), color: PANTS, flare: 0.05, bulk: 0.8 });
  boots(H, { shaft: A.get('bootShaft'), foot: A.get('bootFoot'), color: BOOT, soleColor: mix(mat.snow, L.primary, 0.45), gloss: 0.3, height: 0.46, size: 0.96, sole: 1.5 });
  arms(H, { sleeve: A.get('sleeve'), cuff: A.get('cuff'), color: COAT, cuffColor: COAT, bulk: 0.8, cuffLen: 0.12, cuffGrow: 0.014 });
  hands(H, { back: A.get('glove'), finger: A.get('finger'), color: GLOVE });
  // Probenglas in der rechten Hand (Griffachse = z der Hand): Glas, leuchtende Probe, Messingkappe
  // sample vial in the right hand (grip axis = the hand's z): glass, glowing sample, brass cap
  sk.part('handR', () => {
    const at = (z: number) => rig.point('handR', [0.04 * P.hand, -0.104 * P.hand, 0.012 + z]);
    const out = rig.dir('handR', [1, 0, 0]);
    const len = 0.275, level = 0.215;
    b.add(limb([at(-0.085), at(-0.085 + len)], () => 0.031, { seg: 14, step: 0.02, region: A.get('vial'), out, color: (d) => (d < level ? GLOW : GLASS), cap0: 0.03 }), null, { crease: 0.4, gloss: 0.9 });
    b.add(rod(at(-0.09 + len), at(-0.055 + len), 0.037, A.get('blank'), BRASS, { out, seg: 14, step: 0.01, cap1: 0.012 }), null, { crease: 0.8, gloss: 0.6 });
  });
}

/** Kittel: die Schale der Bueste (ohne ihren unteren Rand) und daran der Schoss / the coat: the bust's shell (without its bottom rim) and the skirt attached to it */
function coat(H: Human, A: AtlasLayout): void {
  const { b, sk } = H;
  const bust = new Bust(velkar, A, NEUTRAL, rule);
  const spine = sk.chain(['root', 'spine', 'chest'], 0.07);
  sk.part(spine, () => addKeepingFx(b, bust.partWhere(['coat'], (c, n) => !(c.y < 0.012 && n.y < -0.5))));
  drape(H, {
    top: (a) => shellPoint(T, a, 0, SHELL_GROW),
    a0: Math.PI / 2 + SHELL_G, a1: 2.5 * Math.PI - SHELL_G, open: -0.2, yHem: TAIL_HEM,
    spread: (v) => 0.19 * Math.pow(v, 1.3), folds: TAIL_FOLDS, ripple: 0.034, kx: 0.9, kz: 1.25, back: 0.03, lift: 0.02,
    nu: 72, nv: 52, region: A.get('tail'), inner: A.get('tailIn'), thick: 0.014, color: COAT, innerColor: COAT_IN, crease: 0.5,
    bone: 'root', clothTop: -0.2, power: 1.1, skin: spine,
  });
}

export type VelkarPart = 'body' | 'head' | 'coat';
let RIG: Rig | null = null;
export function velkarRig(): Rig { return (RIG ??= humanRig(P)); }

export function buildVelkar(part: VelkarPart): THREE.BufferGeometry {
  const id = part === 'body' ? BODY_ATLAS : part === 'coat' ? COAT_ATLAS : headAtlas('neutral');
  const A = part === 'head' ? defineHead('neutral') : heroAtlas(id, part === 'body' ? () => bodyCells(NEUTRAL) : coatCells);
  const rig = velkarRig();
  const b = new UvBuilder(A.get('blank')), sk = new Skinner(b, rig);
  const H: Human = { b, sk, rig, P };
  if (part === 'body') body(H, A);
  else if (part === 'head') {
    sk.part('head', () => {
      addKeepingFx(b, new Bust(velkar, A, NEUTRAL, rule).part('head'));
      // Kinnbart am Kinn: der Bart der Bueste setzt hinter dem Kinn an und taucht erst ueber dem Kragen auf; ein Bueschel
      // vom Kinn bis in den Bart schliesst die Luecke / goatee at the chin: the bust's beard starts behind the chin and
      // only shows above the collar; a tuft from the chin into the beard closes the gap
      b.add(tube([[0, 0.497, 0.158], [0.002, 0.462, 0.168], [0.004, 0.415, 0.166], [0.006, 0.365, 0.186]], (t) => { const k = Math.sin(Math.PI * Math.min(1, 0.2 + t * 0.72)); return [0.004 + 0.017 * k, 0.006 + 0.037 * k * (1 - 0.25 * t)]; },
        { seg: 10, samples: 14, region: A.get('beard'), out: [0, 0.1, 1], front: true, color: HAIR }), null, { crease: 0.5 });
    });
  }
  else coat(H, A);
  return finish(b, sk, id, part === 'head' ? 'head' : 'root', { faction: 'velkar', part, floor: FLOOR, faces: Object.keys(FACES).map(headAtlas), glow: [[GLOW.r, GLOW.g, GLOW.b]] });
}
export const velkarFaceAtlas = (face: string): THREE.BufferGeometry => atlasOnlyModel(headAtlas(face), defineHead(face));
