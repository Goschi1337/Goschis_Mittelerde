# Minas Tirith Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax. Ausführung nach Nutzerwunsch: Opus plant und prüft (Tasks 1 bis 4, 11, 12), Sonnet baut (Tasks 6 bis 10), Tasks 6 bis 10 laufen parallel.

**Goal:** Minas Tirith (sieben Ringe, Felsnase, Zitadelle, Rath Dínen) als Testwelt `ergebnisse/Mittelerde-MinasTirith1/` bauen, ohne Stilbruch und ohne Nähte zwischen den Modulen.

**Architecture:** `mt_geom.py` (Daten) und `mt_stil.py` (Baukasten) sind vorab festgelegt und für alle Bau-Module schreibgeschützt. Jedes Modul schreibt über `ctx.setb(...)`, das Schreibzugriffe gegen eine 3D-Zuständigkeitskarte prüft. `ort_minas_tirith.py` fügt zusammen, prüft Nähte und schreibt Regionen wie `ort_edoras.py`.

**Tech Stack:** Python 3 (numpy, scipy, Pillow, optional nbtlib), vorhandene `erzeuge.py`, `voxel.py`, `bauteile.py`, `begehbar.py`, `pruefe_welt.py`, `welt_anlegen.py`.

**Spec:** `docs/superpowers/specs/2026-12-16-minas-tirith-design.md`

## Global Constraints

- Sprache Deutsch, metrisch, Dezimalkomma, Datum tt.mm.jjjj in Texten und Dokumenten.
- Äußerer Ring etwa 360 Blöcke Durchmesser, sieben Ringe, Felsnase aus Blöcken, Filmstil sauber.
- Bauhöhe Y −64 bis 320, Meeresspiegel 63, Wolken etwa Y 192, nur die Turmspitze darf darüber.
- Treppen: `facing` = Anstiegsrichtung. Dächer massiv mit Überstand. Genau eine Laternenvariante.
- Zufälliges nur über feste Seeds und Weltkoordinaten-Rauschen, nie ein Seed je Agent.
- Neue Welt = neuer Ordnername. Kompletter Weltordner mit `level.dat`. Abnahme `pruefe_welt.py` 0 Fehlerarten, Prüfung nie abschwächen.
- `*_info.json` enthält `kollisionen`, `pfahlspitzen`, `laternen` (leere Listen erlaubt).
- Nichts als „im Spiel geprüft" melden. Commits nur auf Wunsch des Nutzers.
- Vor Änderungen an `erzeuge.py` Sicherungskopie, danach Testregion Mindolluin vorher und nachher vergleichen.

## Review Focus

- Zwei Module schreiben dieselbe Zelle: muss mit Fehler abbrechen, nicht still überschreiben.
- Tor eines Rings führt in eine Mauer oder Rampe endet in der Luft: Flutungsprüfung muss es melden.
- Haus mit Tür auf Mauerkrone ohne Zugang: Begehbarkeitsprüfung.
- Materialsprung an der Ringgrenze: Stilprüfung vergleicht Palettenverteilung links und rechts der Naht.
- Hang unter der Stadt endet in senkrechter Wand oder Lücke zum Gelände: Nahtstreifen prüfen.
- Häuser am Mauerfuß ohne Fundament oder in der Luft: `schwebend()`.
- Python fehlt auf dem PC (`python` zeigt Windows-Store-Hinweis): Task 0 klärt das.

---

### Task 0: Umgebung und Standort

**Files:** Create `skripte/mt_umgebung.md` (Notiz, keine Quelle der Wahrheit).

**Interfaces:** Produces: Aufrufbefehl für Python (`python` oder `py`), Pfad zu `skripte/out/hoehe_v6.npy`, `skripte/biom/biom_v6.npy`.

