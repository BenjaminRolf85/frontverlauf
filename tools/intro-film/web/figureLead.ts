/**
 * Nur Filmexport (Anime-Schnitt, Stufe B1): gemeinsames Werkzeug der vier weiteren Anfuehrer (Dravon, Velkar,
 * Alvenia, Meridon). Zerlegen der Heldenbueste nach zusammenhaengenden Teilen, Kopfatlas mit grossem Gesicht,
 * Koerperformen (schmalere Schultern, Brustform), haengendes Tuch (Mantelschoss, Umhang, Wappenrock), Platten auf
 * Gliedern und die gemeinsamen Maler fuer Aermel, Handschuhe, Haut, Hosen und Stiefel. Das Spiel ruft nichts davon auf.
 * Film export only (anime cut, stage B1): shared tools of the four further leaders (Dravon, Velkar, Alvenia, Meridon).
 * Splitting the hero bust by connected pieces, a head atlas with a large face, body shapes (narrower shoulders, chest
 * shape), hanging cloth (coat skirt, cape, tabard), plates on limbs and the shared painters for sleeves, gloves, skin,
 * trousers and boots. The game calls none of this.
 */
import * as THREE from 'three';
import { mix, rng, shade, type ColorLike } from '../../../src/render/models/kit';
import { mat } from '../../../src/render/models/look';
import { atlasDef, defineAtlas, hasAtlas, spline, type Cell, type Pen, type Pt } from '../../../src/render/models/inked/atlas';
import { sheet, TORSO_WALL, torsoPoint, type TorsoSpec } from '../../../src/render/models/inked/leaderKit';
import type { LeaderDef } from '../../../src/render/models/inked/leaders';
import { fold, lineScale, type MoodArt } from '../../../src/render/models/inked/leaderPaint';
import { REF, UvBuilder, type AtlasLayout, type Region } from '../../../src/render/models/inked/uvkit';
import { curve, limb, smooth, type SkinFn } from './figureKit';
import { trunkPoint, type Human, type TrunkRow } from './figureHuman';

// ---------- Bueste zerlegen / splitting the bust ----------

/** Zelle, in der eine Texturkoordinate liegt / the cell a texture coordinate lies in */
export function cellAt(A: AtlasLayout, u: number, v: number): string {
  for (const r of A.regions.values()) if (u * REF >= r.x - 0.5 && u * REF <= r.x + r.w + 0.5 && v * REF >= r.y - 0.5 && v * REF <= r.y + r.h + 0.5) return r.name;
  return 'blank';
}

/** Ein zusammenhaengendes Teil der Bueste / one connected piece of the bust */
export interface BustPiece {
  /** Flaechenanteil je Zelle / area share per cell */
  cells: Map<string, number>;
  /** Schwerpunkt und Grenzen / centroid and bounds */
  c: THREE.Vector3; box: THREE.Box3;
  has: (...names: string[]) => boolean;
}

/**
 * Die Heldenbueste, unveraendert gebaut und nach zusammenhaengenden Teilen (gemeinsame Ecken) geordnet. Jedes Teil
 * bekommt ueber rule() eine Gruppe (Kopf, Hals, Kragen, Brust, Schulterstueck ...): so landet die Rueckseite einer
 * Maske beim Kopf und der Knopf auf der Brust bei der Brust, ohne nach Hoehen zu raten.
 * The hero bust, built unchanged and sorted into connected pieces (shared vertices). Each piece gets a group through
 * rule() (head, neck, collar, chest, shoulder piece ...): the back of a mask thus goes with the head and a button on
 * the chest with the chest, without guessing by heights.
 */
