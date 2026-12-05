# Welt-Baukasten des Anime-Schnitts / world kit of the anime cut

Nur Film (Blender-Seite, `tools/intro-film/fv/`); das Spiel bleibt unberuehrt. Mit diesem Baukasten sind die Orte der
Akte I und II gebaut (Meridon, Stillstand, Verteilungskriege); die Heimaten der Fraktionen und die Sternfall-Wueste
sollen mit denselben Werkzeugen entstehen. English below: [English](#english).

## Bausteine

| Datei | Inhalt |
|---|---|
| `fv/world.py` | Netzbauer `MeshB` (Quader, Daecher, Drehkoerper, Staebe, Karten; Eckenfarbe, Fassaden-UV, Lichtdaten), Tusche als Huelle mit Staerke nach Entfernung (`add_ink`, je Ecke; `mb.ink` fuer duenne Teile), Materialien `arch_mat` (Fassade mit schaltbaren Fenstern), `sprite_mat` (Karten, Lichthoefe), `flat_mat`; Uhr (`clock`), Dunst (`haze`) |
| `fv/scenery.py` | gemalte Fassadenfelder (`FACADES`: res, grand, office, ware, shop, slit, glass, plain), `facade_mats`, Spiegelbilder (`mirror`), `Water`, Kielwasser, Malgrund `Canvas` und `ground` fuer Boeden |
| `fv/atmo.py` | Himmel (`sky`: Verlauf, Sonne, Kumulus, Wolkenbaender, Sterne, Landschichten), `haze_bank`, `shafts`, Rauch (`Trail` gemalt, `Smoke` als Ballen), `puff_atlas`, `Cards`, `Burst`, `Particles` (Asche, Glut, Regen/Schnee, Atem), `Birds`, `Flag`, Menschen als Silhouetten (`people_atlas`, `people`) |
| `fv/arch.py` | Architektur: `block`, `tower`, `warehouse`, `bank`, `lighthouse`, Kran, `bridge`, `quay`, `lamp`, `freighter`, `sailship`, `boat`, `jetty`, `tram`, `crates`; `Palette` |
| `fv/props.py` | Kriegslandschaft und Requisiten: `war_height` (Krater, Graeben), `ruin_wall`, `rubble`, `dead_tree`, `wire_fence`, `tanker`, `barrier`, `chain`, `bronze_gate`, `dead_lamp`, `Fire` |
| `fv/meridon.py` | der Ort Meridon als Klasse (Hafen, Bank, Terrassenstadt, ferne Viertel, NEXUS) mit Abschaltzeit je Viertel |
| `fv/people.py`, `fv/poses_people.py` | Menschen der alten Welt als Filmfiguren: Besetzung, Menge, Fahne, Posen und Schleifen (Abschnitt Menschen) |
| `fv/shots/anime/a01.py … b04.py`, `a04a.py` | die Einstellungen; `acts.py` schneidet Akt I und II |

## Einen Ort bauen (Reihenfolge)

1. **Bild zuerst.** Standpunkt, Brennweite, Schwenk festlegen, bevor gebaut wird: Was ist der Mittelpunkt, was steht
   vorn, was in der Mitte, was hinten? Der Ort wird fuer diese Kamera gebaut, nicht als Modell fuer alle Seiten.
2. **Licht.** `s.sunlight(rot=A.sun_rot(az, el))` und `s.toon.set_light(Schatten, Mitte, Licht)` (drei Faktoren auf die
   Grundfarbe, aus Tokens gemischt). Die Lichtrichtung der Baender darf von der gemalten Sonne abweichen (A02: Sonne im
   Bild bei -34 Grad, Bandlicht von links bei -102 Grad), damit die Fassaden zur Kamera Form bekommen. Schwellen
   `s.toon.t1/t2` verschieben, wenn eine wichtige Flaeche im falschen Band liegt.
3. **Gelaende.** Hoehenfunktion `h(x, y)`; `Canvas` in Draufsicht bemalen (Strassen, Fugen, Gleise, Pfuetzen, Krater,
   Spuren, Schatten der Karten-Figuren), `S.ground(...)`. Nie eine einfarbige Flaeche: drei Toene (dunkel, mittel, hell).
   Nahe Flaechen brauchen 15-35 Bildpunkte je Meter im Malgrund, ferne 3-5.
4. **Architektur.** `mb = W.MeshB()`, Bauwerke mit `mb.push(x, y, z, rot)` … `mb.pop()` setzen, je Tiefenschicht ein
   Netz (vorn mit Tusche, hinten ohne): `mb.build(shot, name, S.facade_mats(shot), ink=1.3, cam=Standpunkt)`.
   Fenster: `mb.dens` = Anteil leuchtender Scheiben, `mb.off` = Abschaltzeit (Uhr in Sekunden, `W.NEVER` = immer an).
   Vielfalt kommt aus dem Zufallsgenerator je Bauwerk; Wahrzeichen einzeln setzen. Der Mittelpunkt muss frei gegen den
   Himmel stehen: Reihen dahinter niedriger halten.
5. **Wasser.** `S.Water(...)` (Verlauf nah-fern, Glanzbahn, Wellenstriche, ruhige Bahnen), darunter
   `S.mirror(shot, objekte, stretch=1.45)`; bewegte Objekte je Bild mit `S.mirror_follow` nachfuehren.
6. **Himmel.** `AT.sky(shot, name, centre, grad=…, sun=…, glow=…, clouds=…, bands=…, land=…)`: je Akt nach dem Farbskript.
7. **Atmosphaere.** `W.haze(...)` zuletzt (setzt den Dunst aller Materialien), `AT.haze_bank` zwischen den Reihen,
   Rauch, Staub, Teilchen, Voegel, Fahnen.
8. **Leben.** Im `update(t)`: Kamera, `W.clock(t)`, alles Bewegte. Nichts steht still: Schiffe, Kraene, Fahnen, Rauch,
   Wasser, Voegel, Bahnen, Flackern.
9. **Pruefen** (Abschnitt Pruefliste), dann rendern.

Geruest einer Einstellung:

```python
def build():
    s = L.Shot(6.0)
    s.cam.data.lens, s.cam.data.clip_start, s.cam.data.clip_end = 40, 4.0, 16000.0
    rot, d = A.sun_rot(-102.0, 10.0); s.sunlight(rot=tuple(rot)); s.toon.set_light(schatten, mitte, licht)
    mats = S.facade_mats(s, glass=A.cmix('sunDusk', 'sky700', 0.45))
    mb = W.MeshB(); mb.push(0, 100, 0); AR.block(mb, R, 22, 18, 5, pal); mb.pop()
    mb.build(s, 'stadt', mats, ink=1.3, cam=CAM)
    AT.sky(s, 'sky_x', (CAM[0], CAM[1], 0), grad=[...], sun=(az, el), glow=(...), bands=[...])
    W.haze(s, A.cmix('hazeDusk', 'yellow400', 0.12), start=250, dist=640, amount=0.9, hfloor=0.55, hscale=110)
    def update(t):
        s.look(pos(t), ziel(t)); W.clock(t)
    s.on(update); return s
```

## Schichten und Dunst

- Jedes Bild hat **Vordergrund, Mitte, Hintergrund** und einen gemalten Himmel. Der Vordergrund ist dunkel und gross
  (Steg, Wrack, Laterne, Ruecken), die Mitte traegt die Geschichte, der Hintergrund verblasst.
- `W.haze`: `start` = bis hier klar, `dist` = Entfernung fuer 63 % Dunst, `amount` = Obergrenze, `hfloor`/`hscale` =
  nach oben duenner (Fuesse der Haeuser im Dunst, Daecher klar). Richtwerte: Totale am Abend 250 / 640 / 0,9;
  Nacht 220 / 800 / 0,9; Staub 20 / 230 / 0,93; Nahszene 3 / 36 / 0,5.
- Die Dunstfarbe ist die Farbe des Himmels am Horizont. Fenster und Lampen behalten einen Teil ihrer Kraft (`keep`).
- Tuschelinien: am Tag verblassen sie etwas frueher als die Flaechen; in der Nacht und im Staub `ink=` kleiner setzen
  (0,4-0,86), sonst stehen helle Linien auf dunklen Flaechen.
- Dunstbaenke (`AT.haze_bank`) sparsam: jede ist eine bildbreite durchscheinende Flaeche und kostet Zeit; Deckung 0,08-0,3.
- Durchscheinende Objekte werden nach dem Abstand ihres Ursprungs sortiert, nicht je Flaeche: Karten in einem Netz von
  hinten nach vorn anlegen; ein Lichthof, der hinter Figuren liegen soll, bekommt einen Ursprung weit hinten (A03).

## Menschen

Seit Stufe A3 sind Menschen Figuren aus dem Figuren-Baukasten (FILM-GUIDE), sobald sie groesser als etwa 60 Bildpunkte
im Bild stehen. Die Garderobe der alten Welt liegt in `web/figureCivil.ts` (eine Tabelle je Person: Koerperbau, Kleid,
Gesicht, Haar, Hut; Requisiten an eigenen Knochen `propR`, `propL`, `load`), alles in einem Atlas `fig-civil`.

| Baustein | Inhalt |
|---|---|
| `web/figureCivil.ts` | Personen `worker, docker, porter, clerk, citizen, banker, gent, oldman, lady, mother, matron, boy, girl, soldier` (je voll und `_c` fuer die Menge), Varianten mit Glas, Stock, Gewehr, Feder (`fig_civil_scribe`: nur der Arm), Fahne `fig_civil_flag`, Koepfe fuer Nahaufnahmen (`fig_civil_banker_head`, `fig_civil_boy_head` mit Mienen als eigene Atlanten, Brillenglaeser `lensA/B/C`) |
| `fv/people.py` | `CAST`, `person()` (bewegliche Figur), `recolour()` (Kleidung je Person umfaerben: `top, bottom, hat, second, skin, hair`), `Crowd` (drei Entfernungsklassen), `Flag` (Tuch im Wind, folgt einer Hand), `reach()` (Hand auf ein Ziel stellen) |
| `fv/poses_people.py` | Posen (`WAIT_*`, `FIST`, `KNOCK`, `CARRY`, `PUSH`, `LIFT`, `GLASS`, `TOAST`, `RAIL`, `STICK`, `MOTHER`, `CHILD_HELD`, `CROUCH*`, `CHARGE`, `AIM*`, `BEARER*`, `HIT`, `WRITE`), Schleifen (`idle`, `pump`, `knock`), Gangarten (`walk`, `run`), `mirror()` |
| `fv/shots/anime/peoplesheet.py` | Kontrollboegen: `FV_SHEET=cast, set, poses1..4, busts1, busts2, one, face, hands` |

```python
crowd = PE.Crowd(s, CAM, near=9.0, mid=19.0, full=5.0, mid_lod=0.32, far_ratio=0.3, mid_shadow=13.0)
crowd.add('mother', (x, y, z), rot=186, pose=PP.MOTHER, colours={'top': mantel, 'hat': rot_}, layers=[...])
crowd.build(); ... crowd.update(t)          # nah: bewegliche Figuren mit PP.idle, dahinter gebackene Kopien
boy = PE.person(s, 'boy', loc=..., rot=-56, pieces=['fig_civil_boy_body', 'fig_civil_boy_head'])
REACH, err = PE.reach(boy, PP.mirror(PP.CROUCH_REACH), ziel, mark='gripL', side='L', slide=True)
```

- Export: `node tools/intro-film/export-models.mjs --quality film --out tools/intro-film/.cache/world/models --only fig_civil_...`
  (alle rund 50 Modelle in 90 s). Aendert sich die Zellenliste des Atlas (neues Gesicht, neue Zelle), muessen ALLE
  `fig_civil_*` neu exportiert werden; neue Personen mit vorhandenem Gesicht aendern die Packung nicht.
- Wahrer Massstab: Koerperhoehen in `PE.CAST` (Mann 1,72 bis 1,80 m, Frau 1,60 bis 1,66 m, Kinder 1,10 und 1,20 m).
- Im Gegenlicht und in der Nacht bleiben die Figuren fast Silhouetten: dunkle Mantelfarben, `A.rim_units` in der
  Lichtfarbe. Schatten der Menge brauchen feine Schattenkarten (`s.sun.data.shadow_maximum_resolution = 0.02..0.03`,
  `shadow_filter_radius = 1.0`), sonst stehen Treppenkanten im Bild.
- Laufende Figuren: Schrittlaenge an die Geschwindigkeit binden (B03: `speed = 2.5 m * rate`), sonst gleiten die Fuesse.
- Aus der Untersicht verdeckt eine Steinbalustrade Menschen bis zum Scheitel: Gelaender aus duennen Staeben (A03).
- Harte Wechsel statt Ueberblendungen (Mienen `fig.face(..., step=True)`, Brillenglaeser als Teile ein- und ausblenden).
- Ferne Figuren unter der Karten-Grenze, die trotzdem Koerper haben sollen (Steg in A02): `PE.Crowd(near=0.0, mid=400.0,
  sway=0.0)` backt alle; die Linienbreite wird dann fuer die eigene Entfernung jeder Figur gebacken. `crowd.objects`
  gibt die Kopien fuer `S.mirror`.
- Lasten auf der Schulter verdecken von schraeg hinten den Kopf: Knochen `load` weit genug aussen, Figur in Gehrichtung
  drehen (sonst seitlicher Krebsgang) und vor dem Rendern von hinten pruefen (`FV_SHEET=one FV_ROT=180`).
- Gesichter gross im Bild: die ganze Miene zeigen (Stirn bis Kinn), nicht nur die Augen; Falten, die unter einem Bart
  herauslaufen, wirken wie Faeden.

Ferne Trupps (unter 60 Bildpunkten) bleiben Karten: `AT.people_atlas(...)` malt Silhouetten (gent, lady, carry, push,
stand, woman, fist, child, soldier, run, bearer, hat, lean, old) mit Lichtsaum, `AT.people` stellt sie auf. Karten
werfen keinen Schatten.

Rauchsaeulen als gezeichnetes Volumen: `AT.Column` (ein Band entlang der Rauchbahn mit einem gemalten Ballenbild in
drei flachen Toenen, das je Bild nach oben laeuft) statt gestapelter `AT.Trail`-Karten mit Randlinie (B03).

## Pruefliste

- Liest man die Geschichte in einer Sekunde (Reichtum; die Lichter gehen aus; Krieg)?
- Ein klarer Mittelpunkt, frei gegen Himmel oder Licht; die Kamerafahrt fuehrt zu ihm.
- Vordergrund, Mitte, Hintergrund vorhanden; kein leeres Bilddrittel, keine einfarbige Flaeche.
- Massstab stimmt: Menschen, Laternen, Tueren im Bild.
- Farben aus dem Farbskript des Akts, ein warmer oder kalter Akzent gegen die Grundstimmung.
- Keine Wiederholung, die auffaellt (Tuerme, Fensterraster, Ballenketten im Rauch).
- 1:1-Ausschnitte ansehen: Tusche nicht dicker als die Form (duenne Teile `mb.ink = 0.3`), keine hellen Linien auf
  dunklen Flaechen, keine Flimmerkanten (`clip_start` so gross wie moeglich: 4 m fuer Totalen).
- Zwei aufeinanderfolgende Bilder vergleichen (Flackern), Anfangs- und Endbild der Fahrt ansehen.
- Bewegt sich etwas in jeder Schicht?

## Rendern und Zeiten

```bash
PY=…/bpyenv/bin/python; cd tools/intro-film
FV_QUALITY=anime FV_CACHE=$PWD/.cache/world FV_SAMPLES=6 FV_SHADOW=0.5 FV_SHADOW_MAX=0.05 FV_RESUME=1 \
  EGL_PLATFORM=surfaceless $PY render.py --shot anime.a02          # Bilder nach .cache/world/frames/anime.a02
… --stills 0,3,6 --scale 0.5                                       # Vorschau einzelner Zeitpunkte (FV_SKY=0.5: kleiner Himmel)
python3 acts.py --frames .cache/world/frames --out ZIEL            # act1.mp4, act2.mp4, sheet.jpg, Standbilder
```

Gemessen auf 4 Kernen ohne GPU (llvmpipe), 1920x1080, ein Prozess (ein zweiter bringt nichts, llvmpipe nutzt alle
Kerne; je Prozess rund 2,5 GB Speicher):

| | s je Bild |
|---|---|
| A02, 8 Proben, feine Schatten (1,0 / 0,01) | 41 |
| A02, 8 Proben, Schatten 0,5 / 0,05 | 24 |
| A02, 6 Proben, Schatten 0,5 / 0,05 (verwendet; 144 Bilder, waehrend ein zweiter Lauf die Kerne teilte) | 27,7 im Mittel (16,5 allein bis 45) |
| A02, 5 Proben, Schatten 0,5 / 0,05 | 14 |
| 5 Proben (verwendet): A04 / B03 / B01 / B02 / A03 / B04 / A01 | 17,2 / 28,9 / 13,2 / 8,9 / 27,5 / 10,8 / 7,8 |

Die feinen Schatten des Filmprofils (0,01 m je Schattenpunkt) sind fuer Totalen unnoetig und in Nahszenen sehr teuer
(A03: 90 s statt 11 s je halbem Vorschaubild); 0,5 / 0,05 sieht gleich aus. Ab 5 Proben ist die Kantenglaettung der
Tuschelinien nicht mehr von 8 zu unterscheiden. Szenenaufbau 3-15 s, der Himmel wird einmal gemalt (10-40 s) und liegt
dann im Cache (`paint/`). Bilder rund 2-2,6 MB je PNG; alle 792 Bilder der beiden Akte brauchten rund 4,3 Stunden Rechenzeit
(waehrend ein zweiter Lauf des Figuren-Baukastens dieselben Kerne nutzte) und 1,6 GB.

## Hinweise fuer die naechsten Orte

- **Korvat (Getreidesteppe, Fabriken):** `AT.sky` mit Kumulusbaenken wie A02, Felder als `Canvas`-Streifen, Fabriken aus
  `AR.warehouse` und Schloten (`mb.cyl`), Rauch als `AT.Trail`, Kolonnen als Spielmodelle; Staub wie B03.
- **Dravon (Festung, Nacht, Regen):** Mauern aus `mb.box` mit `plain`/`slit`, Scheinwerfer als `AT.shafts` (additiv),
  Regen `AT.Particles(mode='streak')`, Pfuetzen im Malgrund, Nachtlicht wie A04/B01.
- **Velkar (Eis, Polarlicht):** Himmel mit eigenem `post`-Maler fuer das Polarlicht, Eis als `Canvas` mit hellen
  Spiegelflaechen, Tuerme `AR.tower(style='glass')`, Lichtfarben ueber `win_cols`.
- **Alvenia (Kathedrale, Berge):** Berge als `land`-Schichten plus ein Gelaendenetz, Kathedrale aus `mb.revolve`
  (Kuppeln), `AR.tower(crown='spire')`, Lichtsaeule als additive Karte, Lichtfinger `AT.shafts`.
- **Meridon heute:** `fv/meridon.py` mit anderem Licht; Inselbasis aus `AR.quay`, Kraenen, Werfthallen.
- **Sternfall-Wueste:** Duenen als Hoehenfunktion, `Canvas` mit Windrippen, Hitzedunst (`hfloor` nahe 1, heller Dunst),
  Truemmerspuren im Himmel ueber `post`.

Neue Farben waren nicht noetig: alles ist aus vorhandenen Tokens gemischt (`A.cmix`).


## Akt III Verdan (Stufe C1)

| Baustein | Inhalt |
|---|---|
| `web/figureVerdan.ts` | Banner der fuenf Voelker (`fig_verdan_banner_<volk>`: Stange 4,6 Einheiten, Knauf je Volk, Tuch mit Feld, Borte und Emblem aus `emblems.ts`, Umriss je Volk: Fransen, Schwalbenschwanz, Spitzen, Wimpel) und das Reichsbanner `fig_verdan_realm` (verdanRed, weisser Ring mit fuenf Sternen, ohne Stange fuer die Leine); ein Atlas `fig-verdan` |
| `fv/verdan.py` | `uniform(volk)` (Umfaerben des Zivilsoldaten), `WindMix` (Tuch zwischen Haengen und Wehen: das Banner entfaltet sich), `Standard` (Banner durch beide Haende des Traegers), `Realm` (Reichsbanner an der Leine), `Rope`, `hoist_poses` / `haul_poses` (Haende mit `reach()` auf Stange und Leine), `SLEEP_SIT`, `snore`; das gemeinsame Land: `hill`, `paint_land` (Wiese, Hang, Felder mit Furchen und Hecken, Wald, Fluss, Strassen an Weltkoordinaten), `land`, `village`, `trees` |
| `fv/verdan_props.py` | gezeichnete Requisiten: `crate` (Bretter, Leisten, Strebe, Schablonenzeichen), `bush` (runde Kugeln statt Achtecke), `rustication`, `pilaster`, `cornice`, `console` (Volute statt gestufter Kloetze), `wall_lamp`, `poster_image`, `stains_image`, `chalk_stick` |
| `fv/shots/anime/c01.py`, `c02.py`, `c03.py` | Banner auf dem Huegel, Kartentisch mit Kreidegrenze, stilles Land mit Stromleitung |

- Die Kreide in C02 ist ein RGBA-Bild (Korn, Bruchkante, Aussetzer, Staub) plus ein zweites Bild mit dem Weg entlang
  des Strichs je Bildpunkt; das Material vergleicht ihn mit dem Wert `progress`. F03 (Akt VI) kann dasselbe Bild
  verschmieren: `chalk_path()` und `paint_chalk()` liefern Linie und Weg, die Karte `paint_map()` dieselbe Welt.
- Das Reichsbanner, die Banner und die Figuren auf ihren Sockeln (C02) sind dieselben Modelle in drei Groessen; fuer
  F04 (Titel) stehen sie fertig.

### Stufe C2 (zweite Runde Akt III, Nacharbeit Akt I-II)

| Baustein | Inhalt |
|---|---|
| `fv/verdan_troops.py` | `troop(shot, volk, ...)`: die echten Soldaten der fuenf Voelker (`fig_korvat_guard`, `fig_dravon_rifle`, `fig_velkar_trooper`, `fig_alvenia_paladin`, `fig_meridon_sailor`, dazu `fig_meridon_marine`, `fig_velkar_tech`) als `Troop` mit Koerperbau (`BUILDS`: plain, heavy, lean als Massstab je Knochen), Gesichtsvariante (Atlas `-f1..3`) und verstecktem Handgegenstand (Knochen `prop` fast null, die Haende sind frei); Zugposen mit Gewicht `pull_poses` (heavy: legt sich zurueck, vorderes Bein gestemmt; lean: zieht nach unten in die Knie) und `pull` (Ziehen langsam, Nachgreifen schnell) |
| `fv/verdan_field.py` | gemaltes Kornfeld: `paint_tufts` (Bueschel mit Halm, Blatt, Aehre als Mandel mit Lichtseite, Kerben, Grannen, brauner Tusche; nah grob, fern dicht), `Field` (Karten von hinten nach vorn in einem Netz, eine ruhige Windwelle; kein Flimmern) |
| `fv/verdan_arch.py` | Lazarettkirche: eigene Fassadenfelder `lancet`, `belfry`, `tiles`, `slate`, `ward` (mit `mats()` hinter den Stilen von scenery.py), `roof` mit Ziegel-UV, `spire`, `buttress`, `clock`, `hospital_church` |
| `fv/verdan_wall.py` | A03: `dress_lower` (Fugengrund hinter dem Bossenwerk, Kassetten mit Rosetten, Kontorladen mit Schild und Markise, Fallrohre, Gasleitung, Lichtflecken auf Wand und Pflaster, Plakate) |
| `fv/verdan_chalk.py` | Kreide: `grain_image`, `chalk_stick` (Korn, ausgebrochene Kanten, muschelige Bruchflaeche), `Dust` (Staub an den Fingern, fallende Koerner) |
| `fv/verdan_dust.py`, `fv/verdan_truck.py` | B02: flache gezeichnete Staubbaenke (`dust_atlas`); B03: Fahrerhaus mit schraeger Scheibe und gewoelbtem Dach (`props.tanker(round_cab='curved')`) |

- Die Gesichter der Nahaufnahmen der Zivilisten (Kopfatlanten `fig-civil-<name>-head*`) zeichnen fuer aeltere Gesichter
  (age > 0.4) Wangenknochen, Traenensaecke, Stirn- und Zornesfalten, Hangebacken und einen buschigeren Schnurrbart
  (`paintCloseAge` in figureCivil.ts); die Koerperatlanten bleiben unveraendert.
- C02: die Spielfiguren sind Sockel mit Band und ein kleiner Soldat des Volkes neben der Fahne; die Fenster der Hand
  (Anflug, Halten, Abflug) ueberlappen nicht mehr.


---

<a name="english"></a>

## Heimaten der Anfuehrer (Stufe H1: Dravon, Velkar)

Die Heimaten von Akt V sind Orte wie Meridon, gebaut fuer drei Einstellungen je Volk: a) Totale der Heimat mit Heer,
b) der Anfuehrer in seiner Heimat vor seinem Heer, c) Nahaufnahme. Vorlagen: `fv/dravon.py` (Festung, Nacht, Regen) und
`fv/velkar.py` (Forschungsstadt im Eis, Polarlicht), Einstellungen `fv/shots/anime/e2a.py … e3c.py`.

