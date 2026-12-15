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
- Ufer: Trockene Uferzellen knapp unter dem Pegel werden auf Pegelhöhe gehoben (Damm, höchstens 6 Blöcke). Liegt das Ufergelände mehr als 6 Blöcke unter dem Pegel (Klippe), fällt das Wasser dort als Wasserfall. Seen haben höchstens die Überlaufhöhe ihres Ufers als Pegel.
- Täler: Gelände steigt vom Ufer (nicht von der Flussmitte) aus höchstens mit 0,5 Blöcken je Block an. Gemessen wird der Abstand zum Ufer: Flussbreite etwa 21 Blöcke Halbbreite.
- Schichten: Gras, 3 bis 4 Blöcke Erde, Stein, ab etwa Y 0 Tiefenschiefer, Grundgestein Y −64 bis −60.
- Weiche Übergänge Gras, Fels, Schnee über Nähefelder `ROCKF`/`SNOWF`.
- Biome: wenige Vanilla-Biome (zusammengefasst über `MERGE`), global geglättet, damit die Grasfarbe ruhig bleibt.
- Vegetation: Baumvorlagen (`TEMPL`), Bodenbewuchs je Klasse, Bäume über deterministische Hash-Raster, Randbreite `MARG` 12 Blöcke wegen der Kronen.
- Flussbreite: `hoehenmodell.py` schreibt zusätzlich `out/abfluss_v5.npz` (Einzugsgebiet je Pixel). `erzeuge.py` leitet daraus `SWR` ab und verengt den Fluss am Quellkopf (Schwellen `tb`/`tc` auf der geglätteten Maske), flussabwärts ist er voll breit. Die Quelle des Hydrologienetzes liegt dort, wo das Einzugsgebiet 30.000 Pixel erreicht, deshalb beginnt ein Fluss nie mitten im Nichts, sondern an einem schmalen Kopf.
- Leistung: etwa 7 bis 8 ms je Chunk auf einem Kern, 4,2 MB je Region.

## 6. Stand

Fertig: Festlegungen, Karte, Höhenmodell v5, Biomkarte, Regionsschreiber mit Gelände, Wasser, Schichten, Übergängen, Bäumen und Bodenbewuchs.

Testwelt: `ergebnisse/Mittelerde-Test5/` (4 Regionen, x 71 bis 72, z 42 bis 43, Welt-x 36.352 bis 38.400, Welt-z 21.504 bis 23.552, Gegend Mindolluin und Hang unter Minas Tirith). Spawn 37.000 / 168 / 22.200, Weltgrenze 3.000 Blöcke um 37.376 / 22.528. Zum Mindolluin: `/tp @s 36500 245 21800`. In den Server kopieren und `level-name=Mittelerde-Test5` setzen. Die Spielprüfung der letzten Version steht aus.

Bekannte Mängel:
- Fließendes Wasser ist neu (14.12.2026) und noch nicht im Spiel geprüft: Flüsse haben einen entlang des Laufs geglätteten Pegel. Wo das Gefälle größer als 0,02 ist (1 Block je 50 Blöcke), wird der oberste Wasserblock als `water[level=1..7]` geschrieben, sodass die Oberfläche abfällt und animiert fließt. Flache Strecken, Seen und Meer bleiben Quellblöcke. Fällt der Pegel zum Nachbarn um 2 oder mehr, entsteht eine fallende Säule (`level=8`), ein Wasserfall. Der Wasserfall-Code lief nur an einem künstlichen Test, im Testfenster gibt es keinen. Fließende Blöcke ohne Quelle können verschwinden, wenn der Server sie später aktualisiert (zum Beispiel durch Bauen daneben).
- `level.dat` ist von Hand geschrieben, nicht in echtem Minecraft bestätigt. Fallback: `level.dat` löschen, den Server die Welt neu anlegen lassen und nur `region/` hineinkopieren.
- Im Testfenster stehen keine Mallorn-Bäume, die Mallorn-Vorlage ist ungetestet.
- Einzelne Geländesprünge bis 17 Blöcke an Graten.
- Nicht enthalten: Rhûn-Lager, Forlond und Harlond bei Mithlond, alles südlich von Harad. Der Spiegelsee wurde nicht visuell geprüft.
- Die Weltgrenze ist quadratisch, ein Quadrat von 50.000 Blöcken um 25.000 / 15.000 ginge über z 30.000 hinaus in die Leere.
- Licht: Beim ersten Laden berechnet der Server es, für die Vollwelt eventuell vorberechnen.

