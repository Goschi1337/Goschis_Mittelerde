# Goschis Mittelerde: Projektanleitung für Claude

Stand: 16.12.2026. Vor einem neuen Bauwerk zuerst den letzten Abschnitt „Leitfaden für das nächste Bauwerk“ lesen. Dieses Dokument enthält alles, was eine neue Sitzung braucht, um ohne Rückfragen weiterzuarbeiten.

## 1. Ziel

Eine vollständige, möglichst realistische Mittelerde-Welt für Minecraft 1.21.1 (Fabric-Server auf PufferPanel in einem Proxmox-LXC). Es ist eine neue Vanilla-Welt ohne Verbindung zum 500-Mod-Modpack des Nutzers. Die Welt wird komplett per Computer erzeugt, als vorgeneriertes Regionsformat (.mca). Das Endergebnis ist ein fertiger Weltordner (`level.dat` und `region/`), den der Nutzer nur in den Server kopiert.

Der Anspruch geht über Tolkiens Text hinaus: ein extrem realistisches Mittelerde, das nicht nach Standard-Minecraft aussieht (eigene Bäume, umgestürzte Stämme, Wege, kleine Höfe und Dörfer, Easter Eggs).

## 2. Regeln für die Zusammenarbeit

- Sprache: Deutsch. Immer das metrische System. Dezimaltrennzeichen Komma, Tausendertrennzeichen Punkt, Datum als tt.mm.jjjj.
- Der Nutzer will bei Fragen genaue, ausführliche Erklärungen und sagt ehrlich, wenn etwas schlecht aussieht. Fehler offen als eigene Fehler benennen, nichts schönreden.
- Fehler, die beim Arbeiten auffallen, sofort selbst beheben und erst am Ende melden. Nicht erst als bekannte Lücke ausliefern.
- Maßgeblich ist Tolkien (Buch und Film), nicht die freigegebene Karte. Weicht die Karte vom Herrn der Ringe ab (Bach, Brücke, Furt, Wald statt Grasland), wird die Karte angepasst und im Spiel nach dem Herrn der Ringe umgesetzt. Vor dem Bauen eines Ortes kurz den Kanon prüfen.
- Es gibt einen Obsidian-Vault "Goschis AI Informationen". Wichtige, finale Ergebnisse gehören dort hinein, nicht jeder Arbeitsschritt. Mittelerde ist ein Hobbyprojekt, Schreiben im Vault ist erlaubt, sobald Ordnerzugriff darauf besteht. Bei Chats mit Arbeitskontext vorher fragen.
- Nichts als "im Spiel geprüft" melden, was nur im Rückleseprogramm oder in der Draufsicht geprüft wurde. In der Entwicklungsumgebung läuft kein Minecraft-Server.

## 3. Festlegungen

- Gebiet: ganz Mittelerde im Dritten Zeitalter, dazu Aman/Valinor als Insel und Númenor als intakte Insel. Kein Beleriand.
- Größe: 60.000 × 40.000 Blöcke (etwa 9,4 Mio. Chunks, etwa 9.300 Regionsdateien, etwa 38 GB ohne Gebäude, etwa 2,4 Stunden auf 8 Kernen). Im Westen wurden 5.000 Blöcke Ozean eingeschoben. Am 15.12.2026 wurde die Welt auf Wunsch des Nutzers um 10.000 Blöcke nach Osten (Rhûn mit Orocarni, Ostlinge-Steppe, Meer von Rhûn) und 10.000 Blöcke nach Süden (Harad: Wüste, Savanne, Dschungel, Küste) erweitert. Alle bisherigen Koordinaten bleiben gültig, die Erweiterung hängt nur an.
- Reihenfolge: erst Landschaft ohne Städte, danach Bauwerke in Paketen (1 Wahrzeichen, 2 mittlere Orte, 3 kleine Siedlungen und Landmarken, 4 Wege).
- Karte und Höhenmodell v5 sind freigegeben (14.12.2026) und gelten im alten Rahmen unverändert. v6 (15.12.2026) ist die Erweiterung um Rhûn und Süd-Harad und noch nicht vom Nutzer geprüft. Biomkarte: 36 Klassen (35 Klassen aus v5 plus Klasse 35 Harad, Dschungel).
- Mallorn: Variante B "Gold-Laub-Mix". Stamm aus Birkenstamm, Krone aus gelbem Betonpulver, Birkenlaub (dauerhaft) und Heuballen im Verhältnis 6:3:1. Betonpulver nur dort, wo darunter ein Block liegt, sonst fällt es.
- Rechner für die Vollgenerierung: Empfehlung ist der PC des Nutzers (Ryzen 7 5700X), formell noch offen.
- Ozean: sehr tief (Meeresboden bis Y −49, etwa 110 Blöcke tief in der Mitte des Westmeers).

## 4. Koordinaten und Höhen

- Karteneinheit 1.000 Blöcke. x nach Osten, z nach Süden, Ursprung oben links. Raster im Endrahmen 3600 × 2400 Pixel (v5: 3000 × 1800), 16,67 Blöcke je Pixel. Entwurfsrahmen jetzt 55 × 40, Endrahmen 60 × 40.
- Bauhöhe Y −64 bis 320, Meeresspiegel Y 63.
- Entwurfsrahmen (45 × 30) und Endrahmen (50 × 30): `karte_daten.json` und die Karten-HTML bleiben im Entwurfsrahmen. Ab x ≥ 8,55 ist im Endrahmen alles um +5,0 verschoben (Schlüssel `ozean` in der JSON).
- Höhenneuskalierung in `erzeuge.py` (Funktion `remap`): Das Höhenmodell war im Flachland zu hoch. Über dem Meeresspiegel wird stückweise linear gestaucht (`RM_D` nach `RM_V`), Obergrenze etwa Y 298. Die Wolken liegen client-seitig bei etwa Y 192, der Großteil des Landes soll darunter liegen, nur große Gipfel darüber.

## 5. Pipeline und Dateien

Alle Skripte liegen in `skripte/`. Sie lesen und schreiben neben sich: Zwischenergebnisse in `skripte/out/`, Biomdaten in `skripte/biom/` (beides nicht im Repository, nur `skripte/biom/biom_klassen.json` ist versioniert). Ein Aufrufer für alle Schritte ist `skripte/bauen.py` (`hoehe`, `biome`, `region`, `welt`, `test`). Ausgegebene Welten liegen außerhalb des Repositories.

1. `hoehenmodell.py` (v6; die freigegebene v5-Fassung liegt als `hoehenmodell_v5.py` und liest `karte_daten_v5.json`, ihre Ausgaben `*_v5` werden von v6 gebraucht): Masken, Gebirgsketten, Mordor-Wall, Vulkan, Flüsse, Seen und Sümpfe (Hydrologie über `hydro.c`, vorher mit `gcc -O3 -o hydro hydro.c` bauen), westliches Meer. Schreibt `out/hoehe_v6.npy`, `masken_v6.npz`, `wasser_v6.npz`, `regionen_v6.npz`, `abfluss_v6.npz`, Reliefbilder. Reihenfolge für eine frische Umgebung: `erweitere_karte.py` (erzeugt `karte_daten.json` aus `karte_daten_v5.json`), `hoehenmodell_v5.py`, dann `hoehenmodell.py`. v6 erzeugt den erweiterten Rahmen mit demselben Algorithmus und demselben weißen Rauschen im alten Rahmen und verbindet ihn dann mit v5: Im Vertrauensbereich (Zeilen < 1700, Spalten < 2930) gilt v5 unverändert, außerhalb gilt v6, die Höhendifferenz klingt über 60 Pixel aus. Dadurch sind die Khand-Ostränder und die Wüste Harads neu (die v5-Teiche am Kartenrand und abgeschnittene Flüsse sind weg). Bekannt: v5 hat im letzten Pixel jeder Zeile und Spalte einen Randartefakt (Sprung von 10 bis 20 Blöcken).
2. `biome.py` (v6; v5 als `biome_v5.py`): 36 Klassen (Klasse, Vanilla-Biom, Deckblock, Füllblock, Bewuchs) nach `biom/biom_v6.npy`, im Vertrauensbereich identisch mit v5 und `biom_klassen.json`. `mallorn.py` rendert die Mallorn-Varianten.
3. `erzeuge.py`: Regionsschreiber (Anvil, DataVersion 3955). Aufruf: `python erzeuge.py RX0 RZ0 RX1 RZ1 [Ausgabeordner]`. Die Datenversion steuert die Umgebungsvariable `MITTELERDE_VER` (Standard `v6`, `v5` für die alte Fassung). Der Cache der geglätteten Biome heißt `biom/bio_glatt_<Version>_<Anzahl Biome>.npy`. Eine Region sind 512 × 512 Blöcke. Erwartet die Ordner `out/` und `biom/` neben dem Skript.
4. `welt_anlegen.py`: schreibt die `level.dat`. Aufruf: `python welt_anlegen.py Weltordner SpawnX SpawnY SpawnZ Grenzmitte_X Grenzmitte_Z Grenzgroesse [Name]`. Der Overworld-Generator ist `minecraft:flat` mit Biom `the_void`, außerhalb geschriebener Chunks entsteht also nichts.
5. `karte/mittelerde-karte.html`: SVG-Kartenentwurf mit 96 Orten.

