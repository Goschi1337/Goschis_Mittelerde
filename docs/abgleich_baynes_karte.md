# Abgleich der Mittelerde-Karte mit der Baynes-Karte (Tolkien-annotiert)

Stand: 16.12.2026. Reine Analyse, keine Projektdatei wurde geändert. Grundlage: `skripte/karte_daten.json` (Entwurfsrahmen 55 × 40, Einschub `ozean` ignoriert), `WAHRZEICHEN.md`, `skripte/hoehenmodell.py` (fest einprogrammierte Formen) und die Baynes-Karte (1.935 × 2.000 Pixel, mit blauen und grünen Anmerkungen). `karte/mittelerde-karte.html` wurde nicht geprüft.

Maßstab für Entscheidungen bleibt Tolkien (Buch, Film, Anhänge). Baynes ist eine von Tolkien annotierte Zeichnung, aber selbst verzerrt (siehe 1.3). Wo Baynes und Kanon auseinandergehen, ist das in der Tabelle vermerkt.

Einheiten: 1 Einheit = 1.000 Blöcke. Positionen immer im Entwurfsrahmen (x nach Osten, y nach Süden).

---

## 1 Kalibrierung

### 1.1 Verfahren

1. 27 Ankerpunkte (Symbol oder Mittelpunkt der Ortsmarke, nicht der Schriftzug) in vergrößerten Ausschnitten der Baynes-Karte mit Pixelgitter abgelesen.
2. Affine Transformation Pixel nach Einheiten per Kleinste Quadrate (robust, Huber-Gewichte).
3. Weil die affine Abbildung nur grob passt (RMS 1,9 Einheiten), zusätzlich eine glatte Thin-Plate-Spline-Abbildung (TPS) durch 28 Anker (die 27 ohne Tharbad, dazu Carn Dûm und Gundabad). Mit der TPS wurde die Baynes-Karte in unseren Rahmen entzerrt und unsere Vektoren darübergelegt. Alle Abweichungen in Abschnitt 2 sind **lokal** (TPS), also relativ zu den benachbarten Ankerorten gemessen. Das ist die Messgröße, die für Korrekturen zählt, ohne Minas Tirith, Edoras und die übrigen gebauten Orte zu verschieben.
4. Neue Orte (Abschnitt 3) werden ebenfalls über die TPS positioniert, damit sie zu unseren bestehenden Orten passen.

### 1.2 Affine Transformation (global)

```
x_einheit =  0.024853 * px + 0.002571 * py + 0.0592
y_einheit = -0.000498 * px + 0.020386 * py + 0.0181
```

Maßstab: 0,02486 Einheiten je Pixel waagerecht, 0,02055 senkrecht. Drehung etwa 7 Grad Scherung (Baynes ist leicht schief zu unserem Raster). RMS der Residuen 1,92 Einheiten (1.920 Blöcke), Median 1,37. 22 von 27 Ankern weichen um mehr als 1 Einheit ab. **Eine einzige affine Abbildung erklärt unsere Karte also nicht**, sie ist gegenüber Baynes regional verzerrt (Abschnitt 2.1).

Residuen je Anker (unser Wert minus affine Vorhersage aus Baynes; LOO = Abweichung von einer lokalen affinen Abbildung aus den 6 nächsten Nachbarn ohne diesen Punkt):

| Anker | Baynes px | unser x / y | Baynes affin x / y | Δx / Δy | \|Δ\| global | \|Δ\| LOO |
|---|---|---|---|---|---|---|
| Minas Tirith | 1255 / 1142 | 32,0 / 22,2 | 34,19 / 22,67 | −2,19 / −0,47 | 2,24 | 0,77 |
| Osgiliath | 1279 / 1136 | 33,0 / 22,6 | 34,77 / 22,54 | −1,77 / +0,06 | 1,77 | 0,39 |
| Schicksalsberg | 1395 / 1082 | 37,6 / 23,3 | 37,51 / 21,38 | +0,09 / +1,92 | 1,92 | 1,36 |
| Barad-dûr | 1470 / 1090 | 39,4 / 22,6 | 39,40 / 21,51 | 0,00 / +1,09 | 1,09 | 2,40 |
| Einsamer Berg | 1317 / 394 | 35,6 / 6,8 | 33,80 / 7,39 | +1,80 / −0,59 | 1,89 | 0,93 |
| Esgaroth | 1317 / 433 | 34,9 / 7,9 | 33,90 / 8,19 | +1,00 / −0,29 | 1,04 | 0,90 |
| Dol Guldur | 1160 / 732 | 31,3 / 12,8 | 30,77 / 14,36 | +0,53 / −1,56 | 1,65 | 1,42 |
| Lothlórien | 1035 / 745 | 28,7 / 14,4 | 27,70 / 14,69 | +1,00 / −0,29 | 1,04 | 0,26 |
| Westtor von Moria | 937 / 682 | 26,1 / 13,4 | 25,10 / 13,45 | +1,00 / −0,05 | 1,00 | 1,43 |
| Bruchtal | 975 / 517 | 24,4 / 10,7 | 25,62 / 10,07 | −1,22 / +0,63 | 1,37 | 1,61 |
| Isengart | 886 / 917 | 26,4 / 19,3 | 24,44 / 18,27 | +1,96 / +1,03 | 2,22 | 0,86 |
| Edoras | 1000 / 1022 | 29,8 / 20,2 | 27,54 / 20,35 | +2,26 / −0,15 | 2,27 | 1,03 |
| Helms Klamm | 930 / 992 | 27,9 / 20,0 | 25,72 / 19,78 | +2,18 / +0,22 | 2,19 | 0,39 |
| Bree | 676 / 553 | 17,4 / 11,4 | 18,28 / 10,95 | −0,88 / +0,45 | 0,99 | 0,29 |
| Hobbingen | 553 / 542 | 13,7 / 11,3 | 15,20 / 10,79 | −1,50 / +0,51 | 1,58 | 1,38 |
| Graue Anfurten | 378 / 548 | 12,0 / 10,9 | 10,86 / 11,00 | +1,14 / −0,10 | 1,14 | 2,82 |
| Tharbad (nicht in TPS) | 750 / 718 | 17,8 / 17,6 | 20,55 / 14,28 | −2,75 / +3,32 | 4,31 | 4,03 |
| Fornost | 673 / 442 | 16,6 / 7,2 | 17,92 / 8,69 | −1,32 / −1,49 | 1,99 | 1,47 |
| Wetterspitze | 769 / 518 | 19,6 / 10,5 | 20,50 / 10,19 | −0,90 / +0,31 | 0,95 | 0,53 |
| Umbar | 1031 / 1655 | 31,2 / 28,5 | 29,94 / 33,24 | +1,26 / −4,74 | 4,91 | (Extrapolation) |
| Dol Amroth | 956 / 1233 | 28,0 / 25,2 | 26,99 / 24,68 | +1,01 / +0,52 | 1,14 | 2,32 |
| Rauros-Fälle | 1167 / 997 | 31,5 / 18,7 | 31,63 / 19,76 | −0,13 / −1,06 | 1,07 | 1,76 |
| Karrik | 1106 / 483 | 28,6 / 8,7 | 28,79 / 9,31 | −0,19 / −0,61 | 0,64 | 0,38 |
| Schwarzes Tor | 1327 / 1005 | 35,6 / 20,1 | 35,62 / 19,84 | −0,02 / +0,26 | 0,26 | 1,36 |
| Minas Morgul | 1332 / 1135 | 34,9 / 22,9 | 36,08 / 22,49 | −1,18 / +0,41 | 1,25 | 0,19 |
| Cair Andros | 1262 / 1096 | 33,0 / 20,7 | 34,24 / 21,73 | −1,24 / −1,03 | 1,61 | 0,80 |
| Pelargir | 1216 / 1267 | 33,2 / 26,0 | 33,54 / 25,24 | −0,34 / +0,76 | 0,83 | 1,88 |
| Carn Dûm (nur TPS) | 822 / 261 | 21,5 / 4,0 | – | – | – | 2,12 |
| Gundabad (nur TPS) | 1000 / 320 | 25,2 / 4,5 | 25,74 / 6,04 | – | 1,63 | 1,40 |

Die LOO-Werte am Kartenrand (Graue Anfurten, Umbar, Barad-dûr, Dol Amroth) sind Extrapolationen und unzuverlässig.

### 1.3 Gegenprüfung mit dem Maßstabsbalken

Der Balken „Scale, Miles 0 bis 300“ liegt bei Pixel x 262 bis 557: 295 Pixel für 300 Meilen, also 0,983 Pixel je Meile waagerecht. Mit der affinen Abbildung ergibt das **1 Einheit ≈ 40,9 Meilen ≈ 66 km waagerecht, 1 Block ≈ 66 m**.

Senkrecht ist Baynes gestreckt: Tolkiens Breitenangaben in den Anmerkungen (Hobbingen auf der Breite von Oxford, Minas Tirith auf der von Ravenna) ergeben etwa 508 Meilen, Baynes zeichnet dafür 600 Pixel (1,18 Pixel je Meile). Daraus folgt senkrecht 1 Einheit ≈ 41,3 Meilen. **Unsere Karte ist also in beiden Achsen nahezu gleich skaliert (rund 41 Meilen je Einheit)**, die Baynes-Streckung wird von der affinen Abbildung aufgefangen. Kanonische Distanzen zur Kontrolle: Hobbingen bis Bree bei Baynes 125 Meilen, bei uns 3,7 Einheiten ≈ 150 Meilen (passt). Edoras bis Minas Tirith bei Baynes etwa 260 Meilen waagerecht (Kanon: über 100 Leugen, rund 300 Meilen Ritt), bei uns 3,0 Einheiten ≈ 120 Meilen (passt nicht, siehe S1).

### 1.4 Lesegenauigkeit

