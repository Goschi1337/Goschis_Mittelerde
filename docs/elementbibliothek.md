# Elementbibliothek: Ideensammlung

Stand: 14.12.2026. Alles, was die Welt von Standard-Minecraft unterscheidet, wird als Element in einer Datenbank gehalten: ein Rezept (Regeln, Zufallsbereiche) oder eine Voxelvorlage, jeweils mit vielen Variationen. Die Platzierung folgt Biom, Höhe, Hangneigung, Wassernähe und Hash-Zufall, damit sie reproduzierbar ist.

## Aufbau der Datenbank

- Format: ein Eintrag hat Name, Typ (Rezept oder Voxelvorlage), Parameterbereiche, Varianten, Platzierungsregeln (Biomklassen, Bodenart, Höhe, Neigung, Abstand zu Wasser, Dichte) und Bodenanpassung (Wurzeln, Aushub, Fundament).
- Jedes Element wird mit einem Zufallswert pro Position erzeugt, deshalb gibt es keine zwei gleichen Exemplare.
- Jeder Schritt wird in der Testregion vom Nutzer geprüft, bevor er in die Vollwelt geht.

## 1. Bäume (je Art 15 bis 20 Varianten)

Arten: Eiche, Buche, Birke, Esche, Ulme, Linde, Weide, Erle, Kiefer, Fichte, Tanne, Lärche, Zypresse, Eibe, Olive, Pinie, Dattelpalme, Mallorn, Telperion- und Laurelin-Bäume in Valinor, Nimloth-artige Weißbäume, Ents.

Merkmale: schiefe und geknickte Stämme, Zwillingsstämme, 2×2-Stämme bei Uralten, asymmetrische Kronen, Wurzelanläufe, Astgabeln, Aststummel, Astlöcher, Moos auf der Wetterseite, Efeu, Baumpilze, Vogelnester, Spechtlöcher, Baumhöhlen, Blitzschlag-Spalten, Totholz-Äste, herabhängende Lianen im Sumpf, Misteln.

Altersstufen: Setzling, Jungbaum, ausgewachsen, uralt, abgestorbener Baum, Baumruine.

Bestände: Windflüchter an Küsten und Graten, Krüppelkiefern an der Baumgrenze, Auwald am Fluss, Birkenhain, Eichenwald mit Lichtungen, Tannenwald mit Nadelteppich, verbrannter Wald in Mordor, Obstbäume (Apfel, Birne, Kirsche, Pflaume), Hecken und Knicks, Alleen entlang von Wegen, Baumgruppen auf Hügeln.

## 2. Totholz und Waldboden

umgestürzte Stämme (mit Wurzelteller und Loch), Stümpfe, Baumstumpf-Ringe, hohle Stämme, Astwerk, Laubhaufen, Nadelteppich (Podsol), Moospolster, Farnteppiche, Pilzringe (Hexenringe), Beerensträucher, Brombeerhecken, Brennnesseln, Heidekraut, Ginster, Wacholder, Haselnuss, Holunder, Farnfelder, Glockenblumen- und Anemonenteppiche, Fliegenpilze, Pfifferlinge, Pilzkolonien auf Stämmen.

## 3. Gestein und Gelände

Findlinge (klein bis haushoch), Felsbrocken am Hang, Geröllfelder, Schutthalden, Felsnadeln, Felsbögen, Felsüberhänge, Klippen mit Gesteinsbändern, Terrassen, Karstlöcher, Dolinen, Höhleneingänge, Spalten, Felsgrate, Granitkuppen, Basaltsäulen, Kalkfelsen, Schieferplatten, Steinhaufen (Cairns), Steinkreise, Menhire, Hünengräber (Hügelgräber der Grabhügel-Höhen), Tropfsteine, Quellgrotten, Erzadern im Fels, Gletscherspalten, Schneewehen, Eiszapfen, Lawinenbahnen, Moränen.

## 4. Wasser

Quellen, Quelltöpfe, Bachläufe mit Kiesbänken, Stromschnellen, Wasserfälle mit Gumpen, Strudel, Flussinseln, Altarme, Furten (flache Stellen mit Trittsteinen), Biberdämme, Stege, Schilfgürtel, Rohrkolben, Seerosen, Binsen, Sumpfgras, Torfmoor, Sumpfinseln, Totes Moor mit Lichtern (Totensümpfe), Tümpel, Salzwiesen, Priele im Watt, Mangroven (Süden), Korallen und Tang im Meer, Seegraswiesen, Muschelbänke, Treibholz, Wracks, Felsen im Meer, Leuchtturmfelsen, Strandgut, Dünen mit Strandhafer, Kiesstrände, Steilküsten.

## 5. Bodenbewuchs und Landwirtschaft