export class Bust {
  readonly g: THREE.BufferGeometry;
  private group: string[] = [];
  constructor(def: LeaderDef, A: AtlasLayout, m: MoodArt, rule: (p: BustPiece) => string) {
    const tb = new UvBuilder(A.get('blank'));
    def.build(tb, A, m);
    const g = (this.g = tb.build());
    const pos = g.getAttribute('position') as THREE.BufferAttribute, uv = g.getAttribute('uv') as THREE.BufferAttribute;
    const nt = pos.count / 3;
    // Ecken nach Ort verschweissen, Dreiecke ueber gemeinsame Ecken vereinen / weld vertices by place, union triangles over shared vertices
    const key = (i: number) => `${Math.round(pos.getX(i) * 20000)},${Math.round(pos.getY(i) * 20000)},${Math.round(pos.getZ(i) * 20000)}`;
    const parent = new Int32Array(nt).map((_, i) => i);
    const find = (i: number): number => { while (parent[i] !== i) { parent[i] = parent[parent[i]]; i = parent[i]; } return i; };
    const first = new Map<string, number>();
    for (let t = 0; t < nt; t++) for (let k = 0; k < 3; k++) {
      const kk = key(t * 3 + k), o = first.get(kk);
      if (o === undefined) first.set(kk, t); else { const a = find(o), b = find(t); if (a !== b) parent[a] = b; }
    }
    const pieces = new Map<number, { cells: Map<string, number>; c: THREE.Vector3; box: THREE.Box3; area: number }>();
    const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), ab = new THREE.Vector3(), ac = new THREE.Vector3();
    for (let t = 0; t < nt; t++) {
      a.fromBufferAttribute(pos, t * 3); b.fromBufferAttribute(pos, t * 3 + 1); c.fromBufferAttribute(pos, t * 3 + 2);
      const area = ab.subVectors(b, a).cross(ac.subVectors(c, a)).length() / 2 + 1e-12;
      const cell = cellAt(A, (uv.getX(t * 3) + uv.getX(t * 3 + 1) + uv.getX(t * 3 + 2)) / 3, (uv.getY(t * 3) + uv.getY(t * 3 + 1) + uv.getY(t * 3 + 2)) / 3);
      const r = find(t);
      let p = pieces.get(r);
      if (!p) pieces.set(r, (p = { cells: new Map(), c: new THREE.Vector3(), box: new THREE.Box3(), area: 0 }));
      p.cells.set(cell, (p.cells.get(cell) ?? 0) + area);
      p.c.addScaledVector(a.add(b).add(c), area / 3);
      p.area += area;
      for (let k = 0; k < 3; k++) p.box.expandByPoint(a.fromBufferAttribute(pos, t * 3 + k));
    }
    const groups = new Map<number, string>();
    for (const [r, p] of pieces) {
      p.c.multiplyScalar(1 / p.area);
      groups.set(r, rule({ cells: p.cells, c: p.c, box: p.box, has: (...names) => names.some((n) => p.cells.has(n)) }));
    }
    for (let t = 0; t < nt; t++) this.group.push(groups.get(find(t))!);
  }
  /** Dreiecke der genannten Gruppen (mit Glanz- und Knickwerten) / the triangles of the named groups (with gloss and crease values) */
  part(...groups: string[]): THREE.BufferGeometry { return this.partWhere(groups); }
  /** wie part(); keep(Schwerpunkt, Normale) waehlt Dreiecke ab (z. B. den unteren Rand einer Schale) / as part(); keep(centroid, normal) drops triangles (e.g. the bottom rim of a shell) */
  partWhere(groups: string[], keep?: (c: THREE.Vector3, n: THREE.Vector3) => boolean): THREE.BufferGeometry {
    const g = this.g, idx: number[] = [];
    const pos = g.getAttribute('position') as THREE.BufferAttribute;
    const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3();
    this.group.forEach((gr, t) => {
      if (!groups.includes(gr)) return;
      if (keep) {
        a.fromBufferAttribute(pos, t * 3); b.fromBufferAttribute(pos, t * 3 + 1); c.fromBufferAttribute(pos, t * 3 + 2);
        n.crossVectors(b.clone().sub(a), c.clone().sub(a)).normalize();
        if (!keep(a.clone().add(b).add(c).multiplyScalar(1 / 3), n)) return;
      }
      idx.push(t * 3, t * 3 + 1, t * 3 + 2);
    });
    const out = new THREE.BufferGeometry();
    for (const name of Object.keys(g.attributes)) {
      const a = g.getAttribute(name) as THREE.BufferAttribute, n = a.itemSize, arr = new Float32Array(idx.length * n);
      idx.forEach((v, i) => { for (let k = 0; k < n; k++) arr[i * n + k] = a.getComponent(v, k); });
      out.setAttribute(name, new THREE.BufferAttribute(arr, n));
    }
    out.userData.smooth = true;
    return out;
  }
  groupsUsed(): string[] { return [...new Set(this.group)]; }
}

/** Teile der Bueste mit ihren Glanz- und Knickwerten einfuegen (UvBuilder.add setzt fx neu) / add parts of the bust with their gloss and crease values (UvBuilder.add resets fx) */
export function addKeepingFx(b: UvBuilder, g: THREE.BufferGeometry): void {
  const fx = g.getAttribute('fx') as THREE.BufferAttribute;
  if (!fx || !fx.count) return;
  const kinds = new Map<string, [number, number]>();
  for (let t = 0; t < fx.count; t += 3) kinds.set(`${fx.getX(t)}|${fx.getY(t)}`, [fx.getX(t), fx.getY(t)]);
  for (const [key, [gloss, crease]] of kinds) {
    const part = new THREE.BufferGeometry(), idx: number[] = [];
    for (let t = 0; t < fx.count; t += 3) if (`${fx.getX(t)}|${fx.getY(t)}` === key) idx.push(t, t + 1, t + 2);
    for (const name of ['position', 'normal', 'uv', 'color']) {
      const a = g.getAttribute(name) as THREE.BufferAttribute, n = a.itemSize, arr = new Float32Array(idx.length * n);
      idx.forEach((v, i) => { for (let k = 0; k < n; k++) arr[i * n + k] = a.getComponent(v, k); });
      part.setAttribute(name, new THREE.BufferAttribute(arr, n));
    }
    part.userData.smooth = true;
    b.add(part, null, { gloss, crease });
  }
}

/**
 * Ecken verformen (schmalere Schultern, Brustform): fn veraendert den Ort; die Normalen folgen ueber kleine Schritte
 * entlang zweier Tangenten.
 * Warp vertices (narrower shoulders, chest shape): fn changes the place; the normals follow through small steps along
 * two tangents.
 */
export function warp<G extends THREE.BufferGeometry>(g: G, fn: (p: THREE.Vector3) => void): G {
  const pos = g.getAttribute('position') as THREE.BufferAttribute, nor = g.getAttribute('normal') as THREE.BufferAttribute;
  const p = new THREE.Vector3(), n = new THREE.Vector3(), t1 = new THREE.Vector3(), t2 = new THREE.Vector3(), q = new THREE.Vector3(), e = 1e-3;
  for (let i = 0; i < pos.count; i++) {
    p.fromBufferAttribute(pos, i);
    if (nor) {
      n.fromBufferAttribute(nor, i);
      t1.set(1, 0, 0).addScaledVector(n, -n.x);
      if (t1.lengthSq() < 0.05) t1.set(0, 1, 0).addScaledVector(n, -n.y);
      t1.normalize();
      t2.crossVectors(n, t1);
      const a = q.copy(p).addScaledVector(t1, e).clone(), b = q.copy(p).addScaledVector(t2, e).clone(), o = p.clone();
      fn(a); fn(b); fn(o);
      const nn = a.sub(o).cross(b.sub(o)).normalize();
      if (nn.lengthSq() > 0.5) nor.setXYZ(i, nn.x, nn.y, nn.z);
    }
    fn(p);
    pos.setXYZ(i, p.x, p.y, p.z);
  }
  return g;
}

