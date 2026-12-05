/**
 * Nur Filmexport (Anime-Schnitt, Stufe A3): Zivilisten und Soldaten der alten Welt aus dem Figurenbaukasten. Eine kleine
 * Garderobe auf dem Menschen des Baukastens: Hafenarbeiter, Bankier in Abendgarderobe, Dame, Angestellter, Mutter, alter
 * Mann mit Stock, Junge, Maedchen, Soldat der Verteilungskriege (vor den Fraktionen: ohne Abzeichen). Jede Figur ist eine
 * Tabelle (Koerperbau, Kleidung, Kopf, Haar, Hut); dazu Requisiten an eigenen Knochen (Kiste auf der Schulter, Glas,
 * Stock, Gewehr, Feder) und eine schlichte Fahne. Alle teilen sich einen Atlas ('fig-civil'), die Farben der Kleidung
 * liegen als Eckenfarben vor und werden in Blender je Person umgefaerbt (meta.palette). Fuer Nahaufnahmen gibt es den
 * Kopf als eigenes Teil mit grossem Gesicht und weiteren Gesichtszeichnungen. Das Spiel ruft nichts davon auf.
 * Film export only (anime cut, stage A3): civilians and soldiers of the old world from the figure kit. A small wardrobe
 * on the kit's human: dock worker, banker in evening dress, lady, clerk, mother, old man with a stick, boy, girl, a
 * soldier of the distribution wars (before the factions: no insignia). Every figure is a table (build, clothes, head,
 * hair, hat); plus props on bones of their own (crate on the shoulder, glass, stick, rifle, quill) and a plain flag.
 * They all share one atlas ('fig-civil'); the clothes' colours are vertex colours and are recoloured per person in
 * Blender (meta.palette). For close-ups the head exists as a piece of its own with a large face and further face
 * drawings. The game calls none of this.
 */
import * as THREE from 'three';
import { mix, rng, shade, type ColorLike } from '../../../src/render/models/kit';
import { mat } from '../../../src/render/models/look';
import { primitives } from '../../../src/design/tokens';
import { Sculpt, type FaceShape } from '../../../src/render/models/sculpt';
import { atlasDef, defineAtlas, hasAtlas, spline, type Cell, type Pen, type Pt } from '../../../src/render/models/inked/atlas';
import { earGeometry, faceMap, headGeometry, revolve, sheet, type FaceMap, type SheetOpts } from '../../../src/render/models/inked/leaderKit';
import { drawBrow, drawEye, drawMouth, drawNose, fold, lineScale, paintEar, shadow, wrinkle } from '../../../src/render/models/inked/leaderPaint';
import { UvBuilder, type AtlasLayout, type Region } from '../../../src/render/models/inked/uvkit';
import { bump, curve, ell, limb, lod, outward, Rig, Skinner, smooth, withLod } from './figureKit';
import { boots, floorY, hands, HERO, humanRig, legs, trunk, trunkPoint, type Human, type HumanProp, type TrunkRow } from './figureHuman';
import { finish } from './figureKorvat';
import { paintBootFootBase, paintBootShaftBase, paintLegBase, paintSkinFinger, paintSkinHand, paintSleeveBase, rowsBetween } from './figureLead';

const C = primitives.color;
export const CIVIL_ATLAS = 'fig-civil';
const gauss = (x: number, w: number) => Math.exp(-((x / w) ** 2));
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

/**
 * Platte, deren Oberseite von einem Punkt weg zeigt (die Richtung der Normale haengt sonst von der Parametrisierung ab).
 * A sheet whose top side faces away from a point (the normal's direction otherwise depends on the parametrisation).
 */
function faced(f: (u: number, v: number) => THREE.Vector3, o: SheetOpts, from: THREE.Vector3, at: [number, number] = [0.5, 0.5]): THREE.BufferGeometry {
  const e = 1e-3, p = f(at[0], at[1]);
  const n = f(at[0] + e, at[1]).sub(f(at[0] - e, at[1])).cross(f(at[0], at[1] + e).sub(f(at[0], at[1] - e)));
  return sheet(f, { ...o, flip: n.dot(p.sub(from)) < 0 });
}

// ---------- Farben (nur Tokens) / colours (tokens only) ----------

const SKIN = shade(mix(mat.skin, mat.orange, 0.12), 0.98);
const SKIN_PALE = mix(SKIN, mat.paper, 0.3);
const HAIR_DARK = shade(mat.wood, 0.5), HAIR_BROWN = shade(mat.wood, 0.85), HAIR_GREY = mix(C.smoke400, mat.paper, 0.25), HAIR_WHITE = mix(mat.paper, C.smoke300, 0.25);
const HAIR_AUBURN = mix(C.rust600, mat.wood, 0.45), HAIR_FAIR = mix(mat.sand, mat.wood, 0.3);
const WOOL = mix(C.ink700, C.smoke700, 0.45), BLACK = mix(C.ink900, C.ink700, 0.5);
const DRAB = mix(C.olive600, C.smoke700, 0.45), CANVAS = mix(mat.sand, C.smoke400, 0.4), LINEN = mix(mat.paper, mat.sand, 0.35);
const LEATHER = shade(mat.wood, 0.75), BOOT = mat.dark;
const WINE = mix(C.red700, C.ink700, 0.35), TEAL = mix(C.meridonTeal, C.ink700, 0.3), PLUM = mix(C.flowerViolet, C.ink700, 0.5);

// ---------- Koerperbau / builds ----------

/** Mann: wie der Soldat des Heers (schlanker als der Held) / man: as the army's soldier (slimmer than the hero) */
const MAN: HumanProp = { ...HERO, thigh: 0.74, shin: 0.67, shoulder: [0.3, 0.235, -0.012], clav: [0.09, 0.33, -0.012], hand: 0.95 };
/** Frau: schmalere Schultern, kuerzere Arme, kleinere Haende; Wirbelsaeule wie der Mann (Koepfe passen auf beide) / woman: narrower shoulders, shorter arms, smaller hands; the spine as the man's (heads fit both) */
const WOMAN: HumanProp = { ...MAN, hipX: 0.155, shoulder: [0.258, 0.23, -0.012], clav: [0.08, 0.33, -0.012], upperArm: 0.47, foreArm: 0.41, hand: 0.86 };
/** Kind: kurzer Rumpf, kurze Glieder; der Kopf wird groesser gebaut (HEAD_K): rund fuenf Koepfe / child: short trunk, short limbs; the head is built larger (HEAD_K): about five heads */
const CHILD: HumanProp = { ...MAN, hipY: -0.36, hipX: 0.12, thigh: 0.5, shin: 0.48, shoulder: [0.225, 0.215, -0.012], clav: [0.07, 0.32, -0.012], upperArm: 0.34, foreArm: 0.3, hand: 0.8 };
const CHILD_HEAD = 1.26;
export type Build = 'man' | 'woman' | 'child';
const PROPS: Record<Build, HumanProp> = { man: MAN, woman: WOMAN, child: CHILD };
const RIGS = new Map<Build, Rig>();
/**
 * Skelett je Koerperbau: der Mensch des Baukastens, dazu Knochen fuer Requisiten. propR / propL sitzen im Griff der Hand
 * (y des Knochens = Griffachse; Pose 'up' stellt das Gehaltene lotrecht), load liegt ueber der rechten Schulter (Kiste).
 * Skeleton per build: the kit's human plus bones for props. propR / propL sit in the hand's grip (the bone's y = the grip
 * axis; the pose 'up' stands the held thing plumb), load lies above the right shoulder (crate).
 */
export function civilRig(build: Build): Rig {
  let r = RIGS.get(build);
  if (r) return r;
  const P = PROPS[build], k = P.hand;
  r = humanRig(P);
  for (const [S, s] of [['R', -1], ['L', 1]] as [string, number][]) r.add({ name: `prop${S}`, parent: `hand${S}`, offset: [-s * 0.045 * k, -0.105 * k, 0.01 * k], kind: 'free', bind: [90, 0, 0] });
  r.add({ name: 'load', parent: 'chest', offset: [-P.shoulder[0] - 0.2, P.shoulder[1] - P.chestY + 0.1, 0.03], kind: 'free' });
  RIGS.set(build, r);
  return r;
}

// ---------- Tabellen / tables ----------

// star / flare (Stufe D1, Hirte): Blick nach oben mit dem Spiegelbild eines fallenden Lichts in der Iris, klein / gross
// star / flare (stage D1, shepherd): looking up with the reflection of a falling light in the iris, small / large
type Mood = 'neutral' | 'wide' | 'widehalf' | 'blink' | 'up' | 'star' | 'flare';
interface FaceSpec {
  shape: Partial<FaceShape>;
  skin: THREE.Color;
  iris: ColorLike;
  eye: { w: number; h: number; tilt?: number; upper?: number; lower?: number; lashes?: number; wing?: number; crease?: number; bag?: number; lid?: number; irisR?: number; shadow?: ColorLike };
  brow: { thick: number; colour: ColorLike; arch?: number; wild?: number; lift?: number; slope?: number; strands?: number };
  nose: { w: number; shade?: number };
  mouth: { w: number; lipU: number; lipL: number; colour?: ColorLike; smile?: number; line?: number };
  /** Falten 0..1, eingefallene Wangen 0..1, Bartschatten 0..1, Wangenrot 0..1 / wrinkles, hollow cheeks, stubble, blush */
  age?: number; gaunt?: number; stubble?: number; blush?: number; freckles?: boolean;
  moustache?: { colour: ColorLike; w: number; droop?: number };
  /** Schatten eines Hutrands ueber der Stirn 0..1 / shade of a hat rim across the forehead 0..1 */
  rim?: number;
  /** Farbe des Glanzpunkts bei aufgerissenen Augen / colour of the highlight with eyes wide open */
  glint?: ColorLike;
  /** Nahaufnahme (Stufe D2): mehr gezeichnete Falten, Bartstoppeln als Striche, Altersflecken / close-up: more drawn wrinkles, stubble as strokes, age spots */
  detail?: number;
}
interface HairSpec {
  colour: THREE.Color;
  /** Rand der Haarkappe in Grad vom Scheitel (hinten oben): vorn, Seiten, Nacken / edge of the hair cap in degrees from the crown (upper back): front, sides, nape */
  front: number; side: number; nape: number;
  lift: number;
  /** nur ein Kranz (Glatze): Anteil 0..1, ab dem das Haar beginnt / a wreath only (bald): the share 0..1 from which the hair starts */
  from?: number;
  /** Fransen am Rand: Anzahl und Tiefe in Grad / jags along the edge: count and depth in degrees */
  jag?: [number, number];
  bun?: boolean; beard?: boolean;
  /** Hochfrisur: mehr Volumen ueber der Stirn und am Oberkopf, im Nacken anliegend / an updo: more volume above the forehead and on the crown, close at the nape */
  updo?: boolean;
  /** Rand laeuft duenn auf der Haut aus (Erwachsene); ohne: dicker Rand wie ein geschnittener Pony (Kinder) / the edge thins out onto the skin (adults); without: a thick edge like a cut fringe (children) */
  soft?: boolean;
  /** Scheitel: der Haaransatz weicht in der Mitte um so viele Grad zurueck / parting: the hairline recedes by this many degrees in the middle */
  part?: number;
  /** langes Haar im Nacken bis auf die Schultern (Laenge in Modelleinheiten) / long hair at the nape down to the shoulders (length in model units) */
  long?: number;
}
type Hat = 'none' | 'cap' | 'tophat' | 'bowler' | 'scarf' | 'helmet';
type Dress = 'shirt' | 'suit' | 'evening' | 'coat' | 'gown' | 'frock' | 'kid' | 'kidfrock' | 'great';
interface Person {
  build: Build; dress: Dress; face: FaceSpec; hair: HairSpec; hat: Hat;
  /** Farben: Oberteil, Hose / Rock, Hut, Zweitfarbe (Weste, Schuerze, Tuch) / colours: top, trousers / skirt, hat, second colour (waistcoat, apron, shawl) */
  top: THREE.Color; bottom: THREE.Color; hatCol: THREE.Color; second: THREE.Color;
  bulk?: number; belly?: number; specs?: boolean;
  /** nur als Kopf fuer Nahaufnahmen (nicht im gemeinsamen Atlas, keine ganze Figur) / only as a head for close-ups (not in the shared atlas, no full figure) */
  closeup?: boolean;
  props?: ('crate' | 'glassR' | 'glassL' | 'stick' | 'rifle' | 'quill')[];
}

const FACE_YOUNG: FaceSpec = {
  shape: { jaw: 0.07, chin: 0.17, cheek: 0.06, noseLen: 0.26, noseW: 1.1, noseY: -0.2, mouthW: 0.4, mouthY: -0.57, eyeY: 0.1, eyeX: 0.4, flat: 0.1, brow: 0.07, crown: -0.05, temple: 0.09, lowY: 0.07 },
  skin: SKIN, iris: shade(mat.wood, 0.8),
  eye: { w: 0.185, h: 0.098, tilt: 0.02, upper: 0.2, lower: 0.12, crease: 0.04, lid: 4, irisR: 0.086 },
  brow: { thick: 0.095, colour: HAIR_DARK, arch: 0.02, wild: 0.25, strands: 3 },
  nose: { w: 1.1, shade: 0.84 }, mouth: { w: 0.2, lipU: 0.018, lipL: 0.044 }, stubble: 0.7, age: 0.0,
};
const FACE_GENT: FaceSpec = {
  shape: { jaw: 0.1, chin: 0.1, cheek: 0.11, noseLen: 0.28, noseW: 1.2, noseY: -0.2, mouthW: 0.38, mouthY: -0.6, eyeY: 0.1, eyeX: 0.4, flat: 0.1, chinDown: 0.09, crown: -0.05, temple: 0.08, lowY: 0.06 },
  skin: mix(SKIN, mat.paper, 0.12), iris: mix(C.sky700, C.smoke700, 0.4),
  eye: { w: 0.172, h: 0.088, tilt: -0.02, upper: 0.24, lower: 0.1, crease: 0.045, bag: 0.7, lid: 3.6, irisR: 0.078 },
  brow: { thick: 0.07, colour: HAIR_GREY, arch: 0.03, wild: 0.2, strands: 3 },
  nose: { w: 1.2, shade: 0.84 }, mouth: { w: 0.18, lipU: 0.012, lipL: 0.036, smile: -0.01 }, age: 0.55,
  moustache: { colour: HAIR_GREY, w: 0.28, droop: 0.05 }, glint: C.nexusGlow,
};
const FACE_OLD: FaceSpec = {
  shape: { jaw: 0.08, chin: 0.14, cheek: 0.03, hollow: 0.07, temple: 0.07, noseLen: 0.3, noseW: 1.18, noseY: -0.21, mouthW: 0.36, mouthY: -0.6, eyeY: 0.09, eyeX: 0.4, flat: 0.1, brow: 0.08, crown: -0.04, lowY: 0.08 },
  skin: mix(SKIN, mat.paper, 0.2), iris: mix(C.sky700, C.smoke400, 0.5),
  eye: { w: 0.165, h: 0.078, tilt: -0.05, upper: 0.32, lower: 0.12, crease: 0.05, bag: 1, lid: 3.4, irisR: 0.07 },
  brow: { thick: 0.1, colour: HAIR_WHITE, arch: 0.03, wild: 0.7, strands: 4, slope: -0.02 },
  nose: { w: 1.18, shade: 0.82 }, mouth: { w: 0.17, lipU: 0.008, lipL: 0.028, smile: -0.02 }, age: 1, gaunt: 0.8,
};
const FACE_LADY: FaceSpec = {
  shape: { jaw: 0.2, chin: 0.2, chinDown: 0.08, cheek: 0.07, noseLen: 0.22, noseW: 0.84, noseY: -0.24, mouthW: 0.34, mouthY: -0.6, eyeY: 0.06, eyeX: 0.4, flat: 0.13, brow: 0.03, socket: 0.07, crown: -0.06, lowY: 0.08, temple: 0.06 },
  skin: SKIN_PALE, iris: mix(C.green700, C.teal500, 0.4),
  eye: { w: 0.205, h: 0.128, tilt: 0.09, upper: 0.16, lower: 0.06, lashes: 3, wing: 0.05, crease: 0.045, lid: 4.8, irisR: 0.108, shadow: mix(SKIN_PALE, C.flowerViolet, 0.3) },
  brow: { thick: 0.05, colour: HAIR_AUBURN, arch: 0.045, lift: 0.03, strands: 0 },
  nose: { w: 0.84, shade: 0.92 }, mouth: { w: 0.16, lipU: 0.032, lipL: 0.052, colour: mix(C.red500, SKIN, 0.2), smile: 0.012 }, blush: 0.8,
};
const FACE_WOMAN: FaceSpec = {
  shape: { jaw: 0.18, chin: 0.18, chinDown: 0.08, cheek: 0.05, hollow: 0.03, noseLen: 0.24, noseW: 0.9, noseY: -0.23, mouthW: 0.34, mouthY: -0.6, eyeY: 0.07, eyeX: 0.4, flat: 0.13, brow: 0.03, socket: 0.08, crown: -0.06, lowY: 0.08, temple: 0.06 },
  skin: SKIN, iris: shade(mat.wood, 0.9),
  eye: { w: 0.195, h: 0.108, tilt: 0.03, upper: 0.24, lower: 0.08, lashes: 2, wing: 0.03, crease: 0.045, bag: 0.6, lid: 4.2, irisR: 0.094 },
  brow: { thick: 0.055, colour: HAIR_BROWN, arch: 0.03, lift: 0.02, slope: -0.02, strands: 2 },
  nose: { w: 0.9, shade: 0.9 }, mouth: { w: 0.165, lipU: 0.024, lipL: 0.042, smile: -0.012 }, age: 0.3, gaunt: 0.4,
};
const FACE_CHILD: FaceSpec = {
  shape: { jaw: 0.06, chin: 0.05, cheek: 0.12, noseLen: 0.14, noseW: 0.8, noseY: -0.3, mouthW: 0.28, mouthY: -0.6, eyeY: -0.02, eyeX: 0.42, flat: 0.12, brow: 0.0, socket: 0.06, crown: 0.0 },
  skin: mix(SKIN, mat.paper, 0.1), iris: mix(mat.wood, C.orange500, 0.25),
  eye: { w: 0.225, h: 0.175, tilt: 0.03, upper: 0.1, lower: 0.02, lashes: 1, wing: 0.025, crease: 0.04, lid: 5, irisR: 0.152 },
  brow: { thick: 0.045, colour: HAIR_BROWN, arch: 0.03, lift: 0.0, strands: 0 },
  nose: { w: 0.8, shade: 0.94 }, mouth: { w: 0.115, lipU: 0.018, lipL: 0.034 }, blush: 0.9, freckles: true,
};
const FACE_SOLDIER: FaceSpec = { ...FACE_YOUNG, shape: { ...FACE_YOUNG.shape, hollow: 0.05, cheek: 0.04 }, gaunt: 0.6, stubble: 0.9, rim: 1, age: 0.3 };

