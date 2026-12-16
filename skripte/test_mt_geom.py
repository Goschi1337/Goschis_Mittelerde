"""Tests fuer die Geometrievorgabe von Minas Tirith (mt_geom.py).
Aufruf: py test_mt_geom.py   (Rueckgabewert 0 = alle bestanden)
Der erste Lauf erzeugt den Cache out/mt_natur_*.npy aus erzeuge.py (etwa 25 Sekunden), danach schnell.
"""
import math, random, sys, traceback
import numpy as np


def _wdiff(a, b):
    d = abs(a - b) % (2 * math.pi)
    return min(d, 2 * math.pi - d)


def test_sieben_ringe_monoton():
    import mt_geom as G
    assert [r['idx'] for r in G.RINGE] == list(range(1, 8))
    for a in np.linspace(-math.pi, math.pi, 73):
        rad = [r['kontur'](float(a)) for r in G.RINGE]
        assert all(rad[i] > rad[i + 1] + 15 for i in range(6)), ('Radien fallen nicht nach innen', a, rad)
    ys = [r['plattform_y'] for r in G.RINGE]
    assert ys[0] == G.BASE
    for i in range(6):
        d = ys[i + 1] - ys[i]
        assert 10 <= d <= 24, ('Hoehendifferenz', i + 1, d)


def test_aussendurchmesser():
    import mt_geom as G
    k = G.RINGE[0]['kontur']
    for a in np.linspace(0, math.pi, 181):
        d = k(float(a)) + k(float(a) + math.pi)
        assert 410 <= d <= 455, ('Durchmesser Ring 1 (360 x 1,2)', a, d)


def test_tore_wechseln_seite():
    import mt_geom as G
    assert G.RINGE[0]['tor_winkel'] == 0.0           # Haupttor im Osten (Buch)
    for r0, r1 in zip(G.RINGE[:-1], G.RINGE[1:]):
        assert math.degrees(_wdiff(r0['tor_winkel'], r1['tor_winkel'])) >= 90, (r0['idx'], r1['idx'])


def test_zustaendigkeit_eindeutig():
    import mt_geom as G
    rnd = random.Random(1)
    n = 0
    for _ in range(20000):
        x = rnd.randint(G.CX - G.WIN, G.CX + G.WIN)
        z = rnd.randint(G.CZ - G.WIN, G.CZ + G.WIN)
        y = rnd.randint(-64, 319)
        o = G.owner(x, y, z)
        assert isinstance(o, str) and o in G.OWNERS, (x, y, z, o)
        assert o == G.owner(x, y, z)
        n += 1
    # ausserhalb des Fensters und der Bauhoehe: frei
    assert G.owner(G.CX + G.WIN + 1, 100, G.CZ) == 'frei'
    assert G.owner(G.CX, 320, G.CZ) == 'frei'
    # jedes Modul kommt vor
    seen = set()
    for _ in range(20000):
        x = rnd.randint(G.CX - G.WIN, G.CX + G.WIN); z = rnd.randint(G.CZ - G.WIN, G.CZ + G.WIN)
        seen.add(G.owner(x, G.ziel_hoehe(x, z) + 1, z))
    assert seen == set(G.OWNERS), seen


def test_grenzstreifen():
    import mt_geom as G
    gs = G.grenzstreifen()
    assert len(gs) > 10000
    for (x, z) in gs:
        o = G.owner(x, G.ziel_hoehe(x, z) + 1, z)
        assert o not in ('ringe_1_3', 'ringe_4_6'), (x, z, o)
    # Mauerbaender gehoeren dem Gelaende, in jeder Hoehe
    for r in G.RINGE:
        for a in np.linspace(-3.0, 3.0, 40):
            rr = r['kontur'](float(a)) - r['mauer_d'] / 2.0
            x = int(math.floor(G.CX + rr * math.cos(a))); z = int(math.floor(G.CZ + rr * math.sin(a)))
            if any(G.in_felsnase(x + dx, z + dz) or G.im_berg(x + dx, z + dz) for dx in (-3, 3) for dz in (-3, 3)):
                continue
            for y in (r['plattform_y'], r['plattform_y'] + 3, 250):
                assert G.owner(x, y, z) == 'gelaende', (r['idx'], a, y, G.owner(x, y, z))


