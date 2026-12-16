# Minas Tirith: Entwurf (16.12.2026)

Status: Entwurf, noch nicht freigegeben. Gebaut wird erst nach Freigabe.

## Ziel und Warum

Minas Tirith als Stufe-1-Wahrzeichen (`WAHRZEICHEN.md`, Nr. 1) in einer eigenen Testwelt bauen, damit es später nur noch ins Gelände der Vollwelt eingefügt wird. Es soll im Spiel aus der Ferne wie das Film-Weta-Modell wirken (weiße Stadt, sieben Ringe, Felsnase, Turm Ecthelions) und aus der Nähe begehbar, dicht und abwechslungsreich sein. Der Nutzer will ein extrem realistisches Mittelerde, nichts Standard-Minecraft.

## Festlegungen des Nutzers (16.12.2026)

- Größe: äußerer Ring etwa 360 Blöcke Durchmesser.
- Innenleben: alle Straßen, Tore, Plätze begehbar. Innen ausgebaut nur Wahrzeichen (Thronsaal, Häuser der Heilung, Zitadelle, Wirtshaus, Markt, Torhaus, Kaserne). Normale Häuser: Fassade mit einem einfachen Raum hinter der Tür.
- Felsnase (der Sporn): aus Blöcken gebaut, lokal ins Gelände des Mindolluin eingebettet, kein Eingriff in das freigegebene v5-Höhenmodell.
- Stil: Filmstil, aber sauberer. Weiß-graue Mischung (Quarz, Kalkstein, Stein, Diorit, polierter Diorit, Ziegel), schmale Pfeiler, viele Türmchen, grüne Kupferdächer, Banner, viel Blockvariation.
- Aufbau: Ansatz A (gemeinsame Geometrievorgabe, fünf Bau-Module, Opus plant, Sonnet baut).
- Der Nutzer verlangt ausdrücklich: Die Stadt muss in sich stimmig sein, kein Stilbruch, keine Bugs, keine Nähte durch die Aufteilung.

## Ziele, Nicht-Ziele, Anti-Ziele

Ziele: sieben Ringe mit Mauern, versetzte Tore, Felsnase, Zitadelle mit Turm, Weißer Baum, Thronsaal, Häuser der Heilung, Rath Dínen mit Gräbern der Könige, begehbare Straßen, Pläne für 100 bis 250 Häuser.

Nicht-Ziele: Rammas Echor und Pelennor-Felder, Harlond, Osgiliath, Innenausbau normaler Häuser, Straßen außerhalb der Stadt (eigenes Paket).

Anti-Ziele (Fehlschlag, auch wenn es technisch läuft): sichtbare Nähte zwischen Modulen, Stilbruch zwischen Ringen, Lücken oder Doppelbelegung an Modulgrenzen, schwebende Blöcke, nicht begehbare Tore, rechteckige Kästen ohne Variation, Stadt wirkt „hineingesetzt".

## Ansätze

A (gewählt): Eine feste Geometrievorgabe, fünf Module in getrennten Dateien, ein Zusammenfügen mit Prüfung. Vorteil: parallel, Dateien überschneiden sich nicht. Nachteil: Vorgabe muss vorher stimmen, deshalb Pilot (siehe unten).
B: handgebaute Vorlagen je Ring. Mehr Kontrolle, mehr Nähte.
C: alles nacheinander in einem Skript. Einfach, aber langsam.

## Aufbau von Ansatz A

Datei und Vorbild: `skripte/ort_minas_tirith.py` (Gelände, Zusammenfügen, Prüfung, Regionen schreiben) nach dem Muster von `ort_edoras.py`. Neue Module `skripte/mt_*.py`.

### Schritt 0: Vorgabe und Stilbaukasten (Opus, ein Agent, nacheinander)

Dieser Schritt macht die Konsistenz. Er ist bindend und danach schreibgeschützt für alle Bau-Agents.