/** Zelle auf wenige Bildpunkte verkleinern (wird in diesem Atlas nicht gebraucht) / shrink a cell to a few pixels (not needed in this atlas) */
export const tiny = (c: Cell): Cell => ({ ...c, w: 8, h: 8, design: [c.w, c.h] });
/**
 * Die Bueste dunkelt Brust, Ruecken und Seiten zum unteren Rand ab (dort endet sie im Spiel). Die Figur geht weiter:
 * waehrend eine solche Zelle gemalt wird, entfaellt genau dieser Verlauf (ein Verlauf auf der Tonschicht, der am
 * unteren Zellrand endet und nach unten dunkler wird). Alles andere der Zeichnung bleibt. Die Tonschicht deckt, statt
 * zu multiplizieren: ein Gegenverlauf darueber wuerde die Schatten der Bueste loeschen und ein helles Band hinterlassen.
 * The bust darkens chest, back and sides towards its bottom edge (where it ends in the game). The figure goes on: while
 * such a cell is painted exactly this gradient is dropped (a gradient on the tone layer that ends at the cell's bottom
 * edge and darkens downward). Everything else of the drawing stays. The tone layer covers instead of multiplying: a
 * counter gradient on top would erase the bust's shades and leave a light band.
 */
export function noFade(names: string[], extra?: Record<string, (p: Pen) => void>): (c: Cell) => Cell {
  const set = new Set(names);
  return (c) => {
    const more = extra?.[c.name];
    if (!set.has(c.name) && !more) return c;
    return {
      ...c,
      paint: (p) => {
        const pen = p as unknown as { gradient: Pen['gradient'] };
        const orig = pen.gradient;
        if (set.has(c.name)) pen.gradient = function (this: Pen, x, y, w, h, p0, p1, f0, f1, alpha) { return y + h >= p.h - 1.5 && y > p.h * 0.3 && f1 < f0 ? this : orig.call(this, x, y, w, h, p0, p1, f0, f1, alpha); };
        try { c.paint(p); } finally { pen.gradient = orig; }
        more?.(p);
      },
    };
  };
}
/** Zelle groesser anlegen, die Zeichnung bleibt in ihren Massen (mehr Texel fuer nahe Bilder) / define a cell larger, the drawing keeps its measures (more texels for close frames) */
export const scaled = (c: Cell, k: number): Cell => ({ ...c, w: Math.round((c.w * k) / 8) * 8, h: Math.round((c.h * k) / 8) * 8, design: c.design ?? [c.w, c.h] });

/** Kopfatlas: Rumpfzellen winzig, das Gesicht so gross, wie es hineinpasst / head atlas: torso cells tiny, the face as large as it fits */
export function defineHeadAtlas(id: string, cells: Cell[], torso: Set<string>): AtlasLayout {
  if (!hasAtlas(id)) {
    let ok = false;
    for (const k of [1.5, 1.45, 1.4, 1.35, 1.3, 1.2, 1.1, 1]) {
      const list = cells.map((c) => (torso.has(c.name) ? tiny(c) : c.name === 'face' ? { ...c, w: Math.round(c.w * k), h: Math.round(c.h * k), design: [c.w, c.h] as [number, number] } : c));
      try { defineAtlas(id, list, { hero: true }); ok = true; break; } catch { /* kleiner versuchen / try smaller */ }
    }
    if (!ok) throw new Error(`atlas ${id}: full`);
  }
  return atlasDef(id).layout;
}
/** Heldenatlas einmal anlegen / define a hero atlas once */
export function heroAtlas(id: string, cells: () => Cell[]): AtlasLayout {
  if (!hasAtlas(id)) defineAtlas(id, cells(), { hero: true });
  return atlasDef(id).layout;
}
/** Winziges Modell, das nur einen Atlas in den Export zieht (weitere Gesichtszeichnungen) / tiny model that only pulls an atlas into the export (further face drawings) */
export function atlasOnlyModel(id: string, A: AtlasLayout): THREE.BufferGeometry {
  const b = new UvBuilder(A.get('blank'));
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([0, 0, 0, 0.01, 0, 0, 0, 0.01, 0]), 3));
  b.add(g, mat.dark);
  const raw = b.build();
  const fill = raw.clone();
  fill.userData = { inked: { atlas: id, creases: false }, inkSrc: raw, finishScale: 1 };
  return fill;
}

// ---------- Rumpf / trunk ----------

/** Punkt einer Schale ueber dem Oberkoerper der Bueste (dieselbe Rechnung wie leaderKit.torsoShell): Umlaufwinkel a, Hoehe v, Abstand grow / point of a shell over the bust's torso (the same computation as leaderKit.torsoShell) */
export function shellPoint(o: TorsoSpec, a: number, vv: number, grow: number): THREE.Vector3 {
  const p = torsoPoint(o, a, vv);
  const n = new THREE.Vector3();
  for (const d of [-0.06, -0.03, 0, 0.03, 0.06]) {
    const w = Math.max(0.02, Math.min(0.98, vv + d));
    const du = torsoPoint(o, a + 0.01, w).sub(torsoPoint(o, a - 0.01, w)), dv = torsoPoint(o, a, Math.min(1, w + 0.01)).sub(torsoPoint(o, a, Math.max(0, w - 0.01)));
    const nn = new THREE.Vector3().crossVectors(dv, du);
    if (nn.lengthSq() < 1e-14) continue;
    nn.normalize();
    if (nn.dot(new THREE.Vector3(p.x, w > TORSO_WALL ? 0.35 : 0, p.z - (o.z ?? 0))) < 0) nn.negate();
    n.add(nn);
  }
  const core = p.clone().sub(new THREE.Vector3(0, o.h * 0.55, o.z ?? 0)).normalize();
  n.normalize().add(core).normalize();
  return p.addScaledVector(n, grow);
}