| Datei | Inhalt |
|---|---|
| `fv/troops.py` | Fusstruppen in Bloecken aus den `_crowd`-Soldaten: `Ranks.block(kit, at, heading, ranks, files, march=…, officer=…, banner=…, mix=…)`, vier Entfernungsklassen, Gleichschritt (`drill`), Tempo aus der Schrittlaenge (`stride`) |
| `fv/dravon.py` | Lageplan, gemalter Hof (`paint_yard`), eigene Fassadenfelder (`_cell`, `facade_mats`), Bauteile (`tower`, `merlons`, `gun`, `barracks`, `bunker`, `floodlight`, `hanging_banner`), `Searchlight`, `Breath`, Himmel mit Gebirge (`_mountains`), `lights`, `finish`, Klasse `Dravon` |
| `fv/velkar.py` | Lageplan, Kuppeln (`dome`), `lab_tower`, `algae_tower`, `coil`, `Arc` (Lichtboegen), `Aurora` (bewegte Vorhaenge), `Glow` (Lichthof an der Figur), gemaltes Versuchsfeld mit Alpha (`paint_plaza`), Spiegeleis (`S.Water` + `S.mirror`), `bridge`, `Drones`, Klasse `Velkar` |
| `fv/shots/anime/h1sheet.py` | Spielmodelle neben einem Soldaten (`FV_SHEET=velkar|dravon`): Groesse und Zustand pruefen |
| `homelands.py` | Schnitt je Volk (MP4), Standbilder, Kontaktbogen, 1:1-Ausschnitte der Glieder, Bewegungspruefung (Aenderung je Bild, Streifen) |