Abhängigkeiten: Python 3 mit numpy, scipy, Pillow; optional nbtlib zum unabhängigen Rücklesen; gcc für `hydro`.

Wichtige Technik in `erzeuge.py`:
- Blockentities: Truhen, Fässer, Öfen, Betten, Banner, Glocken, Lektoren, Bienenstöcke, Lagerfeuer und Schilder brauchen einen Blockentity-Eintrag im Chunk (`_be_typ`, `_block_entities` in `erzeuge.py`), sonst sind sie unsichtbar oder inaktiv, bis man sie anschaut. Jeder neue Blocktyp mit Blockentity gehört dort hinein. Alte Testwelten (Elementgarten, Baumgarten) vor dem 15.12.2026 haben diese Einträge nicht und müssen neu erzeugt werden.
- Chunks im Status `minecraft:full`, 24 Sektionen (Y −4 bis 19), `isLightOn` 0, das Licht berechnet der Server beim ersten Laden.
- Gelände: kubische Spline-Interpolation des Höhenrasters, Wertrauschen (stetig über Regionsgrenzen), Flussrinnen über geglättete Masken `FR`/`FB`, Seen mit bis zu 7 Blöcken Tiefe, Gewässer nur dort, wo das Gelände unter dem Pegel liegt.
- Ufer: Trockene Uferzellen knapp unter dem Pegel werden auf Pegelhöhe gehoben (Damm, höchstens 6 Blöcke). Liegt das Ufergelände mehr als 6 Blöcke unter dem Pegel (Klippe), fällt das Wasser dort als Wasserfall. Seen haben höchstens die Überlaufhöhe ihres Ufers als Pegel.
- Täler: Gelände steigt vom Ufer (nicht von der Flussmitte) aus höchstens mit 0,5 Blöcken je Block an. Gemessen wird der Abstand zum Ufer: Flussbreite etwa 21 Blöcke Halbbreite.
- Schichten: Gras, 3 bis 4 Blöcke Erde, Stein, ab etwa Y 0 Tiefenschiefer, Grundgestein Y −64 bis −60.
- Weiche Übergänge Gras, Fels, Schnee über Nähefelder `ROCKF`/`SNOWF`.
- Biome: wenige Vanilla-Biome (zusammengefasst über `MERGE`), global geglättet, damit die Grasfarbe ruhig bleibt.
- Vegetation: Baumvorlagen (`TEMPL`), Bodenbewuchs je Klasse, Bäume über deterministische Hash-Raster, Randbreite `MARG` 12 Blöcke wegen der Kronen.
- Flussbreite: `hoehenmodell.py` schreibt zusätzlich `out/abfluss_v5.npz` (Einzugsgebiet je Pixel). `erzeuge.py` leitet daraus `SWR` ab und verengt den Fluss am Quellkopf (Schwellen `tb`/`tc` auf der geglätteten Maske), flussabwärts ist er voll breit. Die Quelle des Hydrologienetzes liegt dort, wo das Einzugsgebiet 30.000 Pixel erreicht, deshalb beginnt ein Fluss nie mitten im Nichts, sondern an einem schmalen Kopf.
- Leistung: etwa 7 bis 8 ms je Chunk auf einem Kern, 4,2 MB je Region.

## 6. Stand

Fertig: Festlegungen, Karte, Höhenmodell v5 und v6 (Erweiterung), Biomkarte v6, Regionsschreiber mit Gelände, Wasser, Schichten, Übergängen, Bäumen und Bodenbewuchs.

Testwelt: `ergebnisse/Mittelerde-Test5/` (4 Regionen, x 71 bis 72, z 42 bis 43, Welt-x 36.352 bis 38.400, Welt-z 21.504 bis 23.552, Gegend Mindolluin und Hang unter Minas Tirith). Spawn 37.000 / 168 / 22.200, Weltgrenze 3.000 Blöcke um 37.376 / 22.528. Zum Mindolluin: `/tp @s 36500 245 21800`. In den Server kopieren und `level-name=Mittelerde-Test5` setzen. Die Spielprüfung der letzten Version steht aus.

Bekannte Mängel:
- Fließendes Wasser ist vom Nutzer im Spiel abgenommen (15.12.2026, "sieht gut aus"). Technik: Flüsse haben einen entlang des Laufs geglätteten Pegel. Wo das Gefälle größer als 0,02 ist (1 Block je 50 Blöcke), wird der oberste Wasserblock als `water[level=1..7]` geschrieben, sodass die Oberfläche abfällt und animiert fließt. Flache Strecken, Seen und Meer bleiben Quellblöcke. Fällt der Pegel zum Nachbarn um 2 oder mehr, entsteht eine fallende Säule (`level=8`), ein Wasserfall. Der Wasserfall-Code lief nur an einem künstlichen Test, im Testfenster gibt es keinen. Fließende Blöcke ohne Quelle können verschwinden, wenn der Server sie später aktualisiert (zum Beispiel durch Bauen daneben).
- `level.dat` ist von Hand geschrieben, nicht in echtem Minecraft bestätigt. Fallback: `level.dat` löschen, den Server die Welt neu anlegen lassen und nur `region/` hineinkopieren.
- Im Testfenster stehen keine Mallorn-Bäume, die Mallorn-Vorlage ist ungetestet.
- Einzelne Geländesprünge bis 17 Blöcke an Graten.
- Nicht enthalten: Forlond und Harlond bei Mithlond. Rhûn-Lager und Süd-Harad sind seit v6 enthalten (Gelände, Biome, Orte in `karte_daten.json`). Die Kartenvorlage `karte/mittelerde-karte.html` ist auf v6 (60 × 40) aktualisiert, Höhenmodell-Viewer, Kartenentwurf und Biomen-Viewer (Abschnitt 8) sind seit dem 15.12.2026 auf v6 veröffentlicht, nur das Plandokument zeigt noch 50 × 30. Die Erweiterung (Rhûn, Süd-Harad) ist noch nicht vom Nutzer freigegeben. Der Spiegelsee wurde nicht visuell geprüft.
- Die Weltgrenze ist quadratisch. Die Welt ist jetzt 60.000 × 40.000 groß, ein Quadrat von 60.000 Blöcken geht in z über die Welt hinaus. Die Grenze muss beim Endausbau gewählt werden (Mitte 30.000 / 20.000, Größe 60.000 deckt alles ab, der Überstand in z ist leer).
- Licht: Beim ersten Laden berechnet der Server es, für die Vollwelt eventuell vorberechnen.

## 7. Nächste Schritte

1. Wasser: abgenommen am 15.12.2026, kein Pflichtschritt mehr. Optional, nur falls später gewünscht: das Fabric-Mod Streams Reflowing: Es ist serverseitig und lässt Flüsse zum Meer fließen, es gibt aber nur Builds für 1.20.1, 1.21.11 und 26.x. Ein 1.21.1-Build ist nicht bestätigt, und seine Bachgenerierung läuft nicht auf bereits geschriebenen Chunks.
2. Elementbibliothek (eigene, nicht-Vanilla-Elemente, als Datenbank aus Rezepten und Voxelvorlagen mit Variationen): erst Format und Baumgenerator (etwa 10 Arten mit je 15 bis 20 Varianten, schiefe Stämme, 2×2-Stämme bei Uralten, asymmetrische Kronen, Wurzelanläufe, Totholz, Moos, Efeu, Baumpilze), dann Bodenelemente (umgestürzte Stämme, Stümpfe, Findlinge, Unterholz, Schilf), dann Wege, dann Siedlungen, Ruinen und Easter Eggs. Jeder Schritt wird in der Testregion vom Nutzer geprüft, bevor er in die Vollwelt geht.
3. Vollgenerierung auf dem PC des Nutzers: `erzeuge.py` über mehrere Kerne parallelisieren (etwa 2,4 Stunden auf 8 Kernen), fertigen Weltordner mit Spawn im Auenland (Endrahmen etwa x 18.700, z 11.300, bleibt gültig), Weltgrenze, Backups und Distant-Horizons-Einstellungen liefern.
4. Bauwerke in Paketen, danach Abnahme.

