/**
 * Nur Filmexport (Anime-Schnitt, Stufe D1): der Android von NEXUS als Filmfigur fuer die Nahaufnahme (D07). Wie der
 * Android des Spiels (beings.ts: kantige helle Platten auf dunklen Gelenkkugeln, Visierkopf, Sechseckfelder, cyanes
 * Leuchten, Energierucksack), aber in Heldenfeinheit: Helm mit Visier und einem Auge (eigenes Teil, damit es in Blender
 * aufleuchten kann), Ohrscheiben mit Leuchtring, gegliederter Hals mit Kabeln, Brustpanzer mit Sechseckkern, Bauch aus
 * Ringen, Schulter-, Ellbogen- und Kniekugeln, Plattenarme, Haende aus Gliedern, Panzerfuesse, Rucksack mit
 * Kuehlrippen. Farben: Eis-Weiss und Stahl der NEXUS, Tinte fuer Gelenke, Cyan fuer Licht.
 * Film export only (anime cut, stage D1): the NEXUS android as a film figure for the close shot (D07). Like the game's
 * android (beings.ts: angular light plates on dark joint balls, visor head, hexagon panels, cyan glow, power pack) but
 * at hero fineness: helmet with a visor and one eye (a piece of its own so it can light up in Blender), ear discs with
 * a glowing ring, segmented neck with cables, chest armour with a hexagon core, a belly of rings, shoulder, elbow and
 * knee balls, plated arms, jointed hands, armoured feet, a backpack with cooling fins. Colours: the NEXUS ice white and
 * steel, ink for the joints, cyan for light.
 */
import * as THREE from 'three';
import { semantic } from '../../../src/design/tokens';
import { col, mix, shade } from '../../../src/render/models/kit';
import { look, mat } from '../../../src/render/models/look';
import { atlasDef, defineAtlas, hasAtlas, rrect, spline, type Cell, type Pen, type Pt } from '../../../src/render/models/inked/atlas';
import { sheet } from '../../../src/render/models/inked/leaderKit';
import { lineScale } from '../../../src/render/models/inked/leaderPaint';
import { UvBuilder, type AtlasLayout } from '../../../src/render/models/inked/uvkit';
import { ell, limb, Skinner, type Rig } from './figureKit';
import { arms, boots, floorY, hands, HERO, humanRig, legs, trunk, trunkPoint, type Human, type HumanProp, type TrunkRow } from './figureHuman';
import { finish } from './figureKorvat';
import { paintBootFootBase, paintBootShaftBase, plate, pouch, rod } from './figureLead';

const Lk = look('nexus');
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
/** Platten: dunkler Stahl der NEXUS, Kanten und Zierteile in Eis-Weiss / plates: dark NEXUS steel, edges and trims in ice white */
const ICE = mix(mix(Lk.primary, mat.ink, 0.55), Lk.secondary, 0.18);
const ICE_SH = mix(Lk.primary, mat.ink, 0.6);
const STEEL = mix(Lk.secondary, mat.paper, 0.2);
const JOINT = mix(mat.ink, mat.darkMid, 0.5);
const GLOW = col(semantic.caveGlowTeal);
const CYAN = mix(Lk.primary, mat.white, 0.1);
const VISOR = mix(mat.ink, Lk.primary, 0.25);
export const NEXUS_ATLAS = 'fig-nexus';

/** schlank, etwas groesser als ein Mensch / slender, a little taller than a human */
const P: HumanProp = { ...HERO, hipX: 0.14, thigh: 0.8, shin: 0.72, shoulder: [0.33, 0.225, -0.012], upperArm: 0.52, foreArm: 0.46, hand: 1.0 };
export const FLOOR = floorY(P);
const HEM = -0.6;
const ROWS: TrunkRow[] = [
  [0.365, 0.11, 0.1, -0.012, 2.4], [0.33, 0.21, 0.13, -0.012, 3], [0.29, 0.31, 0.155, -0.012, 3.4], [0.22, 0.345, 0.18, -0.01, 3.6], [0.08, 0.33, 0.19, -0.006, 3.4],
  [-0.06, 0.24, 0.15, -0.004, 2.8], [-0.2, 0.22, 0.14, -0.002, 2.8], [-0.32, 0.25, 0.15, -0.004, 3.0], [-0.45, 0.27, 0.16, -0.008, 3.2], [HEM, 0.26, 0.16, -0.01, 3.2],
];
const HEAD_C = V(0, 0.71, 0.02), HEAD_R = V(0.19, 0.175, 0.165);

// ---------- Zeichnung / drawing ----------

