"""Elemente fuer die Erweiterung vom 15.12.2026: Rhun (Steppe der Ostlinge), Khand, Savanne, Wueste und Dschungel Suedharads.

Alle Elemente folgen den Regeln der Bibliothek: Mitte bei (0, 0), z = -1 ist die Bodenoberflaeche, z >= 0 darueber, Vertiefungen als Luft bei z < 0.
"""
import math

from katalog import elem, rnd, uni, wahl, platziere, baum_vox, rand_scheibe, kurve_xy, gras_oben
from voxel import stairs, slab

LAUB_A = 'acacia_leaves[distance=1,persistent=true]'
LAUB_J = 'jungle_leaves[distance=1,persistent=true]'


def _doppelt(v, x, y, z, name):
    v.set(x, y, z, name + '[half=lower]'); v.set(x, y, z + 1, name + '[half=upper]')


# ------------------------------------------------------------------ Gestein und Gelaende
@elem('Gestein und Gelaende', 'Termitenhuegel', 6, 'Kegel aus Lehm mit Schloten, Savanne')
def termitenhuegel(v, i):
    R = uni(v, 2.2, 3.8); H = rnd(v, 4, 8)
    farben = [['terracotta', 'orange_terracotta', 'brown_terracotta'], ['red_terracotta', 'terracotta', 'orange_terracotta'], ['orange_terracotta', 'yellow_terracotta', 'terracotta']][i % 3]
    ph = [uni(v, 0, 6.28) for _ in range(3)]
    for z in range(0, H + 1):
        t = z / (H + .5)
        r = R * (1 - t ** 1.5) + .3
        for x in range(-int(R) - 3, int(R) + 4):
            for y in range(-int(R) - 3, int(R) + 4):
                a = math.atan2(y, x)
                rr = r * (1 + .22 * math.sin(3 * a + ph[0] + z * .3) + .12 * math.sin(5 * a + ph[1]))
                if math.hypot(x, y) <= rr:
                    v.set(x, y, z, wahl(v, farben) if z > 0 or math.hypot(x, y) > R * .5 else farben[0])
    for _ in range(rnd(v, 2, 4)):            # Schlote
        a = uni(v, 0, 6.28); d = uni(v, .4, R * .7)
        x, y = round(math.cos(a) * d), round(math.sin(a) * d)
        z0 = 0
        while (x, y, z0) in v.b: z0 += 1
        for z in range(z0, z0 + rnd(v, 1, 3)): v.set(x, y, z, wahl(v, farben))
    for k in range(rnd(v, 2, 3)):            # Nebenhuegel, niedrig
        a = uni(v, 0, 6.28); d = R + uni(v, 1.5, 3)
        cx, cy = math.cos(a) * d, math.sin(a) * d
        for z in range(0, 3):
            for x in range(int(cx) - 2, int(cx) + 3):
                for y in range(int(cy) - 2, int(cy) + 3):
                    if math.hypot(x - cx, y - cy) <= 1.6 - z * .6: v.put(x, y, z, wahl(v, farben))
    for _ in range(10):
        a = uni(v, 0, 6.28); d = uni(v, R + 1, R + 6)
        v.put(round(math.cos(a) * d), round(math.sin(a) * d), 0, wahl(v, ['short_grass', 'dead_bush', 'short_grass']))


@elem('Gestein und Gelaende', 'Inselberg (Kopje)', 5, 'Granitkuppe aus runden Bloecken in der Savanne')
def kopje(v, i):
    R = uni(v, 5, 8); H = rnd(v, 6, 10)
    gest = [['granite', 'andesite', 'polished_granite', 'stone'], ['granite', 'granite', 'dripstone_block', 'andesite'], ['andesite', 'stone', 'tuff', 'granite']][i % 3]
    for _ in range(rnd(v, 5, 8)):
        a = uni(v, 0, 6.28); d = uni(v, 0, R * .75)
        cx, cy = math.cos(a) * d, math.sin(a) * d
        rr = uni(v, 2.2, 4.2); hh = uni(v, 2.2, H * .55) * (1.4 - d / R * .6)
        v.ellipsoid(cx, cy, 0, rr, rr * uni(v, .8, 1.15), hh, wahl(v, gest), ero=.25, zmin=0)
    v.ellipsoid(0, 0, 0, R * .55, R * .5, H * .8, wahl(v, gest), ero=.3, zmin=0)
    for (x, y, z), b in list(v.b.items()):
        if b != 'air' and v.r.random() < .25: v.b[(x, y, z)] = wahl(v, gest)
    for _ in range(rnd(v, 4, 8)):
        a = uni(v, 0, 6.28); d = uni(v, R * .7, R + 3)
        x, y = round(math.cos(a) * d), round(math.sin(a) * d)
        if (x, y, 0) not in v.b: v.set(x, y, 0, wahl(v, gest + ['short_grass', 'dead_bush', 'short_grass']))
    if i % 2 == 0:       # Akazie in einer Felsspalte
        v.einfuegen(baum_vox('acacia', rnd(v, 0, 15)), round(R * .8), round(R * .3), 0)