- Ablesen: ±5 bis 10 Pixel (0,15 bis 0,25 Einheiten), bei Schriftzügen ohne Symbol bis ±20 Pixel (0,5 Einheiten).
- TPS innerhalb der Ankerhülle (etwa x 12 bis 40, y 4 bis 26): ±0,3 Einheiten. Außerhalb (Lindon, Forochel, Enedwaith-Küste, Andrast, Harad, Rhûn) ist es Extrapolation: ±1 bis 3 Einheiten. Dort sind nur Form und Topologie belastbar, nicht die genaue Zahl.

---

## 2 Abweichungen nach Kategorie

Schwere: **schwer** = über 0,6 Einheiten oder falsche Topologie (falsches Ufer, falsche Mündung, fehlende Halbinsel); **mittel** = 0,4 bis 0,6, fehlendes Gewässer oder fehlendes Gebiet ohne Topologiefehler, Formfehler; **leicht** = 0,25 bis 0,4 oder rein kosmetisch. Abweichungen unter 0,25 sind nicht aufgeführt. Die Spalte „Vorschlag“ verweist auf Abschnitt 4.

Wichtige Randbedingungen für jede Änderung:
- Der v5-Vertrauensbereich (Endraster Zeilen < 1700, Spalten < 2930, das heißt Entwurf y < 28,3 und x < 43,8) ist freigegeben. Jede Änderung dort heißt: v5 und v6 neu rechnen, Testregion Mindolluin vorher und nachher vergleichen.
- Westlich von x = 8,55 beginnt der Ozean-Einschub. Lindon darf nicht weiter nach Westen reichen als etwa x = 8,6.
- Einige Formen stehen nicht in der JSON, sondern fest in `hoehenmodell.py` (und `hoehenmodell_v5.py`): Mordor-Wall aus der Tönung `mordor` (Zeile 216), Pässe (Zeile 227), Schicksalsberg (Zeile 238), Emyn Muil `EMYN` (Zeile 267), Sümpfe `MARSH` (Zeile 280 bis 285).
- Gebaute oder begonnene Orte (Edoras, Minas Tirith, Helms Klamm-Gegend) werden nicht verschoben.

### 2.1 Systematische Verzerrungen (global, nicht lokal reparierbar)

| ID | Objekt | unser Wert | Baynes (affin) | Abweichung | Schwere | Vorschlag |
|---|---|---|---|---|---|---|
| S1 | Abstand Rohan/Anduin bis Gondor: Edoras bis Minas Tirith | 3,0 Einheiten | 7,0 Einheiten | Faktor 2,3 zu kurz. Ebenso Lothlórien bis Minas Tirith waagerecht 3,3 statt 6,5, Bruchtal bis Lothlórien waagerecht 4,3 statt 2,1 (zu lang). Unser Anduintal läuft zu steil nach Süden, Rohan ist gegen Gondor gestaucht. Kanon (Ritt der Rohirrim, über 100 Leugen) bestätigt Baynes | schwer | V-S1: keine Einzelverschiebung, Grundsatzentscheidung des Nutzers |
| S2 | Westliches Eriador: Hobbingen bis Graue Anfurten | 1,7 Einheiten | 4,3 Einheiten | Faktor 2,5 zu kurz. Turmberge, Fernhöhen und Weiße Höhen haben keinen Platz. Ursache ist der Ozean-Einschub bei x 8,55, der Lindon nach Osten drückt | schwer | V-S2: nur lokal mildern (Turmberge, Lindon-Küste bis 8,6) |
| S3 | Umbar und Harad: Breite von Umbar | y 28,5 | y 33,2 | 4,7 zu weit nördlich. Tolkiens Anmerkung (Umbar auf der Breite Zyperns, Minas Tirith Ravenna) ergibt sogar etwa y 35 | schwer | V-S3: optional, Harad (v6) ist noch nicht freigegeben |

### 2.2 Küste

| ID | Objekt | unser Wert | Baynes (TPS) | Abweichung | Schwere | Vorschlag |
|---|---|---|---|---|---|---|
| K1 | Eisbucht von Forochel, Nordküste | Bucht öffnet nach Westen zwischen y 3,1 und 7,6 (Punkte 3 bis 8), schneidet das nördliche Lindon und die Nordenden der Ered Luin ab | Nordküste Lindons bei y ≈ 1,5 bis 2,0, Bucht bei x 13,2 bis 15,1, y 1,8 bis 3,0, öffnet nach Norden | Topologie falsch, bis 4 Einheiten | schwer | V-K1 |
| K2 | Breite Lindons westlich der Ered Luin | Küste x 10,0 bis 10,3, Lindon 0,7 Einheiten breit | Küste x ≈ 7,6 bis 8,2 (TPS, unsicher), Lindon 2,5 bis 3 breit | 2 bis 2,5 | schwer | V-K1 (bis x 8,6 wegen Einschub) |
| K3 | Golf von Lhûn | `gulf` x 9,9 bis 12,5 | x 8,4 bis 12,0 | zu kurz um rund 1,5 (Mündung) | mittel | V-K1 (neues `gulf`) |
| K4 | Küste Minhiriath, Eryn Vorn, Gwathlo-Mündung | Punkte 15 bis 20: x 12,6 bis 17,5, y 16,3 bis 22,5, keine Halbinsel | Baranduin-Mündung (14,0 / 16,1), Kap von Eryn Vorn (14,6 / 17,2), Gwathlo-Trichter mit Lond Daer (18,1 / 19,5) | Küste 1 bis 2,6 zu weit südwestlich, Halbinsel und Trichter fehlen | schwer | V-K4 |
| K5 | Enedwaith-Westküste und Andrast | Küste läuft von (17,5 / 22,5) gerade nach (25 / 24,6), keine Halbinsel | Westküste nordsüdlich bei x ≈ 19,1 von y 20 bis 25, Isen-Mündung (19,1 / 21,3), Kap Andrast (19,9 / 25,6) | Topologie falsch (Halbinsel Andrast fehlt), 2 bis 3 | schwer | V-K4 |
| K6 | Tolfalas | (30,3 / 27,2), südlich unserer Küste im offenen Meer | Insel nahe Ethir bei etwa (30,0 bis 30,4 / 25,8 bis 26,4) | 0,8 bis 1,3 | schwer | V-P (Tolfalas) |
| K7 | Umbar | gerade Küste, Ort auf der Küstenlinie | lange Förde nach Südwesten, Stadt der Korsaren am inneren Ostende | Form | mittel | V-K7 |

### 2.3 Flüsse

| ID | Objekt | unser Wert | Baynes (TPS) | Abweichung | Schwere | Vorschlag |
|---|---|---|---|---|---|---|
| F1 | Baranduin, Unterlauf | ab Brücke nach Süden und Südwesten: (14,8 / 13) → (14,3 / 14,8) → Mündung (12,9 / 17,3) | ab Brücke nach Südosten bis Sarn-Furt (17,2 / 14,1), dann Südwest zur Mündung (14,0 / 16,1) | 2,7 bei der Sarn-Furt, Mündung 1,6 | schwer | V-F1 |
| F3 | Lhûn | (11,1 / 7,5) → (11,6 / 10,4) | Quelle bei (12,0 / 4,5), Lauf x ≈ 12,0 | 0,7 östlich, Quelle 3 weiter nördlich (unsicher, Extrapolation) | mittel | V-F3 |
| F4 | Gwathlo mit Tharbad | Beginn (22,5 / 14), Tharbad (17,8 / 17,6), Mündung (14,5 / 20,5) | Beginn am Schwanfleet (22,5 / 15,0), Tharbad (20,9 / 15,4), Trichter Richtung Südwest bis Lond Daer (18,1 / 19,5) | Tharbad 3,8, Mündung 3,6 | schwer | V-F4 |
| F5 | Glanduin | (22,6 / 18) → (18,2 / 19,2), erreicht den Gwathlo nicht (1,6 Abstand) und läge unterhalb von Tharbad | aus Hollin (25,9 / 14,2) nach Westen zum Schwanfleet (22,5 / 15,0), oberhalb Tharbad (Tolkiens Anmerkung auf der Karte) | Topologie falsch, 3 bis 4 | schwer | V-F5 |
| F6 | „Mitheithel“ | Fluss aus Bruchtal heißt bei uns Mitheithel, der westliche heißt Hoarwell | Hoarwell = Mitheithel (Weißquell), der Fluss aus Bruchtal ist der Bruinen (Lautwasser) | Benennung | mittel | V-F6 |
| F7 | Isen, Unterlauf | Südwest zur Mündung (22,6 / 23,7) | nach Westen zur Mündung (19,1 / 21,3) | 2,4 bis 3,5 | schwer | V-F7 |
| F8 | Adorn | fehlt | aus den Ered Nimrais (26,3 / 20,9) zum Isen (24,8 / 20,95) | fehlender Fluss | mittel | V-F8 |
| F9 | Limklar (Limlight) | fehlt | aus dem Fangorn-Nordrand (28,7 / 15,4) zum Anduin (29,95 / 15,3), Nordgrenze Rohans | fehlender Fluss | mittel | V-F8 |
| F10 | Anduin zwischen Limklar und Argonath | x 30,0 bis 30,5 bei y 15,3 bis 16,4 | x 30,9 bis 31,2 | 0,65 westlich | schwer | keiner (unter Lesegenauigkeit plus 0,4, nicht ändern; Orte am Fluss werden auf unsere Linie gesetzt) |
| F11 | Waldfluss | entspringt mitten im Düsterwald (31,2 / 10,4), Lauf y 10,4 bis 8,1 | entspringt im Grauen Gebirge, quert den Norden des Düsterwalds bei y 6,5 bis 7,5 zum Langen See | 2 bis 3, Quelle falsch | schwer | V-F11 |
| F12 | Celduin (Eilend) | gerade nach Südost bis (39,5 / 14,2) | über (37,9 / 10,9), Zusammenfluss mit Carnen (40,9 / 12,2), Mündung am Westende des verschobenen Meeres | 1,3 (Mitte), Mündung 3 bis 4 | schwer | V-F12 |
| F13 | Carnen (Rotwasser) | fehlt | aus den Eisenbergen (41,9 / 7,8) nach Süden zum Celduin (40,9 / 12,2), Tolkiens Anmerkung „Carnen is mentioned III 375“ | fehlender Fluss mit Topologie | schwer | V-F12 |
| F14 | Ringló | eigene Mündung östlich von Dol Amroth (29,9 / 25,4) | mündet in den Morthond nahe Edhellond (Kanon, Nachrichten aus Mittelerde) | Topologie | schwer | V-F14 |
| F15 | Celos | fehlt | Nebenfluss des Sirith, Tal Tumladen dazwischen (Tolkiens Anmerkung) | fehlender Fluss | mittel | V-F14 |
| F16 | Serni | fehlt | mündet bei Linhir mit dem Gilrain | fehlender Fluss | leicht | V-F14 |
| F17 | Lefnui | fehlt | westlichster Fluss Gondors, aus den Ered Nimrais zur Küste nördlich von Andrast (Tolkiens grüner Kreis) | fehlender Fluss | mittel | V-F7 |
| F18 | Weidenwinde | fließt von Westen (13,6 / 12,6) in den Baranduin | fließt aus den Hügelgräberhöhen nach Westen durch den Alten Wald und mündet von Osten in den Baranduin | Topologie (falsches Ufer) | schwer | V-F1 |
| F19 | Eilend, Oberlauf (Erebor → Thal → Langer See) | fehlt, Celduin beginnt erst am Südende des Sees | Fluss aus dem Erebor durch Thal in den See | fehlender Fluss | mittel | V-F12 |
| F20 | Nimrodel | fehlt (nur in `WAHRZEICHEN.md`) | Zufluss des Silberlaufs am Westrand Lóriens | fehlender Fluss | leicht | V-F8 |
| F21 | Entwasser, Mündung | (32,4 / 19,5) | Delta bei (31,4 / 19,4) | 1,0 (unsicher, Lesestelle Schriftzug) | mittel | keiner |
| F22 | Argonath neben der Flusslinie | Argonath (31,2 / 16,5), Anduin bei y 16,5 auf x 30,5 | Argonath am Fluss | 0,7 (interne Unstimmigkeit, nicht Baynes) | leicht | V-P (Argonath auf 30,6 / 16,5) |