/** Plattenfuge: dunkle Linie mit hellem Saum (Licht von oben) / plate joint: a dark line with a light fringe (light from above) */
function seam(p: Pen, pts: Pt[], lw: (n: number) => number): void {
  p.line(pts, lw(1.5), { taper: 0.05, wobble: 0.15 });
  p.mark(pts.map((q): Pt => [q[0], q[1] + lw(1.6)]), lw(1.1), mat.white, 0.45, { taper: 0.05 });
}
/** Rumpf: Brustpanzer, Sechseckkern (ausgespart, eigenes Teil leuchtet), Bauchringe, Rueckenplatte / trunk */
function paintTorso(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.3), cx = W / 2, ty = (y: number) => ((0.365 - y) / (0.365 - HEM)) * H;
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.04, 0.9);
  // Brustplatten links und rechts, Mittelsteg / chest plates left and right, centre bar
  for (const s of [-1, 1]) {
    const pl: Pt[] = [[cx + s * W * 0.015, ty(0.32)], [cx + s * W * 0.16, ty(0.33)], [cx + s * W * 0.2, ty(0.1)], [cx + s * W * 0.1, ty(-0.02)], [cx + s * W * 0.015, ty(0.0)]];
    p.shade(pl.map((q): Pt => [q[0] + s * 3, q[1] + 5]), 0.82, 0.9);
    seam(p, [...pl, pl[0]], lw);
  }
  // Bauchringe / belly rings
  for (const y of [-0.08, -0.15, -0.22, -0.29]) { p.fill([[0, ty(y)], [W, ty(y)], [W, ty(y) + 10], [0, ty(y) + 10]], JOINT, 0.9); seam(p, [[0, ty(y) - 1], [W, ty(y) - 1]], lw); }
  // Becken: zwei Hueftplatten / pelvis: two hip plates
  for (const s of [-1, 1]) { const q: Pt[] = [[cx + s * 8, ty(-0.36)], [cx + s * W * 0.2, ty(-0.36)], [cx + s * W * 0.18, ty(-0.56)], [cx + s * 10, ty(-0.5)]]; seam(p, [...q, q[0]], lw); }
  // Ruecken: Plattenraster, Sechseckfelder an den Flanken (Kennzeichen des Androiden) / back: plate grid, hexagon panels on the flanks
  for (const x of [0.06, 0.18, 0.82, 0.94]) seam(p, [[W * x, ty(0.3)], [W * x, ty(-0.02)]], lw);
  for (const x of [0.3, 0.7]) {
    const c: Pt = [W * x, ty(0.12)], r = W * 0.03;
    const hex: Pt[] = [0, 1, 2, 3, 4, 5].map((i): Pt => [c[0] + Math.cos(i * Math.PI / 3) * r, c[1] + Math.sin(i * Math.PI / 3) * r]);
    p.fill(hex, STEEL);
    p.line([...hex, hex[0]], lw(1.3), { closed: true });
  }
  // Seriennummer als kurze Balken (keine Schrift) / serial number as short bars (no lettering)
  for (let i = 0; i < 6; i++) p.fill([[W * 0.08 + i * 5, ty(0.24)], [W * 0.08 + i * 5 + 3, ty(0.24)], [W * 0.08 + i * 5 + 3, ty(0.24) + (i % 2 ? 8 : 13)], [W * 0.08 + i * 5, ty(0.24) + (i % 2 ? 8 : 13)]], STEEL);
}
/** Armplatten: laengs zwei Platten mit Fuge, Stahlband / arm plates */
function paintArm(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.1);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.06, 0.84);
  for (const y of [0.22, 0.78]) seam(p, [[2, H * y], [W - 2, H * y]], lw);
  for (const x of [0.42, 0.5]) p.fill([[W * x, 0], [W * x + 6, 0], [W * x + 6, H], [W * x, H]], JOINT, 0.9);
  p.fill([[W * 0.8, H * 0.3], [W * 0.92, H * 0.3], [W * 0.92, H * 0.7], [W * 0.8, H * 0.7]], STEEL);
  limbDetail(p, lw);
}
/**
 * Zeichnung auf Arm- und Beinplatten (D07, Nahaufnahme): Schattenband fuer die Rundung, Wartungsklappe mit Fuge,
 * Lueftungsschlitze, ein Kabelkanal mit zwei Adern, eine kurze Leuchtleiste und Nieten an den Plattenecken.
 * Drawing on arm and leg plates (D07, close shot): a shade band for the roundness, a service hatch with its joint,
 * vent slots, a cable duct with two strands, a short light bar and rivets at the plate corners.
 */
