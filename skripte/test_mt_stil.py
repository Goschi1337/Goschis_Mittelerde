"""Tests fuer den Stilbaukasten Minas Tirith (mt_stil.py). Aufruf: py test_mt_stil.py (oder pytest)."""
import collections
import mt_stil as S
from voxel import teile
import begehbar

HAEUSER = [(5, 5, 1, 1), (7, 6, 2, 2), (9, 8, 3, 3), (11, 9, 2, 4), (6, 9, 3, 5), (13, 10, 4, 6), (8, 7, 2, 7), (10, 12, 3, 8)]


def _haeuser():
    return [S.haus(b, t, g, s) for b, t, g, s in HAEUSER]


def _teile():
    return {
        'fassade': S.fassade(11, 14, 1), 'pfeiler': S.pfeiler(7), 'fensterbogen': S.fensterbogen(), 'balkon': S.balkon(5),
        'erker': S.erker(), 'dach_giebel': S.dach_giebel(9, 7), 'dach_giebel_y': S.dach_giebel(6, 10), 'dach_walm': S.dach_walm(9, 7),
        'dach_walm_q': S.dach_walm(6, 6), 'tuermchen_k': S.tuermchen(10, True), 'tuermchen_z': S.tuermchen(8, False), 'zinne': S.zinne(10),
        'banner_w': S.banner('weiss'), 'banner_s': S.banner('silber'), 'laterne': S.laterne_pfosten(),
    }


def test_palette_deterministisch():
    for art in S.ARTEN:
        a = [S.palette(x, y, z, art) for x, y, z in ((0, 100, 0), (-37, 140, 912), (5012, 80, -3))]
        b = [S.palette(x, y, z, art) for x, y, z in ((0, 100, 0), (-37, 140, 912), (5012, 80, -3))]
        assert a == b, art


def test_palette_stetig():
    for art in S.ARTEN:
        for y0 in (S.Y_FUSS, (S.Y_FUSS + S.Y_KRONE) // 2, S.Y_KRONE):
            wechsel = paare = 0
            for x in range(300, 330):
                for y in range(y0, y0 + 12):
                    for z in range(-40, -10):
                        b = S.palette(x, y, z, art)
                        for q in ((x + 1, y, z), (x, y + 1, z), (x, y, z + 1)):
                            paare += 1; wechsel += S.palette(*q, art) != b
            anteil = wechsel / paare
            assert anteil < .25, (art, y0, anteil)


def test_palette_verwittert_unten():
    def grau(y):
        n = sum(S.palette(x, y, z, 'mauer') in ('stone_bricks', 'andesite', 'cracked_stone_bricks', 'polished_andesite') for x in range(0, 60) for z in range(0, 60))
        return n / 3600
    assert grau(S.Y_FUSS) > grau(S.Y_KRONE) + .2, (grau(S.Y_FUSS), grau(S.Y_KRONE))


def test_palette_vielfalt():
    for art in ('mauer', 'haus', 'boden', 'dach'):
        arten = {S.palette(x, y, z, art) for x in range(0, 80, 3) for y in range(S.Y_FUSS, S.Y_KRONE, 7) for z in range(0, 80, 3)}
        assert len(arten) >= 2 if art == 'dach' else len(arten) >= 4, (art, arten)


def test_haus_begehbar():
    for (b, t, g, s), v in zip(HAEUSER, _haeuser()):
        seen, start = begehbar.begehbar(v)
        innen = [(x, y, z) for (x, y, z) in seen if 1 <= x <= b - 2 and 1 <= y <= t - 2 and z == 0]
        assert start and len(innen) >= 3, ((b, t, g, s), len(innen))
        assert begehbar.tuerpruefung(v) == [], ((b, t, g, s), begehbar.tuerpruefung(v))


def test_haus_tuer_ebenerdig_und_frei():
    for (b, t, g, s), v in zip(HAEUSER, _haeuser()):
        tueren = [(x, y, z) for (x, y, z), blk in v.b.items() if teile(blk)[0].endswith('_door') and teile(blk)[1].get('half') == 'lower']
        assert len(tueren) == 1, (b, t, g, s, tueren)
        x, y, z = tueren[0]
        assert z == 0 and y == t - 1
        for dy in (1, 2):                                  # zwei Bloecke vor der Tuer: keine Stufe auf Tuerhoehe
            for dz in (0, 1):
                assert begehbar.frei(v.b.get((x, y + dy, dz))), (b, t, g, s, dy, dz, v.b.get((x, y + dy, dz)))
        for dz in (0, 1):
            assert begehbar.frei(v.b.get((x, y - 1, dz)))


def test_haus_einrichtung():
    for (b, t, g, s), v in zip(HAEUSER, _haeuser()):
        namen = collections.Counter(teile(blk)[0] for (x, y, z), blk in v.b.items() if 1 <= x <= b - 2 and 1 <= y <= t - 2 and 0 <= z <= 5)
        assert any(n.endswith('_bed') for n in namen) or namen['dark_oak_pressure_plate'], (b, t, g, s)
        assert namen['lantern'] >= 1, (b, t, g, s)


def test_haeuser_verschieden():
    formen = {frozenset(p for p, blk in v.b.items() if blk != 'air') for v in _haeuser()}
    assert len(formen) == len(HAEUSER)
    v = _haeuser()
    assert sum(any(teile(b)[0] == 'lightning_rod' for b in h.b.values()) for h in v) >= 2      # Tuermchen oder Firstspitzen


def _dach_teile():
    t = _teile()
    return [t[k] for k in ('dach_giebel', 'dach_giebel_y', 'dach_walm', 'dach_walm_q', 'tuermchen_k', 'erker')] + _haeuser()


def _stufen(v):
    for (x, y, z), blk in v.b.items():
        n, p = teile(blk)
        if n.endswith('_stairs') and p.get('half') == 'bottom' and any(k in n for k in ('copper', 'deepslate')):
            yield (x, y, z), p['facing']


VEC = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}


