"""Elemente: Waldboden, Totholz, Gestein und Gelaendeformen."""
import math

from katalog import elem, rnd, uni, wahl, gras_oben, rand_scheibe, baum_vox
from voxel import stairs, slab

HOLZ = ['oak', 'spruce', 'birch', 'dark_oak']
STEIN = ['stone', 'andesite', 'granite', 'diorite']


def pilze(v, x, y, z, p=.4):
    if v.r.random() < p:
        v.put(x, y, z, wahl(v, ['brown_mushroom', 'red_mushroom']))


# ---------------------------------------------------------------- Wald und Totholz
@elem('Waldboden und Totholz', 'Umgestuerzter Stamm', 8)
def umgestuerzt(v, i):
    h = wahl(v, HOLZ); L = rnd(v, 6, 13); w = 2 if (i % 3 == 0) else 1
    for x in range(L):
        for dy in range(w):
            for dz in range(w):
                v.set(x, dy, dz, '%s_log[axis=x]' % h)
        if v.r.random() < .35:
            v.put(x, -1 if v.r.random() < .5 else w, 0, '%s_log[axis=z]' % h)
    # Wurzelteller am Fussende
    for y in range(-3, 4 + w - 1):
        for z in range(0, 5):
            d = math.hypot(y - (w - 1) / 2, z - 2)
            if d <= 2.7 and v.r.random() < .9:
                v.set(-1, y, z, wahl(v, ['dirt', 'coarse_dirt', 'rooted_dirt', 'dirt', '%s_log[axis=x]' % h]))
    for y in range(-2, 3 + w):
        v.set(0, y, -1, 'air'); v.set(-1, y, -1, 'air')
        if y in (-2, 2 + w):
            continue
        v.set(-1, y, -2, 'air')
    for _ in range(rnd(v, 2, 4)):                           # Aststuempfe
        x = rnd(v, 2, L - 1)
        for k in range(rnd(v, 1, 2)):
            v.put(x, -1 + (w + 1) * (_ % 2), 0 + k, '%s_log[axis=y]' % h)
    for x in range(1, L):
        if v.r.random() < .4: v.put(x, 0, w, 'moss_carpet')
        pilze(v, x, w + 1 if False else -1, 0, .1)
    if i % 2: [v.put(rnd(v, 1, L - 1), rnd(v, -2, w + 1), 0, 'fern') for _ in range(5)]


@elem('Waldboden und Totholz', 'Baumstumpf', 8)
def stumpf(v, i):
    h = wahl(v, HOLZ); R = [1.2, 1.8, 2.4, 3.0, 1.5, 2.1, 2.8, 3.6][i % 8]
    hoch = rnd(v, 1, 3) + (1 if R > 2.5 else 0)
    # Stamm mit zackiger Oberkante: Rinde (log mit Seiten) aussen, Jahresringe (entrindet) oben, innen morsch
    for x in range(-5, 6):
        for y in range(-5, 6):
            d = math.hypot(x, y)
            if d <= R + .2:
                top = hoch + (1 if d > R - 1 and v.r.random() < .5 else 0) - (1 if d < R * .5 and v.r.random() < .5 and R > 2 else 0)
                for z in range(0, max(top, 1)):
                    v.set(x, y, z, '%s_log[axis=y]' % h)
                v.set(x, y, max(top, 1) - 1, 'stripped_%s_log[axis=y]' % h if int(d * 1.2) % 2 == 0 else '%s_wood' % h)
    if R > 2:
        for x in range(-1, 2):
            for y in range(-1, 2):
                if v.r.random() < .6: v.set(x, y, hoch - 1, 'moss_block' if v.r.random() < .5 else 'rooted_dirt')
    # Wurzelanlaeufe, die ueber den Boden greifen und sich im Boden verlieren
    for k in range(rnd(v, 3, 6)):
        a = v.r.random() * 6.283; L = int(R + rnd(v, 2, 4))
        for r in range(int(R) - 1, L):
            x, y = round(math.cos(a) * r), round(math.sin(a) * r)
            if math.hypot(x, y) > R: v.put(x, y, 0 if r < L - 2 else -1, '%s_log[axis=%s]' % (h, 'x' if abs(math.cos(a)) > .7 else 'z'))
            v.put(x, y, -1, 'rooted_dirt') if r < L - 1 else None
    # Baumpilze (Konsolen) und Moos an der Flanke, Schoesslinge, Farn
    for k in range(rnd(v, 1, 3)):
        a = v.r.random() * 6.283; x, y = round(math.cos(a) * (R + 1)), round(math.sin(a) * (R + 1))
        v.put(x, y, rnd(v, 0, max(hoch - 1, 0)), wahl(v, ['brown_mushroom_block[up=true,down=false,north=true,south=true,east=true,west=true]', 'brown_mushroom', 'red_mushroom']))
    for _ in range(rnd(v, 3, 6)):
        a = v.r.random() * 6.283; r = R + 1 + v.r.random() * 2
        v.put(round(math.cos(a) * r), round(math.sin(a) * r), 0, wahl(v, ['fern', 'short_grass', 'brown_mushroom', 'oak_sapling[stage=0]', 'moss_carpet', 'red_mushroom']))
    for x in range(-int(R) - 2, int(R) + 3):
        for y in range(-int(R) - 2, int(R) + 3):
            if math.hypot(x, y) < R + 2.2 and v.r.random() < .35 and (x, y, -1) not in v.b: v.set(x, y, -1, wahl(v, ['podzol', 'coarse_dirt', 'rooted_dirt', 'moss_block']))
    if v.r.random() < .5:
        for z in range(1, hoch): v.put(round(R) + 0, 0, z, 'vine[west=true]')


