# Film-Leitfaden: Figuren, Posen, Licht und Schichten / film guide: figures, poses, light and layers

Fuer alle, die weitere Anfuehrer und Szenen des Anime-Schnitts bauen. Massstab ist die Korvat-Szene (E1a, E1b, E1c):
jedes Bild muss als Standbild einer Shop-Seite bestehen. Deutsch zuerst, [English below](#english).

Dateien / files:

| Datei / file | Aufgabe / purpose |
|---|---|
| `web/figureKit.ts` | Skelett (`Rig`), Gewichte (`Skinner`), Glieder (`limb`), Export (`figureExtras`) / skeleton, weights, limbs, export |
| `web/figureHuman.ts` | der Mensch: Skelett `humanRig`, Arme, Haende, Beine, Stiefel, Rumpf, Guertel / the human: rig, arms, hands, legs, boots, trunk, belt |
| `web/figureKorvat.ts` | Brodnik: Bueste zerlegen, Kostuem, Zellen und Maler, Umhang, Gesichtszeichnungen / Brodnik: splitting the bust, costume, cells and painters, cape, face drawings |
| `web/figureArmy.ts` | Soldat (vier Ausruestungen), Pferd, Banner; ein Atlas / soldier (four kits), horse, banner; one atlas |
| `web/figures.ts` | Verzeichnis der Filmfiguren fuer `export-models.ts` / directory of the film figures |
| `fv/figure.py` | `Figure` (Pose, Bewegung, Wind, Mimik), `Baked` (Heere), Gelenkformeln / poses, motion, wind, expression, armies, joint formulas |
| `fv/poses.py` | Posen als Tabellen, Atmen, Wiegen, Gangarten / poses as tables, breathing, sway, gaits |
| `fv/army.py` | Reiter auf Pferd, Backen von Gangarten, Banner / rider on horse, baking gaits, banners |
| `fv/korvat.py` | Welt der Korvat: Gelaende, Himmel, Fels, Gras, Heer, Licht / the Korvat world |
| `fv/shots/anime/e1a.py`, `e1b.py`, `e1c.py` | die drei Einstellungen / the three shots |
| `fv/shots/anime/figsheet.py` | Kontrollboegen (`FV_SHEET=turn, poses, one, half, hands, face, army, motion`) / check sheets |
| `web/figureLead.ts` | Werkzeug der weiteren Anfuehrer: Bueste nach Teilen zerlegen (`Bust`), `noFade`, haengendes Tuch (`drape`), Platten, gemeinsame Maler / tools of the further leaders: splitting the bust by pieces, hanging cloth, plates, shared painters |
| `web/figureDravon.ts`, `figureVelkar.ts`, `figureAlvenia.ts`, `figureMeridon.ts` | Voss, Kesh, Valen, Nerezza: Kostuem, Zellen, Mimik / costume, cells, face drawings |
| `web/figureTroops.ts` | Soldaten und Banner der vier Voelker (`fig_<volk>_<ausruestung>`, `_crowd` fuer Heere) / soldiers and banners of the four peoples |
| `fv/leaders.py`, `fv/poses_leaders.py` | `LEADERS`, `make()`, Probenbuehnen, Soldaten, Posen der vier / leaders table, stages of the proofs, soldiers, poses |
| `fv/shots/anime/leadsheet.py` | Boegen und Proben (`FV_LEADER`, `FV_SHEET=turn, one, half, face, hands, hero, close, motion, soldiers, lineup, sil, ref`) / sheets and proofs |

```bash
PY=/tmp/bpyenv/bin/python
node tools/intro-film/export-models.mjs --quality film --out tools/intro-film/.cache/anime/models \
  --only fig_korvat_body,fig_korvat_head,fig_korvat_cape,figatlas_korvat_head_narrow,figatlas_korvat_head_narrowhalf,figatlas_korvat_head_blink,fig_korvat_rider,fig_korvat_lancer,fig_korvat_officer,fig_korvat_foot,fig_korvat_guard,fig_korvat_horse,fig_korvat_banner
FV_SHEET=turn FV_QUALITY=anime EGL_PLATFORM=surfaceless $PY tools/intro-film/render.py --shot anime.figsheet --stills 0
FV_QUALITY=anime EGL_PLATFORM=surfaceless $PY tools/intro-film/render.py --shot anime.e1b --stills 2.6 --scale 0.5   # Probe / test
FV_RESUME=1 FV_QUALITY=anime EGL_PLATFORM=surfaceless $PY tools/intro-film/render.py --shot anime.e1b             # 96 Bilder / frames
```

---

## Deutsch

### 1. Wie eine Figur entsteht

Eine Filmfigur ist ein gezeichnetes Modell wie die Einheiten (Flaeche mit Atlas, Tuschehuelle, Knicklinien), dazu ein
Skelett. Sie wird EINMAL in der Bindehaltung gebaut (A-Haltung: Arme 30 Grad abgespreizt, Beine leicht offen, damit die
Verdeckung sauber gebacken wird). Jede Ecke haengt an einem Knochen mit einem Gewicht gegen dessen Elternknochen und
einem Tuchwert. Posen leben in Blender.

1. **Skelett**: `humanRig(P)` mit den Massen `HumanProp` (in Einheiten der Bueste, Kopfhoehe 0,38). `HERO` ist die
   Heldenfigur. Knochen: `root, spine, chest, neck, head`, je Seite `clav, arm, elbow, hand, leg, knee, foot` und
   15 Fingerknochen. Eigene Wesen (Pferd, Zyrr) bauen ihr `Rig` selbst (`figureArmy.horseRig`).
2. **Teile bauen**: alles innerhalb von `sk.part(gewichte, () => ...)` bekommt diese Gewichte. `sk.rigid('chest')`
   haengt starr, `sk.chain(['arm', 'elbow'], 0.075)` beugt ueber dem Gelenk weich (Aermel bleibt ein Stueck Stoff).
   `limb(pfad, radius(d, a), ...)` ist das Grundteil: ein Schlauch mit freiem Querschnitt entlang der Gelenke, UV
   laengs / rundum. Fertige Teile: `arms, hands, legs, boots, trunk, belt` (figureHuman.ts). Gelenke nahtlos:
   weiche Beuge an Ellbogen, Knie, Knoechel, Hals, Taille; ueberlappende starre Teile an Schulter (Kappe unter dem
   Schulterstueck), Huefte (unter dem Rockschoss), Handgelenk (Hand im Aufschlag). Wo Teile sich treffen, zieht die
   Tuschehuelle von selbst eine Linie.
3. **Kopf und Koerper aus einem Guss**: `figureKorvat.bustPart` ruft die Heldenbueste unveraendert auf und trennt
   sie nach Atlaszellen in Kopf, Hals, Kragen, Schulterstuecke, Brust. Der Kopf wird ein eigenes Teil mit eigenem
   Atlas (Gesichtszelle 1,4 bis 1,5-fach), die Brust bleibt mit Orden und Knoepfen, darunter schliesst `trunk` mit
   denselben 88 Spalten nahtlos an (erste Zeile = `torsoPoint(T, a, 0)`). Die Bueste dunkelt zu ihrem unteren Rand
   ab; `unfade` hebt das in der Tonschicht auf.
4. **Zeichnung**: Zellen (`Cell`) mit Malern wie bei den Buesten (`Pen`: `shade` = harter Ton, `fill` = Farbe, `line`
   = Tusche, `fold` = Faltenlinie mit Schattenkeil). Keine Schraffur, keine Rasterpunkte. Formschatten nur
   symmetrisch malen (Innenseite der Glieder dunkler), nie gerichtet: das gerichtete Licht kommt aus den drei
   Lichtbaendern. Farben nur aus `look(...)`, `mat` und den Tokens.
5. **Abschluss**: `finish(b, sk, atlas, fallback, meta)` backt die Verdeckung, haengt Skelett und Gewichte an.
   Eintrag in `figures.ts`, Export wie oben. `meta.floor` = Sohle, `meta.height` = Hoehe fuer den Massstab.

### 2. Wie eine Pose entsteht

Eine Pose ist eine Tabelle `{Knochen: [Winkel in Grad]}` in `fv/poses.py`. Nicht genannte Knochen bleiben in der
Bindehaltung. Die Winkel sind sprechend (in Ruhe haengen Arme und Beine gerade nach unten):

| Gelenk | Winkel |
|---|---|
| `root` | Nicken, Drehen, Rollen |
| `spine, chest, neck, head` | vorbeugen, nach links neigen, nach links drehen |
| `clavL/R` | heben, vorziehen |
| `armL/R`, `legL/R` | nach vorn, abspreizen, Aussendrehung |
| `elbowL/R`, `kneeL/R` | beugen |
| `handL/R` | zur Handflaeche beugen, zur Daumenseite, Aussendrehung (negativ = Handflaeche nach unten) |
| `footL/R` | Spitze hoch, Spitze nach aussen, kippen; oder `'flat'` / `'flat:6'` (Sohle waagerecht) |
| `fingersL/R` | `'relaxed'`, `'open'`, `'fist'`, `'point'`, `'grip'` oder eigene Fingerwinkel |
| `pos`, `scale` | Versatz der Huefte (Modelleinheiten), Massstab je Knochen (Atmen) |

```python
fig = F.Figure(shot, ['fig_korvat_body', 'fig_korvat_head', 'fig_korvat_cape'], loc=(x, y, z), rot=180 - azimut, height=1.86, wind=F.Wind((-0.9, 0, -0.44), 0.85))
fig.track([(0.0, P.KORVAT_READY), (0.35, P.KORVAT_READY), (1.25, P.KORVAT_POINT, L.ease_io)])   # Schluesselposen / key poses
fig.layer(P.breathe(1.0)); fig.layer(P.sway(0.5))                                              # Atmen, Wiegen
fig.face_setup('fig_korvat_head', FACES); fig.face([(2.55, FACES[2], 0), (2.6, FACES[2], 1), (2.76, FACES[2], 0)])  # Blinzeln
shot.on(fig.update)
```

- Die tiefste Sohle steht immer auf `loc`. Steht ein Fuss hoeher, den Block darunter aus `fig.world('ballL')` setzen.
- Bewegung: zwischen Schluesselposen werden die Winkel gemischt und je Bild die Ecken um ihre Gelenke gedreht (die
  Drehung wird gemischt, nicht der Ort: nichts schrumpft). Begrenzte Animation ist erwuenscht: wenige Schluesselposen,
  `ease_io`, dazu Atmen, Wiegen, Tuch im Wind, Blinzeln.
- Mimik: gleiche Kopfgeometrie, weitere Gesichtszeichnungen als eigene Atlanten (`FACES` in figureKorvat.ts: Zahlen
  der `MoodArt`). Klein im Bild (Blinzeln in E1b) blendet Blender die zweite Zeichnung in Stufen 0, 1/2, 1 ein. In
  der Nahaufnahme sieht man dem gemischten Zwischenbild die zerfallenden Linien an: dort ein gezeichnetes Zwischenbild
  als eigenen Atlas anlegen (`narrowhalf`) und hart wechseln (`fig.face(keys, step=True)`).
- Tuch: Tuchwert 0 (fest) bis 1 (frei) je Ecke; `F.Wind(richtung im Modell, staerke, welle)` verformt vor dem Drehen.
  Tuchteile bekommen kein Rand- und Bodenlicht (`fig.no_rim(teil)`), sonst werden die Falten fleckig.
- Heere: `fig.bake(ink_px=..., lod=...)` friert eine Pose als geteiltes Netz ein, `F.Baked` stellt Kopien auf und
  wechselt Phasen (Galopp, Marsch). `K.Army` waehlt drei Klassen nach Entfernung: nah (alles), mittel (halbe Dreiecke,
  nur Umriss), fern (28 %, ohne Tusche, ohne Schattenwurf). Gebackene Linien haben eine feste Weltbreite: nahe Kopien
  fuer die kleinste Entfernung backen, die sie erreichen (`K.Army(near_ref=...)`), sonst werden ihre Umrisse beim Vorbeireiten zu
  dicken Balken.

### 3. Regeln fuer Proportion und Texeldichte

- Mensch: gut 7,5 Koepfe (Modell 2,95 hoch, Kopf 0,38), Beine ab Hueftgelenk 1,6, Schulterbreite der Bueste 0,9,
  Hand 0,31, Fuss 0,40. Mit Muetze oder Helm wirkt der Kopf groesser: lieber laengere Beine als kuerzerer Rumpf.
- Wahrer Massstab in der Szene: 1 Einheit = 1 Meter. Anfuehrer 1,86 m, Soldat 1,80 m, Pferd 1,55 m Widerrist,
  Panzer des Spiels mit `scale=0.66` (4,4 m lang). Nie eine Figur groesser stellen, um sie hervorzuheben: naeher
  heran oder laengere Brennweite.
- Texel: Heldenatlanten 4096. Gesicht mindestens 9000 Texel je Modelleinheit (Kopf 1700 Texel breit): reicht fuer
  ein Bild, das von Muetzenschirm bis Schnurrbart reicht. Koerper 700 bis 2800 Texel je Einheit; eine Hand, die das
  halbe Bild fuellt, braucht eine Handzelle von 130 Bezugspixeln aufwaerts. Heeresatlas wird in Blender auf 2048
  verkleinert.
- Dreiecke: Held rund 120.000 Flaeche, Soldat in der Menge 17.000, Pferd 20.000.

### 4. Licht und Schichten

- Drei flache Lichtbaender je Einstellung (`shot.toon.set_light(schatten, mitte, licht)`): Schatten kuehl (violett),
  Licht warm. Eine Sonne fuer Richtung und Schattenwurf; fuer Nahaufnahmen wird sie zum Gesicht gedreht
  (`K.lights(shot, az=146, el=20)`), der Himmel bleibt.
- Randlicht `A.rim_units` in Sonnenfarbe, Bodenlicht `K.bounce_units` auf nach unten zeigenden Flaechen.
- Dunst nach Entfernung fuer alle Materialien (`A.haze_all`): beginnt bei 16 m. So trennt sich die Figur vom Heer
  dahinter.
- Schichten von vorn nach hinten: dunkles Vordergrundgras auf einer Bodenwelle direkt vor der Kamera (`K.BUMPS`),
  Fels und Figur scharf, Heer im Tal im Dunst, Felder und Fabriken fast in Dunstfarbe, gemalter Himmel.
- Kamera: Figur mit langer Brennweite (62 mm) aus 9 m, Kamera knapp ueber ihrer Standflaeche; Heer 40 bis 250 m
  dahinter. Die Figur zeigt der Kamera die Brust; gezeigt wird zur Seite, der Kopf geht ins Dreiviertelprofil.
- Gelaende in drei Schichten mit demselben Maler an Weltkoordinaten (`K.paint_land`): fern, mittel, nah.

### 5. Pruefliste

1. Bogen `turn`: Anatomie von vier Seiten, Fuesse auf dem Boden, keine Luecken an Gelenken.
2. Bogen `poses`: jede neue Pose einzeln, Gewicht auf dem Standbein, klare Linie durch den Koerper.
3. Bogen `hands` und `face`: 1:1 ansehen. Finger getrennt lesbar, Gesicht scharf.
4. Massstab: ein Soldat (`fig_korvat_guard`) neben dem Anfuehrer (Bogen `army`).
5. Standbild der Einstellung in halber Groesse, dann als Daumennagel (240 Pixel breit): liest man die Figur?
6. Trennt sich die Figur vom Hintergrund? Kopf und Hand nicht vor dunklen Formen (Rauch, Wolke).
7. Tuch ohne Flecken, Linien nicht ausgefranst, kein Durchdringen (Arm durch Schulterstueck, Saebel durchs Bein).
8. Erstes, mittleres, letztes Bild der Einstellung ansehen, erst dann die Folge rendern.
9. Vor dem Push: `npm run check`, `npx vitest run < /dev/null`, `npm run build`; `git diff --stat -- src` ist leer.

### 6. Zeiten (4 Kerne ohne GPU, ein Prozess, ein zweiter Agent renderte gleichzeitig)

| Schritt | Zeit |
|---|---|
| Export aller Korvat-Figuren (13 Modelle, Atlanten 4096) | rund 3 min; ein einzelnes Teil 40 bis 50 s |
| Kontrollbogen (1080p, 4 bis 8 Proben) | 8 bis 21 s je Bild |
| Probebild einer Einstellung (960x540, 4 Proben) | E1a 17 s, E1b 16 bis 21 s, E1c 8 bis 14 s; Aufbau 12 bis 40 s |
| erstes Malen von Himmel und drei Gelaendeschichten (danach im Cache) | rund 4 min |
| E1b, 96 Bilder, 1080p, 8 Proben | im Mittel 37,8 s je Bild (33 bis 53), zusammen 62 min; 6 GB Arbeitsspeicher |
| E1c, 24 Bilder, 1080p, 8 Proben | 14 bis 17 s je Bild, 6 bis 7 min |
| E1a, 72 Bilder, 1080p, 6 Proben | im Mittel 25,2 s je Bild (22 bis 28), zusammen 31 min |
| Bewegungsprobe der Figur allein (960x540, 96 Bilder) | 4 bis 5 s je Bild |

Was die Zeit bestimmt: die Zahl der Dreiecke im Bild (jede Bildprobe zeichnet alles neu, die Schattenkarten dazu). Ohne
die drei Entfernungsklassen des Heers brauchte dasselbe Bild 60 s in halber Groesse statt 20 s. Zwei Blender-Prozesse
zugleich lohnen nicht (die Kerne sind ausgelastet) und sprengen mit einem zweiten Agenten den Arbeitsspeicher (15 GB).

Aufwand fuer einen weiteren Anfuehrer mit diesem Baukasten: Kostuem und Maler 0,5 bis 1 Tag (Zerlegung der Bueste, Rumpf,
Zellen; Arme, Haende, Beine, Stiefel kommen fertig), Posen und Mimik 0,25 Tag, die drei Einstellungen in einer
vorhandenen Welt 0,5 Tag plus rund 1,5 Stunden Rendern. Die Welt selbst (Gelaende, Himmel, Heer) ist der groessere Teil.

### 7. Die vier weiteren Anfuehrer (Stufe B1)

Voss (Dravon), Kesh (Velkar), Valen (Alvenia), Nerezza (Meridon) sind nach demselben Muster gebaut wie Brodnik; was
dabei neu ins Werkzeug kam, gilt fuer jede weitere Figur.

```bash
node tools/intro-film/export-models.mjs --quality anime --only fig_dravon_body,fig_dravon_head,fig_dravon_coat,figatlas_dravon_head_narrow,figatlas_dravon_head_narrowhalf,figatlas_dravon_head_blink
FV_LEADER=dravon FV_SHEET=turn FV_QUALITY=anime EGL_PLATFORM=surfaceless $PY tools/intro-film/render.py --shot anime.leadsheet --stills 0
FV_LEADER=velkar FV_SHEET=close FV_QUALITY=anime EGL_PLATFORM=surfaceless $PY tools/intro-film/render.py --shot anime.leadsheet --stills 0.9
FV_LEADER=meridon FV_SHEET=motion FV_RESUME=1 FV_QUALITY=anime EGL_PLATFORM=surfaceless $PY tools/intro-film/render.py --shot anime.leadsheet --scale 0.667 --out <ordner>
```

- **Bueste zerlegen** (`figureLead.Bust`): die Bueste wird unveraendert gebaut und nach zusammenhaengenden Teilen
  (gemeinsame Ecken) geordnet; eine kleine Regel je Anfuehrer weist jedem Teil eine Gruppe zu (Kopf, Hals, Kragen,
  Brust, Schulterstueck, Mantelschale, Zopf, Federn). So landet die Rueckseite einer Maske beim Kopf und ein Knopf auf
  der Brust bei der Brust, ohne nach Hoehen zu raten. `partWhere` laesst Dreiecke weg (unterer Rand einer Schale).
- **Kein Gegenverlauf** (`noFade`): die Tonschicht deckt, sie multipliziert nicht. Der Verlauf, mit dem die Bueste zum
  unteren Rand abdunkelt, wird beim Malen weggelassen; ein Gegenverlauf loescht die Schatten und hinterlaesst ein
  helles Band (so war es bei Brodnik, jetzt behoben). `noFade(namen, {zelle: maler})` ergaenzt zugleich eine Zelle der
  Bueste (Stickerei auf dem Ruecken). `scaled(zelle, k)` legt eine Zelle groesser an, die Zeichnung behaelt ihre Masse.
- **Tuch** (`drape`): Platte mit Aussen- und Innenseite an einer Ansatzlinie (Rumpf, Schulter, Schale der Bueste),
  Oeffnung vorn, Falten, Tuchwert zum Saum. Haengt ein Tuch an einer Schale der Bueste (Keshs Kittel), kommen Schale
  und Schoss in dasselbe Teil und treffen sich Ecke auf Ecke (`shellPoint`, gleiche Spalten): keine Naht.
  Seitenverhaeltnis der Zelle an der Stelle der Zeichnung pruefen (`design`), sonst wird ein Emblem oval.
- **Tuch weicht aus** (`Figure.collide(teil, kapseln)`): Schenkel, Unterschenkel und Rumpf als Kapseln zwischen
  Gelenken; Tuch wird je Bild weich herausgedrueckt. Mit `bones=('legL', 'legR')` gilt das auch fuer den Rockschoss des
  Koerperteils (Brodnik: der Schoss legt sich ueber den gehobenen Schenkel, `follow` nur noch 0,42).
- **Gegenstand in der Hand**: eigener Knochen am Handgriff (`rig.add({ name: 'sword', parent: 'handR', kind: 'free',
  bind: [90, 0, 0] })`), Pose `'sword': 'up'` stellt ihn lotrecht (aufgestuetztes Schwert, Gewehr bei Fuss); Winkel
  statt `'up'` fuer alles andere. Arme dazu mit einer kleinen Ausgleichsrechnung ueber `Rig.fk` suchen (Ziel: Griffpunkt,
  Achse der Hand), nicht raten; Handgelenk hoechstens rund 30 Grad.
- **Koerperbau**: `HumanProp` (Schulter, Huefte, Laengen, Hand), `bulk` der Glieder, Taille und Hueften in den
  Rumpfzeilen, `boots({ size, sole })`, `arms({ cuffFlare })` fuer Stulpen. Frau: schmale Taille (0,26 bis 0,28 gegen
  0,38 an der Brust), Hueften, Glieder 0,74 bis 0,9, Hand 0,88 bis 0,92, Fuss 0,9 bis 0,95, Gewicht auf einem Bein.
- **Leuchten**: Farben der Leuchtliste des Spiels leuchten von selbst (Alvenia, Tuerkis der Velkar). Andere ueber
  `meta.glow` im Export (Keshs Gruen); `leaders.glow_keys` setzt die Maske, `glow(fig, teil, k)` die Staerke je Bild.
- **Haut**: `paintSkinHand`, `paintSkinFinger` (Knoechel, Sehnen, Naegel) fuer blosse Haende (Nerezza).
- **Figur aufstellen**: `LD.make(shot, 'velkar', loc, rot, pose)` (Tuch ohne Randlicht, Ausweichen, Leuchtmaske);
  Soldaten `LD.soldier(shot, 'fig_alvenia_paladin', PL.TROOP_KNEEL, ...)`, Banner `LD.flag(shot, 'meridon', ...)`.
  Koerperhoehen: Voss 1,90, Kesh 1,80, Valen 1,80, Nerezza 1,74, Soldaten 1,80.
- **Kamera**: Valen und Nerezza nicht steil von unten ins Gesicht (die Unterseite des Kinns ist im Spiel nie zu sehen);
  Gesichter auf Augenhoehe und mit langer Brennweite (Abstand 2,5, Brennweite 175), Untersicht nur fuer die ganze
  Figur. Die Bueste faerbt den Kopf hinter der Gesichtsmitte in Haarfarbe, auch unter dem Kiefer; `skinUnderJaw`
  (figureAlvenia.ts) setzt diese Dreiecke auf Hautton, sonst steht dort ein dunkler Zackenrand wie Bartstoppeln.
- **Dichte neben der Bueste**: eine Zelle, die in einer Nahaufnahme direkt an eine Zelle der Bueste grenzt, braucht
  deren Texeldichte (`scaled(zelle, 2)` fuer Valens Wappenrock), sonst stehen scharfe ueber weichen Linien.

Was die Heimat-Einstellungen von anderen Modellen brauchen: siehe Uebergabebericht der Stufe B1 (Fahrzeuge, Schiffe
und Laeufer bleiben die Modelle des Spiels).

### 8. Soldaten im Heer (Stufe H1)

- Die `_crowd`-Soldaten der vier Voelker sind exportiert und im Heer erprobt (Dravon, Velkar):
  `node tools/intro-film/export-models.mjs --quality film --out tools/intro-film/.cache/anime/models --only fig_dravon_rifle_crowd,fig_dravon_guard_crowd,fig_dravon_officer_crowd,fig_velkar_trooper_crowd,fig_velkar_tech_crowd`
  (je Teil etwa 10 s). Fuer Alvenia und Meridon dieselben Namen mit `_crowd`.
- `fv/troops.py` stellt sie in Bloecken auf und laesst sie im Gleichschritt marschieren (siehe WORLD-GUIDE, Kapitel
  Heimaten). Posen im Glied: `STANCE` je Ausruestung; ein Gegenstand in der Hand braucht eine Pose mit `'prop': 'up'`.
- Die Ausruestungen der Dravon unterscheiden sich jetzt im Umriss: `rifle` Stahlhelm, Tornister mit Zeltbahn, Gewehr
  steil auf dem Ruecken mit Bajonett ueber dem Helm; `guard` Barett, Gewehr bei Fuss mit Bajonett; `officer` schwarzer
  Rock und schwarzes Barett. Die Gewehre aller Voelker sind schlanker (dunkles Holz, duenner Lauf, Korn); `rifle(...,
  bayonet)` setzt eine Klinge auf. Ein zweiter Stil je Ausruestung geht ueber `styleOf` (wie `marine`), eine zweite
  Kopfbedeckung ueber die Zelle `tHat2`.
- Voss: die Kniekachel ist dunkler Stahl, schmaler und unten spitz (im Mantelschlitz stand sonst ein graues Kaestchen).
- Atemdampf, Lichthoefe an Brille und Probenglas: `dravon.Breath`, `velkar.Glow` (weiche additive Scheiben zur Kamera)
  statt der facettierten Kugeln der Proben (`leaders.Vapour`, `leaders.Halos`).

---

### 9. Licht fuer Nahaufnahmen und Hutkrempen (Stufe H2)

- Das Schattenband ist ein Ton fuer alles: auf Haut wirkt eine Mischung aus Violett und Abendrot warm, auf grauem Haar
  wird sie rosa. Fuer eine Nahaufnahme den Schattenton der Einstellung entsaettigen (E1c: Kuehl 0,4, `sunDusk` mit
  `rock400` 0,6) und das Hauptlicht so legen, dass der Schatten von Muetzen- oder Hutkrempe als ruhiges Band auf der Stirn
  liegt, nicht als Fleck auf Schlaefe und Haar (E1c: Azimut 168, Hoehe 30 statt 146 / 20).
- Eine Figur auf einem bewegten Untergrund (Schiffsdeck) steht auf einem ruhenden Deck: die Figur folgt dem Rollen des
  Schiffs nicht, die Fuesse gleiten sonst.
- Nerezza: Stichblatt und Buegel des Entersaebels und die Hemdruesche sind seit 2ac2116 schlank und ruhig gezeichnet;
  aus der tiefen Kamera vor der Nock wirft die Hutkrempe keinen harten Schatten ins Gesicht.

### 10. Gesichter der Soldaten (Stufe H3)

- Jedes Volk hatte ein Gesicht fuer alle Soldaten. `web/figureFaces.ts` beschreibt drei Varianten (Veteran mit dicken
  Brauen, Schnurrbart und Falten; Junger mit hellen hohen Brauen, runden blauen Augen und Laecheln; Harter mit Narbe,
  Bartschatten als Tonstufe, schmalem Schnurrbart), `paintFeatures` zeichnet sie; Punkte (Stoppeln) sind verboten
  (Rasterwirkung). Je Variante ein eigener Atlas mit gleicher Anordnung (`fig-<volk>-army-f1` .. `-f3`, nur die
  Gesichtszelle anders), exportiert als `figatlas_<volk>_army_f<n>` (korvat, dravon, alvenia):
  `node tools/intro-film/export-models.mjs --quality film --out tools/intro-film/.cache/anime/models --only figatlas_korvat_army_f1,...`
- Blender: `T.Ranks(..., faces=3)` und `K.Army(..., faces=3)` geben jedem nahen Soldaten (Klassen 0 und 1) aus einem
  eigenen Zufallsstrom ein Material des Variantenatlas (`link = 'OBJECT'`); die Aufstellung bleibt gleich. Kontrollbogen
  `anime.h3faces` (`FV_PEOPLE`).
- Die Dravon tragen Sturmhauben: nur Brauen, Augen und Narbe unterscheiden sich; ab etwa 30 m ist davon nichts mehr zu
  sehen.

## English

### 1. How a figure is made

A film figure is an inked model like the units (fill with an atlas, ink hull, crease lines) plus a skeleton. It is
built ONCE in the bind pose (an A pose: arms spread by 30 degrees, legs slightly open so the occlusion bakes cleanly).
Every vertex hangs on one bone with a weight against that bone's parent and a cloth value. Poses live in Blender.

1. **Skeleton**: `humanRig(P)` with the sizes `HumanProp` (in units of the bust, head height 0.38). `HERO` is the hero
   figure. Bones: `root, spine, chest, neck, head`, per side `clav, arm, elbow, hand, leg, knee, foot` and 15 finger
   bones. Other creatures (horse, Zyrr) build their own `Rig` (`figureArmy.horseRig`).
2. **Building parts**: everything inside `sk.part(weights, () => ...)` gets those weights. `sk.rigid('chest')` hangs
   rigidly, `sk.chain(['arm', 'elbow'], 0.075)` bends softly across the joint (the sleeve stays one piece of cloth).
   `limb(path, radius(d, a), ...)` is the basic part: a hose with a free cross-section along the joints, uv along /
   around. Ready parts: `arms, hands, legs, boots, trunk, belt` (figureHuman.ts). Seamless joints: a soft bend at
   elbow, knee, ankle, neck, waist; overlapping rigid parts at the shoulder (cap below the epaulette), hip (below the
   skirt), wrist (hand in the cuff). Where parts meet, the ink hull draws a line by itself.
3. **Head and body from one mould**: `figureKorvat.bustPart` calls the hero bust unchanged and splits it by atlas
   cells into head, neck, collar, epaulettes, chest. The head becomes a piece of its own with its own atlas (face cell
   1.4 to 1.5 times larger), the chest stays with medals and buttons, and `trunk` joins below it seamlessly with the
   same 88 columns (first row = `torsoPoint(T, a, 0)`). The bust darkens towards its bottom edge; `unfade` cancels
   that in the tone layer.
4. **Drawing**: cells (`Cell`) with painters as for the busts (`Pen`: `shade` = hard tone, `fill` = colour, `line` =
   ink, `fold` = fold line with a shade wedge). No hatching, no halftone dots. Paint form shade symmetrically only
   (inner side of limbs darker), never directed: the directed light comes from the three light bands. Colours only
   from `look(...)`, `mat` and the tokens.
5. **Finishing**: `finish(b, sk, atlas, fallback, meta)` bakes the occlusion and attaches skeleton and weights. Add an
   entry in `figures.ts`, export as above. `meta.floor` = sole, `meta.height` = height used for the scale.

### 2. How a pose is made

A pose is a table `{bone: [angles in degrees]}` in `fv/poses.py`. Bones not named stay in the bind pose. The angles
speak for themselves (at rest arms and legs hang straight down):

| joint | angles |
|---|---|
| `root` | pitch, yaw, roll |
| `spine, chest, neck, head` | bend forward, lean left, turn left |
| `clavL/R` | raise, pull forward |
| `armL/R`, `legL/R` | forward, out, outward twist |
| `elbowL/R`, `kneeL/R` | bend |
| `handL/R` | flex to the palm, to the thumb side, supination (negative = palm down) |
| `footL/R` | toes up, toes out, roll; or `'flat'` / `'flat:6'` (sole level) |
| `fingersL/R` | `'relaxed'`, `'open'`, `'fist'`, `'point'`, `'grip'` or own finger angles |
| `pos`, `scale` | offset of the hips (model units), scale per bone (breathing) |

(Code example above.)

- The lowest sole always stands on `loc`. If one foot stands higher, place the block below it from
  `fig.world('ballL')`.
- Motion: between key poses the angles are blended and per frame the vertices are rotated about their joints (the
  rotation is blended, not the place: nothing shrinks). Limited animation is wanted: few key poses, `ease_io`, plus
  breathing, sway, cloth in the wind, blinks.
- Expression: the same head geometry, further face drawings as atlases of their own (`FACES` in figureKorvat.ts: the
  numbers of `MoodArt`). Small in frame (the blink in E1b) Blender blends the second drawing in in steps 0, 1/2, 1. In
  a close-up the blended in-between shows its dissolving lines: define a drawn in-between as an atlas of its own there
  (`narrowhalf`) and switch hard (`fig.face(keys, step=True)`).
- Cloth: cloth value 0 (fixed) to 1 (free) per vertex; `F.Wind(direction in the model, strength, wave)` deforms before
  the rotation. Cloth pieces get no rim and bounce light (`fig.no_rim(piece)`), otherwise the folds turn blotchy.
- Armies: `fig.bake(ink_px=..., lod=...)` freezes a pose as a shared mesh, `F.Baked` places copies and switches
  phases (gallop, march). `K.Army` picks three classes by distance: near (everything), mid (half the triangles,
  silhouette only), far (28 %, no ink, no cast shadow). Baked lines have a fixed world width: bake near copies for
  the closest distance they reach (`K.Army(near_ref=...)`), otherwise their outlines turn into thick bars as they pass the camera.

### 3. Rules for proportion and texel density

- Human: a good 7.5 heads (model 2.95 tall, head 0.38), legs from the hip joint 1.6, shoulder width of the bust 0.9,
  hand 0.31, foot 0.40. With a cap or helmet the head looks larger: prefer longer legs to a shorter trunk.
- True scale in the scene: 1 unit = 1 metre. Leader 1.86 m, soldier 1.80 m, horse 1.55 m at the withers, the game's
  tank at `scale=0.66` (4.4 m long). Never enlarge a figure to stress it: move closer or use a longer lens.
- Texels: hero atlases 4096. Face at least 9000 texels per model unit (head 1700 texels wide): enough for a frame
  reaching from the cap peak to the moustache. Body 700 to 2800 texels per unit; a hand filling half the frame needs a
  hand cell of 130 reference pixels or more. The army atlas is shrunk to 2048 in Blender.
- Triangles: hero about 120,000 fill, soldier in a crowd 17,000, horse 20,000.

### 4. Light and layers

- Three flat light bands per shot (`shot.toon.set_light(shadow, mid, lit)`): shadow cool (violet), light warm. One
  sun for direction and cast shadows; for close-ups it is turned to the face (`K.lights(shot, az=146, el=20)`), the
  sky stays.
- Rim light `A.rim_units` in the sun's colour, bounce light `K.bounce_units` on faces pointing down.
- Haze by distance for all materials (`A.haze_all`): starts at 16 m. That separates the figure from the army behind.
- Layers front to back: dark foreground grass on a hump right in front of the camera (`K.BUMPS`), rock and figure
  sharp, army in the valley in haze, fields and factories almost in the haze colour, painted sky.
- Camera: the figure with a long lens (62 mm) from 9 m, camera just above the surface it stands on; army 40 to 250 m
  behind. The figure shows the camera its chest; it points sideways, the head turns into a three-quarter profile.
- Terrain in three layers with the same painter at world coordinates (`K.paint_land`): far, mid, near.

### 5. Checklist

1. Sheet `turn`: anatomy from four sides, feet on the ground, no gaps at the joints.
2. Sheet `poses`: every new pose alone, weight on the standing leg, a clear line through the body.
3. Sheets `hands` and `face`: look at them 1:1. Fingers readable apart, face sharp.
4. Scale: a soldier (`fig_korvat_guard`) next to the leader (sheet `army`).
5. A still of the shot at half size, then as a thumbnail (240 pixels wide): does the figure read?
6. Does the figure separate from the background? Head and hand not in front of dark shapes (smoke, cloud).
7. Cloth without blotches, lines not frayed, no interpenetration (arm through epaulette, sabre through leg).
8. Look at the first, middle and last frame of the shot, only then render the sequence.
9. Before the push: `npm run check`, `npx vitest run < /dev/null`, `npm run build`; `git diff --stat -- src` is empty.

### 6. Timings (4 cores without a GPU, one process, a second agent was rendering at the same time)

| step | time |
|---|---|
| export of all Korvat figures (13 models, atlases 4096) | about 3 min; a single piece 40 to 50 s |
| check sheet (1080p, 4 to 8 samples) | 8 to 21 s per picture |
| test still of a shot (960x540, 4 samples) | E1a 17 s, E1b 16 to 21 s, E1c 8 to 14 s; build 12 to 40 s |
| first painting of the sky and three terrain layers (cached afterwards) | about 4 min |
| E1b, 96 frames, 1080p, 8 samples | 37.8 s per frame on average (33 to 53), 62 min in all; 6 GB of memory |
| E1c, 24 frames, 1080p, 8 samples | 14 to 17 s per frame, 6 to 7 min |
| E1a, 72 frames, 1080p, 6 samples | 25.2 s per frame on average (22 to 28), 31 min in all |
| motion proof of the figure alone (960x540, 96 frames) | 4 to 5 s per frame |

What sets the time: the number of triangles in the picture (every sample redraws everything, plus the shadow maps).
Without the army's three distance classes the same picture took 60 s at half size instead of 20 s. Two Blender
processes at once do not pay (the cores are saturated) and, with a second agent, exceed the memory (15 GB).

Effort for another leader with this kit: costume and painters 0.5 to 1 day (splitting the bust, trunk, cells; arms,
hands, legs, boots come ready), poses and expression 0.25 day, the three shots in an existing world 0.5 day plus about
1.5 hours of rendering. The world itself (terrain, sky, army) is the larger part.

### 7. The four further leaders (stage B1)

Voss (Dravon), Kesh (Velkar), Valen (Alvenia), Nerezza (Meridon) are built on the same pattern as Brodnik; what
was added to the tools along the way applies to every further figure. (Commands above.)

- **Splitting the bust** (`figureLead.Bust`): the bust is built unchanged and sorted into connected pieces (shared
  vertices); a small rule per leader gives each piece a group (head, neck, collar, chest, shoulder piece, coat shell,
  braid, feathers). The back of a mask thus goes with the head and a button on the chest with the chest, without
  guessing by heights. `partWhere` drops triangles (the bottom rim of a shell).
- **No counter gradient** (`noFade`): the tone layer covers, it does not multiply. The gradient by which the bust
  darkens towards its bottom edge is left out while painting; a counter gradient erases the shades and leaves a light
  band (that was the case on Brodnik, fixed now). `noFade(names, {cell: painter})` also extends a cell of the bust
  (embroidery on the back). `scaled(cell, k)` defines a cell larger while the drawing keeps its measures.
- **Cloth** (`drape`): a sheet with an outside and an inside on an attach line (trunk, shoulder, a shell of the bust),
  an opening at the front, folds, a cloth value towards the hem. If cloth hangs on a shell of the bust (Kesh's coat),
  shell and skirt go into the same piece and meet vertex on vertex (`shellPoint`, the same columns): no seam. Check
  the cell's aspect ratio where the drawing sits (`design`), otherwise an emblem turns oval.
- **Cloth gives way** (`Figure.collide(piece, capsules)`): thighs, shins and trunk as capsules between joints; cloth is
  pushed out softly per frame. With `bones=('legL', 'legR')` this also covers the coat skirt of the body piece
  (Brodnik: the skirt lies over the raised thigh, `follow` down to 0.42).
- **A hand-held item**: a bone of its own at the grip (`rig.add({ name: 'sword', parent: 'handR', kind: 'free', bind:
  [90, 0, 0] })`), the pose `'sword': 'up'` stands it plumb (planted sword, rifle at order arms); angles instead of
  `'up'` for everything else. Find the arms with a small fit over `Rig.fk` (target: grip point, hand axis), do not
  guess; keep the wrist within about 30 degrees.
- **Build**: `HumanProp` (shoulder, hip, lengths, hand), `bulk` of the limbs, waist and hips in the trunk rows,
  `boots({ size, sole })`, `arms({ cuffFlare })` for gauntlets. A woman: narrow waist (0.26 to 0.28 against 0.38 at
  the chest), hips, limbs 0.74 to 0.9, hand 0.88 to 0.92, foot 0.9 to 0.95, weight on one leg.
- **Glow**: colours on the game's glow list glow by themselves (Alvenia, the Velkar teal). Others through `meta.glow`
  in the export (Kesh's green); `leaders.glow_keys` sets the mask, `glow(fig, piece, k)` the strength per frame.
- **Skin**: `paintSkinHand`, `paintSkinFinger` (knuckles, tendons, nails) for bare hands (Nerezza).
- **Placing a figure**: `LD.make(shot, 'velkar', loc, rot, pose)` (cloth without rim light, collision, glow mask);
  soldiers `LD.soldier(shot, 'fig_alvenia_paladin', PL.TROOP_KNEEL, ...)`, banner `LD.flag(shot, 'meridon', ...)`.
  Body heights: Voss 1.90, Kesh 1.80, Valen 1.80, Nerezza 1.74, soldiers 1.80.
- **Camera**: do not look steeply up into Valen's and Nerezza's faces (the underside of the chin is never seen in the
  game); faces at eye level with a long lens (distance 2.5, lens 175), low angles only for the whole figure. The bust
  colours the head behind the middle of the face in hair colour, under the jaw as well; `skinUnderJaw`
  (figureAlvenia.ts) sets those triangles to skin tone, otherwise a dark jagged edge like stubble sits there.
- **Density next to the bust**: a cell that borders a cell of the bust in a close-up needs the bust's texel density
  (`scaled(cell, 2)` for Valen's tabard), otherwise crisp lines sit above soft ones.

What the homeland shots need from other models: see the hand-over report of stage B1 (vehicles, ships and walkers
stay the game's models).

### 8. Soldiers in an army (stage H1)

- The four peoples' `_crowd` soldiers are exported and proven in an army (Dravon, Velkar); the export command is in the
  German part above (about 10 s per piece). For Alvenia and Meridon use the same names with `_crowd`.
- `fv/troops.py` places them in blocks and marches them in step (see WORLD-GUIDE, chapter on the homelands). Stances in
  the ranks: `STANCE` per kit; a hand-held item needs a pose with `'prop': 'up'`.
- The Dravon kits now differ in silhouette: `rifle` steel helmet, pack with a rolled shelter half, rifle slung steeply
  with the bayonet above the helmet; `guard` beret, rifle at order arms with bayonet; `officer` black coat and black
  beret. The rifles of all peoples are slimmer (dark wood, thin barrel, front sight); `rifle(..., bayonet)` adds a
  blade. A second style per kit goes through `styleOf` (as `marine`), a second headgear through the cell `tHat2`.
- Voss: the knee cop is dark steel, narrower and pointed below (otherwise a grey box stood in the coat opening).
- Breath vapour, halos on goggles and vial: `dravon.Breath`, `velkar.Glow` (soft additive discs facing the camera)
  instead of the faceted spheres of the proofs (`leaders.Vapour`, `leaders.Halos`).

### 9. Light for close-ups and hat brims (stage H2)

- The shadow band is one tone for everything: a mix of violet and dusk red reads warm on skin and pink on grey hair.
  For a close-up desaturate the shot's shadow tone (E1c: cool 0.4, `sunDusk` with `rock400` 0.6) and place the key so
  that the cap or hat brim's shadow lies as a calm band on the forehead, not as a patch on temple and hair (E1c: azimuth
  168, elevation 30 instead of 146 / 20).
- A figure on a moving surface (a ship's deck) stands on a still deck: the figure does not follow the ship's roll, so
  the feet would slide.
- Nerezza: the cutlass guard and knuckle bow and the shirt frill are slender and calm since 2ac2116; from the low camera
  forward of the bridge wing the hat brim casts no hard shadow across her face.

### 10. Soldiers' faces (stage H3)

- Every people had one face for all soldiers. `web/figureFaces.ts` describes three variants (veteran with thick brows,
  moustache and lines; young one with fair high brows, round blue eyes and a smile; hard one with a scar, a beard shadow
  as a tone band and a thin moustache), `paintFeatures` draws them; dots (stubble) are banned (they read as halftone).
  One atlas per variant with the same layout (`fig-<people>-army-f1` .. `-f3`, only the face cell differs), exported as
  `figatlas_<people>_army_f<n>` (korvat, dravon, alvenia), command as in the German part.
- Blender: `T.Ranks(..., faces=3)` and `K.Army(..., faces=3)` give every near soldier (classes 0 and 1) a material of a
  variant atlas from a random stream of its own (`link = 'OBJECT'`); the formation stays the same. Check sheet
  `anime.h3faces` (`FV_PEOPLE`).
- The Dravon wear balaclavas: only brows, eyes and scar differ; beyond about 30 m none of it shows.