/** Stufe D1: der Hirte in der Wueste (nur Kopf fuer die Nahaufnahme D01) / stage D1: the shepherd in the desert (head only for the close-up D01) */
const FACE_SHEPHERD: FaceSpec = {
  ...FACE_OLD, shape: { ...FACE_OLD.shape, cheek: 0.06, hollow: 0.06, brow: 0.1, socket: 0.08 },
  skin: shade(mix(SKIN, mat.wood, 0.42), 0.96), iris: shade(mat.wood, 0.62),
  eye: { ...FACE_OLD.eye, w: 0.17, h: 0.084, upper: 0.26, crease: 0.05, bag: 0.9, irisR: 0.074 },
  brow: { thick: 0.12, colour: HAIR_GREY, arch: 0.02, wild: 0.8, strands: 4, slope: -0.01 },
  age: 0.85, gaunt: 0.7, stubble: 1, glint: C.alienMoon100, detail: 1,
};
const HAIR_SHORT: HairSpec = { colour: HAIR_DARK, front: 99, side: 74, nape: 78, lift: 0.14, jag: [9, 4], soft: true };
const PEOPLE: Record<string, Person> = {
  worker: { build: 'man', dress: 'shirt', face: FACE_YOUNG, hair: HAIR_SHORT, hat: 'cap', top: LINEN, bottom: mix(C.timber600, C.ink700, 0.35), hatCol: mix(C.smoke700, C.timber600, 0.3), second: mix(C.smoke700, C.sky800, 0.25), bulk: 1.06 },
  banker: { build: 'man', dress: 'evening', face: FACE_GENT, hair: { colour: HAIR_GREY, front: 84, side: 74, nape: 78, lift: 0.1, jag: [7, 3], soft: true }, hat: 'none', top: BLACK, bottom: shade(BLACK, 0.96), hatCol: shade(BLACK, 1.04), second: mat.paper, bulk: 1.04, belly: 1, specs: true },
  gent: { build: 'man', dress: 'evening', face: FACE_GENT, hair: { colour: HAIR_GREY, front: 84, side: 74, nape: 78, lift: 0.1, soft: true }, hat: 'tophat', top: BLACK, bottom: shade(BLACK, 0.96), hatCol: shade(BLACK, 1.04), second: mat.paper, belly: 0.5 },
  clerk: { build: 'man', dress: 'suit', face: { ...FACE_GENT, moustache: undefined, age: 0.2, skin: SKIN, brow: { ...FACE_GENT.brow, colour: HAIR_BROWN } }, hair: { ...HAIR_SHORT, colour: HAIR_BROWN }, hat: 'bowler', top: WOOL, bottom: shade(WOOL, 0.9), hatCol: shade(WOOL, 0.7), second: WINE, bulk: 0.94 },
  oldman: { build: 'man', dress: 'coat', face: FACE_OLD, hair: { colour: HAIR_WHITE, front: 62, side: 76, nape: 80, lift: 0.06, from: 0.6, jag: [11, 5], beard: true }, hat: 'none', top: mix(C.timber600, C.smoke700, 0.5), bottom: mix(C.smoke700, C.ink700, 0.4), hatCol: WOOL, second: mix(C.rust600, C.smoke700, 0.5), bulk: 0.9 },
  lady: { build: 'woman', dress: 'gown', face: FACE_LADY, hair: { colour: HAIR_AUBURN, front: 104, side: 88, nape: 72, lift: 0.36, bun: true, updo: true, soft: true, part: 14 }, hat: 'none', top: TEAL, bottom: shade(TEAL, 0.97), hatCol: PLUM, second: mat.paper, bulk: 0.8 },
  mother: { build: 'woman', dress: 'frock', face: FACE_WOMAN, hair: { colour: HAIR_BROWN, front: 102, side: 80, nape: 74, lift: 0.06, soft: true, part: 12 }, hat: 'scarf', top: mix(C.rust600, C.smoke700, 0.45), bottom: mix(C.sky800, C.smoke700, 0.5), hatCol: mix(C.red700, C.smoke700, 0.4), second: LINEN, bulk: 0.86 },
  boy: { build: 'child', dress: 'kid', face: FACE_CHILD, hair: { colour: HAIR_BROWN, front: 106, side: 74, nape: 78, lift: 0.2, jag: [13, 10] }, hat: 'none', top: mix(C.olive600, C.smoke700, 0.5), bottom: mix(C.timber600, C.ink700, 0.4), hatCol: WOOL, second: mix(C.rust600, C.sand300, 0.3), bulk: 0.8 },
  girl: { build: 'child', dress: 'kidfrock', face: { ...FACE_CHILD, freckles: false, iris: mix(C.sky700, C.teal500, 0.3), brow: { ...FACE_CHILD.brow, colour: HAIR_FAIR } }, hair: { colour: HAIR_FAIR, front: 105, side: 86, nape: 82, lift: 0.2, jag: [11, 8], long: 0.28 }, hat: 'none', top: mix(C.blue600, C.smoke400, 0.5), bottom: shade(mix(C.blue600, C.smoke400, 0.5), 0.97), hatCol: WOOL, second: LINEN, bulk: 0.78 },
  soldier: { build: 'man', dress: 'great', face: FACE_SOLDIER, hair: HAIR_SHORT, hat: 'helmet', top: DRAB, bottom: shade(DRAB, 0.85), hatCol: mix(C.olive700, C.smoke700, 0.4), second: CANVAS, bulk: 1.0 },
  // weitere Umrisse fuer die Menge: Mantel mit Muetze, Mantel mit Melone, Frau ohne Kopftuch / further silhouettes for the crowd: coat with cap, coat with bowler, woman without a headscarf
  porter: { build: 'man', dress: 'coat', face: FACE_YOUNG, hair: HAIR_SHORT, hat: 'cap', top: mix(C.smoke700, C.timber600, 0.4), bottom: mix(C.ink700, C.smoke700, 0.3), hatCol: mix(C.ink700, C.timber600, 0.3), second: mix(C.rust600, C.smoke700, 0.4), bulk: 1.04 },
  citizen: { build: 'man', dress: 'coat', face: FACE_GENT, hair: { ...HAIR_SHORT, colour: HAIR_GREY }, hat: 'bowler', top: WOOL, bottom: shade(WOOL, 0.9), hatCol: shade(WOOL, 0.7), second: mix(C.sky800, C.smoke400, 0.4), bulk: 1.0, belly: 0.4 },
  matron: { build: 'woman', dress: 'frock', face: FACE_WOMAN, hair: { colour: HAIR_GREY, front: 102, side: 84, nape: 74, lift: 0.28, bun: true, updo: true, soft: true, part: 12 }, hat: 'none', top: mix(C.smoke700, C.flowerViolet, 0.2), bottom: mix(C.ink700, C.smoke700, 0.4), hatCol: WOOL, second: mix(C.smoke400, C.paper200, 0.4), bulk: 0.92 },
  // Requisiten als ganze Figuren fuer die Menge / props as whole figures for the crowd
  shepherd: { build: 'man', dress: 'coat', face: FACE_SHEPHERD, hair: { colour: HAIR_GREY, front: 70, side: 76, nape: 80, lift: 0.06, from: 0.6, jag: [11, 5], beard: true }, hat: 'scarf', top: mix(C.sand300, C.timber600, 0.4), bottom: mix(C.timber600, C.ink700, 0.4), hatCol: mix(mat.paper, C.sand300, 0.5), second: mix(C.rust600, C.sand300, 0.4), closeup: true },
  docker: { build: 'man', dress: 'shirt', face: { ...FACE_YOUNG, stubble: 1, age: 0.4 }, hair: HAIR_SHORT, hat: 'cap', top: mix(C.sky800, C.smoke400, 0.6), bottom: mix(C.olive700, C.ink700, 0.3), hatCol: mix(C.timber600, C.ink700, 0.4), second: mix(C.timber600, C.smoke700, 0.2), bulk: 1.1, props: ['crate'] },
};
export const CIVIL_PEOPLE = Object.keys(PEOPLE);

// ---------- Zeichnung / drawing ----------

const HEAD_C: [number, number, number] = [0, 0.665, 0.03], HEAD_R: [number, number, number] = [0.162, 0.186, 0.165], HEAD_Y0 = 0.48;

function paintFace(p: Pen, F: FaceSpec, mood: Mood, close = false): void {
  const M = faceMap(p.w, p.h), P = M.P, lw = lineScale(M.u(1) / HEAD_R[0]);
  const sh = F.shape, ey = sh.eyeY ?? 0.1, ex = sh.eyeX ?? 0.36, ny = sh.noseY ?? -0.25, my = sh.mouthY ?? -0.55;
  const wide = mood === 'wide' ? 1 : mood === 'widehalf' || mood === 'flare' ? 0.5 : 0, blink = mood === 'blink', up = mood === 'up' || mood === 'star' || mood === 'flare';
  // Hutrand, Wange der Schattenseite, Kinn / hat rim, the cheek of the shadow side, chin
  if (F.rim) p.shade(spline([P(-0.95, 0.34), P(-0.5, 0.41), P(0, 0.43), P(0.5, 0.41), P(0.95, 0.34)], 6).concat([P(0.95, 0.95), P(-0.95, 0.95)]), 0.7, 0.95);
  shadow(p, M, [[0.52, 0.0], [0.6, -0.3], [0.46, -0.66], [0.3, -0.9], [0.62, -0.84], [0.88, -0.4], [0.88, 0.1]], 0.82, 0.9, false);
  p.gradient(0, P(0, -0.84)[1], p.w, p.h - P(0, -0.84)[1], P(0, -0.84), P(0, -1), 1, 0.7);
  if (F.gaunt) shadow(p, M, [[0.3, -0.24], [0.52, -0.3], [0.5, -0.52], [0.34, -0.62], [0.27, -0.44]], 1 - 0.14 * F.gaunt, 0.85);
  if (F.blush) for (const s of [-1, 1]) { const c = P(s * 0.5, -0.24); p.dab(c[0], c[1], M.u(0.15), [1, 0.86, 0.82], 0.55 * F.blush); }
  if (F.stubble) {
    // Bartschatten als flache Flaeche um Kinn und Oberlippe / stubble as a flat shape around chin and upper lip
    p.shade(spline([P(-0.56, -0.3), P(-0.3, -0.42), P(0, -0.4), P(0.3, -0.42), P(0.56, -0.3), P(0.5, -0.7), P(0.26, -0.93), P(0, -0.97), P(-0.26, -0.93), P(-0.5, -0.7)], 6, true), [0.9 - 0.04 * F.stubble, 0.9 - 0.02 * F.stubble, 0.92], 0.8);
  }
  if (F.freckles) { const R = rng(31); for (let i = 0; i < 16; i++) { const c = P((R() - 0.5) * 0.9, -0.14 - R() * 0.16); p.dab(c[0], c[1], M.u(0.012 + R() * 0.008), [0.9, 0.76, 0.66], 0.8); } }
  const age = F.age ?? 0;
  for (const s of [-1, 1] as const) {
    drawEye(p, M, s, {
      x: ex, y: ey, w: F.eye.w, h: F.eye.h * (1 + 0.12 * wide), tilt: F.eye.tilt, upper: blink ? 0.9 : (F.eye.upper ?? 0.2) - 0.42 * wide - (up ? 0.1 : 0), lower: blink ? 0.75 : (F.eye.lower ?? 0.1) - 0.2 * wide,
      iris: F.iris, irisR: (F.eye.irisR ?? F.eye.h * 0.9) * (1 - 0.2 * wide), look: up ? [0, 0.62] : [0, 0.03], crease: F.eye.crease, lid: F.eye.lid, lashes: F.eye.lashes, wing: F.eye.wing, bag: F.eye.bag, shadow: F.eye.shadow,
    }, lw);
    if ((mood === 'star' || mood === 'flare') && F.glint) reflection(p, M, s, ex, ey, F, mood === 'flare', 1 + 0.12 * wide);
    if (wide >= 1 && F.glint) {
      // Glanzpunkt in der Farbe des einzigen Lichts, das bleibt / the highlight in the colour of the only light that stays
      const ew = F.eye.w, eh = F.eye.h * 1.12, tl = F.eye.tilt ?? 0, r = M.u((F.eye.irisR ?? F.eye.h * 0.9) * 0.8);
      const c0 = P(s * (ex - 0.022 * eh * Math.sin(tl)), ey + 0.022 * eh * Math.cos(tl) + 0 * ew);
      p.spot(c0[0] - r * 0.36, c0[1] - r * 0.4, r * 0.4, F.glint);
      p.spot(c0[0] + r * 0.34, c0[1] + r * 0.36, r * 0.2, F.glint, 0.9);
    }
    const by = ey + F.eye.h + 0.085 + (F.brow.lift ?? 0) + 0.06 * wide + (up ? 0.03 : 0) - (blink ? 0.012 : 0), sl = F.brow.slope ?? 0;
    drawBrow(p, M, s, { x0: ex - F.eye.w - 0.07, y0: by - sl + 0.03 * wide, x1: ex + F.eye.w + 0.1, y1: by + 0.045 + sl, arch: F.brow.arch, thick: F.brow.thick, colour: F.brow.colour, strands: F.brow.strands ?? 3, wild: F.brow.wild ?? 0.2, seed: 5 + s }, lw);
  }
  drawNose(p, M, { y: ny, w: F.nose.w, top: ey + 0.05, shade: F.nose.shade ?? 0.84 }, lw);
  drawMouth(p, M, { y: my, w: F.mouth.w, smile: F.mouth.smile ?? 0, lipU: F.mouth.lipU, lipL: F.mouth.lipL, colour: F.mouth.colour, tint: [1, 0.82, 0.78], open: 0.5 * wide, line: F.mouth.line ?? 2.2 }, lw);
  if (age > 0.28) {
    // Nasolabialfalte, Kraehenfuesse, Stirn / nasolabial fold, crow's feet, forehead
    // mit Schnurrbart endet die Falte an dessen Fluegel (sonst haengt sie wie ein Faden darunter heraus)
    // with a moustache the fold ends at its wing (otherwise it hangs out below like a thread)
    if (F.moustache) wrinkle(p, M, [[0.16, ny + 0.02], [0.24, ny - 0.07], [0.27, ny - 0.13]], lw(1.2 + 0.8 * age));
    else wrinkle(p, M, [[0.16, ny + 0.02], [0.27, ny - 0.14], [0.3, my + 0.02]], lw(1.2 + 0.8 * age));
    if (age > 0.4) {
      wrinkle(p, M, [[ex + F.eye.w + 0.03, ey + 0.02], [ex + F.eye.w + 0.1, ey + 0.05]], lw(1.1));
      wrinkle(p, M, [[ex + F.eye.w + 0.03, ey - 0.03], [ex + F.eye.w + 0.1, ey - 0.07]], lw(1.1));
      if (!close) for (const [y, w] of [[0.5, 0.3], [0.6, 0.24]] as [number, number][]) p.line(spline([P(-w, y), P(-w * 0.4, y + 0.015), P(w * 0.4, y - 0.01), P(w, y + 0.005)], 6), lw(1.1 + 0.4 * age), { taper: 0.45, wobble: 0.5 });
    }
    if (age > 0.8) { wrinkle(p, M, [[0.2, my - 0.1], [0.24, my - 0.24]], lw(1.2)); wrinkle(p, M, [[0.04, ey + 0.2], [0.05, ey + 0.32]], lw(1.2)); }
  }
  if (wide > 0.4 && !close) for (const [y, w] of [[0.52, 0.3], [0.61, 0.24]] as [number, number][]) p.line(spline([P(-w, y), P(0, y + 0.03), P(w, y)], 6), lw(1.3), { taper: 0.45, wobble: 0.4 });
  if (F.detail) closeDetail(p, M, F, ex, ey, ny, my, lw);
  if (F.moustache && !(close && age > 0.4)) {
    // Schnurrbart: zwei Fluegel unter der Nase / moustache: two wings below the nose
    const m = F.moustache, y0 = ny - 0.13, dr = m.droop ?? 0;
    for (const s of [-1, 1]) {
      const wing = spline([P(0, y0 + 0.02), P(s * m.w * 0.5, y0 + 0.03), P(s * m.w, y0 - 0.02 - dr), P(s * m.w * 1.08, y0 - 0.07 - dr), P(s * m.w * 0.6, y0 - 0.085), P(0, y0 - 0.075)], 6, true);
      p.fill(wing, m.colour);
      p.fill(spline([P(0, y0 - 0.04), P(s * m.w * 0.6, y0 - 0.05), P(s * m.w * 1.05, y0 - 0.06 - dr), P(s * m.w * 0.6, y0 - 0.085), P(0, y0 - 0.075)], 6, true), shade(m.colour, 0.78));
      p.line(wing, lw(1.5), { closed: true, wobble: 0.3 });
      for (let i = 0; i < 4; i++) p.line([P(s * m.w * (0.15 + i * 0.2), y0 + 0.005), P(s * m.w * (0.26 + i * 0.2), y0 - 0.055 - dr * (i / 3))], lw(1), { taper: 0.4 });
    }
  }
  if (close && age > 0.4) paintCloseAge(p, M, F, lw, ex, ey, ny, my, wide);
}

