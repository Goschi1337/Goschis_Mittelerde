# Goschis Mittelerde: Projektanleitung für Claude

Stand: 14.12.2026. Dieses Dokument enthält alles, was eine neue Sitzung braucht, um ohne Rückfragen weiterzuarbeiten.

## 1. Ziel

Eine vollständige, möglichst realistische Mittelerde-Welt für Minecraft 1.21.1 (Fabric-Server auf PufferPanel in einem Proxmox-LXC). Es ist eine neue Vanilla-Welt ohne Verbindung zum 500-Mod-Modpack des Nutzers. Die Welt wird komplett per Computer erzeugt, als vorgeneriertes Regionsformat (.mca). Das Endergebnis ist ein fertiger Weltordner (`level.dat` und `region/`), den der Nutzer nur in den Server kopiert.

Der Anspruch geht über Tolkiens Text hinaus: ein extrem realistisches Mittelerde, das nicht nach Standard-Minecraft aussieht (eigene Bäume, umgestürzte Stämme, Wege, kleine Höfe und Dörfer, Easter Eggs).

## 2. Regeln für die Zusammenarbeit

- Sprache: Deutsch. Immer das metrische System. Dezimaltrennzeichen Komma, Tausendertrennzeichen Punkt, Datum als tt.mm.jjjj.
- Der Nutzer will bei Fragen genaue, ausführliche Erklärungen und sagt ehrlich, wenn etwas schlecht aussieht. Fehler offen als eigene Fehler benennen, nichts schönreden.
- Es gibt einen Obsidian-Vault "Goschis AI Informationen". Wichtige, finale Ergebnisse gehören dort hinein, nicht jeder Arbeitsschritt. Mittelerde ist ein Hobbyprojekt, Schreiben im Vault ist erlaubt, sobald Ordnerzugriff darauf besteht. Bei Chats mit Arbeitskontext vorher fragen.
- Nichts als "im Spiel geprüft" melden, was nur im Rückleseprogramm oder in der Draufsicht geprüft wurde. In der Entwicklungsumgebung läuft kein Minecraft-Server.

## 3. Festlegungen

- Gebiet: ganz Mittelerde im Dritten Zeitalter, dazu Aman/Valinor als Insel und Númenor als intakte Insel. Kein Beleriand.
- Größe: 50.000 × 30.000 Blöcke (etwa 5,9 Mio. Chunks, etwa 5.800 Regionsdateien, etwa 24 GB ohne Gebäude). Im Westen wurden 5.000 Blöcke Ozean eingeschoben.
- Reihenfolge: erst Landschaft ohne Städte, danach Bauwerke in Paketen (1 Wahrzeichen, 2 mittlere Orte, 3 kleine Siedlungen und Landmarken, 4 Wege).
- Karte und Höhenmodell v5 sind freigegeben (14.12.2026). Biomkarte mit 35 Klassen ist freigegeben.
- Mallorn: Variante B "Gold-Laub-Mix". Stamm aus Birkenstamm, Krone aus gelbem Betonpulver, Birkenlaub (dauerhaft) und Heuballen im Verhältnis 6:3:1. Betonpulver nur dort, wo darunter ein Block liegt, sonst fällt es.
- Rechner für die Vollgenerierung: Empfehlung ist der PC des Nutzers (Ryzen 7 5700X), formell noch offen.
- Ozean: sehr tief (Meeresboden bis Y −49, etwa 110 Blöcke tief in der Mitte des Westmeers).

## 4. Koordinaten und Höhen

- Karteneinheit 1.000 Blöcke. x nach Osten, z nach Süden, Ursprung oben links. Raster 3000 × 1800 Pixel, 16,67 Blöcke je Pixel.
- Bauhöhe Y −64 bis 320, Meeresspiegel Y 63.
- Entwurfsrahmen (45 × 30) und Endrahmen (50 × 30): `karte_daten.json` und die Karten-HTML bleiben im Entwurfsrahmen. Ab x ≥ 8,55 ist im Endrahmen alles um +5,0 verschoben (Schlüssel `ozean` in der JSON).
- Höhenneuskalierung in `erzeuge.py` (Funktion `remap`): Das Höhenmodell war im Flachland zu hoch. Über dem Meeresspiegel wird stückweise linear gestaucht (`RM_D` nach `RM_V`), Obergrenze etwa Y 298. Die Wolken liegen client-seitig bei etwa Y 192, der Großteil des Landes soll darunter liegen, nur große Gipfel darüber.

