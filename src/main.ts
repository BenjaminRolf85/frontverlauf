/** Einstiegspunkt / entry point */
import './ui/styles.css';
import './ui/overview.css';
import type { GameConfig, GameState } from './core';
import { audio } from './audio/audio';
import { Controller } from './game/controller';
import { detectLanguage, onLanguageChange, setLanguage, t } from './i18n/i18n';
import { attachPointer } from './input/pointer';
import { clearLabelCache } from './render/labels';
import { View } from './render/view';
import { clearSave, deleteSlot, exportFile, hasSave, importFile, listSlots, loadFromSlot, loadGame, loadSettings, saveGame, saveSettings, saveToSlot, type Settings } from './save/save';
import { continueEndless } from './core';
import { BUNKER, VETERAN } from './data/balance';
import { cityName as cityNameOf } from './ui/hud';
import { toast } from './ui/components';
import { factionIdOf, techIcon, techT } from './ui/terms';
import { Fx } from './ui/fx';
import { Barks } from './ui/barks';
import { Dispatches } from './ui/dispatch';
import { Hud, cityName, unitName } from './ui/hud';
import {
  slotsDialog, confirmDialog, detailsDialog, diplomacyDialog, gameOverScreen, grandDialog, handoverScreen, mainMenu, pauseMenu,
  researchDialog, rewardDialog, type ScreenHost,
  openIntro, firstStartPrologue,
} from './ui/screens';
import { TUTORIAL_CONFIG, Tutorial } from './ui/tutorial';
import { Minimap } from './ui/minimap';
import { XrSession } from './xr/xr';
import { shipWorkToast, truceHeadline } from './ui/mothership';
import { ObjectivePanel, bossToast, campaignResult, objectiveToast, ruinToast, waveToast } from './ui/campaign';
import { plansToast } from './ui/temple';
import { showCorruption, showRandomEvent } from './ui/events';
import { opNotice } from './ui/aiOps';
import { shadowToast } from './ui/shadowFleet';
import { sparkToast } from './ui/divineSpark';
import { academyToast } from './ui/academy';
import { hackToast } from './ui/hacking';