/** Zellkoordinate s (rundum, 0.5 = vorn) des Rumpfpunkts vorn bei Modellkoordinate (x, y) / cell coordinate s (around, 0.5 = front) of the trunk's front point at model coordinate (x, y) */
export function trunkS(rows: TrunkRow[], x: number, y: number): number {
  let lo = 0.02, hi = Math.PI - 0.02;
  for (let i = 0; i < 30; i++) { const mid = (lo + hi) / 2; if (trunkPoint(rows, mid, y).x > x) lo = mid; else hi = mid; }
  return (1.5 * Math.PI - (lo + hi) / 2) / (2 * Math.PI);
}
/** Ausschnitt eines Rumpfs zwischen zwei Hoehen (mit eingefuegten Randzeilen) / a slice of a trunk between two heights (with end rows inserted) */
export function rowsBetween(rows: TrunkRow[], yTop: number, yBottom: number): TrunkRow[] {
  const f = curve(rows.slice().sort((p, q) => p[0] - q[0]));
  const at = (y: number): TrunkRow => [y, ...(f(y) as [number, number, number, number])];
  return [at(yTop), ...rows.filter((r) => r[0] < yTop - 1e-6 && r[0] > yBottom + 1e-6).sort((p, q) => q[0] - p[0]), at(yBottom)];
}

// ---------- Tuch / cloth ----------

export interface DrapeOpts {
  /** Ansatzlinie: Punkt beim Umlaufwinkel a (0 = +x, PI/2 = vorn) / attach line: point at the angle a around (0 = +x, PI/2 = front) */
  top: (a: number) => THREE.Vector3;
  /** Winkel der beiden Kanten oben; der Saum oeffnet sich um open weiter / angles of both edges at the top; the hem opens further by open */
  a0: number; a1: number; open?: number;
  yHem: number;
  /** Abstand von der Ansatzlinie nach aussen je Hoehe v (0 oben, 1 Saum) / distance outward from the attach line per height v (0 top, 1 hem) */
  spread: (v: number) => number;
  /** Falten: Anzahl und Tiefe am Saum / folds: count and depth at the hem */
  folds: number; ripple: number;
  /** Saum nach hinten versetzt, Saum an den Kanten hoeher (Schwalbenform) / hem shifted back, hem higher at the edges */
  back?: number; lift?: number;
  /** Streckung quer / laengs zum Koerper / stretch across / along the body */
  kx?: number; kz?: number;
  nu: number; nv: number;
  region: Region; inner: Region; thick?: number;
  color: ColorLike; innerColor: ColorLike;
  crease?: number; gloss?: number;
  /** Knochen, an dem das Tuch haengt; Tuchwert steigt von clothTop bis zum Saum / bone the cloth hangs on; the cloth value rises from clothTop to the hem */
  bone: string; clothTop: number; power?: number; clothMax?: number;
  /** eigene Gewichte statt bone (Tuchwert wird gesetzt) / own weights instead of bone (the cloth value is set) */
  skin?: SkinFn;
}
/** Punkt des haengenden Tuchs / point of the hanging cloth */
export function drapePoint(o: DrapeOpts, u: number, v: number): THREE.Vector3 {
  const mid = (o.a0 + o.a1) / 2, half = (o.a1 - o.a0) / 2;
  // oben folgt das Tuch der Ansatzlinie, nach unten oeffnen sich die Kanten / at the top the cloth follows the attach line, further down the edges open
  const a = mid + (2 * u - 1) * (half - (o.open ?? 0) * smooth(0, 1, v));
  const t = o.top(a);
  const edge = Math.sin(Math.PI * Math.min(1, u * 1.06 + 0.03)) ** 0.6;
  const r = o.spread(v) + Math.sin(u * o.folds * 2 * Math.PI) * o.ripple * Math.pow(v, 1.25) * edge;
  const y = t.y + (o.yHem - t.y) * Math.pow(v, 0.94) + (o.lift ?? 0) * Math.pow(Math.abs(2 * u - 1), 2.2) * v;
  return new THREE.Vector3(t.x + Math.cos(a) * r * (o.kx ?? 1), y, t.z + Math.sin(a) * r * (o.kz ?? 1) - (o.back ?? 0) * v);
}
/**
 * Haengendes Tuch um den Koerper (Mantelschoss, Umhang): eine Platte mit Aussen- und Innenseite, oben an der
 * Ansatzlinie fest, zum Saum frei (Tuchwert). Ruhige Form mit Falten; den Wind gibt Blender dazu.
 * Hanging cloth around the body (coat skirt, cape): a sheet with an outside and an inside, fixed at the attach line at
 * the top, free towards the hem (cloth value). A calm shape with folds; Blender adds the wind.
 */
