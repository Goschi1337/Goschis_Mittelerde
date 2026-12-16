"""Tests fuer den Rahmen ort_minas_tirith.py (Schreibwaechter, Modul-Lader, Kollisionen). Aufruf: py test_mt_rahmen.py (oder pytest)."""
import math, sys, traceback, types
import mt_geom as G
from voxel import Vox
import ort_minas_tirith as M


def _gelaende_zelle():
    """Zelle in der Ringmauer 1 am Haupttor, 5 Bloecke ueber der Ebene: gehoert dem Gelaende."""
    r = G.RINGE[0]
    x = G.CX + int((r['radius'] - r['mauer_d'] / 2) * float(G.warp(0.0))); z = G.CZ + 20; y = G.BASE + 5
    assert G.owner(x, y, z) == 'gelaende'
    return x, y, z


def _parzelle(ring):
    p = next(q for q in G.PARZELLEN if q['ring'] == ring)
    c = sorted(G.zellen(p['poly']))
    x, z = c[len(c) // 2]
    return x, z, p['modul']


def test_fremde_zelle_wirft():
    ctx = M.Ctx()
    x, y, z = _gelaende_zelle()
    try:
        ctx.setb('ringe_1_3', x, y, z, 'stone')
    except M.ZustaendigkeitsFehler:
        assert (x, y, z) not in ctx.W
        return
    raise AssertionError('kein ZustaendigkeitsFehler')


def test_setze_fremd_ist_atomar():
    """setze prueft das ganze Bauteil vorher: ragt ein Block in fremde Zellen, wird gar nichts geschrieben."""
    ctx = M.Ctx()
    x, y, z = _gelaende_zelle()
    v = Vox()
    for k in range(20):
        v.set(-k, 0, 0, 'stone')                      # reicht von der Mauer nach innen in den Ring
    try:
        ctx.setze('ringe_1_3', v, x, z, ctx.boden(x, z))
    except M.ZustaendigkeitsFehler:
        assert ctx.W == {}
        return
    raise AssertionError('kein ZustaendigkeitsFehler')


def test_eigene_zelle_ok():
    ctx = M.Ctx()
    x, z, modul = _parzelle(1)
    y = ctx.boden(x, z) + 1
    ctx.setb(modul, x, y, z, 'stone')
    assert ctx.W[(x, y, z)] == 'stone'
    ctx.setb('gelaende', x, y - 1, z, 'polished_andesite')        # Boden der Plattform gehoert dem Gelaende
    assert ctx.W[(x, y - 1, z)] == 'polished_andesite'


def _dummy(modul, ring):
    def bau(ctx):
        x, z, _ = _parzelle(ring)
        v = Vox()
        for dx in range(3):
            for dy in range(3):
                v.set(dx, dy, -1, 'stone_bricks')          # Fundament im Boden: gehoert dem Gelaende, wird uebersprungen
                for dz in range(3):
                    v.set(dx, dy, dz, 'smooth_quartz')
        ctx.setze(modul, v, x - 1, z - 1, ctx.boden(x, z))
        ctx.setb(modul, x, ctx.boden(x, z) + 4, z, 'lantern[hanging=false]')
        return {'blocks': 28}
    return types.SimpleNamespace(bau=bau)


def test_doppelbelegung_null():
    for _ in range(2):                                    # zwei Laeufe: Ergebnis gleich, keine Kollision
        ctx = M.Ctx()
        erg = M.baue(ctx, [('ringe_1_3', _dummy('ringe_1_3', 1)), ('ringe_4_6', _dummy('ringe_4_6', 4))])
        assert ctx.kollisionen == [], ctx.kollisionen
        assert erg['ringe_1_3']['blocks'] == 28 and erg['ringe_4_6']['blocks'] == 28
        assert len([b for b in ctx.W.values() if b != 'air']) == 2 * 28


def test_ueberschreiben_wird_gemeldet():
    ctx = M.Ctx()
    m = _dummy('ringe_1_3', 1)
    m.bau(ctx)
    ctx2 = ctx
    x, z, _ = _parzelle(1)
    v = Vox(); v.set(0, 0, 0, 'stone')
    ctx2.setze('ringe_1_3', v, x, z, ctx.boden(x, z))
    assert ctx2.kollisionen, 'Ueberschreiben eines Bauteils nicht gemeldet'


def test_fehlendes_modul_uebersprungen():
    ctx = M.Ctx()
    mods = M.lade_module(['gibt_es_nicht_xyz'], ctx.log)
    assert mods == []
    assert any('gibt_es_nicht_xyz' in z for z in ctx.log)


def main():
    tests = [(k, v) for k, v in sorted(globals().items()) if k.startswith('test_') and callable(v)]
    fail = 0
    for name, fn in tests:
        try:
            fn(); print('PASS', name)
        except Exception:
            fail += 1; print('FAIL', name); traceback.print_exc(limit=3)
    print('%d von %d bestanden' % (len(tests) - fail, len(tests)))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