Ablauf der Phasen: 1 Festlegungen (fertig), 2 Kartenentwurf (fertig), 3 Höhenmodell (v5 freigegeben), 4 Biome und Oberfläche (freigegeben), 5 Testregion (gebaut, Prüfung läuft), 6 Vollgenerierung ohne Orte, 7 Server-Integration, 8 Bauwerke in Paketen, 9 Abnahme.

Die Bauliste aller Wahrzeichen und Orte (Stufe 1 bis 3, Stand 15.12.2026) steht in `WAHRZEICHEN.md`. Sie wird in eigenen Testwelten abgearbeitet, damit die Orte später nur noch ins Gelände eingefügt werden müssen.

## 8. Veröffentlichte Entwürfe (nur für den Nutzer sichtbar)

- Höhenmodell-Viewer: https://claude.ai/artifact/WLqqjkTZSLA4fnBbZbfBqT
- Kartenentwurf: https://claude.ai/artifact/GDQYQDhK2BwC21auLvHir9
- Biome und Oberfläche: https://claude.ai/artifact/H7K1T4JGVN7TBsgdtdHkHH
- Plandokument "Mittelerde-Welt: Plan": https://claude.ai/artifact/RpFVwGQXFRjz2TVTfc4Auj

## 9. Hinweise zum Arbeiten

- Große Zwischenergebnisse (`out/`, `biom/*.npy`, `.mca`, `.npz`) gehören nicht ins Git-Repository, sie sind aus den Skripten reproduzierbar. Ins Repository gehören Skripte, `karte_daten.json`, Karten-HTML, `biom_klassen.json`, diese Datei und das README.
- Vor jeder Änderung an `erzeuge.py` eine Sicherungskopie anlegen, nach Änderungen die vier Testregionen neu erzeugen und in der Draufsicht prüfen (Gewässer durchgehend, keine senkrechten Wände, weiche Übergänge).
- Eine neue Welt erhält immer einen neuen Ordnernamen, damit der Server keine alten Chunks mischt.

## 10. Merkliste für die Vollgenerierung (Stand 14.12.2026, Test7)

Diese Punkte stammen aus den Prüfungen der Testregion und müssen in der großen Weltgeneration erhalten bleiben. Alle stehen bereits in `erzeuge.py`.

- Flussbreite: `abfluss_v5.npz` (von `hoehenmodell.py`) liefert das Einzugsgebiet. Der Fluss beginnt am Quellkopf schmal und ist flussabwärts voll breit. Die Schwellen `tb` und `tc` liegen auf der geglätteten Maske. Eine Halbbreite aus der Distanz zur Pixelmitte funktioniert nicht, weil die Pixel 16,67 Blöcke auseinanderliegen und der Fluss in Tümpel zerfällt.
- Talform: Nach der Flussrinne steigt das Land vom tatsächlichen Wasserrand aus höchstens um 0,6 Blöcke je Block an (`cap2`, Auslauf nach 90 bis 200 Blöcken). Ohne diesen Schritt bleiben 6 bis 10 Blöcke hohe Steilufer.
- Uferböschung statt Mauer: Liegt Land neben dem Wasser tiefer als der Pegel, wird es als sanfter Hang (Neigung 0,6, höchstens 18 Blöcke breit) bis zur Wasserkante angehoben. Ab 10 Blöcken Unterschied entsteht ein Wasserfall. Senkrechte Mauern dürfen nie wieder entstehen.
- Sand nur am Wasser: Sandstrand nur dort, wo das Land höchstens 2 Blöcke vom Wasserspiegel entfernt ist (`wnear`).
- Bäume und Mallorn nur auf Boden: Die Funktion `surface()` liefert den Deckblock für Chunks und Baumplatzierung. Bäume stehen nur auf Gras, Podsol oder Erde (`A['soil']`), nie auf Fels, Sand oder Kies.
- Felsmischung: Fels ist überwiegend Stein mit großen zusammenhängenden Andesit-Flächen. Tuff und Kies als Flecken sind entfernt. Falls das nicht gefällt: waagerechte Gesteinsbänder je Höhe als Alternative.
- Endrahmen: Ab x ≥ 8,55 ist im Endrahmen alles um +5,0 verschoben. Die Vollgenerierung muss denselben Versatz verwenden wie die Karte.
- Ungeprüft im Spiel: Wasserfälle, Fluidticks (fließende Blöcke ohne Quelle können verschwinden, falls der Server sie neu berechnet), `level.dat`, Mallorn.
- Neue Testwelt erhält immer einen neuen Ordnernamen.

## 11. Elementbibliothek: Stand (14.12.2026)

- Ideensammlung: `docs/elementbibliothek.md`.
- Baumgenerator: `skripte/elemente.py`. Ein Baum ist ein Rezept (Art, Seed, Parameterbereiche) und ergibt eine Voxelvorlage `{(x, y, z): Blockname}` mit z nach oben. Zwölf Arten mit je 16 Varianten: Eiche, Buche, Birke, Trauerweide, Fichte, Waldkiefer, Uralter Baum, Zypresse, Olive, Pinie, Dattelpalme, Totholzbaum. Die Erzeugung ist deterministisch. Vorlagen reichen waagerecht höchstens 10 Blöcke vom Stamm (`MAXR`), damit sie in den Rand (`MARG`) des Regionsschreibers passen.
- Details je Baum: schiefe und geschwungene Stämme, Zwillingsstämme, Stämme mit 2×2 oder 5 Blöcken Querschnitt, waagerechte Äste mit Achsenausrichtung, asymmetrische Kronen, Wurzelanläufe, Efeu (Vine mit Fläche zum Stamm), Baumpilze, Moos auf waagerechten Ästen, Stammhöhlen, hängende Blattsträhnen.
- Einbindung: `erzeuge.py` baut `TEMPL` aus `elemente.baum_varianten`. Die Gewichte je Biomklasse stehen in `TREES` (Reihenfolge wie `SPECIES`). Weiden entstehen nur nahe Wasser, Totholzbäume mit 2,5 % (6 % in Klasse 18).
- Prüfung: `python elemente.py ORDNER` schreibt Kontaktbögen als PNG. `python bauen.py baumgarten ORDNER` erzeugt eine flache Testwelt: Reihe = Art, Spalte = Variante, Abstand 22 Blöcke, Boden Y 70, erster Baum bei x 40 / z 40. Spawn 30 / 72 / 30.
- Nicht im Spiel geprüft: Aussehen der Bäume, `vine`-Flächen, `moss_carpet`, Pilzblöcke. Die Blattfarben von Eiche, Buche und Olive folgen dem Biom, Birke und Fichte sind fest.
- Nächste Schritte: Bodenelemente (umgestürzte Stämme, Stümpfe, Findlinge, Unterholz, Schilf), dann Wege.

### Elementkatalog und Elementgarten (Stand 14.12.2026)

