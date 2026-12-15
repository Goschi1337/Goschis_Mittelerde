import sys, importlib, traceback, glob, os
import katalog
for m in sorted(glob.glob('kat_*.py')): importlib.import_module(m[:-3])
bad = 0; tot = 0
for e in katalog.KAT:
    for i in range(e['n']):
        try:
            v = katalog.erzeuge(e, i)
            if not v.b: print('LEER', e['name'], i); bad += 1
            else:
                x0, y0, z0, x1, y1, z1 = v.grenzen(); tot += 1
                if i == 0: print('%-26s %-34s %4d Bloecke  %3dx%3dx%3d' % (e['kat'][:26], e['name'][:34], len(v.b), x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1))
        except Exception:
            bad += 1; print('FEHLER', e['name'], i); traceback.print_exc(limit=2)
print(tot, 'Varianten ok,', bad, 'Fehler')