@elem('Waldboden und Totholz', 'Lichtung mit Stuempfen', 4)
def stumpflichtung(v, i):
    for _ in range(rnd(v, 5, 8)):
        x, y = rnd(v, -6, 6), rnd(v, -6, 6)
        h = wahl(v, ['oak', 'oak', 'spruce', 'birch'])
        for z in range(rnd(v, 1, 3)): v.set(x, y, z, '%s_log' % h)
        v.set(x, y, 0, '%s_log' % h)
    ax = rnd(v, -4, 0); h = wahl(v, HOLZ)
    for x in range(ax, ax + rnd(v, 6, 9)): v.set(x, rnd(v, 3, 4) if False else 4, 0, '%s_log[axis=x]' % h)
    for _ in range(14): v.put(rnd(v, -7, 7), rnd(v, -7, 7), 0, wahl(v, ['fern', 'short_grass', 'brown_mushroom', 'large_fern[half=lower]']))


@elem('Waldboden und Totholz', 'Hohler Stamm', 5)
def hohlerstamm(v, i):
    h = wahl(v, ['oak', 'dark_oak', 'spruce']); L = rnd(v, 6, 10)
    for x in range(L):
        for y in range(-2, 3):
            for z in range(0, 5):
                d = math.hypot(y, z - 2)
                if d <= 2.3: v.set(x, y, z, '%s_log[axis=x]' % h)
                if d <= 1.1: v.set(x, y, z, 'air')
    for x in range(L): v.set(x, 0, 1, 'air')
    for z in range(5):
        for y in range(-1, 2):
            if math.hypot(y, z - 2) <= 1.1: v.set(L, y, z, 'air')
    for x in range(1, L):
        if v.r.random() < .5: v.put(x, rnd(v, -1, 1), 3, 'moss_carpet') if False else None
        pilze(v, x, rnd(v, -1, 1), 1, .25)
    for x in range(L): v.put(x, wahl(v, [-1, 1]), 2, 'moss_carpet') if v.r.random() < .3 and False else None


@elem('Waldboden und Totholz', 'Astwerk', 6)
def astwerk(v, i):
    h = wahl(v, HOLZ)
    for _ in range(rnd(v, 8, 14)):
        x, y = rnd(v, -4, 4), rnd(v, -4, 4); L = rnd(v, 1, 4); ax = wahl(v, 'xz')
        for k in range(L):
            v.put(x + (k if ax == 'x' else 0), y + (k if ax == 'z' else 0), 0, '%s_log[axis=%s]' % (h, ax))
    for _ in range(6): v.put(rnd(v, -5, 5), rnd(v, -5, 5), 0, wahl(v, ['fern', 'dead_bush', 'brown_mushroom']))


@elem('Waldboden und Totholz', 'Nadelteppich', 5)
def nadelteppich(v, i):
    fl = rand_scheibe(v, 0, 0, uni(v, 4, 7), wob=.35)
    for x, y in fl:
        v.set(x, y, -1, 'podzol' if v.r.random() < .85 else 'coarse_dirt')
        if v.r.random() < .12: v.set(x, y, 0, wahl(v, ['fern', 'brown_mushroom', 'short_grass']))


@elem('Waldboden und Totholz', 'Moospolster', 5)
def moospolster(v, i):
    for x, y in rand_scheibe(v, 0, 0, uni(v, 3, 6), wob=.4):
        v.set(x, y, -1, 'moss_block')
        r = v.r.random()
        if r < .5: v.set(x, y, 0, 'moss_carpet')
        elif r < .56: v.set(x, y, 0, wahl(v, ['azalea', 'flowering_azalea']))
        elif r < .62: v.set(x, y, 0, 'fern')


@elem('Waldboden und Totholz', 'Farnfeld', 5)
def farnfeld(v, i):
    for x, y in rand_scheibe(v, 0, 0, uni(v, 5, 8), wob=.3):
        r = v.r.random()
        if r < .35: v.set(x, y, 0, 'fern')
        elif r < .5: v.set(x, y, 0, 'large_fern[half=lower]'); v.set(x, y, 1, 'large_fern[half=upper]')


@elem('Waldboden und Totholz', 'Hexenring', 4)
def hexenring(v, i):
    r = uni(v, 3, 5); n = int(r * 7); pil = ['red_mushroom'] if i % 2 else ['brown_mushroom']
    for k in range(n):
        a = k / n * 6.283
        x, y = round(math.cos(a) * r), round(math.sin(a) * r)
        v.set(x, y, -1, 'podzol'); v.set(x, y, 0, wahl(v, pil))
    for x in range(-2, 3):
        for y in range(-2, 3):
            if v.r.random() < .3: v.set(x, y, 0, 'short_grass')