/**
 * Nur Nahaufnahmen (Stufe C2, A04a): das Gesicht eines aelteren Mannes ausgezeichnet statt als glattes Ei:
 * Wangenknochen als flaches Tonband mit Tuschekante, Traenensaecke mit zwei Linien, Stirnfalten, Zornesfalten,
 * Schlaefenschatten, Schatten der Nasenflanke, Hangebacken und Kinnfalte, Altersflecken, ein buschigerer Schnurrbart
 * mit Straehnen. / Close-ups only (stage C2, A04a): an older man's face drawn out instead of a smooth egg: cheekbones as
 * a flat tone band with an ink edge, eye bags with two lines, forehead lines, frown lines, temple shade, the nose's
 * side shade, jowls and a chin crease, age spots, a bushier moustache with strands.
 */
function paintCloseAge(p: Pen, M: FaceMap, F: FaceSpec, lw: (n: number) => number, ex: number, ey: number, ny: number, my: number, wide: number): void {
  const P = M.P;
  // Wangenknochen: Tonband darunter, Tuschekante oben / cheekbones: a tone band below, an ink edge above
  shadow(p, M, [[0.5, -0.12], [0.7, -0.08], [0.8, -0.22], [0.68, -0.4], [0.5, -0.46], [0.4, -0.38], [0.46, -0.24]], 0.8, 0.9);
  // Wangenhoehle bis zum Kiefer, Kinnschatten / cheek hollow down to the jaw, chin shade
  shadow(p, M, [[0.56, -0.44], [0.78, -0.42], [0.86, -0.6], [0.74, -0.82], [0.56, -0.86], [0.46, -0.66]], 0.86, 0.85);
  wrinkle(p, M, [[0.7, -0.44], [0.64, -0.6], [0.6, -0.78]], lw(1.2), true, { taper: 0.55, wobble: 0.4 });
  shadow(p, M, [[-0.24, -0.84], [0, -0.8], [0.24, -0.84], [0.2, -0.95], [0, -0.98], [-0.2, -0.95]], 0.88, 0.8, false);
  wrinkle(p, M, [[0.74, -0.06], [0.6, -0.12], [0.46, -0.2]], lw(1.7), true, { taper: 0.5, wobble: 0.3 });
  // Schlaefen und Stirnwoelbung / temples and the brow's swell
  shadow(p, M, [[0.76, 0.62], [0.94, 0.42], [0.96, 0.06], [0.8, 0.12], [0.72, 0.36]], 0.86, 0.9);
  shadow(p, M, [[-0.5, 0.36], [0, 0.4], [0.5, 0.36], [0.46, 0.32], [0, 0.35], [-0.46, 0.32]], 0.9, 0.85, false);
  // Traenensaecke: Beutel als Ton, zwei Linien / eye bags: the pouch as a tone, two lines
  const bw = F.eye.w;
  shadow(p, M, [[ex - bw * 0.8, ey - F.eye.h * 1.1], [ex, ey - F.eye.h * 1.5 - 0.03], [ex + bw * 0.9, ey - F.eye.h * 1.0], [ex + bw * 0.7, ey - F.eye.h * 1.9 - 0.04], [ex, ey - F.eye.h * 2.2 - 0.05], [ex - bw * 0.6, ey - F.eye.h * 1.8]], 0.86, 0.85);
  wrinkle(p, M, [[ex - bw * 0.7, ey - F.eye.h * 1.25], [ex, ey - F.eye.h * 1.6 - 0.02], [ex + bw * 0.85, ey - F.eye.h * 1.15]], lw(1.4), true, { taper: 0.5 });
  wrinkle(p, M, [[ex - bw * 0.45, ey - F.eye.h * 2.0 - 0.03], [ex + bw * 0.1, ey - F.eye.h * 2.3 - 0.05], [ex + bw * 0.75, ey - F.eye.h * 1.9 - 0.03]], lw(1.1), true, { taper: 0.55, wobble: 0.45 });
  // Kraehenfuesse: drei Striche / crow's feet: three strokes
  for (const [dy, dx] of [[0.04, 0.1], [-0.01, 0.12], [-0.06, 0.1]] as [number, number][]) wrinkle(p, M, [[ex + bw + 0.02, ey + dy * 0.4], [ex + bw + dx, ey + dy]], lw(1.1), true, { taper: 0.5 });
  // Stirn: vier gewellte Falten, Zornesfalten / forehead: four wavy lines, frown lines
  for (const [y, w] of [[0.44, 0.42], [0.53, 0.46], [0.62, 0.42], [0.71, 0.32]] as [number, number][]) {
    const yy = y + 0.03 * wide, arch = 0.02 * wide;
    p.line(spline([P(-w, yy - 0.01), P(-w * 0.5, yy + 0.018 + arch), P(0, yy - 0.004 + arch * 1.5), P(w * 0.5, yy + 0.016 + arch), P(w, yy - 0.012)], 6), lw(1.25 + 0.2 * wide), { taper: 0.5, wobble: 0.55 });
  }
  for (const s of [-1, 1]) p.line([P(s * 0.06, 0.2 + 0.03 * wide), P(s * 0.075, 0.33)], lw(1.3), { taper: 0.5 });
  // Nasenflanke im Schatten, Nasenwurzel / the nose's flank in shade, its root
  shadow(p, M, [[0.06, ey - 0.02], [0.14, ey - 0.1], [0.19, ny + 0.06], [0.12, ny + 0.04], [0.07, ey - 0.14]], 0.84, 0.9, false);
  // Hangebacken, Mundwinkel, Kinnfalte / jowls, mouth corners, chin crease
  wrinkle(p, M, [[0.3, my + 0.01], [0.36, my - 0.12], [0.34, my - 0.3]], lw(1.4), true, { taper: 0.45 });
  shadow(p, M, [[0.36, my - 0.08], [0.56, my - 0.04], [0.62, my - 0.28], [0.42, my - 0.36]], 0.86, 0.85);
  p.line(spline([P(-0.13, my - 0.17), P(0, my - 0.205), P(0.13, my - 0.17)], 6), lw(1.3), { taper: 0.45, wobble: 0.3 });
  // Altersflecken / age spots
  const R = rng(73);
  for (let i = 0; i < 7; i++) { const c = P((R() - 0.5) * 1.2, 0.4 + R() * 0.35); p.dab(c[0], c[1], M.u(0.018 + R() * 0.02), [0.88, 0.8, 0.74], 0.7); }
  // buschigerer Schnurrbart: dichte Straehnen ueber dem Grundfluegel / bushier moustache: dense strands over the base wing
  if (F.moustache) {
    const m = F.moustache, y0 = ny - 0.13, dr = m.droop ?? 0;
    for (const s of [-1, 1]) {
      const wing = spline([P(s * 0.02, y0 + 0.04), P(s * m.w * 0.6, y0 + 0.045), P(s * m.w * 1.16, y0 - 0.03 - dr), P(s * m.w * 1.22, y0 - 0.1 - dr * 1.3), P(s * m.w * 0.7, y0 - 0.1), P(s * 0.02, y0 - 0.085)], 6, true);
      p.fill(wing, m.colour);
      p.fill(spline([P(s * 0.02, y0 - 0.05), P(s * m.w * 0.7, y0 - 0.065), P(s * m.w * 1.16, y0 - 0.08 - dr * 1.2), P(s * m.w * 0.7, y0 - 0.1), P(s * 0.02, y0 - 0.085)], 6, true), shade(m.colour, 0.74));
      p.line(wing, lw(1.7), { closed: true, wobble: 0.35 });
      for (let i = 0; i < 8; i++) {
        const t = i / 7;
        p.line([P(s * m.w * (0.08 + t * 0.95), y0 + 0.03 - t * 0.02), P(s * m.w * (0.18 + t * 1.0), y0 - 0.07 - dr * t * 1.2)], lw(i % 2 ? 0.9 : 1.2), { taper: 0.45 });
      }
    }
  }
}

/**
 * Gezeichnete Einzelheiten fuer die Nahaufnahme (Stufe D2): Stirnfalten in drei gebrochenen Linien, Kraehenfuesse als
 * Faecher, Linien unter den Traenensaecken, Wangenfurchen, Altersflecken und Bartstoppeln als kurze Striche (keine
 * Punkte, kein Raster). / drawn details for the close-up: forehead lines in three broken strokes, crow's feet as fans,
 * lines under the eye bags, cheek furrows, age spots and stubble as short strokes (no dots, no halftone).
 */
function closeDetail(p: Pen, M: ReturnType<typeof faceMap>, F: FaceSpec, ex: number, ey: number, ny: number, my: number, lw: (n: number) => number): void {
  const P = M.P, R = rng(71), k = F.detail ?? 1;
  // Stirn: drei lange, gebrochene Falten / forehead: three long broken lines
  for (const [y, w] of [[0.44, 0.42], [0.53, 0.38], [0.62, 0.3]] as [number, number][]) {
    for (const [a, b] of [[-w, -w * 0.12], [w * 0.05, w]] as [number, number][]) {
      p.line(spline([P(a, y + 0.01 * Math.sin(a * 9)), P((a + b) / 2, y + 0.018), P(b, y - 0.006)], 6), lw(1.0 + 0.3 * k), { taper: 0.5, wobble: 0.6 });
    }
  }
  // Kraehenfuesse: vier Linien je Auge als Faecher / crow's feet: four lines per eye as a fan
  for (const [dy, len] of [[0.05, 0.1], [0.015, 0.12], [-0.025, 0.11], [-0.065, 0.09]] as [number, number][]) {
    wrinkle(p, M, [[ex + F.eye.w + 0.02, ey + dy * 0.4], [ex + F.eye.w + 0.02 + len, ey + dy * 1.4]], lw(0.95), true, { taper: 0.6, wobble: 0.4 });
  }
  // unter den Traenensaecken, Wangenfurche / below the eye bags, cheek furrow
  wrinkle(p, M, [[ex - F.eye.w * 0.7, ey - F.eye.h - 0.05], [ex, ey - F.eye.h - 0.075], [ex + F.eye.w * 0.8, ey - F.eye.h - 0.05]], lw(0.95), true, { taper: 0.5, wobble: 0.5 });
  wrinkle(p, M, [[ex - F.eye.w * 0.3, ey - F.eye.h - 0.11], [ex + F.eye.w * 0.4, ey - F.eye.h - 0.13]], lw(0.8), true, { taper: 0.6, wobble: 0.5 });
  wrinkle(p, M, [[0.42, ny + 0.02], [0.46, ny - 0.1], [0.44, ny - 0.22]], lw(1.0), true, { taper: 0.5, wobble: 0.5 });
  // (keine Haarstraehnen: vor der Stirn lasen sie sich als Stoecke / no hair strands: across the brow they read as sticks)
  // Altersflecken: wenige flache Tupfen auf Stirn und Schlaefe / age spots: a few flat dabs on the forehead and temple
  for (let i = 0; i < 7; i++) { const c = P((R() - 0.5) * 1.3, 0.3 + R() * 0.32); p.dab(c[0], c[1], M.u(0.012 + R() * 0.012), [0.86, 0.8, 0.74], 0.7); }
  // Bartstoppeln: kurze schraege Striche auf Wangen, Oberlippe und Kinn / stubble: short slanted strokes on cheeks, upper lip and chin
  for (let i = 0; i < 260 * k; i++) {
    const x = (R() - 0.5) * 1.1, y = -0.32 - R() * 0.62;
    // nur im Bartfeld (unterhalb der Wangenlinie, nicht auf den Lippen) / only in the beard field
    if (Math.abs(x) > 0.56 - 0.25 * Math.max(0, -(y + 0.75)) || (Math.abs(x) < 0.2 && Math.abs(y - my) < 0.05) || y > -0.3 - 0.25 * (1 - Math.abs(x) / 0.56)) continue;
    const a = P(x, y), b = P(x + 0.008 * Math.sign(x || 1), y - 0.022);
    p.line([a, b], lw(0.7), { taper: 0.5 });
  }
}

/**
 * Spiegelbild eines fallenden Lichts in der Iris (Stufe D1): ein schraeger Schweif mit hellem Kopf, gross mit Hof und
 * zweitem Glanz. Ort wie in leaderPaint.drawEye (Blick nach oben).
 * Reflection of a falling light in the iris (stage D1): a slanted trail with a bright head, large with a halo and a
 * second gleam. Placed as in leaderPaint.drawEye (looking up).
 */
function reflection(p: Pen, M: ReturnType<typeof faceMap>, s: 1 | -1, ex: number, ey: number, F: FaceSpec, big: boolean, hk: number): void {
  const w = F.eye.w, h = F.eye.h * hk, tl = F.eye.tilt ?? 0, ct = Math.cos(tl), sn = Math.sin(tl);
  const Lp = (a: number, b: number) => M.P(s * (ex + a * w * ct - b * h * sn), ey + a * w * sn + b * h * ct);
  const r = M.u((F.eye.irisR ?? F.eye.h * 0.9) * (big ? 0.9 : 1)), [ix, iy] = Lp(0, 0.33);
  const g = F.glint!, k = big ? 1.0 : 0.6, hot = mix(g, mat.white, 0.55);
  // Schweif von oben links nach unten rechts (das Licht faellt), heller Kopf mit Strahlenkreuz
  // trail from the upper left to the lower right (the light falls), a bright head with a cross of rays
  const a: [number, number] = [ix - r * 1.9 * k, iy - r * 1.1 * k], b: [number, number] = [ix + r * 0.12, iy + r * 0.08];
  if (big) p.spot(b[0], b[1], r * 0.8, g, 0.6);
  p.mark([a, b], r * (big ? 0.34 : 0.22), g, 1, { taper: 0.85 });
  p.mark([[a[0] + r * 0.1, a[1] + r * 0.08], b], r * (big ? 0.12 : 0.07), hot, 1, { taper: 0.8 });
  p.spot(b[0], b[1], r * (big ? 0.42 : 0.24), hot);
  const ray = r * (big ? 1.1 : 0.55), rw = r * (big ? 0.09 : 0.06);
  p.mark([[b[0] - ray, b[1]], [b[0] + ray, b[1]]], rw, hot, 1, { taper: 0.9 });
  p.mark([[b[0], b[1] - ray], [b[0], b[1] + ray]], rw, hot, 1, { taper: 0.9 });
  if (big) p.spot(ix - r * 0.42, iy + r * 0.42, r * 0.12, mat.white, 0.9);
}

