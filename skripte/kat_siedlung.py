"""Elemente: Dorfer und Siedlungen, zusammengesetzt aus Einzelbauten, Wegen und Landschaftselementen."""
import math

from katalog import elem, rnd, uni, wahl, platziere, palisade, baum_vox, rand_scheibe
from voxel import stairs, slab


def strasse(v, x0, x1, y, breite=3, mat=('dirt_path', 'dirt_path', 'coarse_dirt')):
    for x in range(x0, x1 + 1):
        for dy in range(-(breite // 2), breite // 2 + 1):
            v.set(x, y + dy, -1, wahl(v, list(mat)))


def baeume(v, n, x0, y0, x1, y1, arten=('oak', 'birch', 'beech')):
    """Setzt Baeume nur dorthin, wo sie keinen bestehenden Block ueberschreiben (Leitern, Stege, Waende bleiben heil)."""
    from begehbar import frei
    for _ in range(n):
        t = baum_vox(wahl(v, list(arten)), rnd(v, 0, 15))
        for _versuch in range(25):
            ox, oy = rnd(v, x0, x1), rnd(v, y0, y1)
            if all((b2 == 'air' or v.b.get((p[0] + ox, p[1] + oy, p[2])) is None or frei(v.b.get((p[0] + ox, p[1] + oy, p[2]))))
                   for p, b2 in t.b.items() if p[2] >= 0):
                v.einfuegen(t, ox, oy, 0); break


@elem('Siedlungen', 'Hobbingen (Auenlanddorf)', 3)
def hobbingen(v, i):
    strasse(v, -40, 40, 0, 3)
    xs = [-34, -20, -6, 8, 22, 34]
    for k, x in enumerate(xs):
        platziere(v, 'Hobbitbau (Smial)', (k + i) % 6, x, -17, 0)
    for k, x in enumerate([-30, -14, 4, 20]):
        platziere(v, 'Auenland-Haus (Ziegel und Reet)', (k + i) % 6, x, 14, 2)
    platziere(v, 'Wassermuehle', i, 44, -4, 3) if False else None
    platziere(v, 'Tuempel', i, -24, 24, 0)
    platziere(v, 'Obstwiese', i, 14, 34, 0)
    platziere(v, 'Brunnen', i, 0, 4, 0)
    platziere(v, 'Getreidefeld', i, 36, 22, 0)
    baeume(v, 14, -44, -34, 44, 40)
    for x in range(-40, 41, 8): v.set(x, 2, 0, 'oak_fence'); v.set(x, 2, 1, 'lantern[hanging=false]') if x % 16 == 0 else None


@elem('Siedlungen', 'Bree (Strassendorf mit Hecke)', 3)
def bree(v, i):
    strasse(v, -45, 45, 0, 5, ('cobblestone', 'gravel', 'dirt_path', 'cobblestone'))
    for k, x in enumerate([-35, -22, -8, 8, 22, 36]):
        platziere(v, 'Bree-Haus (Fachwerk)', (k + i) % 6, x, -12, 0)
    for k, x in enumerate([-30, -14, 14, 30]):
        platziere(v, 'Bree-Haus (Fachwerk)', (k + 3 + i) % 6, x, 12, 2)
    platziere(v, 'Wirtshaus (Gasthof)', i, 0, 14, 2)
    platziere(v, 'Schmiede', i, -42, 12, 2) if False else platziere(v, 'Schmiede', i, 40, 12, 2)
    platziere(v, 'Brunnen', i, -6, 0, 0)
    for x in range(-50, 51):
        y = -26 if True else 0
        for yy in (-26, 28):
            v.set(x, yy, 0, 'oak_leaves[distance=1,persistent=true]'); v.set(x, yy, 1, 'oak_leaves[distance=1,persistent=true]') if x % 3 else None
            v.set(x, yy, -1, 'grass_block')
    for y in range(-26, 29):
        for xx in (-50, 50):
            v.set(xx, y, 0, 'oak_leaves[distance=1,persistent=true]'); v.set(xx, y, 1, 'oak_leaves[distance=1,persistent=true]') if y % 3 else None
    for x in (-50, 50):
        for y in range(-2, 3): v.set(x, y, 0, 'air'); v.set(x, y, 1, 'air')
    for x in (-52, -48, 48, 52):
        for z in range(3): v.set(x, -3, z, 'dark_oak_log[axis=y]'); v.set(x, 3, z, 'dark_oak_log[axis=y]')
    baeume(v, 8, -48, -24, 48, 26, ('oak', 'beech'))


@elem('Siedlungen', 'Rohan-Dorf (Palisade und Langhaeuser)', 3)
def rohan(v, i):
    palisade(v, -38, -28, 38, 28, 4, tore=[(0, 28), (0, -28), (-38, 0), (38, 0)])
    for x in range(-37, 38):
        for y in range(-27, 28):
            if v.r.random() < .2: v.set(x, y, -1, wahl(v, ['coarse_dirt', 'dirt_path', 'grass_block']))
    platziere(v, 'Rohirrim-Langhaus', i, 0, -8, 0)
    platziere(v, 'Rohirrim-Langhaus', i + 1, -22, 12, 2)
    platziere(v, 'Rohirrim-Langhaus', i + 2, 20, 12, 2)
    platziere(v, 'Scheune', i, -26, -14, 0)
    platziere(v, 'Stall (offen)', i, 26, -16, 0)
    platziere(v, 'Brunnen', i, 0, 10, 0)
    platziere(v, 'Heu und Stroh', 0, 30, 4, 0)
    platziere(v, 'Heu und Stroh', 2, -30, 4, 0)
    platziere(v, 'Weide mit Zaun', i, 54, 0, 0)
    for y in range(-26, 27): v.set(0, y, -1, 'dirt_path')
    for x in range(-36, 37): v.set(x, 0, -1, 'dirt_path')
    for dx, dy in ((-38, -28), (38, -28), (-38, 28), (38, 28)):
        for z in range(7): v.set(dx, dy, z, 'spruce_log[axis=y]')
        v.set(dx, dy, 7, 'campfire[lit=true,signal_fire=false]')


@elem('Siedlungen', 'Gondor-Dorf (Steinhaeuser und Mauer)', 3)
def gondordorf(v, i):
    strasse(v, -40, 40, 0, 5, ('stone_bricks', 'stone_bricks', 'cobblestone', 'polished_andesite'))
    for k, x in enumerate([-32, -16, 0, 16, 32]):
        platziere(v, 'Gondor-Haus (Stein)', (k + i) % 4, x, -12, 0)
        platziere(v, 'Gondor-Haus (Stein)', (k + 2 + i) % 4, x, 12, 2)
    platziere(v, 'Wachturm (Stein)', i, -44, -12, 0); platziere(v, 'Wachturm (Stein)', i + 1, 44, -12, 0)
    platziere(v, 'Brunnen', i + 1, 0, 0, 0)
    for x in range(-46, 47):
        for z in range(0, 3): v.set(x, 26, z, 'stone_bricks' if z < 2 else 'stone_brick_wall'); v.set(x, -26, z, 'stone_bricks' if z < 2 else 'stone_brick_wall')
    for y in range(-26, 27):
        for z in range(0, 3): v.set(-46, y, z, 'stone_bricks' if z < 2 else 'stone_brick_wall'); v.set(46, y, z, 'stone_bricks' if z < 2 else 'stone_brick_wall')
    for x in (-46, 46):
        for y in range(-2, 3):
            for z in range(0, 4): v.set(x, y, z, 'air')
        for y in (-3, 3):
            for z in range(0, 5): v.set(x, y, z, 'stone_bricks')
            v.set(x, y, 5, 'lantern[hanging=false]') if False else None
    baeume(v, 8, -44, -24, 44, 24, ('cypress', 'oak'))


@elem('Siedlungen', 'Pfahldorf im Wasser (Seestadt)', 2)
def pfahldorf(v, i):
    """Pfahldorf: Wasser liegt eine Stufe unter dem Steg; Stege und Huetten auf Tuerhoehe (z = -1), alles begehbar."""
    for x in range(-34, 35):
        for y in range(-24, 25):
            if math.hypot(x / 35, y / 25) <= 1:
                for k in range(3): v.set(x, y, -2 - k, 'water')
                v.set(x, y, -5, wahl(v, ['sand', 'gravel', 'sand']))
    plan = [(-20, -12), (-4, -14), (14, -10), (-22, 6), (0, 8), (20, 10)]
    for k, (x, y) in enumerate(plan):
        platziere(v, 'Fischerhuette auf Pfaehlen', k % 4, x, y, 0)
    for x in range(-24, 24):
        for dy in (0, 1):
            v.set(x, dy - 2, -1, 'oak_planks')
            if x % 4 == 0: [v.set(x, dy - 2, z, 'oak_log[axis=y]') for z in range(-5, -1)]
    for x in range(-24, 24): v.set(x, -3, 0, 'oak_fence') if x % 2 == 0 else None
    for xx, yy in ((-20, -12), (-4, -14), (14, -10)):
        for y in range(yy + 3, -2): v.set(xx, y, -1, 'oak_planks'); v.set(xx + 1, y, -1, 'oak_planks')
    for xx, yy in ((-22, 6), (0, 8), (20, 10)):
        for y in range(1, yy - 3): v.set(xx, y, -1, 'oak_planks'); v.set(xx + 1, y, -1, 'oak_planks')


@elem('Siedlungen', 'Fischerdorf am Strand', 3)
def fischerdorf(v, i):
    for x in range(-35, 36):
        for y in range(-20, 22):
            if y > 12 + math.sin(x * .2) * 2:
                for k in range(3): v.set(x, y, -1 - k, 'water')
                v.set(x, y, -4, 'sand')
            else: v.set(x, y, -1, wahl(v, ['sand', 'sand', 'gravel'])) if y > 6 else None
    for k, x in enumerate([-26, -10, 8, 24]):
        platziere(v, 'Jagdhuette (Blockhaus)', k % 3, x, -6, 0) if False else platziere(v, 'Schuppen und Holzstapel', k, x, -6, 0)
    platziere(v, 'Auenland-Haus (Ziegel und Reet)', i, -2, -16, 0)
    for x in range(-28, 28, 9):
        for y in (3, 4): v.set(x, y, 0, 'oak_fence'); v.set(x, y, 1, 'oak_fence'); v.set(x, y, 2, 'oak_fence')
        for xx in range(x, x + 6): v.set(xx, 3, 2, 'oak_fence'); v.set(xx, 3, 1, 'cobweb') if xx % 2 == 0 else None
    for y in range(8, 18):
        for x in (-1, 0, 1): v.set(x, y, 0, 'oak_planks') if y > 12 else None
    for _ in range(14): v.put(rnd(v, -30, 30), rnd(v, 0, 10), 0, wahl(v, ['barrel[facing=up]', 'oak_log[axis=x]', 'dead_bush']))
    platziere(v, 'Duene mit Treibholz', i, 36, 4, 0) if False else None


@elem('Siedlungen', 'Waldlager (Waldmenschen)', 3)
def waldlager(v, i):
    for k in range(5):
        a = k * 1.256 + .3; x, y = round(math.cos(a) * 14), round(math.sin(a) * 14)
        platziere(v, 'Jagdhuette (Blockhaus)', k % 4, x, y, (k + 1) % 4)
    platziere(v, 'Rastplatz mit Feuerstelle', 0, 0, 0, 0)
    platziere(v, 'Heu und Stroh', 1, 20, 18, 0)
    baeume(v, 12, -26, -24, 26, 24, ('spruce', 'pine', 'birch'))
    for k in range(10): v.put(rnd(v, -20, 20), rnd(v, -20, 20), 0, wahl(v, ['oak_log[axis=x]', 'fern', 'brown_mushroom']))


@elem('Siedlungen', 'Elbenhain', 3)
def elbenhain(v, i):
    for k, (x, y) in enumerate([(-18, -10), (16, -14), (2, 14)]):
        platziere(v, 'Elbenhaus im Baum (Talan)', k + i, x, y, 0)
    platziere(v, 'Elbenpavillon', i, 0, -2, 0); platziere(v, 'Elbenpavillon', i + 1, -24, 14, 0)
    platziere(v, 'Quelltopf', i, 22, 10, 0)
    for k in range(40):
        a = k * .16; r = 8 + k * .5
        x, y = round(math.cos(a) * r * .8), round(math.sin(a) * r * .5)
        v.set(x, y, -1, 'smooth_quartz' if k % 3 == 0 else 'dirt_path') if False else v.set(x, y, -1, 'moss_block' if k % 3 else 'smooth_quartz')
    baeume(v, 9, -30, -24, 30, 24, ('birch', 'beech', 'cherry'))


@elem('Siedlungen', 'Zwergenvorposten', 3)
def zwergenposten(v, i):
    platziere(v, 'Zwergentor (Felsportal)', i, 0, -10, 0)
    platziere(v, 'Wachturm (Stein)', 1, -26, 6, 0); platziere(v, 'Wachturm (Stein)', 3, 26, 6, 0)
    platziere(v, 'Schmiede', i, -8, 18, 0)
    for x in range(-30, 31):
        v.set(x, 16, 0, 'polished_blackstone_bricks') if abs(x) > 4 else None
        v.set(x, 16, 1, 'polished_blackstone_brick_wall') if abs(x) > 4 and x % 2 == 0 else None
    for y in range(-2, 16): v.set(0, y, -1, 'polished_andesite'); v.set(1, y, -1, 'polished_andesite'); v.set(-1, y, -1, 'polished_andesite')
    for k in range(6): v.put(rnd(v, -14, 14), rnd(v, 4, 14), 0, wahl(v, ['barrel[facing=up]', 'anvil[facing=east]', 'coal_block', 'iron_block']))


@elem('Siedlungen', 'Orklager', 3)
def orklager(v, i):
    palisade(v, -26, -20, 26, 20, 5, tore=[(0, 20)], holz='dark_oak')
    for k in range(7):
        platziere(v, 'Orkhuette', k % 5, rnd(v, -18, 18), rnd(v, -14, 10), rnd(v, 0, 3))
    for x in range(-25, 26):
        for y in range(-19, 20):
            if v.r.random() < .35: v.set(x, y, -1, wahl(v, ['coarse_dirt', 'coal_block', 'blackstone', 'gravel']))
    for k in range(3):
        x, y = rnd(v, -10, 10), rnd(v, -4, 12); v.set(x, y, 0, 'campfire[lit=true,signal_fire=false]')
        for dx, dy in ((2, 0), (-2, 0)): v.set(x + dx, y + dy, 0, 'dark_oak_log[axis=x]')
    for _ in range(14):
        x, y = rnd(v, -24, 24), rnd(v, 22, 28)
        for z in range(rnd(v, 2, 4)): v.set(x, y, z, 'dark_oak_fence')
        v.set(x, y, z + 1, 'skeleton_skull[rotation=%d]' % rnd(v, 0, 15)) if v.r.random() < .4 else None
    for z in range(0, 6): v.set(-26, 20, z, 'dark_oak_log[axis=y]'); v.set(26, 20, z, 'dark_oak_log[axis=y]')


@elem('Siedlungen', 'Haradrim-Oase', 3)
def oase(v, i):
    for x in range(-22, 23):
        for y in range(-18, 19):
            v.set(x, y, -1, wahl(v, ['sand', 'sand', 'sand', 'red_sand']) if math.hypot(x / 22, y / 18) > .5 else wahl(v, ['grass_block', 'grass_block', 'sand']))
    platziere(v, 'Tuempel', i, 0, 0, 0)
    for k, (x, y) in enumerate([(-13, -8), (-4, -14), (12, -9), (14, 8), (-14, 9)]):
        platziere(v, 'Haradrim-Zelt', k, x, y, k % 4)
    for k in range(7):
        a = k * .9
        v.einfuegen(baum_vox('palm', rnd(v, 0, 15)), round(math.cos(a) * 9), round(math.sin(a) * 7), 0)
    for _ in range(12): v.put(rnd(v, -20, 20), rnd(v, -16, 16), 0, wahl(v, ['dead_bush', 'dead_bush', 'cactus']))


@elem('Siedlungen', 'Gehoeft (Einzelhof)', 4)
def gehoeft(v, i):
    platziere(v, 'Auenland-Haus (Ziegel und Reet)', i, -4, -8, 0) if i % 2 else platziere(v, 'Bree-Haus (Fachwerk)', i, -4, -8, 0)
    platziere(v, 'Scheune', i, 16, -6, 0)
    platziere(v, 'Stall (offen)', i, 20, 12, 0)
    platziere(v, 'Getreidefeld', i, -10, 18, 0)
    platziere(v, 'Brunnen', i, 4, 4, 0)
    platziere(v, 'Heu und Stroh', i, 28, 4, 0)
    platziere(v, 'Gemuesegarten', i, -26, -4, 0)
    palisade(v, -34, -20, 34, 30, 1, tore=[(0, 30)], holz='oak') if False else None
    baeume(v, 6, -34, -20, 34, 30, ('oak', 'beech'))
    for y in range(0, 14): v.set(0, y, -1, 'dirt_path')
