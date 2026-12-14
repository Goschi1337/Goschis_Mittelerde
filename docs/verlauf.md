# Mittelerde-Welt (Minecraft 1.21.1, Fabric)

Stand: 14.12.2026 (Höhenmodell Version 5)

Ganz Mittelerde im Dritten Zeitalter mit Aman und Númenor, 50.000 × 30.000 Blöcke (Variante C, in Version 5 im Westen um 5.000 Blöcke Ozean erweitert), nur Vanilla-Blöcke, ohne Bezug zum Modpack, als vorgenerierte Weltdatei für den Fabric-Server.

## Vorgehen

1. Festlegungen: erledigt
2. Kartenentwurf: freigegeben am 14.12.2026 (`karte/mittelerde-karte.html`)
3. Höhenmodell: Version 5 ist freigegeben (14.12.2026, `ergebnisse/`)
4. Biome und Oberfläche: freigegeben am 14.12.2026, Mallorn wird Variante B (Gold-Laub-Mix)
5. Testregion (4 Regionen) liegt vor (`ergebnisse/Mittelerde-Test/`, kompletter Weltordner), Laden auf dem Server steht aus
6. Vollerzeugung der Landschaft ohne Orte
7. Server-Einbau der Landschaft, Welt ist danach spielbar
8. Orte in Paketen: Wahrzeichen, mittlere Orte, Landmarken, Straßen
9. Abnahme und Feinschliff

## Ordner

- `karte/`: freigegebener Kartenentwurf (HTML, im Browser öffnen)
- `skripte/hoehenmodell.py`: erzeugt das Höhenmodell aus `karte_daten.json`
- `skripte/hydro.c`: Abflussberechnung, vorher kompilieren: `gcc -O3 -o hydro hydro.c`
- `skripte/karte_daten.json`: Küsten, Gebirge, Flüsse, Wälder, Regionen und Orte der Karte
- `ergebnisse/hoehe_v5.png`: 16-Bit-Höhenkarte, Wert = (Y + 64) × 100, 1 Pixel = 16,7 Blöcke (3.000 × 1.800 Pixel)
- `ergebnisse/hoehe_v5.npy`: dieselbe Höhe als float32 (Y-Werte)
- `ergebnisse/masken_v5.npz`: Masken für Land, See, Fluss, Bach, Sumpf, Lava
- `ergebnisse/wasser_v5.npz`: Wasserspiegel (Y) je Pixel für Meer, Seen, Flüsse, Sumpftümpel, sonst NaN
- `ergebnisse/relief_v5.png`: Reliefkarte mit Raster und Wahrzeichen

## Koordinaten

Ursprung oben links (Nordwestecke), x nach Osten, z nach Süden. Meeresspiegel bei Y = 63, Baugrenze Y = 320, Weltboden Y = −64.

## Ausführen

```
pip install numpy scipy pillow
cd skripte
gcc -O3 -march=native -o hydro hydro.c
python hoehenmodell.py
python biome.py
python mallorn.py
python erzeuge.py 71 42 72 43 ../ergebnisse/Mittelerde-Test/region
python welt_anlegen.py ../ergebnisse/Mittelerde-Test 37000 243 22200 37376 22528 3000
```

Die Ausgabe landet im Unterordner `out`. Laufzeit bei 3.000 × 1.800 Pixeln: etwa 40 Sekunden.

## Westmeer (Version 5)

Zwischen Aman/Númenor und dem Festland liegt ein 9.000 bis 10.000 Blöcke breites Meer, in der Mitte mit einer Rinne bis Y −49. Technisch bleiben `skripte/karte_daten.json` und die Kartendatei im Entwurfsrahmen (45 × 30); ab x = 8,55 liegt in den fertigen Rastern alles um 5,0 (5.000 Blöcke) weiter östlich. Das steht im Schlüssel `ozean` der JSON-Datei und gilt auch für `karte/mittelerde-karte.html`, die die Verschiebung beim Laden selbst anwendet. Die Meerestiefe wächst mit dem Abstand zur Küste: flacher Schelf, Hang, dann Tiefsee.