@elem('Waldboden und Totholz', 'Riesenpilz', 5)
def riesenpilz(v, i):
    hoch = rnd(v, 3, 6); r = rnd(v, 2, 3); cap = 'red_mushroom_block' if i % 2 == 0 else 'brown_mushroom_block'
    for z in range(hoch): v.set(0, 0, z, 'mushroom_stem')
    for x in range(-r, r + 1):
        for y in range(-r, r + 1):
            d = math.hypot(x, y)
            if d <= r + .3: v.set(x, y, hoch, cap)
            if r - 1.2 <= d <= r + .3 and d > 1: v.set(x, y, hoch - 1, cap)
    for _ in range(5): pilze(v, rnd(v, -4, 4), rnd(v, -4, 4), 0, 1)


@elem('Waldboden und Totholz', 'Beerenstrauch', 5)
def beerenstrauch(v, i):
    for _ in range(rnd(v, 3, 7)):
        v.set(rnd(v, -2, 2), rnd(v, -2, 2), 0, 'sweet_berry_bush[age=%d]' % rnd(v, 2, 3))
    for _ in range(3): v.put(rnd(v, -3, 3), rnd(v, -3, 3), 0, 'fern')


@elem('Waldboden und Totholz', 'Brombeerhecke', 5)
def brombeere(v, i):
    x, y = 0, 0; L = rnd(v, 8, 14); ph = uni(v, 0, 6)
    for k in range(L):
        y = round(math.sin(ph + k * .5) * 1.5)
        for dy in range(0, 2):
            v.set(k, y + dy, 0, 'jungle_leaves[distance=1,persistent=true]')
            if v.r.random() < .6: v.set(k, y + dy, 1, 'jungle_leaves[distance=1,persistent=true]')
        v.set(k, y - 1, 0, 'sweet_berry_bush[age=3]') if v.r.random() < .5 else None


@elem('Waldboden und Totholz', 'Heide', 5)
def heide(v, i):
    pal = [['allium', 'dead_bush', 'fern'], ['pink_petals[flower_amount=3,facing=north]', 'allium', 'sweet_berry_bush[age=1]'], ['lilac[half=lower]', 'fern', 'dead_bush']][i % 3]
    for x, y in rand_scheibe(v, 0, 0, uni(v, 5, 8), wob=.35):
        v.set(x, y, -1, wahl(v, ['coarse_dirt', 'coarse_dirt', 'podzol', 'grass_block']))
        if v.r.random() < .4:
            b = wahl(v, pal)
            v.set(x, y, 0, b)
            if b.startswith('lilac'): v.set(x, y, 1, 'lilac[half=upper]')


@elem('Waldboden und Totholz', 'Unterholz und Straeucher', 8)
def unterholz(v, i):
    art = i % 4
    if art == 0:     # Haselstrauch
        for _ in range(3): v.ellipsoid(rnd(v, -1, 1), rnd(v, -1, 1), 1.2, 1.6, 1.6, 1.4, 'oak_leaves[distance=1,persistent=true]', ero=.4)
        v.set(0, 0, 0, 'oak_log')
    elif art == 1:   # Wacholder
        for z in range(0, 4):
            r = 1.6 - z * .35
            v.scheibe(0, 0, z, max(.5, r), 'spruce_leaves[distance=1,persistent=true]', ero=.3)
    elif art == 2:   # Holunder
        v.ellipsoid(0, 0, 1.4, 2, 2, 1.5, 'flowering_azalea_leaves[distance=1,persistent=true]', ero=.4)
        v.set(0, 0, 0, 'oak_log')
    else:            # Ginsterbusch niedrig
        v.ellipsoid(0, 0, .6, 2, 1.6, 1.1, 'azalea_leaves[distance=1,persistent=true]', ero=.5)