export function drape(H: Human, o: DrapeOpts): void {
  const { b, sk, rig } = H;
  const bone = rig.id(o.bone), yTop = o.clothTop, pw = o.power ?? 1.15, cm = o.clothMax ?? 1;
  const cloth = (y: number) => cm * Math.pow(smooth(yTop, o.yHem, y), pw);
  sk.part(o.skin ? (p) => { const s = o.skin!(p); return [s[0], s[1], cloth(p.y)]; } : (p) => [bone, 1, cloth(p.y)], () => {
    b.add(sheet((u, v) => drapePoint(o, u, v), { nu: o.nu, nv: o.nv, region: o.region, back: o.inner, thick: o.thick ?? 0.013, color: o.color, backColor: o.innerColor }), null, { crease: o.crease ?? 0.5, gloss: o.gloss ?? 0 });
  });
}

// ---------- Platten und Kleinteile / plates and small parts ----------

/**
 * Gewoelbte Platte auf einem Glied (Kniekachel, Ellbogenkachel, Schulterplatte): Mitte c, nach aussen n, Hochachse up;
 * Breite w, Hoehe h, Woelbung um die Hochachse mit Radius r. UV: s quer, t von oben nach unten.
 * Curved plate on a limb (knee cop, elbow cop, shoulder plate): centre c, facing n, vertical axis up; width w, height
 * h, curved about the vertical axis with radius r. uv: s across, t from top to bottom.
 */
export function plate(c: THREE.Vector3, n: THREE.Vector3, up: THREE.Vector3, w: number, h: number, r: number, o: { region: Region; back: Region; color: ColorLike; thick?: number; bulge?: number; point?: number; nu?: number; nv?: number }): THREE.BufferGeometry {
  const nn = n.clone().normalize(), uu = up.clone().addScaledVector(nn, -up.dot(nn)).normalize(), side = new THREE.Vector3().crossVectors(uu, nn).normalize();
  const span = w / r;
  return sheet((u, v) => {
    const a = (u - 0.5) * span, y = (0.5 - v) * h * (1 - (o.point ?? 0) * Math.abs(2 * u - 1) ** 2 * (v > 0.5 ? 1 : 0.4));
    const out = Math.cos(a) * r - r + (o.bulge ?? 0) * Math.sin(Math.PI * v) * Math.cos(a * 0.9);
    return c.clone().addScaledVector(side, Math.sin(a) * r).addScaledVector(uu, y).addScaledVector(nn, out);
  }, { nu: o.nu ?? 8, nv: o.nv ?? 6, region: o.region, back: o.back, thick: o.thick ?? 0.012, color: o.color, backColor: shade(o.color, 0.55), flip: true });
}
/** Stab entlang zweier Punkte mit Radius je Weg / rod along two points with a radius per distance */
export function rod(a: THREE.Vector3, c: THREE.Vector3, r: number | ((d: number, t: number) => number), region: Region, color: ColorLike, o: { seg?: number; step?: number; cap0?: number; cap1?: number; out?: THREE.Vector3; flat?: number } = {}): THREE.BufferGeometry {
  const len = a.distanceTo(c), d = c.clone().sub(a).normalize();
  const out = o.out ?? (Math.abs(d.y) > 0.9 ? new THREE.Vector3(0, 0, 1) : new THREE.Vector3(0, 1, 0));
  return limb([a, c], (dd, an) => (typeof r === 'number' ? r : r(dd, dd / len)) * (o.flat ? o.flat + (1 - o.flat) * Math.abs(Math.cos(an)) : 1),
    { seg: o.seg ?? 10, step: o.step ?? Math.max(0.01, len / 6), region, out, color, cap0: o.cap0, cap1: o.cap1 });
}
/** Quader zwischen zwei Punkten (Tasche, Holster): Querschnitt w x t, abgerundet / box between two points (pouch, holster): cross-section w x t, rounded */
export function pouch(a: THREE.Vector3, c: THREE.Vector3, w: number, t: number, out: THREE.Vector3, region: Region, color: ColorLike): THREE.BufferGeometry {
  return limb([a, c], (_d, an) => { const ca = Math.abs(Math.cos(an)), sa = Math.abs(Math.sin(an)), e = 5; return 1 / Math.pow(Math.pow(ca / t, e) + Math.pow(sa / w, e), 1 / e); },
    { seg: 16, step: 0.03, region, out, color, cap0: 0.012, cap1: 0.012 });
}

// ---------- gemeinsame Maler / shared painters ----------