## 5. Pipeline und Dateien

Alle Skripte liegen in `skripte/`. Sie lesen und schreiben neben sich: Zwischenergebnisse in `skripte/out/`, Biomdaten in `skripte/biom/` (beides nicht im Repository, nur `skripte/biom/biom_klassen.json` ist versioniert). Ein Aufrufer für alle Schritte ist `skripte/bauen.py` (`hoehe`, `biome`, `region`, `welt`, `test`). Ausgegebene Welten liegen außerhalb des Repositories.

1. `hoehenmodell.py`: Masken, Gebirgsketten, Mordor-Wall, Vulkan, Flüsse, Seen und Sümpfe (Hydrologie über `hydro.c`, vorher mit `gcc -O3 -o hydro hydro.c` bauen), westliches Meer. Schreibt `out/hoehe_v5.npy`, `masken_v5.npz`, `wasser_v5.npz`, `regionen_v5.npz`, Reliefbilder.
2. `biome.py`: 35 Klassen (Klasse, Vanilla-Biom, Deckblock, Füllblock, Bewuchs) nach `biom/biom_v5.npy` und `biom_klassen.json`. `mallorn.py` rendert die Mallorn-Varianten.
3. `erzeuge.py`: Regionsschreiber (Anvil, DataVersion 3955). Aufruf: `python erzeuge.py RX0 RZ0 RX1 RZ1 [Ausgabeordner]`. Eine Region sind 512 × 512 Blöcke. Erwartet die Ordner `out/` und `biom/` neben dem Skript.
4. `welt_anlegen.py`: schreibt die `level.dat`. Aufruf: `python welt_anlegen.py Weltordner SpawnX SpawnY SpawnZ Grenzmitte_X Grenzmitte_Z Grenzgroesse [Name]`. Der Overworld-Generator ist `minecraft:flat` mit Biom `the_void`, außerhalb geschriebener Chunks entsteht also nichts.
5. `karte/mittelerde-karte.html`: SVG-Kartenentwurf mit 96 Orten.

Abhängigkeiten: Python 3 mit numpy, scipy, Pillow; optional nbtlib zum unabhängigen Rücklesen; gcc für `hydro`.

Wichtige Technik in `erzeuge.py`:
- Chunks im Status `minecraft:full`, 24 Sektionen (Y −4 bis 19), `isLightOn` 0, das Licht berechnet der Server beim ersten Laden.
- Gelände: kubische Spline-Interpolation des Höhenrasters, Wertrauschen (stetig über Regionsgrenzen), Flussrinnen über geglättete Masken `FR`/`FB`, Seen mit bis zu 7 Blöcken Tiefe, Gewässer nur dort, wo das Gelände unter dem Pegel liegt.
- Täler: Gelände steigt vom Gewässer aus höchstens mit 0,6 Blöcken je Block an.
- Schichten: Gras, 3 bis 4 Blöcke Erde, Stein, ab etwa Y 0 Tiefenschiefer, Grundgestein Y −64 bis −60.
- Weiche Übergänge Gras, Fels, Schnee über Nähefelder `ROCKF`/`SNOWF`.
- Biome: wenige Vanilla-Biome (zusammengefasst über `MERGE`), global geglättet, damit die Grasfarbe ruhig bleibt.
- Vegetation: Baumvorlagen (`TEMPL`), Bodenbewuchs je Klasse, Bäume über deterministische Hash-Raster, Randbreite `MARG` 12 Blöcke wegen der Kronen.
- Leistung: etwa 7 bis 8 ms je Chunk auf einem Kern, 4,2 MB je Region.

## 6. Stand

Fertig: Festlegungen, Karte, Höhenmodell v5, Biomkarte, Regionsschreiber mit Gelände, Wasser, Schichten, Übergängen, Bäumen und Bodenbewuchs.

Testwelt: `ergebnisse/Mittelerde-Test2/` (4 Regionen, x 71 bis 72, z 42 bis 43, Welt-x 36.352 bis 38.400, Welt-z 21.504 bis 23.552, Gegend Mindolluin und Hang unter Minas Tirith). Spawn 37.000 / 168 / 22.200, Weltgrenze 3.000 Blöcke um 37.376 / 22.528. Zum Mindolluin: `/tp @s 36500 245 21800`. In den Server kopieren und `level-name=Mittelerde-Test2` setzen. Die Spielprüfung der letzten Version steht aus.