@elem('Waldboden und Totholz', 'Hecke', 5)
def hecke(v, i):
    L = rnd(v, 8, 16); ph = uni(v, 0, 6)
    for k in range(L):
        y = round(math.sin(ph + k * .2) * 1.0)
        v.set(k, y, 0, 'oak_leaves[distance=1,persistent=true]')
        if v.r.random() < .9: v.set(k, y, 1, 'oak_leaves[distance=1,persistent=true]')
        if v.r.random() < .4: v.set(k, y, 2, 'oak_leaves[distance=1,persistent=true]')
        if v.r.random() < .15: v.set(k, y + 1, 0, 'oak_leaves[distance=1,persistent=true]')
    if i % 2:        # Knick: Erdwall mit Hecke und Baeumchen
        for k in range(L):
            y = round(math.sin(ph + k * .2) * 1.0)
            v.set(k, y, -1, 'dirt'); v.set(k, y + 1, -1, 'grass_block'); v.set(k, y - 1, -1, 'grass_block')
            v.set(k, y, 0, 'grass_block') if False else None
    if i % 3 == 0:
        v.einfuegen(baum_vox('blossom', i), L // 2, 0, 2)


@elem('Waldboden und Totholz', 'Blumenwiese', 8)
def blumenwiese(v, i):
    pal = [['cornflower', 'azure_bluet', 'lily_of_the_valley'], ['poppy', 'poppy', 'cornflower'], ['oxeye_daisy', 'dandelion', 'azure_bluet'],
           ['red_tulip', 'orange_tulip', 'pink_tulip', 'white_tulip'], ['allium', 'allium', 'lily_of_the_valley'],
           ['dandelion', 'dandelion', 'oxeye_daisy'], ['poppy', 'oxeye_daisy', 'cornflower', 'dandelion', 'azure_bluet', 'allium'],
           ['lilac[half=lower]', 'peony[half=lower]', 'rose_bush[half=lower]']][i % 8]
    for x, y in rand_scheibe(v, 0, 0, uni(v, 5, 8), wob=.3):
        r = v.r.random()
        if r < .5:
            b = wahl(v, pal)
            v.set(x, y, 0, b)
            if b.endswith('[half=lower]'): v.set(x, y, 1, b.replace('lower', 'upper'))
        elif r < .75: v.set(x, y, 0, 'short_grass')


# ---------------------------------------------------------------- Gestein
def fels_block(v, i):
    return wahl(v, STEIN) if i % 4 else 'cobblestone'


@elem('Gestein und Gelaende', 'Findling', 10)
def findling(v, i):
    r = [1.8, 2.2, 2.6, 3.0, 3.6, 4.2, 2.0, 3.2, 4.6, 5.5][i % 10]; m = wahl(v, ['stone', 'andesite', 'granite', 'stone', 'diorite'])
    # Hauptkoerper aus zwei bis drei verschmolzenen, unregelmaessigen Ellipsoiden mit Schichtung
    for k in range(rnd(v, 2, 3)):
        ox, oy = rnd(v, -int(r * .4), int(r * .4)), rnd(v, -int(r * .4), int(r * .4))
        rr = r * uni(v, .6, 1.0)
        v.ellipsoid(ox, oy, rr * .25, rr * uni(v, 1.0, 1.3), rr * uni(v, .8, 1.1), rr * .8, m, ero=.4)
    for (x, y, z), b in list(v.b.items()):
        if z >= 0 and z % 3 == 1 and v.r.random() < .55: v.b[(x, y, z)] = 'andesite' if m == 'stone' else 'stone'     # Schichtbaender
        elif v.r.random() < .1: v.b[(x, y, z)] = wahl(v, ['cobblestone', 'tuff', 'mossy_cobblestone'])
    top = {}
    for (x, y, z) in v.b: top[(x, y)] = max(top.get((x, y), -9), z)
    for (x, y), z in top.items():
        if z >= 1 and v.r.random() < .42: v.b[(x, y, z)] = wahl(v, ['moss_block', 'mossy_cobblestone'])
        elif v.r.random() < .3: v.put(x, y, z + 1, 'moss_carpet')
    # Ringsum aufgewuehlter Boden, Geroell, Gras und Blumen im Windschatten
    for x in range(-int(r) - 3, int(r) + 4):
        for y in range(-int(r) - 3, int(r) + 4):
            d = math.hypot(x, y)
            if r * .8 < d < r + 2.5 and v.r.random() < .5: v.put(x, y, -1, wahl(v, ['coarse_dirt', 'gravel', 'podzol']))
            if r * .9 < d < r + 3 and v.r.random() < .22: v.put(x, y, 0, wahl(v, ['cobblestone', 'stone_slab[type=bottom]', 'fern', 'short_grass', 'poppy', 'dandelion', 'cobblestone', 'mossy_cobblestone_slab[type=bottom]']))
    for p in [p for p, b in v.b.items() if p[2] < -1]: v.b.pop(p)


@elem('Gestein und Gelaende', 'Steingruppe', 5)
def steingruppe(v, i):
    for k in range(rnd(v, 3, 6)):
        x, y = rnd(v, -5, 5), rnd(v, -5, 5); r = uni(v, .9, 2.4)
        v.ellipsoid(x, y, r * .2, r, r * uni(v, .8, 1.1), r * .7, wahl(v, STEIN), ero=.35, zmin=0)
    for _ in range(8): v.put(rnd(v, -6, 6), rnd(v, -6, 6), 0, wahl(v, ['cobblestone', 'andesite', 'gravel']))


@elem('Gestein und Gelaende', 'Geroellfeld', 5)
def geroell(v, i):
    for x, y in rand_scheibe(v, 0, 0, uni(v, 6, 9), wob=.3):
        v.set(x, y, -1, wahl(v, ['gravel', 'gravel', 'andesite', 'stone']))
        r = v.r.random()
        if r < .25: v.set(x, y, 0, wahl(v, ['cobblestone', 'andesite', 'stone', 'gravel']))
        elif r < .32: v.set(x, y, 0, slab(wahl(v, ['cobblestone', 'andesite', 'stone'])))
        elif r < .035 + .3 and v.r.random() < .3: v.set(x, y, 1, 'cobblestone')


@elem('Gestein und Gelaende', 'Felsnadel', 6)
def felsnadel(v, i):
    H = rnd(v, 8, 16); r0 = uni(v, 2.4, 3.6); lean = uni(v, -1, 1) * 2; ph = uni(v, 0, 6)
    baender = ['stone', 'andesite', 'tuff', 'stone', 'granite', 'stone']
    for z in range(0, H):
        t = z / H; r = r0 * (1 - t) ** .7 + .6
        cx = lean * t * t; m = baender[(z // 2 + i) % len(baender)]
        v.scheibe(cx, 0, z, r, m, ero=.35)
    v.set(round(lean), 0, H, 'stone')
    for z in range(0, 3): v.scheibe(0, 0, z, r0 + 1.2, wahl(v, ['stone', 'cobblestone']), ero=.3)


@elem('Gestein und Gelaende', 'Felsbogen', 4)
def felsbogen(v, i):
    a = rnd(v, 6, 8); hh = rnd(v, 7, 9); d = rnd(v, 3, 4)
    for x in range(-a - 3, a + 4):
        for z in range(0, hh + 4):
            e = (x / (a + 2.2)) ** 2 + (z / (hh + 0.0)) ** 2
            inn = (x / (a - 1.0)) ** 2 + (z / (hh - 2.0)) ** 2
            if e <= 1 and inn > 1 and z >= 0:
                for y in range(-d // 2, d // 2 + 1):
                    if v.r.random() < .97: v.set(x, y, z, wahl(v, ['stone', 'stone', 'andesite', 'tuff']))
    for x in range(-a - 3, a + 4):
        v.put(x, 0, hh + 1, 'moss_carpet') if v.get(x, 0, hh) else None


@elem('Gestein und Gelaende', 'Felsueberhang', 4)
def ueberhang(v, i):
    v.ellipsoid(0, 0, 0, 7, 5, 8, 'stone', ero=.3, zmin=0)
    for x in range(-8, 9):
        for y in range(-1, 6):
            for z in range(0, 5):
                if ((x / 5.5) ** 2 + ((y - 3) / 3.5) ** 2 + ((z - 0.5) / 3.5) ** 2) < 1: v.set(x, y, z, 'air')
    for p, b in list(v.b.items()):
        if b == 'stone' and v.r.random() < .25: v.b[p] = wahl(v, ['andesite', 'tuff', 'mossy_cobblestone'])
    for (x, y, z), b in list(v.b.items()):
        if z == 5 and b != 'air' and v.r.random() < .3: v.put(x, y + 1 if False else y, z + 1, 'moss_carpet')


@elem('Gestein und Gelaende', 'Steinmann (Cairn)', 5)
def cairn(v, i):
    H = rnd(v, 4, 8)
    # Gestapelte Platten, nach oben kleiner, leicht versetzt, mit einem Fels als Spitze
    ox = oy = 0
    for z in range(H):
        rr = max(.7, 2.4 - z * .32)
        ox += rnd(v, -1, 1) if z > 1 and z % 2 == 0 else 0
        for x in range(-3, 4):
            for y in range(-3, 4):
                if math.hypot(x - ox * .3, y - oy * .3) <= rr and v.r.random() < .93:
                    m = wahl(v, ['cobblestone', 'stone', 'andesite', 'mossy_cobblestone', 'diorite'])
                    v.set(x, y, z, m if z % 2 == 0 else wahl(v, ['stone_slab[type=bottom]', 'andesite_slab[type=bottom]', 'cobblestone_slab[type=bottom]']) if v.r.random() < .5 else m)
    v.set(round(ox * .3), 0, H, wahl(v, ['stone', 'andesite'])); v.set(round(ox * .3), 0, H + 1, 'stone_button[face=floor,facing=north]') if False else None
    # Fussring aus kleinen Steinen, Moos, Weg dahin, Stock mit Band (Wegmarke)
    for a in range(0, 360, 20):
        x, y = round(math.cos(math.radians(a)) * 3.6), round(math.sin(math.radians(a)) * 3.6)
        if v.r.random() < .5: v.put(x, y, 0, wahl(v, ['cobblestone', 'mossy_cobblestone', 'stone_slab[type=bottom]', 'gravel']))
        v.put(x, y, -1, wahl(v, ['gravel', 'coarse_dirt']))
    if i % 2: 
        for z in range(0, 4): v.put(4, 0, z, 'oak_fence')
        v.put(4, 0, 4, 'red_wool')


@elem('Gestein und Gelaende', 'Menhir', 6)
def menhir(v, i):
    H = rnd(v, 5, 9); w = 2 if i % 3 == 0 else 1; m = wahl(v, ['stone', 'andesite', 'granite', 'cobblestone'])
    lean = uni(v, -.6, .6)
    # Unregelmaessiger Monolith: Breite wechselt, oben spitz, leicht schief
    for z in range(H):
        sx = round(lean * z / 3)
        breite = w + (1 if z < 2 else 0) - (1 if z > H - 2 and w > 1 else 0)
        for dx in range(-(1 if z < 2 else 0), breite):
            for dy in range(-(1 if z < 2 and w > 1 else 0), w):
                if v.r.random() < .96: v.set(sx + dx, dy, z, m if v.r.random() > .12 else wahl(v, ['mossy_cobblestone', 'andesite', 'tuff']))
    # Ritzzeichen (Runen) auf der Suedseite, Moos auf der Nordseite
    zt = H - 3
    for k, z in enumerate(range(2, zt)):
        if k % 2 == 0: v.set(round(lean * z / 3), w, z, 'chiseled_stone_bricks') if False else v.set(round(lean * z / 3) + (w - 1), w - 1, z, 'smooth_stone')
    for z in range(1, H - 1):
        if v.r.random() < .4: v.put(round(lean * z / 3), -1, z, 'vine[south=true]')
    v.put(round(lean * (H - 1) / 3), 0, H, 'moss_carpet')
    # Basis mit Stuetzsteinen, Gras, Blumen und Opfergaben
    for _ in range(5):
        a = v.r.random() * 6.283; r = 1.8 + v.r.random() * 1.2
        v.put(round(math.cos(a) * r), round(math.sin(a) * r), 0, wahl(v, ['cobblestone', 'mossy_cobblestone', 'stone_slab[type=bottom]', 'andesite']))
    for a in range(0, 360, 30):
        x, y = round(math.cos(math.radians(a)) * 3), round(math.sin(math.radians(a)) * 3)
        v.put(x, y, 0, wahl(v, ['fern', 'short_grass', 'poppy', 'dandelion', 'azure_bluet', 'candle[candles=1,lit=false]'])) if v.r.random() < .5 else None
        v.put(x, y, -1, wahl(v, ['coarse_dirt', 'podzol', 'moss_block'])) if v.r.random() < .5 else None


@elem('Gestein und Gelaende', 'Steinkreis', 4)
def steinkreis(v, i):
    n = rnd(v, 7, 11); R = uni(v, 5, 8)
    for k in range(n):
        a = k / n * 6.283; x, y = round(math.cos(a) * R), round(math.sin(a) * R)
        H = rnd(v, 2, 4)
        for z in range(H): v.set(x, y, z, wahl(v, ['stone', 'andesite', 'mossy_cobblestone']))
    if i % 2 == 0:   # Altarstein in der Mitte
        v.fill(-1, 0, 0, 1, 1, 0, 'stone'); v.fill(-1, 0, 1, 1, 1, 1, 'polished_andesite')
    else:
        v.set(0, 0, -1, 'campfire[lit=false]') if False else v.set(0, 0, 0, 'campfire[lit=true]')
        for k in range(8): v.set(round(math.cos(k * .785) * 1.8), round(math.sin(k * .785) * 1.8), 0, 'cobblestone')


@elem('Gestein und Gelaende', 'Dolmen', 3)
def dolmen(v, i):
    for x in (-3, 0, 3):
        for z in range(3): v.set(x, -2, z, 'stone'); v.set(x, 2, z, 'stone')
    v.fill(-4, -2, 3, 4, 2, 3, 'stone')
    for x in range(-4, 5):
        for y in range(-2, 3):
            if v.r.random() < .25: v.set(x, y, 4, 'moss_carpet')


@elem('Gestein und Gelaende', 'Huegelgrab', 4)
def huegelgrab(v, i):
    rx, ry, h = 8, 6, 5
    v.ellipsoid(0, 0, 0, rx, ry, h, 'dirt', nur_oben=True)
    gras_oben(v)
    for x in range(-rx - 1, rx + 2):
        for y in range(-ry - 1, ry + 2):
            if v.get(x, y, 0) == 'dirt': v.b[(x, y, 0)] = 'grass_block' if v.get(x, y, 1) is None else 'dirt'
    # Eingang im Sueden: zwei Pfosten mit Sturz
    for z in range(3):
        v.set(-1, ry - 1, z, 'stone_bricks'); v.set(1, ry - 1, z, 'stone_bricks')
    v.fill(-2, ry - 1, 3, 2, ry - 1, 3, 'stone_bricks')
    # Gang und Kammer
    for y in range(ry - 3, 0, -1):
        for x in range(-1 + 1, 1):
            for z in range(0, 3): v.set(0, y, z, 'air')
    v.box(-2, -3, -1, 2, 1, 3, 'stone_bricks', hohl=True)
    v.fill(-1, -2, 0, 1, 0, 2, 'air')
    v.fill(-1, -3, 0, 1, -3, 0, 'stone_brick_slab[type=bottom]')
    v.set(0, 0, 0, 'air'); v.set(0, 1, 1, 'air')
    for z in range(0, 3): v.set(0, 1, z, 'air')
    v.set(0, 1, 0, 'air')
    v.set(0, -1, 0, 'chest[facing=south]')
    for _ in range(6): v.put(rnd(v, -5, 5), rnd(v, 2, 7), 1, wahl(v, ['allium', 'oxeye_daisy', 'poppy'])) if False else None


@elem('Gestein und Gelaende', 'Doline', 5)
def doline(v, i):
    R = uni(v, 5, 8); D = rnd(v, 3, 6); wasser = i % 2 == 1
    for x in range(-int(R) - 2, int(R) + 3):
        for y in range(-int(R) - 2, int(R) + 3):
            d = math.hypot(x, y)
            if d <= R:
                t = d / R; tiefe = int(D * (1 - t * t) + .5)
                for z in range(-1 - tiefe, 0 + 3): v.set(x, y, z, 'air')
                if tiefe >= 1:
                    v.set(x, y, -1 - tiefe, wahl(v, ['stone', 'gravel', 'mossy_cobblestone']) if d > 2 or not wasser else 'clay')
            elif d <= R + 1.8:
                v.set(x, y, -1, wahl(v, ['stone', 'andesite', 'grass_block']))
                if v.r.random() < .3: v.set(x, y, 0, 'stone') if False else None
    if wasser:
        # Wasserspiegel auf der Hoehe, in der die Mulde 55 % des Radius breit ist; nur Zellen, deren Boden darunter liegt, werden gefuellt.
        RW = R * .55
        WL = -1 - int(D * (1 - .55 ** 2) + .5)
        for x in range(-int(R), int(R) + 1):
            for y in range(-int(R), int(R) + 1):
                d = math.hypot(x, y)
                if d <= RW:
                    zf = -1 - int(D * (1 - (d / R) ** 2) + .5)
                    for z in range(zf + 1, WL + 1): v.set(x, y, z, 'water')
    for _ in range(10):
        a = uni(v, 0, 6.28); d = uni(v, 1, R * .9)
        v.put(round(math.cos(a) * d), round(math.sin(a) * d), -1 - int(D * (1 - (d / R) ** 2) + .5) + 1, wahl(v, ['fern', 'moss_carpet', 'brown_mushroom']))


@elem('Gestein und Gelaende', 'Hoehleneingang', 5)
def hoehle(v, i):
    v.ellipsoid(0, 0, 0, 9, 7, 7, 'stone', ero=.25, nur_oben=True)
    for p, b in list(v.b.items()):
        if v.r.random() < .25: v.b[p] = wahl(v, ['andesite', 'tuff', 'cobblestone', 'mossy_cobblestone'])
    top = {}
    for (x, y, z) in v.b: top[(x, y)] = max(top.get((x, y), -9), z)
    for (x, y), z in top.items():
        if v.r.random() < .6: v.set(x, y, z + 1, 'moss_carpet') if v.r.random() < .5 else v.set(x, y, z, 'grass_block')
    for y in range(2, 8):
        for x in range(-2, 3):
            for z in range(0, 4):
                if not (abs(x) == 2 and z == 3) and not (abs(x) == 2 and z == 0 and False): v.set(x, y, z, 'air')
    for y in range(-2, 8):
        for x in range(-3, 4):
            for z in range(0, 4):
                if y < 2 and abs(x) <= 1 and z < 3: v.set(x, y, z, 'air')
    for y in range(-5, 3):
        for x in range(-2, 3):
            for z in range(0, 4):
                if y < 0: v.set(x, y, z, 'air')
    # Hoehleneingang nach Sueden offen: Boden im Inneren
    for y in range(-6, 8):
        for x in range(-2, 3): v.set(x, y, -1, wahl(v, ['stone', 'gravel', 'coarse_dirt']))
    v.set(0, 5, 0, 'cobweb') if i % 2 else None
    for _ in range(3): v.put(rnd(v, -1, 1), rnd(v, -4, 4), 0, wahl(v, ['bone_block[axis=y]', 'brown_mushroom'])) if i % 2 == 0 else None


@elem('Gestein und Gelaende', 'Spalte', 4)
def spalte(v, i):
    L = rnd(v, 12, 18); D = rnd(v, 6, 10); w = rnd(v, 1, 2); ph = uni(v, 0, 6)
    for x in range(L):
        cy = round(math.sin(ph + x * .3) * 1.5)
        for y in range(cy - w, cy + w + 1):
            for z in range(-1 - D, 3): v.set(x, y, z, 'air')
        for y in (cy - w - 1, cy + w + 1):
            v.set(x, y, -1, wahl(v, ['stone', 'andesite', 'mossy_cobblestone']))
            if v.r.random() < .4: v.set(x, y, 0, wahl(v, ['stone', 'cobblestone']))
        for z in range(-1 - D, -1):
            for y in (cy - w - 1, cy + w + 1): v.set(x, y, z, wahl(v, ['stone', 'stone', 'andesite']))
        v.set(x, cy, -1 - D, 'stone')
    for x in range(L): v.put(x, wahl(v, [-1, 1]), -D, 'moss_carpet') if False else None


@elem('Gestein und Gelaende', 'Basaltsaeulen', 4)
def basalt(v, i):
    for x in range(-5, 6):
        for y in range(-5, 6):
            if (x + y) % 2 == 0 or v.r.random() < .3:
                d = math.hypot(x, y)
                if d <= 5:
                    hh = max(0, int(6 - d * .9 + v.r.randint(-2, 2)))
                    for z in range(hh): v.set(x, y, z, 'basalt[axis=y]' if z < hh - 1 else 'smooth_basalt')
    for _ in range(6): v.put(rnd(v, -6, 6), rnd(v, -6, 6), 0, 'basalt[axis=y]')


@elem('Gestein und Gelaende', 'Tropfsteinhoehle', 3)
def tropfstein(v, i):
    v.box(-6, -6, -1, 6, 6, 6, 'stone', hohl=False)
    v.fill(-5, -5, 0, 5, 5, 4, 'air')
    for x in range(-5, 6):
        for y in range(-5, 6):
            if v.r.random() < .12:
                n = rnd(v, 1, 3)
                v.set(x, y, 5, 'dripstone_block')
                for k in range(n):
                    t = 'tip' if k == n - 1 else ('base' if k == 0 and n > 1 else 'middle')
                    v.set(x, y, 4 - k, 'pointed_dripstone[thickness=%s,vertical_direction=down]' % ('tip' if k == n - 1 else 'frustum' if k == n - 2 else 'base'))
            if v.r.random() < .08:
                n = rnd(v, 1, 3); v.set(x, y, -1, 'dripstone_block')
                for k in range(n):
                    v.set(x, y, k, 'pointed_dripstone[thickness=%s,vertical_direction=up]' % ('tip' if k == n - 1 else 'frustum' if k == n - 2 else 'base'))
    v.fill(-1, 6, 0, 1, 6, 2, 'air'); v.fill(-1, 5, 0, 1, 5, 2, 'air')
    for x in range(-3, 4):
        for y in range(-3, 4):
            if v.r.random() < .15: v.set(x, y, 0, 'moss_carpet')


@elem('Gestein und Gelaende', 'Eisspitzen', 4)
def eisspitzen(v, i):
    for _ in range(rnd(v, 6, 10)):
        x, y = rnd(v, -4, 4), rnd(v, -4, 4); H = rnd(v, 4, 12); r0 = uni(v, 1.0, 1.9)
        for z in range(H):
            r = r0 * (1 - z / H)
            v.scheibe(x, y, z, max(.4, r), wahl(v, ['packed_ice', 'blue_ice', 'packed_ice']), ero=.3)
    for x in range(-6, 7):
        for y in range(-6, 7):
            if math.hypot(x, y) < 6.5: v.put(x, y, 0, 'snow[layers=%d]' % rnd(v, 1, 3))
            if math.hypot(x, y) < 6.5: v.set(x, y, -1, 'snow_block')


@elem('Gestein und Gelaende', 'Schneewehe', 4)
def schneewehe(v, i):
    ph = uni(v, 0, 6)
    for x in range(-9, 10):
        for y in range(-5, 6):
            h = (4 - abs(y) * .7 - abs(x) * .22 + math.sin(ph + x * .5) * .6) * (1 if i % 2 else .8)
            if h <= 0: continue
            n = int(h)
            v.set(x, y, -1, 'snow_block')
            for z in range(n): v.set(x, y, z, 'snow_block')
            fr = h - n
            if fr > .15: v.set(x, y, n, 'snow[layers=%d]' % max(1, min(7, int(fr * 8))))


@elem('Gestein und Gelaende', 'Gletscherspalte', 3)
def gletscher(v, i):
    for x in range(-12, 13):
        for y in range(-8, 9):
            v.set(x, y, -1, 'snow_block'); v.set(x, y, -2, 'packed_ice')
            for z in range(-6, -2): v.set(x, y, z, wahl(v, ['packed_ice', 'blue_ice', 'ice']) if z < -3 else 'packed_ice')
            if v.r.random() < .3: v.set(x, y, 0, 'snow[layers=%d]' % rnd(v, 1, 2))
    ph = uni(v, 0, 6)
    for x in range(-12, 13):
        cy = round(math.sin(ph + x * .25) * 2)
        for y in range(cy - 1, cy + 2):
            for z in range(-7, 1): v.set(x, y, z, 'air')
        for z in range(-7, -4): v.set(x, cy - 2, z, 'blue_ice'); v.set(x, cy + 2, z, 'blue_ice')


@elem('Gestein und Gelaende', 'Geierfelsen mit Horst', 3)
def horst(v, i):
    H = rnd(v, 14, 20)
    for z in range(H):
        t = z / H; r = 3.4 * (1 - t) ** .6 + 1.4
        v.scheibe(0, 0, z, r, wahl(v, ['stone', 'andesite', 'stone', 'tuff']), ero=.4)
    for x in range(-3, 4):
        for y in range(-3, 4):
            d = math.hypot(x, y)
            if d <= 3.1:
                v.set(x, y, H, 'dried_kelp_block' if d > 1.7 else 'hay_block')
            if 2.1 <= d <= 3.4: v.set(x, y, H + 1, 'oak_fence') if v.r.random() < .5 else v.set(x, y, H + 1, 'dried_kelp_block')
    v.set(0, 0, H + 1, 'turtle_egg[eggs=2,hatch=0]')