def test_parzellen_ueberschneiden_nicht():
    import mt_geom as G
    assert 100 <= len(G.PARZELLEN) <= 250, len(G.PARZELLEN)
    gs = G.grenzstreifen()
    belegt = {}
    for p in G.PARZELLEN:
        c = G.zellen(p['poly'])
        assert len(c) >= 40, (p['id'], len(c))
        assert p['modul'] == ('ringe_1_3' if p['ring'] <= 3 else 'ringe_4_6')
        assert 0 <= p['front_weg'] < len(G.WEGE)
        for xz in c:
            assert xz not in belegt, ('Ueberschneidung', p['id'], belegt.get(xz))
            belegt[xz] = p['id']
        assert not (c & gs), ('Parzelle im Grenzstreifen', p['id'])
        for (x, z) in c:
            assert G.ring_von(x, z) == p['ring'], (p['id'], x, z)
            assert G.owner(x, G.ziel_hoehe(x, z) + 1, z) == p['modul'], (p['id'], x, z)
    # Mindestabstand 1: keine zwei Parzellen beruehren sich (auch nicht ueber Eck)
    for (x, z), i in belegt.items():
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                j = belegt.get((x + dx, z + dz))
                assert j is None or j == i, ('Abstand < 1', i, j)


def test_wahrzeichen_frei():
    import mt_geom as G
    assert set(G.WAHRZEICHEN) == {'zitadelle', 'turm', 'weisser_baum', 'thronsaal', 'heilung', 'wirtshaus', 'markt',
                                  'torhaus', 'kaserne', 'rath_dinen'}
    gs = G.grenzstreifen()
    parz = set().union(*[G.zellen(p['poly']) for p in G.PARZELLEN])
    for name, wz in G.WAHRZEICHEN.items():
        c = G.zellen(wz['footprint'])
        assert c, name
        assert not (c & parz), ('Wahrzeichen auf Parzelle', name)
        if name in ('zitadelle',):
            continue
        for (x, z) in c:
            assert G.owner(x, wz['y0'] + 1, z) == wz['modul'], (name, x, z, G.owner(x, wz['y0'] + 1, z))
        if name not in ('turm', 'thronsaal', 'weisser_baum', 'rath_dinen'):
            assert not (c & gs), ('Wahrzeichen im Grenzstreifen', name)


def test_heilung_im_ring_6():
    import mt_geom as G
    wz = G.WAHRZEICHEN['heilung']
    assert wz['modul'] == 'ringe_4_6' and wz['y0'] == G.RINGE[5]['plattform_y']
    for (x, z) in G.zellen(wz['footprint']):
        assert G.ring_von(x, z) == 6


def test_rath_dinen_hinter_ring_6():
    import mt_geom as G
    wz = G.WAHRZEICHEN['rath_dinen']
    assert wz['modul'] == 'zitadelle'
    r6 = G.RINGE[5]
    c = G.zellen(wz['footprint'])
    for (x, z) in c:
        assert x < G.CX, 'Rath Dinen liegt auf der Bergseite (Westen)'
        assert G.im_berg(x, z), 'Rath Dinen liegt hinter dem Fuss der Bergwand'
        assert G.ziel_hoehe(x, z) < r6['plattform_y']        # Pfad steigt von Fen Hollen hinab
        assert G.owner(x, G.ziel_hoehe(x, z) + 1, z) == 'zitadelle'
    # seitlich genau hinter Ring 6 (zwischen Ring 7 und Ring 6 am Fuss der Wand)
    ws = [z - G.CZ for (x, z) in c]
    assert min(abs(w) for w in ws) >= G.RINGE[6]['breite_am_fuss'] / 2 - 1
    assert max(abs(w) for w in ws) <= G.RINGE[5]['breite_am_fuss'] / 2 + 1
    # Fen Hollen am Fuss der Bergwand, davor Ring 6
    fu, fw = wz['fen_hollen']
    assert abs(fu - float(G.fuss_u(fw))) < 0.01
    assert G.ring_von(int(math.floor(G.CX + fu + 4)), int(math.floor(G.CZ + fw))) == 6