### 2.4 Seen und Sümpfe

| ID | Objekt | unser Wert | Baynes (TPS) | Abweichung | Schwere | Vorschlag |
|---|---|---|---|---|---|---|
| L1 | Abendrotsee (Nenuial) mit Annúminas | Ellipse (15,9 / 7,2), 0,6 × 0,35, west-östlich | (14,1 / 7,4), lang nordsüdlich (etwa 0,3 × 0,7) | 2,2 westlich, Form | schwer | V-L1 |
| L2 | Núrnen | (41,7 / 27,9), südlich der Mordor-Tönung und der Südkette, also **außerhalb Mordors**; Gebiet `Núrn` ebenso | (43,3 / 24,9), 3,6 × 1,2, innerhalb Mordors nördlich des Südrandes | 3,4, Topologie | schwer | V-L2 |
| L3 | Meer von Rhûn | Ellipse (40,5 / 14,3), 3,4 × 2,0 | Mitte (45,7 bis 47,0 / 14,4 bis 14,9), etwa 6,7 × 3,7, Westbucht mit Celduin-Mündung | 5 bis 6,5 (Extrapolation, sicher ist: mindestens 4 östlich und doppelt so groß) | schwer | V-L3 |
| L4 | Schwanfleet-Sümpfe (`MARSH[2]` in `hoehenmodell.py:282`) | (15,2 bis 17,4 / 18,0 bis 20,0) | um den Zusammenfluss Glanduin/Mitheithel (22,5 / 15,0) | 6,5, Topologie | schwer | V-L4 |
| L5 | Totensümpfe (Tönung `marsh`) | Mitte (33,9 / 18,7), reicht bis y 17,5 nach Norden in die Emyn Muil | Mitte (34,2 / 19,2) | 0,6, Überlappung mit Emyn Muil | mittel | V-G6 |
| L6 | Mückenwassermoore | fehlen | zwischen Chetwald und Wetterspitze nördlich der Oststraße | fehlendes Gebiet | mittel | V-L6 |
| L7 | Nindalf (Fluttermark) | nur als `MARSH[1]` „Entwasser-Delta“, reicht teils aufs Ostufer | Westufer unterhalb Rauros | Lage teils falsches Ufer | leicht | keiner (Hinweis) |

### 2.5 Gebirge

| ID | Objekt | unser Wert | Baynes (TPS) | Abweichung | Schwere | Vorschlag |
|---|---|---|---|---|---|---|
| G1 | Ered Mithrin (Graues Gebirge) | y 3,0 bis 3,6 | y ≈ 4,1 bis 4,6 | 1,0 bis 1,2 nördlich (Extrapolation am Nordrand, ±0,6) | schwer | V-G1 (optional) |
| G2 | Eisenberge | Kette (38,6 / 5,8) → (42 / 6,2), Dáins Hallen (40,5 / 5,7) | (39,5 bis 44,3 / 7,3 bis 8,0) | 1,6 nördlich, zu kurz | schwer | V-G2 |
| G3 | Ered Nimrais, Westende | beginnt bei (23,4 / 22) | reicht über Druwaith Iaur bis Andrast (20,4 / 24,6) | 3 zu kurz | schwer | V-K4 |
| G4 | Ered Lithui und Barad-dûr | Kette bei y 19,7 bis 20,4, Barad-dûr 2,7 südlich davon frei in der Ebene | Kette bei y ≈ 20,8 bis 21,2, Barad-dûr auf einem Sporn der Ered Lithui (Kanon) | 1,0, Sporn fehlt | schwer | V-G4 |
| G5 | Mordor, Ostwall (Kette 15) | durchgehende Kette (43,4 / 22,2) → (42,2 / 26,4), schneidet durch die Lage des Núrnen | Mordor reicht bis x ≈ 46,5, Osten offen (nur Hügel im Südosten) | Topologie | schwer | V-L2 |
| G6 | Emyn Muil (`EMYN` in `hoehenmodell.py:267`) | (31,6 bis 34,5 / 15,4 bis 17,6), überlappt die Braunen Lande | (31,8 bis 34,4 / 16,6 bis 18,8), umschließt Nen Hithoel | 1,2 bis 1,5 nördlich | schwer | V-G6 |
| G7 | Düsterwaldgebirge | fehlt | Kette quer durch den Düsterwald (30,8 / 8,3) → (34,1 / 8,8) | fehlendes Gebirge | mittel | V-F11 |
| G8 | Wetterberge (Kette 11) | West-Ost (18,6 / 9,6) → (20,2 / 10,4) | Nord-Süd von der Wetterspitze nach Norden bis (19,1 / 8,9) | Richtung | mittel | V-G8 |
| G9 | Mordor, Nord-Süd-Ausdehnung | Schwarzes Tor bis Barad-dûr 2,5 | 1,7 | 0,8 zu lang (Folge von Ankerlagen, nur Hinweis) | mittel | keiner |

### 2.6 Wälder

Die Waldpolygone sind unbenannt, Nummern nach Reihenfolge in `forests` (0-basiert).

| ID | Objekt | unser Wert | Baynes (TPS) | Abweichung | Schwere | Vorschlag |
|---|---|---|---|---|---|---|
| W1 | Wald 7 (Eryn Vorn) | (11,5 bis 12,8 / 14,4 bis 16,2), nördlich der Baranduin-Mündung | auf dem Kap südlich der Mündung (14,0 bis 14,8 / 16,4 bis 18,0) | Topologie, 2 | schwer | V-W1 |
| W2 | Wald 3 (Alter Wald) | (13,6 bis 14,6 / 12,0 bis 13,4), **westlich** des Baranduin im Auenland | östlich des Baranduin hinter Bockland (15,1 bis 16,7 / 11,3 bis 12,3) | Topologie, 1,5 | schwer | V-F1 |
| W3 | Wald 4 (wohl Chetwald) | (16,0 bis 16,9 / 10,8 bis 11,6), **westlich** von Bree, die Oststraße läuft hindurch | Chetwald nordöstlich von Bree, nördlich der Straße | Topologie | schwer | V-W3 |
| W4 | Wald 0 (Düsterwald), Südostecke | (33,2 / 13,6) | (34,0 / 14,1) | 0,9 | mittel | keiner (Lesegenauigkeit am Waldrand) |
| W5 | Firienwald | fehlt | kleiner Wald um den Halifirien (Kanon, nicht auf Baynes) | fehlt | leicht | V-W5 |

### 2.7 Gebiete und Tönungen

| ID | Objekt | unser Wert | Baynes (TPS) | Abweichung | Schwere | Vorschlag |
|---|---|---|---|---|---|---|
| A1 | Braune Lande (`brown`) | Mitte (31,8 / 15,9) | Mitte (33,1 / 15,5) | 1,3 westlich | schwer | V-A1 |
| A2 | Dagorlad (`dagorlad`) | y 15,8 bis 19,6 | y ≈ 17,8 bis 19,6 | Nordrand 2 zu weit nördlich | mittel | V-A1 |
| A3 | Schlimmheide (Ort und Gebiet) | (29,6 / 4,8), Gebiet x 28,2 bis 31,0 an der Anduinquelle | (36,0 / 5,1) zwischen den Ostarmen der Ered Mithrin nördlich des Erebor | 6,4 | schwer | V-A3 |
| A4 | Eregion (Ort) und Hollin (Gebiet) | Ort (24,4 / 15,6), Gebiet y 14,2 bis 16,6 | Hollin nordwestlich bis westlich des Westtors, am Glanduin (24,6 bis 25,0 / 13,2 bis 14,7) | 1,0 bis 2,4 | schwer | V-A4 |
| A5 | Khand | Westrand x 43,8, überlappt Baynes-Mordor (bis 46,5) | Khand südöstlich Mordors, ab x ≈ 46,5 | 2,7 | mittel | V-L2 |
| A6 | Hügelgräberhöhen (Gebiet) | (15,0 bis 17,0 / 12,1 bis 13,7), vom neuen Baranduin-Lauf durchschnitten | östlich des Alten Waldes (16,5 bis 17,9 / 11,9 bis 13,2) | Topologie | schwer | V-F1 |
| A7 | Fehlende Gebiete | – | Wold, Westemnet, Ostemnet, Anórien, Druwaith Iaur, Pinnath Gelin, Lamedon, Belfalas, Andrast, Nordhöhen, Südhöhen, Abendrot-Hügel | fehlen | mittel | V-A7 |