**Die Kamera zuerst (wichtigste Lehre).** Steht der Anfuehrer auf einer Flaeche, die hinter ihm weiterlaeuft, verdeckt
deren Kante bei tiefer Kamera alles, was naeher als mehrere hundert Meter am Boden liegt: das Heer ist weg. Er braucht
einen schmalen Stand (Fels, Kanzel, Bug, Bruecke), hinter dem es frei abfaellt. Faustregel: Kamera 0,6 bis 0,85 m ueber
seinen Sohlen, 7 bis 8 m entfernt, Brennweite 62; der Boden ist dann ab `D = (Standhoehe + 0,6) / tan(7 Grad)`
sichtbar. Bei 8 m Standhoehe sind das 70 m, ein Soldat ist dort rund 90 Bildpunkte gross (1080p), bei 14 m Standhoehe
nur noch 50. Also: Standhoehe hoechstens etwa 8 m, die ersten Bloecke 70 bis 110 m entfernt, die Groesse des Ortes
kommt von den Bauten dahinter (Mauern 27 m, Tuerme 40 m, Kuppeln 80 m), nicht von der Hoehe des Stands. Ein Gelaender
oder eine Lauffläche vor ihm deckt einen Streifen ab (Velkar: Soldaten zwischen 77 und 121 m lagen genau hinter der
Bruecke): Deckstreifen ausrechnen, bevor das Heer gestellt wird.

**Drei Einstellungen, zwei Blickrichtungen.** a) blickt mit dem Anfuehrer (ueber seine Schulter, Kran) oder tief ueber
das Land, b) zeigt ihn von vorn: die Bloecke stehen ihm zugewandt, also sieht b) ihre Gesichter. Beide Einstellungen
zeigen verschiedene Haelften des Ortes; die Figur behaelt Standort, Drehung und Pose (`e2b.commander`, `e3b.director`),
die Heere stehen je Einstellung in einem eigenen `PLAN` nur dort, wo die Kamera hinsieht. Der Himmel laesst sich drehen
(`sky(..., turn=…)`), c) dreht das Hauptlicht zum Gesicht.