/** Haar: s rundum, t vom Scheitel zum Rand: Straehnen / hair: s around, t from the crown to the edge: strands */
function paintHair(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.0), R = rng(13);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.1, 0.86);
  for (let i = 0; i < 16; i++) {
    const x = W * ((i + 0.5) / 16) + (R() - 0.5) * 5;
    p.line(spline([[x, H * (0.1 + R() * 0.25)], [x + (R() - 0.5) * 6, H * 0.6], [x + (R() - 0.5) * 9, H * 0.97]], 4), lw(1.1), { taper: 0.45, wobble: 0.5 });
  }
  for (let i = 0; i < 5; i++) { const x = W * (0.08 + 0.2 * i); p.fill(spline([[x, H * 0.36], [x + W * 0.08, H * 0.34], [x + W * 0.09, H * 0.44], [x + W * 0.01, H * 0.46]], 4, true), mat.white, 0.16); }
  p.shade([[0, H * 0.86], [W, H * 0.86], [W, H], [0, H]], 0.82, 0.9);
}

/** Masse einer Rumpfzelle: t von oben (TOP) bis zum Saum / measures of a trunk cell: t from the top (TOP) to the hem */
const TOP = 0.365;
const tyOf = (H: number, hem: number) => (y: number) => ((TOP - y) / (TOP - hem)) * H;

/** Gemeinsame Falten und Schatten eines Oberteils / shared folds and shades of a top */
function topBase(p: Pen, hem: number, waist: number, seed: number, front = 26): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.3), ty = tyOf(H, hem), R = rng(seed);
  for (const x of [0.25, 0.75]) p.line(spline([[W * x, ty(0.2)], [W * x + 2, H * 0.6], [W * x, H - 4]], 4), lw(1.3), { taper: 0.2, wobble: 0.4 });
  for (let i = 0; i < 10; i++) {
    const x = W * (0.05 + 0.9 * (i / 9)) + (R() - 0.5) * 8;
    if (Math.abs(x - W * 0.5) < front) continue;
    fold(p, spline([[x, ty(waist + 0.14)], [x + (R() - 0.5) * 5, ty(waist + 0.07)], [x, ty(waist + 0.02)]], 4), lw(1.1), 4, 0.8, i % 2 ? 1 : -1);
    if (hem < waist - 0.2) fold(p, spline([[x, ty(waist - 0.06)], [x + (R() - 0.5) * 8, ty((waist + hem) / 2)], [x + (R() - 0.5) * 10, H - 5]], 4), lw(1.2), 6, 0.78, i % 2 ? 1 : -1);
  }
  // Achselschatten, Saum / armpit shade, hem
  for (const x of [0.25, 0.75]) p.shade(spline([[W * (x - 0.05), ty(0.16)], [W * x, ty(0.02)], [W * (x + 0.05), ty(0.16)]], 4), 0.8, 0.9);
  p.shade([[0, H - 6], [W, H - 6], [W, H], [0, H]], 0.72, 0.9);
}
/** Revers mit Hemdbrust: V von den Kragenecken bis zum Knopf bei yV / lapels with a shirt front: a V from the collar points to the button at yV */
function lapels(p: Pen, hem: number, yV: number, o: { shirt: ColorLike; tie?: ColorLike; bow?: ColorLike; satin?: boolean; vest?: ColorLike; buttons: number; gold?: boolean }): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.3), ty = tyOf(H, hem), cx = W * 0.5, a = W * 0.072;
  const vee: Pt[] = [[cx - a, ty(0.345)], [cx + a, ty(0.345)], [cx + a * 0.55, ty((0.345 + yV) / 2)], [cx + 2, ty(yV)], [cx - a * 0.55, ty((0.345 + yV) / 2)]];
  p.fill(vee, o.shirt);
  if (o.vest) p.fill([[cx - a * 0.62, ty(yV + 0.2)], [cx + a * 0.62, ty(yV + 0.2)], [cx + 2, ty(yV)]], o.vest);
  p.shade([[cx + a * 0.2, ty(0.345)], [cx + a, ty(0.345)], [cx + a * 0.55, ty((0.345 + yV) / 2)], [cx + 2, ty(yV)]], 0.86, 0.8);
  if (o.tie) {
    p.fill([[cx - 5, ty(0.33)], [cx + 5, ty(0.33)], [cx + 7, ty(yV + 0.12)], [cx, ty(yV + 0.05)], [cx - 7, ty(yV + 0.12)]], o.tie);
    p.line([[cx - 5, ty(0.33)], [cx - 7, ty(yV + 0.12)], [cx, ty(yV + 0.05)], [cx + 7, ty(yV + 0.12)], [cx + 5, ty(0.33)]], lw(1.1));
    p.fill([[cx - 6, ty(0.335)], [cx + 6, ty(0.335)], [cx + 5, ty(0.3)], [cx - 5, ty(0.3)]], shade(o.tie, 0.75));
  }
  if (o.bow) {
    for (const s of [-1, 1]) { const w: Pt[] = [[cx, ty(0.318)], [cx + s * 15, ty(0.34)], [cx + s * 16, ty(0.29)]]; p.fill(w, o.bow); p.line(w, lw(1.1), { closed: true }); }
    p.spot(cx, ty(0.318), 3.4, shade(o.bow, 0.8));
  }
  if (!o.tie) for (let i = 0; i < 3; i++) p.spot(cx, ty(0.25 - i * 0.07), 1.7, o.gold ? mat.gold : mat.dark);
  for (const s of [-1, 1]) {
    // Revers: Aussenkante mit Kerbe, Bruchkante am Hemd / lapel: outer edge with the notch, roll line at the shirt
    const lap: Pt[] = [[cx + s * a, ty(0.345)], [cx + s * a * 2.1, ty(0.26)], [cx + s * a * 1.75, ty(0.235)], [cx + s * a * 1.95, ty(0.2)], [cx + s * 3, ty(yV - 0.01)], [cx + s * a * 0.55, ty((0.345 + yV) / 2)]];
    if (o.satin) p.fill(lap, mat.white, 0.13);
    p.shade([[cx + s * a * 2.1, ty(0.26)], [cx + s * a * 2.35, ty(0.25)], [cx + s * 6, ty(yV - 0.03)], [cx + s * 3, ty(yV - 0.01)], [cx + s * a * 1.95, ty(0.2)], [cx + s * a * 1.75, ty(0.235)]], 0.78, 0.85);
    p.line(lap, lw(1.4), { wobble: 0.25 });
    // Hemdkragen / shirt collar
    const col: Pt[] = [[cx + s * 2, ty(0.345)], [cx + s * a * 0.95, ty(0.35)], [cx + s * a * 0.8, ty(0.29)]];
    p.fill(col, o.shirt);
    p.line(col, lw(1.1), { closed: true });
  }
  p.line([[cx + 3, ty(yV)], [cx + 3, H - 5]], lw(1.4), { taper: 0.05, wobble: 0.3 });
  p.shade([[cx + 3, ty(yV)], [cx + 9, ty(yV)], [cx + 8, H], [cx + 3, H]], 0.82, 0.9);
  for (let i = 0; i < o.buttons; i++) { const y = ty(yV - 0.035 - i * 0.085); p.spot(cx - 3, y, 3.6, o.gold ? mat.gold : mat.dark); p.dot(cx - 3, y, 1.1); }
}
function pockets(p: Pen, hem: number, y: number, hanky = false): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.3), ty = tyOf(H, hem);
  for (const s of [-1, 1]) {
    const cx = W * (0.5 + s * 0.105), w = W * 0.04;
    p.shade([[cx - w, ty(y) + 2], [cx + w, ty(y) + 2], [cx + w, ty(y) + 7], [cx - w, ty(y) + 7]], 0.74, 0.9);
    p.line([[cx - w, ty(y)], [cx + w, ty(y)]], lw(1.4), { taper: 0.1, wobble: 0.2 });
    p.line([[cx - w, ty(y)], [cx - w, ty(y) + 7], [cx + w, ty(y) + 7], [cx + w, ty(y)]], lw(1), { wobble: 0.2 });
  }
  if (hanky) {
    const cx = W * 0.585;
    p.line([[cx - 9, ty(0.12)], [cx + 9, ty(0.125)]], lw(1.2));
    p.fill([[cx - 7, ty(0.12)], [cx - 4, ty(0.165)], [cx, ty(0.13)], [cx + 4, ty(0.17)], [cx + 7, ty(0.125)]], mat.paper);
  }
}
const HEMS: Record<Dress, number> = { shirt: -0.27, suit: -0.64, evening: -0.64, coat: -1.16, gown: -0.3, frock: -0.3, kid: -0.52, kidfrock: -0.34, great: -1.16 };
function paintSuit(p: Pen): void { topBase(p, HEMS.suit, -0.2, 7); lapels(p, HEMS.suit, -0.08, { shirt: mat.paper, tie: WINE, buttons: 2 }); pockets(p, HEMS.suit, -0.34); }
function paintEvening(p: Pen): void { topBase(p, HEMS.evening, -0.2, 9); lapels(p, HEMS.evening, -0.16, { shirt: mat.paper, bow: BLACK, satin: true, buttons: 1 }); pockets(p, HEMS.evening, -0.36, true); }
/** Arbeitshemd: offener Kragen, Knopfleiste, Hosentraeger / work shirt: open collar, placket, braces */
function paintShirt(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.3), ty = tyOf(H, HEMS.shirt), cx = W * 0.5;
  topBase(p, HEMS.shirt, -0.2, 11, 14);
  p.fill([[cx - 12, ty(0.35)], [cx + 12, ty(0.35)], [cx, ty(0.2)]], SKIN);
  p.shade([[cx, ty(0.35)], [cx + 12, ty(0.35)], [cx, ty(0.2)]], 0.84, 0.9);
  for (const s of [-1, 1]) p.line([[cx + s * 22, ty(0.33)], [cx + s * 13, ty(0.345)], [cx, ty(0.2)], [cx + s * 20, ty(0.25)], [cx + s * 22, ty(0.33)]], lw(1.3), { wobble: 0.25 });
  p.line([[cx, ty(0.2)], [cx + 1, H]], lw(1.2), { taper: 0.05, wobble: 0.3 });
  for (let i = 0; i < 4; i++) p.spot(cx - 4, ty(0.13 - i * 0.1), 2.6, mat.dark);
  // Hosentraeger: vorn zwei, hinten gekreuzt / braces: two in front, crossed at the back
  for (const s of [-1, 1]) {
    p.band([[cx + s * W * 0.075, ty(0.36)], [cx + s * W * 0.085, ty(0.0)], [cx + s * W * 0.08, H + 2]], W * 0.016, LEATHER, lw(1.1));
    p.band([[W * (s < 0 ? 0.1 : 0.9), ty(0.36)], [W * (s < 0 ? 0.03 : 0.97), ty(0.05)], [W * (s < 0 ? -0.02 : 1.02), H + 2]], W * 0.016, LEATHER, lw(1.1));
  }
  for (const s of [-1, 1]) { const x = cx + s * W * 0.1; p.line([[x - 9, ty(0.12)], [x + 9, ty(0.12)], [x + 9, ty(0.02)], [x - 9, ty(0.02)]], lw(1), { closed: true, wobble: 0.2 }); }
}
/** Mantel bis ans Knie: zweireihig, breiter Kragen, Taschen / coat to the knee: double-breasted, wide collar, pockets */
function paintCoat(p: Pen, hem: number): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.3), ty = tyOf(H, hem), cx = W * 0.5;
  topBase(p, hem, -0.22, 13, 30);
  // Kragen: zwei breite Ecken / collar: two wide points
  for (const s of [-1, 1]) {
    const c: Pt[] = [[cx + s * 4, ty(0.35)], [cx + s * W * 0.1, ty(0.35)], [cx + s * W * 0.12, ty(0.23)], [cx + s * W * 0.03, ty(0.17)]];
    p.shade(c.map((q): Pt => [q[0] + 2, q[1] + 4]), 0.74, 0.9);
    p.line(c, lw(1.5), { closed: true, wobble: 0.3 });
  }
  p.line(spline([[cx + W * 0.04, ty(0.17)], [cx + W * 0.045, ty(-0.3)], [cx + W * 0.04, H - 4]], 4), lw(1.5), { taper: 0.05, wobble: 0.3 });
  p.shade([[cx + W * 0.04, ty(0.17)], [cx + W * 0.058, ty(0.17)], [cx + W * 0.055, H], [cx + W * 0.04, H]], 0.8, 0.9);
  for (let i = 0; i < 3; i++) for (const s of [-1, 1]) { const y = ty(0.08 - i * 0.14); p.spot(cx + s * W * 0.028, y, 3.4, mat.dark); p.dot(cx + s * W * 0.028, y, 1.1); }
  pockets(p, hem, -0.42);
  // Gehfalten im Schoss / walking folds in the skirt
  const R = rng(5);
  for (let i = 0; i < 7; i++) { const x = W * (0.08 + 0.84 * (i / 6)); fold(p, spline([[x, ty(-0.6)], [x + (R() - 0.5) * 8, ty(-0.85)], [x + (R() - 0.5) * 12, H - 4]], 4), lw(1.2), 6, 0.78, i % 2 ? 1 : -1); }
}
/** Mieder: runder Ausschnitt (Haut), Naehte, Schleife / bodice: a round neckline (skin), seams, a bow */
function paintBodice(p: Pen, o: { skin?: ColorLike; lace?: boolean; apron?: ColorLike }): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.0), ty = tyOf(H, HEMS.gown), cx = W * 0.5;
  topBase(p, HEMS.gown, -0.2, 17, 12);
  if (o.skin) {
    // Ausschnitt rundum: vorn tief, an den Schultern schmal, hinten flach / neckline all around: deep in front, narrow on the shoulders, shallow at the back
    const neck = spline([[0, ty(0.3)], [W * 0.2, ty(0.31)], [W * 0.36, ty(0.26)], [cx, ty(0.16)], [W * 0.64, ty(0.26)], [W * 0.8, ty(0.31)], [W, ty(0.3)]], 6);
    p.fill([...neck, [W, 0], [0, 0]], o.skin);
    p.shade(spline([[W * 0.42, ty(0.22)], [cx, ty(0.165)], [W * 0.58, ty(0.22)], [cx, ty(0.2)]], 4, true), 0.86, 0.8);
    for (const s of [-1, 1]) p.line(spline([[cx + s * W * 0.03, ty(0.3)], [cx + s * W * 0.09, ty(0.29)]], 3), lw(1), { taper: 0.4 });
    p.line(neck, lw(1.5), { wobble: 0.3 });
    if (o.lace) p.band(neck.map((q): Pt => [q[0], q[1] + 3]), 4, mat.paper, lw(0.9));
  } else {
    p.line(spline([[W * 0.36, ty(0.35)], [cx, ty(0.3)], [W * 0.64, ty(0.35)]], 4), lw(1.3));
    for (let i = 0; i < 4; i++) p.spot(cx, ty(0.22 - i * 0.09), 2.4, mat.dark);
  }
  for (const s of [-1, 1]) p.line(spline([[cx + s * W * 0.075, ty(0.12)], [cx + s * W * 0.055, ty(-0.1)], [cx + s * W * 0.06, H]], 4), lw(1.1), { taper: 0.3, wobble: 0.3 });
  p.shade(spline([[W * 0.38, ty(0.02)], [cx, ty(-0.03)], [W * 0.62, ty(0.02)], [cx, ty(-0.06)]], 4, true), 0.84, 0.75);
  if (o.apron) { p.fill([[cx - W * 0.09, ty(0.1)], [cx + W * 0.09, ty(0.1)], [cx + W * 0.11, H], [cx - W * 0.11, H]], o.apron); p.line([[cx - W * 0.09, ty(0.1)], [cx + W * 0.09, ty(0.1)], [cx + W * 0.11, H], [cx - W * 0.11, H]], lw(1.2), { closed: true, wobble: 0.3 }); }
}
/** Rock: s rundum (0.5 = vorn), t von der Taille zum Saum; Faltentaeler wie die Geometrie (n Falten) / skirt: s around, t waist to hem; fold valleys as the geometry */
function paintSkirt(p: Pen, n: number): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.6);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.0, 0.86);
  for (const x of [0.385, 0.615]) p.line([[W * x, 0], [W * (x + (x - 0.5) * 0.12), H * 0.72]], lw(0.9), { taper: 0.2, wobble: 0.4 });
  for (let j = 0; j < n; j++) {
    const x = W * ((j + 0.75) / n);
    const valley = spline([[x, H * 0.08], [x - 3, H * 0.5], [x + 4, H - 6]], 5);
    const lit = spline([[x + W * 0.012, H * 0.14], [x + W * 0.022, H * 0.55], [x + W * 0.036, H - 6]], 5);
    p.shade([...valley, ...lit.reverse()], 0.76, 0.92);
    p.line(valley, lw(1.4), { taper: 0.45, wobble: 0.6, press: 0.4 });
  }
  p.shade([[0, H - 7], [W, H - 7], [W, H], [0, H]], 0.7, 0.9);
  p.line([[0, H - 8], [W, H - 8]], lw(1), { taper: 0 });
}
/** Kinderjacke: runder Kragen, drei grosse Knoepfe, ein Flicken / child's jacket: a round collar, three big buttons, a patch */
function paintKid(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.9), ty = tyOf(H, HEMS.kid), cx = W * 0.5;
  topBase(p, HEMS.kid, -0.2, 21, 16);
  for (const s of [-1, 1]) { const c = spline([[cx + s * 3, ty(0.35)], [cx + s * W * 0.09, ty(0.34)], [cx + s * W * 0.1, ty(0.25)], [cx + s * W * 0.03, ty(0.24)]], 4, true); p.shade(c.map((q): Pt => [q[0] + 1, q[1] + 3]), 0.76, 0.9); p.line(c, lw(1.4), { closed: true, wobble: 0.2 }); }
  p.line([[cx + 5, ty(0.24)], [cx + 5, H - 4]], lw(1.3), { taper: 0.05, wobble: 0.3 });
  for (let i = 0; i < 3; i++) { const y = ty(0.14 - i * 0.16); p.spot(cx - 2, y, 4.6, mat.wood); p.line(spline([[cx - 6.6, y], [cx - 2, y - 4.6], [cx + 2.6, y], [cx - 2, y + 4.6]], 3, true), lw(1), { closed: true }); p.dot(cx - 3, y, 0.9); p.dot(cx - 1, y, 0.9); }
  const q: Pt[] = [[W * 0.62, ty(-0.2)], [W * 0.7, ty(-0.19)], [W * 0.705, ty(-0.33)], [W * 0.625, ty(-0.34)]];
  p.shade(q, 0.84, 0.9);
  p.stitch([...q, q[0]], 3, 2.4, 1, 0.5);
}
function paintCap(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.8);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 0.9, 1.08);
  for (let i = 0; i < 8; i++) { const x = W * (i / 8); p.line(spline([[x, H * 0.3], [x + 2, H * 0.7], [x, H]], 3), lw(1), { taper: 0.35, wobble: 0.3 }); }
  p.shade([[0, 0], [W, 0], [W, H * 0.2], [0, H * 0.2]], 0.78, 0.9);
}
/** Zylinder / Melone: t entlang des Profils (Krempe, Band, Krone) / top hat / bowler: t along the profile (brim, band, crown) */
function paintHat(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.8);
  p.gradient(0, 0, W, H, [0, 0], [W, 0], 0.92, 1.06);
  p.fill([[0, H * 0.4], [W, H * 0.4], [W, H * 0.5], [0, H * 0.5]], mat.white, 0.12);
  p.line([[0, H * 0.4], [W, H * 0.4]], lw(1.1), { taper: 0 });
  p.line([[0, H * 0.5], [W, H * 0.5]], lw(1.1), { taper: 0 });
  p.fill(spline([[W * 0.2, H * 0.6], [W * 0.26, H * 0.58], [W * 0.27, H * 0.86], [W * 0.21, H * 0.86]], 4, true), mat.white, 0.2);
}
function paintScarf(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.9), R = rng(3);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.06, 0.86);
  for (let i = 0; i < 9; i++) { const x = W * ((i + 0.5) / 9); fold(p, spline([[x, H * (0.2 + R() * 0.2)], [x + (R() - 0.5) * 6, H * 0.62], [x + (R() - 0.5) * 8, H * 0.96]], 4), lw(1.1), 4, 0.8, i % 2 ? 1 : -1); }
  // Bordure / border
  p.band([[0, H * 0.9], [W, H * 0.9]], H * 0.035, mix(mat.paper, mat.sand, 0.4), lw(0.9));
}
/** Kopftuch der Nahaufnahme: mehr und tiefere Falten, Webkante, abgewetzte Stellen / the close-up's headscarf: more and deeper folds, a selvage, worn spots */
function paintScarfClose(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.9), R = rng(5);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.08, 0.84);
  for (let i = 0; i < 16; i++) {
    const x = W * ((i + 0.5) / 16), x2 = x + (R() - 0.5) * 10;
    fold(p, spline([[x, H * (0.12 + R() * 0.25)], [x + (R() - 0.5) * 6, H * 0.6], [x2, H * 0.98]], 4), lw(i % 3 ? 1.0 : 1.4), 5, 0.74, i % 2 ? 1 : -1);
  }
  // Querfalten am Rand (wo das Tuch sich staucht) / cross folds at the edge (where the cloth bunches)
  for (let i = 0; i < 7; i++) { const y = H * (0.72 + 0.03 * i), x = W * R(); p.line(spline([[x, y], [x + W * 0.06, y + 3], [x + W * 0.12, y - 1]], 4), lw(0.9), { taper: 0.5, wobble: 0.5 }); }
  p.band([[0, H * 0.9], [W, H * 0.9]], H * 0.035, mix(mat.paper, mat.sand, 0.4), lw(0.9));
  for (let i = 0; i < 5; i++) p.dab(W * R(), H * (0.3 + 0.5 * R()), W * 0.03, [0.92, 0.9, 0.86], 0.7);
}
function paintHelmet(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.8);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 0.86, 1.1);
  p.line([[0, H * 0.3], [W, H * 0.3]], lw(1.2), { taper: 0 });
  p.fill([[W * 0.26, H * 0.5], [W * 0.62, H * 0.47], [W * 0.62, H * 0.56], [W * 0.26, H * 0.59]], mat.white, 0.2);
  p.scratches(0, H * 0.3, W, H * 0.6, 7, 41, 12);
  p.chips(0, H * 0.3, W, H * 0.6, 5, mat.metal, 9, 4);
}
/** Kiste: Bretter, Eckbeschlaege, Schablonenzeichen / crate: planks, corner fittings, a stencil mark */
function paintCrate(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.7);
  p.gradient(0, 0, W, H, [0, 0], [W, H], 1.06, 0.9);
  for (let i = 1; i < 4; i++) { p.line([[2, (H * i) / 4], [W - 2, (H * i) / 4]], lw(1.3), { taper: 0.05, wobble: 0.4 }); p.shade([[0, (H * i) / 4], [W, (H * i) / 4], [W, (H * i) / 4 + 3], [0, (H * i) / 4 + 3]], 0.8, 0.8); }
  for (const x of [0.12, 0.88]) p.band([[W * x, 0], [W * x, H]], W * 0.07, shade(mat.wood, 0.8), lw(1.1));
  p.rivets([W * 0.12, H * 0.12], [W * 0.12, H * 0.88], 4, 1.8);
  p.rivets([W * 0.88, H * 0.12], [W * 0.88, H * 0.88], 4, 1.8);
  p.line([[W * 0.38, H * 0.36], [W * 0.62, H * 0.36], [W * 0.62, H * 0.64], [W * 0.38, H * 0.64]], lw(1.6), { closed: true, wobble: 0.3 });
  p.line([[W * 0.38, H * 0.36], [W * 0.62, H * 0.64]], lw(1.4), { wobble: 0.3 });
  p.scratches(0, 0, W, H, 8, 23, 16);
}
/** Fahnentuch: Faltenschatten vom Mast weg, Saum / flag cloth: fold shades away from the pole, hem */
function paintFlag(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.9);
  p.gradient(0, 0, W, H, [0, 0], [W, 0], 1.04, 0.92);
  for (const x of [0.16, 0.4, 0.63, 0.84]) p.shade(spline([[W * x, 0], [W * (x + 0.03), H * 0.5], [W * x, H]], 4).concat(spline([[W * (x + 0.07), H], [W * (x + 0.095), H * 0.5], [W * (x + 0.06), 0]], 4)), 0.82, 0.85);
  // ausgefranster Rand am Ende, Flicken / frayed edge at the fly, a patch
  p.line([[4, 4], [W - 4, 4], [W - 4, H - 4], [4, H - 4]], lw(1), { closed: true, wobble: 0.6 });
  p.stitch([[W * 0.55, H * 0.6], [W * 0.72, H * 0.58], [W * 0.73, H * 0.8], [W * 0.56, H * 0.82], [W * 0.55, H * 0.6]], 3, 2.6, 1, 0.55);
  p.shade([[W * 0.55, H * 0.6], [W * 0.72, H * 0.58], [W * 0.73, H * 0.8], [W * 0.56, H * 0.82]], 0.9, 0.9);
}