- Werkzeug: `skripte/voxel.py` (Klasse `Vox`, Voxelwerkzeuge, Drehung, Schilder), `skripte/katalog.py` (Register, Dekorator `elem(kategorie, name, anzahl)`), Kategoriedateien `kat_boden.py`, `kat_wasser.py`, `kat_wege.py`, `kat_bauten.py`, `kat_siedlung.py`, `kat_ruinen.py`. Konvention: z = 0 ist der erste Block über dem Boden, z < 0 reicht in den Boden, `air` löscht.
- Umfang: 140 Elemente mit zusammen 568 Varianten (Waldboden, Gestein, Gewässer, Brücken, Landwirtschaft, Wege, Einzelbauten, Siedlungen, Ruinen, Gedenkorte, Atmosphäre, Easter Eggs). `python testkat.py` baut alle Varianten und meldet Fehler (zuletzt 0). `python vorschau_kat.py ORDNER [Kategorie]` schreibt Kontaktbögen.
- Engine: `erzeuge.py` stempelt Elemente über `A['elem_chunks']` (Chunk-Buckets, überschreiben auch mit Luft) und schreibt Schilder als Blockentities (`minecraft:sign`). Die Block-Masken werden mit `_masks()` neu berechnet, weil Elemente neue Blöcke einführen.
- Testwelt: `python elementgarten.py ORDNER` baut eine flache Welt (Oberfläche Y 70, Elemente auf Y 71), Reihe = Element, Spalte = Variante, Schild vor jeder Reihe, `INDEX.md` mit Koordinaten und Teleportbefehlen. Danach `python welt_anlegen.py ORDNER 60 72 60 256 1920 4200 Elementgarten`. Ausgegebene Welt: `ergebnisse/Mittelerde-Elementgarten/`, nach der Überarbeitung vom 15.12.2026 `ergebnisse/Mittelerde-Elementgarten2/` (154 Elemente, 792 Varianten, Weltgrenze Mitte 256 / 2150, Größe 4600, Spawn 60 / 72 / 60; in den Server kopieren und `level-name=Mittelerde-Elementgarten2` setzen).
- Nicht im Spiel geprüft: Ausrichtung von Türen und Treppen, Schilder, Wasser und Lava in Elementen, Aussehen aller Bauten. Es gibt einige bekannte Schwächen: Hobbitbau-Fenster und Windmühlenflügel sind grob, Kapelle und Gondor-Haus wirken im Kontaktbogen schmucklos.
- Nächster Schritt: Rückmeldung des Nutzers zum Elementgarten, dann Elemente überarbeiten und in die Vollgenerierung einbinden (Platzierungsregeln je Biomklasse).
- Überarbeitung 15.12.2026: neues Modul `skripte/bauteile.py` (detaillierter Hausbau: Sockel, Fachwerk, Fenster mit Blumenkästen, Vordach mit Laterne, gemauerter Kamin, Dachgiebelfenster, Regentonne, Holzstapel, Einrichtung). `Vox.zerfall` neu: Mauerwerk bricht von oben unregelmäßig ab, schwebende Blöcke werden entfernt, Schutt am Fuß. Neu gebaut: Hobbitbau, Wachturm, Windmühle, Zwergentor (mit Halle, Statuen, Esse), Elbenpavillon, Kapelle mit Glockenturm und Farbfenstern, Zelt, Orkhütte, Osgiliath-Bogengang, Drachenskelett, Baumstumpf, Findling, Steinmann, Menhir. `vorschau_kat.py` zeigt jetzt die Südseite und kennt `--S=` und `--e=`.
- Abnahme nach der Spielprüfung vom 15.12.2026 (Rückmeldung des Nutzers: schwebende Teile, nicht betretbare Häuser, leere Mühlen): `katalog.erzeuge` ruft jetzt `bereinige(v)` auf. Es setzt Lagerfeuer, Laternen, Zäune, Kerzen, Teppiche und Pflanzen buendig (untere Halbplatte darunter wird zur oberen, sonst Absenken oder Entfernen), entfernt alles, was nicht über 18er-Nachbarschaft mit dem Boden zusammenhängt, lässt Ranken nur an Wänden stehen und räumt vor und hinter jeder Tür zwei Blöcke tief den Durchgang frei (Ursache für nicht betretbare Häuser war eine Stufe auf Türhöhe direkt vor der Tür).
- `skripte/begehbar.py` und `skripte/pruefe_kat.py`: Abnahmetest für alle Varianten (Spieler 1 x 2 Blöcke, Stufen bis 1 Block, Leitern zählen, jede Tür muss von beiden Seiten erreichbar sein, nichts darf schweben). Stand 15.12.2026: 792 Varianten, 1 Befund (Ruinierter Wachturm Variante 1, Tür von Schutt zugeschüttet, bei einer Ruine zulässig). Der Test ist ein Skript, kein Spieltest.
- Neu gebaut am 15.12.2026: Hobbitbau komplett (senkrechte Fassade, Rundtür mit echter Tür, zwei Rundfenster mit Halle dahinter, Schlafkammer, Vorratsnische, Kamin durch den Hügel, Garten mit Zaun, Beeten, Weg), Windmühle (zylindrischer Turm, drei Geschosse mit Leiter durch Bodenlöcher, achsparallele Flügel mit Segeln am Holm), Wassermühle (innen eingerichtet, Rad durchgehend mit der Achse verbunden), Kapelle (Kreuz auf der tatsächlichen Dachspitze), Talan (3x3-Stamm, Haus um den Stamm, Plattform, Leiter, Seilbrücke zum Nachbarbaum), Fischerhütte und Pfahldorf (Stege und Böden auf Türhöhe, Wasser eine Stufe tiefer), `kat_baeume.py` (14 Baumarten je 16 Varianten im Elementgarten). `baeume()` in `kat_siedlung.py` überschreibt keine bestehenden Blöcke mehr.
- Bäume (15.12.2026): `elemente.verbinde_baum` macht jeden Baum flächenverbunden (6er-Nachbarschaft). Lose Kronenteile oder Stammstücke werden über eine kurze Brücke aus Holz oder Laub angebunden, bei Lücken über 7 Blöcke entfernt. Wirkt in `baum_varianten`, also überall, wo Bäume entstehen (Baumgarten, Elementgarten, später die Vollwelt). Neue Testwelten: `ergebnisse/Mittelerde-Baumgarten2/` und `ergebnisse/Mittelerde-Elementgarten3/` (Weltgrenze 4600 um 256 / 2150, Spawn 60 / 72 / 60); aktuelle Fassung nach Runde zwei: `ergebnisse/Mittelerde-Elementgarten4/` (Grenze 4800 um 256 / 2250).
- Rückmeldung vom 15.12.2026, zweite Runde: (1) Lagerfeuer auf Schornsteinen schwebte, weil eine untere Halbplatte darunter lag und die Umstellung auf obere Platte unten eine halbe Lücke ließ. Regel jetzt: unter Feuer, Laterne, Kerze, Zaun, Pflanzen usw. wird jede Halbplatte durch den Vollblock ersetzt (`katalog._unten_ok`), `bauteile.kamin` setzt das Feuer direkt auf den Schornstein. Zäune, Möbel und Mauern dürfen seitlich hängen (Flügel, Stege), nur Feuer, Kerzen, Laternen, Teppiche und Pflanzen brauchen Boden (`_STRIKT`). (2) Windmühle: Flügel standen vor der Tür im Weg, sahen wie Säulen aus. Jetzt Flügel auf der Nordseite als Gitter (Zaunsprossen, Wollstreifen), einheitlicher Putz. (3) Talan: der „Strich" war der Leiterpfosten neben dem Baum. Leiter jetzt direkt am Stamm durch ein Bodenloch ins Haus. (4) Doline: Wasserspiegel jetzt auf der Höhe, in der die Mulde 55 % des Radius breit ist, nur Zellen mit tieferem Boden werden gefüllt. (5) Siedlungen komplett organisch neu: `Dorf`-Klasse in `kat_siedlung.py` (geschwungene Hauptstraße mit Abzweigen, unregelmäßiger Platz, Häuser entlang der Wege mit der Tür zum nächsten Weg gedreht, runde Gärten und Äcker, verwinkelte Grenze aus Hecke, Palisade oder Mauer mit Toren, Teich- und Küstenlinien mit Rauschen). Nicht im Spiel geprüft.
- Bodenbewuchs in Siedlungen: `Dorf.bewuchs` streut nach dem Bau auf alle freien Bodenzellen im Dorf und knapp außerhalb Gras, hohes Gras, Farne und Blumen (Paletten `wiese`, `wald`, `karg`, `oase`; Oase nur auf Grasblöcken). Zellen mit Wasser, Sand, Wegen, Äckern und Gebäuden bleiben frei. Wird am Dateiende von `kat_siedlung.py` automatisch an alle Siedlungen gehängt (Tabelle `_BEW`). Testwelt: `ergebnisse/Mittelerde-Elementgarten5/` (Grenze 4800 um 256 / 2250, Spawn 60 / 72 / 60). Nicht im Spiel geprüft.
- Merkpunkt für die Vollwelt (vom Nutzer als wesentlich genannt): Elemente und Siedlungen müssen organisch in das Gelände eingepasst werden (unregelmäßige Grundrisse, Geländeanpassung, biomgerechte Regeln, keine rechteckigen Blöcke), Dörfer weniger eckig, die Haradrim-Oase unregelmäßig.


## 12. Erweiterung v6 (15.12.2026)