### 2.8 Orte (`sites`)

| ID | Ort | unser Wert | Baynes (TPS bzw. Kanon) | Abweichung | Schwere | Vorschlag |
|---|---|---|---|---|---|---|
| P1 | Tharbad | (17,8 / 17,6) | (20,9 / 15,4) | 3,8 | schwer | V-F4 |
| P2 | Linhir | (27,0 / 24,7), westlich von Dol Amroth in Anfalas | an der Gilrain-Mündung in Lebennin (30,4 / 26,0), östlich von Dol Amroth | 3,6, falsche Seite | schwer | V-P |
| P3 | Dorwinion | (37,9 / 14,9) | Westufer des Meeres von Rhûn (42,2 / 14,1) | 4,3 | schwer | V-L3 |
| P4 | Turmberge (Emyn Beraid) | (12,8 / 9,9), nordöstlich der Anfurten | östlich der Anfurten zwischen Golf und Auenland (12,9 / 11,6) | 1,7 | schwer | V-P |
| P5 | Rabenberg | (36,9 / 6,3), 1,4 vom Erebor | Südsporn des Erebor über Thal | 1,3 | schwer | V-P |
| P6 | Thranduils Hallen | (33,4 / 8,0), 1 Einheit neben dem Waldfluss | am Waldfluss (33,6 / 7,4) | 0,9 | schwer | V-F11 |
| P7 | Dol Guldur | (31,3 / 12,8) | (30,7 / 14,1) LOO; Baynes: auf der Breite Lóriens | 1,4 | schwer | V-P |
| P8 | Fornost | (16,6 / 7,2), 4,2 nördlich von Bree | 2,3 nördlich von Bree (Kanon: rund 100 Meilen) | 1,5 | schwer | V-P |
| P9 | Rhosgobel | (31,0 / 11,6), 1,3 tief im Düsterwald | am Westsaum des Düsterwalds (Kanon) | 1,2 | schwer | V-P |
| P10 | Tom Bombadils Haus | (14,5 / 13,1), westlich des Baranduin | Ostrand des Alten Waldes am Fuß der Höhen | Topologie | schwer | V-F1 |
| P11 | Hügelgräber (Ort) | (15,7 / 12,4) | östlich des Alten Waldes | Topologie | schwer | V-F1 |
| P12 | Kap Forochel | (12,9 / 3,9) im Westbuchtende | Kap westlich der nach Norden offenen Bucht | Topologie | schwer | V-K1 |
| P13 | Annúminas | (15,3 / 7,7) | Südufer des verlegten Abendrotsees | 1,4 | schwer | V-L1 |
| P14 | Furt des Bruinen | (23,6 / 11,7), 1,3 von Bruchtal | 0,6 von Bruchtal (24,3 / 11,2) | 0,85 | schwer | V-P |
| P15 | Erebor, Thal, Esgaroth | Erebor 0,7 östlich und 1,1 nördlich von Esgaroth | Erebor genau nördlich von Esgaroth, 0,8 | 0,9 (LOO) | mittel | keiner (Erebor ist Stufe 1, nur Eilend-Oberlauf ergänzen) |
| P16 | Fischerlager am Meer von Rhûn | (43,4 / 15,6) | Folge von L3 | – | mittel | V-L3 |
| P17 | Carn Dûm | (21,5 / 4,0) | (20,3 / 2,2) LOO, Extrapolation | 0,8 bis 2,1 (unsicher) | mittel | keiner |
| P18 | Gundabad | (25,2 / 4,5) | 4,0 nördlich von Bruchtal statt 6,2 | 1,4 (LOO, unsicher) | mittel | keiner |
| P19 | Michelbinge | (13,2 / 11,0) | (13,15 / 10,65) | 0,36 | leicht | keiner |
| P20 | Trollhöhen | (22,4 / 10,7) | (22,7 / 10,7) | 0,33 | leicht | keiner |
| P21 | Emyn Arnen | (33,9 / 23,9) | Schriftzug (33,15 / 23,9) | 0,75, Schriftzug liegt neben den Hügeln | leicht | keiner |
| P22 | Furten des Isen | (25,2 / 20,4) | Pforte von Rohan (25,96 / 20,27) | 0,77, Schriftzug, nicht Furt | leicht | keiner |

### 2.9 Straßen

| ID | Objekt | unser Wert | Baynes | Abweichung | Schwere | Vorschlag |
|---|---|---|---|---|---|---|
| R1 | Harad-Straße | fehlt (Straße endet in Pelargir und Minas Morgul) | vom Kreuzweg in Ithilien südwärts über den Poros nach Harad | fehlt | mittel | V-R1 |
| R2 | Alte Waldstraße und Elbenpfad | eine Straße (28,5 / 9) → Thranduil → Esgaroth | Alte Waldstraße von der Alten Furt durch den Süden des Waldes, Elbenpfad weiter nördlich zu Thranduil | Lage, fehlende zweite Straße | mittel | V-F11 |

### 2.10 Zählung

| Kategorie | schwer | mittel | leicht |
|---|---|---|---|
| Systematisch (S) | 3 | 0 | 0 |
| Küste (K) | 5 | 2 | 0 |
| Flüsse (F) | 10 | 8 | 3 |
| Seen, Sümpfe (L) | 4 | 2 | 1 |
| Gebirge (G) | 6 | 3 | 0 |
| Wälder (W) | 3 | 1 | 1 |
| Gebiete (A) | 4 | 3 | 0 |
| Orte (P) | 14 | 4 | 4 |
| Straßen (R) | 0 | 2 | 0 |
| **Summe (83)** | **49** | **25** | **9** |

Die zehn größten Abweichungen: Schlimmheide 6,4 (A3), Schwanfleet-Sümpfe 6,5 (L4), Meer von Rhûn 5 bis 6,5 (L3), Umbar 4,7 (S3), Dorwinion 4,3 (P3), Tharbad 3,8 und Gwathlo (F4, P1), Linhir 3,6 auf der falschen Seite (P2), Núrnen außerhalb Mordors 3,4 (L2), Forochel-Bucht und Lindon (K1, K2), fehlende Halbinsel Andrast mit Isen-Mündung (K5, F7).

---

## 3 Fehlende Orte

Abgleich gegen `sites` (113 Einträge) und `WAHRZEICHEN.md`. Positionen über die TPS in unserem Rahmen, wo Baynes nichts zeigt nach Kanon relativ zu unseren Orten. Positionen am Baranduin, Gwathlo, Isen, an der Lindon-Küste und am Meer von Rhûn setzen die Vorschläge aus Abschnitt 4 voraus (Spalte „setzt voraus“). Stufe: 1 Wahrzeichen, 2 mittlerer Ort, 3 Landmarke oder kleine Siedlung. Bau: „eigen“ = eigene Testwelt, „Katalog“ = aus vorhandenen Elementen, „Landschaft“ = nur Gelände oder Bewuchs.

### 3.1 Auf der Baynes-Karte beschriftet, bei uns fehlend

| Name | Kanon (ein Satz) | x / y | Stufe | Bau | setzt voraus |
|---|---|---|---|---|---|
| Forlond | Nördlicher Elbenhafen am Golf von Lhûn in Forlindon. | 9,6 / 9,85 | 3 | Katalog (Hafen) | V-K1 |
| Harlond (Lindon) | Südlicher Elbenhafen am Golf von Lhûn in Harlindon (nicht der Harlond von Minas Tirith). | 10,4 / 12,2 | 3 | Katalog (Hafen) | V-K1 |
| Lond Daer | Verfallener númenórischer Hafen an der Gwathlo-Mündung. | 18,3 / 19,7 | 3 | Katalog (Ruine) | V-K4, V-F4 |
| Sarn-Furt | Steinfurt des Baranduin an der Südspitze des Auenlands, von Waldläufern bewacht. | 17,2 / 14,1 | 3 | Katalog (Furt mit Wachposten) | V-F1 |
| Brandyweinbrücke | Brücke der Steinbögen, Ostgrenze des Auenlands an der Oststraße. | 14,95 / 11,2 | 3 | eigen (Brücke) | V-F1 |
| Letzte Brücke | Dreibogige Steinbrücke der Oststraße über die Mitheithel. | 22,35 / 11,0 | 3 | eigen (Brücke) | – |
| Ettenöden | Ödes Hochland nördlich von Bruchtal, Heimat der Trolle. | 23,1 / 7,8 | 3 | Landschaft | – |
| Schwanfleet (Nîn-in-Eilph) | Großes Sumpfland am Zusammenfluss von Glanduin und Mitheithel. | 22,7 / 15,0 | 3 | Landschaft (Sumpf) | V-L4 |
| Alte Furt | Furt der Alten Waldstraße über den Anduin unterhalb des Karrik. | 28,6 / 9,3 | 3 | Katalog (Furt) | – |
| Feld von Celebrant | Schlachtfeld zwischen Silberlauf und Limklar, Eorls Ritt. | 29,6 / 15,0 | 3 | Katalog (Gedenkort) | V-F8 |
| Die Untiefen | Furten im Anduin zwischen Braunen Landen und Wold. | 30,15 / 15,7 | 3 | Landschaft | – |
| Sarn Gebir | Stromschnellen des Anduin oberhalb der Argonath. | 30,3 / 16,1 | 3 | Landschaft | – |
| Nindalf (Fluttermark) | Sumpfland am Westufer, wo das Entwasser in den Anduin mündet. | 32,0 / 19,6 | 3 | Landschaft (Sumpf) | – |
| Isenmündung (Carach Angren) | Befestigte Schlucht am Südausgang von Udûn. | 36,7 / 21,4 | 3 | eigen (mit Udûn) | – |
| Eothéod | Land der Vorfahren der Rohirrim an den Anduin-Quellen. | 27,0 / 5,6 | 3 | Landschaft | V-G1 |
| Framsburg | Hauptort der Éothéod zwischen den Quellflüssen des Anduin (grüne Anmerkung Tolkiens). | 27,8 / 5,3 | 3 | Katalog (Siedlung) | V-G1 |
| Mindolluin | Berg hinter Minas Tirith. | 31,65 / 22,05 | 3 | Landschaft (in Testwelt Minas Tirith) | – |
| Tumladen | Tal in Lossarnach zwischen Celos und Sirith (grüne Anmerkung Tolkiens). | 31,1 / 23,6 | 3 | Landschaft (Gehöfte) | V-F14 |
| Edhellond | Alter Elbenhafen an der Mündung von Morthond und Ringló bei Dol Amroth. | 27,5 / 25,2 | 2 | eigen | V-F14 |
| Kap Andrast | Südwestspitze der Halbinsel Andrast. | 19,9 / 25,5 | 3 | Landschaft | V-K4 |
| Furten des Poros | Übergang der Harad-Straße über den Poros, Schlachtort. | 35,0 / 26,6 | 3 | Katalog (Furt) | V-R1 |