def test_dach_massiv():
    for v in _dach_teile():
        for (x, y, z), f in _stufen(v):
            dx, dy = VEC[f]
            nb = v.b.get((x + dx, y + dy, z))
            assert nb and nb != 'air', ('L-Luecke hinter Dachstufe', (x, y, z), f)
    for v in (S.dach_giebel(9, 7), S.dach_walm(9, 7), S.dach_giebel(6, 10)):
        top = {}
        for (x, y, z), blk in v.b.items():
            top[(x, y)] = max(top.get((x, y), -9), z)
        for (x, y), zt in top.items():
            if 0 <= x and 0 <= y and (x, y, 0) in v.b:         # Grundflaeche: Querschnitt ohne Hohlraum
                for z in range(0, zt):
                    assert v.b.get((x, y, z), 'air') != 'air', ('Hohlraum', x, y, z)


def test_treppenrichtung():
    t = _teile()
    for v in [t[k] for k in ('dach_giebel', 'dach_giebel_y', 'dach_walm', 'dach_walm_q', 'tuermchen_k', 'erker')]:
        top = {}
        for (x, y, z), blk in v.b.items():
            if blk != 'air' and any(k in blk for k in ('copper', 'deepslate')) or 'lightning_rod' in blk:
                top[(x, y)] = max(top.get((x, y), -99), z)
        for (x, y, z), f in _stufen(v):
            dx, dy = VEC[f]
            vor = top.get((x + dx, y + dy)); hinter = top.get((x - dx, y - dy))
            assert vor is not None and vor >= z, ('Stufe steigt nicht zum First', (x, y, z), f, vor)
            assert hinter is None or hinter <= z, ('Stufe steigt vom First weg', (x, y, z), f, hinter)
    for v in _haeuser():                                   # im Haus kann ein Tuermchen hinter der Stufe aufragen: nur die Steigrichtung pruefen
        for (x, y, z), f in _stufen(v):
            dx, dy = VEC[f]
            assert any(v.b.get((x + dx, y + dy, zz), 'air') != 'air' for zz in (z, z + 1)), ('Stufe steigt ins Leere', (x, y, z), f)


def test_nur_erlaubte_blocks():
    for name, v in list(_teile().items()) + [('haus%d' % i, h) for i, h in enumerate(_haeuser())]:
        fremd = {teile(b)[0] for b in v.b.values()} - S.ERLAUBT
        assert not fremd, (name, fremd)
        m = S.pruefe_blocks(v.b)
        assert m == [], (name, m[:5])


def test_pruefe_blocks_schlaegt_an():
    m = S.pruefe_blocks({(0, 0, 0): 'oak_planks', (1, 0, 0): 'glass_pane[east=true,north=true,south=false,west=false]',
                         (2, 0, 1): 'lantern[hanging=false]', (2, 0, 0): 'smooth_stone_slab[type=bottom]', (3, 0, 0): '@haus',
                         (4, 0, 0): 'diorite_wall[east=low,north=low,south=none,west=none,up=false]', (5, 0, 3): 'lantern[hanging=true]'})
    assert len(m) == 6, m


def _zusammenhang(v):
    fest = {p for p, b in v.b.items() if b != 'air'}
    zmin = min(p[2] for p in fest)
    start = [p for p in fest if p[2] <= max(zmin, -1)]
    ok = set(start); st = list(start)
    while st:
        x, y, z = st.pop()
        for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
            if q in fest and q not in ok: ok.add(q); st.append(q)
    return fest - ok


def test_nichts_schwebt():
    t = _teile()
    for name, v in [(k, t[k]) for k in ('pfeiler', 'tuermchen_k', 'tuermchen_z', 'zinne', 'laterne', 'fassade', 'banner_w')] + [('haus%d' % i, h) for i, h in enumerate(_haeuser())]:
        lose = _zusammenhang(v)
        assert not lose, (name, sorted(lose)[:5])


def test_eine_laternenvariante():
    a, b = S.laterne_pfosten(), S.laterne_pfosten()
    assert a.b == b.b
    hang = [(p, blk) for p, blk in a.b.items() if blk.startswith('lantern')]
    assert len(hang) == 1 and 'hanging=true' in hang[0][1]
    (x, y, z), _ = hang[0]
    assert teile(a.b[(x, y, z + 1)])[0].endswith('_fence')


if __name__ == '__main__':
    import sys, traceback
    fehl = 0
    for k, f in list(globals().items()):
        if k.startswith('test_') and callable(f):
            try:
                f(); print('PASS', k)
            except Exception as e:
                fehl += 1; print('FAIL', k, repr(e)[:400])
    print('Fehler:', fehl)
    sys.exit(1 if fehl else 0)