**Heer.** `T.Ranks(shot, cam, atlas='fig-<volk>-army', banner='fig_<volk>_banner', tint=…)`; `block()` backt nur die
Klassen, die der Block braucht (nah voll, bis 58 m halbe Dreiecke, bis 120 m 16 % mit Huelle, dahinter 4,5 % ohne
Tusche und ohne Schattenwurf). Stehende Bloecke: drei Haltungen je Ausruestung, Massstab +-3,5 %, Drehung +-2,5 Grad,
Offizier vor der Mitte, Fahnentraeger; Abwechslung zwischen den Bloecken ueber die Ausruestung (Dravon: Stahlhelm mit
Tornister und Bajonett auf dem Ruecken, Barett mit Gewehr bei Fuss, Offizier in Schwarz). Marsch: 24 Phasen bei einem
Schrittzyklus je Sekunde, das Standbein laeuft linear (der Fuss steht), `stride()` liefert das Tempo. Nachts
`tint=('dravonBlack', 0.42)` und das Randlicht in zwei Gaengen (`finish`: Heer schmal 0,2, Figur breit), sonst werden
kleine Gestalten ganz hell.

**Boden.** Ein Maler an Weltkoordinaten (`paint_yard`, `paint_plaza`) in zwei Schichten (ganz, nah je Einstellung);
grosse Zeichen im Boden (Kreisboegen um den Stand, Emblem) ordnen das Bild von oben. Ein Emblem, das flach gesehen
wird, in Blickrichtung strecken (Dravon 30 x 54 m). Lichtkreise der Lampen gehoeren in den Maler. Spiegelnder Boden
(Eis, Wasser): `S.Water` mit `speed` nahe 0 ueber `S.mirror(...)`; eigene `arch_mat` dafuer in `S._SPEC` eintragen,
Geraet auf dem Eis einzeln spiegeln.

**Licht bei Nacht.** Drei Baender wie in der Probe der Figur, Hauptlicht im Ruecken, Dunst dunkel (Dravon 110 / 760 /
0,8, Velkar 110 / 560 / 0,84), Lichter mit `keep`. Scheinwerferkegel sparsam: einer hinter dem Kopf, keiner quer durchs
Bild nah an der Kamera (wird zur milchigen Flaeche). Kegel, Lichtboegen, Polarlicht, Lichthoefe sind additive Netze, die
je Bild neu gesetzt werden.

**Hinweise fuer Alvenia und Meridon.** Alvenia (Morgen, Weiss-Blau-Gold): Valen auf einer schmalen Treppenwange oder
Kanzel vor der Kathedrale, Paladine kniend in Bloecken (`TROOP_KNEEL`, `STANCE` erweitern), Pilgerzug als `march` mit
`poses.march`, Lichtsaeule als additiver Kegel (`Searchlight` mit `spot=False`), Berge wie `_mountains` in hell; a) als
Kranfahrt ueber ihre Schulter zum Platz. Meridon (Sonnenuntergang auf See): Nerezza auf der Brueckennock (schmal, frei
ueber dem Wasser), die Flotte als Spielmodelle auf `S.Water` mit Spiegelbild und Kielwasser, Matrosen und Marine an Deck
des eigenen Schiffs in `Ranks`-Bloecken (Deckhoehe als `ground`), a) tief ueber das Wasser; `fv/meridon.py` liefert
Kraene und Kais fuer den Inselstuetzpunkt. Die fuenf Heimaten unterscheiden sich in Tageszeit und Grundfarbe: Korvat
Abend orange, Dravon Nacht schwarz-gold im Regen, Velkar Polarnacht tuerkis-gruen, Alvenia Morgen weiss-blau, Meridon
Sonnenuntergang tuerkis-orange.

**Zeiten** (4 Kerne ohne GPU, 1080p, 5 Proben, Schatten 0,5 / 0,05, waehrend ein zweiter Lauf rechnete): siehe Tabelle
im englischen Teil.

## Heimaten der Anfuehrer (Stufe H2: Alvenia, Meridon, Korvat-Feinschliff)

| Datei | Inhalt |
|---|---|
| `fv/alvenia.py` | Kathedralstadt am Morgen: Pilgertreppe, Kanzel, Platz der Wache mit Laeufer und Sonnenkranz, Terrassen, Kathedrale (`cathedral`, `rose`, `spire`, `flying`), Lazarettfluegel, Glockentuerme mit `Bell`, Lichtsaeule `Pillar`, Lichtfinger `Shafts`, gemalte Gipfel (`_peaks`), Klasse `Alvenia`, Heerplan `plan()` |
| `fv/meridon_now.py` | Meridon heute: die Stadt aus `fv/meridon.py` im Tageslicht (ohne Handelsschiffe, Laternen und NEXUS), Filmschiffe in wahrem Massstab (`flagship` mit `bridge_wing`, `destroyer`, `privateer`, `landing_boat`), `turret`, `funnel`, `halyard` (Signalflaggen), `rail`, `buoy`, Sperrballone, Werft mit Helling, Kraene mit Geschuetzrohren, Klasse `Ship` (Fahrt, Kielwasser, Rauch mit eigenem Wind, Flagge), Klasse `MeridonNow` |
| `fv/korvat_tank.py` | Filmpanzer der Korvat (Laufwerk, Kette mit Gliedern, gegossener Turm, rotes Band, Stern) statt des Spielmodells |
| `homelands.py` | jetzt alle fuenf Voelker, dazu `--act5` fuer `act5.mp4` und `act5-sheet.jpg` |

**Spielmodelle aus der Naehe.** Die Schiffe und der Korvat-Panzer des Spiels sind dick und kurz und wirken in einer
Totale wie Spielzeug (Kontrollbogen `h2sheet`). Wo ein Fahrzeug mehr als etwa 80 Bildpunkte hat, eine Filmfassung in
wahrem Massstab aus `W.MeshB` bauen (Schlachtschiff 172 m, Zerstoerer 112 m, Panzer 6,8 m): wenige grosse Formen,
gezeichnete Einzelheiten (Bullaugen, Streifen, Signalflaggen, Turmband), Tusche nach Entfernung mit `W.add_ink`.
Flaechen mit `_f` (Normale nach aussen) statt doppelseitig, sonst franst die Tuschehuelle aus.

**Meridon: die Nock und die Kamera.** Eine Kamera ueber der Plattform sieht nichts vom Schiff. Gut ist die Kamera vor
der Nock ueber dem Wasser, knapp ueber Deckshoehe, Blick achteraus: die Admiralin gross gegen den Himmel, die Stadt mit
der Bank am Ende der Fluchtlinie, die Flotte rechts. Ein Kurs von 180 Grad (Heck zur Stadt) legt die Bank neben sie.
Die vordere Reling der Plattform entfaellt (sie schnitt ihr durch die Beine). Aus dieser Kamera verdeckt die Plattform
das Deck: Matrosen an der Reling (`e5b.crew`, `FV_E5_CREW=1`) sind nur aus hoeherer Kamera sichtbar. Das Flaggschiff
liegt still (`bob` 0), sonst gleiten ihre Fuesse auf dem schwankenden Deck.

**Wasser und bewegte Kamera.** Die Wellenstriche von `S.Water` liegen in Polarkoordinaten um den Bezugspunkt: bei einer
Fahrt von 30 m zeigen sie Kreise. Bezugspunkt = Mitte der Fahrt und Fahrten unter etwa 10 m (E5a: 9 m mit Kran).

**Tageslicht in Meridon.** Leuchtende Fenster ferner Bauten schweben im Dunst als Quadrate (NEXUS): im Tageslicht
ausblenden. Rauch der Schiffe zieht mit dem Fahrtwind achteraus (`Ship(wind=...)`).

**Korvat-Feinschliff.** Die Rauchfahne der Absturzstelle ist eine einzige Bahn, die sich weich in die Fahne legt (kein
Knick an der Sperrschicht; `paint_sky_korvat`, Fassung `SKYV`). Felsen: `facet_rock(..., detail=…)` gibt den
Bruchflaechen drei Toene, gezackte Risse und Flechten. E1c: Hauptlicht fast von vorn und hoeher (Azimut 168, Hoehe 30)
und ein weniger rosa Schattenton; graues Haar im Schattenband wurde sonst rosa. E1a: zwei Fussblocks diesseits der
Reiter fuellen den leeren Vordergrund.

**Zeiten** (1080p, 5 Proben, Schatten 0,5 / 0,05; drei Stufen teilten sich die Sperre): E4a 41 s je Bild, E4b 41,
E4c 27; E5a 11,5, E5b 12, E5c 10; E1a 29, E1b 31, E1c 7. Aufbau 55 s (Meridon) bis 160 s (Alvenia). Eine Renderschlange
holt sich die gemeinsame Sperre am besten je ganzer Einstellung: kleine Abschnitte verlieren jedes Mal das Rennen um die
Sperre gegen die anderen Stufen. In der Sperre nicht noch auf andere Prozesse warten (Verklemmung), und Warteschleifen
mit `read -t N <> <(:)` statt `read -t N < /dev/null` (das kehrt sofort zurueck und frisst Rechenzeit).

## Nacharbeit Akt V (Stufe H3)

**E5b, die Nock als Schlachtschiff.** Planken lesen sich als Holzsteg. `steel_deck` zeichnet Stahlplatten in zwei Toenen
mit versetzten Stoessen, dunklen Naehten und Nietreihen (heller Kopf, dunkler Schlagschatten), `coaming` die Stahlkante,
`searchlight` einen Scheinwerfer auf Saeule (quer nach aussen gerichtet, damit er aus der Kamera vor der Nock im Profil
steht; von vorn wirkte das Glas wie ein Gong hinter ihrem Kopf). `funnel(..., detail=True)` gibt dem Schornstein schwarze
Kanten am Band, Mantelringe, Leiter und Pfeife, `cowl_vent` Hutzenluefter. Die Kamera steht einen Meter ueber der
Plattform und ist sieben Grad nach innen gedreht, der Kurs (189) dreht mit, damit die Bank hinter ihr bleibt: links der
Schornstein als Streifen, die Mannschaft (`e5b.crew`, jetzt Standard) in der Tiefe rechts von ihr. Das Steuerhaus liegt
elf Meter innen neben ihr und kommt mit keiner Kamera, die sie gross zeigt und die Stadt hinter ihr behaelt, ins Bild.
Rauch: der Wind der Rauchfahne ist die ganze Strecke ueber ihr Leben (`Ship(wind=...)`); 90 m achteraus und
`rise` 12 bringen die Fahne ins Bild, `smoke_k` 0,55 haelt sie klein genug.