Nur als Gebiet beschriftet (Abschnitt 4, V-A7): Wold, Westemnet, Ostemnet, Anórien, Druwaith Iaur, Pinnath Gelin, Lamedon, Belfalas, Andrast, Nordhöhen, Südhöhen, Abendrot-Hügel. Nur Beschriftung ohne Bau (Großräume, keine Einträge nötig): Forodwaith, Nördliche Öde, Arnor, Rhudaur, Angmar, Rhovanion (Wilderland), Haradwaith, Nah-Harad, Fern-Harad.

### 3.2 Kanon, nicht auf Baynes, bei uns fehlend

| Name | Kanon (ein Satz) | x / y | Stufe | Bau | setzt voraus |
|---|---|---|---|---|---|
| Bockenburger Fähre | Fähre über den Baranduin zwischen Stock und Bockland (Buch 1). | 15,05 / 11,6 | 3 | Katalog (Fähre, Steg) | V-F1 |
| Buckelstadt | Hauptort der Tuks mit den Großen Smials. | 13,6 / 11,65 | 3 | Katalog (Hobbitbauten) | – |
| Froschmoorstetten | Dorf an der Oststraße mit dem Wirtshaus Zum Schwimmenden Balken. | 14,45 / 11,35 | 3 | Katalog (Dorf) | – |
| Stock | Dorf am Rand der Bruchmark beim Fähranleger. | 14,9 / 11,9 | 3 | Katalog (Dorf) | V-F1 |
| Archet | Dorf des Bree-Lands am Rand des Chetwalds. | 17,8 / 11,05 | 3 | Katalog (Dorf) | V-W3 |
| Schlucht (Combe) | Dorf des Bree-Lands in einem Tal östlich von Bree. | 17,75 / 11,35 | 3 | Katalog (Dorf) | – |
| Stadel | Hobbitdorf des Bree-Lands am Südhang des Bree-Bergs. | 17,55 / 11,6 | 3 | Katalog (Hobbitbauten) | – |
| Mückenwassermoore | Sumpf zwischen Chetwald und Wetterspitze. | 18,9 / 10,35 | 3 | Landschaft (Sumpf) | V-L6 |
| Alter Mann Weide | Böser Baum an der Weidenwinde im Alten Wald (in `WAHRZEICHEN.md`, ohne Koordinate). | 16,0 / 12,5 | 3 | eigen (Baum, Easter Egg) | V-F1 |
| Berg Gram | Orkfeste im Norden des Nebelgebirges (in `WAHRZEICHEN.md`, ohne Koordinate). | 24,6 / 6,6 | 3 | Katalog (Orkfeste) | – |
| Steintrolle | Die drei versteinerten Trolle aus dem Hobbit, an der Trollhöhe (in `WAHRZEICHEN.md`, ohne Koordinate). | 22,6 / 10,6 | 3 | Katalog (Easter Egg) | – |
| Celebdil (Zirakzigil) | Silberzinne über Moria, Ort von Gandalfs Kampf mit dem Balrog. | 26,4 / 13,1 | 3 | Landschaft (Gipfel, Turm von Durin) | – |
| Fanuidhol | Wolkenkopf, dritter der Berge über dem Schattenbachtal. | 26,9 / 12,3 | 3 | Landschaft | – |
| Waldmenschen-Siedlung | Siedlung der Waldmenschen am Westsaum des Düsterwalds. | 29,5 / 11,2 | 3 | Katalog (Siedlung) | – |
| Tol Brandir | Felseninsel am Südende von Nen Hithoel über Rauros (in `WAHRZEICHEN.md`, ohne Koordinate). | 31,3 / 18,0 | 3 | Landschaft | – |
| Methedras | Südlichster Gipfel des Nebelgebirges über Isengart. | 26,2 / 18,8 | 3 | Landschaft | – |
| Dol Baran | Hügel südlich von Isengart, wo Pippin in den Palantír sah. | 26,7 / 19,9 | 3 | Landschaft | – |
| Wellinghall | Baumbarts Haus am Fuß des Methedras (in `WAHRZEICHEN.md`, ohne Koordinate). | 27,7 / 17,2 | 3 | eigen | – |
| Entthing (Derndingle) | Talkessel im Fangorn, Versammlungsort der Ents. | 28,0 / 16,6 | 3 | Landschaft | – |
| Pforte von Rohan | Lücke zwischen Nebelgebirge und Ered Nimrais. | 26,0 / 20,5 | 3 | Landschaft | – |
| Steinkarrental | Tal im Drúadan-Wald, durch das Ghân-buri-Ghân die Rohirrim führte. | 31,3 / 21,6 | 3 | Landschaft | – |
| Cormallen | Feld bei Henneth Annûn, Siegesfeier (in `WAHRZEICHEN.md`, ohne Koordinate). | 33,6 / 21,7 | 3 | eigen | – |
| Königskreuz | Kreuzweg in Ithilien mit dem Königsstandbild (in `WAHRZEICHEN.md`, ohne Koordinate). | 34,2 / 22,8 | 3 | eigen (Easter Egg) | – |
| Ethring | Furt über den Ringló, Weg der Grauen Schar. | 29,5 / 23,9 | 3 | Katalog (Dorf, Furt) | – |
| Lossoth-Lager | Winterlager der Schneemenschen an der Eisbucht von Forochel (Anhang A). | 14,2 / 3,3 | 3 | Katalog (Lager) | V-K1 |
| Wrack von Arveduis Schiff | Easter Egg in der Eisbucht, wo der letzte König von Arthedain unterging (Anhang A). | 14,2 / 2,4 | 3 | Katalog (Wrack) | V-K1 |

Geprüft und vorhanden (keine Ergänzung nötig): Erech, Dunharrow, Dwimorberg, Leuchtfeuer, Pelargir, Linhir (nur falsch platziert), Tolfalas, Calembel, Annúminas, Fornost, Wetterspitze (Amon Sûl), Hügelgräber, Bockland, Krickloch, Wasserau, Michelbinge, Schwertelfelder, Karrik, Beorns Haus, Rhosgobel, Rabenberg, Dáins Hallen, Cirith Ungol, Torech Ungol, Durthang, Udûn, Henneth Annûn, Cair Andros, Harlond (Minas Tirith), Emyn Arnen, Amon Hen, Amon Lhaw, Parth Galen, Argonath, Rauros, Furten des Isen, Trollhöhen, Hoher Pass, Goblinstadt, Adlerhorst, Spiegelsee, Cerin Amroth. Haudh-en-Elleth gehört zu Beleriand und entfällt.

### 3.3 Fertige JSON-Zeilen für `sites`

```json
{"n": "Forlond", "x": 9.6, "y": 9.85, "t": 3},
{"n": "Harlond (Lindon)", "x": 10.4, "y": 12.2, "t": 3},
{"n": "Lond Daer", "x": 18.3, "y": 19.7, "t": 3},
{"n": "Sarn-Furt", "x": 17.2, "y": 14.1, "t": 3},
{"n": "Brandyweinbrücke", "x": 14.95, "y": 11.2, "t": 3},
{"n": "Bockenburger Fähre", "x": 15.05, "y": 11.6, "t": 3},
{"n": "Buckelstadt", "x": 13.6, "y": 11.65, "t": 3},
{"n": "Froschmoorstetten", "x": 14.45, "y": 11.35, "t": 3},
{"n": "Stock", "x": 14.9, "y": 11.9, "t": 3},
{"n": "Archet", "x": 17.8, "y": 11.05, "t": 3},
{"n": "Schlucht", "x": 17.75, "y": 11.35, "t": 3},
{"n": "Stadel", "x": 17.55, "y": 11.6, "t": 3},
{"n": "Mückenwassermoore", "x": 18.9, "y": 10.35, "t": 3},
{"n": "Alter Mann Weide", "x": 16.0, "y": 12.5, "t": 3},
{"n": "Letzte Brücke", "x": 22.35, "y": 11.0, "t": 3},
{"n": "Ettenöden", "x": 23.1, "y": 7.8, "t": 3},
{"n": "Berg Gram", "x": 24.6, "y": 6.6, "t": 3},
{"n": "Steintrolle", "x": 22.6, "y": 10.6, "t": 3},
{"n": "Schwanfleet", "x": 22.7, "y": 15.0, "t": 3},
{"n": "Celebdil", "x": 26.4, "y": 13.1, "t": 3},
{"n": "Fanuidhol", "x": 26.9, "y": 12.3, "t": 3},
{"n": "Eothéod", "x": 27.0, "y": 5.6, "t": 3},
{"n": "Framsburg", "x": 27.8, "y": 5.3, "t": 3},
{"n": "Alte Furt", "x": 28.6, "y": 9.3, "t": 3},
{"n": "Waldmenschen-Siedlung", "x": 29.5, "y": 11.2, "t": 3},
{"n": "Feld von Celebrant", "x": 29.6, "y": 15.0, "t": 3},
{"n": "Die Untiefen", "x": 30.15, "y": 15.7, "t": 3},
{"n": "Sarn Gebir", "x": 30.3, "y": 16.1, "t": 3},
{"n": "Tol Brandir", "x": 31.3, "y": 18.0, "t": 3},
{"n": "Nindalf", "x": 32.0, "y": 19.6, "t": 3},
{"n": "Methedras", "x": 26.2, "y": 18.8, "t": 3},
{"n": "Dol Baran", "x": 26.7, "y": 19.9, "t": 3},
{"n": "Wellinghall", "x": 27.7, "y": 17.2, "t": 3},
{"n": "Entthing", "x": 28.0, "y": 16.6, "t": 3},
{"n": "Pforte von Rohan", "x": 26.0, "y": 20.5, "t": 3},
{"n": "Steinkarrental", "x": 31.3, "y": 21.6, "t": 3},
{"n": "Mindolluin", "x": 31.65, "y": 22.05, "t": 3},
{"n": "Cormallen", "x": 33.6, "y": 21.7, "t": 3},
{"n": "Königskreuz", "x": 34.2, "y": 22.8, "t": 3},
{"n": "Isenmündung", "x": 36.7, "y": 21.4, "t": 3},
{"n": "Tumladen", "x": 31.1, "y": 23.6, "t": 3},
{"n": "Ethring", "x": 29.5, "y": 23.9, "t": 3},
{"n": "Edhellond", "x": 27.5, "y": 25.2, "t": 2},
{"n": "Kap Andrast", "x": 19.9, "y": 25.5, "t": 3},
{"n": "Furten des Poros", "x": 35.0, "y": 26.6, "t": 3},
{"n": "Lossoth-Lager", "x": 14.2, "y": 3.3, "t": 3},
{"n": "Wrack von Arveduis Schiff", "x": 14.2, "y": 2.4, "t": 3}
```