- [ ] **Step 1:** Mit PowerShell `py --version` und `python --version` prüfen, funktionierenden Befehl festhalten.
- [ ] **Step 2:** Prüfen, ob `skripte/out/hoehe_v6.npy` und `skripte/biom/biom_v6.npy` existieren. Falls nicht, in `skripte/` die Kette aus dem Leitfaden ausführen: `gcc -O3 -o hydro hydro.c -lm`, `erweitere_karte.py`, `hoehenmodell_v5.py`, `hoehenmodell.py`, `biome_v5.py`, `biome.py`.
- [ ] **Step 3:** Mit `python -c "import numpy, scipy, PIL"` Abhängigkeiten prüfen. Erwartet: kein Fehler.
- [ ] **Step 4:** Edoras-Baseline: `python ort_edoras.py <Scratch>/edoras_check` läuft durch (zeigt, dass die Vorlage hier funktioniert).

### Task 1: Geometrievorgabe `mt_geom.py` (Opus)

**Files:** Create `skripte/mt_geom.py`, `skripte/test_mt_geom.py`.

**Interfaces:**
Produces (alle Namen verbindlich):
- Konstanten `CX, CZ: int`, `WIN: int`, `BASE: int` (Y der Ebene am Haupttor), `REGIONEN: list[tuple[int,int]]`.
- `RINGE: list[Ring]`, `Ring = dict(idx:int 1..7, kontur: Callable[[float],float] (Winkel→Radius), plattform_y:int, mauer_h:int, mauer_d:int, tor_winkel:float, rampe: dict)`.
- `FELSNASE: dict(achse_winkel:float, hoehe:int, breite:int, tunnel_ring:list[int])`.
- `WEGE: list[list[tuple[float,float]]]` (Polylinien in u/w Koordinaten relativ zur Mitte), `PLAETZE: list[dict]`.
- `PARZELLEN: list[dict(id:int, ring:int, poly:list[tuple], front_weg:int, modul:str)]`.
- `WAHRZEICHEN: dict[str, dict(footprint:list[tuple], y0:int, modul:str)]` mit den Schlüsseln `zitadelle, turm, weisser_baum, thronsaal, heilung, wirtshaus, markt, torhaus, kaserne, rath_dinen`.
- `owner(x:int, y:int, z:int) -> str` (Modulname, `'frei'` oder `'gelaende'`), `OWNERS = ['gelaende','ringe_1_3','ringe_4_6','zitadelle','umland']`.
- `grenzstreifen() -> set[tuple[int,int]]`.

- [ ] **Step 1: Test schreiben** `test_mt_geom.py` mit: `test_sieben_ringe_monoton` (Radien und Plattformhöhen steigen mit idx, Höhendifferenz je Ring zwischen 10 und 24), `test_aussendurchmesser` (Ring 1 liegt zwischen 340 und 380 Blöcken), `test_tore_wechseln_seite` (Winkeldifferenz benachbarter Tore mindestens 90 Grad), `test_zustaendigkeit_eindeutig` (Zufallsstichprobe 20.000 Punkte: `owner` liefert genau einen Namen aus `OWNERS`), `test_parzellen_ueberschneiden_nicht` (Polygon-Schnitt leer, Mindestabstand 1), `test_heilung_im_ring_6` und `test_rath_dinen_hinter_ring_6`, `test_turmspitze_hoehe` (BASE + Gesamthöhe ≤ 300).
- [ ] **Step 2:** `python test_mt_geom.py` ausführen. Erwartet: FAIL (Modul fehlt).
- [ ] **Step 3: Implementieren.** Standort aus `karte_daten.json` und `out/hoehe_v6.npy` (Fuß des Mindolluin, Felsnase nach Osten, Ebene möglichst flach). Konturen verzerrt wie `kontur` in `ort_edoras.py`, nicht kreisrund. Begründung der Standortwahl als Kommentar am Dateikopf.
- [ ] **Step 4:** Test ausführen. Erwartet: alle PASS.
- [ ] **Step 5:** Draufsicht (PNG) der Zuständigkeitskarte nach `skripte/out/mt_geom_draufsicht.png` rendern und ansehen.

### Task 2: Stilbaukasten `mt_stil.py` (Opus)

**Files:** Create `skripte/mt_stil.py`, `skripte/test_mt_stil.py`.