## Gewässer und Umland (ab Version 3, ergänzt in Version 4)

- Flüsse entstehen aus einer Abflussrechnung über das Höhenmodell: Wasser läuft bergab, jeder Fluss hat ein durchgehend fallendes Bett und mündet auf Meereshöhe (Y 63 bis 64). Die Hauptflüsse aus der Karte (Anduin, Baranduin, Gwathló, Isen, Entwasser, Celduin, Morgulduin und weitere) sind fest vorgegeben, Nebenflüsse und Bäche ergeben sich aus dem Gelände.
- Breite wächst mit dem Einzugsgebiet: Bach etwa 6 Blöcke, Anduin vor der Mündung etwa 65 Blöcke.
- Seen haben einen eigenen Wasserspiegel und unregelmäßige Ufer. Evendim, Esgaroth-See und Nen Hithoel haben einen Ausfluss, das Meer von Rhûn und das Meer von Núrnen sind abflusslose Senken. Dazu kommen natürliche Bergseen in feuchten Gegenden.
- In Mordor regnet es nicht, dort gibt es nur den Morgulduin.
- Mordor ist größer (etwa 8.900 × 7.300 Blöcke, vorher 7.000 × 6.000). Umland: Totensümpfe mit Tümpeln, Dagorlad als weite Ebene, Emyn Muil als Felsplatte, Ithilien als Waldstreifen, Delta der Anduin, Schwanenfleet und Gladdenfelder als Sümpfe.

## Orte und Flächen (Version 4 und 5)

Version 5 ergänzt Beutelsend, Krickloch, Parth Galen, die Leuchtfeuer von Gondor (Eilenach, Nardol, Erelas, Min-Rimmon, Calenhad, Halifirien), Calembel, Durthang, Adlerhorst und Rammas Echor. Die Leuchtfeuer und der Adlerhorst sind auch im Gelände als Hügel und Gipfel angelegt. Der Spiegelsee ist größer.


Nach Prüfung gegen Bücher und Filme sind ergänzt: 23 Orte (u. a. Furt des Bruinen, Goblinstadt, Westtor von Moria, Spiegelsee, Cerin Amroth, Dwimorberg, Amon Dîn, Aldburg, Torech Ungol, Udûn), zwölf Flächen mit eigenem Gelände (Dunland, Hollin, Hügelgräber, Pelennor, Lebennin, Lossarnach, Anfalas, Harondor, Emyn Arnen, Schlimmheide, Khand, Núrn), die Langen Marschen und neun weitere Flüsse. Die Flächen stehen in `skripte/karte_daten.json` unter `areas`, Orte unter `sites`, Flüsse unter `rivers`.

## Biome und Oberfläche (Phase 4, Entwurf)

`skripte/biome.py` ordnet jedem Rasterpunkt eine von 35 Klassen zu (Meer in drei Tiefen, Küsten, Flüsse, Eiswüste, Gebirge nach Höhe, Mordor, Wälder, Grasland, Harad, Khand, Aman, Númenor). Grundlage sind Höhe, Neigung, Gewässer und die Regionsmasken aus dem Höhenmodell (`ergebnisse/regionen_v5.npz`). Die Grenzen der Regionen werden leicht verwackelt, damit sie nicht wie gerade Polygonkanten aussehen.

- `ergebnisse/biom/biom_v5.npy`: Klassen-Nummer je Pixel (uint8), gleiches Raster wie die Höhe
- `ergebnisse/biom/biom_v5.png`: Farbkarte
- `ergebnisse/biom/biom_klassen.json`: je Klasse Name, Vanilla-Biom, Deckblock, Füllblock, Bewuchs, Flächenanteil
- `ergebnisse/biom/mallorn_a.png`, `_b.png`, `_c.png`: drei Vanilla-Varianten für Mallornbäume

