# Goschis Mittelerde

Komplette Mittelerde-Welt für Minecraft 1.21.1 (Fabric-Server), 50.000 × 30.000 Blöcke, per Computer als vorgenerierte Regionsdateien erzeugt. Alle Festlegungen, der Stand und die nächsten Schritte stehen in `CLAUDE.md`. Der bisherige Verlauf steht in `docs/verlauf.md`.

## Einrichten

1. Python 3 und gcc installieren (unter Windows zum Beispiel MSYS2/MinGW für `gcc`).
2. `pip install -r requirements.txt`
3. Eingabedaten erzeugen: im Ordner `skripte/` `python bauen.py hoehe` und danach `python bauen.py biome`. Das schreibt `skripte/out/` und `skripte/biom/` (beides nicht im Repository).

## Testwelt bauen

Im Ordner `skripte/`:

    python bauen.py test C:\Pfad\Mittelerde-Test3

Der entstandene Ordner wird in den Server kopiert, in `server.properties` wird `level-name` auf den Ordnernamen gesetzt.

## Struktur

- `skripte/`: Erzeugung (`hoehenmodell.py`, `biome.py`, `erzeuge.py`, `welt_anlegen.py`, `bauen.py`), Eingabe `karte_daten.json`
- `karte/mittelerde-karte.html`: Kartenentwurf mit 96 Orten
- `docs/verlauf.md`: Verlauf der bisherigen Phasen