/**
 * Spiegelung im Brillenglas: die erleuchtete Stadt (Fensterreihen in warmem Licht ueber dunklem Glas, ein heller
 * Streif). lit = Anteil der Fenster, die noch brennen.
 * The reflection in a spectacle lens: the lit city (rows of windows in warm light over dark glass, one bright streak).
 * lit = the share of windows still burning.
 */
function paintLens(p: Pen, lit: number): void {
  const W = p.w, H = p.h, R = rng(17);
  const glass = mix(C.sky900, C.ink800, 0.4), warm = mix(C.window300, C.yellow400, 0.4), hot = mix(C.paper50, C.yellow400, 0.3);
  p.fill([[0, 0], [W, 0], [W, H], [0, H]], lit > 0.05 ? mix(glass, C.sunDusk, 0.22 * lit) : glass);
  // Haeuserzeilen: Fenster in Reihen, nach rechts fluchtend / rows of houses: windows in rows, receding to the right
  for (let row = 0; row < 7; row++) {
    const y0 = H * (0.2 + row * 0.095), n = 9 + row;
    for (let i = 0; i < n; i++) {
      const x = W * (0.08 + (0.86 * i) / n), w = (W * 0.6) / n, h = H * 0.05;
      const on = R() < lit * (0.55 + 0.45 * ((i * 7 + row * 3) % 5) / 4);
      if (!on) { if (R() < 0.4) p.fill([[x, y0], [x + w, y0], [x + w, y0 + h], [x, y0 + h]], mix(glass, C.sky700, 0.35)); continue; }
      p.fill([[x, y0 - row * 0.4], [x + w, y0 - row * 0.4], [x + w, y0 + h], [x, y0 + h]], R() < 0.25 ? hot : warm);
    }
  }
  // heller Streif ueber das Glas (Glanz der Lampe) / a bright streak across the glass (the lamp's glare)
  if (lit > 0.5) for (const [x, w, a] of [[0.16, 0.13, 0.5], [0.34, 0.05, 0.35]] as [number, number, number][]) p.fill([[W * (x + 0.2), 0], [W * (x + 0.2 + w), 0], [W * (x + w), H], [W * x, H]], mat.white, a * lit);
  else if (lit < 0.05) {
    // dunkles Glas: nur der ferne kalte Schein / dark glass: only the far cold gleam
    p.fill([[W * 0.62, H * 0.3], [W * 0.68, H * 0.3], [W * 0.66, H * 0.62], [W * 0.6, H * 0.62]], C.nexusGlow, 0.9);
    p.spot(W * 0.64, H * 0.3, W * 0.05, mix(C.nexusGlow, mat.white, 0.5));
  }
}

/** Zellen des Atlas: Gesichter je Person, gemeinsame Kleidung / the atlas' cells: faces per person, shared clothes */
function cells(): Cell[] {
  const faces = new Map<string, FaceSpec>();
  for (const [name, P] of Object.entries(PEOPLE)) if (!P.closeup && !faces.has(faceCell(name))) faces.set(faceCell(name), P.face);
  return [
    ...[...faces].map(([name, F]): Cell => ({ name, w: 136, h: 136, design: [512, 512], paint: (p) => paintFace(p, F, 'neutral') })),
    { name: 'ear', w: 24, h: 36, paint: paintEar },
    { name: 'hair', w: 128, h: 80, paint: paintHair },
    { name: 'suit', w: 304, h: 200, paint: paintSuit },
    { name: 'evening', w: 304, h: 200, paint: paintEvening },
    { name: 'shirt', w: 288, h: 152, paint: paintShirt },
    { name: 'coat', w: 304, h: 288, paint: (p) => paintCoat(p, HEMS.coat) },
    { name: 'gown', w: 256, h: 136, paint: (p) => paintBodice(p, { skin: SKIN_PALE, lace: true }) },
    { name: 'frock', w: 256, h: 136, paint: (p) => paintBodice(p, {}) },
    { name: 'kid', w: 224, h: 152, paint: paintKid },
    { name: 'skirt', w: 288, h: 200, paint: (p) => paintSkirt(p, 12) },
    { name: 'sleeve', w: 168, h: 88, paint: (p) => paintSleeveBase(p, {}) },
    { name: 'trouser', w: 176, h: 96, paint: (p) => paintLegBase(p, { knee: true }) },
    { name: 'shaft', w: 104, h: 80, paint: (p) => paintBootShaftBase(p, { shine: 0.5 }) },
    { name: 'foot', w: 80, h: 56, paint: (p) => paintBootFootBase(p, { shine: 0.6 }) },
    { name: 'hand', w: 56, h: 64, design: [48, 56], paint: paintSkinHand },
    { name: 'finger', w: 48, h: 28, design: [40, 24], paint: (p) => paintSkinFinger(p, SKIN) },
    { name: 'cap', w: 120, h: 56, paint: paintCap },
    { name: 'hat', w: 120, h: 88, paint: paintHat },
    { name: 'scarf', w: 120, h: 80, paint: paintScarf },
    { name: 'helmet', w: 120, h: 56, paint: paintHelmet },
    { name: 'crate', w: 112, h: 112, paint: paintCrate },
    { name: 'flag', w: 224, h: 152, paint: paintFlag },
  ];
}
/** Personen mit gleichem Gesicht teilen eine Zelle / people with the same face share a cell */
function faceCell(name: string): string {
  const F = PEOPLE[name].face;
  for (const [n, P] of Object.entries(PEOPLE)) if (P.face === F) return `f_${n}`;
  return `f_${name}`;
}
function layout(): AtlasLayout {
  if (!hasAtlas(CIVIL_ATLAS)) defineAtlas(CIVIL_ATLAS, cells(), { hero: true });
  return atlasDef(CIVIL_ATLAS).layout;
}
/** Kopfatlas fuer Nahaufnahmen: das Gesicht gross, dazu die Zellen des Kopfs / head atlas for close-ups: the face large, plus the head's cells */
export const civilHeadAtlas = (name: string, mood: Mood = 'neutral'): string => `fig-civil-${name}-head${mood === 'neutral' ? '' : `-${mood}`}`;
function headLayout(name: string, mood: Mood): AtlasLayout {
  const id = civilHeadAtlas(name, mood);
  if (!hasAtlas(id)) {
    const F = PEOPLE[name].face;
    defineAtlas(id, [
      { name: faceCell(name), w: 760, h: 760, design: [512, 512], paint: (p) => paintFace(p, F, mood, true) },
      { name: 'ear', w: 72, h: 108, design: [24, 36], paint: paintEar },
      { name: 'hair', w: 232, h: 152, design: [128, 80], paint: paintHair },
      { name: 'cap', w: 216, h: 104, design: [120, 56], paint: paintCap }, { name: 'hat', w: 216, h: 160, design: [120, 88], paint: paintHat },
      { name: 'scarf', w: 216, h: 144, design: [120, 80], paint: name === 'shepherd' ? paintScarfClose : paintScarf }, { name: 'helmet', w: 216, h: 104, design: [120, 56], paint: paintHelmet },
      { name: 'lensA', w: 160, h: 160, paint: (p) => paintLens(p, 1) }, { name: 'lensB', w: 160, h: 160, paint: (p) => paintLens(p, 0.4) }, { name: 'lensC', w: 160, h: 160, paint: (p) => paintLens(p, 0) },
    ], { hero: true });
  }
  return atlasDef(id).layout;
}

// ---------- Koerperteile / body parts ----------

const SIDES: [string, 1 | -1][] = [['L', 1], ['R', -1]];
interface SleeveOpts { region: Region; cuff: Region; color: (d: number) => ColorLike; cuffColor: ColorLike; bulk: number; cuffLen?: number; roll?: number; noCuff?: boolean; only?: 'L' | 'R' }
/**
 * Arme wie figureHuman.arms, aber mit Farbe je Weg (aufgekrempelter Aermel: ab roll Haut, davor ein Wulst).
 * Arms as figureHuman.arms, but with a colour per distance (a rolled sleeve: skin from roll on, a roll of cloth before it).
 */