**Segel aus der Naehe.** `square_sail` zeichnet Rahsegel mit Bahnen in zwei Toenen, Naehten, Bauch (unten tiefer als an
der Rah), Bogen im Unterliek und Reffband; `privateer` setzt sie auf `AR.sailship(..., sails=False)`, dazu Besan,
gewoelbte Vorsegel, Stage, Pardunen, Wanten mit Webeleinen, Brassen, Schoten und am Rumpf Barghoelzer, offene Pforten mit
roten Deckeln, Rueste, Heckgalerie, Galionsfigur.

**Gezeichnetes Wasser (E5a).** `DrawnWater`: Wellenkaemme als helle Striche mit breitem dunklem Tal, Ringe um die Tonne
und ihr Spiegelbild als zitternde Farbbaender (ein Wasserpunkt in der Entfernung D liegt im Bild dort, wo der
Spiegelpunkt der Hoehe h liegt, wenn D = D0 H / (h + H), H = Kamerahoehe). Zwei Lehren: (1) halb durchsichtige Flaechen
sortiert Eevee nach dem Ursprung des Objekts; liegt er weiter weg als der des Wassers, deckt das Wasser die Striche zu.
Der Ursprung von `DrawnWater` liegt deshalb bei der Kamera, und die Kielwellen (`kelvin`) gehoeren in dieses Netz (je
Bild mit der Matrix des Schiffs mitgefuehrt), nicht an das Schiff. (2) Flach auf dem Wasser verkuerzt sich jeder Strich
mit H / D: bei 140 m und 3 m Kamerahoehe auf ein Fuenfzigstel. Breiten mit der Entfernung wachsen lassen (`ws`).

**E4a, die Pilgertreppe.** `_step_detail`: dunkle Kante unter jeder Nase, blaugraues Band auf der Setzstufe, abgetretene
Laufspuren, Flecken, Kerzen, der blaue Laeufer mit Goldborte und Sternen ueber Tritt und Setzstufe; die Absaetze sind
jetzt Steinplatten auf Hoehe der letzten Stufe (der gemalte Boden liegt im Treppenlauf 1,2 m tiefer, Truppen auf einem
Absatz schwebten sonst). Kniende Gruppen auf der Treppe: Plan-Eintrag `('kneelat', x, y, Glieder, Rotten, Richtung,
Blickpunkt x, y, Fahne)`.

**E4b.** Kniende von vorn lesen sich wie Stehende: die Ehrenwache neben dem Laeufer kniet jetzt im Profil, zum Laeufer
gewandt. Das Heranfahren (0,9 m) fuehrt die Neigung so nach, dass Fuesse und Schwertspitze auf derselben Bildzeile
bleiben.

**Korvat.** `DrawnDust`: Staubfahnen hinter beiden Ketten aus gemalten Wolkenkarten (`atmo.Trail`), deren Wind die Fahrt
aufhebt, damit der Staub am Boden liegen bleibt. E1c: ein zweites Randlicht aus der tiefen Sonne (die Markierung
`fv_rim` an den Materialien loeschen und `rim_units` noch einmal rufen).

**Sperre.** Regel des Koordinators: hoechstens 24 Bilder je Haltung der gemeinsamen Sperre, ein Aufbau mit Standbildern
ist eine Haltung, nach dem Freigeben 45 s warten (`read -t 45 <> <(:)`), dann erst wieder verlangen; `flock` ist nicht
fair, eine Schlange, die sofort wieder verlangt, laesst die anderen verhungern.

## Akt VI Wettlauf, Front, Titel (Stufe F1)

| Datei | Inhalt |
| --- | --- |
| `fv/race.py` | der Ort des Sternfalls am Tag (`lights`, `day_sky`, `ground`, `wreck`, `haze`), `Column` (Kolonne eines Volkes mit Bannern, Film-Panzer fuer Korvat), `Dust` (Staubfahnen als gezeichnete Ballen), `Tracks`, `Front` |
| `fv/shots/anime/f01.py` | ein Anfuehrer im Hochformat fuer die Comicfelder (`FV_F01=<volk>`), Zeichnung `order` (Zorn) in `web/figure<Volk>.ts` |
| `fv/shots/anime/f02.py`, `f03.py`, `f04.py` | Wettlauf, Kartentisch mit gelber Linie, Wueste mit Front und fuenf Fuehrungsfahrzeugen (F03 Teil b und F04 sind eine Einstellung) |
| `act6.py` | schneidet Akt VI: Comicfelder (F01), Ueberblendung Tisch zu Wueste (F03), Titel mit Aufprallbild (F04) |

Was dieser Akt gelehrt hat:

- **Grobe Ferne unter die Mitte legen.** Ein Gelaende mit 100 m je Feld stoesst zwischen seinen Stuetzpunkten durch das
  feine Gelaende (glatte Duenen ohne Rippel, verdeckte Linien). `race.ground` senkt die Ferne im Bereich der Mitte ab.
- **Reihenfolge durchscheinender Netze** haengt am Abstand des Ursprungs zur Kamera: Bodenzeichnungen (Schatten,
  Spuren) bekommen einen fernen Ursprung (`FAR_ORIGIN`), der Staub den Ursprung an der Kamera.
- **Gelb auf Sand braucht Dunkel.** Die Front traegt einen dunklen Hof, einen Tuscherand und einen hellen Kern; ein
  additiver Schein allein verschwindet auf hellem Boden. Auslaufende Raender als Deckung je Ecke, nicht ueber `hfade`.
- **Staub als Koerper.** `dust_tiles` malt Ballen aus Kugeln mit drei harten Tonstufen; der Staub ist heller als der
  Sand, die Schattenseite sandig dunkel. Ballen dicht vor der Kamera schrumpfen weg.
- **Bildaufbau vorab rechnen.** Kolonnen und Kamera wurden ohne Blender als Projektion gerechnet (Ort im Bild, Groesse
  in Bildpunkten, Sichtlinie gegen die Duenen), erst dann gerendert.
- Zeiten bei 1920 x 1080, 5 Proben: F02 etwa 29 s je Bild, F04 etwa 20 s, F03 etwa 12 s, F01 unter 10 s je Standbild.

# English

Film only (Blender side, `tools/intro-film/fv/`); the game is untouched. The places of acts I and II are built with
this kit (Meridon, the Standstill, the distribution wars); the faction homelands and the Starfall desert are meant to
be built with the same tools.

## Parts

| File | Content |
|---|---|
| `fv/world.py` | mesh builder `MeshB` (boxes, roofs, solids of revolution, rods, cards; corner colour, facade UVs, light data), ink as a hull with strength by distance (`add_ink`, per vertex; `mb.ink` for thin parts), materials `arch_mat` (facade with switchable windows), `sprite_mat` (cards, halos), `flat_mat`; clock (`clock`), haze (`haze`) |
| `fv/scenery.py` | painted facade cells (`FACADES`: res, grand, office, ware, shop, slit, glass, plain), `facade_mats`, mirror images (`mirror`), `Water`, wakes, the canvas `Canvas` and `ground` for grounds |
| `fv/atmo.py` | sky (`sky`: gradient, sun, cumulus, cloud bands, stars, land layers), `haze_bank`, `shafts`, smoke (`Trail` painted, `Smoke` as lumps), `puff_atlas`, `Cards`, `Burst`, `Particles` (ash, embers, rain/snow, breath), `Birds`, `Flag`, people as silhouettes (`people_atlas`, `people`) |
| `fv/arch.py` | architecture: `block`, `tower`, `warehouse`, `bank`, `lighthouse`, crane, `bridge`, `quay`, `lamp`, `freighter`, `sailship`, `boat`, `jetty`, `tram`, `crates`; `Palette` |
| `fv/props.py` | war landscape and props: `war_height` (craters, trenches), `ruin_wall`, `rubble`, `dead_tree`, `wire_fence`, `tanker`, `barrier`, `chain`, `bronze_gate`, `dead_lamp`, `Fire` |
| `fv/meridon.py` | the place Meridon as a class (harbour, bank, terraced city, far districts, NEXUS) with a switch-off time per district |
| `fv/people.py`, `fv/poses_people.py` | people of the old world as film figures: cast, crowd, flag, poses and loops (section People) |
| `fv/shots/anime/a01.py … b04.py`, `a04a.py` | the shots; `acts.py` cuts acts I and II |

## Building a place (order)

1. **Picture first.** Fix the camera position, lens and move before building: what is the focal point, what stands
   in front, in the middle, at the back? The place is built for this camera, not as a model for all sides.
2. **Light.** `s.sunlight(rot=A.sun_rot(az, el))` and `s.toon.set_light(shadow, mid, lit)` (three factors on the base
   colour, mixed from tokens). The band light may differ from the painted sun (A02: sun in frame at -34 degrees, band
   light from the left at -102 degrees) so the facades facing the camera get form. Move the thresholds `s.toon.t1/t2`
   when an important surface falls into the wrong band.
3. **Terrain.** A height function `h(x, y)`; paint a `Canvas` in top view (streets, joints, rails, puddles, craters,
   tracks, the shadows of card figures), `S.ground(...)`. Never a single-colour plane: three tones (dark, mid, light).
   Near surfaces need 15-35 pixels per metre in the canvas, far ones 3-5.
4. **Architecture.** `mb = W.MeshB()`, place buildings with `mb.push(x, y, z, rot)` … `mb.pop()`, one mesh per depth
   layer (front with ink, back without): `mb.build(shot, name, S.facade_mats(shot), ink=1.3, cam=position)`. Windows:
   `mb.dens` = share of lit panes, `mb.off` = switch-off time (clock in seconds, `W.NEVER` = always on). Variety comes
   from the random generator per building; set landmarks by hand. The focal point must stand free against the sky:
   keep the rows behind it lower.
