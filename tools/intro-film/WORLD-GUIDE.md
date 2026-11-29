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


---

<a name="english"></a>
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