function limbDetail(p: Pen, lw: (n: number) => number): void {
  const W = p.w, H = p.h;
  p.shade([[W * 0.0, 0], [W * 0.14, 0], [W * 0.14, H], [W * 0.0, H]], 0.8, 0.9);
  p.shade([[W * 0.58, 0], [W * 0.66, 0], [W * 0.66, H], [W * 0.58, H]], 0.88, 0.9);
  // Wartungsklappe / service hatch
  const hx: Pt[] = [[W * 0.17, H * 0.34], [W * 0.36, H * 0.34], [W * 0.38, H * 0.42], [W * 0.38, H * 0.66], [W * 0.17, H * 0.66]];
  seam(p, [...hx, hx[0]], lw);
  for (let i = 0; i < 4; i++) { const y = H * (0.4 + i * 0.055); p.fill([[W * 0.2, y], [W * 0.33, y], [W * 0.33, y + 3], [W * 0.2, y + 3]], JOINT, 0.9); }
  // Kabelkanal mit zwei Adern / cable duct with two strands
  p.fill([[W * 0.7, 0], [W * 0.76, 0], [W * 0.76, H * 0.26], [W * 0.7, H * 0.26]], JOINT, 0.92);
  p.fill([[W * 0.7, H * 0.74], [W * 0.76, H * 0.74], [W * 0.76, H], [W * 0.7, H]], JOINT, 0.92);
  for (const x of [0.715, 0.745]) p.mark([[W * x, 2], [W * x, H * 0.25]], lw(0.9), mat.white, 0.35);
  // Leuchtleiste / light bar
  p.fill([[W * 0.865, H * 0.12], [W * 0.895, H * 0.12], [W * 0.895, H * 0.24], [W * 0.865, H * 0.24]], GLOW);
  p.line([[W * 0.855, H * 0.11], [W * 0.905, H * 0.11], [W * 0.905, H * 0.25], [W * 0.855, H * 0.25], [W * 0.855, H * 0.11]], lw(1.1), { closed: true });
  // Nieten / rivets
  for (const [x, y] of [[0.17, 0.27], [0.36, 0.27], [0.17, 0.73], [0.36, 0.73], [0.62, 0.27], [0.62, 0.73], [0.96, 0.27], [0.96, 0.73]] as Pt[]) {
    p.fill([[W * x - 2.5, H * y - 2.5], [W * x + 2.5, H * y - 2.5], [W * x + 2.5, H * y + 2.5], [W * x - 2.5, H * y + 2.5]], JOINT, 0.85);
  }
}
function paintHead(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.0);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.08, 0.86);
  // Helmfugen rundum, Scheitelkamm / helmet seams all round, crown ridge
  for (const y of [0.3, 0.62]) seam(p, [[0, H * y], [W, H * y]], lw);
  for (const x of [0.25, 0.75]) seam(p, [[W * x, 0], [W * x, H * 0.3]], lw);
  p.fill(rrect(W * 0.47, 0, W * 0.06, H * 0.3, 4), STEEL);
}
/** Visier: dunkles Glas mit zwei schmalen Glanzstreifen / visor: dark glass with two narrow gloss streaks */
function paintVisor(p: Pen): void {
  const W = p.w, H = p.h;
  p.fill([[0, 0], [W, 0], [W, H], [0, H]], VISOR);
  for (const [x, w] of [[0.18, 0.06], [0.28, 0.02]] as [number, number][]) p.fill([[W * (x + 0.06), 0], [W * (x + 0.06 + w), 0], [W * (x + w), H], [W * x, H]], mat.white, 0.22);
}
function paintFinger(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.1);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.0, 0.8);
  for (const x of [0.36, 0.68]) p.fill([[W * x, 0], [W * x + 3, 0], [W * x + 3, H], [W * x, H]], JOINT);
  p.line([[W * 0.95, 0], [W * 0.95, H]], lw(1));
}
function paintPalm(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.2);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.05, 0.85);
  seam(p, [[W * 0.2, H * 0.3], [W * 0.8, H * 0.3]], lw);
  for (const x of [0.3, 0.5, 0.7]) p.fill([[W * x - 3, H * 0.75], [W * x + 3, H * 0.75], [W * x + 3, H * 0.95], [W * x - 3, H * 0.95]], JOINT);
}
function paintLeg(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.4);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.05, 0.85);
  for (const y of [0.25, 0.75]) seam(p, [[2, H * y], [W - 2, H * y]], lw);
  seam(p, [[W * 0.5, 0], [W * 0.5, H]], lw);
  p.fill([[W * 0.68, H * 0.4], [W * 0.82, H * 0.4], [W * 0.82, H * 0.6], [W * 0.68, H * 0.6]], STEEL);
  limbDetail(p, lw);
}
function paintPack(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.3);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.05, 0.8);
  for (let i = 0; i < 7; i++) { const y = H * (0.15 + i * 0.1); p.fill([[W * 0.1, y], [W * 0.9, y], [W * 0.9, y + 4], [W * 0.1, y + 4]], JOINT); }
  seam(p, [[3, 3], [W - 3, 3], [W - 3, H - 3], [3, H - 3], [3, 3]], lw);
}
function cells(): Cell[] {
  return [
    { name: 'torso', w: 416, h: 288, paint: paintTorso },
    { name: 'arm', w: 224, h: 112, paint: paintArm },
    { name: 'leg', w: 224, h: 128, paint: paintLeg },
    { name: 'head', w: 256, h: 192, paint: paintHead },
    { name: 'visor', w: 192, h: 64, paint: paintVisor },
    { name: 'palm', w: 80, h: 96, paint: paintPalm },
    { name: 'finger', w: 64, h: 32, paint: paintFinger },
    { name: 'shaft', w: 128, h: 80, paint: (p) => paintBootShaftBase(p, { shine: 0.5 }) },
    { name: 'foot', w: 128, h: 80, paint: (p) => paintBootFootBase(p, { shine: 0.6 }) },
    { name: 'pack', w: 128, h: 160, paint: paintPack },
  ];
}
function layout(): AtlasLayout {
  if (!hasAtlas(NEXUS_ATLAS)) defineAtlas(NEXUS_ATLAS, cells(), { hero: true });
  return atlasDef(NEXUS_ATLAS).layout;
}