Ergänzung für `sites_neu_beschreibung` (Auswahl, gleiche Form wie bestehend):

```json
"Lond Daer": "Verfallener númenórischer Hafen an der Gwathlo-Mündung.",
"Sarn-Furt": "Steinfurt des Baranduin an der Südspitze des Auenlands, von Waldläufern bewacht.",
"Schwanfleet": "Sumpfland Nîn-in-Eilph am Zusammenfluss von Glanduin und Mitheithel.",
"Framsburg": "Hauptort der Éothéod an den Quellen des Anduin.",
"Tumladen": "Tal in Lossarnach zwischen Celos und Sirith.",
"Edhellond": "Alter Elbenhafen an der Mündung von Morthond und Ringló.",
"Isenmündung": "Befestigte Schlucht Carach Angren am Südausgang von Udûn.",
"Wrack von Arveduis Schiff": "Easter Egg: Wrack in der Eisbucht von Forochel."
```

---

## 4 Änderungsvorschläge als JSON

Alle Snippets im Entwurfsrahmen, Dezimalpunkt. Indizes 0-basiert in der Reihenfolge der heutigen `karte_daten.json`. Ein anderer Agent kann sie ohne Rückfrage eintragen. Die Reihenfolge innerhalb eines Blocks ist wichtig (Flüsse und Küste müssen zueinander passen). Nach dem Eintragen: `erweitere_karte.py` prüfen (es erzeugt `karte_daten.json` aus `karte_daten_v5.json`, die Änderungen müssen deshalb in **`karte_daten_v5.json`** für den alten Bereich und in `erweitere_karte.py` für Rhûn und Harad gemacht werden, sonst überschreibt der nächste Lauf sie), dann v5, v6, Biome und Testregion neu rechnen.

### V-S1, V-S2, V-S3 (systematisch, nur nach Entscheidung des Nutzers)

Keine Einzelverschiebung. Wer Baynes-treue Proportionen will, muss Rohan, Gondor und Eriador gemeinsam neu legen; das betrifft Edoras und Minas Tirith (gebaut). Empfehlung: so lassen, als Spielwelt-Kompromiss dokumentieren. Für S3 (Harad, nicht freigegeben) wäre die Baynes-treue Lage `{"n": "Umbar", "x": 30.0, "y": 33.2, "t": 2}` mit entsprechend verschobener Küste und Harad; das ist eine eigene Aufgabe.

### V-K1 Lindon, Forochel, Golf von Lhûn

`coast` Index 0 bis 13 ersetzen durch (die Liste beginnt jetzt am Nordrand bei x 15,3, westlich davon ist Meer):

```json
[[15.3, -1], [15.2, 0.6], [15.1, 1.8], [14.6, 2.9], [13.8, 3.0], [13.3, 2.4], [12.8, 1.5], [11.6, 1.4], [10.4, 1.7], [9.4, 2.0], [8.8, 3.0], [8.6, 4.5], [8.6, 6.5], [8.6, 8.0], [8.8, 9.2], [8.7, 10.0], [8.7, 12.3], [9.2, 12.6], [9.6, 13.4], [10.4, 14.4]]
```

(Danach geht es unverändert mit Index 14 `[11.7, 15.3]` weiter, bzw. mit dem Block aus V-K4.) Achtung: Das Eisfeld `tints[ice]` beginnt bei (9.4, -1) und darf bleiben.

`gulf` ersetzen:

```json
[[8.6, 10.1], [9.9, 10.0], [11.0, 10.3], [12.4, 10.8], [12.5, 11.4], [11.0, 11.8], [9.9, 12.0], [8.6, 12.2]]
```

`chains` Index 0 (Ered Luin Nord) ersetzen:

```json
{"p": [[10.5, 2.4], [10.6, 4.5], [10.7, 6.5], [10.8, 8.2], [10.9, 9.7]]}
```

`sites`: `{"n": "Kap Forochel", "x": 12.6, "y": 1.9, "t": 3}`

### V-F3 Lhûn

```json
{"n": "Lhun", "w": 0.06, "p": [[12.0, 4.5], [12.2, 7.0], [12.1, 8.6], [11.8, 9.8], [11.6, 10.4]], "from": null, "to": null}
```

### V-L1 Abendrotsee, Annúminas, Fornost

`lakes` Index 0: `[14.1, 7.4, 0.3, 0.7]`

```json
{"n": "Annúminas", "x": 13.85, "y": 8.05, "t": 3},
{"n": "Fornost", "x": 16.9, "y": 8.6, "t": 2}
```

`roads` Index 1 (Grünweg Nord, mit V-F4): siehe V-F4.

### V-F1 Baranduin, Weidenwinde, Alter Wald, Hügelgräber

```json
{"n": "Baranduin", "w": 0.07, "p": [[14.15, 8.1], [14.4, 9.4], [14.8, 10.4], [14.95, 11.2], [15.2, 12.2], [16.0, 13.0], [16.9, 13.7], [17.2, 14.1], [16.6, 14.9], [15.6, 15.6], [14.6, 16.0], [14.0, 16.1]], "from": "Evendim", "to": null},
{"n": "Withywindle", "w": 0.04, "p": [[16.8, 12.5], [16.2, 12.5], [15.7, 12.55], [15.5, 12.5]], "from": null, "to": null}
```

`forests` Index 3 (Alter Wald): `{"p": [[15.6, 11.5], [16.6, 11.6], [16.8, 12.3], [16.0, 12.7], [15.6, 12.5]]}`

`areas` „Hügelgräber“: `{"n": "Hügelgräber", "p": [[16.5, 12.1], [17.6, 11.9], [17.9, 13.0], [16.9, 13.2]], "kind": "huegel", "amp": 26, "c": "#a9bd7c", "k": 0.4}`

`tints` „shire“ (Südviertel bis zur Sarn-Furt): `{"n": "shire", "p": [[13, 10.5], [15.0, 10.6], [15.2, 12.2], [16.6, 13.4], [17.0, 14.0], [15.6, 13.6], [13, 12]], "c": "#9fd16f"}`

```json
{"n": "Tom Bombadils Haus", "x": 16.6, "y": 12.3, "t": 3},
{"n": "Hügelgräber", "x": 17.1, "y": 12.6, "t": 3}
```

### V-W3 Chetwald, V-L6 Mückenwassermoore, V-G8 Wetterberge

`forests` Index 4: `{"p": [[17.6, 10.5], [18.4, 10.3], [18.5, 10.8], [17.7, 11.1]]}`

`chains` Index 11 (Wetterberge, nordsüdlich): `{"p": [[19.1, 8.6], [19.3, 9.6], [19.6, 10.4]]}`

Mückenwasser als Sumpf: in `hoehenmodell.py` (und `hoehenmodell_v5.py`) an `MARSH` anhängen: `[[18.6, 10.2], [19.2, 10.0], [19.3, 10.4], [18.7, 10.6]]`.

### V-K4 Küste Minhiriath bis Anfalas, Eryn Vorn, Andrast, Ered Nimrais West

`coast` Index 15 bis 24 (heute `[12.6,16.3]` bis `[25,24.6]`) ersetzen durch:

```json
[[12.6, 15.9], [13.4, 16.0], [14.0, 16.1], [14.1, 16.6], [14.6, 17.2], [14.3, 17.8], [14.9, 18.4], [15.8, 19.1], [16.7, 19.6], [17.6, 19.7], [18.1, 19.5], [18.6, 20.0], [19.0, 20.6], [19.1, 21.3], [19.2, 22.2], [19.1, 23.2], [19.3, 24.2], [19.6, 25.0], [19.9, 25.6], [20.6, 25.5], [21.5, 25.1], [22.4, 24.9], [23.4, 24.7], [24.4, 24.6], [25.0, 24.6]]
```

`forests` Index 7 (Eryn Vorn): `{"p": [[14.0, 16.5], [14.6, 17.0], [14.7, 17.6], [14.3, 18.0], [13.9, 17.2]]}`

`chains` Index 7 (Ered Nimrais) vorne verlängern:

```json
{"p": [[20.4, 24.6], [21.2, 23.4], [22.4, 22.4], [23.4, 22], [25.4, 21.6], [27.2, 21.1], [29, 21.4], [31, 21.9], [32.4, 22.1]]}
```

### V-F4 Gwathlo, Tharbad, Grünweg, V-F6 Namen, V-F5 Glanduin, V-L4 Schwanfleet

