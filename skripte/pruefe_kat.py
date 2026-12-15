"""Abnahmetest fuer Katalogelemente: (1) jede Tuer ist von beiden Seiten erreichbar, (2) nichts schwebt (Stuetzung, Zusammenhang).
Aufruf: python pruefe_kat.py [Namensteil]"""
import sys, glob, importlib
import katalog, begehbar
from voxel import teile
for m in sorted(glob.glob('kat_*.py')): importlib.import_module(m[:-3])

filt = sys.argv[1] if len(sys.argv) > 1 else ''
fehler = 0; n = 0
for e in katalog.KAT:
    if filt not in e['name']: continue
    for i in range(e['n']):
        v = katalog.erzeuge(e, i); n += 1
        meld = []
        if any('_door' in b and 'iron' not in b for b in v.b.values()):
            meld += begehbar.tuerpruefung(v)
        # Zusammenhang: alles muss mit dem Boden verbunden sein (18er-Nachbarschaft, ausser Wasser/Luft)
        fest = {p for p, b in v.b.items() if b != 'air'}
        ok = {p for p in fest if p[2] <= 0}; st = list(ok)
        nb = [(dx, dy, dz) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) if (dx, dy, dz) != (0, 0, 0) and abs(dx) + abs(dy) + abs(dz) <= 2]
        while st:
            x, y, z = st.pop()
            for d in nb:
                q = (x + d[0], y + d[1], z + d[2])
                if q in fest and q not in ok: ok.add(q); st.append(q)
        if fest - ok: meld.append(('schwebend', len(fest - ok)))
        if meld:
            fehler += 1; print(e['name'], i, meld[:3])
print('%d Varianten geprueft, %d mit Befund' % (n, fehler))