- Neu in `karte_daten.json` (Skript `erweitere_karte.py`): Küste um Harad und Rhûn, Flüsse Ostzufluss (Cuiviénen), Harnen, Großer Strom des Südens, See Cuiviénen, Ketten Orocarni, Ered Harmal, Berge des Südens, Gebiete Rhûn-Hügelland, Ostlinge-Steppe, Savannenhügel, Tönungen Savanne und Dschungel, 17 neue Orte, 8 neue Straßen.
- Neue Orte: Rhûn-Lager, Ostlinge-Zeltstadt, Wagenfahrer-Lager, Fischerlager am Meer von Rhûn, Cuiviénen, Orocarni, Khand-Festung, Ered Harmal, Cobas, Haradrim-Basar, Oasenstadt am Harnen, Karawanenrast, Mûmakil-Weidegründe, Pfahlstadt am Großen Strom, Dschungeldorf, Dschungeltempel, Südhafen.
- Geprüft per Skript: Die vier Regionen der Testwelt (x 71 bis 72, z 42 bis 43) sind mit v6 bis auf die Zeitstempel im Kopf byteidentisch zu v5. Zusätzlich je eine Region im Dschungel (92 / 71) und in Rhûn (107 / 26) fehlerfrei erzeugt. Im Spiel wurde nichts geprüft.
- Offen: Sichtprüfung des Nutzers für Rhûn, Harad und die neue Küste, Wasserpegel im Osten und Süden (Flüsse haben dort noch kein durchgehendes Gefälle, wie überall).

## 13. Elemente für Rhûn und Süd-Harad (15.12.2026)

Die Bibliothek hat jetzt 188 Elemente mit 994 Varianten (vorher 154 und 792). Neue Dateien: `skripte/kat_tropen_steppe.py` (Einzelelemente) und `skripte/kat_tropen_siedlung.py` (Siedlungen). Sie werden wie alle `kat_*.py` automatisch geladen, die Reihenfolge ist wichtig (Siedlungen brauchen die Einzelbauten).

- Neue Baumarten in `elemente.py` (je 16 Varianten): `jungle` (Urwaldriese mit Brettwurzeln und Lianen), `baobab` (Affenbrotbaum), `acacia` (Schirmakazie), `bamboo` (Bambushain), `banyan` (Würgefeige mit Luftwurzeln). In `erzeuge.py` sind sie in `SPECIES` angehängt. Klasse 35 (Dschungel) bekommt Urwaldriese, Banyan, Bambus, Palme, Weide, Totholz und Uralte; Klasse 30 (Savanne und Nord-Harad) bekommt jetzt vor allem Schirmakazien (vorher Oliven, Palmen, Pinien). Das ändert die Bäume in der v5-Region der Klasse 30 (Nord-Harad) leicht, die Testregion Mindolluin bleibt byteidentisch (geprüft).
- Gelände: Termitenhügel, Inselberg (Kopje), Pilzfels, Wadi (trockenes Flussbett), Salzpfanne, Steppenkurgan mit Steinfigur. Waldboden: Umgestürzter Urwaldriese, Dschungel-Unterholz, Federgrasflur, Dornenhecke. Gewässer: Wasserloch der Savanne, Dschungelteich mit Seerosen. Wege: Ziehbrunnen mit Schwengel, Karawanenrast.
- Bauten: Ostlinge-Jurte, Ostlinge-Planwagen, Savannen-Rundhütte, Haradrim-Turmhaus (Lehmziegel), Basarstand, Dschungel-Stelzenhaus. Ruinen und Gedenkorte: Dschungeltempel (Stufenpyramide), Haradrim-Grabmal, Mûmak-Skelett. Landwirtschaft und Atmosphäre: Pferdekoppel (Rundpferch), Standarte der Ostlinge.
- Siedlungen (mit `Dorf`): Ostlinge-Lager (Jurten und Wagenburg), Savannenkraal (Rundhütten mit Dornenhecke), Dschungeldorf auf Stelzen (Bohlenstege zwischen Stelzenhäusern), Haradrim-Wüstenstadt (Lehmmauer, Turmhäuser, Basarplatz). Neu in `Dorf.grenze`: `dorn` und `lehmmauer` (mit Toren an den Wegen), neue Bewuchspaletten `steppe`, `savanne`, `dschungel`.
- Geprüft per Skript: `testkat.py` 994 Varianten ohne Fehler, `pruefe_kat.py` 994 Varianten ohne Befund (Türen von beiden Seiten erreichbar, nichts schwebt), Region-Rücklesen mit nbtlib. Sichtprüfung in der Voxel-Vorschau. Nicht im Spiel geprüft. Testwelt: `ergebnisse/Mittelerde-Elementgarten6/` (Grenze 5800 um 256 / 2800, Spawn 60 / 72 / 60, `level-name=Mittelerde-Elementgarten6`).
- Offen: Prüfung im Spiel (besonders Dschungeltempel, Stelzendorf mit Stegen, Wüstenstadt, Wagen mit Rädern aus Falltüren, Mûmak-Skelett).
- Kartenvorlage `karte/mittelerde-karte.html` ist auf 60 × 40 gebracht (Küste, Tönungen, Flüsse, Ketten, 17 neue Orte); Viewer für Höhenmodell, Karte und Biome sind auf v6 veröffentlicht (15.12.2026).
- Biomkarte, Naht zum alten Bereich (15.12.2026): In `biome.py` war das Rauschen für die Kaltgrenze (Nordland) und die Gebietsverwacklung von der Rahmengröße abhängig, dadurch stand bei x ≈ 48.900 eine gerade Kante zwischen Grasland und Nordland. `_noise` nutzt jetzt im v5-Rahmen genau das Rauschen von v5 und schließt außerhalb stetig an. Eine kleine Stufe von etwa 25 Pixeln bleibt an der Kante des v5-Bereichs.
- Harad ohne gerade Bänder (15.12.2026): In `biome.py` laufen die Grenzen Savanne, Wüste, Savanne und Dschungel (nur außerhalb des v5-Bereichs) über eine verwackelte Breitenkoordinate `_t`, dazu Wüstenflecken in der Savanne, Savannenflecken in der Wüste und Lichtungen am Dschungelrand. Das Verwackeln klingt zum v5-Bereich hin aus (150 Pixel). Die Tönungen für Savanne, Wüste und Dschungel in `karte/mittelerde-karte.html` sind aus der Biomkarte abgeleitete Umrisse. Das Gelände (Höhenmodell) ist davon nicht betroffen. Die Testwelt `Mittelerde-Ost-Sued-Test` liegt im Dschungel und ist unverändert gültig.
- Korrekturen nach der Sichtprüfung von Elementgarten 6 (15.12.2026): Im `Meeresboden mit Wrack` stand ein Wasserblock im Mastloch einen Block über der Wasseroberfläche (z = 0 statt höchstens z = -1), behoben. Bei der `Duene mit Treibholz` lagen die Stämme auf fester Höhe z = 3 und schwebten über niedrigen Dünenstellen, jetzt liegen sie auf dem höchsten Punkt unter ihnen auf und haben Sand darunter, auch das Totholz (tote Büsche) sitzt auf der Düne. Beim `Umgestuerzten Urwaldriesen` hängen Wurzeln und Tellerstücke jetzt zusammen. Abgeprüft wurde per Skript: kein Wasser über z = -1 außer beim Wasserfall (gewollt), keine losen waagerechten Stämme in diesen Elementen. Testwelt: `ergebnisse/Mittelerde-Elementgarten7/` (gleiche Grenze und Spawn wie Elementgarten 6, `level-name=Mittelerde-Elementgarten7`).

## 10. Bauregeln aus den Spieltests (verbindlich, bei jedem Bauwerk beachten)

Diese Fehler sind in Edoras 1 bis 8 wiederholt aufgetreten. Der Nutzer hat sie im Spiel gefunden, obwohl sie vorher hätten auffallen müssen. Vor jeder Lieferung prüfen und die Prüfungen in `ort_edoras.py` (`validiere`, `schwebend`) bei neuen Orten mitbenutzen.

Treppen und Dächer:
- Bei Treppen ist `facing` die Richtung, in die die Treppe ansteigt (die hohe Rückseite liegt dort). Eine Dachtreppe an der Nordtraufe, die zum First ansteigt, hat `facing=south`. Eine Straßenstufe, die nach Westen ansteigt, hat `facing=west`. Diese Regel war mehrfach vertauscht. Nach dem Bau mit einem Querschnitt prüfen (Reihe aus Treppen und Füllblöcken muss ohne Lücke ansteigen).
- Dächer sind massiv: Der Füllblock neben jeder Treppe liegt auf gleicher Höhe wie die Treppe (`dach` in `bauten_rohan.py`), sonst entstehen L-förmige Lücken.
- Dächer haben an Traufe und Giebel einen Überstand (Traufe 1 bis 2, Giebel 1, Meduseld 2). Glatte Giebelwände ohne Überstand sehen schlecht aus. Der Überstand ist keine Ursache für Schweben.
- Kegeldächer der Türme brauchen Eck- und Innenecken-Formen (`stair_formen`).
- Giebel-Y (`giebelzier`, Pferdekopf-Zeichen der Rohirrim): Das Y bleibt ein Y (Stamm auf dem First, zwei Arme schräg nach außen und oben). Jede Stufe besteht aus zwei übereinander liegenden Planken, damit sie Flächenkontakt zur nächsten hat, reine Diagonalen schweben. Der Pfosten mit Seitentreppen war ein Fehler (siehe Änderungsprotokoll). Nur am Haupthaus (Meduseld, goldene Spitzen), nicht an den übrigen Häusern.