export interface SleeveArt {
  /** Dichte (Zellbreite / Laenge in Modelleinheiten) / density (cell width / length in model units) */
  len?: number;
  /** Faltenstaerke 0..1 / fold strength 0..1 */
  folds?: number;
  /** Formschatten der Innenseite / form shade of the inner side */
  tone?: number;
  seam?: boolean;
}
/** Aermel: s von der Schulter zum Handgelenk, t rundum (0.5 = aussen, 0.75 = vorn, 0 / 1 = Innennaht) / sleeve: s shoulder to wrist, t around (0.5 = outside, 0.75 = front, 0 / 1 = inner seam) */
export function paintSleeveBase(p: Pen, o: SleeveArt = {}): void {
  const W = p.w, H = p.h, lw = lineScale(W / (o.len ?? 1.0)), EL = 0.585, k = o.folds ?? 1, tone = o.tone ?? 0.8;
  p.shade(spline([[0, H * 0.1], [W * 0.3, H * 0.13], [W * EL, H * 0.09], [W, H * 0.12]], 5).concat([[W, 0], [0, 0]]), tone, 0.95);
  p.shade(spline([[0, H * 0.9], [W * 0.3, H * 0.88], [W * EL, H * 0.92], [W, H * 0.89]], 5).concat([[W, H], [0, H]]), tone, 0.95);
  if (o.seam !== false) {
    p.line(spline([[W * 0.085, 0], [W * 0.1, H * 0.5], [W * 0.085, H]], 5), lw(1.5), { taper: 0, wobble: 0.3 });
    p.stitch([[W * 0.11, 0], [W * 0.125, H * 0.5], [W * 0.11, H]], 3, 2.6, 0.9, 0.6);
  }
  if (k <= 0) return;
  for (let i = 0; i < 5; i++) {
    const q = (i - 2) / 2, x = W * (EL + q * 0.045);
    fold(p, spline([[x - q * 6, H * 0.62], [x, H * 0.76], [x + q * 9, H * 0.93]], 4), lw(1.25), 5 * k, 0.78, q < 0 ? -1 : 1);
  }
  fold(p, spline([[W * (EL - 0.05), H * 0.36], [W * EL, H * 0.27], [W * (EL + 0.07), H * 0.3]], 4), lw(1.1), 4 * k, 0.8);
  fold(p, spline([[W * (EL - 0.02), H * 0.18], [W * (EL + 0.03), H * 0.22], [W * (EL + 0.09), H * 0.19]], 4), lw(1), 3.5 * k, 0.8);
  fold(p, spline([[W * 0.16, H * 0.72], [W * 0.3, H * 0.68], [W * 0.44, H * 0.74]], 4), lw(1.1), 5 * k, 0.8);
  fold(p, spline([[W * 0.2, H * 0.4], [W * 0.32, H * 0.36], [W * 0.42, H * 0.4]], 4), lw(1), 4 * k, 0.82, -1);
  fold(p, spline([[W * 0.68, H * 0.66], [W * 0.78, H * 0.6], [W * 0.9, H * 0.64]], 4), lw(1), 4 * k, 0.8);
  fold(p, spline([[W * 0.7, H * 0.34], [W * 0.82, H * 0.4], [W * 0.92, H * 0.37]], 4), lw(1), 3.5 * k, 0.82, -1);
}

/** Handschuh, Handruecken (s vom Handgelenk zu den Knoecheln, t rundum, 0.5 = Ruecken): Ziernaehte, Saum, Knoechelschatten / glove, back of the hand: decorative seams, hem, knuckle shade */
export function paintGloveBase(p: Pen, o: { tone?: number; seams?: boolean; line?: ColorLike } = {}): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.22), tone = o.tone ?? 0.86;
  p.shade([[0, 0], [W, 0], [W, H * 0.2], [0, H * 0.2]], tone, 0.95);
  p.shade([[0, H * 0.8], [W, H * 0.8], [W, H], [0, H]], tone, 0.95);
  const stroke = (pts: Pt[], w: number, opt: { taper?: number; wobble?: number }) => (o.line ? p.mark(pts, w, o.line, 0.85, opt) : p.line(pts, w, opt));
  if (o.seams !== false) for (const y of [0.4, 0.5, 0.6]) stroke(spline([[W * 0.46, H * y], [W * 0.7, H * (y + (y - 0.5) * 0.25)], [W * 0.9, H * (y + (y - 0.5) * 0.5)]], 4), lw(1.1), { taper: 0.35, wobble: 0.2 });
  stroke(spline([[W * 0.26, 0], [W * 0.27, H * 0.5], [W * 0.26, H]], 4), lw(1.2), { taper: 0, wobble: 0.2 });
  p.shade(spline([[W * 0.93, H * 0.28], [W * 0.97, H * 0.5], [W * 0.93, H * 0.72]], 4).concat([[W, H * 0.72], [W, H * 0.28]]), tone - 0.02, 0.9);
}
/** Finger (s vom Ansatz zur Spitze, t rundum, 0.5 = Ruecken): Gelenkfalten, dunklere Innenseite / finger: joint creases, darker inner side */
export function paintFingerBase(p: Pen, o: { tone?: number; line?: ColorLike } = {}): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.16), tone = o.tone ?? 0.86;
  p.shade([[0, 0], [W, 0], [W, H * 0.22], [0, H * 0.22]], tone, 0.95);
  p.shade([[0, H * 0.78], [W, H * 0.78], [W, H], [0, H]], tone, 0.95);
  for (const x of [0.5, 0.75]) {
    const pts = spline([[W * x, H * 0.32], [W * (x + 0.012), H * 0.5], [W * x, H * 0.68]], 3);
    if (o.line) p.mark(pts, lw(1), o.line, 0.85, { taper: 0.35 }); else p.line(pts, lw(1), { taper: 0.35 });
  }
}
/** Haut, Handruecken: Sehnen zu den Knoecheln, Knoechel, Handgelenkfalte, waermere Innenflaeche / skin, back of the hand: tendons to the knuckles, knuckles, wrist crease, warmer palm */
export function paintSkinHand(p: Pen): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.22);
  // Handflaeche (t nahe 0 / 1) waermer und etwas dunkler / palm (t near 0 / 1) warmer and a little darker
  p.shade([[0, 0], [W, 0], [W, H * 0.2], [0, H * 0.2]], [0.9, 0.8, 0.76], 0.95);
  p.shade([[0, H * 0.8], [W, H * 0.8], [W, H], [0, H]], [0.9, 0.8, 0.76], 0.95);
  for (const y of [0.36, 0.46, 0.56, 0.65]) p.line(spline([[W * 0.56, H * (0.5 + (y - 0.5) * 0.7)], [W * 0.74, H * (0.5 + (y - 0.5) * 0.86)], [W * 0.9, H * y]], 4), lw(0.9), { taper: 0.45, wobble: 0.2 });
  // Knoechel als kurze Boegen mit Schatten davor / knuckles as short arcs with a shade in front
  for (const y of [0.33, 0.45, 0.57, 0.67]) {
    p.dab(W * 0.95, H * y, W * 0.035, [0.93, 0.82, 0.78], 0.6);
    p.line(spline([[W * 0.925, H * (y - 0.035)], [W * 0.945, H * y], [W * 0.925, H * (y + 0.035)]], 3), lw(0.9), { taper: 0.3 });
  }
  p.line(spline([[W * 0.2, H * 0.3], [W * 0.215, H * 0.5], [W * 0.2, H * 0.7]], 4), lw(0.9), { taper: 0.4, wobble: 0.2 });
  // Daumenballen / ball of the thumb
  p.line(spline([[W * 0.3, H * 0.84], [W * 0.5, H * 0.8], [W * 0.66, H * 0.86]], 4), lw(0.9), { taper: 0.45 });
}
/** Haut, Finger: Gelenkfalten, Nagel an der Spitze, waermere Unterseite / skin, finger: joint creases, a nail at the tip, warmer underside */
export function paintSkinFinger(p: Pen, skin: ColorLike): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.16);
  p.shade([[0, 0], [W, 0], [W, H * 0.22], [0, H * 0.22]], [0.9, 0.8, 0.76], 0.95);
  p.shade([[0, H * 0.78], [W, H * 0.78], [W, H], [0, H]], [0.9, 0.8, 0.76], 0.95);
  for (const x of [0.46, 0.7]) for (const dx of [-0.012, 0.014]) p.line(spline([[W * (x + dx), H * 0.36], [W * (x + dx + 0.008), H * 0.5], [W * (x + dx), H * 0.64]], 3), lw(0.8), { taper: 0.35 });
  // Nagel: helles Feld mit Umriss, Mond am Ansatz / nail: a light field with an outline, the moon at its root
  const nail = spline([[W * 0.8, H * 0.37], [W * 0.9, H * 0.35], [W * 0.975, H * 0.42], [W * 0.985, H * 0.5], [W * 0.975, H * 0.58], [W * 0.9, H * 0.65], [W * 0.8, H * 0.63], [W * 0.785, H * 0.5]], 4, true);
  p.fill(nail, mix(skin, mat.white, 0.5));
  p.line(nail, lw(0.85), { closed: true, wobble: 0.1 });
  p.fill(spline([[W * 0.8, H * 0.42], [W * 0.84, H * 0.5], [W * 0.8, H * 0.58], [W * 0.79, H * 0.5]], 3, true), mat.white, 0.5);
}

