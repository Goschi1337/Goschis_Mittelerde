"""Elementgarten: flache Testwelt mit allen Elementen der Bibliothek.
Jede Kategorie ist ein Streifen, jedes Element eine Reihe, jede Variante eine Spalte. Vor jeder Reihe steht ein Schild mit dem Namen.
Aufruf: python elementgarten.py Ausgabeordner [Kategorie ...]   (schreibt region/*.mca, level.dat-Aufruf siehe unten, Index als Markdown)"""
import os, sys, glob, importlib, collections
import numpy as np
import erzeuge as E
import katalog
from voxel import Vox

Y = 70           # Oberflaeche; Vox-z = 0 liegt bei Y + 1
LUECKE = 8       # Abstand zwischen Varianten
ZEILE = 10       # Abstand zwischen Reihen
START_X, START_Z = 40, 40
BREITE_MAX = 900  # Reihen werden nicht breiter als das (danach zweite Reihe)

def flache_welt_klasse():
    E.DECK[250] = E.GRASS_B; E.FILL[250] = E.DIRT; E.GRASSDECK[250] = True

def sauberer_name(n):
    return n

def schild_zeilen(name, n):
    worte = name.replace('(', '').replace(')', '').split()
    zeilen, akt = [], ''
    for w in worte:
        if len(akt) + len(w) + (1 if akt else 0) <= 15: akt = (akt + ' ' + w).strip()
        else:
            if akt: zeilen.append(akt)
            akt = w[:15]
    if akt: zeilen.append(akt)
    zeilen = zeilen[:3]
    zeilen.append('%d Varianten' % n)
    return zeilen

def plane(kategorien):
    """Legt alle Elemente aus. Liefert Liste von Platzierungen und den Index."""
    platz = []; z = START_Z
    index = collections.OrderedDict()
    for kat in katalog.KATEGORIEN:
        if kategorien and kat not in kategorien: continue
        z += 20           # Abstand vor der Kategorie
        index[kat] = {'z': z, 'elemente': []}
        for e in [e for e in katalog.KAT if e['kat'] == kat]:
            vars_ = [katalog.erzeuge(e, i) for i in range(e['n'])]
            zeilen = []; akt = []; breite = 0
            for i, v in enumerate(vars_):
                x0, y0, z0, x1, y1, z1 = v.grenzen()
                w, d = x1 - x0 + 1, y1 - y0 + 1
                if akt and breite + w > BREITE_MAX:
                    zeilen.append(akt); akt = []; breite = 0
                akt.append((i, v, x0, y0, w, d)); breite += w + LUECKE
            if akt: zeilen.append(akt)
            eintrag = {'name': e['name'], 'n': e['n'], 'orte': []}
            for zl in zeilen:
                tiefe = max(d for (_, _, _, _, _, d) in zl)
                x = START_X + 14
                for (i, v, x0, y0, w, d) in zl:
                    ox, oy = x - x0, z - y0
                    platz.append((v, ox, oy))
                    eintrag['orte'].append((i, x + w // 2, z + d // 2))
                    x += w + LUECKE
                z += tiefe + ZEILE
            # Schild am Reihenanfang
            s = Vox(); s.schild(0, 0, 0, schild_zeilen(e['name'], e['n']), stehend_drehung=4)
            s.b[(0, 0, -1)] = 'oak_log[axis=y]'
            platz.append((s, START_X + 6, eintrag['orte'][0][2]))
            index[kat]['elemente'].append(eintrag)
    return platz, index

def verteile(platz):
    """Platzierungen in Chunk-Buckets {(abs_cx, abs_cz): ([(x,y,z,block)], [(x,y,z,zeilen)])} umrechnen."""
    ec = collections.defaultdict(lambda: ([], []))
    maxx = maxz = 0
    for (v, ox, oy) in platz:
        for (x, y, z), b in v.b.items():
            wx, wz, wy = x + ox, y + oy, Y + 1 + z
            ec[(wx >> 4, wz >> 4)][0].append((wx, wy, wz, b))
            maxx = max(maxx, wx); maxz = max(maxz, wz)
        for (x, y, z, zl) in v.be:
            wx, wz, wy = x + ox, y + oy, Y + 1 + z
            ec[(wx >> 4, wz >> 4)][1].append((wx, wy, wz, zl))
    return dict(ec), maxx, maxz

def flache_arrays(ec):
    n = E.NREG
    bx, bz = np.meshgrid(np.arange(n) - E.MARG + 0.5, np.arange(n) - E.MARG + 0.5)
    z = np.zeros((n, n))
    A = dict(S=np.full((n, n), Y, np.int32), cls=np.full((n, n), 250, np.int32), bio=np.zeros((n, n), np.int32),
             wl=np.full((n, n), -999, np.int32), wlev=np.zeros((n, n), np.int8), ft=np.full((n, n), -999, np.int32),
             lava=np.zeros((n, n), bool), slope=z.copy(), bx=bx, bz=bz, fr=z.copy(), fb=z.copy(), lk=z.copy(), tb=z.copy() + .2,
             rf=z.copy(), sf=z.copy(), wnear=np.full((n, n), -999, np.int32), soil=np.ones((n, n), bool))
    A['elem_chunks'] = ec
    return A

def main(out, kategorien):
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kat_*.py'))):
        importlib.import_module(os.path.basename(f)[:-3])
    flache_welt_klasse()
    platz, index = plane(kategorien)
    ec, maxx, maxz = verteile(platz)
    A = flache_arrays(ec)
    rmx, rmz = maxx // 512, maxz // 512
    os.makedirs(os.path.join(out, 'region'), exist_ok=True)
    for rz in range(rmz + 1):
        for rx in range(rmx + 1):
            chunks = {(cx, cz): E.build_chunk(A, cx, cz, rx, rz, 0) for cz in range(32) for cx in range(32)}
            E.write_region(os.path.join(out, 'region', 'r.%d.%d.mca' % (rx, rz)), chunks)
            print('Region', rx, rz, flush=True)
    # Index
    zl = ['# Elementgarten: Index', '',
          'Oberflaeche Y %d, die Elemente stehen auf Y %d. Jede Reihe ist ein Element, jede Spalte eine Variante (0 bis n minus 1, von Westen nach Osten). ' % (Y, Y + 1) +
          'Vor jeder Reihe steht ein Schild mit dem Namen. Teleport: `/tp @s X 90 Z` (Koordinaten aus der Tabelle, Mitte der Variante).', '']
    for kat, d in index.items():
        zl += ['## %s' % kat, '', '| Element | Varianten | Variante 0: X / Z | Teleport |', '|---|---|---|---|']
        for e in d['elemente']:
            i0, x, z = e['orte'][0]
            zl.append('| %s | %d | %d / %d | `/tp @s %d 100 %d` |' % (e['name'], e['n'], x, z, x, z))
        zl.append('')
    open(os.path.join(out, 'INDEX.md'), 'w').write('\n'.join(zl))
    s = [(x, z) for d in index.values() for e in d['elemente'] for (_, x, z) in e['orte']]
    print('Elemente:', sum(len(d['elemente']) for d in index.values()), ' Varianten:', len(s), ' Ausdehnung x', maxx, ' z', maxz)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
