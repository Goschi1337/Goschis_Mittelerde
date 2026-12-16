"""Prueft auf abgeschnittene Baumkronen.
  py pruefe_baeume.py            Vorlagen: alle Arten/Varianten aus elemente.baum_varianten
  py pruefe_baeume.py WELTORDNER Weltstand: Holzstaemme (>= 4 hoch), deren hoechster Block kein Laub im Umkreis 2 hat
'abgeschnitten' = Stammgipfel ohne Laub in 5x5x5. Ausgenommen in den Vorlagen: dead, palm, bamboo (gewollt kahl).
Ursache (16.12.2026): Totholzbaeume ('dead') mit oak/birch/spruce_log wurden mit 2,5 % ueberall gesetzt und wirkten wie gekappte Kronen.
Im Weltstand sind Totholzbaeume nicht von Fehlern zu trennen: erwartet sind dort nur noch Eintraege im Duesterwald (Klasse 18)."""
import sys

HOLZ = lambda b: '_log' in b or '_wood' in b


def kahl_vorlage(t):
    ls = [p for p, b in t.items() if HOLZ(b)]
    mz = max(p[2] for p in ls)
    return not any('leaves' in t.get((x + a, y + c, z + d), '') for (x, y, z) in ls if z >= mz
                   for a in range(-2, 3) for c in range(-2, 3) for d in range(-2, 3))


def vorlagen():
    import elemente
    n = 0
    for art in elemente.ARTEN:
        if art in ('dead', 'palm', 'bamboo'): continue
        bad = [i for i, v in enumerate(elemente.baum_varianten(art)) if kahl_vorlage(v)]
        n += len(bad)
        if bad: print('%-10s kahl: %s' % (art, bad))
    print('Vorlagen mit kahlem Gipfel:', n)
    return n


def welt(pfad):
    import numpy as np
    from scipy import ndimage as ndi
    import pruefe_welt as P
    V, st, (ox, oz), _, _ = P.lade(pfad)
    log = np.array([n.endswith('_log') or n.endswith('_wood') for n, _ in st])[V]
    lea = np.array([n.endswith('leaves') for n, _ in st])[V]
    near = ndi.maximum_filter(lea.astype(np.uint8), size=5) > 0
    lab, _ = ndi.label(log)
    bad = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        ys, zs, xs = np.nonzero(lab[sl] == i)
        if len(ys) < 4 or ys.max() - ys.min() < 3: continue
        k = ys.argmax(); y, z, x = ys[k] + sl[0].start, zs[k] + sl[1].start, xs[k] + sl[2].start
        if not near[y, z, x]: bad.append((int(x + ox), int(y - 64), int(z + oz), st[V[y, z, x]][0]))
    print('Staemme mit kahlem Gipfel im Weltstand:', len(bad))
    for b in bad[:10]: print('  ', b)
    return len(bad)


if __name__ == '__main__':
    sys.exit(1 if (welt(sys.argv[1]) if len(sys.argv) > 1 else vorlagen()) else 0)