function sleeves(H: Human, o: SleeveOpts): void {
  const { b, sk, rig, P } = H, k = o.bulk;
  for (const [S, s] of SIDES) {
    if (o.only && o.only !== S) continue;
    const sh = rig.head(`arm${S}`), el = rig.head(`elbow${S}`), wr = rig.head(`hand${S}`);
    const dU = el.clone().sub(sh).normalize(), dF = wr.clone().sub(el).normalize();
    const d0 = 0.09 * k, U = P.upperArm, F = P.foreArm;
    const R = curve([
      [0, 0.1, 0.1], [d0 + 0.1, 0.103, 0.106], [d0 + U * 0.6, 0.093, 0.098], [d0 + U - 0.05, 0.083, 0.088], [d0 + U, 0.081, 0.087],
      [d0 + U + 0.09, 0.082, 0.089], [d0 + U + F * 0.6, 0.071, 0.076], [d0 + U + F - 0.02, 0.064, 0.068],
    ]);
    const out = rig.dir(`arm${S}`, [s, 0, 0]), roll = o.roll;
    sk.part(sk.chain([`arm${S}`, `elbow${S}`], 0.075), () => {
      b.add(limb([sh.clone().addScaledVector(dU, -d0), el, wr.clone().addScaledVector(dF, -0.01)], (d, a) => {
        const [rn, rb] = R(d);
        const cloth = roll === undefined ? 0 : 0.016 * gauss(d - (roll - 0.02), 0.022) - (d > roll ? 0.007 : 0);
        return k * (ell(rn, rb, a) + 0.011 * gauss(d - (d0 + U), 0.04) * bump(a, -Math.PI / 2, 1.0) + 0.007 * gauss(d - (d0 + 0.07), 0.08) * bump(a, 0, 1.3) + cloth);
      }, { seg: 28, step: 0.02, region: o.region, out, mirror: s < 0, color: o.color, cap0: d0, cap1: 0.03 }), null, { crease: 0.4 });
    });
    if (o.noCuff) continue;
    const cl = o.cuffLen ?? 0.09;
    sk.part(`elbow${S}`, () => {
      b.add(limb([wr.clone().addScaledVector(dF, -cl), wr.clone().addScaledVector(dF, 0.016)], (d, a) => k * (ell(0.066, 0.07, a) + 0.008 + 0.004 * smooth(0, cl, d)),
        { seg: 28, step: 0.012, region: o.cuff, out, mirror: s < 0, color: o.cuffColor, cap0: 0.008, cap1: 0.014 }), null, { crease: 1 });
    });
  }
}

/** Rumpfzeilen je Koerperbau: [y, halbe Breite, halbe Tiefe, Mitte z, Eckigkeit] / trunk rows per build */
function rowsFor(P: Person, hem: number): TrunkRow[] {
  const k = P.bulk ?? 1, bl = P.belly ?? 0;
  if (P.build === 'woman') {
    const r: TrunkRow[] = [[TOP, 0.095, 0.09, -0.012, 2], [0.335, 0.17, 0.11, -0.012, 2.2], [0.3, 0.25, 0.13, -0.012, 2.4], [0.24, 0.285, 0.155, -0.008, 2.6], [0.1, 0.268, 0.19, 0.012, 2.5],
      [-0.06, 0.24, 0.165, 0.002, 2.4], [-0.2, 0.212, 0.15, -0.002, 2.3], [-0.3, 0.25, 0.165, -0.004, 2.3]];
    return rowsBetween(r, TOP, hem);
  }
  if (P.build === 'child') {
    const r: TrunkRow[] = [[TOP, 0.1, 0.095, -0.012, 2], [0.335, 0.165, 0.115, -0.012, 2.2], [0.3, 0.225, 0.135, -0.012, 2.4], [0.23, 0.258, 0.155, -0.01, 2.6], [0.1, 0.255, 0.168, -0.004, 2.6],
      [-0.08, 0.25, 0.172, 0, 2.5], [-0.2, 0.25, 0.17, 0, 2.5], [-0.34, 0.262, 0.175, -0.002, 2.5], [-0.52, 0.285, 0.19, -0.004, 2.5]];
    return rowsBetween(r, TOP, hem);
  }
  const r: TrunkRow[] = [[TOP, 0.105, 0.1, -0.012, 2], [0.335, 0.2, 0.125, -0.012, 2.2], [0.3, 0.3, 0.15, -0.012, 2.5], [0.24, 0.335 * k, 0.175, -0.01, 2.7], [0.1, 0.33 * k, 0.19 + 0.015 * bl, -0.006 + 0.01 * bl, 2.7],
    [-0.08, 0.305 * k + 0.02 * bl, 0.185 + 0.05 * bl, -0.004 + 0.03 * bl, 2.6], [-0.22, 0.285 * k + 0.035 * bl, 0.18 + 0.06 * bl, -0.002 + 0.035 * bl, 2.5], [-0.3, 0.3 * k + 0.025 * bl, 0.185 + 0.04 * bl, -0.004 + 0.02 * bl, 2.5],
    [-0.45, 0.335 * k, 0.2, -0.008, 2.5], [-0.64, 0.35 * k, 0.21, -0.01, 2.5], [-0.9, 0.38 * k, 0.24, -0.012, 2.4], [-1.2, 0.42 * k, 0.27, -0.014, 2.4]];
  return rowsBetween(r, TOP, hem);
}

/** Langer Rock: Ring von der Taille zum Saum mit Falten; haengt an der Huefte, zum Saum frei (Tuch) / long skirt: a ring from the waist to the hem with folds; hangs on the hips, free towards the hem (cloth) */
function skirt(H: Human, region: Region, color: ColorLike, waistY: number, hemY: number, o: { w0: [number, number]; w1: [number, number]; folds: number; ripple: number; hipY: number; apron?: ColorLike }): void {
  const { b, sk, rig } = H, root = rig.id('root'), L = rig.id('legL'), R = rig.id('legR');
  const at = (a: number, v: number): THREE.Vector3 => {
    const y = waistY + (hemY - waistY) * v, t = Math.pow(v, 0.72);
    // Glocke: an der Huefte schnell weiter, dann fast gerade / bell: widening fast at the hips, then nearly straight
    const hip = smooth(0, (o.hipY - waistY) / (hemY - waistY) * 1.6, v);
    const wx = o.w0[0] + (o.w1[0] - o.w0[0]) * (0.45 * hip + 0.55 * t), wz = o.w0[1] + (o.w1[1] - o.w0[1]) * (0.45 * hip + 0.55 * t);
    const rip = 1 + o.ripple * Math.sin(a * o.folds) * Math.pow(v, 1.3);
    return V(Math.cos(a) * wx * rip, y, Math.sin(a) * wz * rip - 0.004);
  };
  const ang = (u: number) => 1.5 * Math.PI - u * 2 * Math.PI;
  sk.part((p) => {
    const v = (p.y - waistY) / (hemY - waistY);
    if (v < 0.12) return [root, 1, 0];
    // die Schenkel nehmen den Rock ein Stueck mit, zum Saum hin wird er frei / the thighs carry the skirt a little, towards the hem it turns free
    const w = 0.3 * smooth(0.12, 0.5, v) * smooth(0.02, 0.2, Math.abs(p.x));
    return [p.x > 0 ? L : R, w, 0.55 * Math.pow(smooth(0.15, 1, v), 1.3)];
  }, () => {
    const nv = Math.max(8, Math.round(((waistY - hemY) / 0.045) * lod()));
    b.add(outward(sheet((u, v) => at(ang(u), v), { nu: Math.round(72 * Math.max(0.6, lod())), nv, region, closedU: true, colorAt: (u, v) => (o.apron && Math.abs(u - 0.5) < 0.115 + 0.02 * v && v < 0.72 ? o.apron : color) })), null, { crease: 0.5 });
    b.add(outward(sheet((u, v) => { const p = at(ang(u), 1); p.x *= 1 - 0.1 * v; p.z *= 1 - 0.1 * v; p.y += 0.02 * v; return p; }, { nu: Math.round(72 * Math.max(0.6, lod())), nv: 1, region: b.blank, closedU: true, color: shade(color, 0.6) }), V(0, -1, 0)), null, { crease: 1 });
  });
}

// ---------- Kopf, Haar, Hut / head, hair, hat ----------

interface HeadFrame { S: Sculpt; k: number; hv: (x: number, y: number, z: number) => THREE.Vector3 }
function headFrame(P: Person): HeadFrame {
  const k = P.build === 'child' ? CHILD_HEAD : 1;
  const hv = (x: number, y: number, z: number) => V(x * k, HEAD_Y0 + (y - HEAD_Y0) * k, z * k);
  const c = hv(...HEAD_C);
  return { S: new Sculpt([c.x, c.y, c.z], [HEAD_R[0] * k, HEAD_R[1] * k, HEAD_R[2] * k], P.face.shape), k, hv };
}
/** Richtung der Haarkappe: rho = Winkel vom Scheitelpunkt (hinten oben), psi rundum (-90 Grad = Stirn, +90 = Nacken) / direction of the hair cap */
const TAU = Math.PI / 4;
function capDir(rho: number, psi: number): [number, number, number] {
  const A = [0, Math.cos(TAU), -Math.sin(TAU)], e2 = [0, -Math.sin(TAU), -Math.cos(TAU)];
  const c = Math.cos(rho), s = Math.sin(rho), cp = Math.cos(psi), sp = Math.sin(psi);
  return [s * cp, c * A[1] + s * sp * e2[1], c * A[2] + s * sp * e2[2]];
}
function capEdge(h: { front: number; side: number; nape: number; jag?: [number, number]; part?: number }, psi: number): number {
  const sp = Math.sin(psi), D = Math.PI / 180;
  let r = h.side + (h.front - h.side) * Math.pow(Math.max(0, -sp), 1.5) + (h.nape - h.side) * Math.pow(Math.max(0, sp), 1.5);
  if (h.jag) r += h.jag[1] * (0.5 + 0.5 * Math.sin(psi * h.jag[0] + 1.3)) * (0.4 + 0.6 * Math.max(0, -sp));
  if (h.part) { let d = psi + Math.PI / 2; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; r -= h.part * Math.exp(-((d / 0.3) ** 2)); }
  return r * D;
}
/** Schale ueber dem Schaedel (Haar, Kopftuch): region s rundum, t vom Scheitel zum Rand / shell over the skull (hair, headscarf) */
function skullCap(F: HeadFrame, h: { front: number; side: number; nape: number; jag?: [number, number]; from?: number; part?: number }, lift: (v: number, psi: number) => number, region: Region, color: ColorLike, thick: number, nu: number): THREE.BufferGeometry {
  const v0 = h.from ?? 0.03;
  const c = F.hv(...HEAD_C);
  return faced((u, v) => {
    const psi = u * Math.PI * 2, rho = (v0 + (1 - v0) * v) * capEdge(h, psi);
    const q = F.S.dir(capDir(rho, psi), lift(v, psi));
    return V(q[0], q[1], q[2]);
  }, { nu, nv: Math.max(5, Math.round(12 * Math.max(0.6, lod()))), region, closedU: true, thick, color, backColor: shade(color, 0.7) }, c, [0.3, 0.6]);
}