@elem('Gestein und Gelaende', 'Pilzfels (Wuestenfels)', 5, 'Vom Sandstrahl geformter Felsen mit schmalem Fuss und breitem Kopf')
def pilzfels(v, i):
    H = rnd(v, 7, 13)
    schicht = [['sandstone', 'red_sandstone', 'terracotta', 'orange_terracotta'], ['terracotta', 'brown_terracotta', 'orange_terracotta', 'white_terracotta'],
               ['red_sandstone', 'red_sandstone', 'cut_red_sandstone', 'terracotta']][i % 3]
    ph = uni(v, 0, 6.28)
    for z in range(0, H + 1):
        t = z / H
        r = 1.8 + 1.2 * math.sin(ph + t * 5) * .4 + (3.6 * (t - .55) / .45 if t > .55 else 0) + (1.2 * (1 - t / .15) if t < .15 else 0)
        mat = schicht[(z // 2) % len(schicht)]
        for x in range(-7, 8):
            for y in range(-7, 8):
                a = math.atan2(y, x)
                if math.hypot(x, y) <= r * (1 + .12 * math.sin(3 * a + ph + z * .2)):
                    v.set(x, y, z, mat if v.r.random() < .9 else wahl(v, schicht))
    for _ in range(rnd(v, 3, 7)):
        a = uni(v, 0, 6.28); d = uni(v, 4, 7)
        x, y = round(math.cos(a) * d), round(math.sin(a) * d)
        v.put(x, y, 0, wahl(v, ['sandstone', 'red_sandstone', 'dead_bush']))
        if v.r.random() < .5: v.put(x, y, -1, wahl(v, ['red_sand', 'sand']))


@elem('Gestein und Gelaende', 'Wadi (trockenes Flussbett)', 4, 'Ausgetrocknetes, gewundenes Flussbett mit Kies, rissigem Lehm und toten Zweigen')
def wadi(v, i):
    L = 44; B = rnd(v, 3, 5)
    mitte = kurve_xy(v, L, uni(v, 3, 5), 1.4)
    for xx in range(L + 1):
        x = xx - L // 2; m = mitte[xx]
        for y in range(-B - 4, B + 5):
            yy = y - round(m)
            d = abs(y - m)
            if d <= B / 2.0 + .4:
                t = d / (B / 2.0 + .4); tiefe = 2 if t < .5 else 1
                for z in range(-1 - tiefe + 1, 3): v.set(x, y, z, 'air')
                v.set(x, y, -1 - tiefe, wahl(v, ['gravel', 'gravel', 'sand', 'coarse_dirt', 'terracotta'] if t < .6 else ['coarse_dirt', 'gravel', 'red_sand']))
            elif d <= B / 2.0 + 3.0:
                v.set(x, y, -1, wahl(v, ['coarse_dirt', 'red_sand', 'sand', 'coarse_dirt']))
        if v.r.random() < .12:
            yy = round(m) + rnd(v, -B // 2, B // 2)
            v.set(x, yy, -2, wahl(v, ['cobblestone', 'andesite', 'gravel']))
        if v.r.random() < .08:
            yy = round(m) + rnd(v, -1, 1)
    for _ in range(rnd(v, 2, 5)):            # Treibholz, ein Stamm quer im Bett
        x = rnd(v, -L // 2 + 4, L // 2 - 4); m = mitte[x + L // 2]
        for k in range(-2, 3): v.put(x + k, round(m) + (k // 2), -2, 'stripped_acacia_log[axis=x]')
    for _ in range(14):
        x = rnd(v, -L // 2, L // 2); m = mitte[x + L // 2]; y = round(m) + wahl(v, [-1, 1]) * rnd(v, B // 2 + 2, B // 2 + 4)
        v.put(x, y, 0, wahl(v, ['dead_bush', 'short_grass', 'dead_bush']))


@elem('Gestein und Gelaende', 'Salzpfanne', 4, 'Ausgetrockneter Salzsee: weisse rissige Kruste, Rand aus Sand')
def salzpfanne(v, i):
    R = uni(v, 9, 14); ph = [uni(v, 0, 6.28) for _ in range(3)]
    for x in range(-int(R) - 4, int(R) + 5):
        for y in range(-int(R) - 4, int(R) + 5):
            a = math.atan2(y, x); rr = R * (1 + .18 * math.sin(2 * a + ph[0]) + .1 * math.sin(5 * a + ph[1]))
            d = math.hypot(x, y)
            if d <= rr:
                t = d / rr
                v.set(x, y, -1, wahl(v, ['calcite', 'calcite', 'white_terracotta', 'bone_block[axis=y]' if v.r.random() < .05 else 'calcite']) if t < .8
                      else wahl(v, ['white_terracotta', 'sand', 'calcite', 'sand']))
                if t < .9 and (x * 3 + y * 5) % 7 == 0 and v.r.random() < .3: v.set(x, y, -1, 'light_gray_terracotta')
            elif d <= rr + 3:
                v.set(x, y, -1, wahl(v, ['sand', 'sand', 'red_sand', 'coarse_dirt']))
                if v.r.random() < .12: v.set(x, y, 0, 'dead_bush')
    for _ in range(rnd(v, 1, 3)):
        a = uni(v, 0, 6.28); d = uni(v, 0, R * .6)
        v.put(round(math.cos(a) * d), round(math.sin(a) * d), 0, 'bone_block[axis=y]' if v.r.random() < .3 else 'dead_bush')


@elem('Gestein und Gelaende', 'Steppenkurgan mit Steinfigur (Balbal)', 4, 'Niedriger Grabhuegel der Ostlinge mit Steinring und einer rohen Steinfigur')
def kurgan(v, i):
    R = uni(v, 6, 9); H = rnd(v, 3, 5)
    for x in range(-int(R) - 3, int(R) + 4):
        for y in range(-int(R) - 3, int(R) + 4):
            d = math.hypot(x, y)
            if d <= R:
                hh = int((H * (1 - (d / R) ** 2)) + .5)
                for z in range(0, hh): v.set(x, y, z, 'dirt')
                v.set(x, y, hh - 1, 'grass_block') if hh > 0 else None
                if hh > 0 and v.r.random() < .5: v.put(x, y, hh, wahl(v, ['short_grass', 'short_grass', 'dandelion', 'cornflower', 'tall_grass']))
    for k in range(14):                       # Steinring am Fuss
        a = k / 14 * 6.283 + uni(v, -.1, .1); x, y = round(math.cos(a) * (R + 1.5)), round(math.sin(a) * (R + 1.5))
        for z in range(rnd(v, 0, 2) + 1): v.set(x, y, z, wahl(v, ['stone', 'andesite', 'cobblestone', 'mossy_cobblestone']))
    ax = R + 3
    sx = round(ax); sy = 0
    mat = wahl(v, ['andesite', 'stone', 'diorite'])
    for z in range(0, 4): v.set(sx, sy, z, mat); v.set(sx, sy + 1, z, mat) if z < 2 else None
    v.set(sx, sy, 4, 'chiseled_stone_bricks' if v.r.random() < .5 else mat)
    for z in range(0, 2): v.set(sx + 1, sy, z, 'stone') if v.r.random() < .5 else None


# ------------------------------------------------------------------ Waldboden und Totholz
@elem('Waldboden und Totholz', 'Umgestuerzter Urwaldriese', 4, 'Liegender Riesenstamm mit Wurzelteller, Moos, Lianen und Pilzen')
def urwaldstamm(v, i):
    L = rnd(v, 14, 20); ph = uni(v, 0, 6.28)
    for x in range(L):
        yy = round(math.sin(ph + x * .12) * 1.3)
        for dy in (0, 1):
            for dz in (0, 1):
                v.set(x - L // 2, yy + dy, dz, 'jungle_log[axis=x]')
        if v.r.random() < .5: v.set(x - L // 2, yy, 2, wahl(v, ['moss_carpet', 'moss_carpet', 'brown_mushroom', 'fern']))
        if v.r.random() < .12: v.set(x - L // 2, yy + 2, 0, wahl(v, ['jungle_log[axis=y]', 'moss_block']))
    x0 = -L // 2                              # Wurzelteller am Ende
    for z in range(0, 5):
        for y in range(-3, 5):
            r = math.hypot(y - .5, z - 1.5)
            if r <= 3.2 and v.r.random() < .85: v.set(x0 - 1, y, z, wahl(v, ['jungle_wood', 'jungle_log[axis=x]', 'coarse_dirt', 'jungle_log[axis=x]']))
    # Teller-Stuecke ohne Verbindung zum Stamm entfernen (Zufallsluecken koennen Inseln erzeugen)
    P = {(y, z) for (x_, y, z) in v.b if x_ == x0 - 1}
    kern = {(y, z) for (y, z) in P if (x0, y, z) in v.b}
    zus = set(kern); st = list(kern)
    while st:
        cy, cz = st.pop()
        for dy, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (cy + dy, cz + dz)
            if q in P and q not in zus: zus.add(q); st.append(q)
    for (y, z) in P - zus: del v.b[(x0 - 1, y, z)]
    for _ in range(rnd(v, 3, 5)):
        y = rnd(v, -3, 4); z = rnd(v, 0, 3)
        if (x0 - 1, y, z) not in v.b: continue          # Wurzel nur dort, wo der Teller sie traegt
        for k in range(rnd(v, 1, 3)): v.put(x0 - 2 - k, y, z, 'jungle_log[axis=x]')
    for x in range(L):
        for dy in (-1, 2):
            if v.r.random() < .35: v.put(x - L // 2, round(math.sin(ph + x * .12) * 1.3) + dy, 0, wahl(v, ['fern', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'large_fern[half=lower]']))
    for (x, y, z), b in list(v.b.items()):
        if b == 'large_fern[half=lower]': v.b[(x, y, z + 1)] = 'large_fern[half=upper]'
    for x in range(L):
        yy = round(math.sin(ph + x * .12) * 1.3)
        for (dy, f) in ((-1, 'south'), (2, 'north')):
            if v.r.random() < .18 and (x - L // 2, yy + dy, 0) not in v.b: v.set(x - L // 2, yy + dy, 0, 'vine[%s=true]' % f)


@elem('Waldboden und Totholz', 'Dschungel-Unterholz', 6, 'Farne, Riesenfarne, Straeucher, Orchideen und Lianenvorhaenge')
def dschungelunterholz(v, i):
    R = uni(v, 7, 11)
    for x in range(-int(R) - 1, int(R) + 2):
        for y in range(-int(R) - 1, int(R) + 2):
            d = math.hypot(x, y)
            if d > R: continue
            t = v.r.random()
            if d < R * .85 and t < .3: v.set(x, y, -1, wahl(v, ['podzol', 'moss_block', 'rooted_dirt', 'podzol']))
            r = v.r.random()
            if r < .22: _doppelt(v, x, y, 0, 'large_fern')
            elif r < .45: v.set(x, y, 0, 'fern')
            elif r < .6: v.set(x, y, 0, 'short_grass')
            elif r < .66: _doppelt(v, x, y, 0, 'tall_grass')
            elif r < .7: v.set(x, y, 0, wahl(v, ['azalea', 'flowering_azalea']))
            elif r < .76 and d < R * .7:                      # Strauch aus Laub
                h = rnd(v, 1, 2)
                for z in range(0, h + 1): v.set(x, y, z, LAUB_J)
            elif r < .79: v.set(x, y, 0, 'brown_mushroom')
            elif r < .81: v.set(x, y, 0, wahl(v, ['pink_petals[flower_amount=2,facing=north]', 'allium', 'lily_of_the_valley']))
    for _ in range(rnd(v, 2, 4)):                              # Lianenvorhang an einem Hoehenstamm
        x, y = rnd(v, -int(R) + 2, int(R) - 2), rnd(v, -int(R) + 2, int(R) - 2)
        h = rnd(v, 3, 6)
        for z in range(0, h): v.set(x, y, z, 'jungle_log[axis=y]')
        v.set(x, y, h, LAUB_J)
        for dx, dy, f in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')):
            for z in range(rnd(v, 1, h)):
                if v.r.random() < .55: v.put(x + dx, y + dy, z, 'vine[%s=true]' % f)


@elem('Waldboden und Totholz', 'Federgrasflur (Steppe)', 5, 'Hohes Gras mit Wildblumen und einzelnen Steinen')
def federgras(v, i):
    R = uni(v, 8, 12)
    for x in range(-int(R) - 1, int(R) + 2):
        for y in range(-int(R) - 1, int(R) + 2):
            d = math.hypot(x, y)
            if d > R * (1 + .1 * math.sin(math.atan2(y, x) * 3 + i)): continue
            r = v.r.random()
            if r < .38: _doppelt(v, x, y, 0, 'tall_grass')
            elif r < .75: v.set(x, y, 0, 'short_grass')
            elif r < .8: v.set(x, y, 0, wahl(v, ['dandelion', 'cornflower', 'oxeye_daisy', 'allium', 'poppy']))
            elif r < .82: v.set(x, y, 0, 'dead_bush')
    for _ in range(rnd(v, 1, 3)):
        a = uni(v, 0, 6.28); d = uni(v, 0, R * .7); x, y = round(math.cos(a) * d), round(math.sin(a) * d)
        v.set(x, y, 0, wahl(v, ['andesite', 'stone', 'granite'])); v.set(x + 1, y, 0, 'andesite') if v.r.random() < .5 else None


@elem('Waldboden und Totholz', 'Dornenhecke (Akaziendorn)', 4, 'Wehrhafte Hecke aus Dornbuschwerk und Totholz, Savannenkraal')
def dornhecke(v, i):
    L = rnd(v, 16, 22)
    m = kurve_xy(v, L, uni(v, .8, 2), 1.2)
    for x in range(L + 1):
        y = round(m[x])
        for dy in (0, 1) if v.r.random() < .5 else (0,):
            v.set(x - L // 2, y + dy, 0, wahl(v, [LAUB_A, LAUB_A, 'sweet_berry_bush[age=3]', 'dead_bush', 'acacia_fence']))
            if v.r.random() < .6: v.set(x - L // 2, y + dy, 1, wahl(v, [LAUB_A, 'acacia_fence', 'dead_bush', LAUB_A]))
            if v.r.random() < .2: v.set(x - L // 2, y + dy, 2, LAUB_A)
        if v.r.random() < .06: v.set(x - L // 2, y - 1, 0, 'dead_bush')


# ------------------------------------------------------------------ Gewaesser
@elem('Gewaesser', 'Wasserloch der Savanne', 5, 'Schlammiger Teich mit zertrampeltem Rand, Rohrkolben und Knochen')
def wasserloch(v, i):
    R = uni(v, 5, 8); D = rnd(v, 2, 3)
    ph = [uni(v, 0, 6.28) for _ in range(2)]
    for x in range(-int(R) - 6, int(R) + 7):
        for y in range(-int(R) - 6, int(R) + 7):
            a = math.atan2(y, x); rr = R * (1 + .2 * math.sin(2 * a + ph[0]) + .1 * math.sin(4 * a + ph[1]))
            d = math.hypot(x, y)
            if d <= rr:
                t = d / rr; tiefe = int(D * (1 - t * t) + .5)
                for z in range(-1 - tiefe, 3): v.set(x, y, z, 'air')
                for z in range(-1 - tiefe, -1): v.set(x, y, z, 'water') if z > -1 - tiefe else None
                v.set(x, y, -1 - tiefe, wahl(v, ['mud', 'mud', 'clay']))
                if tiefe == 0: v.set(x, y, -1, 'mud')
            elif d <= rr + 2.5:
                v.set(x, y, -1, wahl(v, ['mud', 'coarse_dirt', 'coarse_dirt', 'dirt_path']))
            elif d <= rr + 5.5 and v.r.random() < .55:
                v.set(x, y, -1, wahl(v, ['coarse_dirt', 'dirt_path', 'terracotta', 'grass_block']))
    for _ in range(rnd(v, 5, 10)):
        a = uni(v, 0, 6.28); d = uni(v, R * .8, R + 1.5)
        x, y = round(math.cos(a) * d), round(math.sin(a) * d)
        if v.b.get((x, y, -1)) == 'water' or v.b.get((x, y, -2)) == 'water':
            for z in range(0, rnd(v, 1, 3)): v.put(x, y, z, 'sugar_cane') if v.b.get((x, y, -1)) != 'water' else None
        elif v.b.get((x, y, -1)) in ('mud', 'coarse_dirt'): v.put(x, y, 0, wahl(v, ['sugar_cane', 'short_grass', 'tall_grass']))
    for _ in range(rnd(v, 1, 3)): v.put(round(uni(v, -R, R)), round(uni(v, -R - 2, -R)), 0, 'bone_block[axis=y]')
    if i % 2 == 0: v.einfuegen(baum_vox('acacia', rnd(v, 0, 15)), round(R + 4), rnd(v, -2, 2), 0)


@elem('Gewaesser', 'Dschungelteich mit Seerosen', 4, 'Stiller Waldteich: Seerosen, Schlamm, Mangrovenwurzeln, Schilf')
def dschungelteich(v, i):
    R = uni(v, 5, 8); D = rnd(v, 2, 4); ph = [uni(v, 0, 6.28) for _ in range(2)]
    for x in range(-int(R) - 4, int(R) + 5):
        for y in range(-int(R) - 4, int(R) + 5):
            a = math.atan2(y, x); rr = R * (1 + .2 * math.sin(3 * a + ph[0]) + .1 * math.sin(5 * a + ph[1]))
            d = math.hypot(x, y)
            if d <= rr:
                t = d / rr; tiefe = max(1, int(D * (1 - t * t) + .5))
                for z in range(-1 - tiefe, 3): v.set(x, y, z, 'air')
                for z in range(-tiefe, 0): v.set(x, y, z, 'water')
                v.set(x, y, -1 - tiefe, wahl(v, ['mud', 'clay', 'mud']))
                if v.r.random() < .18: v.set(x, y, 0, 'lily_pad')
            elif d <= rr + 2.2:
                v.set(x, y, -1, wahl(v, ['mud', 'moss_block', 'mud', 'podzol']))
                r = v.r.random()
                if r < .3: v.set(x, y, 0, wahl(v, ['mangrove_roots', 'muddy_mangrove_roots[axis=y]', 'fern']))
                elif r < .45: _doppelt(v, x, y, 0, 'large_fern')
            elif d <= rr + 4:
                v.set(x, y, -1, wahl(v, ['podzol', 'grass_block', 'moss_block']))
                if v.r.random() < .5: v.set(x, y, 0, wahl(v, ['fern', 'short_grass', 'large_fern[half=lower]']))
    for (x, y, z), b in list(v.b.items()):
        if b == 'large_fern[half=lower]': v.b[(x, y, z + 1)] = 'large_fern[half=upper]'
    for _ in range(rnd(v, 1, 2)):
        a = uni(v, 0, 6.28); d = R + uni(v, 2, 4)
        v.einfuegen(baum_vox(wahl(v, ['banyan', 'jungle']), rnd(v, 0, 15)), round(math.cos(a) * d), round(math.sin(a) * d), 0)


# ------------------------------------------------------------------ Wege und Rastplaetze
@elem('Wege und Rastplaetze', 'Ziehbrunnen mit Schwengel', 4, 'Steinring mit Wippbalken und Eimer, Wuesten- und Steppenbrunnen')
def ziehbrunnen(v, i):
    mat = ['sandstone', 'stone_brick', 'cobblestone', 'mud_brick'][i % 4]
    voll = {'sandstone': 'sandstone', 'stone_brick': 'stone_bricks', 'cobblestone': 'cobblestone', 'mud_brick': 'mud_bricks'}[mat]
    for x in range(-3, 4):
        for y in range(-3, 4):
            d = math.hypot(x, y)
            if d <= 2.7:
                v.set(x, y, -1, voll)
            if 1.6 <= d <= 2.7:
                v.set(x, y, 0, voll)
                if v.r.random() < .4: v.set(x, y, 1, slab(mat))
            elif d < 1.6:
                for z in range(-5, 0): v.set(x, y, z, 'air')
                for z in range(-5, -2): v.set(x, y, z, 'water')
                v.set(x, y, -6, 'stone' if mat != 'sandstone' else 'sandstone')
    v.set(-3, 0, 0, 'oak_fence' if i % 2 else 'dark_oak_fence')                       # Stuetze
    for z in range(0, 4): v.set(-4, 0, z, 'dark_oak_fence' if z < 3 else 'dark_oak_log[axis=x]')
    for x in range(-6, 4): v.set(x, 0, 4, 'dark_oak_log[axis=x]')                       # Balken
    v.set(-6, 0, 3, 'cobblestone'); v.set(-6, 0, 2, 'cobblestone') if i % 2 else None  # Gegengewicht
    v.set(2, 0, 3, 'chain[axis=y]'); v.set(2, 0, 2, 'chain[axis=y]'); v.set(2, 0, 1, 'chain[axis=y]')
    v.set(3, 1, 0, 'barrel[facing=up]'); v.set(3, -1, 0, 'cauldron')
    for _ in range(8): v.put(rnd(v, -5, 5), rnd(v, -5, 5), -1, wahl(v, ['coarse_dirt', 'dirt_path', 'gravel']))


@elem('Wege und Rastplaetze', 'Karawanenrast', 4, 'Feuerstelle, Rastzelte, Pflocke fuer Lasttiere, Wasserschlaeuche')
def karawanenrast(v, i):
    farben = [('red', 'white'), ('orange', 'brown'), ('yellow', 'red'), ('blue', 'white')]
    R = 11
    for x in range(-R, R + 1):
        for y in range(-R, R + 1):
            d = math.hypot(x, y)
            if d <= R * (1 + .08 * math.sin(math.atan2(y, x) * 3 + i)) and v.r.random() < .5 and d < R * .85: v.set(x, y, -1, wahl(v, ['coarse_dirt', 'sand', 'dirt_path', 'red_sand']))
    v.set(0, 0, 0, 'campfire[lit=true,signal_fire=false]')
    for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        v.set(dx, dy, 0, 'hay_block[axis=x]' if abs(dx) else 'hay_block[axis=z]')
    # zwei kleine Zelte (Walmzelt aus Wolle)
    for k, (cx, cy) in enumerate(((-6, -4), (6, 3))):
        c1, c2 = farben[(i + k) % 4]
        for z in range(0, 4):
            r = 2.8 - z * .75
            for x in range(-3, 4):
                for y in range(-3, 4):
                    d = max(abs(x), abs(y)) if z < 3 else math.hypot(x, y)
                    if (z < 3 and d <= 2 - (z // 2) and (d >= 2 - (z // 2) or z == 2) or z == 3 and d <= .5):
                        if z < 2 and y == 2 and abs(x) <= 0 and k == 0: continue
                        v.set(cx + x, cy + y, z, '%s_wool' % (c1 if (x + y + z) % 2 else c2))
        v.set(cx, cy, 4, 'oak_fence')
    for x in range(-9, 10, 3):                                           # Pflockreihe fuer Kamele
        v.set(x, 8, 0, 'oak_fence'); v.set(x, 8, 1, 'oak_fence') if v.r.random() < .5 else None
        if v.r.random() < .4: v.set(x, 9, 0, 'hay_block[axis=y]')
    v.set(3, -3, 0, 'barrel[facing=up]'); v.set(4, -3, 0, 'barrel[facing=up]'); v.set(3, -4, 0, 'cauldron')
    for dx, dy in ((-1, 3), (2, -3), (-3, 2)): v.set(dx, dy, 0, '%s_carpet' % farben[i % 4][0])
    for _ in range(5): v.put(rnd(v, -R, R), rnd(v, -R, R), 0, wahl(v, ['dead_bush', 'short_grass', 'cactus']))


# ------------------------------------------------------------------ Einzelbauten
def _kegeldach(v, cx, cy, z0, R, mat, hoch=None, spitze='oak_fence'):
    """Kegeldach aus Bloecken: Radius nimmt pro Schicht ab."""
    hoch = hoch or int(R * 1.3 + 1)
    for k in range(hoch + 1):
        r = (R + .6) * (1 - k / (hoch + .5))
        for x in range(-int(R) - 2, int(R) + 3):
            for y in range(-int(R) - 2, int(R) + 3):
                d = math.hypot(x, y)
                if d <= r and (d > r - 1.3 or k == hoch):
                    v.set(cx + x, cy + y, z0 + k, mat if not isinstance(mat, list) else wahl(v, mat))
    return z0 + hoch


@elem('Einzelbauten', 'Ostlinge-Jurte', 5, 'Grosses Rundzelt der Ostlinge: Filzwand, Kegeldach, Feuerstelle, Felle')
def jurte(v, i):
    R = rnd(v, 5, 6); WH = 3
    farb = [('white', 'red'), ('light_gray', 'black'), ('brown', 'red'), ('gray', 'orange'), ('white', 'black')][i % 5]
    # Boden aus Fellen
    for x in range(-R, R + 1):
        for y in range(-R, R + 1):
            if math.hypot(x, y) <= R - .4:
                v.set(x, y, -1, 'coarse_dirt') if v.r.random() < .3 else None
                v.set(x, y, 0, wahl(v, ['brown_carpet', 'white_carpet', 'light_gray_carpet', 'brown_carpet']))
    for z in range(0, WH + 1):
        for x in range(-R - 1, R + 2):
            for y in range(-R - 1, R + 2):
                d = math.hypot(x, y)
                if R - .6 <= d <= R + .4:
                    if y > 0 and abs(x) <= 1 and z < 3: continue            # Eingang nach Sueden
                    v.set(x, y, z, '%s_wool' % (farb[0] if z < WH else farb[1]))
    for z in range(0, WH + 1):                                             # Zierband aus Wolle
        for x in range(-R - 1, R + 2):
            for y in range(-R - 1, R + 2):
                d = math.hypot(x, y)
                if R - .6 <= d <= R + .4 and z == 1 and (int((math.degrees(math.atan2(y, x)) + 360) // 15) % 3 == 0) and not (y > 0 and abs(x) <= 1):
                    v.set(x, y, z, '%s_wool' % farb[1])
    top = _kegeldach(v, 0, 0, WH + 1, R, ['%s_wool' % farb[0], '%s_wool' % farb[0], '%s_wool' % farb[0]], hoch=R - 1)
    v.set(0, 0, top + 1, 'oak_fence'); v.set(0, 0, top + 2, 'oak_fence'); v.set(0, 0, top + 3, '%s_banner[rotation=%d]' % (farb[1], rnd(v, 0, 15)))
    for x in (-1, 1):
        v.set(x, R + 1, 0, 'oak_fence'); v.set(x, R + 1, 1, 'oak_fence'); v.set(x, R + 1, 2, 'oak_fence')
    # Innen: Feuerstelle, Lager, Truhen, Sattel
    v.set(0, 0, 0, 'campfire[lit=true,signal_fire=false]'); v.set(0, 0, -1, 'coarse_dirt')
    v.set(-R + 2, -1, 0, 'red_bed[facing=east,part=foot]'); v.set(-R + 3, -1, 0, 'red_bed[facing=east,part=head]')
    v.set(R - 2, -1, 0, 'chest[facing=west]'); v.set(R - 2, 1, 0, 'barrel[facing=up]'); v.set(R - 2, -2, 0, 'chest[facing=west]')
    v.set(0, -R + 2, 0, 'cauldron')
    v.set(-2, 2, 0, 'hay_block[axis=y]'); v.set(-3, 2, 0, 'brown_carpet')
    for _ in range(5): v.put(rnd(v, -R - 3, R + 3), rnd(v, R + 2, R + 4), 0, wahl(v, ['short_grass', 'dead_bush', 'hay_block[axis=y]']))


@elem('Einzelbauten', 'Ostlinge-Planwagen', 5, 'Vierraedriger Wagen mit Plane oder offener Ladung')
def planwagen(v, i):
    L = 8; Bw = 3
    holz = ['spruce', 'dark_oak', 'oak', 'spruce', 'dark_oak'][i % 5]
    farb = ['white', 'red', 'light_gray', 'brown', 'white'][i % 5]
    for x in range(-L // 2, L // 2 + 1):
        for y in (-1, 0, 1):
            v.set(x, y, 1, '%s_planks' % holz)
    for x in range(-L // 2, L // 2 + 1):
        for y in (-2, 2):
            v.set(x, y, 1, 'air')
    for x in range(-L // 2, L // 2 + 1):
        for y in (-1, 1):
            v.set(x, y, 2, '%s_fence' % holz) if x in (-L // 2, L // 2) or x % 2 == 0 else None
    for wx in (-2, 2):                                                # Raeder: Achse und Speichen-Rad aus Falltueren
        for wyy in (-2, 2):
            f = 'north'
            for dx in (-1, 0, 1):
                for dz in (0, 1, 2):
                    if abs(dx) == 1 and dz != 1: continue
                    v.set(wx + dx, wyy, dz, '%s_trapdoor[facing=%s,half=bottom,open=true]' % (holz, 'south' if wyy > 0 else 'north'))
            v.set(wx, wyy, 1, '%s_fence' % holz)
        v.set(wx, -1, 0 + 1, '%s_planks' % holz)
    v.set(-L // 2 - 1, 0, 1, '%s_fence' % holz); v.set(-L // 2 - 2, 0, 1, '%s_fence' % holz); v.set(-L // 2 - 3, 0, 1, '%s_fence' % holz)       # Deichsel
    v.set(-L // 2 - 3, 0, 2, 'lantern[hanging=false]') if i % 2 else None
    if i % 5 in (0, 1, 2):                                                       # Plane
        for x in range(-L // 2 + 1, L // 2):
            for (y, z) in ((-1, 2), (-1, 3), (1, 2), (1, 3), (0, 4)):
                v.set(x, y, z, '%s_wool' % farb)
            v.set(x, 0, 3, 'air')
        for y in (-1, 0, 1):
            for z in (2, 3):
                if (y == 0 and z == 3): continue
                v.set(L // 2, y, z, '%s_wool' % farb) if y == 0 or True else None
        for y in (-1, 0, 1): v.set(-L // 2, y, 2, 'air')
        for x in range(-L // 2, L // 2 + 1): v.put(x, 0, 2, 'air')
        for x in (-2, 0, 2): v.set(x, 0, 2, wahl(v, ['barrel[facing=up]', 'chest[facing=west]', 'hay_block[axis=y]']))
    else:                                                                      # offene Ladung: Fell- und Heuballen
        for x in range(-L // 2 + 1, L // 2):
            for y in (-1, 0, 1):
                if v.r.random() < .65: v.set(x, y, 2, wahl(v, ['hay_block[axis=y]', 'barrel[facing=up]', 'white_wool', 'brown_wool', 'chest[facing=west]']))
                if v.r.random() < .25: v.set(x, y, 3, wahl(v, ['hay_block[axis=y]', 'barrel[facing=up]']))
    for _ in range(5): v.put(rnd(v, -7, 7), wahl(v, [-3, -4, 3, 4]), -1, wahl(v, ['coarse_dirt', 'dirt_path']))


@elem('Einzelbauten', 'Savannen-Rundhuette', 5, 'Lehmwand, Kegeldach aus Gras, kleiner Vorbau')
def rundhuette(v, i):
    R = rnd(v, 3, 4); WH = rnd(v, 2, 3)
    wand = ['mud_bricks', 'terracotta', 'mud_bricks', 'orange_terracotta', 'coarse_dirt'][i % 5]
    dach = ['hay_block[axis=y]', 'dried_kelp_block', 'hay_block[axis=y]'][i % 3]
    for x in range(-R - 1, R + 2):
        for y in range(-R - 1, R + 2):
            d = math.hypot(x, y)
            if d <= R + .3:
                v.set(x, y, -1, 'coarse_dirt') if v.r.random() < .4 else None
            if R - .7 <= d <= R + .35:
                for z in range(0, WH): v.set(x, y, z, wand if v.r.random() < .88 else 'terracotta')
    v.tuer(0, R, 0, 'south', 'acacia'); v.set(0, R, 2, 'air') if WH <= 2 else None
    if WH <= 2: v.set(0, R, 2, wand)
    top = _kegeldach(v, 0, 0, WH, R + 1, dach, hoch=R + 1)
    v.set(0, 0, top + 1, 'acacia_fence'); v.set(0, 0, top + 2, 'acacia_fence')
    # Innen: Bett, Topf, Feuer
    v.set(-1, -1, 0, 'brown_bed[facing=east,part=foot]') if R >= 3 else None
    v.set(0, -1, 0, 'brown_bed[facing=east,part=head]') if R >= 3 else None
    v.set(1, 1, 0, 'campfire[lit=false,signal_fire=false]') if i % 2 else v.set(1, 1, 0, 'cauldron')
    v.set(-1, 1, 0, 'barrel[facing=up]')
    for dx in (-2, 2): v.set(dx, R + 2, 0, 'acacia_fence')
    for _ in range(4): v.put(rnd(v, -R - 2, R + 2), R + rnd(v, 2, 4), 0, wahl(v, ['dead_bush', 'short_grass']))


@elem('Einzelbauten', 'Haradrim-Turmhaus (Lehmziegel)', 4, 'Mehrgeschossiges Haus aus Lehmziegeln mit Flachdach, Bogenfenstern und Sonnensegel')
def turmhaus(v, i):
    W = rnd(v, 5, 6); D = rnd(v, 5, 6); F = [2, 3, 3, 2][i % 4]
    wand = ['mud_bricks', 'sandstone', 'smooth_sandstone', 'mud_bricks'][i % 4]
    zier = ['sandstone', 'cut_sandstone', 'red_sandstone', 'chiseled_sandstone'][i % 4]
    mat = wand.replace('mud_bricks', 'mud_brick').replace('smooth_sandstone', 'smooth_sandstone')
    H = 4
    x0, x1, y0, y1 = -W // 2, W // 2 + (W % 2 == 0) * 0, -D // 2, D // 2
    for z in range(0, F * H + 1):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                kante = x in (x0, x1) or y in (y0, y1)
                if z % H == 0 and z > 0:
                    v.set(x, y, z, zier if kante else 'oak_planks')
                elif kante and z < F * H:
                    v.set(x, y, z, wand)
    # Wandvariation, Balkenkoepfe und Fenster mit Laeden
    for (x, y, z), blk in list(v.b.items()):
        if blk == wand and v.r.random() < .14: v.b[(x, y, z)] = 'packed_mud' if wand == 'mud_bricks' else 'smooth_sandstone'
    for fl in range(1, F + 1):
        for k in range(y0 + 1, y1, 2):
            v.set(x0 - 1, k, fl * H, 'stripped_acacia_log[axis=x]'); v.set(x1 + 1, k, fl * H, 'stripped_acacia_log[axis=x]')
    for fl in range(F):
        zb = fl * H
        for (x, y, f, dx, dy) in ((x0, 0, 'west', 0, 1), (x1, 0, 'east', 0, 1), (0, y0, 'north', 1, 0), (0, y1, 'south', 1, 0)):
            if fl == 0 and f == 'south': continue
            v.set(x, y, zb + 1, 'air'); v.set(x, y, zb + 2, 'air')
            v.set(x, y, zb + 1, 'iron_bars') if fl == 0 or f != 'south' else None
            ox, oy = {'west': (-1, 0), 'east': (1, 0), 'north': (0, -1), 'south': (0, 1)}[f]
            for sg in (-1, 1):
                for z in (zb + 1, zb + 2):
                    v.set(x + dx * sg + ox, y + dy * sg + oy, z, 'acacia_trapdoor[facing=%s,half=bottom,open=true]' % f)
            v.set(x, y, zb + 3, stairs('sandstone', {'west': 'east', 'east': 'west', 'north': 'south', 'south': 'north'}[f], 'top'))
        if fl >= 1:                                                      # Balkon vor der Suedwand
            for x in range(-1, 2):
                v.set(x, y1 + 1, zb, 'sandstone_slab[type=bottom]')
                v.set(x, y1 + 2, zb, 'sandstone_slab[type=bottom]')
                v.set(x, y1 + 2, zb + 1, 'acacia_fence')
            v.set(-1, y1 + 1, zb + 1, 'acacia_fence'); v.set(1, y1 + 1, zb + 1, 'acacia_fence')
            v.set(0, y1 + 1, zb + 1, 'flower_pot')
    v.fill(0, y1, 0, 0, y1, 2, 'air'); v.tuer(0, y1, 0, 'south', 'acacia')                     # Tuer
    # Leiter nach oben in der Nordwestecke innen, Dachbrett
    for z in range(1, F * H + 1): v.set(x0 + 1, y0 + 1, z, 'ladder[facing=east]')
    for fl in range(1, F): v.set(x0 + 1, y0 + 1, fl * H, 'air')
    v.set(x0 + 1, y0 + 1, F * H, 'air')
    # Dach: Flachdach mit Zinnen
    zt = F * H
    for x in range(x0 - 1, x1 + 2):
        for y in range(y0 - 1, y1 + 2):
            v.set(x, y, zt, zier if not (x0 < x < x1 and y0 < y < y1) else 'sandstone')
            if x in (x0 - 1, x1 + 1) or y in (y0 - 1, y1 + 1): v.set(x, y, zt + 1, 'sandstone_wall' if (x + y) % 2 == 0 else 'sandstone_slab[type=bottom]')
    v.set(x0 + 1, y0 + 1, zt, 'air')
    # Sonnensegel auf dem Dach: Pfosten und Wolle
    farbe = ['red', 'orange', 'yellow', 'blue'][i % 4]
    for (x, y) in ((x1 - 2, y1 - 2), (x1, y1 - 2), (x1 - 2, y1), (x1, y1)):
        for z in range(zt + 1, zt + 4): v.set(x, y, z, 'acacia_fence')
    for x in range(x1 - 2, x1 + 1):
        for y in range(y1 - 2, y1 + 1): v.set(x, y, zt + 4, '%s_wool' % (farbe if (x + y) % 2 else 'white'))
    # Krueige und Toepfe vor der Tuer, Markisen
    for x in range(-1, 2): v.set(x, y1 + 1, 3, '%s_wool' % (farbe if x else 'white'))
    for x in (-1, 1): v.set(x, y1 + 1, 1, 'acacia_fence'); v.set(x, y1 + 1, 2, 'acacia_fence')
    v.set(x1 + 1, y1 + 1, 0, 'cauldron'); v.set(x0 - 1, y1 + 1, 0, 'barrel[facing=up]')
    for x in range(-1, 2): v.set(x, y1 + 2, -1, wahl(v, ['sandstone', 'cut_sandstone', 'smooth_sandstone']))
    # Innen: Einrichtung
    v.set(x1 - 1, y0 + 1, 1, 'chest[facing=west]')
    for fl in range(F):
        zb = fl * H + 1
        v.set(x1 - 1, y0 + 1, zb, 'chest[facing=west]') if fl % 2 == 0 else v.set(x1 - 1, y0 + 1, zb, 'red_bed[facing=west,part=foot]')
        if fl % 2: v.set(x1 - 2, y0 + 1, zb, 'red_bed[facing=west,part=head]')
        v.set(x0 + 2, y1 - 1, zb, 'barrel[facing=up]')
        v.set(x1 - 1, y1 - 1, zb, '%s_carpet' % farbe)


@elem('Einzelbauten', 'Basarstand', 6, 'Marktstand mit Sonnensegel: Theke, Waren, Wasserkrug')
def basarstand(v, i):
    c1, c2 = [('red', 'white'), ('orange', 'yellow'), ('blue', 'white'), ('green', 'yellow'), ('purple', 'white'), ('red', 'yellow')][i % 6]
    wa = [['melon', 'hay_block[axis=y]', 'pumpkin'], ['barrel[facing=up]', 'chest[facing=south]', 'cauldron'], ['red_carpet', 'orange_carpet', 'yellow_carpet'],
          ['flower_pot', 'barrel[facing=up]', 'hay_block[axis=y]'], ['melon', 'melon', 'hay_block[axis=y]'], ['barrel[facing=up]', 'lantern[hanging=false]', 'chest[facing=south]']][i % 6]
    for (x, y) in ((-2, -1), (2, -1), (-2, 1), (2, 1)):
        for z in range(0, 4): v.set(x, y, z, 'acacia_fence')
    for x in range(-3, 4):
        for y in range(-2, 3):
            v.set(x, y, 4, '%s_wool' % (c1 if (x + 3) % 2 == 0 else c2))
    for x in range(-3, 4): v.set(x, 2, 3, '%s_wool' % (c1 if x % 2 == 0 else c2)) if x % 2 else None
    for x in range(-2, 3):
        v.set(x, 1, 0, stairs('acacia', 'south', 'bottom') if x not in (-2, 2) else 'acacia_planks')
    for x in range(-1, 2):
        v.set(x, 1, 1, wahl(v, wa)); v.set(x, 0, 0, wahl(v, wa)) if v.r.random() < .5 else None
    v.set(-1, -1, 0, 'barrel[facing=up]'); v.set(1, -1, 0, 'chest[facing=north]')
    v.set(3, 1, 0, 'hay_block[axis=y]') if i % 2 else v.set(3, 1, 0, 'cauldron')
    for _ in range(4): v.put(rnd(v, -3, 3), rnd(v, 3, 5), -1, wahl(v, ['sandstone', 'cut_sandstone', 'dirt_path', 'coarse_dirt']))


@elem('Einzelbauten', 'Dschungel-Stelzenhaus', 5, 'Haus auf hohen Pfaehlen, Bambuswaende, Dach aus Palmlaub, Leiter und Veranda')
def stelzenhaus(v, i):
    W, D = 5, 5; HZ = 3                        # Boden liegt bei z = HZ
    holz = ['jungle', 'bamboo', 'jungle', 'bamboo', 'jungle'][i % 5]
    dachm = ['hay_block[axis=y]', 'jungle_leaves[distance=1,persistent=true]'][i % 2]
    pf = [(-2, -2), (2, -2), (-2, 2), (2, 2), (0, -2), (0, 2)] if i % 2 else [(-2, -2), (2, -2), (-2, 2), (2, 2)]
    for (x, y) in pf:
        for z in range(-1, HZ): v.set(x, y, z, 'jungle_log[axis=y]')
    for x in range(-3, 4):
        for y in range(-3, 4):
            v.set(x, y, HZ, 'bamboo_planks')
    for x in range(-3, 4):
        for y in range(-3, 4):
            if max(abs(x), abs(y)) == 3 and y != 3: v.set(x, y, HZ, 'air')
    for x in range(-2, 3):
        for y in range(-2, 2):
            kante = x in (-2, 2) or y in (-2, 1)
            if kante:
                for z in range(HZ + 1, HZ + 4):
                    v.set(x, y, z, 'bamboo_planks' if (x + y + z) % 3 else 'bamboo_block[axis=y]')
    for z in range(HZ + 1, HZ + 3):
        v.set(-2, 0, z, 'air') if z == HZ + 2 else None
        v.set(2, 0, z, 'air') if z == HZ + 2 else None
    v.set(0, 1, HZ + 1, 'air'); v.set(0, 1, HZ + 2, 'air'); v.tuer(0, 1, HZ + 1, 'south', 'bamboo')
    # Veranda (Suedseite): Gelaender und Leiter
    for x in range(-3, 4):
        if x == 0: continue
        v.set(x, 3, HZ + 1, 'bamboo_fence')
    for y in range(2, 4): v.set(-3, y, HZ + 1, 'bamboo_fence'); v.set(3, y, HZ + 1, 'bamboo_fence')
    for z in range(0, HZ): v.set(0, 3, z, 'jungle_log[axis=y]')
    for z in range(0, HZ + 1): v.set(0, 4, z, 'ladder[facing=south]')
    # Dach: Satteldach aus Stufen oder Kegel; Firstrichtung x
    if i % 2 == 0:
        zz = HZ + 4
        lo, hi = -3, 2; zr = zz
        while lo <= hi:
            for x in range(-3, 4):
                for y in (lo, hi):
                    if lo == hi: v.set(x, y, zr, 'bamboo_slab[type=bottom]')
                    else: v.set(x, y, zr, stairs('bamboo', 'south' if y == lo else 'north'))
            lo += 1; hi -= 1; zr += 1
    else:
        for z in range(HZ + 4, HZ + 8):
            r = 4.2 - (z - HZ - 4) * 1.2
            for x in range(-4, 5):
                for y in range(-4, 4):
                    d = math.hypot(x, y + .5)
                    if d <= r and (d > r - 1.4 or z == HZ + 7): v.set(x, y, z, dachm)
    v.set(-1, -1, HZ + 1, 'brown_bed[facing=east,part=foot]'); v.set(0, -1, HZ + 1, 'brown_bed[facing=east,part=head]')
    v.set(1, -1, HZ + 1, 'chest[facing=west]')
    v.set(1, 0, HZ + 1, 'cauldron')
    for dx in (-3, 3): v.set(dx, 3, HZ + 2, 'lantern[hanging=false]')
    for _ in range(6): v.put(rnd(v, -4, 4), rnd(v, -4, 4), 0, wahl(v, ['fern', 'large_fern[half=lower]', 'short_grass']))
    for (x, y, z), b in list(v.b.items()):
        if b == 'large_fern[half=lower]': v.b[(x, y, z + 1)] = 'large_fern[half=upper]'


# ------------------------------------------------------------------ Ruinen und Spuren, Gedenkorte
@elem('Ruinen und Spuren', 'Dschungeltempel (Stufenpyramide)', 3, 'Von Lianen und Wurzeln ueberwucherte Stufenpyramide mit Tempelkammer')
def dschungeltempel(v, i):
    stufen = [(9, 3), (7, 3), (5, 3), (3, 3)] if i == 0 else [(10, 3), (8, 3), (6, 3), (4, 2)] if i == 1 else [(8, 4), (6, 3), (4, 3)]
    z = 0
    mat = ['mossy_stone_bricks', 'stone_bricks', 'mossy_cobblestone', 'cracked_stone_bricks']
    for k, (r, h) in enumerate(stufen):
        for zz in range(z, z + h):
            for x in range(-r, r + 1):
                for y in range(-r, r + 1):
                    v.set(x, y, zz, wahl(v, mat) if zz == z + h - 1 or max(abs(x), abs(y)) == r else 'mossy_stone_bricks')
        z += h
    r0 = stufen[0][0]
    # Treppe nach Sueden
    zc = 0
    for yy in range(r0 + 1, stufen[-1][0] + 0, -1):
        zc = max(0, int((r0 + 1 - yy) * z / max(1, r0 + 1 - stufen[-1][0])))
        for x in (-1, 0, 1):
            v.set(x, yy, zc, stairs('mossy_stone_brick', 'south'))
            for zz in range(0, zc): v.set(x, yy, zz, 'mossy_stone_bricks')
    # Tempelkammer auf der Plattform
    rt = stufen[-1][0] - 1 if stufen[-1][0] > 2 else 2
    zt = z
    for x in range(-rt, rt + 1):
        for y in range(-rt, rt + 1):
            kante = max(abs(x), abs(y)) == rt
            for zz in range(zt, zt + 4):
                if kante: v.set(x, y, zz, wahl(v, ['mossy_stone_bricks', 'chiseled_stone_bricks', 'cracked_stone_bricks']) if zz != zt + 1 or abs(x) % 2 == 0 else 'mossy_stone_bricks')
            v.set(x, y, zt + 4, 'mossy_stone_brick_slab[type=bottom]' if not kante else 'mossy_stone_bricks')
    v.set(0, rt, zt, 'air'); v.set(0, rt, zt + 1, 'air'); v.set(0, rt, zt + 2, 'air')
    v.set(0, 0, zt, 'chiseled_stone_bricks'); v.set(0, 0, zt + 1, 'lantern[hanging=false]')
    # Zerfall: Teile brechen weg, Moos und Lianen
    v.zerfall(.22 + .08 * i, moos=.5, ranken=.2)
    for _ in range(rnd(v, 3, 5)):
        a = uni(v, 0, 6.28); d = uni(v, r0 + 3, r0 + 8)
        v.einfuegen(baum_vox(wahl(v, ['jungle', 'banyan', 'bamboo']), rnd(v, 0, 15)), round(math.cos(a) * d), round(math.sin(a) * d), 0)
    for _ in range(18):
        a = uni(v, 0, 6.28); d = uni(v, 3, r0 + 4)
        x, y = round(math.cos(a) * d), round(math.sin(a) * d)
        if (x, y, 0) not in v.b: v.put(x, y, 0, wahl(v, ['fern', 'large_fern[half=lower]', 'short_grass']))
    for (x, y, zz), b in list(v.b.items()):
        if b == 'large_fern[half=lower]': v.b[(x, y, zz + 1)] = 'large_fern[half=upper]'


@elem('Gedenkorte', 'Haradrim-Grabmal (Sandsteinpyramide)', 3, 'Kleine Stufenpyramide aus Sandstein mit Eingang und zwei Obelisken')
def grabmal(v, i):
    r0 = [5, 6, 4][i % 3]
    mats = ['cut_sandstone', 'sandstone', 'chiseled_sandstone', 'smooth_sandstone']
    z = 0
    r = r0
    while r >= 1:
        for x in range(-r, r + 1):
            for y in range(-r, r + 1):
                v.set(x, y, z, wahl(v, mats[:2]) if max(abs(x), abs(y)) < r else wahl(v, mats))
        r -= 1; z += 1
    v.set(0, 0, z, 'gold_block' if i == 1 else 'chiseled_sandstone')
    for x in (-1, 0, 1): v.set(x, r0 + 1, 0, stairs('sandstone', 'south'))
    v.set(0, r0, 0, 'air'); v.set(0, r0, 1, 'air'); v.set(0, r0 - 1, 0, 'air'); v.set(0, r0 - 1, 1, 'air'); v.set(0, r0 - 2, 0, 'air')
    for x in (-2, 2):
        for zz in range(0, 5): v.set(x * 2, r0 + 3, zz, 'cut_sandstone' if zz < 4 else 'sandstone_slab[type=bottom]')
    for _ in range(8): v.put(rnd(v, -r0 - 3, r0 + 3), rnd(v, -r0 - 3, r0 + 3), -1, wahl(v, ['sand', 'red_sand', 'sandstone']))
    for _ in range(4): v.put(rnd(v, -r0 - 3, r0 + 3), rnd(v, -r0 - 3, r0 + 3), 0, 'dead_bush')


@elem('Ruinen und Spuren', 'Muemak-Skelett', 3, 'Riesiges Skelett eines Muemaks: Rippenboegen, Wirbelsaeule, geschwungene Stosszaehne')
def mumak_skelett(v, i):
    L = rnd(v, 14, 18)
    n = 'bone_block'
    for x in range(L):
        yy = 0
        v.set(x - L // 2, 0, 4, n + '[axis=x]')
        if x % 3 == 0: v.set(x - L // 2, 0, 3, n + '[axis=y]')
    for x in range(3, L - 3, 2):                      # Rippen
        for side in (-1, 1):
            for k, (dy, dz) in enumerate(((1, 4), (2, 4), (3, 3), (3, 2), (3, 1), (2, 0))):
                if v.r.random() < .9: v.set(x - L // 2, side * dy, dz, n + '[axis=y]')
    # Beine als Saeulen
    for (bx, by) in ((L // 2 - 3, -2), (L // 2 - 3, 2), (-L // 2 + 3, -2), (-L // 2 + 3, 2)):
        for z in range(0, 4): v.set(bx, by, z, n + '[axis=y]')
    hx = L // 2 + 1                                   # Schaedel
    for x in range(hx, hx + 3):
        for y in (-1, 0, 1):
            for z in range(2, 5): v.set(x, y, z, n + '[axis=y]')
    v.set(hx + 2, 0, 3, 'air')
    for side in (-1, 1):                              # Stosszaehne: erst abwaerts, dann nach vorn und oben
        for k, (dx, dz) in enumerate(((0, 2), (1, 1), (2, 0), (3, 0), (4, 1), (5, 2))):
            v.set(hx + 2 + dx, side * 3 if k < 3 else side * 3, dz + (0 if k < 3 else 0), n + '[axis=x]')
    for x in range(-L // 2 + 1, L // 2):              # zerfallen: Luecken
        if v.r.random() < .2:
            for z in range(0, 6):
                if v.b.get((x, 0, z)) is not None and v.r.random() < .7: v.b.pop((x, 0, z))
    for _ in range(10): v.put(rnd(v, -L // 2 - 2, L // 2 + 6), rnd(v, -5, 5), -1, wahl(v, ['coarse_dirt', 'sand', 'red_sand', 'gravel']))
    for _ in range(8): v.put(rnd(v, -L // 2 - 2, L // 2 + 6), rnd(v, -5, 5), 0, wahl(v, ['dead_bush', 'bone_block[axis=y]', 'short_grass']))


# ------------------------------------------------------------------ Landwirtschaft, Atmosphaere
@elem('Landwirtschaft', 'Pferdekoppel (Rundpferch)', 4, 'Kreisfoermiger Pferch aus Zaunpfaehlen, Heuraufe und Traenke')
def koppel(v, i):
    R = rnd(v, 7, 9)
    for k in range(int(2 * math.pi * R * 1.5)):
        a = k / (2 * math.pi * R * 1.5) * 6.283
        x, y = round(math.cos(a) * R), round(math.sin(a) * R)
        if abs(x) <= 1 and y > 0: continue                       # Tor nach Sueden
        v.set(x, y, 0, 'spruce_fence' if (k % 4) else 'spruce_log[axis=y]')
        if k % 4 == 0: v.set(x, y, 1, 'spruce_fence')
    for x in range(-R, R + 1):
        for y in range(-R, R + 1):
            if math.hypot(x, y) < R - .5:
                v.set(x, y, -1, wahl(v, ['coarse_dirt', 'dirt_path', 'grass_block', 'coarse_dirt']))
                if v.r.random() < .15: v.set(x, y, 0, wahl(v, ['short_grass', 'short_grass', 'hay_block[axis=y]']))
    v.set(0, R, 0, 'spruce_fence_gate[facing=south,open=false]'); v.set(1, R, 0, 'air')
    for (x, y) in ((-3, -R + 2), (-2, -R + 2), (3, -R + 2)):
        v.set(x, y, 0, 'hay_block[axis=x]')
    v.set(0, -R + 2, 0, 'cauldron'); v.set(1, -R + 2, 0, 'cauldron')
    v.set(R - 2, 0, 0, 'spruce_fence'); v.set(R - 2, 0, 1, 'spruce_fence')
    for _ in range(6): v.put(rnd(v, -R - 3, R + 3), rnd(v, R + 2, R + 4), 0, wahl(v, ['short_grass']))


@elem('Atmosphaere', 'Standarte der Ostlinge', 4, 'Hoher Pfahl mit Bannern und Rosshaarschweif')
def standarte(v, i):
    farb = [('red', 'black'), ('black', 'orange'), ('red', 'white'), ('orange', 'black')][i % 4]
    H = rnd(v, 7, 9)
    for z in range(0, H): v.set(0, 0, z, 'dark_oak_fence' if z > 1 else 'dark_oak_log[axis=y]')
    for x in range(-2, 3): v.set(x, 0, H, 'dark_oak_fence')
    for k, x in enumerate((-2, -1, 1, 2)):
        for dz in range(1, 4 - (k % 2)): v.set(x, 0, H - dz, '%s_wool' % farb[k % 2])
    v.set(0, 0, H + 1, 'dark_oak_fence'); v.set(0, 0, H + 2, '%s_banner[rotation=%d]' % (farb[0], rnd(v, 0, 15)))
    for dx, dy in ((1, 1), (-1, -1), (1, -1), (-1, 1)): v.set(dx, dy, 0, 'cobblestone'); v.set(dx, dy, 1, 'cobblestone_slab[type=bottom]') if v.r.random() < .5 else None
    for _ in range(3): v.put(rnd(v, -3, 3), rnd(v, -3, 3), -1, wahl(v, ['coarse_dirt', 'dirt_path']))