5. **Water.** `S.Water(...)` (near-far gradient, glitter path, ripple dashes, calm lanes), below it
   `S.mirror(shot, objects, stretch=1.45)`; make moving objects follow per frame with `S.mirror_follow`.
6. **Sky.** `AT.sky(shot, name, centre, grad=…, sun=…, glow=…, clouds=…, bands=…, land=…)`: per act after the colour script.
7. **Atmosphere.** `W.haze(...)` last (sets the haze of all materials), `AT.haze_bank` between the rows, smoke, dust,
   particles, birds, flags.
8. **Life.** In `update(t)`: camera, `W.clock(t)`, everything that moves. Nothing stands still: ships, cranes, flags,
   smoke, water, birds, trams, flicker.
9. **Check** (checklist below), then render. The shot skeleton is in the German part above.

## Layers and haze

- Every picture has a **foreground, a middle and a background** plus a painted sky. The foreground is dark and large
  (jetty, wreck, lamp, backs), the middle carries the story, the background fades.
- `W.haze`: `start` = clear up to here, `dist` = distance for 63 % haze, `amount` = upper limit, `hfloor`/`hscale` =
  thinner with height (the houses' feet in haze, the roofs clear). Guide values: wide shot at dusk 250 / 640 / 0.9;
  night 220 / 800 / 0.9; dust 20 / 230 / 0.93; close scene 3 / 36 / 0.5.
- The haze colour is the sky's colour at the horizon. Windows and lamps keep part of their strength (`keep`).
- Ink lines: by day they fade a little earlier than the faces; at night and in dust set `ink=` lower (0.4-0.86),
  otherwise light lines stand on dark faces.
- Haze banks (`AT.haze_bank`) sparingly: each is a frame-wide translucent plane and costs time; alpha 0.08-0.3.
- Translucent objects are sorted by the distance of their origin, not per face: lay out the cards of one mesh from
  back to front; a halo meant to lie behind figures gets an origin far back (A03).

## People

Since stage A3 people are figures from the character kit (FILM-GUIDE) as soon as they stand larger than about 60
pixels in frame. The old world's wardrobe lives in `web/figureCivil.ts` (one table per person: build, dress, face,
hair, hat; props on bones of their own `propR`, `propL`, `load`), all in one atlas `fig-civil`.

| Part | Content |
|---|---|
| `web/figureCivil.ts` | people `worker, docker, porter, clerk, citizen, banker, gent, oldman, lady, mother, matron, boy, girl, soldier` (each full and `_c` for crowds), variants with glass, stick, rifle, quill (`fig_civil_scribe`: the arm only), the flag `fig_civil_flag`, heads for close-ups (`fig_civil_banker_head`, `fig_civil_boy_head` with expressions as atlases of their own, spectacle lenses `lensA/B/C`) |
| `fv/people.py` | `CAST`, `person()` (a movable figure), `recolour()` (recolour the clothes per person: `top, bottom, hat, second, skin, hair`), `Crowd` (three distance classes), `Flag` (cloth in the wind, follows a hand), `reach()` (put a hand onto a target) |
| `fv/poses_people.py` | poses (`WAIT_*`, `FIST`, `KNOCK`, `CARRY`, `PUSH`, `LIFT`, `GLASS`, `TOAST`, `RAIL`, `STICK`, `MOTHER`, `CHILD_HELD`, `CROUCH*`, `CHARGE`, `AIM*`, `BEARER*`, `HIT`, `WRITE`), loops (`idle`, `pump`, `knock`), gaits (`walk`, `run`), `mirror()` |
| `fv/shots/anime/peoplesheet.py` | check sheets: `FV_SHEET=cast, set, poses1..4, busts1, busts2, one, face, hands` |

(Code example in the German part above.)

- Export: `node tools/intro-film/export-models.mjs --quality film --out tools/intro-film/.cache/world/models --only fig_civil_...`
  (all of the about 50 models in 90 s). If the atlas' cell list changes (a new face, a new cell) ALL `fig_civil_*`
  must be exported again; new people with an existing face do not change the packing.
- True scale: body heights in `PE.CAST` (man 1.72 to 1.80 m, woman 1.60 to 1.66 m, children 1.10 and 1.20 m).
- Against the light and at night the figures stay near silhouettes: dark coat colours, `A.rim_units` in the light's
  colour. A crowd's shadows need fine shadow maps (`s.sun.data.shadow_maximum_resolution = 0.02..0.03`,
  `shadow_filter_radius = 1.0`), otherwise stair-step edges show.
- Walking figures: tie the stride to the speed (B03: `speed = 2.5 m * rate`), otherwise the feet slide.
- From a low angle a stone balustrade hides people up to the crown: use a rail of thin bars (A03).
- Hard changes instead of cross-fades (expressions `fig.face(..., step=True)`, spectacle lenses shown and hidden as pieces).
- Far figures below the card limit that should still have bodies (the jetty in A02): `PE.Crowd(near=0.0, mid=400.0,
  sway=0.0)` bakes all of them; the line width is then baked for each figure's own distance. `crowd.objects` returns
  the copies for `S.mirror`.
- Loads on the shoulder hide the head from behind at an angle: keep the `load` bone far enough out, turn the figure
  into its walking direction (otherwise it crab-walks) and check from behind before rendering (`FV_SHEET=one FV_ROT=180`).
- Faces large in frame: show the whole expression (forehead to chin), not only the eyes; folds that run out below a
  moustache read as threads.

Far squads (below 60 pixels) stay cards: `AT.people_atlas(...)` paints silhouettes (gent, lady, carry, push, stand,
woman, fist, child, soldier, run, bearer, hat, lean, old) with a light fringe, `AT.people` places them. Cards cast no
shadows.

Smoke columns as drawn volume: `AT.Column` (a band along the smoke's path with a painted picture of lumps in three flat
tones that scrolls upward per frame) instead of stacked `AT.Trail` cards with a rim line (B03).

## Checklist

- Does the story read in one second (wealth; the lights going out; war)?
- One clear focal point, free against sky or light; the camera move leads to it.
- Foreground, middle, background present; no empty third of the frame, no single-colour plane.
- The scale is right: people, lamps, doors in the picture.
- Colours from the act's colour script, one warm or cold accent against the base mood.
- No repeat that shows (towers, window grids, chains of balls in smoke).
- Look at 1:1 crops: ink not thicker than the form (thin parts `mb.ink = 0.3`), no light lines on dark faces, no
  flickering edges (`clip_start` as large as possible: 4 m for wide shots).
- Compare two consecutive frames (flicker), look at the first and the last frame of the move.
- Does something move in every layer?

## Rendering and timings

Commands as in the German part. Measured on 4 cores without a GPU (llvmpipe), 1920x1080, one process (a second one
gains nothing, llvmpipe uses all cores; about 2.5 GB of memory per process):

| | s per frame |
|---|---|
| A02, 8 samples, fine shadows (1.0 / 0.01) | 41 |
| A02, 8 samples, shadows 0.5 / 0.05 | 24 |
| A02, 6 samples, shadows 0.5 / 0.05 (used; 144 frames, while a second run shared the cores) | 27.7 mean (16.5 alone up to 45) |
| A02, 5 samples, shadows 0.5 / 0.05 | 14 |
| 5 samples (used): A04 / B03 / B01 / B02 / A03 / B04 / A01 | 17.2 / 28.9 / 13.2 / 8.9 / 27.5 / 10.8 / 7.8 |

The fine shadows of the film profile (0.01 m per shadow texel) are unnecessary for wide shots and very expensive in
close scenes (A03: 90 s instead of 11 s per half-size preview still); 0.5 / 0.05 looks the same. From 5 samples up the
anti-aliasing of the ink lines cannot be told from 8. Scene build 3-15 s, the sky is painted once (10-40 s) and then
cached (`paint/`). Frames about 2-2.6 MB per PNG; all 792 frames of the two acts took about 4.3 hours of render time (while
a second run of the character kit used the same cores) and 1.6 GB.

## Notes for the next places

- **Korvat (grain steppe, factories):** `AT.sky` with cumulus banks as in A02, fields as `Canvas` stripes, factories
  from `AR.warehouse` and chimneys (`mb.cyl`), smoke as `AT.Trail`, columns as game models; dust as in B03.
- **Dravon (fortress, night, rain):** walls from `mb.box` with `plain`/`slit`, search lights as `AT.shafts` (additive),
  rain `AT.Particles(mode='streak')`, puddles in the canvas, night light as in A04/B01.
- **Velkar (ice, aurora):** a sky with its own `post` painter for the aurora, ice as a `Canvas` with bright mirror
  patches, towers `AR.tower(style='glass')`, light colours via `win_cols`.
- **Alvenia (cathedral, mountains):** mountains as `land` layers plus a terrain mesh, the cathedral from `mb.revolve`
  (domes), `AR.tower(crown='spire')`, the pillar of light as an additive card, light shafts `AT.shafts`.
- **Meridon today:** `fv/meridon.py` with different light; the island base from `AR.quay`, cranes, shipyard sheds.
- **Starfall desert:** dunes as a height function, a `Canvas` with wind ripples, heat haze (`hfloor` near 1, light
  haze), debris trails in the sky via `post`.

No new colours were needed: everything is mixed from existing tokens (`A.cmix`).

## Act III Verdan (stage C1)