Halt und Verbindung:
- Jeder Block braucht Flächenkontakt zum Boden oder zu einem Bauteil. Ketten brauchen oben einen festen Block (Querbalken). Laternen brauchen unten einen vollen Block oder Zaun (keine Halbplatte) oder oben Kette oder Zaun. Kerzen, Töpfe und Teppiche brauchen einen vollen Block darunter. Wandbanner brauchen eine Wand dahinter. Fallklappen schweben, wenn nichts anschließt.
- Zäune, Mauern und Scheiben müssen mit `verbinden()` oder `verbinde()` auf Verbindungszustände gesetzt werden, sonst stehen sie einzeln und verbinden sich nicht mit den Nachbarn.
- Laternen nie in Mauern, Hänge oder Gebäude setzen: vorher Umfeld prüfen (siehe `lampe` in `ort_edoras.py`).
- `schwebend()` entfernt nicht verbundene Blockgruppen und meldet sie. Bei einer Meldung die Ursache am Bauwerk beheben, nicht nur die Prüfung laufen lassen.

Gelände, Wasser, Wege:
- Straßen und Wege dürfen nie durch Gebäude, Türen oder Wasser räumen (`pfad_block` prüft das). Wo ein Weg ein Gewässer quert, kommt eine Brücke (`bruecke`), keine Furt. Das Deck liegt über dem Wasser.
- Wege räumen die Luft über sich (kein hohes Gras auf Pfaden), aber nur auf freien Spalten.
- Gras, Blumen und Farne stehen nur auf Erde, Gras, Moos oder Sand. Die Prüfung `_bodenpflanzen_pruefen` in `erzeuge.py` entfernt sie sonst automatisch (zuvor standen sie auf Pflaster, weil der Zufallsbewuchs des Geländes unter von Hand gesetzten Blöcken stehenblieb). In `bewuchs()` ebenso nicht auf Steinblöcke setzen.
- Bäume: mindestens 4 Blöcke Abstand zum Wasser, nur auf ebenem Boden (Eckpunkte des Baumes gleiche Höhe), sonst schweben Wurzeln.

Blockentities:
- Truhen, Fässer, Öfen, Betten, Banner, Glocken, Lektoren, Bienenstöcke, Lagerfeuer und Schilder brauchen einen Blockentity-Eintrag (`_be_typ` in `erzeuge.py`). Alte Testwelten (Elementgarten, Baumgarten, Test6 bis 8) vor dem 15.12.2026 haben ihn nicht und müssen neu erzeugt werden.

Schornsteine und Feuer:
- Schornstein (`schornstein` in `bauten_rohan.py`, gültige Fassung seit Edoras11/12): Kreuzform mit einem Block in der Mitte und je einem auf allen vier Seiten, alle vier Seiten gleich hoch. Nur jeder dritte hat oben in der Mitte ein Lagerfeuer (Zähler `_KAMIN_N`), sonst ist die Mitte oben offen. Die Schmiede hat denselben Schornstein, immer mit Feuer. Kein zweites Feuer im Haus. Die ältere Fassung (drei Seiten, Feuer unten) war falsch.
- Meduseld (Haupthaus): steht auf einem 3 Blöcke hohen Steinpodest mit Freitreppe nach Osten, Vorbau mit Bögen, Dachreiter auf dem First, Giebel-Y mit Gold. Referenzbilder: Filmszene und Modelle vom 15.12.2026, nur Stil, nicht 1:1.

## 12. Änderungsprotokoll Edoras 5 bis 9 (15.12.2026)

Jede Änderung, auch die zurückgenommenen. Reihenfolge wie im Chat.

Behoben und beibehalten:
- Dachtreppen: Richtung vertauscht (facing muss die Ansteigrichtung sein). `dach` korrigiert, 975 Treppen geprüft.
- Dach hohl: Füllblock neben der Treppe lag eine Ebene zu tief, jetzt z+l. Querschnitt massiv.
- Blockentities für Lagerfeuer, Truhen, Fässer, Öfen, Lektoren, Brauständer, Glocken, Plattenspieler, Trichter, Werfer, Enderkisten, Verzauberungstisch, Betten, Banner, Bienenstöcke und Schilder in `erzeuge.py`. Ohne sie sind diese Blöcke unsichtbar oder inaktiv, bis man sie ansieht.
- Gras, Blumen, Farne nur auf Erde: `_bodenpflanzen_pruefen` und Schutz in `bewuchs()`.
- Bäume: 4 Blöcke Abstand zum Wasser (`A['wdist']`), nur auf ebenem Boden. Trauerweiden am Bach nur auf ebenen Zellen in Abstand 4 bis 9.
- Holzbrücke über den Snowbourn, Straße baut nie mehr ins Wasser (`pfad_block`).
- Türen am Meduseld erhalten, Straße endet vor den Stufen.
- Turm-Kegeldächer mit Eck- und Innenecken-Formen (`stair_formen`).
- Banner am Tor hängen an den Innenseiten der Torpfosten. Laternen an der Pfahlwand stehen auf Zaunspitzen statt auf unteren Halbplatten.
- Ketten und Laternen in Ställen haben Querbalken als Halt.
- Verbindungsprüfungen `validiere` und `schwebend` in `ort_edoras.py`. Stand Edoras 9: 0 und 0.
- Edoras 9: Meduseld auf Steinpodest (3 Blöcke) mit Freitreppe, Dachreiter, Kamine in Kreuzform mit Feuerstelle. Halle per Skript begehbar (315 Standpunkte, Thron erreichbar). Straßenlaternen wieder 293.

Zurückgenommen oder berichtigt (nicht wiederholen):
- Giebelüberstand `gov=0`: Ich hatte den Überstand an den Giebeln entfernt, weil ich ihn für die Ursache schwebender Blöcke hielt. Das war falsch und sah glatt und unecht aus. Zurückgenommen, Überstand gilt wieder (Langhaus 1, Meduseld 2).
- Giebel-Y: Erst waren die Arme nur diagonal verbunden und schwebten. Dann habe ich das Y durch Pfosten mit Seitentreppen ersetzt. Das war ebenfalls falsch, der Nutzer will das Y. Jetzt Y mit flächenverbundenen Armen (zwei Planken je Stufe). Auf Wunsch nur noch am Meduseld, an Langhäusern und Ställen entfernt.
- Schornstein 3x2 mit Lagerfeuer in der Wandzelle oben und Halbplattenkranz: falsch, das Feuer war von außen nicht zu sehen und der Querschnitt nicht kreuzförmig. Ersetzt durch Kreuzform mit Feuer im Zug unten und offenem Zug nach oben. Die frühere Regel in Abschnitt 10 war überholt.
- Zweites Lagerfeuer im Haus (`moebel`): entfernt, ersetzt durch Herdplatte vor der Feuerstelle des Schornsteins.
- Laternen-Umfeldprüfung in `lampe`: Die Prüfung des ganzen 3x3-Umfelds war zu streng, fast alle Straßen- und Ringlaternen verschwanden. Jetzt werden nur Pfostenspalte und Armspalte geprüft (frei von g+1 bis g+7, Bodenunterschied höchstens 1, kein Wasser). Immer die Anzahl platzierter Laternen ausgeben (Soll: mehrere Dutzend, Edoras 9: 293 Laternen im Gesamtbestand).
- Laternenvarianten mit Falltür, nicht verbundenen Zäunen und Laternen in Mauern: auf zwei Varianten reduziert, `verbinde()` wird aufgerufen.
- Meduseld: Steinsockel war zuvor nur flach, jetzt Podest. Dachreiter-Laterne stand auf einer Halbplatte und wurde als schwebend entfernt, jetzt auf Vollblock.