Wildblumenwiesen nach Biom, Getreidefelder (Weizen, Gerste, Roggen) mit Wegrainen, Gemüsegärten, Pfeifenkraut-Felder im Auenland, Weinberge am Südhang, Obstwiesen, Weiden mit Zäunen und Tieren, Heuhaufen und Heuballen, Strohmieten, Hopfenfelder, Terrassenfelder, Trockenmauern, Feldsteinmauern, Zäune (Holz, Flechtwerk, Stein), Gatter, Viehtränken, Vogelscheuchen.

## 6. Wege und Infrastruktur

Trampelpfade, Wildwechsel, Karrenwege mit Spurrillen, Handelsstraßen mit Pflaster, Königsstraßen, die Nord-Süd-Straße, die Alte Waldstraße, Bergpfade mit Stufen, Hohlwege, Furten, Holzbrücken, Steinbrücken (Bogen), Hängebrücken, Seilbrücken, Stege, Fähren, Wegweiser, Meilensteine, Kreuzungen mit Wegkreuz, Rastplätze mit Feuerstelle, Passstraßen mit Serpentinen, Treppen im Fels, Tunnelzugänge, Wachtürme an Straßen, Zollhäuschen.

## 7. Kleine Bauten und Höfe

Einzelhöfe, Gehöfte mit Scheune, Katen, Hobbit-Höhlen (Smials) mit runder Tür, Hügelhäuser, Köhlerhütten mit Meiler, Jagdhütten, Fischerhütten mit Steg und Netz, Holzfällerlager, Imkerei, Mühlen (Wasser und Wind), Schmieden, Brunnen, Backhäuser, Kapellen und Schreine, Wegschreine, Rastställe, Wirtshäuser an Kreuzungen, Fähranleger, Schäferhütten, Almhütten, Räuberlager, Orklager, Haradrim-Zeltlager, Rhûn-Lager, Elbenpavillons, Zwergen-Außenposten, Rohirrim-Gehöfte mit Strohdach, Gondor-Gutshöfe mit Steinmauern.

## 8. Dörfer und Siedlungen (Paket 3)

Hobbingen-Typ (Hobbit-Dorf), Bree-Typ (Straßendorf mit Hecke und Tor), Rohan-Dorf (Langhäuser, Palisade), Gondor-Dorf (Stein, Schiefer), Seestadt-Typ auf Pfählen, Fischerdorf, Waldlager der Waldmenschen, Elbenhain mit Talans (Baumhäusern), Zwergenhallen-Zugänge, Orksiedlung, Haradrim-Oase.

## 9. Ruinen und Spuren der Geschichte

Verfallene Türme, Wachtürme von Arnor (Wetterspitze), Ruinen von Osgiliath, zerfallene Brücken, überwachsene Mauern, Hünengräber, Grabhügel mit Steinkammern, Schlachtfelder mit Waffenresten, Knochenfelder, Drachenskelette, Tolkien-Bezüge (Trollsteine, Argonath-Standbilder, Dunharrow-Pfad der Toten, Wegstein-Statuen), verlassene Lager, versunkene Wracks, Brandspuren, Kratzer an Felswänden, Orkpfade, Orkfeuerstellen, Spinnennester im Düsterwald (Spinnweben-Gespinste), Wolfshöhlen.

## 10. Tiere und Leben (nur als Spawn-Hinweise oder statische Szenen)

Vogelschwärme (Höhe), Wildtiere nach Biom, Herden (Pferde in Rohan), Fischschwärme, Fledermaushöhlen, Krähen auf Schlachtfeldern, Bienenstöcke, Wildbienen in Baumhöhlen, Adlerhorste auf Bergen, Schafsherden bei Gehöften.

## 11. Atmosphäre und Details

Lagerfeuerreste, Laternen und Fackeln an Wegen, Nebelzonen (Wetterdaten bleiben außerhalb der Welt), Glühwürmchen-Hain (leuchtende Blöcke sparsam), Moosbänke, Spinnweben in Ruinen, Schilder mit Ortsnamen, Gräber mit Namen, Banner und Wimpel, Wäscheleinen in Dörfern, Rauchfänge mit Feuerstelle.

## 12. Easter Eggs (Ideen, nicht nur Tolkien)

Trollsteine bei Sonnenaufgang, ein versteckter Hobbitbau mit Dosen, ein Wegweiser zu "Mordor 1.200 km", ein roter Knopf-Ring im Fels, ein Baum mit Gesicht (Ent), ein verlorener Zauberstab im Sumpf, ein schiefes Kreuz mit "Hier ruht ein Kartoffelfeld", kleine Minigeheimnisse in Höhlen, Redstone-Rätsel hinter Steinplatten, Bücher mit Gedichten (nur eigene Texte), Schatztruhen mit Hinweisen auf der Karte, Insider-Referenzen auf Goschis Welt.

## Reihenfolge

1. Format und Baumgenerator.
2. Bodenelemente: Totholz, Stümpfe, Findlinge, Unterholz, Schilf.
3. Wege.
4. Kleinbauten und Siedlungen.
5. Ruinen und Easter Eggs.