**Interfaces:**
Produces:
- `palette(x:int, y:int, z:int, art:str) -> str` (Blockname, deterministisch aus Weltkoordinaten-Rauschen und Höhe; `art` in `'mauer','haus','dach','boden','pfeiler','zier'`).
- Bauteile, jeweils `-> Vox` (aus `voxel.py`): `fassade(breite:int, hoehe:int, seed:int)`, `pfeiler(h:int)`, `fensterbogen()`, `balkon(breite:int)`, `erker()`, `dach_giebel(l:int, b:int)`, `dach_walm(l:int, b:int)`, `tuermchen(h:int, kupfer:bool)`, `zinne(l:int)`, `banner(farbe:str)`, `laterne_pfosten()`, `haus(breite:int, tiefe:int, geschosse:int, seed:int)` (Fassade plus ein begehbarer Raum, Tür auf Bodenhöhe).
- `ERLAUBT: set[str]` (zulässige Blockfamilien), `pruefe_blocks(blocks: dict) -> list[str]` (Meldungen).

- [ ] **Step 1: Tests:** `test_palette_deterministisch` (gleiche Koordinate gleicher Block), `test_palette_stetig` (Anteil Palettenwechsel zwischen Nachbarzellen unter 25 %), `test_haus_begehbar` (`begehbar.frei` findet Weg von der Tür in den Raum), `test_dach_massiv` (kein Hohlraum im Querschnitt), `test_treppenrichtung` (jede Dachtreppe steigt zum First), `test_nur_erlaubte_blocks`.
- [ ] **Step 2:** Test ausführen, Erwartet: FAIL.
- [ ] **Step 3: Implementieren** mit `bauteile.py` und `voxel.py` als Grundlage. Filmstil: Quarz, Kalkstein (smooth_stone, calcite), Diorit, polierter Diorit, Steinziegel, Kupferdächer (oxidized/weathered cut_copper_stairs), schmale Pfeiler, Banner weiß-silber.
- [ ] **Step 4:** Tests ausführen, Erwartet: PASS. Kontaktbogen der Bauteile mit `vorschau_kat.py`-Muster nach `skripte/out/` rendern und ansehen.

### Task 3: Rahmen `ort_minas_tirith.py` mit Schreibwächter (Opus)

**Files:** Create `skripte/ort_minas_tirith.py`, `skripte/test_mt_rahmen.py`. Vorbild `ort_edoras.py` (`gelaende`, `setb`, `setze`, `validiere`, `schwebend`, `in_buckets`, `main`).

**Interfaces:**
Produces:
- `class Ctx` mit `Ctx.setb(modul:str, x:int, y:int, z:int, block:str) -> None` (wirft `ZustaendigkeitsFehler`, wenn `mt_geom.owner(x,y,z) != modul`), `Ctx.setze(modul, vox, wx, wz, y0)`, `Ctx.boden(x,z) -> int`, `Ctx.W: dict`, `Ctx.BE: list`, `Ctx.log: list[str]`.
- Jedes Bau-Modul exportiert `bau(ctx: Ctx) -> dict` mit Zählern (`{'blocks':int, 'haeuser':int, ...}`).
- `main(out: str, module: list[str]|None)`: baut Gelände im Fenster, ruft Module in fester Reihenfolge `gelaende, ringe_1_3, ringe_4_6, zitadelle, umland`, vereint, schreibt Regionen.

- [ ] **Step 1: Tests:** `test_fremde_zelle_wirft` (Modul `ringe_1_3` schreibt auf Zelle von `gelaende`, erwartet `ZustaendigkeitsFehler`), `test_eigene_zelle_ok`, `test_doppelbelegung_null` (zwei Läufe mit Dummy-Modulen, `kollisionen == []`).
- [ ] **Step 2:** Ausführen. Erwartet: FAIL.
- [ ] **Step 3: Implementieren.** Gelände im Fenster `CX, CZ, WIN` wie `gelaende()` in Edoras, mit Hangeinbettung der Felsnase an den Mindolluin. Module nur über `importlib` laden, damit fehlende Module beim Pilot übersprungen werden.
- [ ] **Step 4:** Test ausführen. Erwartet: PASS.

