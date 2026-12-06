/**
 * Nur Filmexport (Anime-Schnitt): Verzeichnis der Filmfiguren. Name -> Erzeuger; export-models.ts traegt sie als Modelle
 * ein, Figuren mit Skelett bekommen dort Gewichte und Knochen in die Ausgabe (figureKit.figureExtras).
 * Film export only (anime cut): directory of the film figures. Name -> maker; export-models.ts registers them as models,
 * figures with a skeleton get weights and bones into the output there (figureKit.figureExtras).
 */
import type * as THREE from 'three';
import { withLod } from './figureKit';
import { armyFaceAtlas, armyFaceLayout, buildBanner, buildHorse, buildSoldier } from './figureArmy';
import { FACE_COUNT } from './figureFaces';
import { atlasOnlyModel } from './figureLead';
import { atlasOnly, buildFigure, FACES } from './figureKorvat';
import { buildDravon, dravonFaceAtlas, FACES as DRAVON_FACES } from './figureDravon';
import { buildVelkar, FACES as VELKAR_FACES, velkarFaceAtlas } from './figureVelkar';
import { alveniaFaceAtlas, buildAlvenia, FACES as ALVENIA_FACES } from './figureAlvenia';
import { buildCoin, buildMeridon, FACES as MERIDON_FACES, meridonFaceAtlas } from './figureMeridon';
import { CIVIL_FIGURES } from './figureCivil';
import { buildNexus } from './figureNexus';
import { buildZyrr, FACES as ZYRR_FACES, zyrrFaceAtlas } from './figureZyrr';
import { buildCultist, buildVesper, FACES as VESPER_FACES, vesperFaceAtlas } from './figureVesper';
import { VERDAN_FIGURES } from './figureVerdan';
import { buildFlag, buildTroop, TROOP_KITS, troopFaceAtlas, troopFaceLayout, type TroopFaction } from './figureTroops';

/** Feinheit der Figuren in der Menge / fineness of the figures in a crowd */
const CROWD = 0.5;

export const FIGURES: Record<string, () => THREE.BufferGeometry> = {
  fig_korvat_body: () => buildFigure('body'),
  fig_korvat_head: () => buildFigure('head'),
  fig_korvat_cape: () => buildFigure('cape'),
  // Heer der Korvat: Reiter, Infanterist, Pferd, Banner / the Korvat army: rider, infantryman, horse, banner
  fig_korvat_rider: () => withLod(CROWD, () => buildSoldier('rider')),
  fig_korvat_lancer: () => withLod(CROWD, () => buildSoldier('lancer')),
  fig_korvat_officer: () => withLod(CROWD, () => buildSoldier('officer')),
  fig_korvat_foot: () => withLod(CROWD, () => buildSoldier('foot')),
  // derselbe Soldat in voller Feinheit (steht nah bei der Kamera) / the same soldier at full fineness (stands close to the camera)
  fig_korvat_guard: () => buildSoldier('foot'),
  fig_korvat_horse: () => buildHorse(),
  fig_korvat_banner: () => buildBanner(),
};
// weitere Gesichtszeichnungen: nur der Atlas / further face drawings: the atlas only
for (const face of Object.keys(FACES)) if (face !== 'neutral') FIGURES[`figatlas_korvat_head_${face}`] = () => atlasOnly(face);