```json
{"n": "Hoarwell (Mitheithel)", "w": 0.05, "p": [[22.6, 6.5], [22.3, 10], [22.5, 14], [22.55, 15.05]], "from": null, "to": null},
{"n": "Bruinen (Lautwasser)", "w": 0.05, "p": [[24.5, 10.8], [23.3, 12], [22.5, 14]], "from": null, "to": null},
{"n": "Glanduin", "w": 0.05, "p": [[25.9, 14.2], [25.5, 14.55], [24.4, 14.8], [23.4, 15.0], [22.55, 15.05]], "from": null, "to": null},
{"n": "Gwathlo", "w": 0.07, "p": [[22.55, 15.05], [21.6, 15.1], [20.9, 15.4], [19.9, 16.2], [19.0, 17.2], [18.5, 18.4], [18.1, 19.5]], "from": null, "to": null}
```

(ersetzen die Einträge „Hoarwell“, „Mitheithel“, „Glanduin“, „Gwathlo“)

```json
{"n": "Tharbad", "x": 20.9, "y": 15.4, "t": 2},
{"n": "Eregion", "x": 24.6, "y": 14.7, "t": 3},
{"n": "Furt des Bruinen", "x": 23.9, "y": 11.2, "t": 3}
```

`roads` Index 1 (Grünweg Nord): `[[20.9, 15.4], [18.8, 13.6], [17.6, 12.2], [17.4, 11.4], [16.9, 8.6]]`
`roads` Index 11 (Grünweg Süd): `[[20.9, 15.4], [22.4, 16.8], [23.8, 18.4], [25.2, 20.4], [26.4, 19.3]]`

`areas` „Hollin“: `{"n": "Hollin", "p": [[23.4, 13.6], [25.7, 13.6], [25.9, 15.2], [23.6, 15.4]], "kind": "huegel", "amp": 14, "c": "#9fb270", "k": 0.35}`

`hoehenmodell.py:282` und `hoehenmodell_v5.py` (Schwanenfleet in `MARSH`): `[[21.8, 14.5], [23.4, 14.4], [23.8, 15.5], [22.0, 15.7]]`

### V-F7 Isen, Lefnui

```json
{"n": "Isen", "w": 0.06, "p": [[26.2, 19.3], [25.9, 20.2], [25.2, 20.4], [24.2, 20.8], [22.6, 21.0], [20.6, 21.2], [19.15, 21.3]], "from": null, "to": null},
{"n": "Lefnui", "w": 0.04, "p": [[21.9, 22.9], [22.2, 24.0], [22.4, 24.9]], "from": null, "to": null}
```

### V-F8 Adorn, Limklar, Nimrodel

```json
{"n": "Adorn", "w": 0.04, "p": [[26.3, 21.0], [25.5, 21.1], [24.75, 20.95]], "from": null, "to": null},
{"n": "Limklar", "w": 0.04, "p": [[28.7, 15.4], [29.3, 15.3], [29.95, 15.3]], "from": null, "to": null},
{"n": "Nimrodel", "w": 0.03, "p": [[26.7, 14.4], [27.4, 14.3], [28.0, 13.9]], "from": null, "to": null}
```

Achtung: Der Isen in V-F7 schneidet den Adorn bei (24,75 / 20,95) nicht genau, der Isen liegt dort bei y ≈ 20,9. Wer exakt verbinden will, setzt den letzten Adorn-Punkt auf `[24.6, 20.87]`.

### V-F11 Waldfluss, Thranduil, Düsterwaldgebirge, Elbenpfad, Alte Waldstraße

```json
{"n": "Waldfluss", "w": 0.05, "p": [[30.2, 4.4], [30.0, 5.2], [30.4, 6.3], [31.6, 6.9], [32.6, 7.2], [33.5, 7.5], [34.3, 7.7], [34.6, 7.8]], "from": null, "to": "Esgaroth-See"},
{"n": "Verwunschener Fluss", "w": 0.03, "p": [[31.6, 8.4], [31.4, 7.6], [31.5, 7.0]], "from": null, "to": null}
```

`chains` neu: `{"n": "Düsterwaldgebirge", "p": [[31.0, 8.6], [32.2, 8.9], [33.5, 9.2]]}`

`sites`: `{"n": "Thranduils Hallen", "x": 33.6, "y": 7.4, "t": 2}`

`roads` Index 3 (Elbenpfad): `[[28.6, 8.9], [30.4, 7.9], [32.2, 7.6], [33.6, 7.4], [34.6, 7.8]]`
`roads` neu (Alte Waldstraße): `[[28.6, 9.3], [30.4, 9.5], [32.4, 9.7], [34.1, 9.9]]`

### V-F12 und V-L3 Celduin, Carnen, Eilend-Oberlauf, Meer von Rhûn, Dorwinion (v6-Bereich, nicht freigegeben)

`lakes` Index 2: `[44.8, 14.8, 2.6, 1.5]`

```json
{"n": "Celduin", "w": 0.06, "p": [[35.0, 8.6], [36.5, 9.8], [37.9, 10.9], [39.5, 11.6], [40.9, 12.2], [42.0, 13.0], [42.6, 13.7], [42.9, 13.9]], "from": "Esgaroth-See", "to": "Meer von Rhun"},
{"n": "Carnen", "w": 0.05, "p": [[41.9, 7.8], [41.2, 10.1], [40.9, 12.2]], "from": null, "to": null},
{"n": "Eilend, Oberlauf", "w": 0.04, "p": [[35.6, 6.95], [35.7, 7.35], [35.4, 7.5], [35.1, 7.3]], "from": null, "to": "Esgaroth-See"},
{"n": "Ostzufluss (Cuiviénen)", "w": 0.05, "p": [[49.8, 13.1], [48.2, 13.5], [47.4, 14.0]], "from": "Cuiviénen", "to": "Meer von Rhun"}
```

```json
{"n": "Dorwinion", "x": 41.8, "y": 14.2, "t": 3},
{"n": "Fischerlager am Meer von Rhûn", "x": 42.9, "y": 16.0, "t": 3}
```

`roads` Index 12 ersetzen: `[[41.8, 14.2], [42.9, 16.0], [45.6, 16.8], [49.2, 17.0]]`

`areas` „Ostlinge-Steppe“: `{"n": "Ostlinge-Steppe", "p": [[44.6, 16.4], [49.0, 15.6], [50.0, 18.8], [45.2, 19.2]], "kind": "ebene", "amp": 0.7, "c": "#c9c58a", "k": 0.3}`

Achtung: Die Mündung des Celduin liegt jetzt in der Fläche des alten Sees (39,5 / 14,2), die dort zu Land wird. In `erweitere_karte.py` stehen Ostzufluss und Rhûn-Orte, dort ändern.

### V-G2 Eisenberge

`chains` Index 5: `{"p": [[39.6, 7.6], [41.0, 7.3], [42.6, 7.5], [44.2, 7.8]]}`

`sites`: `{"n": "Dáins Hallen", "x": 41.0, "y": 7.6, "t": 3}`

### V-G1 Ered Mithrin (optional, Extrapolation), V-A3 Schlimmheide

`chains` Index 3: `{"p": [[27.8, 4.3], [30, 4.1], [32, 4.3], [34, 4.4], [35.6, 4.1], [37.6, 4.2]]}`
Anduin Oberlauf, erster Punkt: `[28.0, 5.0]` statt `[28, 4.5]`.
Waldfluss beginnt dann bei `[30.2, 4.6]`.

```json
{"n": "Schlimmheide", "x": 36.0, "y": 5.1, "t": 3}
```

`areas` „Schlimmheide“: `{"n": "Schlimmheide", "p": [[34.8, 4.6], [37.2, 4.6], [37.3, 5.6], [34.9, 5.7]], "kind": "huegel", "amp": 20, "c": "#a39878", "k": 0.5}`

### V-L2 Mordor, Núrnen, Ostwall, Khand (v5-Bereich)

`tints` „mordor“ (bestimmt den Wall in `hoehenmodell.py:216`):

```json
{"n": "mordor", "p": [[34.7, 20.0], [38, 19.6], [41.6, 20.2], [44.5, 20.4], [46.4, 20.8], [46.8, 23.0], [46.4, 25.0], [45.4, 26.4], [42.2, 26.6], [38.6, 26.9], [35.4, 26.6], [34.6, 24.4]], "c": "#6b5a52"}
```

`lakes` Index 3 (Núrnen): `[43.3, 24.9, 1.8, 0.6]`

`chains` Index 15 (Ostwall) ersetzen durch Südost-Hügel: `{"p": [[46.4, 24.8], [45.4, 26.2], [42.2, 26.4]]}`

`areas` „Núrn“: `{"n": "Núrn", "p": [[40.9, 23.6], [45.4, 23.7], [45.8, 25.8], [40.6, 25.6]], "kind": "nur", "amp": 0, "c": "#b3b070", "k": 0.45}`

`areas` „Khand“: `{"n": "Khand", "p": [[46.9, 21.2], [48, 20.8], [52.0, 21.6], [52.8, 26.0], [48, 26.8], [46.6, 26.0]], "kind": "huegel", "amp": 24, "c": "#c9a96c", "k": 0.5}`

Hinweis: Der Mordor-Wall entsteht aus der Tönung, `amp` in `hoehenmodell.py:220` ist auf das Zentrum (39,0 / 23,2) bezogen. Bei der Erweiterung nach Osten dieses Zentrum auf etwa (40,5 / 23,2) setzen. Ein Teil der Khand-Hügel liegt im v6-Bereich (x ≥ 43,8).

### V-G4 Ered Lithui mit Sporn von Barad-dûr

`chains` Index 9:

```json
{"p": [[34.9, 20.0], [37.0, 19.9], [39.5, 20.3], [41.6, 20.7], [44.0, 20.9], [46.4, 21.0]]}
```

`chains` neu (Sporn): `{"n": "Sporn von Barad-dûr", "p": [[39.5, 20.3], [39.4, 21.4], [39.4, 22.2]]}`