### Task 4: Pilot-Ausschnitt (Opus baut, Nutzer prüft)

**Files:** Create `skripte/mt_pilot.py`.

**Interfaces:** Consumes Tasks 1 bis 3. Produces: `python mt_pilot.py ORDNER` schreibt eine kleine Welt mit einem Ringabschnitt (Mauer, Tor, drei Häuser, Gasse, ein Turm, ein Stück Felsnase).

- [ ] **Step 1:** Pilot mit den Funktionen aus `mt_stil.py` bauen, Zuständigkeit über `Ctx`.
- [ ] **Step 2:** `welt_anlegen.py` mit neuem Ordner `ergebnisse/Mittelerde-MinasTirith-Pilot/` ausführen. Erwartet: Rückgabewert 0.
- [ ] **Step 3:** Draufsicht und Querschnitt als PNG ansehen.
- [ ] **Step 4: HALT.** Nutzer prüft im Spiel Stil und Geometrie und gibt frei. Änderungen an Geometrie: Task 1 neu. Änderungen am Stil: nur Task 2. Erst nach der Freigabe weiter.

### Tasks 6 bis 10: Bau-Module (Sonnet, parallel, jeweils eigener Agent)

Jeder Agent bekommt: Spec, diesen Plan, `mt_geom.py`, `mt_stil.py`, `ort_minas_tirith.py`. Jeder darf nur seine Datei schreiben. Jede Aufgabe endet mit einem eigenen Test und einem Lauf mit nur diesem Modul (`python ort_minas_tirith.py OUT --module <name>`).

Gemeinsame Schritte je Modul:
- [ ] **Test zuerst:** `test_mt_<modul>.py` prüft Zähler (Mindestanzahl Häuser/Türme), 0 Zuständigkeitsfehler, `begehbar`-Test für jede Tür.
- [ ] **Implementieren:** `bau(ctx)` nur mit `ctx.setb`/`ctx.setze` und den Bauteilen aus `mt_stil.py`, keine eigenen Materialpaletten.
- [ ] **Lauf und Prüfung:** Modul alleine ausführen, `schwebend()`-Meldungen beheben (Ursache am Bauwerk, nicht Entfernen).

**Änderung nach Pilot (16.12.2026):** Geometrie horizontal +20 %, Stadt in den Berg gebaut (Rückseite am Hang, Mauern gehen in den Fels über, Gelände-Modul besitzt den Hangeinschnitt), Laternenraster in `mt_geom`. Task 1 wird entsprechend neu gelaufen, der Pilot wird danach neu gebaut. Außerdem: Baumkronen-Prüfung (`pruefe_baeume.py`).

### Task 6: `mt_gelaende.py`
Mauern, Rampen, Tore, Zinnen, Treppen zwischen den Ringen, Felsnase, Tunnel für die Hauptstraße. Produces: `bau(ctx)`, Konstante `TORE: list[dict(ring:int, x:int, y:int, z:int, richtung:str)]` für die Flutungsprüfung.

### Task 7: `mt_ringe_1_3.py`
Häuser, Gassen, Markt, Torhaus, Kaserne, Wirtshaus in Ring 1 bis 3 nach `PARZELLEN` (Modul `ringe_1_3`). Dichte steigt nach innen. Tür zeigt zum `front_weg`.

### Task 8: `mt_ringe_4_6.py`
Wie Task 7 für Ring 4 bis 6, höhere Fassaden, mehr Türmchen, Häuser der Heilung in Ring 6.

### Task 9: `mt_zitadelle.py`
Ring 7, Turm Ecthelions (Spitze bis höchstens Y 300), Thronsaal innen (Thron erreichbar), Weißer Baum im Hof (Sonderbaum aus Birkenstamm und weißem Laub, nur auf Erde), Rath Dínen mit Gräbern und Pforte Fen Hollen.

### Task 10: `mt_umland.py`
Bewuchs, Bäume (Zypressen, Eichen, Abstand 4 Blöcke zu Wasser), Nahtstreifen zwischen Stadt und Gelände, kurzer Weg zum Haupttor. Nach dem Bau von Gras nur auf Erde prüfen (`_bodenpflanzen_pruefen`).