def test_d_form_bergwand():
    import mt_geom as G
    # jeder Ring stoesst hinten an die Bergwand, Rueckseite ist Fels (gelaende), vorn ist der Ring
    for r in G.RINGE:
        k = r['idx']
        assert r['breite_am_fuss'] > 0
        rand = 0
        for zz in range(G.CZ - G.WIN + 1, G.CZ + G.WIN):
            w = zz - G.CZ
            xf = int(math.floor(G.CX + float(G.fuss_u(w))))
            if G.ring_von(xf + 2, zz) == k and G.im_berg(xf - 1, zz):
                rand += 1
                assert G.owner(xf - 1, G.ziel_hoehe(xf - 1, zz) + 1, zz) in ('gelaende', 'umland', 'zitadelle')
                assert G.ziel_hoehe(xf - 1, zz) >= r['plattform_y'] + 20, ('Felswand zu niedrig', k, w)
        assert rand >= 5, ('Ring stoesst nicht an die Bergwand', k, rand)
    # Rueckseite der Stadt (Westen) ist Berg, nicht Ring
    assert G.ring_von(G.CX - 60, G.CZ) == 0 and G.im_berg(G.CX - 60, G.CZ)
    assert G.owner(G.CX - 60, 200, G.CZ) == 'gelaende'
    # Bergwand bis etwa Y 300, fast doppelt so hoch wie die Stadt ueber BASE
    Z = G.ZIEL()
    assert 285 <= Z.max() <= 300, Z.max()
    assert Z.max() - G.BASE >= 1.8 * (G.RINGE[6]['plattform_y'] - G.BASE)
    assert set(G.BERGWAND['material']) >= {'andesite', 'stone', 'tuff', 'deepslate'} and G.BERGWAND['modul'] == 'gelaende'
    # Tore, Rampen und Hauptstrasse bleiben mindestens 6 Bloecke vor der Wand
    for (u, w) in G.WEGE[0]:
        x, z = int(math.floor(G.CX + u)), int(math.floor(G.CZ + w))
        assert not any(G.im_berg(x + dx, z + dz) for dx in (-6, 0, 6) for dz in (-6, 0, 6)) or G.ring_von(x, z) == 7, (u, w)


def test_laternen_raster():
    import mt_geom as G
    L = list(G.LATERNEN_RASTER)
    assert len(L) > 100
    pts = np.array([(l['x'] + 0.5 - G.CX, l['z'] + 0.5 - G.CZ) for l in L])
    parz = set().union(*[G.zellen(p['poly']) for p in G.PARZELLEN])
    for l in L:
        assert (l['x'], l['z']) not in parz
        assert l['modul'] in G.OWNERS and l['y'] == G.ziel_hoehe(l['x'], l['z'])
        assert l['art'] in ('strasse', 'rampe', 'tunnel', 'platz', 'zufahrt', 'fels')
    def naechste(u, w):
        return float(np.min(np.hypot(pts[:, 0] - u, pts[:, 1] - w)))
    # jede Stelle eines Weges hoechstens 6,5 Bloecke von einer Laterne (Abstand entlang des Weges <= 10)
    for wi, pl in enumerate(G.WEGE):
        for (a, b) in zip(pl[:-1], pl[1:]):
            for t in np.linspace(0, 1, 4):
                u, w = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                assert naechste(u, w) <= 6.5, (G.WEGE_INFO[wi]['name'], u, w, naechste(u, w))
    # Plaetze: begehbare Zellen hoechstens 7,5 Bloecke, die Baum-Insel hoechstens 12 (Blocklicht dort >= 3, Mobs
    # spawnen in 1.21 nur bei Blocklicht 0)
    insel = G.zellen(G.WAHRZEICHEN['weisser_baum']['footprint'])
    for p in G.PLAETZE:
        for (x, z) in G.zellen(p['poly']):
            assert naechste(x + 0.5 - G.CX, z + 0.5 - G.CZ) <= (12 if (x, z) in insel else 7.5), (p['name'], x, z)
    arten = {l['art'] for l in L}
    assert {'tunnel', 'rampe', 'platz', 'strasse'} <= arten, arten
    assert all(w['laternen_abstand'] <= 10 for w in G.WEGE_INFO)