## 7. Nächste Schritte

1. Wasser im Spiel prüfen und nachbessern (siehe bekannte Mängel). Optional prüfen: das Fabric-Mod Streams Reflowing: Es ist serverseitig und lässt Flüsse zum Meer fließen, es gibt aber nur Builds für 1.20.1, 1.21.11 und 26.x. Ein 1.21.1-Build ist nicht bestätigt, und seine Bachgenerierung läuft nicht auf bereits geschriebenen Chunks.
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

## 10. Merkliste für die Vollgenerierung (Stand 14.12.2026, Test7)

Diese Punkte stammen aus den Prüfungen der Testregion und müssen in der großen Weltgeneration erhalten bleiben. Alle stehen bereits in `erzeuge.py`.

- Flussbreite: `abfluss_v5.npz` (von `hoehenmodell.py`) liefert das Einzugsgebiet. Der Fluss beginnt am Quellkopf schmal und ist flussabwärts voll breit. Die Schwellen `tb` und `tc` liegen auf der geglätteten Maske. Eine Halbbreite aus der Distanz zur Pixelmitte funktioniert nicht, weil die Pixel 16,67 Blöcke auseinanderliegen und der Fluss in Tümpel zerfällt.
- Talform: Nach der Flussrinne steigt das Land vom tatsächlichen Wasserrand aus höchstens um 0,6 Blöcke je Block an (`cap2`, Auslauf nach 90 bis 200 Blöcken). Ohne diesen Schritt bleiben 6 bis 10 Blöcke hohe Steilufer.
- Uferböschung statt Mauer: Liegt Land neben dem Wasser tiefer als der Pegel, wird es als sanfter Hang (Neigung 0,6, höchstens 18 Blöcke breit) bis zur Wasserkante angehoben. Ab 10 Blöcken Unterschied entsteht ein Wasserfall. Senkrechte Mauern dürfen nie wieder entstehen.
- Sand nur am Wasser: Sandstrand nur dort, wo das Land höchstens 2 Blöcke vom Wasserspiegel entfernt ist (`wnear`).
- Bäume und Mallorn nur auf Boden: Die Funktion `surface()` liefert den Deckblock für Chunks und Baumplatzierung. Bäume stehen nur auf Gras, Podsol oder Erde (`A['soil']`), nie auf Fels, Sand oder Kies.
- Felsmischung: Fels ist überwiegend Stein mit großen zusammenhängenden Andesit-Flächen. Tuff und Kies als Flecken sind entfernt. Falls das nicht gefällt: waagerechte Gesteinsbänder je Höhe als Alternative.
- Endrahmen: Ab x ≥ 8,55 ist im Endrahmen alles um +5,0 verschoben. Die Vollgenerierung muss denselben Versatz verwenden wie die Karte.
- Ungeprüft im Spiel: fließendes Wasser (Stufen), Wasserfälle, Fluidticks (fließende Blöcke ohne Quelle können verschwinden, falls der Server sie neu berechnet), `level.dat`, Mallorn.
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
- Bäume (15.12.2026): `elemente.verbinde_baum` macht jeden Baum flächenverbunden (6er-Nachbarschaft). Lose Kronenteile oder Stammstücke werden über eine kurze Brücke aus Holz oder Laub angebunden, bei Lücken über 7 Blöcke entfernt. Wirkt in `baum_varianten`, also überall, wo Bäume entstehen (Baumgarten, Elementgarten, später die Vollwelt). Neue Testwelten: `ergebnisse/Mittelerde-Baumgarten2/` und `ergebnisse/Mittelerde-Elementgarten3/` (Weltgrenze 4600 um 256 / 2150, Spawn 60 / 72 / 60).
- Merkpunkt für die Vollwelt (vom Nutzer als wesentlich genannt): Elemente und Siedlungen müssen organisch in das Gelände eingepasst werden (unregelmäßige Grundrisse, Geländeanpassung, biomgerechte Regeln, keine rechteckigen Blöcke), Dörfer weniger eckig, die Haradrim-Oase unregelmäßig.

