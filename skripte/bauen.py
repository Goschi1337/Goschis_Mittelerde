#!/usr/bin/env python3
"""
Baut die Mittelerde-Welt Schritt fuer Schritt. Aufruf aus dem Ordner skripte/:

    python bauen.py hoehe                       Hoehenmodell (kompiliert hydro, schreibt out/)
    python bauen.py biome                       Biomkarte (schreibt biom/)
    python bauen.py region RX0 RZ0 RX1 RZ1 ORDNER   Regionen r.RX.RZ.mca nach ORDNER/region schreiben
    python bauen.py welt ORDNER SX SY SZ GX GZ GROESSE [NAME]   level.dat in ORDNER schreiben
    python bauen.py test ORDNER                 Testwelt (Regionen 71..72 x 42..43) mit level.dat
    python bauen.py baumgarten ORDNER           flache Testwelt mit allen Baumarten und Varianten
    python elemente.py VORSCHAUORDNER [ART ...] Kontaktbogen der Baumvarianten als PNG

Die Skripte lesen und schreiben immer neben sich (out/, biom/). Auf Windows wird hydro.exe verwendet.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def run(*cmd):
    print('>', ' '.join(str(c) for c in cmd), flush=True)
    subprocess.check_call([str(c) for c in cmd], cwd=HERE)


def hydro_bauen():
    exe = 'hydro.exe' if os.name == 'nt' else 'hydro'
    if not os.path.exists(os.path.join(HERE, exe)):
        run('gcc', '-O3', '-o', exe, 'hydro.c')


def main(a):
    if not a:
        print(__doc__); return 1
    py = sys.executable
    if a[0] == 'hoehe':
        hydro_bauen(); run(py, 'hoehenmodell.py')
    elif a[0] == 'biome':
        run(py, 'biome.py')
    elif a[0] == 'region' and len(a) == 6:
        run(py, 'erzeuge.py', a[1], a[2], a[3], a[4], os.path.join(a[5], 'region'))
    elif a[0] == 'welt' and len(a) >= 8:
        run(py, 'welt_anlegen.py', *a[1:])
    elif a[0] == 'test' and len(a) == 2:
        run(py, 'erzeuge.py', 71, 42, 72, 43, os.path.join(a[1], 'region'))
        run(py, 'welt_anlegen.py', a[1], 37000, 168, 22200, 37376, 22528, 3000, 'Mittelerde-Test')
    elif a[0] == 'baumgarten' and len(a) == 2:
        run(py, 'baumgarten.py', a[1])
        run(py, 'welt_anlegen.py', a[1], 30, 72, 30, 256, 256, 600, 'Baumgarten')
    else:
        print(__doc__); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