| Part | Content |
|---|---|
| `web/figureVerdan.ts` | banners of the five peoples (`fig_verdan_banner_<people>`: pole 4.6 units, finial per people, cloth with field, border and emblem from `emblems.ts`, outline per people: fringe, swallowtail, points, pennant) and the realm banner `fig_verdan_realm` (verdanRed, a white ring with five stars, no pole, for the halyard); one atlas `fig-verdan` |
| `fv/verdan.py` | `uniform(people)` (recolouring the civil soldier), `WindMix` (cloth between hanging and flying: the banner unfurls), `Standard` (banner through both of the bearer's hands), `Realm` (realm banner on the halyard), `Rope`, `hoist_poses` / `haul_poses` (hands put onto pole and line with `reach()`), `SLEEP_SIT`, `snore`; the shared land: `hill`, `paint_land` (meadow, slope, fields with furrows and hedges, woods, river, roads at world coordinates), `land`, `village`, `trees` |
| `fv/verdan_props.py` | drawn props: `crate` (boards, battens, brace, stencil marks), `bush` (round balls instead of octagons), `rustication`, `pilaster`, `cornice`, `console` (a volute instead of stepped blocks), `wall_lamp`, `poster_image`, `stains_image`, `chalk_stick` |
| `fv/shots/anime/c01.py`, `c02.py`, `c03.py` | banners on the hill, the map table with the chalk border, the quiet land with the power line |

- The chalk in C02 is an RGBA picture (grain, broken edge, skips, dust) plus a second picture holding the distance
  along the stroke per pixel; the material compares it with the value `progress`. F03 (act VI) can smear the same
  picture: `chalk_path()` and `paint_chalk()` give line and path, the map `paint_map()` the same world.
- The realm banner, the banners and the pieces on their bases (C02) are the same models at three sizes; they stand
  ready for F04 (title).

### Stage C2 (second round of act III, polish of acts I-II)

| Part | Content |
|---|---|
| `fv/verdan_troops.py` | `troop(shot, people, ...)`: the real soldiers of the five peoples (`fig_korvat_guard`, `fig_dravon_rifle`, `fig_velkar_trooper`, `fig_alvenia_paladin`, `fig_meridon_sailor`, plus `fig_meridon_marine`, `fig_velkar_tech`) as `Troop` with a build (`BUILDS`: plain, heavy, lean as scale per bone), a face variant (atlas `-f1..3`) and the hand-held item hidden (bone `prop` almost zero, the hands are free); hauling poses with weight `pull_poses` (heavy: leans back, front leg braced; lean: pulls down into the knees) and `pull` (the pull slow, the regrip quick) |
| `fv/verdan_field.py` | painted grain field: `paint_tufts` (tufts with stalk, leaf, ear as an almond with a lit side, notches, awns, brown ink; coarse near, dense far), `Field` (cards back to front in one mesh, one calm wind wave; no flicker) |
| `fv/verdan_arch.py` | hospital church: own facade cells `lancet`, `belfry`, `tiles`, `slate`, `ward` (with `mats()` after scenery.py's styles), `roof` with tile UVs, `spire`, `buttress`, `clock`, `hospital_church` |
| `fv/verdan_wall.py` | A03: `dress_lower` (joint ground behind the rustication, coffers with rosettes, counting-house shop with sign and awning, downpipes, gas pipe, light patches on wall and paving, posters) |
| `fv/verdan_chalk.py` | chalk: `grain_image`, `chalk_stick` (grain, chipped edges, conchoidal fracture), `Dust` (dust on the fingers, falling grains) |
| `fv/verdan_dust.py`, `fv/verdan_truck.py` | B02: flat drawn dust banks (`dust_atlas`); B03: a cab with a slanted screen and a curved roof (`props.tanker(round_cab='curved')`) |

- The civilians' close-up faces (head atlases `fig-civil-<name>-head*`) draw cheekbones, eye bags, forehead and frown
  lines, jowls and a bushier moustache for older faces (age > 0.4) (`paintCloseAge` in figureCivil.ts); the body
  atlases stay unchanged.
- C02: the game pieces are plinths with a band and a small soldier of the people beside the flag; the hand's windows
  (approach, hold, departure) no longer overlap.

## The leaders' homelands (stage H1: Dravon, Velkar)

The homelands of act V are places like Meridon, built for three shots per people: a) a wide shot of the homeland with
its army, b) the leader in his land before his army, c) a close-up. Templates: `fv/dravon.py` (fortress, night, rain)
and `fv/velkar.py` (research city in the ice, aurora), shots `fv/shots/anime/e2a.py … e3c.py`.

| File | Content |
|---|---|
| `fv/troops.py` | foot troops in blocks from the `_crowd` soldiers: `Ranks.block(kit, at, heading, ranks, files, march=…, officer=…, banner=…, mix=…)`, four distance classes, marching in step (`drill`), pace from the stride length (`stride`) |
| `fv/dravon.py` | site plan, painted yard (`paint_yard`), own facade cells (`_cell`, `facade_mats`), parts (`tower`, `merlons`, `gun`, `barracks`, `bunker`, `floodlight`, `hanging_banner`), `Searchlight`, `Breath`, sky with mountains (`_mountains`), `lights`, `finish`, class `Dravon` |
| `fv/velkar.py` | site plan, domes (`dome`), `lab_tower`, `algae_tower`, `coil`, `Arc`, `Aurora` (moving curtains), `Glow` (halo on the figure), painted test field with alpha (`paint_plaza`), mirror ice (`S.Water` + `S.mirror`), `bridge`, `Drones`, class `Velkar` |
| `fv/shots/anime/h1sheet.py` | game models next to a soldier (`FV_SHEET=velkar|dravon`): check size and condition |
| `homelands.py` | the cut per people (MP4), stills, contact sheet, 1:1 crops of the ranks, motion check (change per frame, strips) |

**The camera first (the main lesson).** If the leader stands on a surface that continues behind him, its edge hides,
for a low camera, everything on the ground closer than several hundred metres: the army is gone. He needs a narrow
stand (rock, pulpit, prow, bridge) with a free drop behind it. Rule of thumb: camera 0.6 to 0.85 m above his soles, 7
to 8 m away, lens 62; the ground is then visible from `D = (stand height + 0.6) / tan(7 degrees)`. At a stand height of
8 m that is 70 m, where a soldier is about 90 pixels tall (1080p); at 14 m only 50. So: stand height about 8 m at most,
the first blocks 70 to 110 m away; the place's size comes from the buildings behind (walls 27 m, towers 40 m, domes 80
m), not from the height of the stand. A rail or deck in front of him hides a strip (Velkar: soldiers between 77 and
121 m lay exactly behind the bridge): work out the hidden strip before placing the army.

**Three shots, two view directions.** a) looks with the leader (over his shoulder, crane) or low across the land, b)
shows him from the front: the blocks face him, so b) sees their faces. The two shots show different halves of the
place; the figure keeps place, rotation and pose (`e2b.commander`, `e3b.director`), the armies stand per shot in their
own `PLAN` only where the camera looks. The sky can be turned (`sky(..., turn=…)`), c) turns the key to the face.

**Army.** `T.Ranks(shot, cam, atlas='fig-<people>-army', banner='fig_<people>_banner', tint=…)`; `block()` bakes only
the classes the block needs (near full, up to 58 m half the triangles, up to 120 m 16 % with a hull, beyond 4.5 %
without ink and without cast shadows). Standing blocks: three stances per kit, scale +-3.5 %, rotation +-2.5 degrees,
an officer in front of the centre, a standard bearer; variation between blocks through the kit (Dravon: steel helmet
with pack and bayonet on the back, beret with rifle at order arms, officer in black). Marching: 24 phases at one stride
cycle per second, the standing leg runs linearly (the foot rests), `stride()` returns the pace. At night
`tint=('dravonBlack', 0.42)` and rim light in two passes (`finish`: army narrow 0.2, figure broad), otherwise small
figures turn all bright.

**Ground.** One painter at world coordinates (`paint_yard`, `paint_plaza`) in two layers (whole, near per shot); large
signs in the ground (arcs around the stand, an emblem) order the picture from above. Stretch an emblem that is seen at a
shallow angle along the view (Dravon 30 x 54 m). The lamps' pools of light belong in the painter. A mirroring ground
(ice, water): `S.Water` with `speed` near 0 above `S.mirror(...)`; register own `arch_mat`s in `S._SPEC` for it, mirror
machines on the ice one by one.

**Light at night.** Three bands as in the figure's proof, the key from behind, dark haze (Dravon 110 / 760 / 0.8,
Velkar 110 / 560 / 0.84), lights with `keep`. Searchlight cones sparingly: one behind the head, none across the
picture close to the camera (it turns into a milky plane). Cones, arcs, aurora, halos are additive meshes rebuilt per
frame.

**Notes for Alvenia and Meridon.** Alvenia (morning, white-blue-gold): Valen on a narrow stair cheek or pulpit in front
of the cathedral, paladins kneeling in blocks (`TROOP_KNEEL`, extend `STANCE`), the pilgrims' procession as `march` with
`poses.march`, the pillar of light as an additive cone (`Searchlight` with `spot=False`), mountains like `_mountains`
in light tones; a) as a crane move over her shoulder towards the square. Meridon (sunset at sea): Nerezza on the bridge
wing (narrow, free above the water), the fleet as game models on `S.Water` with mirror images and wakes, sailors and
marines on the deck of her own ship in `Ranks` blocks (deck height as `ground`), a) low across the water;
`fv/meridon.py` provides cranes and quays for the island base. The five homelands differ in time of day and base
colour: Korvat evening orange, Dravon night black-gold in the rain, Velkar polar night teal-green, Alvenia morning
white-blue, Meridon sunset teal-orange.

**Timings** (4 cores without a GPU, 1080p, 5 samples, shadows 0.5 / 0.05, while a second run was rendering):

| | s per frame / s je Bild | build / Aufbau |
|---|---|---|
| E2a Dravon, over the shoulder, about 2700 soldiers, the nearest 30 m away (72 frames) | 53 mean (70 at the start) | 92 s |
| E2b Dravon, hero shot, about 2700 soldiers from 70 m (96 frames) | 32 | 70 s |
| E2c Dravon, close-up with four blocks (24 frames) | 17 | 15 to 26 s |
| E3a Velkar, wide pan with mirror ice (72 frames) | 28 | 20 s |
| E3b Velkar, hero shot, 480 soldiers, tanks, walkers, drones (96 frames) | 31 | 19 s |
| E3c Velkar, close-up without the army (24 frames) | 17 | 15 s |