1. `mt_geom.py` (nur Daten und Hilfsfunktionen):
   - Standort aus `karte_daten.json` und Höhenmodell bestimmen (Mindolluin-Fuß, Ausrichtung der Felsnase nach Osten). Fenster `CX`, `CZ`, `WIN`, Regionen.
   - Je Ring: Radius oder Konturlinie (nicht kreisrund, verzerrt wie `kontur` in Edoras), Plattformhöhe, Mauerhöhe, Mauerdicke, Torposition (Tore wechseln die Seite von Ring zu Ring), Zufahrtsrampe, Zinnen.
   - Felsnase: Lage, Höhe, Breite, Übergang in den Berg.
   - Wegenetz als Polylinien (Hauptstraße als Serpentine von Tor zu Tor), Plätze, Grundstücksparzellen je Ring (Polygone, ohne Überschneidung).
   - Wahrzeichen-Footprints (Zitadelle, Turm, Weißer Baum, Thronsaal, Häuser der Heilung, Wirtshaus, Markt, Torhaus, Kaserne, Rath Dínen).
   - Zuständigkeitskarte: Jede (x, z)-Zelle gehört genau einem Modul. Grenzstreifen (Ringmauern, Rampen, Tore) gehören dem Mauer-Modul, Häuser halten Abstand.
2. `mt_stil.py` (Stilbaukasten, von allen benutzt):
   - Materialpaletten je Höhenstufe und Verwitterung, ausgewählt über eine Rauschfunktion in Weltkoordinaten (nicht pro Agent oder Seed), damit Übergänge stetig sind.
   - Fassadenmodule (Pfeiler, Fensterbögen, Balkone, Erker), Dachformen, Türmchen mit Kupferdach, Banner, Laternen. Genau eine Laternenvariante wie bei Edoras.
   - Regeln: erlaubte Blöcke, Treppenrichtung (`facing` = Anstiegsrichtung), Dach massiv, Überstand, Verbindungszustände von Zäunen und Mauern.
3. Pilot: ein Ringabschnitt mit Mauer, Tor, drei Häusern, einer Gasse und einem Turm wird gebaut, gerendert und vom Nutzer angesehen (Spielprüfung in einer kleinen Testwelt). Erst danach geht es in die Parallelphase. So fällt der Stil vor dem Verteilen auf die Agents auf und nicht danach.

### Schritt 1: Fünf Bau-Module (Sonnet, parallel)

Jedes Modul liefert `bau(ctx)` und schreibt ausschließlich in seine Zuständigkeitszellen (Schreibzugriff im Kontext wird geprüft, Verstoß = Fehler):

1. `mt_gelaende.py`: Gelände, Felsnase, alle Ringmauern, Rampen, Tore, Zinnen, Treppen zwischen Ringen.
2. `mt_ringe_1_3.py`: Häuser, Gassen, Märkte, Torhaus, Kaserne, Wirtshaus der Ringe 1 bis 3.
3. `mt_ringe_4_6.py`: Häuser, Gassen, Plätze der Ringe 4 bis 6, hier mehr Türmchen und höhere Fassaden.
4. `mt_zitadelle.py`: Ring 7, Turm Ecthelions, Thronsaal, Weißer Baum, Häuser der Heilung.
5. `mt_umland.py`: Rath Dínen, Gräber der Könige, Bewuchs, Bäume, Gelände-Nahtstreifen außerhalb der Stadt, Weg zum Tor (kurz).

### Schritt 2: Zusammenfügen und Prüfung (ich, nacheinander)