def test_felsnase_und_tunnel():
    import mt_geom as G
    F = G.FELSNASE
    assert F['achse_winkel'] == 0.0 and F['tunnel_ring'] == [2, 3, 4, 5, 6]
    assert F['hoehe'] == G.RINGE[6]['plattform_y']
    # Ring 1 wird nicht geteilt, Ring 2 bis 6 schon (Tunnel), die Rampen beruehren die Felsnase nicht
    def gasse(k):
        rho = G.RINGE[k]['radius'] + 3 if k < 7 else 0
        return int(G.CX + rho * G.warp(0.0)), G.CZ
    assert not G.in_felsnase(*gasse(1))
    for k in range(2, 7):
        assert G.in_felsnase(*gasse(k)), k
    for r in G.RINGE[1:]:
        rp = r['rampe']
        for t in np.linspace(0, 1, 30):
            a = rp['winkel_von'] + (rp['winkel_bis'] - rp['winkel_von']) * t
            rho = rp['rho_innen'] + 3
            x = G.CX + rho * math.cos(a) * G.warp(a); z = G.CZ + rho * math.sin(a) * G.warp(a)
            assert not G.in_felsnase(int(x), int(z)), (r['idx'], a)


def test_hauptstrasse_steigung():
    import mt_geom as G
    pts = G.WEGE[0]
    hs = [G.ziel_hoehe(int(math.floor(G.CX + u)), int(math.floor(G.CZ + w))) for (u, w) in pts]
    assert hs[0] <= G.BASE + 1 and hs[-1] == G.RINGE[6]['plattform_y']
    for (p0, p1, h0, h1) in zip(pts[:-1], pts[1:], hs[:-1], hs[1:]):
        dist = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        assert abs(h1 - h0) <= max(1, dist * 0.55) + 1, (p0, p1, h0, h1)


def test_ziel_hoehe():
    import mt_geom as G
    nat = G.natur()
    n = 2 * G.WIN + 1
    Z = G.ZIEL()
    # Fensterrand: unveraendertes Gelaende (keine Naht zur Welt)
    for i in range(n):
        for (zi, xi) in ((0, i), (n - 1, i), (i, 0), (i, n - 1)):
            assert Z[zi, xi] == nat[zi, xi], (zi, xi, Z[zi, xi], nat[zi, xi])
    # Plattformen eben
    for p in G.PARZELLEN:
        for (x, z) in G.zellen(p['poly']):
            assert G.ziel_hoehe(x, z) == G.RINGE[p['ring'] - 1]['plattform_y'], p['id']
    assert G.ziel_hoehe(G.CX + 10, G.CZ + 30) == G.RINGE[6]['plattform_y']
    # ausserhalb der Stadt keine Stufe ueber 3 Bloecke (weicher Rand)
    out = np.array([[G.ring_von(G.CX - G.WIN + xi, G.CZ - G.WIN + zi) == 0 and not G.im_berg(G.CX - G.WIN + xi, G.CZ - G.WIN + zi, flanke=True)
                     for xi in range(0, n, 3)] for zi in range(0, n, 3)])
    Zs = Z[::3, ::3].astype(int)
    d = np.maximum(np.abs(np.diff(Zs, axis=0))[:, :-1], np.abs(np.diff(Zs, axis=1))[:-1, :])
    m = out[:-1, :-1] & out[1:, :-1] & out[:-1, 1:]
    stufe = d[m].max()
    nstufe = np.abs(np.diff(nat[::3, ::3].astype(int), axis=0)).max()
    assert stufe <= max(9, nstufe), stufe     # 3 Bloecke Abstand, also hoechstens 3 je Block oder wie das Naturgelaende


def test_turmspitze_hoehe():
    import mt_geom as G
    assert G.BASE + G.GESAMTHOEHE <= 300
    assert G.WAHRZEICHEN['turm']['spitze_y'] == G.BASE + G.GESAMTHOEHE
    assert G.RINGE[6]['plattform_y'] + G.RINGE[6]['mauer_h'] < 192, 'Ring 7 samt Mauer unter den Wolken'


def test_regionen_decken_fenster():
    import mt_geom as G
    need = {((G.CX + dx) >> 9, (G.CZ + dz) >> 9) for dx in (-G.WIN, G.WIN) for dz in (-G.WIN, G.WIN)}
    assert need <= set(G.REGIONEN), (need, G.REGIONEN)


def main():
    tests = [(k, v) for k, v in sorted(globals().items()) if k.startswith('test_') and callable(v)]
    fail = 0
    for name, fn in tests:
        try:
            fn()
            print('PASS', name)
        except Exception:
            fail += 1
            print('FAIL', name)
            traceback.print_exc(limit=3)
    print('%d von %d bestanden' % (len(tests) - fail, len(tests)))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