Die Biome gelten für die spätere Erzeugung als 4×4-Blöcke-Raster, das 16,7-Blöcke-Raster wird dabei mit Rauschen auf Blockgenauigkeit verfeinert.

## Testregion (Phase 5)

`skripte/erzeuge.py` schreibt fertige Chunks im Format von Minecraft 1.21.1 (Datenversion 3955, Status full) als Regionsdateien. Aufruf: `python erzeuge.py RX0 RZ0 RX1 RZ1 Zielordner`, eine Region sind 512 × 512 Blöcke. Die Testregion umfasst `r.71.42`, `r.72.42`, `r.71.43` und `r.72.43` (Welt-x 36.352 bis 37.376 und 37.376 bis 38.400, Welt-z 21.504 bis 22.528 und 22.528 bis 23.552) mit dem Mindolluin, dem Hang von Minas Tirith, Hügelland und einem Fluss.

Enthalten sind Gelände, Gestein mit Tiefenschiefer und Grundgestein, Deckblöcke nach Biomklasse, Wasser, Flussrinnen, Lava am Vulkan und die Biome. Noch nicht enthalten sind Bäume, Gras, Blumen und Bauwerke. Das Licht berechnet der Server beim ersten Laden.

Fertige Testwelt: `ergebnisse/Mittelerde-Test/` ist ein kompletter Weltordner (`level.dat` und `region/`). Laden auf dem Server: Server stoppen, den Ordner `Mittelerde-Test` in den Serverordner kopieren, in `server.properties` `level-name=Mittelerde-Test` setzen, Server starten. Der Spawn liegt am Hang unter Minas Tirith (x 37.000, y 243, z 22.200). Zum Mindolluin: `/tp @s 36500 278 21800`. Die Weltgrenze ist 3.000 Blöcke breit um die Testregion. Für Einzelspieler den Ordner nach `.minecraft/saves` kopieren.

Der Generator der Welt ist Leere: Außerhalb der erzeugten Chunks entsteht nichts, es gibt dort also keinen harten Übergang zu normalem Gelände, sondern Void. Die `level.dat` ist von Hand nach dem Format von 1.21.1 geschrieben und noch nicht in Minecraft geladen worden. Meldet der Server einen Fehler beim Lesen der `level.dat`, die Datei löschen und die Welt vom Server neu anlegen lassen, dann nur den Ordner `region` hineinkopieren und mir die Fehlermeldung schicken.

Messung: 6,5 Millisekunden je Chunk auf einem Kern, 4,2 MB je Region. Hochgerechnet auf 5,9 Mio. Chunks sind das etwa 10,6 Kernstunden und rund 24 GB für die Vollwelt, noch ohne Bäume und Bauwerke. Auf 8 Kernen ergibt das ungefähr 1,5 Stunden.

## Gewählte Höhen (Version 2)

Version 2 baut steile Gebirge mit Graten und Tälern. Etwa 1 % der Landfläche ist steiler als 24°, die steilsten Stellen erreichen über 45°.

- Taniquetil: Y 320 (höchster Punkt der Welt), Pelóri verschoben nach x 4.500, damit sie nicht als Steilwand im Meer enden
- Schicksalsberg: Kraterrand Y 305, Fußradius 1.100 Blöcke, Strebepfeiler und Aschemantel bis etwa 4.000 Blöcke Radius
- Mordor: Ringgebirge mit steilen Innenwänden, Kämme bis etwa Y 290 im Nordwesten, niedriger im Südosten, Pässe bei Morannon, Cirith Ungol und Morgultal
- Caradhras Y 290, Gundabad Y 288, Mindolluin Y 278
- Einsamer Berg Y 250, Meneltarma Y 250 mit ebenem Gipfel
- Meeresboden fällt im Westmeer bis etwa Y −49 (rund 110 Blöcke Wassertiefe), siehe Abschnitt Westmeer