/** Hosenbein: s von der Huefte abwaerts, t rundum (0.5 = aussen, 0.75 = vorn) / trouser leg: s from the hip down, t around (0.5 = outside, 0.75 = front) */
export function paintLegBase(p: Pen, o: { stripe?: ColorLike; stripeW?: number; folds?: number; knee?: boolean; tone?: number; seed?: number } = {}): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.07), KN = 0.775, k = o.folds ?? 1, tone = o.tone ?? 0.8;
  p.shade(spline([[0, H * 0.1], [W * 0.5, H * 0.12], [W, H * 0.1]], 4).concat([[W, 0], [0, 0]]), tone, 0.95);
  p.shade(spline([[0, H * 0.9], [W * 0.5, H * 0.88], [W, H * 0.9]], 4).concat([[W, H], [0, H]]), tone, 0.95);
  if (o.stripe) p.band([[-4, H * 0.5], [W + 4, H * 0.5]], H * (o.stripeW ?? 0.05), o.stripe, lw(0.9));
  else p.line([[0, H * 0.5], [W, H * 0.5]], lw(0.9), { taper: 0, wobble: 0.3 });
  if (k <= 0) return;
  const R = rng(o.seed ?? 19);
  for (let i = 0; i < 5; i++) {
    const y = H * (0.6 + 0.07 * i), x0 = W * (0.1 + 0.03 * i);
    fold(p, spline([[x0, y], [x0 + W * 0.12, y + H * 0.03 * (R() - 0.3)], [x0 + W * 0.26, y - H * 0.02]], 4), lw(1.2), 5 * k, 0.8);
  }
  for (let i = 0; i < 3; i++) fold(p, spline([[W * (0.12 + 0.05 * i), H * (0.36 - 0.07 * i)], [W * (0.26 + 0.05 * i), H * (0.33 - 0.07 * i)], [W * (0.4 + 0.04 * i), H * (0.36 - 0.07 * i)]], 4), lw(1.1), 4 * k, 0.82, -1);
  if (o.knee !== false) for (let i = 0; i < 4; i++) {
    const q = (i - 1.5) / 1.5, x = W * (KN + q * 0.04);
    fold(p, spline([[x - q * 4, H * 0.6], [x, H * 0.75], [x + q * 7, H * 0.9]], 4), lw(1.1), 4 * k, 0.8, q < 0 ? -1 : 1);
  }
}