function boot() {
  const app = document.getElementById('app')!;
  const canvas = document.getElementById('scene') as HTMLCanvasElement;
  const root = document.getElementById('ui')!;
  const settings: Settings = loadSettings();
  setLanguage(settings.lang ?? detectLanguage());

  let view: View;
  try {
    view = new View(canvas);
  } catch {
    root.innerHTML = `<div class="screen"><div class="panel form"><p>${t('errors.webgl')}</p></div></div>`;
    return;
  }
  const game = new Controller(view);
  const fx = new Fx(root, view);
  const barks = new Barks(root, view);
  const dispatches = new Dispatches(root, () => game.viewer);
  let tutorial: Tutorial | null = null;
  let menuNode: HTMLElement | null = null;
  const xr = new XrSession(view, game);
  // im Tutorial und in XR keine Funksprueche / no dispatches in the tutorial and in XR
  dispatches.blocked = () => !!tutorial || view.renderer.xr.isPresenting;

  const host: ScreenHost = {
    root, game, settings,
    applySettings() {
      saveSettings(settings);
      audio.musicOn = settings.music;
      audio.effectsOn = settings.effects;
      audio.setAmbienceOn(settings.ambience);
      view.board.animations = settings.animations;
      fx.enabled = settings.animations;
      barks.enabled = settings.barks;
      dispatches.enabled = settings.dispatches;
      dispatches.animations = settings.animations;
      if (!settings.dispatches) dispatches.clear();
      app.classList.toggle('no-anim', !settings.animations);
      game.aiSpeed = settings.aiSpeed;
      view.setQuality(settings.quality);
    },
    startGame(cfg: GameConfig) {
      tutorial?.finish(); tutorial = null;
      hideMenu();
      dispatches.reset(true);
      game.newGame(cfg);
      game.autosave();
      // erster Zug eines Menschen: Lagebesprechung / first human turn: briefing
      if (game.isHumanTurn && game.state) dispatches.turnStart(game.state, game.viewer);
    },
    continueGame() {
      const s = loadGame();
      if (!s) { toast(root, t('menu.loadFailed'), 'warning'); return; }
      hideMenu();
      game.load(s);
    },
    async loadFromFile() {
      const s = await importFile();
      if (!s) { toast(root, t('menu.importFailed'), 'warning'); return; }
      hideMenu();
      game.load(s);
      saveGame(s);
    },
    exportGame() { if (game.state) exportFile(game.state); },
    saveNow() {
      if (!game.state) return;
      // nur einmal schreiben / write only once
      const ok = saveGame(game.state);
      toast(root, ok ? t('menu.saved') : t('menu.storageUnavailable'), ok ? 'save' : 'warning');
    },
    hasSave: () => hasSave(),
    openSlots(mode) {
      slotsDialog(host, listSlots(), mode, {
        save: (i) => {
          if (!game.state) return;
          const s = game.state;
          const hq = s.cities.find((c) => c.isHQ && c.owner !== null && s.factions[c.owner].human);
          const name = `${t(`factions.${(s.factions.find((f) => f.human) ?? s.factions[0]).id}.short`)}${hq ? ` · ${cityNameOf(s, hq.id)}` : ''}`;
          toast(root, saveToSlot(i, s, name) ? t('saves.saved', { n: i + 1 }) : t('menu.storageUnavailable'), 'save');
        },
        load: (i) => {
          const s = loadFromSlot(i);
          if (!s) { toast(root, t('menu.loadFailed'), 'warning'); return; }
          hideMenu();
          game.load(s);
          saveGame(s);
        },
        remove: (i) => deleteSlot(i),
      });
    },
    continueEndless() {
      if (!game.state) return;
      continueEndless(game.state);
      game.load(game.state);
      game.autosave();
    },
    startTutorial() {
      host.startGame(TUTORIAL_CONFIG);
      tutorial = new Tutorial(root, game, () => { settings.tutorialDone = true; saveSettings(settings); tutorial = null; });
      dispatches.reset(false);
    },
    xr: {
      get vr() { return xr.supported.vr; },
      get ar() { return xr.supported.ar; },
      enter: (mode) => void xr.start(mode),
    },
    pauseScene(on) { view.paused = on; },
    showMenu() {
      tutorial?.finish(); tutorial = null;
      barks.clear();
      dispatches.reset(false);
      hud.show(false);
      objectives.show(false);
      root.querySelectorAll('.screen, .overlay, .headline').forEach((n) => n.remove());
      menuNode = mainMenu(host);
      root.appendChild(menuNode);
      audio.menuMusic();
    },
  };

  const hud = new Hud(root, game, {
    openResearch: () => researchDialog(host),
    openDiplomacy: () => diplomacyDialog(host),
    openMenu: () => pauseMenu(host),
    openGrand: () => grandDialog(host),
    openDetails: () => { if (game.selected) detailsDialog(host, game.selected.x, game.selected.y); },
  });
  xr.actionsProvider = () => hud.currentActions();
  // Lagekarte: nur im Spiel sichtbar / overview map: visible in game only
  const minimap = new Minimap(root, game, () => !menuNode);
  // Einsatzziele (nur Kampagne) / objectives (campaign only)
  const objectives = new ObjectivePanel(root);
  const hideMenu = () => { dispatches.reset(false); menuNode?.remove(); menuNode = null; root.querySelectorAll('.screen').forEach((n) => n.remove()); hud.show(true); objectives.show(true); };

  let rewardOpen = false;
  let lastWeather: string | null = null;
  game.ui = {
    update() { hud.render(); objectives.render(game.state); tutorial?.check(); xr.refreshPanels(); minimap.invalidate(); },
    toast: (text, ic) => toast(root, text, ic),
    errorCode: (code) => toast(root, techT(`errors.${code}`, factionIdOf(game.state, game.viewer >= 0 ? game.viewer : game.state?.current ?? -1)), 'warning'),
    event(e, s: GameState) {
      const viewer = game.viewer;
      const fname = (i: number) => t(`factions.${s.factions[i].id}.short`);
      switch (e.t) {
        case 'contact': if (e.a === viewer) toast(root, t('events.contact', { name: fname(e.b), stars: e.stars }), 'diplomacy'); break;
        case 'capture': {
          // Fernuebernahme (NEXUS): eigene Meldung, auch fuer Zuschauer mit Sicht auf den Ort / remote takeover (NEXUS): own message, also for onlookers who see the place
          if (e.hack) { const ht = hackToast(e, s, viewer); if (ht) toast(root, ht.text, ht.icon); break; }
          if (e.faction !== viewer && e.from !== viewer) break;
          const city = cityName(s, e.city);
          // Kult: Pluenderung, Beute fuer den Kult, Warnung fuer das Opfer / cult: plunder, loot for the cult, warning for the victim
          if (e.plunder !== undefined) {
            toast(root, e.faction !== viewer ? t('cult.plunderedBy', { city, name: fname(e.faction) }) : e.plunder ? t('cult.plundered', { city, n: e.plunder }) : t('cult.plunderedEmpty', { city }), 'star');
            break;
          }
          {
            // Stuetzpunkt: die Art in der Meldung nennen / base: name the kind in the message
            const taken = s.cities.find((c) => c.id === e.city);
            toast(root, taken?.base ? t('bases.captured', { name: fname(e.faction), city, kind: t(`bases.name.${taken.base}`) }) : t(taken?.tower ? 'tower.captured' : 'events.capture', { name: fname(e.faction), city }), 'capture');
          }
          break;
        }
        // Wortwahl nach der Rasse der forschenden Fraktion / wording by the race of the researching faction
        case 'research': if (e.faction === viewer) toast(root, techT('events.research', s.factions[e.faction].id, { tech: t(`techs.${e.tech}`) }), techIcon(s.factions[e.faction].id)); break;
        case 'veteran': { const u = s.units.find((x) => x.id === e.unit); if (u && u.owner === viewer) toast(root, t('events.veteran', { unit: unitName(u), hp: VETERAN.bonusHp }), 'medal'); break; }
        case 'bunker': if (e.faction === viewer) toast(root, techT(`events.bunker${e.reward[0].toUpperCase()}${e.reward.slice(1)}`, s.factions[e.faction].id, { n: BUNKER.stars, pop: BUNKER.population }), 'star'); break;
        case 'radar': if (e.faction === viewer) toast(root, t('events.radar', { n: s.factions[viewer].radarsFound.length }), 'range'); break;
        case 'crash': toast(root, t('events.crash'), 'warning'); break;
        // Sold nicht bezahlt: Einheit desertiert / upkeep unpaid: unit deserts
        case 'deserted': if (e.faction === viewer) toast(root, t('events.deserted', { unit: t(`units.${e.unitType}`) }), 'warning'); break;
        // Korruption (Meridon, Zufallsereignis): Schlagzeile nur fuer die betroffene Fraktion / corruption (Meridon, random event): headline only for the affected faction
        case 'corruption': showCorruption(root, e, s, viewer); break;
        case 'flak': toast(root, t('events.flak', { dmg: e.dmg }), 'attack'); break;
        case 'cityUpgrade': if (e.faction === viewer) toast(root, t('events.cityUpgrade', { name: t(`cityUpgrades.${e.upgrade}`), city: cityName(s, e.city) }), 'city'); break;
        case 'turn': {
          if (e.weather && e.weather !== lastWeather && s.factions[e.faction].human) {
            // Hoehle: 'klar' heisst dort 'ruhig' / cavern: 'clear' means 'calm' there
            const wk = e.weather === 'clear' && s.config.theme === 'cavern' ? 'calm' : e.weather;
            if (lastWeather !== null || e.weather !== 'clear') toast(root, `${t(`weather.${wk}`)}: ${t(`weather.${wk}Desc`)}`, ({ clear: 'sun', calm: 'sun', rain: 'rain', snow: 'snow', wind: 'wind', dust: 'storm', meteor: 'lightning', acid: 'rain', quake: 'warning' } as Record<string, string>)[wk]);
            lastWeather = e.weather;
          }
          break;
        }
        case 'barrierHit': { const u = s.units.find((x) => x.id === e.unit); if (u && (u.owner === viewer || s.tiles[e.y * s.size + e.x].barrier?.owner === viewer)) toast(root, t('events.barrierHit'), 'shield'); break; }
        // Konter: Minen und Flak / counters: mines and flak
        case 'mineHit': if (e.owner === viewer || s.current === viewer) toast(root, t('events.mineHit', { dmg: e.dmg }), 'warning'); break;
        case 'aaFire': toast(root, t('events.aaFire', { dmg: e.dmg }), 'attack'); break;
        case 'uprising': toast(root, t('events.uprising', { city: cityName(s, e.city) }), 'warning'); break;
        case 'peace': if (e.a === viewer || e.b === viewer) toast(root, t('events.peace', { a: fname(e.a), b: fname(e.b) }), 'diplomacy'); break;
        case 'peaceOffer': if (e.to === viewer) toast(root, t('events.peaceOffer', { name: fname(e.from) }), 'diplomacy'); break;
        case 'peaceDeclined': if (e.to === viewer) toast(root, t('events.peaceDeclined', { name: fname(e.from) }), 'diplomacy'); break;
        case 'breakAnnounced': if (e.to === viewer) toast(root, t('events.breakAnnounced', { name: fname(e.from) }), 'warning'); break;
        case 'war': if (e.a === viewer || e.b === viewer) toast(root, t('events.war', { a: fname(e.a), b: fname(e.b) }), 'warning'); break;
        case 'embassy': if (e.from === viewer || e.to === viewer) toast(root, t('events.embassy', { name: fname(e.from === viewer ? e.to : e.from) }), 'city'); break;
        case 'unlockGrand': if (e.faction === viewer) toast(root, t('events.grandUnlocked', { name: t(`grand.${e.id}`) }), 'grand'); break;
        case 'grandProject': if (e.faction === viewer) toast(root, t('events.grandBuilt', { name: t(`grand.${e.id}`) }), 'grand'); break;
        case 'connected': { const c = s.cities.find((x) => x.id === e.city); if (c && c.owner === viewer) toast(root, t('events.connected', { city: cityName(s, e.city) }), 'move'); break; }
        case 'eliminated': toast(root, t('events.eliminated', { name: fname(e.faction) }), 'warning'); break;
        case 'convert': toast(root, t('events.convert'), 'heal'); break;
        // Heiliges Alvenia: neue Suender und Maertyrer-Segen / Holy Alvenia: new sinners and Martyr's Blessing
        case 'sin': if (e.fresh) toast(root, t('sin.toast', { faction: fname(e.faction), deed: t(`sin.deed.${e.deed}`) }), 'sin'); break;
        case 'blessing': if (e.faction === viewer || viewer < 0) toast(root, t('blessing.toast', { n: e.units.length }), 'bless'); break;
        case 'randomEvent': showRandomEvent(root, e, s, viewer); break;
        // Wunder: fuer Besitzer, Kontakte und alle, die das Feld kennen / wonders: for the owner, contacts and anyone who knows the tile
        case 'wonder': {
          const seen = viewer < 0 || e.faction === viewer || s.factions[viewer].contacts.includes(e.faction) || s.factions[viewer].explored[e.y * s.size + e.x] === 1;
          if (!seen) break;
          const key = { started: 'events.wonderStarted', phase: 'events.wonderPhase', interrupted: 'events.wonderInterrupted', destroyed: 'events.wonderDestroyed' }[e.what];
          toast(root, t(key, { name: fname(e.faction), wonder: t(`units.${e.kind}`) }), e.what === 'interrupted' || e.what === 'destroyed' ? 'warning' : 'trophy');
          break;
        }
        case 'objective': objectiveToast(root, s, e.index, e.bonus, e.status); break;
        case 'wave': waveToast(root, s, e.faction, e.count); break;
        case 'ruin': ruinToast(root, s); break;
        case 'shipWork': shipWorkToast(root, s, e, viewer); break;
        // m2: die Waffenruhe bricht, Schlagzeile und Funkspruch des Anfuehrers, der die erste Probe nahm
        // m2: the truce breaks, headline and a dispatch from the leader who took the first sample
        case 'truceBroken':
          truceHeadline(root, s, e, viewer);
          if (e.faction !== viewer) dispatches.say(s.factions[e.faction].id, 'angry', t('mothership.truceLine'));
          break;
        // Kriegsplaene (m4) / war plans (m4)
        case 'plans': plansToast(root, s, e, (f, text) => dispatches.say(f, 'angry', text)); break;
        // Meteorschauer und Saeureregen: Bescheid, wenn eigene Einheiten getroffen sind / meteors and acid rain: tell when own units are hit
        case 'weatherHit': {
          const own = e.hits.filter((h) => s.units.find((u) => u.id === h.unit)?.owner === viewer).length;
          if (own) toast(root, t(`events.${e.kind}`, { n: e.hits.length, own }), e.kind === 'acid' ? 'rain' : 'lightning');
          break;
        }
        // Verdan-Verteidigungslinie erwacht (fuer alle sichtbar) / Verdan defence line wakes up (visible to everyone)
        case 'verdanActive': toast(root, t('events.verdanActive'), 'warning'); break;
        // Geschuetzstellung feuert auf eigene Einheiten / gun emplacement fires at own units
        case 'turretFire': if (e.owner !== undefined && e.victim === viewer) toast(root, t('emplacement.fires', { name: fname(e.owner), dmg: e.dmg }), 'range'); break;
        // eigene Geschuetzstellung geschleift (Gebiet verloren) / own gun emplacement razed (territory lost)
        case 'emplacementLost': if (e.faction === viewer && e.reason === 'territory') { const st = hackToast(e, s, viewer) ?? shadowToast(e, s, viewer); toast(root, st ? st.text : t('emplacement.lost'), 'warning'); } break;
        // Hacken (NEXUS): gehackter Ort, uebernommene und zurueckgekehrte Einheiten / hacking (NEXUS): hacked place, taken-over and returned units
        case 'hijack': case 'hijackEnd': case 'cityHack': { const ht = hackToast(e, s, viewer); if (ht) toast(root, ht.text, ht.icon); break; }
        // Schattenflotte (Meridon): Raketenstart, Brand, Sabotage, Radar / shadow fleet (Meridon): rocket launch, fire, sabotage, radar
        case 'siloLaunch': case 'fireHit': case 'sabotage': case 'radarSweep': { const st = shadowToast(e, s, viewer); if (st) toast(root, st.text, st.icon); break; }
        // Goettlicher Funke (Alvenia): fuer alle, die Geschuetz oder Flaeche sehen / Divine Spark (Alvenia): for everyone who sees the gun or the area
        case 'divineSpark': { const st = sparkToast(e, s, viewer); if (st) toast(root, st.text, st.icon); break; }
        case 'boss': bossToast(root, s, e, (f, text) => dispatches.say(f, 'angry', text)); break;
        // Schwebende Akademie, Schild, Posten, Beamer (Velkar) / floating academy, shield, post, beamer (Velkar)
        case 'academy': case 'shield': case 'post': case 'beam': case 'module': case 'intercept': case 'hull': { const a = academyToast(e, s, viewer); if (a) toast(root, a.text, a.icon); break; }
        // Orbitallaser: fuer alle, die den Einschlag sehen / orbital laser: for everyone who sees the impact
        case 'orbitalStrike':
          if (viewer < 0 || e.faction === viewer || e.tiles.some((p) => s.factions[viewer].explored[p.y * s.size + p.x] === 1)) toast(root, t('orbital.toast', { name: fname(e.faction) }), 'satellite');
          break;
      }
      dispatches.onEvent(e, s);
    },
    fx: (kind, x, y, text) => { if (game.state) fx.show(game.state, kind, x, y, text); },
    afterCommand(events) { if (game.state) barks.onEvents(game.state, events, game.viewer, new Map()); },
    unitSelected(u) { if (game.state) { audio.unitVoice(u.type, game.state.factions[u.owner].id); barks.say(game.state, u, barks.situation(game.state, u) ?? 'select'); } },
    turnStarted() { if (game.state) { barks.onTurnStart(game.state, game.viewer); dispatches.turnStart(game.state, game.viewer); } },
    // grosse KI-Operation gegen den Betrachter, nur wenn er beteiligte Einheiten sieht / big AI operation against the viewer, only if they see units involved
    aiOperation(n, s) {
      const o = opNotice(n, s, game.viewer);
      if (!o) return;
      const name = t(`factions.${s.factions[o.faction].id}.short`);
      const target = s.units.find((u) => u.id === o.unit);
      toast(root, t(`aiOps.${o.key}`, { name, city: o.city !== undefined ? cityName(s, o.city) : '', unit: target ? t(`units.${target.type}`) : '' }), 'warning');
    },
    handover: (f) => handoverScreen(host, f),
    confirm: (text, ok) => confirmDialog(host, text, ok),
    gameOver: () => { if (game.state?.campaign) campaignResult(host); else gameOverScreen(host); clearSave(); },
    rewards() {
      if (rewardOpen || !game.isHumanTurn) return;
      const s = game.state!;
      if (!s.pendingRewards.some((p) => s.cities.find((c) => c.id === p.cityId)?.owner === s.current)) return;
      rewardOpen = true;
      if (xr.active) { xr.showRewards(() => { rewardOpen = false; game.ui.rewards(); }); return; }
      rewardDialog(host, () => { rewardOpen = false; game.ui.rewards(); });
    },
  };

  attachPointer(view, canvas, {
    tap: (cx, cy) => {
      const p = view.board.pick(view.raycaster(cx, cy));
      if (p) void game.tapTile(p.x, p.y);
    },
    longPress: (cx, cy) => {
      const p = view.board.pick(view.raycaster(cx, cy));
      if (p && game.state) detailsDialog(host, p.x, p.y);
    },
  });
  // Orbitallaser: die Vorschau folgt dem Mauszeiger / orbital laser: the preview follows the mouse pointer
  canvas.addEventListener('pointermove', (e) => {
    // Raketensilo ebenso / rocket silo likewise
    // Goettlicher Funke ebenso / Divine Spark likewise
    if (!(game.orbitalMode || game.siloFrom || game.sparkUnit !== null) || e.pointerType !== 'mouse' || e.buttons) return;
    const p = view.board.pick(view.raycaster(e.clientX, e.clientY));
    if (p && game.sparkUnit !== null) game.aimSpark(p.x, p.y);
    else if (p && game.siloFrom) game.aimSilo(p.x, p.y);
    else if (p) game.aimOrbital(p.x, p.y);
  });
  window.addEventListener('resize', () => { view.resize(); hud.render(); });
  window.addEventListener('keydown', (e) => {
    if (!game.state || menuNode || root.querySelector('.overlay')) return;
    if (e.key === 'q' || e.key === 'Q') view.rotate(-1);
    else if (e.key === 'e' || e.key === 'E') view.rotate(1);
    else if (e.key === '+') view.setZoom(view.zoom * 1.25);
    else if (e.key === '-') view.setZoom(view.zoom / 1.25);
    else if (e.key === 'Enter') void game.endTurn();
    else if (e.key === 'Escape') { if (!dispatches.dismiss()) { game.clearSelection(); hud.render(); } }
  });
  // Karten-Beschriftung (aria-label) aus i18n / map canvas label (aria-label) from i18n
  const labelCanvas = () => canvas.setAttribute('aria-label', t('hud.mapLabel'));
  labelCanvas();
  onLanguageChange(() => { clearLabelCache(); labelCanvas(); game.refresh(); hud.render(); objectives.render(game.state); xr.refreshPanels(); });
  document.addEventListener('pointerdown', () => audio.unlock(), { once: true });
  document.fonts?.ready.then(() => { clearLabelCache(); if (game.state) game.refresh(); });
  window.addEventListener('pagehide', () => game.autosave());

  host.applySettings();
  hud.show(false);
  host.showMenu();
  // Intro bei jedem Start des Spiels, ueberspringbar; danach beim allerersten Start der Prolog
  // the intro on every start of the game, skippable; after it the prologue on the very first start
  openIntro(host, () => firstStartPrologue(host));
  void xr.detect().then(() => { if (menuNode) { const fresh = mainMenu(host); menuNode.replaceWith(fresh); menuNode = fresh; } });
  (window as unknown as { __game: Controller }).__game = game;
}

// Nur Entwicklung: Exportseite des Intro-Videos (scripts/intro-export.mjs), sonst das Spiel
// development only: export page of the intro video (scripts/intro-export.mjs), otherwise the game
if (import.meta.env.DEV && new URLSearchParams(location.search).has('intro-export')) {
  void import('./intro/export').then((m) => m.bootExport(new URLSearchParams(location.search)));
} else boot();
