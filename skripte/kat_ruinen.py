"""Elemente: Ruinen, Spuren der Geschichte, Gedenkstaetten, Atmosphaere und Easter Eggs."""
import math

from katalog import elem, rnd, uni, wahl, platziere, palisade, baum_vox, rand_scheibe, gras_oben, erzeuge, finde
from voxel import Vox, stairs, slab


def von(v, name, i, dx=0, dy=0, dreh=0):
    o = erzeuge(finde(name), i)
    v.einfuegen(o, dx, dy, 0, dreh)
    return o


# ---------------------------------------------------------------- Ruinen
@elem('Ruinen und Spuren', 'Ruinierter Wachturm (Arnor)', 4)
def turmruine(v, i):
    von(v, 'Wachturm (Stein)', i * 2)
    v.zerfall(.85 + i * .05, moos=.5, ranken=.12)
    for _ in range(8): v.put(rnd(v, -6, 6), rnd(v, -6, 6), 0, wahl(v, ['fern', 'short_grass', 'brown_mushroom']))


@elem('Ruinen und Spuren', 'Wetterspitze (Ringruine auf Huegel)', 3)
def wetterspitze(v, i):
    R = 9
    v.ellipsoid(0, 0, -1, R + 4, R + 4, 6, 'dirt', nur_oben=True); gras_oben(v)
    for x in range(-R - 1, R + 2):
        for y in range(-R - 1, R + 2):
            d = math.hypot(x, y)
            if R - 1.2 < d <= R:
                for z in range(5, 5 + 5):
                    if v.r.random() < 1 - (z - 5) * .18: v.set(x, y, z, wahl(v, ['stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'cobblestone']))
    for x in range(-R + 2, R - 1):
        for y in range(-R + 2, R - 1):
            if math.hypot(x, y) < R - 1.2: v.set(x, y, 4, 'stone_bricks') if v.r.random() < .5 else None
    for k in range(5): v.set(rnd(v, -3, 3), rnd(v, -3, 3), 5, wahl(v, ['cobblestone', 'mossy_cobblestone']))
    for k in range(6): v.set(0 + k % 2, 0, 5, 'campfire[lit=false]') if k == 0 else None


@elem('Ruinen und Spuren', 'Ruinenhaus', 4)
def hausruine(v, i):
    von(v, 'Gondor-Haus (Stein)' if i % 2 == 0 else 'Bree-Haus (Fachwerk)', i)
    v.zerfall(.6, moos=.4, ranken=.2)
    for _ in range(5): v.put(rnd(v, -2, 10), rnd(v, -2, 10), 0, wahl(v, ['fern', 'dead_bush', 'short_grass']))


@elem('Ruinen und Spuren', 'Osgiliath-Bogengang', 3)
def bogengang(v, i):
    n = 4; abst = 8; H = 10
    m = lambda: wahl(v, ['stone_bricks', 'stone_bricks', 'stone_bricks', 'polished_andesite'])
    # Strassenpflaster
    for x in range(-3, n * abst + 4):
        for y in range(-4, 6): v.set(x, y, -1, wahl(v, ['stone_bricks', 'polished_andesite', 'cobblestone', 'mossy_cobblestone', 'cracked_stone_bricks']))
    # Pfeiler 2 x 2 mit Basis und Kapitell
    for k in range(n + 1):
        x = k * abst
        for dx in (0, 1):
            for dy in (0, 1):
                for z in range(0, H): v.set(x + dx, dy, z, m())
                v.set(x + dx, dy, 0, 'chiseled_stone_bricks')
                v.set(x + dx, dy, H - 1, 'chiseled_stone_bricks')
        for (dx, dy, fc) in ((-1, 0, 'east'), (-1, 1, 'east'), (2, 0, 'west'), (2, 1, 'west')):
            v.set(x + dx, dy, H - 2, stairs('stone_brick', fc, 'top')); v.set(x + dx, dy, 0, stairs('stone_brick', 'west' if fc == 'east' else 'east'))
    # Rundbogen zwischen den Pfeilern, 6 breit
    for k in range(n):
        x0 = k * abst + 2; breite = abst - 2
        cx = x0 + (breite - 1) / 2.0
        for dx in range(breite):
            t = (dx - (breite - 1) / 2.0) / (breite / 2.0)
            zb = (H - 2) - int(round(math.sqrt(max(0, 1 - t * t)) * 3.2))
            for z in range(zb, H):
                for y in (0, 1): v.set(x0 + dx, y, z, m())
        # Fries und Balustrade auf den Bogen
        for dx in range(breite):
            for y in (0, 1): v.set(x0 + dx, y, H, 'stone_bricks')
            v.set(x0 + dx, 0, H + 1, 'stone_brick_wall') if dx % 2 == 0 else v.set(x0 + dx, 0, H + 1, 'stone_brick_slab[type=bottom]')
    for y in (0, 1):
        for x in range(0, n * abst + 2): v.set(x, y, H, 'stone_bricks')
    v.zerfall(.30 + i * .12, moos=.45, ranken=.12)
    # umgestuerzte Saeule und Schutt auf der Strasse
    for dx in range(5): v.set(6 + dx + i * 3, 3 + (i % 2), 0, 'quartz_pillar[axis=x]') if False else v.set(6 + dx + i * 3, 3 + (i % 2), 0, 'polished_andesite')
    for _ in range(10): v.put(rnd(v, 0, n * abst), rnd(v, -3, 5), 0, wahl(v, ['cobblestone', 'mossy_cobblestone', 'stone_brick_slab[type=bottom]', 'gravel']))


@elem('Ruinen und Spuren', 'Gebrochene Bruecke', 3)
def bruchbruecke(v, i):
    o = erzeuge(finde('Steinbruecke (Bogen)'), i)
    v.einfuegen(o)
    for (x, y, z) in list(v.b):
        if 5 <= x <= 10 and z >= 0 and v.b[(x, y, z)] != 'water': v.b[(x, y, z)] = 'air'
    for (x, y, z) in list(v.b):
        if z >= 0 and v.r.random() < .08: v.b[(x, y, z)] = 'air'
    for _ in range(10): v.set(rnd(v, 5, 10), rnd(v, -1, 1), -3, 'cobblestone')


@elem('Ruinen und Spuren', 'Ueberwachsene Mauer', 4)
def mauerruine(v, i):
    L = 22; H = 5
    for x in range(L):
        h = max(1, H - int(abs(math.sin(x * .35 + i)) * 4) - rnd(v, 0, 1))
        for z in range(h):
            for y in (0, 1): v.set(x, y, z, wahl(v, ['stone_bricks', 'mossy_stone_bricks', 'mossy_cobblestone', 'cracked_stone_bricks', 'cobblestone']))
    v.zerfall(.2, moos=.6, ranken=.3)
    for _ in range(6): v.put(rnd(v, 0, L), rnd(v, -2, 3), 0, wahl(v, ['mossy_cobblestone', 'cobblestone', 'fern']))


@elem('Ruinen und Spuren', 'Kolossalstatue (Argonath-Art)', 2)
def kolossal(v, i):
    m = 'stone_bricks' if i == 0 else 'andesite'
    H = 26
    v.fill(-6, -6, 0, 6, 6, 2, 'polished_andesite'); v.fill(-5, -5, 3, 5, 5, 3, 'stone_bricks')
    # Gewand
    for z in range(4, 15):
        r = 3 + (14 - z) * .15
        v.scheibe(0, 0, z, r, m)
    # Oberkoerper
    v.fill(-4, -2, 15, 4, 2, 19, m)
    v.fill(-5, -2, 19, 5, 2, 20, m)
    # Kopf mit Kapuze
    v.ellipsoid(0, 0, 23, 2.6, 2.6, 3.2, m)
    v.fill(-1, 2, 22, 1, 3, 22, m); v.set(0, 3, 21, m)       # Nase
    v.fill(-3, -3, 25, 3, 3, 26, m) if False else None
    # erhobener rechter Arm (Handflaeche nach vorn)
    for z in range(19, 27): v.fill(5, 0, z, 6, 1, z, m)
    v.fill(4, -1, 27, 8, 2, 29, m)
    # linker Arm am Koerper
    for z in range(10, 19): v.fill(-6, 0, z, -5, 1, z, m)
    v.zerfall(.1 + i * .08, moos=.35, ranken=.08)


@elem('Ruinen und Spuren', 'Schlachtfeld', 4)
def schlachtfeld(v, i):
    for x, y in rand_scheibe(v, 0, 0, 12, 9, wob=.3):
        r = v.r.random()
        if r < .25: v.set(x, y, -1, wahl(v, ['coarse_dirt', 'coal_block', 'blackstone', 'dirt']))
        if r < .05: v.set(x, y, 0, 'bone_block[axis=%s]' % wahl(v, 'xyz'))
        elif r < .08: v.set(x, y, 0, 'skeleton_skull[rotation=%d]' % rnd(v, 0, 15))
        elif r < .12: v.set(x, y, 0, wahl(v, ['dead_bush', 'cobweb', 'oak_fence']))
        elif r < .14:
            for z in range(rnd(v, 2, 4)): v.set(x, y, z, 'iron_bars')
        elif r < .15: v.set(x, y, 0, 'oak_log[axis=%s]' % wahl(v, 'xz'))
    for _ in range(3): v.set(rnd(v, -8, 8), rnd(v, -6, 6), 0, 'cobblestone')


@elem('Ruinen und Spuren', 'Drachenskelett', 2)
def drachenskelett(v, i):
    B = 'bone_block[axis=x]'; BY = 'bone_block[axis=y]'; BZ = 'bone_block[axis=z]'
    L = 42
    def zs(x): return 5 + round(math.sin(x * .2 + i) * 1.3)
    def ys(x): return round(math.sin(x * .25) * 2.0)
    # Wirbelsaeule: Hals, Rumpf, Schwanz, nach hinten duenner
    for x in range(8, L):
        t = (x - 8) / (L - 8)
        v.set(x, ys(x), zs(x), B)
        if t < .55: v.set(x, ys(x), zs(x) + 1, 'bone_block[axis=y]' if x % 2 == 0 else 'bone_block[axis=x]')   # Dornfortsaetze
        if t < .3: v.set(x, ys(x) + 1, zs(x), B); v.set(x, ys(x) - 1, zs(x), B)
        if t > .7 and x % 3 == 0: v.set(x, ys(x), zs(x) + 1, 'bone_block[axis=y]')
    for x in range(0, 9):
        v.set(x, ys(x + 3), zs(8) + (8 - x) // 3, B)      # Hals steigt zum Kopf an
    # Rippen als Boegen
    for x in range(12, 28, 2):
        R = 4.6 - abs(x - 20) * .28
        for s in (-1, 1):
            for k in range(0, 14):
                th = k * .21
                y = ys(x) + s * round(R * math.sin(th) * 1.1); z = zs(x) - round(R * (1 - math.cos(th)) * 1.15)
                if z < 0: break
                v.set(x, y, z, BY if k % 3 else BZ)
    # Becken und Beine: Oberschenkel, Unterschenkel, Fuss mit Krallen
    for (bx, sc) in ((14, .8), (30, 1.0)):
        for s in (-1, 1):
            y0 = ys(bx) + s * 3
            for z in range(0, zs(bx) - 1): v.set(bx + (z // 3 if bx == 14 else -(z // 3)), y0, z, BY)
            v.set(bx, y0, 0, BY)
            for dx in range(-2, 3): v.set(bx + dx, y0 + s, 0, B) if abs(dx) < 3 else None
            for dx in (-2, 0, 2): v.set(bx + dx, y0 + 2 * s, 0, 'quartz_stairs[facing=%s,half=bottom,shape=straight]' % ('north' if s < 0 else 'south'))
    # Fluegelknochen: Arm, Handgelenk und Fingerstrahlen
    for s in (-1, 1):
        sx, sy, sz = 14, ys(14) + s * 2, zs(14) + 1
        p1 = (sx + 2, sy + s * 7, sz + 7); p2 = (sx + 8, sy + s * 14, sz + 3)
        v.linie((sx, sy, sz), p1, BY) ; v.linie(p1, p2, B)
        for fx, fy, fz in ((sx + 20, sy + s * 12, sz - 3), (sx + 17, sy + s * 16, sz - 2), (sx + 13, sy + s * 19, sz - 1), (sx + 24, sy + s * 7, sz - 3)):
            v.linie(p2, (fx, fy, max(fz, 0)), B)
        v.linie((sx, sy, sz), (sx + 14, sy + s * 3, sz - 3), B)
    # Schaedel: Oberkiefer, Unterkiefer, Augenhoehlen, Zaehne, Hoerner
    for x in range(-8, 1):
        for y in range(-2, 3):
            for z in range(2, 6):
                inn = (abs(y) < 2 and 3 <= z <= 4 and x > -7)
                if not inn and (x > -4 or abs(y) < 2 or z == 5): v.set(x, y, z, B)
    for x in range(-9, 0):
        for y in range(-2, 3):
            if abs(y) == 2 or x == -9: v.set(x, y, 1, B)
            if abs(y) == 2 and x % 2 == 0: v.set(x, y, 0, 'quartz_stairs[facing=east,half=top,shape=straight]') if False else v.set(x, y, 0, 'bone_block[axis=y]')
            if abs(y) <= 2 and x % 2 == 0: v.set(x, y, 2, 'bone_block[axis=y]') if abs(y) == 2 else None
    for y in (-2, 2):
        v.set(-1, y, 4, 'air'); v.set(-2, y, 4, 'air'); v.set(-1, y, 3, 'air')
    for s in (-1, 1):
        v.linie((0, s * 2, 6), (4, s * 4, 10), B); v.linie((-1, s * 2, 6), (2, s * 5, 9), BY)   # Hoerner
    for x in range(-8, -1, 2):
        v.set(x, -1, 2, 'quartz_slab[type=top]') if False else None
    # Schatzfragmente, Brandspuren, Knochensplitter
    for _ in range(14): v.put(rnd(v, -10, L), rnd(v, -10, 10), 0, wahl(v, ['gold_block', 'raw_gold_block', 'bone_block[axis=y]', 'gold_block', 'emerald_block']))
    for x, y in rand_scheibe(v, 4, 0, 9, 9, wob=.3):
        if v.r.random() < .5: v.set(x, y, -1, wahl(v, ['coal_block', 'blackstone', 'magma_block', 'basalt[axis=y]', 'coarse_dirt']))


@elem('Ruinen und Spuren', 'Spinnennest', 3)
def spinnennest(v, i):
    for k in range(rnd(v, 2, 4)): v.einfuegen(baum_vox('dead', i * 3 + k), rnd(v, -5, 5), rnd(v, -5, 5), 0)
    for x in range(-7, 8):
        for y in range(-7, 8):
            for z in range(0, 9):
                if math.hypot(x, y) + (z - 4) ** 2 * .15 < 8 and v.r.random() < .18 and v.get(x, y, z) is None: v.set(x, y, z, 'cobweb')
    for _ in range(4):
        x, y, z = rnd(v, -4, 4), rnd(v, -4, 4), rnd(v, 4, 8)
        for k in range(3): v.set(x, y, z - k, 'white_wool')
        v.set(x, y, z + 1, 'cobweb')
    for x, y in rand_scheibe(v, 0, 0, 8, 8, wob=.3):
        if v.r.random() < .4: v.set(x, y, -1, wahl(v, ['coarse_dirt', 'podzol', 'blackstone']))


@elem('Ruinen und Spuren', 'Orkpfad', 3)
def orkpfad(v, i):
    for x in range(-14, 15):
        y = round(math.sin(x * .3) * 2)
        for dy in range(-1, 2): v.set(x, y + dy, -1, wahl(v, ['coarse_dirt', 'coal_block', 'blackstone', 'gravel']))
        if x % 5 == 0:
            for z in range(rnd(v, 2, 3)): v.set(x, y + 3, z, 'dark_oak_fence')
            v.set(x, y + 3, z + 1, 'skeleton_skull[rotation=%d]' % rnd(v, 0, 15)) if v.r.random() < .5 else None
    v.set(3, 4, 0, 'campfire[lit=false]')
    for _ in range(6): v.put(rnd(v, -14, 14), rnd(v, -4, 4), 0, wahl(v, ['bone_block[axis=x]', 'dead_bush', 'coal_block']))


@elem('Ruinen und Spuren', 'Wolfshoehle mit Knochen', 3)
def wolfshoehle(v, i):
    o = erzeuge(finde('Hoehleneingang'), 1)
    v.einfuegen(o)
    for _ in range(14): v.put(rnd(v, -6, 6), rnd(v, -5, 3), -0, wahl(v, ['bone_block[axis=x]', 'bone_block[axis=y]', 'dead_bush']))
    for _ in range(6): v.put(rnd(v, -2, 2), rnd(v, 0, 5), 0, wahl(v, ['white_wool', 'brown_carpet', 'gray_carpet']))


# ---------------------------------------------------------------- Gedenkorte
@elem('Gedenkorte', 'Grabstein', 8)
def grabstein(v, i):
    m = wahl(v, ['stone_bricks', 'mossy_cobblestone', 'cobblestone', 'andesite'])
    v.set(0, 0, 0, m); v.set(0, 0, 1, m if i % 2 else 'stone_brick_slab[type=bottom]')
    v.set(0, 1, -1, 'coarse_dirt'); v.set(0, 2, -1, 'coarse_dirt')
    v.set(0, 1, 0, 'moss_carpet') if i % 3 == 0 else v.set(0, 1, 0, wahl(v, ['poppy', 'azure_bluet', 'allium']))
    v.schild(0, -1, 0, [['Hier ruht', 'ein tapferer', 'Wanderer'], ['Gefallen', 'im Kampf um', 'die Furt'], ['Hier ruht', 'ein Held', 'des Auenlands'], ['Friede', 'seiner Asche']][i % 4], wand_facing='north') if False else None


@elem('Gedenkorte', 'Friedhof mit Mausoleum', 3)
def friedhof(v, i):
    for x in range(-9, 10):
        for y in range(-7, 8):
            if max(abs(x) / 9, abs(y) / 7) > .9 and max(abs(x) / 9, abs(y) / 7) <= 1: v.set(x, y, 0, 'iron_bars') if (x, y) != (0, 7) else None
    for gx in range(-6, 7, 3):
        for gy in range(0, 6, 2):
            if v.r.random() < .85:
                m = wahl(v, ['stone_bricks', 'mossy_cobblestone', 'cobblestone'])
                v.set(gx, gy, 0, m); v.set(gx, gy, 1, 'stone_brick_slab[type=bottom]'); v.set(gx, gy + 1, -1, 'coarse_dirt')
                if v.r.random() < .4: v.set(gx, gy + 1, 0, wahl(v, ['poppy', 'azure_bluet', 'moss_carpet']))
    # Mausoleum an der Nordseite
    v.box(-3, -6, -1, 3, -2, 4, 'stone_bricks', hohl=True)
    v.fill(-1, -2, 0, 1, -2, 2, 'air')
    v.set(0, -4, 0, 'stone_slab[type=bottom]'); v.set(0, -4, 1, 'chest[facing=south]') if False else None
    v.pyramide(-3, -6, 3, -2, 4, 'stone_brick', ueberstand=1)
    for x in (-1, 1): v.set(x, -1, 0, 'stone_brick_wall'); v.set(x, -1, 1, 'stone_brick_wall'); v.set(x, -1, 2, 'lantern[hanging=false]')
    v.zerfall(.1, moos=.4, ranken=.1)
    baum_ = baum_vox('dead', i); v.einfuegen(baum_, 7, -5, 0)


@elem('Gedenkorte', 'Kartoffelgrab', 1)
def kartoffelgrab(v, i):
    for x in range(-3, 4):
        for y in range(-2, 3): v.set(x, y, -1, 'farmland[moisture=7]'); v.set(x, y, 0, 'potatoes[age=7]')
    for x in range(-4, 5): v.set(x, -3, 0, 'oak_fence'); v.set(x, 3, 0, 'oak_fence')
    for y in range(-3, 4): v.set(-4, y, 0, 'oak_fence'); v.set(4, y, 0, 'oak_fence')
    v.set(0, 3, 0, 'stone_bricks'); v.set(0, 3, 1, 'stone_brick_slab[type=bottom]'); v.set(0, 4, 0, 'oak_wall_sign[facing=south]') if False else None
    v.schild(0, 4, 0, ['Hier ruht', 'ein Kartoffel-', 'feld'], stehend_drehung=0) if False else v.schild(0, 4, 0, ['Hier ruht', 'ein Kartoffel-', 'feld'], stehend_drehung=8)


# ---------------------------------------------------------------- Atmosphaere
@elem('Atmosphaere', 'Laternenpfahl', 4)
def laterne(v, i):
    for z in range(3): v.set(0, 0, z, ['oak_fence', 'spruce_fence', 'dark_oak_fence', 'stone_brick_wall'][i % 4])
    v.set(0, 0, 3, 'lantern[hanging=false]' if i < 3 else 'soul_lantern[hanging=false]')


@elem('Atmosphaere', 'Waescheleine', 3)
def waescheleine(v, i):
    for x in (0, 7):
        for z in range(3): v.set(x, 0, z, 'oak_fence')
    for x in range(1, 7): v.set(x, 0, 2, 'oak_fence')
    for x in range(1, 7):
        if v.r.random() < .75: v.set(x, 0, 1, wahl(v, ['white_wool', 'white_wool', 'red_wool', 'blue_wool', 'yellow_wool']))
        if v.r.random() < .3: v.set(x, 0, 0, v.get(x, 0, 1) or 'white_wool')


@elem('Atmosphaere', 'Faesser und Kisten', 5)
def faesser(v, i):
    for _ in range(rnd(v, 5, 9)):
        x, y = rnd(v, -2, 2), rnd(v, -2, 2)
        b = wahl(v, ['barrel[facing=up]', 'barrel[facing=up]', 'chest[facing=south]', 'hay_block[axis=y]', 'oak_planks'])
        v.set(x, y, 0, b)
        if v.r.random() < .4 and v.get(x, y, 1) is None: v.set(x, y, 1, wahl(v, ['barrel[facing=up]', 'oak_planks']))


@elem('Atmosphaere', 'Festbaum mit Laternen', 3)
def festbaum(v, i):
    v.einfuegen(baum_vox('oak', i * 2), 0, 0, 0)
    for k in range(14):
        a = k * .5 + i
        x, y = round(math.cos(a) * 3), round(math.sin(a) * 3); z = rnd(v, 4, 7)
        v.set(x, y, z, 'chain[axis=y]') if v.get(x, y, z + 1) else None
        v.set(x, y, z - 1 if v.get(x, y, z) else z, 'lantern[hanging=true]') if v.get(x, y, z + 1) else None
    for x in range(-6, 7): v.set(x, 5, 0, 'oak_planks') if False else None
    for dx in (-3, 3): v.set(dx, 3, 0, 'oak_log[axis=x]')
    v.set(0, 3, 0, 'oak_fence'); v.set(0, 3, 1, 'oak_pressure_plate'); v.set(-1, 3, 0, stairs('oak', 'east')); v.set(1, 3, 0, stairs('oak', 'west'))


# ---------------------------------------------------------------- Easter Eggs
@elem('Easter Eggs', 'Trollsteine', 3)
def troll(v, i):
    def troll_fig(x0, y0, dreh):
        t = Vox(seed='troll%d%d' % (x0, y0))
        t.fill(-1, 0, 0, 2, 1, 1, 'andesite'); t.fill(-1, 0, 2, 2, 1, 4, 'stone'); t.fill(-2, 0, 4, 3, 1, 5, 'andesite')
        t.ellipsoid(0.5, .5, 6.5, 1.6, 1.4, 1.5, 'stone'); t.set(0, 2, 6, 'stone'); t.set(1, 2, 6, 'stone')
        t.fill(-3, 0, 2, -3, 1, 4, 'andesite'); t.fill(4, 0, 2, 4, 1, 4, 'andesite')
        t.fill(-1, -1, 0, 0, -1, 0, 'stone'); t.fill(1, -1, 0, 2, -1, 0, 'stone')
        for p, b in list(t.b.items()):
            if t.r.random() < .15: t.b[p] = wahl(t, ['mossy_cobblestone', 'tuff', 'cobblestone'])
        v.einfuegen(t, x0, y0, 0, dreh)
    for k, (x, y, d) in enumerate([(-5, -3, 1), (5, -3, 3), (0, 6, 2)]):
        troll_fig(x, y, d)
    v.set(0, 0, 0, 'campfire[lit=false]'); v.set(0, 1, 0, 'cauldron'); v.set(0, -1, 0, 'cauldron') if False else None
    for dx, dy in ((1, 0), (-1, 0), (0, 1)): v.set(dx, dy, 0, 'dead_bush') if False else v.set(dx + 0, dy + 0, 0, 'cobblestone') if (dx, dy) == (1, 0) else None
    v.set(0, 1, 0, 'cauldron'); v.set(0, 0, 0, 'campfire[lit=false]')
    v.set(-1, 0, 0, 'bone_block[axis=x]'); v.set(2, 1, 0, 'bone_block[axis=y]')


@elem('Easter Eggs', 'Zweites Fruehstueck (Hobbittafel)', 2)
def fruehstueck(v, i):
    for x in range(-3, 4):
        v.set(x, 0, 0, 'oak_planks' if False else 'spruce_slab[type=top]') if False else v.set(x, 0, 0, 'oak_fence')
    v.fill(-3, -1, 1, 3, 1, 1, 'oak_slab[type=bottom]')
    for k, x in enumerate(range(-3, 4)):
        v.set(x, 0, 2, wahl(v, ['cake[bites=0]', 'cake[bites=2]', 'candle[candles=3,lit=true]', 'bread' if False else 'potted_red_mushroom' if False else 'candle[candles=2,lit=true]', 'cookie' if False else 'flower_pot']))
    for x in range(-3, 4):
        v.set(x, -2, 0, stairs('oak', 'south')); v.set(x, 2, 0, stairs('oak', 'north'))
    v.set(-4, 0, 0, stairs('spruce', 'east')); v.set(4, 0, 0, stairs('spruce', 'west'))
    v.set(5, 0, 0, 'barrel[facing=up]'); v.set(5, 1, 0, 'barrel[facing=up]')
    v.schild(-5, 0, 0, ['Hobbits haben', 'ein Recht auf', 'Zweites Fruehstueck'], stehend_drehung=4)


@elem('Easter Eggs', 'Wegweiser nach Mordor', 1)
def mordorweg(v, i):
    for z in range(4): v.set(0, 0, z, 'stripped_oak_log[axis=y]')
    v.set(0, 0, 4, 'oak_slab[type=bottom]')
    v.schild(0, 1, 3, ['Mordor', '1.200 km', 'nur zu Fuss'], wand_facing='south')
    v.schild(1, 0, 2, ['Auenland', '12 km'], wand_facing='east')
    v.schild(-1, 0, 2, ['Bruchtal', '640 km'], wand_facing='west')
    v.schild(0, -1, 3, ['Hier nicht', 'einfach hinein-', 'spazieren'], wand_facing='north')


@elem('Easter Eggs', 'Der Eine Ring im Fels', 1)
def ring(v, i):
    v.ellipsoid(0, 0, 0, 3, 2.4, 2.6, 'stone', ero=.2, nur_oben=True)
    v.fill(-1, 2, 1, 1, 2, 2, 'air') if False else None
    for dx, dz in ((-1, 2), (0, 2), (1, 2), (-1, 1), (1, 1), (-1, 0), (1, 0), (0, 0)):
        v.set(dx, 2, dz, 'air') if False else None
    for dx, dz in ((0, 1), (1, 1), (1, 2), (0, 2), (-1, 2), (-1, 1), (-1, 0), (0, 0)):
        v.set(dx, 1, dz, 'air') if False else None
    v.set(0, 2, 1, 'yellow_concrete'); v.set(1, 2, 1, 'yellow_concrete'); v.set(-1, 2, 1, 'yellow_concrete'); v.set(0, 2, 2, 'yellow_concrete'); v.set(0, 2, 0, 'yellow_concrete')
    v.set(0, 2, 1, 'air')
    v.set(0, 3, 1, 'glowstone') if False else v.set(0, 2, 3, 'lantern[hanging=true]') if False else None


@elem('Easter Eggs', 'Baumbart (Ent)', 3)
def ent(v, i):
    H = 16; w = 'dark_oak'
    for z in range(0, H):
        r = 2.4 - (z / H) * .6
        v.scheibe(0, 0, z, r, '%s_wood' % w)
    # Gesicht auf der Suedseite
    v.set(-1, 3, 10, 'lime_concrete') if False else None
    for dx in (-1, 1):
        v.set(dx, 2, 11, 'sea_lantern') if False else v.set(dx, 2, 11, 'jack_o_lantern[facing=south]') if False else v.set(dx, 2, 11, 'yellow_concrete')
    v.set(0, 2, 9, 'stripped_%s_log[axis=y]' % w); v.set(0, 3, 9, 'stripped_%s_log[axis=y]' % w) if False else None
    for dx in (-1, 0, 1): v.set(dx, 2, 8, 'oak_log[axis=x]')
    v.set(0, 2, 10, 'dark_oak_stairs[facing=south,half=bottom,shape=straight]') if False else v.set(0, 3, 10, 'dark_oak_wood')
    # Arme und Wurzelbeine
    for s in (-1, 1):
        for k in range(1, 6): v.set(s * (2 + k // 2), 0, 12 - k // 2 if False else 11 - k // 2, '%s_log[axis=x]' % w)
    for a in range(0, 360, 72):
        for r in range(2, 5): v.set(round(math.cos(math.radians(a)) * r), round(math.sin(math.radians(a)) * r), 0 if r < 4 else -0, '%s_log[axis=%s]' % (w, 'x' if a in (0, 180) else 'z'))
    v.ellipsoid(0, 0, H + 3, 7, 7, 4, 'oak_leaves[distance=1,persistent=true]', ero=.4)
    v.ellipsoid(2, 0, H + 1, 4, 4, 2.5, 'oak_leaves[distance=1,persistent=true]', ero=.4) if False else None
    # Moos und Efeu am Stamm
    for _ in range(20):
        x, y, z = rnd(v, -3, 3), rnd(v, -3, 3), rnd(v, 1, H - 2)
        if v.get(x, y, z) and v.get(x, y + 1, z) is None: v.set(x, y + 1, z, 'vine[north=true]')


@elem('Easter Eggs', 'Gandalfs Stab', 2)
def stab(v, i):
    for z in range(0, 6): v.set(0, 0, z, 'stripped_birch_log[axis=y]' if False else 'oak_fence')
    v.set(0, 0, 6, 'sea_lantern' if i == 0 else 'end_rod[facing=up]')
    v.set(1, 0, 5, 'oak_fence'); v.set(-1, 0, 5, 'oak_fence') if False else None
    for x in range(-2, 3):
        for y in range(-2, 3):
            if math.hypot(x, y) > .5 and v.r.random() < .45: v.set(x, y, 0, wahl(v, ['cobblestone', 'gravel', 'andesite']))


@elem('Easter Eggs', 'Bruecke von Khazad-dum', 1)
def khazaddum(v, i):
    D = 14; L = 20
    for x in range(-2, L + 3):
        for y in range(-5, 6):
            if 0 <= x <= L:
                for z in range(-1 - D, 1): v.set(x, y, z, 'air')
                v.set(x, y, -1 - D, 'lava')
            else: v.set(x, y, -1, 'deepslate_bricks')
    for x in range(0, L + 1):
        for y in (-5, 5):
            for z in range(-1 - D + 1, -1): v.set(x, y, z, 'deepslate' if v.r.random() < .8 else 'basalt[axis=y]')
    for x in range(0, L + 1):
        v.set(x, 0, -1, 'stone_bricks'); v.set(x, 0, -2, 'stone_bricks') if x in (0, L) else None
        v.set(x, -5, -1, 'polished_deepslate') if False else None
    for x in range(1, L):
        v.set(x, 0, -1, 'stone_brick_slab[type=top]') if False else None
    v.schild(-1, 0, 0, ['Ihr koennt', 'nicht', 'passieren!'], stehend_drehung=12)
    for x in (-1, L + 1):
        for z in range(0, 5): v.set(x, 5, z, 'polished_blackstone_bricks')
        v.set(x, 5, 5, 'lantern[hanging=false]')
    for z in range(-1 - D + 1, -1 - D + 4): v.set(L // 2, 0, z, 'stone_bricks') if False else None


@elem('Easter Eggs', 'Smaugs Hort', 2)
def hort(v, i):
    v.box(-8, -8, -1, 8, 8, 8, 'deepslate', hohl=True)
    for x in range(-7, 8):
        for y in range(-7, 8):
            h = max(0, 3 - int(math.hypot(x, y) * .45) + rnd(v, 0, 1))
            for z in range(0, h): v.set(x, y, z, wahl(v, ['gold_block', 'raw_gold_block', 'gold_block', 'yellow_concrete_powder']))
    v.set(0, 0, 4, 'chest[facing=south]')
    for dx, dy in ((2, 1), (-3, 2), (4, -3)): v.set(dx, dy, 4, wahl(v, ['gold_block', 'emerald_block', 'diamond_block']))
    for x in range(-1, 2): v.fill(x, 8, 0, x, 8, 3, 'air')
    v.set(0, 8, 0, 'air')
    for _ in range(10): v.put(rnd(v, -6, 6), rnd(v, -6, 6), 4, wahl(v, ['bone_block[axis=y]', 'skeleton_skull[rotation=0]']))
    for k in range(-4, 9): v.set(0, k, 0, 'gold_block') if False else None
    for y in range(8, 14): v.fill(-1, y, 0, 1, y, 2, 'air'); v.fill(-2, y, -1, 2, y, -1, 'stone')


@elem('Easter Eggs', 'Hobbit-Geheimtuer im Huegel', 2)
def geheimtuer(v, i):
    v.ellipsoid(0, 0, 0, 5, 4, 4, 'dirt', nur_oben=True); gras_oben(v)
    for dx in range(-2, 3):
        for z in range(0, 5):
            d = math.hypot(dx, z - 2)
            if d <= 2.2: v.set(dx, 3, z, 'green_terracotta' if d < 1.6 else 'spruce_planks')
    v.set(0, 4, 2, 'lightning_rod[facing=south]') if False else v.set(1, 4, 2, 'lightning_rod[facing=south]')
    v.schild(0, 5, 0, ['Kein Zutritt', 'ausser fuer', 'Hobbits'], stehend_drehung=8)
    for k in range(3): v.set(-3 + k, 5, 0, wahl(v, ['sweet_berry_bush[age=3]', 'poppy', 'dandelion']))