/** Stiefelschaft (s von oben zum Knoechel, t rundum, 0.75 = vorn): Glanzstreifen, Stulpe, Knoechelfalten / boot shaft: shine stripes, cuff, ankle creases */
export function paintBootShaftBase(p: Pen, o: { cuff?: ColorLike; cuffW?: number; shine?: number; seam?: boolean } = {}): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.6), sh = o.shine ?? 1, cw = o.cuffW ?? 0.075;
  p.gradient(0, 0, W, H, [0, 0], [0, H], 0.92, 1.0);
  if (sh > 0) {
    p.fill(spline([[W * 0.1, H * 0.6], [W * 0.45, H * 0.585], [W * 0.78, H * 0.6], [W * 0.78, H * 0.66], [W * 0.45, H * 0.655], [W * 0.1, H * 0.66]], 4, true), mat.white, 0.5 * sh);
    p.fill(spline([[W * 0.14, H * 0.7], [W * 0.4, H * 0.695], [W * 0.56, H * 0.7], [W * 0.56, H * 0.72], [W * 0.14, H * 0.72]], 4, true), mat.white, 0.3 * sh);
    p.fill(spline([[W * 0.12, H * 0.3], [W * 0.5, H * 0.29], [W * 0.7, H * 0.3], [W * 0.7, H * 0.33], [W * 0.12, H * 0.33]], 4, true), mat.white, 0.16 * sh);
  }
  if (o.cuff) {
    p.fill([[0, 0], [W * cw, 0], [W * cw, H], [0, H]], o.cuff);
    p.line([[W * cw, 0], [W * cw, H]], lw(1.4), { taper: 0 });
  }
  if (o.seam !== false) p.line([[W * (cw + 0.005), H * 0.25], [W, H * 0.25]], lw(0.9), { taper: 0.1 });
  for (let i = 0; i < 4; i++) {
    const x = W * (0.8 + i * 0.045);
    p.line(spline([[x, H * 0.52], [x - 5, H * 0.68], [x + 1, H * 0.84]], 4), lw(1.1), { taper: 0.4, wobble: 0.4 });
  }
}
/** Stiefelfuss (s von der Ferse zur Spitze, t rundum, 0.5 = oben): Glanz, Kappennaht, Falten am Ballen, Fersenkappe / boot foot: shine, toe cap seam, creases at the ball, heel counter */
export function paintBootFootBase(p: Pen, o: { shine?: number; cap?: ColorLike } = {}): void {
  const W = p.w, H = p.h, lw = lineScale(W / 0.4), sh = o.shine ?? 1;
  p.gradient(0, 0, W, H, [0, 0], [W, 0], 0.94, 1.0);
  if (o.cap) p.fill(spline([[W * 0.69, H * 0.14], [W * 0.66, H * 0.5], [W * 0.69, H * 0.86]], 4).concat([[W, H * 0.86], [W, H * 0.14]]), o.cap);
  if (sh > 0) {
    p.fill(spline([[W * 0.74, H * 0.44], [W * 0.86, H * 0.42], [W * 0.93, H * 0.5], [W * 0.86, H * 0.58], [W * 0.74, H * 0.56]], 4, true), mat.white, 0.5 * sh);
    p.fill(spline([[W * 0.3, H * 0.47], [W * 0.5, H * 0.46], [W * 0.5, H * 0.52], [W * 0.3, H * 0.53]], 4, true), mat.white, 0.3 * sh);
  }
  p.line(spline([[W * 0.69, H * 0.14], [W * 0.66, H * 0.5], [W * 0.69, H * 0.86]], 4), lw(1.2), { taper: 0.1, wobble: 0.3 });
  for (let i = 0; i < 3; i++) { const x = W * (0.52 + i * 0.05); p.line(spline([[x, H * 0.3], [x + 4, H * 0.5], [x, H * 0.7]], 4), lw(1), { taper: 0.4, wobble: 0.3 }); }
  p.line(spline([[W * 0.2, H * 0.1], [W * 0.24, H * 0.5], [W * 0.2, H * 0.9]], 4), lw(1), { taper: 0.2, wobble: 0.3 });
}
/** Leder mit Naehten und Kratzern (Guertel, Riemen) / leather with stitches and scratches (belt, straps) */
export function paintLeatherBand(p: Pen, o: { keepers?: number[]; seed?: number } = {}): void {
  const W = p.w, H = p.h, lw = lineScale(W / 2.6);
  p.gradient(0, 0, W, H, [0, 0], [0, H], 1.12, 0.82);
  p.stitch([[0, H * 0.22], [W, H * 0.22]], 3, 2.4, 0.9, 0.6);
  p.stitch([[0, H * 0.78], [W, H * 0.78]], 3, 2.4, 0.9, 0.6);
  p.fill([[0, H * 0.4], [W, H * 0.4], [W, H * 0.5], [0, H * 0.5]], mat.white, 0.14);
  p.scratches(0, 0, W, H, 8, o.seed ?? 77, 14);
  for (const x of o.keepers ?? [0.42, 0.58, 0.3, 0.7]) { p.line([[W * x, 1], [W * x, H - 1]], lw(1.2)); p.shade([[W * x, 0], [W * x + 5, 0], [W * x + 5, H], [W * x, H]], 0.75, 0.9); }
}
/** Faltentaeler eines haengenden Tuchs (n Falten wie die Geometrie), harter Schatten an einer Seite / fold valleys of a hanging cloth (n folds as the geometry), a hard shade on one side */
export function paintDrapeFolds(p: Pen, n: number, o: { phase?: number; tone?: number; top?: number; width?: number; side?: number; line?: number } = {}): void {
  const W = p.w, H = p.h, lw = lineScale(W / 1.4), ph = o.phase ?? 0.75, s = o.side ?? 1;
  for (let j = 0; j < n; j++) {
    const x = W * ((j + ph) / n);
    const valley = spline([[x, H * (o.top ?? 0.1)], [x - 4 * s, H * 0.5], [x + 5 * s, H - 8]], 5);
    const lit = spline([[x + s * W * 0.03 * (o.width ?? 1), H * ((o.top ?? 0.1) + 0.06)], [x + s * W * 0.045 * (o.width ?? 1), H * 0.55], [x + s * W * 0.07 * (o.width ?? 1), H - 8]], 5);
    p.shade([...valley, ...lit.reverse()], o.tone ?? 0.76, 0.92);
    p.line(valley, lw(o.line ?? 1.5), { taper: 0.45, wobble: 0.6, press: 0.4 });
  }
}