// Stufe B1: die vier weiteren Anfuehrer (Koerper, Kopf, Tuch), ihre Gesichtszeichnungen / stage B1: the four further leaders (body, head, cloth), their face drawings
FIGURES.fig_dravon_body = () => buildDravon('body');
FIGURES.fig_dravon_head = () => buildDravon('head');
FIGURES.fig_dravon_coat = () => buildDravon('coat');
for (const face of Object.keys(DRAVON_FACES)) if (face !== 'neutral') FIGURES[`figatlas_dravon_head_${face}`] = () => dravonFaceAtlas(face);
FIGURES.fig_velkar_body = () => buildVelkar('body');
FIGURES.fig_velkar_head = () => buildVelkar('head');
FIGURES.fig_velkar_coat = () => buildVelkar('coat');
for (const face of Object.keys(VELKAR_FACES)) if (face !== 'neutral') FIGURES[`figatlas_velkar_head_${face}`] = () => velkarFaceAtlas(face);
FIGURES.fig_alvenia_body = () => buildAlvenia('body');
FIGURES.fig_alvenia_head = () => buildAlvenia('head');
FIGURES.fig_alvenia_cape = () => buildAlvenia('cape');
for (const face of Object.keys(ALVENIA_FACES)) if (face !== 'neutral') FIGURES[`figatlas_alvenia_head_${face}`] = () => alveniaFaceAtlas(face);
FIGURES.fig_meridon_body = () => buildMeridon('body');
FIGURES.fig_meridon_head = () => buildMeridon('head');
FIGURES.fig_meridon_coat = () => buildMeridon('coat');
FIGURES.fig_meridon_coin = () => buildCoin();
for (const face of Object.keys(MERIDON_FACES)) if (face !== 'neutral') FIGURES[`figatlas_meridon_head_${face}`] = () => meridonFaceAtlas(face);

// Stufe A3: Zivilisten und Soldaten der alten Welt (figureCivil.ts) / stage A3: civilians and soldiers of the old world
for (const [name, make] of Object.entries(CIVIL_FIGURES)) FIGURES[name] = make;

// Stufe D1: Akt IV (Sternfall): Prophet Malachar, kniende Glaeubige / stage D1: act IV (Starfall): Prophet Malachar, kneeling faithful
FIGURES.fig_vesper_body = () => buildVesper('body');
FIGURES.fig_vesper_head = () => buildVesper('head');
FIGURES.fig_vesper_robe = () => buildVesper('robe');
for (const face of Object.keys(VESPER_FACES)) if (face !== 'neutral') FIGURES[`figatlas_vesper_head_${face}`] = () => vesperFaceAtlas(face);
FIGURES.fig_cult_kneel = () => buildCultist();
FIGURES.fig_cult_kneel_c = () => withLod(CROWD, () => buildCultist());
FIGURES.fig_zyrr_body = () => buildZyrr('body');
FIGURES.fig_zyrr_head = () => buildZyrr('head');
FIGURES.fig_zyrr_veil = () => buildZyrr('veil');
for (const face of Object.keys(ZYRR_FACES)) if (face !== 'neutral') FIGURES[`figatlas_zyrr_head_${face}`] = () => zyrrFaceAtlas(face);
FIGURES.fig_nexus_body = () => buildNexus('body');
FIGURES.fig_nexus_head = () => buildNexus('head');
FIGURES.fig_nexus_eye = () => buildNexus('eye');
// Akt III Verdan: Banner der fuenf Voelker, Reichsbanner / act III Verdan: banners of the five peoples, realm banner
for (const [name, make] of Object.entries(VERDAN_FIGURES)) FIGURES[name] = make;
// Soldaten und Banner der vier Voelker: volle Feinheit (nah) und '_crowd' fuer Heere / soldiers and banners of the four peoples: full fineness (near) and '_crowd' for armies
for (const f of Object.keys(TROOP_KITS) as TroopFaction[]) {
  for (const kit of TROOP_KITS[f]) {
    FIGURES[`fig_${f}_${kit}`] = () => buildTroop(f, kit);
    FIGURES[`fig_${f}_${kit}_crowd`] = () => withLod(CROWD, () => buildTroop(f, kit));
  }
  FIGURES[`fig_${f}_banner`] = () => buildFlag(f);
}
// Stufe H3: Gesichtsvarianten der Soldaten, je Volk drei Atlanten mit gleicher Anordnung (nur der Atlas) / stage H3: face variants of the soldiers, three atlases with the same layout per people (the atlas only)
for (let v = 1; v <= FACE_COUNT; v++) {
  FIGURES[`figatlas_korvat_army_f${v}`] = () => atlasOnlyModel(armyFaceAtlas(v), armyFaceLayout(v));
  for (const f of Object.keys(TROOP_KITS) as TroopFaction[]) FIGURES[`figatlas_${f}_army_f${v}`] = () => atlasOnlyModel(troopFaceAtlas(f, v), troopFaceLayout(f, v));
}