function buildHead(H: Human, A: AtlasLayout, P: Person, name: string): void {
  const { b, sk } = H, F = headFrame(P), S = F.S, k = F.k, hi = lod() >= 1;
  const skin = P.face.skin, hair = P.hair;
  // Teile mit eigenen Gewichten (Tuch) folgen nach dem starren Kopf / pieces with weights of their own (cloth) follow after the rigid head
  const after: (() => void)[] = [];
  // Hals: weich vom Rumpf zum Kopf / neck: soft from the trunk to the head
  const nr = P.build === 'man' ? 1.22 * (0.9 + 0.1 * (P.bulk ?? 1)) : P.build === 'woman' ? 0.98 : 1.02;
  sk.part(sk.chain(['chest', 'neck', 'head'], [0.05, 0.045, 0.05]), () => {
    b.add(limb([V(0, 0.3, -0.012), V(0, 0.46, -0.004), V(0, 0.62, 0.012)], (d, a) => ell(0.074, 0.08, a) * nr * (1 + 0.22 * (1 - smooth(0, 0.12, d))), { seg: 18, step: 0.03, region: A.get('blank'), out: V(0, 0, 1), color: shade(skin, 0.94) }), null, { crease: 0 });
  });
  sk.part('head', () => {
    const covered = P.hat !== 'none';
    b.add(headGeometry(S, { skin, face: A.get(faceCell(name)), scalp: A.get('blank'), ws: hi ? 64 : 36, hs: hi ? 48 : 28 }), null, { crease: 0 });
    b.mirrorX(() => { b.group({ p: S.dir([1, -0.06, -0.06], -0.03), r: [0, -0.62, 0.08] }, () => b.add(earGeometry(A.get('ear'), 0.062 * k, skin), null, { crease: 0.5 })); });
    // Haar: Kappe mit Volumen; unter einem Hut flach / hair: a cap with volume; flat below a hat
    const lift = covered ? Math.min(hair.lift, 0.05) : hair.lift;
    b.add(skullCap(F, hair, (v, psi) => lift * (0.5 + 0.5 * Math.sin(Math.PI * Math.min(1, 0.25 + v * 0.8))) * (hair.updo && !covered ? 0.72 + 0.75 * Math.max(0, -Math.sin(psi)) * Math.sin(Math.PI * Math.min(1, v * 1.2)) - 0.3 * Math.max(0, Math.sin(psi)) * v : 1) * (hair.soft ? Math.pow(Math.min(1, (1 - v) / 0.22), 0.7) : 1) + 0.012, A.get('hair'), hair.colour, (hair.soft ? 0.004 : 0.012) * k, hi ? 56 : 32), null, { crease: 0.5 });
    if (hair.bun && !covered) {
      const c = S.dir([0, 0.66, -0.75], 0.42), cc = V(c[0], c[1], c[2]);
      b.add(limb([cc.clone().add(V(0, -0.07, 0.02)), cc.clone().add(V(0, 0.07, -0.02))], (d) => 0.1 * Math.sqrt(Math.max(0.02, 1 - ((d - 0.07) / 0.072) ** 2)), { seg: 18, step: 0.014, region: A.get('hair'), out: V(0, 0, -1), color: hair.colour }), null, { crease: 0.5 });
    }
    if (hair.long) {
      // langes Haar im Nacken: Tuch, das auf die Schultern faellt / long hair at the nape: cloth falling to the shoulders
      const inv = (p: THREE.Vector3) => smooth(0, hair.long!, HEAD_Y0 + 0.16 * k - p.y);
      after.push(() => sk.part((p) => [H.rig.id('head'), 1, 0.25 * inv(p)], () => {
        b.add(faced((u, v) => {
          const psi = Math.PI * (0.02 + 0.96 * u), e = capEdge(hair, psi) * 0.97;
          const q = S.dir(capDir(e, psi), 0.05), top = V(q[0], q[1], q[2]);
          return top.add(V(0.02 * k * Math.cos(psi) * v, -hair.long! * k * v * (0.75 + 0.25 * Math.sin(u * 9)), -0.03 * k * v * Math.sin(psi)));
        }, { nu: hi ? 28 : 16, nv: 6, region: A.get('hair'), thick: 0.014 * k, color: hair.colour, backColor: shade(hair.colour, 0.7), st: (u, v) => [u, 0.3 + 0.7 * v] }, F.hv(...HEAD_C)), null, { crease: 0.5 });
      }));
    }
    if (hair.beard) {
      // Vollbart: Volumen vom Kinn abwaerts, dazu Backenbart / full beard: a volume from the chin down, plus whiskers
      const top = curve([[0, 0.92, 0.1, 0.2], [0.25, 0.8, -0.26, 0.5], [0.5, 0.5, -0.56, 0.72], [0.8, 0.2, -0.71, 0.74], [1, 0, -0.73, 0.74]]);
      const low = curve([[0, 0.93, -0.22, 0.12], [0.25, 0.8, -0.72, 0.28], [0.5, 0.5, -1.02, 0.44], [0.8, 0.2, -1.12, 0.55], [1, 0, -1.14, 0.58]]);
      b.add(faced((u, v) => {
        const sgn = u < 0.5 ? -1 : 1, t = 1 - Math.abs(2 * u - 1), a0 = top(t), a1 = low(t), w = Math.pow(v, 0.8);
        const d: [number, number, number] = [sgn * (a0[0] + (a1[0] - a0[0]) * w), a0[1] + (a1[1] - a0[1]) * w, a0[2] + (a1[2] - a0[2]) * w];
        const q = S.dir(d, 0.03 + 0.14 * Math.sin(Math.PI * Math.min(1, v * 1.15)) * (0.35 + 0.65 * t));
        // die Spitze haengt unter dem Kinn herab / the point hangs below the chin
        return V(q[0], q[1] - 0.16 * k * v * v * Math.pow(t, 1.6), q[2] + 0.02 * k * v * t);
      }, { nu: hi ? 36 : 20, nv: hi ? 8 : 5, region: A.get('hair'), thick: 0.02 * k, color: hair.colour, backColor: shade(hair.colour, 0.7), st: (u, v) => [u, 0.15 + 0.85 * v] }, F.hv(...HEAD_C), [0.3, 0.5]), null, { crease: 0.5 });
    }
    if (P.specs) spectacles(H, A, F);
    hat(H, A, P, F, after);
  });
  for (const fn of after) fn();
}
/** Brille: zwei runde Fassungen, Steg, Buegel / spectacles: two round rims, bridge, temples */
function spectacles(H: Human, A: AtlasLayout, F: HeadFrame): void {
  const { b } = H, S = F.S, ey = (S.f.eyeY ?? 0.1) - 0.005, ex = S.f.eyeX ?? 0.36, metal = mat.gold;
  const c = (s: number) => { const q = S.surf(s * ex, ey, 0.13); return V(q[0], q[1], q[2]); };
  const r = 0.056 * F.k;
  for (const s of [-1, 1]) {
    const o = c(s), ring: THREE.Vector3[] = [];
    for (let i = 0; i <= 24; i++) { const a = (i / 24) * Math.PI * 2; ring.push(o.clone().add(V(Math.cos(a) * r, Math.sin(a) * r * 0.94, 0))); }
    b.add(limb(ring, () => 0.0052 * F.k, { seg: 8, step: 0.012, region: A.get('blank'), out: V(0, 0, 1), color: metal }), null, { crease: 0.6, gloss: 0.8 });
    // Buegel zum Ohr / temple to the ear
    const ear = S.dir([s, 0.06, -0.02], 0.02);
    b.add(limb([o.clone().add(V(s * r, 0.004, 0)), V(ear[0], ear[1], ear[2])], () => 0.004 * F.k, { seg: 6, step: 0.03, region: A.get('blank'), out: V(s, 0, 0), color: metal }), null, { crease: 0.5, gloss: 0.8 });
  }
  const l = c(1), rr = c(-1);
  b.add(limb([rr.clone().add(V(r * 0.96, 0.012, 0)), l.clone().add(rr).multiplyScalar(0.5).add(V(0, 0.024, 0.008)), l.clone().add(V(-r * 0.96, 0.012, 0))], () => 0.0046 * F.k, { seg: 8, step: 0.008, region: A.get('blank'), out: V(0, 0, 1), color: metal }), null, { crease: 0.6, gloss: 0.8 });
}
function hat(H: Human, A: AtlasLayout, P: Person, F: HeadFrame, after: (() => void)[]): void {
  const { b, sk } = H, k = F.k, col = P.hatCol;
  const prof = (pts: [number, number][]): [number, number][] => pts.map(([r, y]) => [r * k, HEAD_Y0 + (y - HEAD_Y0) * k]);
  const base = { centre: [0, 0.02 * k] as [number, number], front: 1.07, back: 1.1 };
  if (P.hat === 'cap') {
    // Schiebermuetze: flacher weiter Deckel, nach vorn geneigt, Schirm / flat cap: a low wide crown tipped forward, a peak
    const pr = prof([[0.154, 0.735], [0.166, 0.748], [0.2, 0.772], [0.208, 0.8], [0.19, 0.83], [0.13, 0.86], [0.06, 0.872], [1e-4, 0.875]]);
    b.add(revolve(pr, { ...base, seg: 24, sub: 1, region: A.get('cap'), mirror: true, color: col, tilt: () => 0.1, pivot: [0.8 * k + HEAD_Y0 * (1 - k), 0] }), null, { crease: 0.8 });
    b.add(faced((u, v) => { const a = (u - 0.5) * 1.9, r = (0.165 + 0.1 * v * Math.cos(a * 0.8)) * k; return V(Math.sin(a) * r, HEAD_Y0 + (0.752 - HEAD_Y0) * k - 0.05 * v * k + 0.014 * k * Math.cos(a), 0.02 * k + Math.cos(a) * r * 1.07 + 0.012 * k); },
      { nu: 12, nv: 3, region: A.get('blank'), thick: 0.012 * k, color: shade(col, 0.8), backColor: shade(col, 0.6) }, V(0, -1, 0)), null, { crease: 1 });
  } else if (P.hat === 'tophat') {
    const pr = prof([[0.155, 0.752], [0.238, 0.75], [0.25, 0.763], [0.238, 0.774], [0.166, 0.776], [0.159, 0.8], [0.156, 0.93], [0.167, 1.05], [0.16, 1.06], [0.08, 1.065], [1e-4, 1.065]]);
    b.add(revolve(pr, { ...base, seg: 28, sub: 1, region: A.get('hat'), color: col, tilt: () => -0.06, pivot: [0.76, 0] }), null, { crease: 0.9, gloss: 0.5 });
  } else if (P.hat === 'bowler') {
    const pr = prof([[0.155, 0.75], [0.212, 0.748], [0.224, 0.762], [0.21, 0.774], [0.169, 0.775], [0.171, 0.83], [0.156, 0.89], [0.115, 0.928], [0.05, 0.944], [1e-4, 0.946]]);
    b.add(revolve(pr, { ...base, seg: 28, sub: 1, region: A.get('hat'), color: col, tilt: () => -0.05, pivot: [0.76, 0] }), null, { crease: 0.9, gloss: 0.35 });
  } else if (P.hat === 'helmet') {
    // Stahlhelm ohne Abzeichen: Glocke mit ausgestelltem Rand / steel helmet without insignia: a bowl with a flared rim
    const pr = prof([[0.172, 0.7], [0.218, 0.694], [0.224, 0.708], [0.206, 0.735], [0.2, 0.8], [0.181, 0.862], [0.14, 0.908], [0.07, 0.932], [1e-4, 0.936]]);
    b.add(revolve(pr, { ...base, seg: 28, sub: 1, region: A.get('helmet'), color: col, tilt: () => -0.07, pivot: [0.76, 0] }), null, { crease: 0.9, gloss: 0.3 });
    for (const s of [-1, 1]) b.add(limb([V(s * 0.172, 0.72, 0.03), V(s * 0.158, 0.62, 0.07), V(s * 0.1, 0.5, 0.1), V(0, 0.468, 0.115)], () => 0.008, { seg: 6, step: 0.04, region: A.get('blank'), out: V(s, 0, 0.3).normalize(), color: LEATHER }), null, { crease: 0.6 });
  } else if (P.hat === 'scarf') {
    // Kopftuch: Schale ueber dem Haar, unter dem Kinn gebunden, ein Zipfel im Nacken / headscarf: a shell over the hair, tied below the chin, a point at the nape
    b.add(skullCap(F, { front: 93, side: 97, nape: 92 }, (v) => 0.07 + 0.03 * Math.sin(Math.PI * v), A.get('scarf'), col, 0.014, lod() >= 1 ? 56 : 32), null, { crease: 0.6 });
    for (const s of [-1, 1]) {
      const pts = [[s * 0.95, -0.12, 0.08], [s * 0.88, -0.5, 0.14], [s * 0.55, -0.92, 0.26], [0, -1.08, 0.4]].map((d) => { const q = F.S.dir(d as [number, number, number], 0.025); return V(q[0], q[1], q[2]); });
      b.add(limb(pts, (_d, a) => ell(0.008, 0.032, a), { seg: 10, step: 0.03, region: A.get('blank'), out: V(s, 0, 0.3).normalize(), color: col }), null, { crease: 0.6 });
    }
    const kn = F.S.dir([0, -1.08, 0.4], 0.035);
    b.add(limb([V(kn[0] - 0.022, kn[1], kn[2]), V(kn[0] + 0.022, kn[1], kn[2])], (d) => 0.02 * Math.sqrt(Math.max(0.05, 1 - ((d - 0.022) / 0.024) ** 2)), { seg: 10, step: 0.01, region: A.get('blank'), out: V(0, 0, 1), color: shade(col, 0.9) }), null, { crease: 0.6 });
    after.push(() => sk.part((p) => [H.rig.id('head'), 1, 0.3 * smooth(0, 0.26, 0.56 - p.y)], () => {
      b.add(faced((u, v) => { const psi = Math.PI * (0.18 + 0.64 * u), q = F.S.dir(capDir(92 * Math.PI / 180, psi), 0.08); return V(q[0], q[1], q[2]).add(V(0, -0.26 * v * Math.sin(Math.PI * u) ** 0.7, -0.05 * v)); },
        { nu: 14, nv: 5, region: A.get('scarf'), thick: 0.012, color: col, backColor: shade(col, 0.7), st: (u, v) => [u, 0.5 + 0.5 * v] }, F.hv(...HEAD_C)), null, { crease: 0.6 });
    }));
  }
}

// ---------- Requisiten / props ----------

function props(H: Human, A: AtlasLayout, P: Person): void {
  const { b, sk, rig } = H;
  for (const kind of P.props ?? []) {
    if (kind === 'crate') {
      // Kiste auf der rechten Schulter: Quader mit gezeichneten Seiten / crate on the right shoulder: a box with drawn sides
      const w = 0.36, h = 0.24, d = 0.28, o = rig.point('load', [0, h + 0.01, 0]);
      sk.part('load', () => {
        for (const [ax, sgn] of [[0, 1], [0, -1], [1, 1], [1, -1], [2, 1], [2, -1]] as [number, number][]) {
          const e = [w, h, d], u = (ax + 1) % 3, v = (ax + 2) % 3;
          b.add(faced((s, t) => { const q = [0, 0, 0]; q[ax] = sgn * e[ax]; q[u] = (2 * s - 1) * e[u]; q[v] = (2 * t - 1) * e[v]; return o.clone().add(V(q[0], q[1], q[2])); },
            { nu: 2, nv: 2, region: A.get('crate'), color: mat.woodLight }, o), null, { crease: 1 });
        }
      });
    } else if (kind === 'glassR' || kind === 'glassL') {
      // Sektschale: Fuss, Stiel, Kelch (y des Knochens = Stiel) / champagne coupe: foot, stem, bowl (the bone's y = the stem)
      const bone = kind === 'glassR' ? 'propR' : 'propL', at = (y: number) => rig.point(bone, [0, y, 0]), up = rig.dir(bone, [0, 1, 0]), out = rig.dir(bone, [1, 0, 0]);
      sk.part(bone, () => {
        b.add(limb([at(-0.075), at(-0.06)], (d) => 0.045 * (1 - d / 0.02) + 0.006, { seg: 14, step: 0.005, region: A.get('blank'), out, color: mat.glass }), null, { crease: 0.6, gloss: 1 });
        b.add(limb([at(-0.065), at(0.075)], () => 0.0065, { seg: 8, step: 0.03, region: A.get('blank'), out, color: mat.glass }), null, { crease: 0.4, gloss: 1 });
        b.add(limb([at(0.07), at(0.16)], (d) => 0.012 + 0.058 * Math.pow(Math.min(1, d / 0.075), 0.55), { seg: 16, step: 0.008, region: A.get('blank'), out, color: mix(mat.glass, mat.white, 0.4) }), null, { crease: 0.8, gloss: 1 });
        // der Wein: eine Scheibe im Kelch / the wine: a disc inside the bowl
        b.add(faced((u, v) => at(0.142).add(out.clone().multiplyScalar(Math.cos(u * Math.PI * 2) * 0.062 * v)).add(new THREE.Vector3().crossVectors(up, out).multiplyScalar(Math.sin(u * Math.PI * 2) * 0.062 * v)), { nu: 14, nv: 1, region: A.get('blank'), closedU: true, color: mix(mat.gold, mat.paper, 0.45) }, at(0.0), [0.3, 0.7]), null, { crease: 0.3, gloss: 0.8 });
      });
    } else if (kind === 'stick') {
      // Gehstock: Knauf in der Faust, Stock nach unten / walking stick: knob in the fist, the stick downward
      const at = (y: number) => rig.point('propR', [0, y, 0]), out = rig.dir('propR', [1, 0, 0]);
      sk.part('propR', () => {
        b.add(limb([at(0.07), at(-1.36)], (d) => 0.02 - 0.006 * (d / 1.4), { seg: 8, step: 0.2, region: A.get('blank'), out, color: shade(mat.wood, 0.8), cap1: 0.01 }), null, { crease: 0.5 });
        b.add(limb([at(0.045), at(0.1)], (d) => 0.034 * Math.sqrt(Math.max(0.05, 1 - ((d - 0.028) / 0.03) ** 2)), { seg: 10, step: 0.008, region: A.get('blank'), out, color: C.brass400 }), null, { crease: 0.6, gloss: 0.7 });
      });
    } else if (kind === 'rifle') {
      // Gewehr in der Rechten: Kolben hinter der Hand, Lauf nach vorn (y), Bajonett / rifle in the right hand: stock behind the hand, barrel forward (y), bayonet
      const at = (y: number, z = 0) => rig.point('propR', [0, y, z]), out = rig.dir('propR', [0, 0, 1]);
      sk.part('propR', () => {
        b.add(limb([at(-0.62, -0.09), at(-0.3, -0.04), at(0.0), at(0.5)], (d, a) => (0.05 - 0.02 * smooth(0.0, 0.5, d) - 0.006 * smooth(0.6, 1.1, d)) * (0.5 + 0.5 * Math.abs(Math.cos(a))), { seg: 10, step: 0.06, region: A.get('blank'), out, color: shade(mat.wood, 0.85), cap0: 0.02, cap1: 0.02 }), null, { crease: 0.8 });
        b.add(limb([at(0.02, 0.022), at(1.25, 0.022)], () => 0.014, { seg: 8, step: 0.2, region: A.get('blank'), out, color: mat.metal, cap1: 0.01 }), null, { crease: 0.7, gloss: 0.4 });
        b.add(limb([at(1.25, 0.0), at(1.62, 0.0)], (d) => 0.011 * (1 - d / 0.4) + 0.002, { seg: 6, step: 0.1, region: A.get('blank'), out, color: mat.metalLight }), null, { crease: 0.6, gloss: 0.8 });
        b.add(limb([at(-0.02, -0.03), at(0.05, -0.085), at(0.13, -0.04)], () => 0.008, { seg: 6, step: 0.03, region: A.get('blank'), out, color: mat.metal }), null, { crease: 0.5 });
      });
    } else if (kind === 'quill') {
      // Gaensefeder: Kiel in den Fingern, Fahne nach hinten oben / quill: the shaft in the fingers, the vane up and back
      const at = (y: number, z = 0) => rig.point('propR', [0, y, z]), out = rig.dir('propR', [0, 0, 1]), side = rig.dir('propR', [1, 0, 0]), ax = rig.dir('propR', [0, 1, 0]);
      sk.part('propR', () => {
        b.add(limb([at(-0.2), at(0.12), at(0.62, 0.03)], (d) => 0.008 - 0.004 * (d / 0.85) + 0.002, { seg: 8, step: 0.05, region: A.get('blank'), out, color: mix(mat.paper, mat.sand, 0.3), cap0: 0.03 }), null, { crease: 0.4 });
        b.add(sheet((u, v) => at(0.16 + 0.48 * u, 0.03 * u * u).add(out.clone().multiplyScalar((v - 0.5) * 0.15 * Math.sin(Math.PI * Math.min(1, u * 1.15)) ** 0.6)).add(side.clone().multiplyScalar(0.012 * Math.sin(u * 5))).add(ax.clone().multiplyScalar(-0.05 * Math.abs(v - 0.5))),
          { nu: 14, nv: 6, region: A.get('blank'), thick: 0.004, color: mat.paper, backColor: shade(mat.paper, 0.8) }), null, { crease: 0.7 });
      });
    }
  }
}

// ---------- Figur / figure ----------

export type CivilPart = 'all' | 'body' | 'head' | 'lensA' | 'lensB' | 'lensC' | 'arm';
/**
 * Eine Person: part = 'all' (ein Modell, gemeinsamer Atlas), 'body' und 'head' (getrennt, der Kopf mit eigenem Atlas
 * und der Gesichtszeichnung mood). extra = weitere Requisiten.
 * One person: part = 'all' (one model, the shared atlas), 'body' and 'head' (separate, the head with an atlas of its own
 * and the face drawing mood). extra = further props.
 */