Edoras 10 (15.12.2026, abends):
- Schornstein korrigiert, endgültig: Der Nutzer wollte einen Block in der Mitte und je einen Block auf allen vier Seiten, das Lagerfeuer OBEN in der Mitte (Rauch sichtbar). Edoras 9 hatte nur drei Seiten und das Feuer unten, beides falsch. Jetzt: Mitte voll gemauert, Heuballen darunter, Feuer oben (`signal_fire=true`), vier Arme eine Lage höher. Kein Feuer im Haus.
- Soden-Dächer aus Moosblöcken gestrichen (`dach`: `soden` wird `reet`).
- Laternen: nur eine Variante (Pfosten, Zaunarm, hängende Laterne). Der Nutzer will an Wegen immer dieselbe.
- Laternen in Bäumen: Baumplatzierung prüft jetzt jede Zelle der Fläche (vorher jede zweite).
- Meduseld: Tor in der Mitte (drei Türen auf y = -1, 0, 1), sechs Seitenflügel mit Quergiebeln (je drei links und rechts), Banner nicht mehr in den Durchgängen, Podest größer.
- Wasser: Uferhöhe höchstens 1 Block über dem Pegel (`cap`, `cap2`, `tgt_r`, `tgt_b` in `erzeuge.py`), vorher 2. Ändert auch die Testregion Mindolluin gegenüber Test5.

Edoras 11 (15.12.2026, spät):
- Wasser: Land am Gewässerrand bündig zum Wasserspiegel (`cap`, `cap2`, `tgt_r`, `tgt_b`, `dam`, `dike` in `erzeuge.py`). Edoras 10 hatte noch Ufer 1 bis 2 Blöcke über dem Wasser, weil `cap2` bei Abstand 1 auf Pegel + 1,6 stand.
- Brunnen: Standort wird gesucht (flach, frei von Blöcken), nicht fest. Der feste Ort lag im Seitenflügel des Meduseld. Die Halle samt Flügeln und Podest ist für Häuser gesperrt.
- Häuser nie in die Pfahlwand: `PALZ` (Belegung nach Palisade, Tor, Wehrgang) wird bei der Hausplatzierung geprüft. Folge: 51 statt 62 Gebäude, im Ring 3 fehlen 11 (Ställe, Koppeln, Katen, Speicher). Versuche, die Pfahlwand auf Radius 120 oder 124 zu schieben, erzeugten schwebende Wehrgangbretter (39 und 170 Blöcke) und wurden zurückgenommen. Ringgrenzen verschoben (83 bis 97, 100 bis 114): zu viel Hang, noch weniger Häuser, zurückgenommen.
- Schornstein: nur jeder dritte oben mit Feuer (Zähler `_KAMIN_N`), sonst oben offen. Schmiede: gleicher Kreuz-Schornstein, immer mit Feuer. Der alte 3x3-Schacht der Schmiede war der noch falsche Schornstein mit der Kerbe.
- Edoras 12: Prüfung aller 40 Schornsteine per Skript (Suche nach Kreuzform in den gesetzten Blöcken): 23 Langhäuser, 14 Katen, 1 Wirtshaus, 2 Schmieden, alle mit vier gleich hohen Seiten und oben offener Mitte, 14 mit Feuer, 0 Fehler. Laternen mit Laubkontakt werden nach dem Baumsetzen entfernt (eine gefunden).
- Offen: die 11 fehlenden Gebäude an anderer Stelle unterbringen (zum Beispiel außerhalb der Pfahlwand als Gehöfte).

Offen:
- Spielprüfung von Edoras 9 steht aus. Nichts davon im Spiel bestätigt.
- Kamin nach Vorlage des Nutzers (er baut ihn selbst und zeigt ihn). Seitliche Giebelflügel des Meduseld (wie im Film) fehlen noch.
- Wasserfluss, Vollgenerierung, Minas Tirith und weitere Orte (je ein Ort pro Chat).

Arbeitsweise:
- Fehler sofort beheben und am Ende melden, nie als bekannte Lücke ausliefern.
- Jedes Bauwerk einzeln und sehr detailliert bauen, viel Blockvariation, keine glatten Flächen.
- Kritische Rückmeldung des Nutzers ist sachlich gemeint. Wenn dieselben Fehler wiederkehren, ist der Fehler die fehlende Prüfung. Nach jedem Bau Querschnitt, Verbindungsprüfung und Rücklesen ausführen.
- Lange Chats vergessen Regeln. Neue Welten und Orte in neuen Chats beginnen, diese Datei und `INDEX.md` zuerst lesen.

## Edoras 13 (16.12.2026): Snowbourn

- Spielprüfung Edoras12: Bachwasser zu tief, Wasserwände an der Mündung. Vorgabe des Nutzers: Wasser auf Höhe des obersten Sandblocks.
- Regel: Uferrand (2 Blöcke) = oberster Wasserblock, Bach nur aus Quellblöcken, Bachpegel nie unter dem Fluss an der Mündung, vorhandenes Flusswasser nicht überschreiben (`gelaende()` in `ort_edoras.py`).
- Testwelt `ergebnisse/Mittelerde-Edoras13/`, Spielprüfung offen. Zwei Stufen von je 1 Block im Bach.

- Edoras14: In Edoras13 trennte eine Sandsperre Bach und Fluss. Ursache: `wl` der Region ist auch auf trockenen Uferzellen gesetzt. Echtes Wasser nur bei `wl > S`. Nach jedem Bau prüfen, dass Bach und Fluss eine zusammenhängende Wasserfläche sind.

## Leitfaden für das nächste Bauwerk (Stand 16.12.2026)

Edoras gilt für den Nutzer vorerst als fertig (letzte Testwelt: `ergebnisse/Mittelerde-Edoras15/`). Die braunen Pilzblöcke an Bäumen sind gewollt (`baumpilz` in `elemente.py`) und dürfen bleiben.

### Vorgehen
1. Ein Ort pro Chat. `ort_edoras.py` als Vorlage nehmen: `gelaende()` (Gelände und Gewässer im Fenster `CX`, `CZ`, `WIN`), Bauwerke, Wege, Bäume, `validiere()`, `schwebend()`, Regionen schreiben. Danach `welt_anlegen.py` und eine `INDEX.md` mit Teleportbefehlen.
2. Vor dem Bauen Kanon und Referenz prüfen. Jede Testwelt bekommt einen neuen Ordnernamen.
3. In einer frischen Umgebung fehlen `out/` und `biom/*.npy`. In `skripte/` in dieser Reihenfolge erzeugen (etwa 10 Minuten): `gcc -O3 -o hydro hydro.c -lm`, `erweitere_karte.py`, `hoehenmodell_v5.py`, `hoehenmodell.py`, `biome_v5.py`, `biome.py`. Alle Skripte aus `skripte/` werden gebraucht, auch `begehbar.py`.
4. Vor Änderungen den letzten Stand unverändert nachbauen und Block für Block mit der vorhandenen Welt vergleichen. Bei Edoras12 waren es 0 Abweichungen. Danach ist jede Abweichung eine Folge der eigenen Änderung.

### Gewässer
- Die Oberkante des Wassers liegt auf der Höhe des obersten Sandblocks am Ufer (Uferrand 2 Blöcke breit).
- Kleine Bäche nur aus Quellblöcken in ganzen Blockhöhen.
- Ein Zufluss liegt nie tiefer als das Gewässer, in das er mündet.
- Vorhandenes Flusswasser nicht überschreiben. Echtes Wasser nur bei `wl > S`, denn `wl` ist auch auf trockenen Uferzellen gesetzt.

### Prüfungen vor jeder Lieferung (Rücklesen der `.mca`)
- Uferzellen: Sand auf Höhe des Wassers (Ausnahme Widerlager der Brücke).
- Bach und Fluss bilden eine zusammenhängende Wasserfläche (keine Sandsperre).
- Keine Wasserwände (Wasserblock mit Luft daneben), außer an gewollten Stufen.
- Draufsicht als Bild ansehen, besonders Mündungen und Fensterränder.
- Schornsteine, schwebende Blöcke und Begehbarkeit nach den Bauregeln oben.
- Nichts als im Spiel geprüft melden.

### Offen
- Spielprüfung von Edoras15.
- Elf Gebäude im äußeren Ring fehlen (kein Platz), Vorschlag: Gehöfte vor der Pfahlwand.
- Zwei Gefällestufen von je 1 Block im Snowbourn.


## Fehlerkatalog: vor jeder Lieferung Punkt für Punkt abhaken (Stand 16.12.2026)

Alle Fehler, die der Nutzer bisher gemeldet hat. Sie dürfen bei keinem neuen Bauwerk wiederkommen. Bei Widersprüchen zu älteren Abschnitten gilt dieser Katalog.