First painting of a place (yard or plaza in two layers, sky): 2 to 3 minutes, cached afterwards. Baking the army: a
standing block costs 3 poses per kit and class, a marching one 24 phases (about a minute for the far classes); only the
classes in use are baked. Memory 4 to 5.5 GB per shot. Half-size test stills (4 samples) took 15 to 50 s. The export
of a soldier kit takes about 10 s, of a leader piece 40 to 50 s. Never run two render queues at once: a second queue
started by mistake cost a shot through lack of memory (exit 137): render the shots one after another from a single
script that holds a lock (`flock`) and sets `FV_RESUME=1`.

## The leaders' homelands (stage H2: Alvenia, Meridon, Korvat polish)

| File | Content |
|---|---|
| `fv/alvenia.py` | the cathedral city in the morning: pilgrims' stair, pulpit, square of the vigil with runner and sunburst, terraces, cathedral (`cathedral`, `rose`, `spire`, `flying`), hospital wings, bell towers with `Bell`, the pillar of light `Pillar`, light shafts `Shafts`, painted peaks (`_peaks`), class `Alvenia`, army plan `plan()` |
| `fv/meridon_now.py` | Meridon today: the city of `fv/meridon.py` in daylight (no trade ships, lamps or NEXUS), film ships at true scale (`flagship` with `bridge_wing`, `destroyer`, `privateer`, `landing_boat`), `turret`, `funnel`, `halyard` (signal flags), `rail`, `buoy`, barrage balloons, shipyard with slipway, cranes with gun barrels, class `Ship` (headway, wake, smoke with its own wind, ensign), class `MeridonNow` |
| `fv/korvat_tank.py` | the Korvat film tank (running gear, track with links, cast turret, red band, star) instead of the game model |
| `homelands.py` | now all five peoples, plus `--act5` for `act5.mp4` and `act5-sheet.jpg` |

**Game models close up.** The game's ships and the Korvat tank are thick and short and read as toys in a wide shot
(check sheet `h2sheet`). Where a vehicle is larger than about 80 pixels, build a film version at true scale from
`W.MeshB` (battleship 172 m, destroyer 112 m, tank 6.8 m): few large shapes, drawn detail (portholes, stripes, signal
flags, turret band), ink by distance with `W.add_ink`. Faces through `_f` (normal pointing out) instead of double
sided, otherwise the ink hull frays.

**Meridon: the bridge wing and the camera.** A camera above the platform sees nothing of the ship. What works is a
camera forward of the wing above the water, just above deck height, looking aft: the admiral large against the sky,
the city with the bank at the end of the vanishing line, the fleet on the right. A course of 180 degrees (stern to the
city) puts the bank beside her. The platform's forward rail is left out (it cut across her legs). From this camera the
platform hides the deck: sailors at the rail (`e5b.crew`, `FV_E5_CREW=1`) only show from a higher camera. The flagship
lies still (`bob` 0), otherwise her feet slide on the rolling deck.

**Water and a moving camera.** The ripple dashes of `S.Water` live in polar coordinates around the reference point: a
30 m move shows circles. Reference = the middle of the move, and moves under about 10 m (E5a: 9 m with a crane).

**Daylight in Meridon.** Lit windows of far buildings float as squares in the haze (NEXUS): hide them by day. Ship
smoke streams astern with the headwind (`Ship(wind=...)`).

**Korvat polish.** The crash site's plume is a single path that bends softly into the banner (no kink at the
inversion; `paint_sky_korvat`, version `SKYV`). Rocks: `facet_rock(..., detail=…)` gives the fracture planes three
tones, jagged cracks and lichen. E1c: key almost from the front and higher (azimuth 168, elevation 30) and a less pink
shadow tone; grey hair turned pink in the shadow band otherwise. E1a: two foot blocks this side of the riders fill the
bare foreground.

**Timings** (1080p, 5 samples, shadows 0.5 / 0.05; three stages shared the lock): E4a 41 s per frame, E4b 41, E4c 27;
E5a 11.5, E5b 12, E5c 10; E1a 29, E1b 31, E1c 7. Build 55 s (Meridon) to 160 s (Alvenia). A render queue best takes the
shared lock per whole shot: small chunks lose the race for the lock to the other stages every time. Inside the lock do
not wait for other processes as well (deadlock), and wait in loops with `read -t N <> <(:)` instead of
`read -t N < /dev/null` (which returns at once and burns CPU).

## Act V polish (stage H3)

**E5b, the wing as a battleship.** Planks read as a wooden dock. `steel_deck` draws steel plates in two tones with
staggered butts, dark seams and rivet rows (light head, dark cast shadow), `coaming` the steel kerb, `searchlight` a
searchlight on a pedestal (aimed outboard so that it stands in profile from the camera forward of the wing; seen from
the front its glass looked like a gong behind her head). `funnel(..., detail=True)` gives the funnel black edges on the
band, casing rings, a ladder and a whistle, `cowl_vent` cowl ventilators. The camera stands one metre above the platform
turned seven degrees inboard, the course (189) turns with it so the bank stays behind her: on the left the funnel as a
strip, the crew (`e5b.crew`, now default) in depth to her right. The wheelhouse lies eleven metres inboard beside her
and comes into no camera that shows her large and keeps the city behind her. Smoke: a trail's wind is the whole
distance over its life (`Ship(wind=...)`); 90 m astern and `rise` 12 bring the plume into the picture, `smoke_k` 0.55
keeps it small enough.

**Sails close up.** `square_sail` draws square sails with cloths in two tones, seams, a belly (deeper below than at the
yard), a curved foot and a reef band; `privateer` sets them on `AR.sailship(..., sails=False)`, plus a spanker, curved
headsails, stays, backstays, shrouds with ratlines, braces, sheets and on the hull wales, open ports with red lids,
channels, a stern gallery and a figurehead.

**Drawn water (E5a).** `DrawnWater`: wave crests as light strokes with a broad dark trough, rings around the buoy and its
reflection as trembling colour bands (a water point at distance D lies in the picture where the mirror point of height
h lies when D = D0 H / (h + H), H = camera height). Two lessons: (1) Eevee sorts semi-transparent surfaces by the
object's origin; if it lies further away than the water's, the water covers the strokes. So the origin of
`DrawnWater` lies at the camera, and the wakes (`kelvin`) belong in this mesh (carried with the ship's matrix every
frame), not on the ship. (2) Flat on the water every stroke foreshortens by H / D: at 140 m and a 3 m camera height to a
fiftieth. Let widths grow with the distance (`ws`).

**E4a, the pilgrims' stair.** `_step_detail`: a dark line below every nose, a blue-grey band on the riser, worn tracks,
blotches, candles, the blue runner with a gold border and stars over tread and riser; the landings are now stone slabs
at the height of the last step (the painted ground lies 1.2 m lower inside the stair, troops on a landing floated
otherwise). Kneeling groups on the stair: plan entry `('kneelat', x, y, ranks, files, heading, view point x, y,
banner)`.

**E4b.** Kneeling figures seen from the front read as standing: the guard of honour beside the runner now kneels in
profile, facing it. The push-in (0.9 m) follows the tilt so that feet and sword tip stay on the same picture row.

**Korvat.** `DrawnDust`: dust trails behind both tracks from painted cloud cards (`atmo.Trail`) whose wind cancels the
travel so the dust stays on the ground. E1c: a second rim light from the low sun (delete the `fv_rim` marker on the
materials and call `rim_units` again).

**Lock.** Coordinator's rule: at most 24 frames per hold of the shared lock, a build with its stills is one hold, after
releasing wait 45 s (`read -t 45 <> <(:)`) before requesting again; `flock` is not fair, a queue that asks again at
once starves the others.

## Act VI race, front, title (stage F1)

| File | Content |
| --- | --- |
| `fv/race.py` | the Starfall site by day (`lights`, `day_sky`, `ground`, `wreck`, `haze`), `Column` (a people's column with banners, the film tank for Korvat), `Dust` (dust plumes as drawn lumps), `Tracks`, `Front` |
| `fv/shots/anime/f01.py` | one leader in portrait format for the comic panels (`FV_F01=<people>`), the `order` drawing (anger) in `web/figure<People>.ts` |
| `fv/shots/anime/f02.py`, `f03.py`, `f04.py` | the race, the map table with the yellow line, the desert with the front and five lead vehicles (F03 part b and F04 are one shot) |
| `act6.py` | cuts act VI: comic panels (F01), the dissolve from table to desert (F03), the title with its impact frame (F04) |

What this act taught:

- **Put the coarse distance below the middle.** A terrain with 100 m per cell pokes through the fine terrain between
  its samples (smooth dunes without ripples, hidden lines). `race.ground` lowers the distance within the middle area.
- **The draw order of blended meshes** follows the distance of the origin to the camera: ground drawings (shadows,
  tracks) get a far origin (`FAR_ORIGIN`), the dust has its origin at the camera.
- **Yellow on sand needs dark.** The front carries a dark halo, an ink edge and a bright core; an additive glow alone
  vanishes on bright ground. Fading edges as alpha per corner, not through `hfade`.
- **Dust as bodies.** `dust_tiles` paints lumps from spheres with three hard tone steps; the dust is lighter than the
  sand, the shade side a sandy dark. Lumps right before the camera shrink away.
- **Compute the composition first.** Columns and camera were computed without Blender as a projection (place in
  frame, size in pixels, line of sight against the dunes), and only then rendered.
- Timings at 1920 x 1080, 5 samples: F02 about 29 s per frame, F04 about 20 s, F03 about 12 s, F01 below 10 s per still.