export function buildCivil(name: string, part: CivilPart = 'all', mood: Mood = 'neutral', extra: Person['props'] = []): THREE.BufferGeometry {
  const P0 = PEOPLE[name];
  if (!P0) throw new Error(`no civilian ${name}`);
  const P: Person = { ...P0, props: [...(P0.props ?? []), ...(extra ?? [])] };
  const hero = part === 'head' || part.startsWith('lens');
  const A = hero ? headLayout(name, mood) : layout(), rig = civilRig(P.build), HP = PROPS[P.build];
  const b = new UvBuilder(A.get('blank')), sk = new Skinner(b, rig);
  const H: Human = { b, sk, rig, P: HP };
  const k = P.bulk ?? 1, skin = P.face.skin, hem = HEMS[P.dress];
  if (part.startsWith('lens')) {
    // Brillenglaeser als eigenes Teil: Scheiben in den Fassungen mit der Spiegelung (in Blender ein- und ausgeblendet)
    // the spectacle lenses as a piece of their own: discs inside the rims with the reflection (shown and hidden in Blender)
    const F = headFrame(P), S = F.S, ey = (S.f.eyeY ?? 0.1) - 0.005, ex = S.f.eyeX ?? 0.36, r = 0.052 * F.k;
    sk.part('head', () => {
      for (const sd of [-1, 1]) {
        const q = S.surf(sd * ex, ey, 0.125), o = V(q[0], q[1], q[2]);
        b.add(faced((u, v) => o.clone().add(V(Math.cos(u * Math.PI * 2) * r * v, Math.sin(u * Math.PI * 2) * r * 0.94 * v, 0.004 * (1 - v * v))),
          { nu: 20, nv: 3, region: A.get(part), closedU: true, color: mat.white, st: (u, v) => [0.5 + sd * 0.5 * Math.cos(u * Math.PI * 2) * v, 0.5 - 0.5 * Math.sin(u * Math.PI * 2) * v] }, o.clone().add(V(0, 0, -1)), [0.3, 0.6]), null, { crease: 0, gloss: 0 });
      }
    });
  } else if (part === 'arm') {
    // nur der rechte Arm mit Hand und Requisiten (die schreibende Hand der Chronik) / the right arm only with hand and props (the chronicle's writing hand)
    const armK = 0.86 * (0.6 + 0.4 * k);
    sleeves(H, { region: A.get('sleeve'), cuff: A.get('blank'), color: () => P.top, cuffColor: mat.paper, bulk: armK, cuffLen: 0.06, only: 'R' });
    // (die linke Hand entsteht mit; die Pose WRITE haelt sie aus dem Bild) / (the left hand is built along; the pose WRITE keeps it out of frame)
    hands(H, { back: A.get('hand'), finger: A.get('finger'), color: skin });
    props(H, A, P);
  } else if (part !== 'head') {
    const rows = rowsFor(P, hem), child = P.build === 'child', woman = P.build === 'woman';
    const armK = (child ? 0.74 : woman ? 0.74 : 0.86) * (0.6 + 0.4 * k), legK = (child ? 0.78 : woman ? 0.86 : 0.92) * (0.7 + 0.3 * k);
    const U = HP.upperArm + 0.09 * armK;
    if (P.dress === 'shirt') {
      // Hemd in der Hose: Hosenbund als eigener Ring / shirt tucked in: the waistband as a ring of its own
      trunk(H, { region: A.get('shirt'), color: P.top, rows, beltY: -0.24, follow: 0.3, cols: lod() < 1 ? 28 : 44 });
      const waist: TrunkRow[] = [[-0.19, 0.29 * k, 0.186, -0.002, 2.5], [-0.3, 0.297 * k, 0.19, -0.004, 2.4], [-0.44, 0.3 * k, 0.19, -0.006, 2.3], [-0.56, 0.285 * k, 0.172, -0.008, 2.2]];
      trunk(H, { region: A.get('blank'), color: P.bottom, rows: waist, beltY: -0.26, follow: 0.75, cols: lod() < 1 ? 28 : 44 });
      sleeves(H, { region: A.get('sleeve'), cuff: A.get('blank'), color: (d) => (d < U + 0.04 ? P.top : skin), cuffColor: skin, bulk: armK, roll: U + 0.04, noCuff: true });
    } else if (P.dress === 'gown' || P.dress === 'frock' || P.dress === 'kidfrock') {
      const gown = P.dress === 'gown', kf = P.dress === 'kidfrock';
      trunk(H, { region: A.get(gown ? 'gown' : kf ? 'kid' : 'frock'), color: P.top, rows, beltY: -0.24, follow: 0.2, cols: lod() < 1 ? 28 : 44 });
      const wy = kf ? -0.3 : -0.22, w0: [number, number] = kf ? [0.262, 0.178] : [0.222, 0.16];
      skirt(H, A.get('skirt'), P.bottom, wy, kf ? -0.98 : gown ? -1.96 : -1.74, { w0, w1: kf ? [0.47, 0.42] : gown ? [0.6, 0.56] : [0.5, 0.45], folds: 12, ripple: kf ? 0.07 : 0.055, hipY: -0.5, apron: gown ? undefined : P.second });
      // Abendkleid: Puffaermel, lange Handschuhe; sonst lange Aermel / evening gown: puffed sleeves, long gloves; long sleeves otherwise
      if (gown) sleeves(H, { region: A.get('blank'), cuff: A.get('blank'), color: (d) => (d < 0.2 ? P.top : d < U - 0.06 ? skin : P.second), cuffColor: P.second, bulk: armK, roll: 0.2, noCuff: true });
      else sleeves(H, { region: A.get('sleeve'), cuff: A.get('blank'), color: () => P.top, cuffColor: kf ? P.second : shade(P.top, 0.8), bulk: armK });
    } else {
      const cell = P.dress === 'suit' ? 'suit' : P.dress === 'evening' ? 'evening' : P.dress === 'kid' ? 'kid' : 'coat';
      trunk(H, { region: A.get(cell), color: P.top, rows, beltY: -0.25, follow: 0.7, cols: lod() < 1 ? 28 : 44 });
      sleeves(H, { region: A.get('sleeve'), cuff: A.get('blank'), color: () => P.top, cuffColor: P.dress === 'evening' || P.dress === 'suit' ? mat.paper : shade(P.top, 0.8), bulk: armK, cuffLen: P.dress === 'evening' || P.dress === 'suit' ? 0.05 : 0.09 });
      if (P.dress === 'great') {
        // Koppel mit Schloss, Brotbeutel, Patronentaschen / belt with a buckle, haversack, ammunition pouches
        sk.part(sk.chain(['root', 'spine', 'chest'], 0.07), () => {
          const ang = (u: number) => 1.5 * Math.PI - u * 2 * Math.PI;
          b.add(sheet((u, v) => { const y = -0.2 - 0.075 * v, p = trunkPoint(rows, ang(u), y), r = Math.hypot(p.x, p.z) || 1; p.x += (p.x / r) * 0.012; p.z += (p.z / r) * 0.012; return p; }, { nu: 44, nv: 1, region: A.get('blank'), closedU: true, color: LEATHER, flip: true }), null, { crease: 1, gloss: 0.3 });
          for (const x of [-0.17, 0.17]) { const q = trunkPoint(rows, Math.acos(x / 0.3), -0.25); b.add(limb([V(q.x, -0.2, q.z + 0.03), V(q.x, -0.32, q.z + 0.035)], (_d, a) => ell(0.035, 0.06, a), { seg: 10, step: 0.03, region: A.get('blank'), out: V(0, 0, 1), color: shade(LEATHER, 0.9), cap0: 0.01, cap1: 0.015 }), null, { crease: 0.8 }); }
          b.add(limb([V(-0.36, -0.3, -0.06), V(-0.39, -0.56, -0.07)], (d, a) => ell(0.05, 0.11, a) * (0.8 + 0.2 * smooth(0, 0.1, d)), { seg: 12, step: 0.04, region: A.get('blank'), out: V(-1, 0, 0), color: P.second, cap0: 0.03, cap1: 0.04 }), null, { crease: 0.8 });
        });
      }
    }
    const long = P.dress !== 'great';
    legs(H, { trouser: A.get('trouser'), color: P.dress === 'gown' || P.dress === 'frock' || P.dress === 'kidfrock' ? (P.dress === 'kidfrock' ? mix(P.second, C.smoke400, 0.3) : shade(P.bottom, 0.6)) : P.bottom, long, bulk: legK, flare: 0 });
    boots(H, { shaft: A.get('shaft'), foot: A.get('foot'), color: P.dress === 'evening' ? shade(BLACK, 0.9) : BOOT, soleColor: shade(BOOT, 0.55), gloss: P.dress === 'evening' ? 0.6 : 0.3, height: long ? 0.1 : HP.shin - 0.075, size: woman ? 0.82 : child ? 0.86 : 1, sole: P.dress === 'shirt' || P.dress === 'great' ? 1.5 : 1 });
    hands(H, { back: A.get('hand'), finger: A.get('finger'), color: P.dress === 'gown' ? P.second : skin });
    // Kragen: Stehkragen am Mantel, Hemdkragen am Anzug / collar: a standing collar on the coat, a shirt collar on the suit
    if (P.dress !== 'gown' && P.dress !== 'shirt') {
      const cc = P.dress === 'suit' || P.dress === 'evening' ? mat.paper : P.dress === 'coat' ? P.second : shade(P.top, 0.85), nr = P.build === 'man' ? 1.2 : 1.0;
      sk.part('chest', () => b.add(limb([V(0, 0.34, -0.012), V(0, P.dress === 'coat' ? 0.44 : 0.415, -0.008)], (_d, a) => (ell(0.09, 0.098, a) + 0.004 + (P.dress === 'coat' ? 0.012 : 0)) * nr, { seg: 20, step: 0.02, region: A.get('blank'), out: V(0, 0, 1), color: cc, cap1: 0.008 }), null, { crease: 1 }));
    }
    props(H, A, P);
  }
  if (part === 'all' || part === 'head') buildHead(H, A, P, name);
  const F = headFrame(P), floor = floorY(HP);
  const crown = HEAD_Y0 + (HEAD_C[1] + HEAD_R[1] - HEAD_Y0) * F.k;
  const pal: Record<string, number[]> = {};
  for (const [key, c] of Object.entries({ top: P.top, bottom: P.bottom, hat: P.hatCol, second: P.second, skin: P.face.skin, hair: P.hair.colour })) pal[key] = [c.r, c.g, c.b];
  return finish(b, sk, hero ? civilHeadAtlas(name, mood) : CIVIL_ATLAS, hero ? 'head' : part === 'arm' ? 'elbowR' : 'root', { kind: 'civil', person: name, part, build: P.build, floor, height: crown - floor, palette: pal, eyes: [0, HEAD_Y0 + (HEAD_C[1] + HEAD_R[1] * (P.face.shape.eyeY ?? 0.1) - HEAD_Y0) * F.k, HEAD_R[2] * F.k] }, { voxel: 0.014, reach: 0.16 });
}

/** Winziges Modell, das nur einen weiteren Kopfatlas in den Export zieht (Mienen) / tiny model that only pulls a further head atlas into the export (expressions) */
export function civilFaceAtlas(name: string, mood: Mood): THREE.BufferGeometry {
  const A = headLayout(name, mood);
  const b = new UvBuilder(A.get('blank'));
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([0, 0, 0, 0.01, 0, 0, 0, 0.01, 0]), 3));
  b.add(g, mat.dark);
  const raw = b.build();
  const fill = raw.clone();
  fill.userData = { inked: { atlas: civilHeadAtlas(name, mood), creases: false }, inkSrc: raw, finishScale: 1 };
  return fill;
}

// ---------- Fahne / flag ----------

let FRIG: Rig | null = null;
/**
 * Schlichte Fahne der Verteilungskriege (keine Fraktionszeichen, keine Staatsflagge): Stange mit Fuss im Ursprung, Tuch
 * in zwei ungleichen Bahnen (oben zwei Drittel Farbe a, unten ein Drittel Farbe b: in Blender umgefaerbt), weht nach -x.
 * Stange 4,6 Einheiten.
 * A plain flag of the distribution wars (no faction devices, no national flag): a pole with its foot at the origin,
 * cloth in two unequal bands (the upper two thirds colour a, the lower third colour b: recoloured in Blender), flying
 * towards -x. Pole 4.6 units.
 */
export function buildFlag(): THREE.BufferGeometry {
  const A = layout();
  const rig = (FRIG ??= new Rig().add({ name: 'pole', parent: null, offset: [0, 0, 0], kind: 'free' }).mark('top', 'pole', [0, 4.6, 0]).mark('grip', 'pole', [0, 1.9, 0]));
  const b = new UvBuilder(A.get('blank')), sk = new Skinner(b, rig);
  const top = 4.6, fw = 2.3, fh = 1.5, ca = mat.red, cb = mat.paper;
  sk.part('pole', () => {
    b.add(limb([V(0, 0, 0), V(0, top, 0)], () => 0.028, { seg: 8, step: 0.4, region: A.get('blank'), out: V(0, 0, 1), color: shade(mat.wood, 0.8) }), null, { crease: 0.6 });
    b.add(limb([V(0, top - 0.02, 0), V(0, top + 0.2, 0)], (d) => 0.05 * Math.sqrt(Math.max(0.04, 1 - ((d - 0.11) / 0.11) ** 2)), { seg: 10, step: 0.03, region: A.get('blank'), out: V(1, 0, 0), color: C.brass400 }), null, { crease: 0.6, gloss: 0.6 });
  });
  sk.part((p) => [0, 1, Math.pow(smooth(0.0, fw, -p.x), 0.8)], () => {
    // ausgefranstes Ende: der Rand springt je Bahn / frayed fly: the edge jumps per band
    // zwei einseitige Flaechen (jede mit ihren Bahnen): eine Platte mit Dicke faerbt ihre Rueckseite einfarbig
    // two one-sided faces (each with its bands): a sheet with thickness colours its back in one colour
    for (const side of [1, -1]) {
      b.add(sheet((u, v) => V(-0.03 - fw * u * (1 - 0.05 * Math.sin(v * 23) * u), top - 0.1 - fh * v - 0.1 * u * u, 0.05 * Math.sin(u * 7) * u + side * 0.006), { nu: 32, nv: 21, region: A.get('flag'), flip: side < 0, colorAt: (_u, v) => (v > 0.66 ? cb : ca) }), null, { crease: 0.6 });
    }
  });
  return finish(b, sk, CIVIL_ATLAS, 'pole', { kind: 'civil', part: 'flag', floor: 0, height: top, palette: { a: [ca.r, ca.g, ca.b], b: [cb.r, cb.g, cb.b] } }, { voxel: 0.03, reach: 0.1 });
}

// ---------- Verzeichnis / directory ----------

/** Feinheit der Figuren in der Menge / fineness of the figures in a crowd */
const CROWD = 0.5;

/** Modelle fuer export-models.ts (ueber figures.ts) / models for export-models.ts (through figures.ts) */
export const CIVIL_FIGURES: Record<string, () => THREE.BufferGeometry> = {};
for (const name of Object.keys(PEOPLE).filter((n) => !PEOPLE[n].closeup)) {
  CIVIL_FIGURES[`fig_civil_${name}`] = () => buildCivil(name);
  CIVIL_FIGURES[`fig_civil_${name}_c`] = () => withLod(CROWD, () => buildCivil(name));
}
// Varianten mit Requisiten / variants with props
CIVIL_FIGURES.fig_civil_banker_glass = () => buildCivil('banker', 'all', 'neutral', ['glassR']);
CIVIL_FIGURES.fig_civil_gent_glass = () => buildCivil('gent', 'all', 'neutral', ['glassR']);
CIVIL_FIGURES.fig_civil_lady_glass = () => buildCivil('lady', 'all', 'neutral', ['glassL']);
CIVIL_FIGURES.fig_civil_oldman_stick = () => buildCivil('oldman', 'all', 'neutral', ['stick']);
CIVIL_FIGURES.fig_civil_oldman_stick_c = () => withLod(CROWD, () => buildCivil('oldman', 'all', 'neutral', ['stick']));
CIVIL_FIGURES.fig_civil_soldier_rifle = () => buildCivil('soldier', 'all', 'neutral', ['rifle']);
CIVIL_FIGURES.fig_civil_soldier_rifle_c = () => withLod(CROWD, () => buildCivil('soldier', 'all', 'neutral', ['rifle']));
CIVIL_FIGURES.fig_civil_scribe = () => buildCivil('clerk', 'arm', 'neutral', ['quill']);
// Akt III: dieselbe Hand ohne Feder (setzt die Spielfiguren auf die Karte) / act III: the same hand without the quill (sets the pieces on the map)
CIVIL_FIGURES.fig_civil_hand = () => buildCivil('clerk', 'arm', 'neutral', []);
for (const l of ['lensA', 'lensB', 'lensC'] as CivilPart[]) CIVIL_FIGURES[`fig_civil_banker_${l}`] = () => buildCivil('banker', l);
CIVIL_FIGURES.fig_civil_flag = () => buildFlag();
// Nahaufnahmen: Koerper und Kopf getrennt, weitere Mienen / close-ups: body and head separate, further expressions
for (const [name, moods] of [['banker', ['wide', 'widehalf', 'blink']], ['boy', ['blink', 'up']], ['shepherd', ['up', 'star', 'flare', 'blink']]] as [string, Mood[]][]) {
  if (!PEOPLE[name].closeup) CIVIL_FIGURES[`fig_civil_${name}_body`] = () => buildCivil(name, 'body');
  CIVIL_FIGURES[`fig_civil_${name}_head`] = () => buildCivil(name, 'head');
  for (const m of moods) CIVIL_FIGURES[`figatlas_civil_${name}_${m}`] = () => civilFaceAtlas(name, m);
}
// Stufe D1: Kopf des Hirten je Miene als eigenes Teil (hart umgeschaltet) / stage D1: the shepherd's head per expression as a piece of its own (switched hard)
for (const m of ['up', 'star', 'flare', 'blink'] as Mood[]) CIVIL_FIGURES[`fig_civil_shepherd_head_${m}`] = () => buildCivil('shepherd', 'head', m);