- Alle Modulergebnisse vereinen, Doppelbelegung zählen (Soll 0).
- Nahtprüfungen an jeder Modulgrenze: Höhen von Mauerkrone, Plattform und Hausboden passen, Materialien laufen stetig, Wege schließen an.
- Begehbarkeit per Flutung: vom Haupttor bis zum Thron, von jedem Tor zu den benachbarten Ringen, alle Wahrzeichen-Türen von beiden Seiten.
- `pruefe_welt.py` (verbindlich, bestehen ohne Abschwächung), `schwebend()`, `validiere()` wie bei Edoras, `*_info.json` mit `kollisionen`, `pfahlspitzen`, `laternen`.
- Draufsicht und Querschnitte durch jede Ringgrenze als Bilder. Ein Opus-Prüfer sieht sie sich unabhängig an (Stilbruch, Lücken, Kanten).
- Zählung vorher und nachher bei jedem Filter (Häuser, Laternen, Bäume).
- Testwelt mit neuem Ordnernamen `ergebnisse/Mittelerde-MinasTirith1/`, kompletter Weltordner mit `level.dat`, `INDEX.md` mit Teleportbefehlen.

## Randbedingungen aus dem Projekt

- Bauhöhe Y −64 bis 320, Meeresspiegel 63. Wolken bei etwa Y 192, nur die Turmspitze darf darüber.
- `CLAUDE.md`, Fehlerkatalog und Bauregeln gelten vollständig (Treppen, Dächer, Blockentities, Fenster, Gras nur auf Erde, Bäume 4 Blöcke vom Wasser).
- Blockzustände (Verbindungen) setzt der Bauer selbst vollständig, ganz am Ende.
- Eine Welt gilt erst als geliefert, wenn die Abnahmeprüfung 0 Fehlerarten meldet. Nichts wird als „im Spiel geprüft" gemeldet.
- Alles Zufällige über feste Seeds, damit der Bau wiederholbar ist.
- Kanon geprüft vor dem Bau (Buch: sieben Ringe, versetzte Tore, Felsnase im Osten, Weißer Baum im Hof der Brunnen, Turm Ecthelions, Rath Dínen).

## Was dem Bauer überlassen ist

Genaue Radien, Höhen, Hausanzahl, Grundrisse, Materialverhältnisse, Position der Wahrzeichen innerhalb ihrer Ringe, genaue Form der Felsnase, Verteilung der Türmchen.

## Entscheidungen nach dem Builder-Check (meine Annahmen, bitte prüfen)

1. Lieferform: wie Edoras. Regionen werden direkt in Weltkoordinaten am echten Standort geschrieben, Geländeanpassung im Fenster gehört zur Stadt. Später einfügen heißt: Fenster in die Vollwelt übernehmen.
2. Kanon: Häuser der Heilung liegen im 6. Ring (Modul `mt_ringe_4_6.py`). Rath Dínen liegt hinter der Rückwand des 6. Rings, Zugang durch die Pforte Fen Hollen. Rath Dínen gehört in `mt_zitadelle.py`. `mt_umland.py` übernimmt nur Bewuchs, Bäume und Nahtstreifen außerhalb der Stadt. Dies ersetzt die Aufteilung oben, wo sie abweicht.
3. Zuständigkeit ist dreidimensional: je (x, z)-Zelle nach Y-Bereich. Das Gelände-Modul besitzt die tragende Hülle (Mauern, Rampen, Tore, Tunnel durch die Felsnase), Häuser auf oder an Mauern besitzen nur Blöcke über der Mauerkrone beziehungsweise vor der Wand. Die Zuständigkeitskarte ist die Quelle, nicht der Bau.
4. Häuser werden gebaut (Fassade und ein Raum), nicht nur parzelliert. Der Pilot enthält einige davon.
5. Nach dem Pilot gibt der Nutzer Stil und Geometrie frei. `mt_geom.py` wird vor dem Pilot vollständig festgelegt. Ändert sich die Geometrie danach, läuft Schritt 0 vor der Parallelphase neu. Stilkorrekturen allein ändern nur `mt_stil.py`.

## Offene Punkte (Entscheidung Planer, mit Begründung dokumentieren)

- Genauer Standort und Y-Höhe der Ebene (aus Höhenmodell).
- Ob die Stadt-Plattform eine lokale Geländeanpassung im Fenster braucht oder der Hang reicht.