// ---------- Aufbau / build ----------

const SIDES: [string, 1 | -1][] = [['L', 1], ['R', -1]];
function ball(b: UvBuilder, A: AtlasLayout, c: THREE.Vector3, r: number, color = JOINT): void {
  b.add(sheet((u, v) => { const th = u * 2 * Math.PI, ph = v * Math.PI; return V(c.x + r * Math.sin(ph) * Math.cos(th), c.y + r * Math.cos(ph), c.z + r * Math.sin(ph) * Math.sin(th)); },
    { nu: 18, nv: 10, region: A.get('blank'), closedU: true, color, flip: true }), null, { crease: 0.2, gloss: 0.6 });
}
const headAt = (x: number, y: number, z: number) => V(HEAD_C.x + x * HEAD_R.x, HEAD_C.y + y * HEAD_R.y, HEAD_C.z + z * HEAD_R.z);

function body(H: Human, A: AtlasLayout): void {
  const { b, sk, rig } = H;
  const spine = sk.chain(['root', 'spine', 'chest'], 0.05);
  trunk(H, { region: A.get('torso'), color: ICE, rows: ROWS, beltY: -0.33, follow: 0.6 });
  // Sechseckkern auf der Brust (Leuchtfarbe) mit Stahlrahmen / hexagon core on the chest (glow colour) with a steel frame
  sk.part(spine, () => {
    const q = trunkPoint(ROWS, Math.PI / 2, 0.16);
    for (const [r, z, c] of [[0.07, 0.016, STEEL], [0.045, 0.026, GLOW]] as [number, number, THREE.Color][]) {
      b.add(sheet((u, v) => { const a = Math.round(u * 6) / 6 * 2 * Math.PI + Math.PI / 6, rr = r * v; return V(q.x + Math.cos(a) * rr, q.y + Math.sin(a) * rr, q.z + z * (1 - 0.3 * v * v)); },
        { nu: 6, nv: 2, region: A.get('blank'), closedU: true, color: c }), null, { crease: 1, gloss: 0.6 });
    }
    // Brustpanzer: zwei gewoelbte Platten ueber dem Rumpf, Bauchsegmente als Ringe mit Luecken / chest armour: two curved plates over the trunk, belly segments as rings with gaps
    for (const sd of [-1, 1]) {
      const c = V(sd * 0.15, 0.2, 0.17), n = V(sd * 0.35, 0.15, 1).normalize();
      b.add(plate(c, n, V(0, 1, 0), 0.3, 0.32, 0.22, { region: A.get('arm'), back: A.get('blank'), color: STEEL, thick: 0.024, bulge: 0.03 }), null, { crease: 1, gloss: 0.6 });
    }
    for (const [y, r] of [[-0.02, 0.215], [-0.1, 0.2], [-0.18, 0.19], [-0.26, 0.2]] as [number, number][]) {
      b.add(limb([V(0, y + 0.03, -0.004), V(0, y - 0.03, -0.004)], (_d, a) => ell(r * 1.02, r * 0.72, a), { seg: 24, step: 0.03, region: A.get('blank'), out: V(0, 0, 1), color: ICE, cap0: 0.006, cap1: 0.006 }), null, { crease: 1, gloss: 0.5 });
    }
    // Rucksack mit Kuehlrippen und Leuchtleisten / backpack with cooling fins and light bars
    b.add(pouch(V(0, 0.3, -0.21), V(0, -0.08, -0.22), 0.36, 0.1, V(0, 0, -1), A.get('pack'), STEEL), null, { crease: 1, gloss: 0.4 });
    for (const y of [0.2, 0.1, 0.0]) b.add(rod(V(-0.13, y, -0.33), V(0.13, y, -0.33), 0.008, A.get('blank'), GLOW, { seg: 6, step: 0.05 }), null, { crease: 0.6 });
  });
  // Hals: drei Ringe und zwei Kabel / neck: three rings and two cables
  sk.part(sk.chain(['chest', 'neck', 'head'], [0.04, 0.04, 0.04]), () => {
    b.add(limb([V(0, 0.36, -0.005), V(0, 0.56, 0.0)], (d, a) => ell(0.07, 0.076, a) * (1 - 0.12 * Math.sin(Math.PI * d / 0.2)), { seg: 18, step: 0.02, region: A.get('blank'), out: V(0, 0, 1), color: JOINT, cap0: 0.004, cap1: 0.004 }), null, { crease: 0.6, gloss: 0.5 });
    for (const s of [-1, 1]) b.add(limb([V(s * 0.06, 0.36, -0.04), V(s * 0.07, 0.45, -0.03), V(s * 0.05, 0.55, -0.02)], () => 0.012, { seg: 8, step: 0.02, region: A.get('blank'), out: V(s, 0, 0), color: JOINT }), null, { crease: 0.5 });
    // dicke Kabel vom Rucksack in den Hinterkopf / thick cables from the backpack into the back of the head
    for (const s of [-1, 1]) b.add(limb([V(s * 0.09, 0.28, -0.3), V(s * 0.11, 0.42, -0.26), V(s * 0.08, 0.58, -0.17), V(s * 0.05, 0.64, -0.13)], () => 0.018, { seg: 10, step: 0.02, region: A.get('blank'), out: V(s, 0, 0), color: JOINT }), null, { crease: 0.5, gloss: 0.4 });
  });
  // Leuchtfugen: Mittelsteg der Brust, Bauchkanten / glowing seams: the chest's centre bar, belly edges
  sk.part(spine, () => {
    b.add(rod(V(0, 0.33, 0.205), V(0, 0.03, 0.215), 0.007, A.get('blank'), GLOW, { seg: 6, step: 0.03 }), null, { crease: 0.3 });
    for (const sd of [-1, 1]) b.add(limb([V(sd * 0.05, 0.03, 0.215), V(sd * 0.17, 0.07, 0.19), V(sd * 0.27, 0.15, 0.13)], () => 0.006, { seg: 6, step: 0.02, region: A.get('blank'), out: V(0, 0, 1), color: GLOW }), null, { crease: 0.3 });
  });
  // Schulterkugeln, Ellbogenkugeln, Schulterplatten / shoulder balls, elbow balls, shoulder plates
  for (const [S, s] of SIDES) {
    sk.part(`clav${S}`, () => ball(b, A, rig.head(`arm${S}`), 0.085));
    sk.part(`arm${S}`, () => {
      const c = rig.point(`arm${S}`, [s * 0.06, 0.03, 0]), n = rig.dir(`arm${S}`, [s, 0.6, 0]), up = rig.dir(`arm${S}`, [0, 0, 1]);
      b.add(plate(c, n, up, 0.32, 0.3, 0.14, { region: A.get('arm'), back: A.get('blank'), color: STEEL, thick: 0.024, bulge: 0.05 }), null, { crease: 1, gloss: 0.6 });
    });
    sk.part(`elbow${S}`, () => ball(b, A, rig.head(`elbow${S}`), 0.068));
    sk.part(`knee${S}`, () => ball(b, A, rig.head(`knee${S}`), 0.09));
    sk.part(`knee${S}`, () => {
      const c = rig.point(`knee${S}`, [0, -0.02, 0.1]), n = rig.dir(`knee${S}`, [0, 0.1, 1]), up = rig.dir(`knee${S}`, [0, 1, 0]);
      b.add(plate(c, n, up, 0.18, 0.2, 0.1, { region: A.get('leg'), back: A.get('blank'), color: STEEL, thick: 0.02, bulge: 0.02, point: 0.2 }), null, { crease: 1, gloss: 0.5 });
      // Schienbeinplatte mit Leuchtfuge / shin plate with a glowing seam
      const c2 = rig.point(`knee${S}`, [0, -0.3, 0.085]), n2 = rig.dir(`knee${S}`, [0, 0.05, 1]);
      b.add(plate(c2, n2, up, 0.15, 0.36, 0.09, { region: A.get('leg'), back: A.get('blank'), color: STEEL, thick: 0.018, bulge: 0.015, point: 0.35 }), null, { crease: 1, gloss: 0.5 });
      b.add(rod(rig.point(`knee${S}`, [0, -0.15, 0.108]), rig.point(`knee${S}`, [0, -0.44, 0.1]), 0.006, A.get('blank'), GLOW, { seg: 6, step: 0.04 }), null, { crease: 0.3 });
      // Scharnierkappen aussen am Knie / hinge caps on the outside of the knee
      const kc = rig.point(`knee${S}`, [s * 0.085, 0, 0]);
      b.add(limb([kc.clone().addScaledVector(rig.dir(`knee${S}`, [s, 0, 0]), -0.01), kc.clone().addScaledVector(rig.dir(`knee${S}`, [s, 0, 0]), 0.03)], (_d, a) => ell(0.06, 0.06, a),
        { seg: 16, step: 0.02, region: A.get('blank'), out: rig.dir(`knee${S}`, [0, 0, 1]), color: STEEL, cap0: 0.01, cap1: 0.06 }), null, { crease: 1, gloss: 0.5 });
    });
    // Kolben: Oberarm hinten, Oberschenkel aussen; Leuchtfugen am Unterarm / pistons: upper arm at the back, thigh outside; glowing seams on the forearm
    sk.part(`arm${S}`, () => {
      const a0 = rig.point(`arm${S}`, [0, -0.08, -0.075]), a1 = rig.point(`arm${S}`, [0, -0.3, -0.07]), a2 = rig.point(`arm${S}`, [0, -0.44, -0.06]);
      b.add(rod(a0, a1, 0.022, A.get('blank'), STEEL, { seg: 10, step: 0.05, cap0: 0.01, cap1: 0.01 }), null, { crease: 1, gloss: 0.6 });
      b.add(rod(a1, a2, 0.011, A.get('blank'), JOINT, { seg: 8, step: 0.04 }), null, { crease: 0.8, gloss: 0.8 });
    });
    sk.part(`elbow${S}`, () => {
      b.add(rod(rig.point(`elbow${S}`, [s * 0.052, -0.06, 0.01]), rig.point(`elbow${S}`, [s * 0.045, -0.34, 0.01]), 0.006, A.get('blank'), GLOW, { seg: 6, step: 0.04 }), null, { crease: 0.3 });
      const ec = rig.point(`elbow${S}`, [s * 0.07, 0, 0]);
      b.add(limb([ec, ec.clone().addScaledVector(rig.dir(`elbow${S}`, [s, 0, 0]), 0.025)], (_d, a) => ell(0.045, 0.045, a), { seg: 14, step: 0.02, region: A.get('blank'), out: rig.dir(`elbow${S}`, [0, 0, 1]), color: STEEL, cap1: 0.045 }), null, { crease: 1, gloss: 0.5 });
    });
    sk.part(`leg${S}`, () => {
      const l0 = rig.point(`leg${S}`, [s * 0.12, -0.1, -0.01]), l1 = rig.point(`leg${S}`, [s * 0.11, -0.45, -0.01]), l2 = rig.point(`leg${S}`, [s * 0.1, -0.66, -0.01]);
      b.add(rod(l0, l1, 0.026, A.get('blank'), STEEL, { seg: 10, step: 0.05, cap0: 0.012, cap1: 0.012 }), null, { crease: 1, gloss: 0.6 });
      b.add(rod(l1, l2, 0.013, A.get('blank'), JOINT, { seg: 8, step: 0.04 }), null, { crease: 0.8, gloss: 0.8 });
      b.add(rod(rig.point(`leg${S}`, [0, -0.12, 0.115]), rig.point(`leg${S}`, [0, -0.5, 0.1]), 0.006, A.get('blank'), GLOW, { seg: 6, step: 0.04 }), null, { crease: 0.3 });
    });
  }
  arms(H, { sleeve: A.get('arm'), cuff: A.get('blank'), color: ICE, cuffColor: STEEL, bulk: 0.9, cuffLen: 0.1, cuffGrow: 0.016 });
  hands(H, { back: A.get('palm'), finger: A.get('finger'), color: ICE_SH });
  legs(H, { trouser: A.get('leg'), color: ICE, flare: 0.0, bulk: 0.84 });
  boots(H, { shaft: A.get('shaft'), foot: A.get('foot'), color: ICE, soleColor: JOINT, gloss: 0.5, height: 0.56, size: 1.0, sole: 1.4 });
}