### Task 11: Zusammenfügen und Nahtprüfung (Opus)

**Files:** Create `skripte/mt_pruefe.py`, `skripte/test_mt_pruefe.py`.

**Interfaces:** Produces: `pruefe(W:dict, geom) -> list[str]` mit den Teilprüfungen `doppelbelegung`, `hoehen_an_grenzen`, `material_naht`, `begehbarkeit_flutung` (Haupttor → Thron, jedes Tor zum nächsten Ring, alle Wahrzeichen-Türen von beiden Seiten), `nahtstreifen_gelaende`.

- [ ] **Step 1: Tests** mit absichtlich eingebauten Fehlern: `test_findet_doppelbelegung`, `test_findet_hoehenversatz` (Mauerkrone 2 Blöcke zu niedrig), `test_findet_materialsprung`, `test_findet_gesperrtes_tor`. Erwartet vorab: FAIL.
- [ ] **Step 2: Implementieren.** Ausgabe Soll: 0 Meldungen.
- [ ] **Step 3:** Voller Lauf `python ort_minas_tirith.py <Ordner>` und `python mt_pruefe.py <Ordner>`. Fehler bei Modulen beheben lassen (Rückgabe an den zuständigen Sonnet-Agent, nicht selbst überschreiben).
- [ ] **Step 4:** Anzahl Häuser, Türmchen, Laternen, Bäume vorher/nachher je Filter nennen.
- [ ] **Step 5: Beleuchtung (Nutzerwunsch 16.12.2026).** Neue Teilprüfung `beleuchtung`: Blocklicht aus Laternen (15), Fackeln, Lagerfeuern per Flutung berechnen, jede begehbare Zelle der Stadt (Straßen, Plätze, Treppen, Tunnel, Innenräume) muss Licht ≥ 1 haben (damit keine Mobs spawnen), Straßen ≥ 8. Test mit absichtlich dunklem Gassenstück. Die Module setzen Laternen nach `mt_geom.LATERNEN_RASTER`.

### Task 12: Welt, Abnahme, Dokumentation (Opus)

- [ ] **Step 1:** `python welt_anlegen.py ergebnisse/Mittelerde-MinasTirith1 <Spawn> ...` und Abnahmeprüfung `python pruefe_welt.py ergebnisse/Mittelerde-MinasTirith1`. Erwartet: 0 Fehlerarten, Warnungen einzeln nennen.
- [ ] **Step 2:** `INDEX.md` mit Teleportbefehlen (Haupttor, jeder Ring, Zitadelle, Thronsaal, Heilung, Rath Dínen, Turm).
- [ ] **Step 3:** Draufsicht und je ein Querschnitt durch jede der sechs Ringgrenzen als PNG. Ein unabhängiger Opus-Prüfer sieht sie an (Stilbruch, Lücken, Kanten) und meldet Befunde; Befunde beheben.
- [ ] **Step 4:** `CLAUDE.md` um Abschnitt „Minas Tirith" ergänzen (Stand, Lernpunkte, offene Prüfung im Spiel). Obsidian-Notiz erst nach Rückfrage beim Nutzer.
- [ ] **Step 5:** Nutzer die Welt zur Spielprüfung geben. Nichts als im Spiel geprüft melden.

## Self-Review

- Spec-Abdeckung: Standort/Geometrie (1), Stil (2), Zuständigkeit 3D (1, 3), Pilot (4), fünf Module (6 bis 10), Zusammenfügen und Prüfungen (11), Abnahme und Dokumentation (12). Kein Spec-Punkt ohne Task.
- Namen konsistent: `owner`, `OWNERS`, `Ctx.setb`, `bau(ctx)`, `TORE`, Modulnamen `gelaende, ringe_1_3, ringe_4_6, zitadelle, umland`.
- Offen und bewusst: genaue Radien, Hausanzahl, Grundrisse sind dem Bauer überlassen (Spec).