Bekannte Mängel:
- Wasser steht still. Es ist als Quellblöcke geschrieben und fließt nicht. Im Testfenster liegt der Fluss über die ganze Strecke auf Y 170.
- `level.dat` ist von Hand geschrieben, nicht in echtem Minecraft bestätigt. Fallback: `level.dat` löschen, den Server die Welt neu anlegen lassen und nur `region/` hineinkopieren.
- Im Testfenster stehen keine Mallorn-Bäume, die Mallorn-Vorlage ist ungetestet.
- Einzelne Geländesprünge bis 17 Blöcke an Graten.
- Nicht enthalten: Rhûn-Lager, Forlond und Harlond bei Mithlond, alles südlich von Harad. Der Spiegelsee wurde nicht visuell geprüft.
- Die Weltgrenze ist quadratisch, ein Quadrat von 50.000 Blöcken um 25.000 / 15.000 ginge über z 30.000 hinaus in die Leere.
- Licht: Beim ersten Laden berechnet der Server es, für die Vollwelt eventuell vorberechnen.

## 7. Nächste Schritte

1. Wasser: Flusspegel mit durchgehendem Gefälle (mindestens 1 Block je etwa 12 Blöcke), Wasserfälle an Steilstufen. Zu prüfen ist das Fabric-Mod Streams Reflowing: Es ist serverseitig und lässt Flüsse zum Meer fließen, es gibt aber nur Builds für 1.20.1, 1.21.11 und 26.x. Ein 1.21.1-Build ist nicht bestätigt, und seine Bachgenerierung läuft nicht auf bereits geschriebenen Chunks.
2. Elementbibliothek (eigene, nicht-Vanilla-Elemente, als Datenbank aus Rezepten und Voxelvorlagen mit Variationen): erst Format und Baumgenerator (etwa 10 Arten mit je 15 bis 20 Varianten, schiefe Stämme, 2×2-Stämme bei Uralten, asymmetrische Kronen, Wurzelanläufe, Totholz, Moos, Efeu, Baumpilze), dann Bodenelemente (umgestürzte Stämme, Stümpfe, Findlinge, Unterholz, Schilf), dann Wege, dann Siedlungen, Ruinen und Easter Eggs. Jeder Schritt wird in der Testregion vom Nutzer geprüft, bevor er in die Vollwelt geht.
3. Vollgenerierung auf dem PC des Nutzers: `erzeuge.py` über mehrere Kerne parallelisieren (etwa 1,5 Stunden auf 8 Kernen), fertigen Weltordner mit Spawn im Auenland (Endrahmen etwa x 18.700, z 11.300), Weltgrenze, Backups und Distant-Horizons-Einstellungen liefern.
4. Bauwerke in Paketen, danach Abnahme.

Ablauf der Phasen: 1 Festlegungen (fertig), 2 Kartenentwurf (fertig), 3 Höhenmodell (v5 freigegeben), 4 Biome und Oberfläche (freigegeben), 5 Testregion (gebaut, Prüfung läuft), 6 Vollgenerierung ohne Orte, 7 Server-Integration, 8 Bauwerke in Paketen, 9 Abnahme.

## 8. Veröffentlichte Entwürfe (nur für den Nutzer sichtbar)

- Höhenmodell-Viewer: https://claude.ai/artifact/WLqqjkTZSLA4fnBbZbfBqT
- Kartenentwurf: https://claude.ai/artifact/GDQYQDhK2BwC21auLvHir9
- Biome und Oberfläche: https://claude.ai/artifact/H7K1T4JGVN7TBsgdtdHkHH
- Plandokument "Mittelerde-Welt: Plan": https://claude.ai/artifact/RpFVwGQXFRjz2TVTfc4Auj

## 9. Hinweise zum Arbeiten

- Große Zwischenergebnisse (`out/`, `biom/*.npy`, `.mca`, `.npz`) gehören nicht ins Git-Repository, sie sind aus den Skripten reproduzierbar. Ins Repository gehören Skripte, `karte_daten.json`, Karten-HTML, `biom_klassen.json`, diese Datei und das README.
- Vor jeder Änderung an `erzeuge.py` eine Sicherungskopie anlegen, nach Änderungen die vier Testregionen neu erzeugen und in der Draufsicht prüfen (Gewässer durchgehend, keine senkrechten Wände, weiche Übergänge).
- Eine neue Welt erhält immer einen neuen Ordnernamen, damit der Server keine alten Chunks mischt.