### V-G6 Emyn Muil, Totensümpfe, V-A1 Braune Lande und Dagorlad

`hoehenmodell.py:267` `EMYN`: `[[31.8, 16.6], [34.2, 16.7], [34.5, 18.4], [32.8, 18.8], [31.6, 18.0]]`

```json
{"n": "marsh", "p": [[33.2, 18.8], [34.6, 18.6], [35.2, 19.3], [35.0, 19.9], [33.6, 19.9]], "c": "#86936a"},
{"n": "brown", "p": [[31.8, 14.8], [33.9, 14.9], [34.0, 16.4], [32.2, 16.6]], "c": "#b8a878"},
{"n": "dagorlad", "p": [[34.8, 17.8], [38.2, 17.8], [38.6, 19.4], [35.0, 19.6]], "c": "#b5a688"}
```

### V-F14 Ringló, Celos, Serni, Ciril, Linhir

```json
{"n": "Ringló", "w": 0.04, "p": [[29.4, 22.5], [29.6, 24.0], [28.9, 24.7], [28.1, 24.95], [27.7, 25.0]], "from": null, "to": null},
{"n": "Celos", "w": 0.03, "p": [[31.4, 22.4], [31.5, 23.6], [31.47, 25.0]], "from": null, "to": null},
{"n": "Serni", "w": 0.03, "p": [[31.0, 23.4], [30.9, 24.6], [30.7, 25.5]], "from": null, "to": null},
{"n": "Ciril", "w": 0.03, "p": [[28.2, 22.6], [28.6, 23.5], [29.55, 23.9]], "from": null, "to": null}
```

Celos endet auf dem Sirith (bei y 25,0 liegt der Sirith auf x ≈ 31,47), Ciril auf dem neuen Ringló.

### V-P Einzelne Orte

```json
{"n": "Linhir", "x": 30.6, "y": 25.8, "t": 3},
{"n": "Turmberge", "x": 12.9, "y": 11.6, "t": 3},
{"n": "Rabenberg", "x": 35.95, "y": 7.1, "t": 3},
{"n": "Dol Guldur", "x": 31.0, "y": 13.6, "t": 1},
{"n": "Rhosgobel", "x": 29.6, "y": 10.8, "t": 3},
{"n": "Tolfalas", "x": 30.0, "y": 26.4, "t": 3},
{"n": "Argonath", "x": 30.6, "y": 16.5, "t": 3}
```

Tolfalas ist bei uns kein Insel-Polygon, sondern ein Ort. Wenn es eine Insel sein soll, als `lakes`-artige Landform fehlt ein Datentyp; Vorschlag: bei der Küste einen kleinen Inselring analog zu `numenor` anlegen (`{"tolfalas": [[29.6, 26.1], [30.4, 25.9], [30.6, 26.5], [30.0, 26.8]]}`) und in `hoehenmodell.py` wie Númenor als Land setzen. Das ist eine Code-Änderung, keine reine Datenänderung.

### V-K7 Umbar-Förde (v6-Bereich)

`coast` zwischen `[31, 27.8]` und `[31.4, 29]` einfügen (Förde nach Südwesten, Stadt am Ostende):

```json
[31.0, 27.8], [30.6, 28.2], [31.2, 28.4], [30.7, 28.7], [31.4, 29.0]
```

`sites`: `{"n": "Umbar", "x": 31.25, "y": 28.5, "t": 2}` (am inneren Ende).

### V-A7 Fehlende Gebiete (ohne Relief, `kind` „nur“, nur Beschriftung und Biom)

```json
{"n": "Wold", "p": [[29.2, 15.9], [30.3, 15.8], [30.4, 17.0], [29.3, 17.2]], "kind": "huegel", "amp": 8, "c": "#bcd08a", "k": 0.35},
{"n": "Westemnet", "p": [[28.9, 18.0], [30.0, 17.8], [30.2, 19.4], [29.0, 19.4]], "kind": "nur", "amp": 0, "c": "#b6d684", "k": 0.3},
{"n": "Ostemnet", "p": [[30.3, 17.2], [31.4, 17.4], [31.6, 18.9], [30.4, 19.0]], "kind": "nur", "amp": 0, "c": "#b6d684", "k": 0.3},
{"n": "Anórien", "p": [[30.6, 20.4], [32.2, 20.3], [32.6, 21.8], [30.8, 21.6]], "kind": "nur", "amp": 0, "c": "#c3d884", "k": 0.3},
{"n": "Druwaith Iaur", "p": [[19.6, 21.6], [22.4, 21.3], [22.6, 22.6], [19.8, 23.2]], "kind": "huegel", "amp": 18, "c": "#a3a878", "k": 0.4},
{"n": "Andrast", "p": [[19.4, 23.4], [21.0, 23.2], [21.0, 25.2], [19.7, 25.4]], "kind": "huegel", "amp": 22, "c": "#a3a878", "k": 0.4},
{"n": "Pinnath Gelin", "p": [[24.6, 22.8], [26.4, 22.7], [26.6, 23.6], [24.8, 23.8]], "kind": "huegel", "amp": 20, "c": "#a9bd7c", "k": 0.4},
{"n": "Lamedon", "p": [[28.6, 22.3], [30.2, 22.3], [30.2, 23.2], [28.7, 23.3]], "kind": "huegel", "amp": 12, "c": "#b7d57e", "k": 0.35},
{"n": "Belfalas", "p": [[27.6, 24.2], [29.6, 24.3], [29.6, 25.3], [27.9, 25.2]], "kind": "nur", "amp": 0, "c": "#c9da8c", "k": 0.3},
{"n": "Nordhöhen", "p": [[16.2, 7.6], [18.0, 7.4], [18.2, 8.6], [16.4, 8.9]], "kind": "huegel", "amp": 20, "c": "#a9bd7c", "k": 0.4},
{"n": "Südhöhen", "p": [[17.8, 11.8], [19.2, 11.6], [19.3, 12.6], [17.9, 12.8]], "kind": "huegel", "amp": 16, "c": "#a9bd7c", "k": 0.4},
{"n": "Abendrot-Hügel", "p": [[13.3, 5.0], [15.0, 4.8], [15.1, 6.0], [13.4, 6.2]], "kind": "huegel", "amp": 18, "c": "#a9bd7c", "k": 0.4}
```

Die Nordhöhen liegen um das verlegte Fornost (16,9 / 8,6).

### V-W5 Firienwald

`forests` neu: `{"p": [[28.7, 20.2], [29.3, 20.2], [29.3, 20.7], [28.7, 20.7]]}`

### V-R1 Harad-Straße

`roads` neu: `[[34.2, 22.8], [34.6, 24.5], [35.0, 26.0], [35.0, 26.6], [35.4, 27.5], [36.0, 29.8]]` (schließt bei (36,0 / 29,8) an die v6-Straße nach Harad an).

---

## 5 Unsicherheiten

1. **Extrapolation am Rand**: Westlich von Mithlond (Lindon, Forochel), südwestlich von Isengart (Enedwaith, Andrast), südlich von Dol Amroth, östlich von Barad-dûr (Rhûn, Eisenberge, Núrnen-Ostteil) gibt es keine Anker. TPS und affine Abbildung unterscheiden sich dort um 1 bis 3 Einheiten (Beispiel Forlindon-Westküste: TPS x 7,6, affin x 4,2). Belastbar sind dort nur Topologie und Form (Halbinsel vorhanden, See innerhalb Mordors, Meer östlich), nicht die Zahl.
2. **Schriftzug statt Symbol**: Barad-dûr, Edoras, Dol Amroth, Lond Daer, Tolfalas, Emyn Arnen, Eregion, Dorwinion, Eisenberge und Thranduil (Woodelves) sind bei Baynes nur oder vor allem als Schriftzug lesbar. Der Schriftzug liegt oft 10 bis 30 Pixel neben dem Ort (0,25 bis 0,7 Einheiten).
3. **Nicht lesbar**: Der genaue Verlauf des Anduin zwischen Osgiliath und Pelargir, die Küste von Belfalas zwischen Dol Amroth und dem Ethir, die Mündungen von Morthond und Ringló, die Celos-Sirith-Gabel (nur Tolkiens Skizze unten im Bild) und die Linie der Entwasser-Mündung. Die Lage von Tolfalas (K6) ist deshalb ±0,5.
4. **Benennung**: „Woodelves“ wurde als Thranduils Hallen gelesen, „Mount Gundabad“ als Gipfel, die Grünmarkierungen Eothéod und Framsburg sind Pfeile auf Punkte, nicht Symbole. Die Lage von Celebdil und Fanuidhol ist Kanon-Schätzung, nicht Baynes.
5. **Ankerwahl beeinflusst lokale Werte**: Tharbad wurde aus der TPS genommen, weil es mit 4 Einheiten offensichtlich falsch liegt. Würde man auch Graue Anfurten, Umbar und Barad-dûr herausnehmen, verschieben sich die lokalen Werte in Lindon, Harad und Mordor um bis zu 1 Einheit.
6. **Baynes selbst** ist senkrecht gestreckt und zeichnet einiges nicht kanonisch (zum Beispiel das Meer von Rhûn als eckige Form). Wo Kanon und Baynes auseinandergehen, ist der Kanon in der Tabelle genannt (Linhir, Ringló, Rhosgobel, Fornost, Furt des Bruinen).
7. **Nicht geprüft**: `karte/mittelerde-karte.html`, `hoehenmodell_v5.py` im Einzelnen (die Zeilennummern beziehen sich auf `hoehenmodell.py`), ob `erweitere_karte.py` die Vorschläge überschreibt (es erzeugt `karte_daten.json` aus `karte_daten_v5.json`, deshalb dort eintragen). Kein Vorschlag wurde gerechnet oder im Höhenmodell ausprobiert.
8. **Arbeitsbilder** (entzerrte Baynes-Karte mit unseren Vektoren, nur zur Nachprüfung): `C:\Users\Goschi\AppData\Local\Temp\claude\s\507509769493\scratchpad\overlay.png` und `plain.png` (40 Pixel je Einheit). Sie liegen im temporären Ordner und können verschwinden.