/** Superellipse der Kopfkiste (n ~ 4.4: ein Kasten mit runden Kanten) / superellipse of the head box (a box with round edges) */
const SE = 0.45, SN = 2 / SE;
const sgnPow = (x: number, e: number) => Math.sign(x) * Math.pow(Math.abs(x), e);
/** Vorderflaeche der Kopfkiste bei (x, y) in Kopfeinheiten (-1..1) / the head box's front at (x, y) in head units */
const frontZ = (x: number, y: number) => Math.pow(Math.max(0, 1 - Math.pow(Math.abs(x), SN) - Math.pow(Math.abs(y), SN)), 1 / SN);
/** Front der verjuengten Kiste (wie im Kopfnetz) / front of the tapered box (as in the head mesh) */
const surfZ = (x: number, y: number) => { const k = 1 - 0.08 * Math.max(0, -y); return k * 0.92 * frontZ(x / k, y); };
const SCREEN = { x0: -0.74, x1: 0.74, y0: -0.6, y1: 0.42 };

/**
 * Kopf wie KERN-0 im Portraet: Kasten mit runden Kanten aus Stahl, vorn ein dunkler Bildschirm in einem Rahmen, darueber
 * drei Sechseckleuchten, seitlich Ohrmodule mit Leuchtring, zwei Antennen mit Leuchtkugeln, Kinnplatte. Augen und Mund
 * auf dem Bildschirm sind ein eigenes Teil (leuchten in Blender auf).
 * head like KERN-0 in the portrait: a steel box with round edges, a dark screen in a frame at the front, three hexagon
 * lights above it, ear modules with a glowing ring at the sides, two antennas with glowing balls, a chin plate. Eyes and
 * mouth on the screen are a piece of their own (light up in Blender).
 */