„Auto“ = der Code fängt den Fehler selbst ab. „Prüfen“ = bei jedem neuen Ort selbst sicherstellen und nachmessen.

### Bewuchs und Bäume
| Fehler | Regel | Absicherung |
|---|---|---|
| Gras, Blumen, Farne auf Stein, Pflaster oder in der Luft | Nur auf Erde, Gras, Moos, Sand | Auto: `_bodenpflanzen_pruefen`. Lücke: Pflanzen direkt über fließendem Wasser lässt die Funktion stehen |
| Bäume auf Stein, Sand, Kies | Nur auf Gras, Podsol, Erde | Auto nur für Zufallsbäume (`A['soil']`). Von Hand gesetzte Bäume prüfen |
| Bäume im Wasser oder zu nah an Fluss und See | Mindestens 4 Blöcke Abstand zu jedem Gewässer | Auto nur für Zufallsbäume (`wdist`). `baeume()` prüft bei Bachbäumen den Bach, bei Ringbäumen kein Wasser: Prüfen |
| Schwebende Wurzeln, Kronenteile, Äste | Ebener Boden, Baum flächenverbunden | Auto: `verbinde_baum`. Ebenheit in `baeume()` mitnehmen |
| Laternen im Laub | Nach dem Baumsetzen auf Laubkontakt prüfen | Auto in `ort_edoras.py`, in neue Orte übernehmen |
| Ranken in der Luft | Nur an einer Wand oder einem Stamm | Prüfen |
| Kahle Fläche zwischen Ort und Landschaft | Gras, Blumen, Sträucher bis an den Ort und in ihm | Prüfen (`bewuchs()` als Vorlage) |

### Schwebendes
| Fehler | Regel | Absicherung |
|---|---|---|
| Lagerfeuer, Laterne, Kerze, Zaun auf Halbplatte | Darunter Vollblock | Auto bei Katalog-Elementen (`bereinige`), bei Orten Prüfen |
| Ketten, Laternen ohne Halt | Kette braucht oben einen festen Block | Auto: `validiere` |
| Fenster, Gitter, Banner, Kreuze, Y-Zier, Treibholz, Ruinenteile, Wehrgangbretter frei in der Luft | Jeder Block mit Flächenkontakt, keine reinen Diagonalen | Auto: `schwebend` entfernt und meldet. Die Ursache beheben, nicht nur entfernen lassen |
| Zäune, Scheiben, Mauern unverbunden | `verbinde()` aufrufen | Prüfen |
| Truhen, Banner, Betten, Glocken unsichtbar | Blockentity eintragen | Auto für die Typen in `_be_typ`, neue Typen dort ergänzen |

### Gebäude
| Fehler | Regel |
|---|---|
| Häuser oder Brunnen in Außenwand oder Haupthaus | Wand, Tor, Wehrgang und Halle für die Platzierung sperren (`PALZ`), Standort suchen statt fest setzen. Danach Überschneidungen zählen |
| Häuser nicht betretbar (Halbplatte vor der Tür, Raum zu niedrig) | 1 × 2 Blöcke frei, Stufen höchstens 1 Block, jede Tür von beiden Seiten erreichbar (`begehbar.py`) |
| Gebäude innen leer | Geschosse, Aufgang, Einrichtung |
| Treppen falsch herum, L-Lücken im Dach | `facing` = Richtung des Anstiegs, Dach massiv, Querschnitt ansehen |
| Glatte Giebel ohne Überstand | Überstand an Traufe und Giebel |
| Alle Häuser und Dächer gleich, wenig Blockvariation | Mehrere Haustypen, Dacharten und Blockmischungen, keine Moosdächer |
| Passende Gebäude fehlen (Ställe in Rohan) | Vorher überlegen, wovon die Bewohner leben |
| Schornstein dünn, mit Kerbe, Feuer an falscher Stelle | Vier gleiche Seiten, Feuer oben in der Mitte, nur bei jedem dritten |
| Laternen uneinheitlich, in Mauern oder ganz verschwunden | Eine Variante, nur auf freiem Boden, gesetzte Anzahl ausgeben |

### Ortsbild
- Nichts Eckiges: Terrassen, Mauern, Tore, Brunnen, Gärten und Äcker unregelmäßig.
- Wege geschwungen, nicht lang und schnurgerade.
- Orte ins Gelände einpassen, sie dürfen nicht „hineingesetzt“ aussehen.
- Wege nie durch Gebäude, Türen oder Wasser, über Wasser eine Brücke.

### Gelände und Welt
| Fehler | Regel |
|---|---|
| Wasser tiefer als das Ufer | Oberster Sandblock = oberste Wasserlage |
| Wasserwände an Mündungen, Sandsperre zwischen Gewässern | Siehe Leitfaden, Abschnitt Gewässer |
| Zu wenig Wasser, eckige Becken, Canyonwände, Uferplateaus | Durchgehende breite Betten, sanfte Ufer, Querschnitt prüfen |
| Land in den Wolken (Wolken bei etwa Y 192) | Höhen dagegen prüfen |
| Harte Kante Gras zu Fels | Fleckige Übergänge |
| Sichtbare Weltgrenze | Keine enge Grenze setzen (Edoras: 59999968) |
| Nur Regionsdateien geliefert | Immer kompletten Weltordner mit `level.dat` |

### Arbeitsweise
- Den gemeldeten Fehler reparieren, nicht das Element ersetzen (Das Giebel-Y bleibt ein Y).
- Nach jeder Korrektur prüfen, ob etwas anderes verschwunden oder kaputt ist (Anzahl Häuser, Laternen, Bäume vorher und nachher).
- Pro Fehlerart zählen, wie oft er in der fertigen Welt vorkommt. Erst bei 0 liefern, sonst die Ausnahme nennen.

## Abnahmeprüfung: `skripte/pruefe_welt.py` (verbindlich, seit 16.12.2026)

`welt_anlegen.py` ruft die Prüfung bei jeder Welt auf und endet mit Rückgabewert 1, wenn etwas gefunden wird. Einzelaufruf: `python pruefe_welt.py WELTORDNER`. Eine Welt mit FEHLER wird nicht geliefert. Ausnahmen nur, wenn der Nutzer sie ausdrücklich will. Nicht die Prüfung abschwächen, um zu bestehen.

Geprüft werden: Pflanzen ohne Boden, schwebende Blöcke, Teile ohne Halt, unverbundene Zäune und Scheiben, versperrte Türen, fehlende Blockentities, Laternen im Laub, Schornsteine mit Feuer, Bäume am Wasser oder auf Stein und Sand, Uferhöhe, Wasserwände, getrennte Gewässer, ineinander gebaute Bauwerke (`kollisionen` in `*_info.json`, neue Orte müssen das wie `setze()` in `ort_edoras.py` mitschreiben). Gefällestufen im Wasser sind nur eine Warnung.

Grenzen: Schwebendes und Bäume am Rand des erzeugten Ausschnitts werden nicht beurteilt. Aussehen, Blockvariation, eckige Formen, gerade Wege, Treppenrichtung und fehlende Gebäudearten bleiben Sichtprüfung. Meldet der Nutzer einen neuen Fehler, bekommt er hier eine eigene Prüfung.

Stand Edoras15 (16.12.2026): bestanden (0 Fehlerarten, 1 Warnung: 11 Zellen an zwei Gefällestufen). Nicht im Spiel geprüft.

Edoras15, Ursachen und Regeln:
- Zäune, die mit `setb` gesetzt werden, haben keine Verbindungszustände und stehen im Spiel einzeln. Gipfelzaun über `ZAUN` und `zaun_verbinden()` verbinden, schräge Stellen brauchen Zwischenpfosten.
- Pfahlspitzen auf der Pfahlwand stehen absichtlich einzeln (Entscheidung des Nutzers). Das Bauskript meldet sie als `pfahlspitzen` in `*_info.json`, nur diese nimmt die Prüfung aus.
- `_bodenpflanzen_pruefen` ließ Landpflanzen auf Wasser stehen. Behoben.
- Zufallsbäume: jetzt müssen alle untersten Stammblöcke auf Erde und 4 Blöcke vom Wasser weg stehen (`stammfuss_ok`). Ändert die Testregion Mindolluin: etwa 7 % weniger Eichenholz als vorher.
- Neue Prüfungen "Aktive Blöcke": Lagerfeuer an, Signalfeuer mit Heuballen, freier Rauchabzug, Blockentity passt zum Block, Laub verwelkt nicht, Sand/Kies/Betonpulver nicht über Luft. Mit absichtlich eingebauten Fehlern getestet.