function head(H: Human, A: AtlasLayout): void {
  const { b, sk } = H;
  sk.part('head', () => {
    b.add(sheet((u, v) => {
      const th = u * 2 * Math.PI, ph = v * Math.PI;
      const cx = sgnPow(Math.sin(ph) * Math.cos(th), SE), cy = sgnPow(Math.cos(ph), SE), cz = sgnPow(Math.sin(ph) * Math.sin(th), SE);
      // nach unten etwas schmaler / slightly narrower towards the bottom
      const k = 1 - 0.08 * Math.max(0, -cy);
      return headAt(cx * k, cy, cz * k * 0.92);
    }, { nu: 48, nv: 28, region: A.get('head'), closedU: true, color: STEEL, flip: true }), null, { crease: 0.4, gloss: 0.6 });
    // Bildschirm: dunkle Flaeche knapp vor der Front / screen: a dark face just in front of the front
    b.add(sheet((u, v) => {
      const x = SCREEN.x0 + (SCREEN.x1 - SCREEN.x0) * u, y = SCREEN.y1 - (SCREEN.y1 - SCREEN.y0) * v;
      return headAt(x, y, surfZ(x, y) + 0.02);
    }, { nu: 16, nv: 12, region: A.get('visor'), color: VISOR }), null, { crease: 0.9, gloss: 1 });
    // Rahmen: vier Stege um den Bildschirm / frame: four bars around the screen
    const fr = (x: number, y: number) => headAt(x, y, surfZ(x, y) + 0.07);
    const { x0, x1, y0, y1 } = SCREEN;
    for (const [a, c] of [[[x0, y1], [x1, y1]], [[x1, y1], [x1, y0]], [[x1, y0], [x0, y0]], [[x0, y0], [x0, y1]]] as [number, number][][]) {
      const pts: THREE.Vector3[] = [];
      for (let i = 0; i <= 8; i++) pts.push(fr(a[0] + (c[0] - a[0]) * i / 8, a[1] + (c[1] - a[1]) * i / 8));
      b.add(limb(pts, () => 0.011, { seg: 6, step: 0.02, region: A.get('blank'), out: V(0, 0, 1), color: ICE, cap0: 0.011, cap1: 0.011 }), null, { crease: 1, gloss: 0.5 });
    }
    // drei Sechseckleuchten ueber dem Bildschirm / three hexagon lights above the screen
    for (const x of [-0.4, 0.0, 0.4]) {
      const y = 0.66, c = headAt(x, y, surfZ(x, y) + 0.03);
      for (const [r, z, cc] of [[0.032, 0.004, ICE], [0.021, 0.01, GLOW]] as [number, number, THREE.Color][]) {
        b.add(sheet((u, v) => { const a = Math.round(u * 6) / 6 * 2 * Math.PI + Math.PI / 6, rr = r * v; return V(c.x + Math.cos(a) * rr, c.y + Math.sin(a) * rr, c.z + z * (1 - 0.3 * v * v)); },
          { nu: 6, nv: 2, region: A.get('blank'), closedU: true, color: cc }), null, { crease: 1, gloss: 0.6 });
      }
    }
    // Ohrmodule: Kasten mit Leuchtring / ear modules: a box with a glowing ring
    for (const s of [-1, 1]) {
      const c = headAt(s * 0.98, 0.0, -0.05);
      b.add(pouch(c.clone().add(V(-s * 0.01, 0.07, 0)), c.clone().add(V(-s * 0.01, -0.07, 0)), 0.05, 0.075, V(s, 0, 0), A.get('blank'), ICE), null, { crease: 1, gloss: 0.5 });
      b.add(limb([c.clone().add(V(s * 0.035, 0, 0)), c.clone().add(V(s * 0.045, 0, 0))], (_d, a) => ell(0.038, 0.038, a), { seg: 16, step: 0.01, region: A.get('blank'), out: V(0, 0, 1), color: GLOW, cap1: 0.03 }), null, { crease: 1 });
      // Antenne mit Leuchtkugel / antenna with a glowing ball
      const a0 = headAt(s * 0.62, 0.92, -0.1), a1 = a0.clone().add(V(s * 0.06, 0.2, -0.01));
      b.add(rod(a0, a1, 0.009, A.get('blank'), ICE, { seg: 6, step: 0.04 }), null, { crease: 0.9 });
      ball(b, A, a1, 0.022, GLOW);
    }
    // Kinnplatte, Hinterkopfplatte mit Kuehlschlitzen / chin plate, back plate with cooling slits
    b.add(pouch(headAt(0, -0.86, 0.6), headAt(0, -0.98, 0.3), 0.14, 0.035, V(0, -0.3, 1), A.get('blank'), ICE), null, { crease: 1, gloss: 0.5 });
    for (const y of [0.3, 0.1, -0.1]) b.add(rod(headAt(-0.4, y, -0.97), headAt(0.4, y, -0.97), 0.007, A.get('blank'), JOINT, { seg: 6, step: 0.04 }), null, { crease: 0.6 });
  });
}
/** Augen und Mund auf dem Bildschirm (Leuchtfarbe): zwei Quadrate und ein Strich wie im Portraet / eyes and mouth on the screen: two squares and a stroke as in the portrait */
function eye(H: Human, A: AtlasLayout): void {
  const { b, sk } = H;
  sk.part('head', () => {
    const quad = (cx: number, cy: number, w: number, h: number, c: THREE.Color) => b.add(sheet((u, v) => {
      const x = cx + (u - 0.5) * w, y = cy + (0.5 - v) * h;
      return headAt(x, y, surfZ(x, y) + 0.032);
    }, { nu: 3, nv: 3, region: A.get('blank'), color: c }), null, { crease: 0.2, gloss: 1 });
    for (const x of [-0.36, 0.36]) { quad(x, 0.05, 0.3, 0.27, GLOW); quad(x, 0.05, 0.16, 0.14, CYAN); }
    quad(0, -0.33, 0.42, 0.055, GLOW);
  });
}

export type NexusPart = 'body' | 'head' | 'eye';
let RIG: Rig | null = null;
export function nexusRig(): Rig { return (RIG ??= humanRig(P)); }
export function buildNexus(part: NexusPart): THREE.BufferGeometry {
  const A = layout(), rig = nexusRig();
  const b = new UvBuilder(A.get('blank')), sk = new Skinner(b, rig);
  const H: Human = { b, sk, rig, P };
  if (part === 'body') body(H, A);
  else if (part === 'head') head(H, A);
  else eye(H, A);
  return finish(b, sk, NEXUS_ATLAS, part === 'body' ? 'root' : 'head', { faction: 'nexus', part, floor: FLOOR, glow: [[GLOW.r, GLOW.g, GLOW.b], [CYAN.r, CYAN.g, CYAN.b]] });
}
