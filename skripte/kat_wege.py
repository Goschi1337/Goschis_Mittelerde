"""Elemente: Wege, Strassen, Wegmarken, Rastplaetze, Brunnen."""
import math

from katalog import elem, rnd, uni, wahl, gras_oben, rand_scheibe, baum_vox, kurve_xy
from voxel import stairs, slab

ORTE = ['Bruchtal', 'Hobbingen', 'Bree', 'Isengart', 'Edoras', 'Minas Tirith', 'Lothlorien', 'Dol Amroth', 'Mithlond', 'Aglarond', 'Gondolin', 'Rhosgobel']


def km():
    return None


def band(v, L, hbreite, kv, mat_fn, z=-1, x0=0):
    for x in range(L):
        cy = round(kv[x]) if kv else 0
        for dy in range(-hbreite, hbreite + 1):
            v.set(x0 + x, cy + dy, z, mat_fn(dy, x))


@elem('Wege und Rastplaetze', 'Trampelpfad', 6)
def trampelpfad(v, i):
    L = 26; kv = kurve_xy(v, L, uni(v, 1.5, 3.5)); br = 1 if i % 2 == 0 else 0
    for x in range(L):
        y = round(kv[x])
        for dy in range(0, br + 1):
            v.set(x - L // 2, y + dy, -1, 'dirt_path' if v.r.random() < .85 else 'coarse_dirt')
        if v.r.random() < .25: v.set(x - L // 2, y + wahl(v, [-1, br + 1]), -1, 'coarse_dirt')
        if v.r.random() < .1: v.set(x - L // 2, y + wahl(v, [-2, br + 2]), 0, wahl(v, ['short_grass', 'fern']))


@elem('Wege und Rastplaetze', 'Karrenweg mit Spurrillen', 4)
def karrenweg(v, i):
    L = 28; kv = kurve_xy(v, L, uni(v, 1, 3), 1.0)
    for x in range(L):
        c = round(kv[x])
        for dy in (-1, 1): v.set(x - 14, c + dy, -1, 'dirt_path' if v.r.random() < .92 else 'coarse_dirt')
        for dy in (-2, 2): v.set(x - 14, c + dy, -1, 'coarse_dirt') if v.r.random() < .25 else None
        v.set(x - 14, c, -1, 'grass_block')
        if v.r.random() < .35: v.set(x - 14, c, 0, 'short_grass')
        if v.r.random() < .05: v.set(x - 14, c + 3 * wahl(v, [-1, 1]), 0, wahl(v, ['dandelion', 'oxeye_daisy']))


@elem('Wege und Rastplaetze', 'Gepflasterte Strasse', 4)
def pflaster(v, i):
    L = 28; kv = kurve_xy(v, L, uni(v, .5, 2), 1.0)
    mats = ['cobblestone', 'cobblestone', 'gravel', 'stone_bricks', 'andesite', 'mossy_cobblestone', 'coarse_dirt']
    for x in range(L):
        c = round(kv[x])
        for dy in range(-2, 3): v.set(x - 14, c + dy, -1, wahl(v, mats))
        for dy in (-3, 3): v.set(x - 14, c + dy, -1, 'stone_bricks' if x % 2 == 0 else 'cobblestone')
        if i % 2:   # Graben
            for dy in (-4, 4): v.set(x - 14, c + dy, -1, 'air')
    for x in range(2, L, 9):
        c = round(kv[x]); v.set(x - 14, c + 4 if i % 2 == 0 else c + 5, 0, 'oak_fence'); v.set(x - 14, c + 4 if i % 2 == 0 else c + 5, 1, 'oak_fence'); v.set(x - 14, c + 4 if i % 2 == 0 else c + 5, 2, 'lantern[hanging=false]')


@elem('Wege und Rastplaetze', 'Koenigsstrasse', 3)
def koenigsstrasse(v, i):
    L = 30
    for x in range(L):
        for dy in range(-3, 4):
            m = 'stone_bricks'
            if abs(dy) == 3: m = 'polished_andesite'
            elif dy == 0 and x % 4 < 2: m = 'smooth_stone'
            elif v.r.random() < .12: m = wahl(v, ['cracked_stone_bricks', 'mossy_stone_bricks'])
            v.set(x - 15, dy, -1, m)
        for dy in (-4, 4): v.set(x - 15, dy, -1, 'stone_brick_slab[type=top]') if False else v.set(x - 15, dy, 0, 'stone_brick_slab[type=bottom]') if x % 2 == 0 else v.set(x - 15, dy, -1, 'cobblestone')
    for x in range(0, L, 10):
        for dy in (-5, 5):
            for z in range(3): v.set(x - 15, dy, z, 'stone_brick_wall')
            v.set(x - 15, dy, 3, 'lantern[hanging=false]')
    if i == 1:       # Meilenstein am Rand
        v.fill(3, 6, 0, 3, 6, 1, 'stone_bricks'); v.schild(3, 7, 1, ['Minas Tirith', '48 km'], wand_facing='south')


@elem('Wege und Rastplaetze', 'Hohlweg', 4)
def hohlweg(v, i):
    L = 26
    for x in range(L):
        for dy in range(-1, 2):
            for z in range(-4, 0): v.set(x - 13, dy, z, 'air')
            v.set(x - 13, dy, -4, 'dirt_path')
        for side in (-1, 1):
            for dy in range(2, 7):
                h = rnd(v, 1, 2) + (1 if dy < 5 else 0)
                for z in range(0, h): v.set(x - 13, side * dy, z, 'dirt')
                v.set(x - 13, side * dy, h - 1, 'grass_block')
                if v.r.random() < .35: v.set(x - 13, side * dy, h, wahl(v, ['oak_leaves[distance=1,persistent=true]', 'short_grass', 'fern']))
            for z in range(-4, 0):
                if v.r.random() < .25: v.set(x - 13, side * 2, z, 'rooted_dirt') if False else v.set(x - 13, side * 2, z, wahl(v, ['rooted_dirt', 'dirt', 'coarse_dirt']))
                else: v.set(x - 13, side * 2, z, 'dirt')
    for _ in range(3): v.einfuegen(baum_vox('oak', rnd(v, 0, 15)), rnd(v, -10, 10) , wahl(v, [-5, 5]), 2)


@elem('Wege und Rastplaetze', 'Bergpfad mit Stufen', 3)
def bergpfad(v, i):
    for y in range(-12, 13):
        for x in range(-6, 7):
            h = max(0, int((y + 12) * 0.45))
            for z in range(-1, h): v.set(x, y, z, wahl(v, ['stone', 'stone', 'andesite']))
            v.set(x, y, h - 1 if h else -1, 'grass_block' if h == 0 or v.r.random() < .6 else 'stone')
    ph = 0
    for y in range(-12, 13):
        x = round(math.sin(y * .45) * 3); h = max(0, int((y + 12) * 0.45))
        v.set(x, y, h, 'air') if False else None
        st = int((y + 12) * 0.45) - 1
        for dx in (0, 1):
            v.set(x + dx, y, max(0, st + 1) - 1 if st >= -1 else -1, 'dirt_path') if False else v.set(x + dx, y, st if st >= 0 else -1, 'stone_stairs[facing=south,half=bottom,shape=straight]' if st >= 0 and (y % 2 == 0) else 'dirt_path')
        v.set(x + 2, y, max(st + 1, 0), 'cobblestone_wall')
        v.set(x - 1, y, max(st + 1, 0), 'cobblestone_wall') if False else None


@elem('Wege und Rastplaetze', 'Passstrasse mit Serpentinen', 3)
def pass_(v, i):
    R = 11; H = 9
    for x in range(-R, R + 1):
        for y in range(-R, R + 1):
            d = math.hypot(x, y)
            if d <= R:
                h = int(H * (1 - d / R) + .5)
                for z in range(-1, h): v.set(x, y, z, wahl(v, ['stone', 'dirt']) if z < h - 1 else 'grass_block')
    for k in range(0, 360 * 3, 4):
        a = math.radians(k); r = R - 1 - k / (360 * 3) * (R - 3)
        x, y = round(math.cos(a) * r), round(math.sin(a) * r)
        h = int(H * (1 - math.hypot(x, y) / R) + .5)
        for dx, dy in ((0, 0), (1, 0), (0, 1)): v.set(x + dx, y + dy, max(h - 1, -1), 'gravel')


@elem('Wege und Rastplaetze', 'Wegkreuz', 4)
def wegkreuz(v, i):
    for x in range(-7, 8):
        v.set(x, 0, -1, 'dirt_path'); v.set(x, 1, -1, 'dirt_path') if False else None
    for y in range(-7, 8): v.set(0, y, -1, 'dirt_path')
    for z in range(4): v.set(2, 2, z, 'stone_brick_wall' if i % 2 == 0 else 'oak_log[axis=y]')
    v.set(1, 2, 2, 'stone_brick_wall' if i % 2 == 0 else 'oak_fence'); v.set(3, 2, 2, 'stone_brick_wall' if i % 2 == 0 else 'oak_fence')
    v.set(2, 2, 4, 'stone_brick_wall' if i % 2 == 0 else 'oak_fence')
    v.fill(1, 1, 0, 3, 3, 0, 'cobblestone') if False else None
    v.set(-3, 3, 0, stairs('oak', 'east')); v.set(-3, 4, 0, stairs('oak', 'east'))
    for _ in range(6): v.put(rnd(v, 0, 4), rnd(v, 1, 4), 0, wahl(v, ['poppy', 'cornflower', 'oxeye_daisy']))


@elem('Wege und Rastplaetze', 'Wegweiser', 6)
def wegweiser(v, i):
    ziel = [ORTE[(i * 2 + k) % len(ORTE)] for k in range(4)]
    for z in range(4): v.set(0, 0, z, 'stripped_oak_log[axis=y]' if i % 2 else 'oak_log[axis=y]')
    v.set(0, 0, 4, 'oak_slab[type=bottom]')
    seiten = [('south', 0, 1), ('east', 1, 0), ('north', 0, -1), ('west', -1, 0)]
    for k, (fc, dx, dy) in enumerate(seiten[:2 + i % 3]):
        v.schild(dx, dy, 2 if k % 2 == 0 else 3, [ziel[k], '%s km' % (5 + (i * 7 + k * 13) % 90)], wand_facing=fc)


@elem('Wege und Rastplaetze', 'Meilenstein', 4)
def meilenstein(v, i):
    m = wahl(v, ['stone_bricks', 'smooth_stone', 'andesite', 'mossy_cobblestone'])
    v.set(0, 0, 0, m); v.set(0, 0, 1, m); v.set(0, 0, 2, slab('stone_brick', 'bottom'))
    v.schild(0, 1, 1, [ORTE[i % len(ORTE)], '%d km' % (12 + i * 17)], wand_facing='south')


@elem('Wege und Rastplaetze', 'Rastplatz mit Feuerstelle', 4)
def rastplatz(v, i):
    for k in range(8): v.set(round(math.cos(k * .785) * 2), round(math.sin(k * .785) * 2), 0, wahl(v, ['cobblestone', 'mossy_cobblestone', 'stone']))
    v.set(0, 0, 0, 'campfire[lit=true,signal_fire=false]'); v.set(0, 0, -1, 'coal_block') if False else None
    for dx, dy, fc in ((-4, 0, 'east'), (4, 0, 'west'), (0, 4, 'north')):
        v.set(dx, dy, 0, 'oak_log[axis=%s]' % ('z' if dx == 0 else 'x')); v.set(dx + (1 if dx < 0 else -1 if dx > 0 else 0), dy + (0 if dx else -1), 0, 'oak_log[axis=%s]' % ('z' if dx == 0 else 'x')) if False else None
        v.set(dx, dy, 0, stairs('oak', fc) if i % 2 else 'oak_log[axis=%s]' % ('z' if dx == 0 else 'x'))
    v.set(-4, -3, 0, 'barrel[facing=up]'); v.set(-5, -3, 0, 'oak_fence'); v.set(-5, -3, 1, 'oak_fence'); v.set(-5, -3, 2, 'lantern[hanging=false]')
    for y in range(-5, 6):
        for x in range(-6, 7):
            if math.hypot(x, y) < 5 and v.r.random() < .5: v.set(x, y, -1, wahl(v, ['coarse_dirt', 'dirt_path', 'gravel']))
    if i == 3:       # Unterstand
        for x in (-7, -5): v.set(x, 5, 0, 'oak_log[axis=y]'); v.set(x, 5, 1, 'oak_log[axis=y]'); v.set(x, 5, 2, 'oak_log[axis=y]')
        v.fill(-8, 4, 3, -4, 7, 3, 'spruce_slab[type=bottom]')


@elem('Wege und Rastplaetze', 'Lagerfeuer erloschen', 3)
def lagerfeuer(v, i):
    for k in range(8): v.set(round(math.cos(k * .785) * 1.7), round(math.sin(k * .785) * 1.7), 0, wahl(v, ['cobblestone', 'stone', 'blackstone']))
    v.set(0, 0, 0, 'campfire[lit=false]')
    for _ in range(6): v.set(rnd(v, -3, 3), rnd(v, -3, 3), -1, wahl(v, ['coal_block', 'blackstone', 'coarse_dirt', 'gravel']))
    for dx, dy in ((-3, 1), (3, -1)): v.set(dx, dy, 0, 'oak_log[axis=z]')
    v.set(0, 3, 0, 'cauldron') if i == 2 else None


@elem('Wege und Rastplaetze', 'Brunnen', 6)
def brunnen(v, i):
    m = ['cobblestone', 'stone_bricks', 'mossy_cobblestone', 'stone_bricks', 'cobblestone', 'andesite'][i]
    for x in range(-2, 3):
        for y in range(-2, 3):
            if max(abs(x), abs(y)) == 2: v.set(x, y, 0, m); v.set(x, y, -1, m)
            else:
                for k in range(1, 4): v.set(x, y, -k, 'water' if k < 3 else 'stone_bricks')
    for x in (-2, 2):
        for y in (-2, 2):
            for z in range(1, 4): v.set(x, y, z, 'oak_fence' if i % 2 == 0 else 'stone_brick_wall')
    if i % 3 != 2:
        v.fill(-3, -3, 4, 3, 3, 4, 'spruce_slab[type=bottom]') if i % 2 == 0 else v.fill(-2, -2, 4, 2, 2, 4, 'stone_brick_slab[type=bottom]')
        v.set(0, 0, 3, 'chain[axis=y]'); v.set(0, 0, 2, 'chain[axis=y]'); v.set(0, 0, 1, 'cauldron') if False else v.set(0, 0, 1, 'lantern[hanging=true]') if False else None
        v.set(0, 0, 4, 'oak_fence') if False else None
    for dx, dy in ((3, 0), (0, 3)): v.set(dx, dy, -1, 'dirt_path')


@elem('Wege und Rastplaetze', 'Wegschrein', 4)
def wegschrein(v, i):
    m = ['stone_bricks', 'mossy_stone_bricks', 'cobblestone', 'smooth_stone'][i]
    v.fill(-1, 0, 0, 1, 0, 0, m); v.fill(-1, 0, 1, 1, 0, 2, m)
    v.set(0, 0, 1, 'air'); v.set(0, 0, 2, 'air') if False else None
    v.set(0, 0, 1, 'lantern[hanging=false]') if i % 2 == 0 else v.set(0, 0, 1, 'candle[candles=3,lit=true]')
    v.fill(-2, -1, 3, 2, 1, 3, 'stone_brick_slab[type=bottom]'); v.set(0, 0, 3, 'stone_bricks') if False else None
    v.fill(-1, 0, 3, 1, 0, 3, m); v.set(0, 0, 4, 'stone_brick_slab[type=bottom]')
    v.set(0, 1, 0, 'oak_log[axis=y]') if False else None
    for dx in (-1, 1): v.set(dx, 2, 0, 'poppy') if i % 2 else v.set(dx, 2, 0, 'azure_bluet')


@elem('Wege und Rastplaetze', 'Bank und Tisch', 6)
def bank(v, i):
    h = wahl(v, ['oak', 'spruce', 'birch', 'dark_oak'])
    if i % 2 == 0:
        for x in range(3): v.set(x, 0, 0, slab(h, 'bottom'))
        v.set(0, 0, -1, 'air'); v.set(-1, 0, 0, '%s_log[axis=y]' % h) if False else None
        v.set(0, 1, 0, stairs(h, 'north') if False else '%s_fence' % h) if False else None
        for x in (0, 2): v.set(x, 0, -0, slab(h, 'bottom'))
    else:
        v.set(0, 0, 0, '%s_fence' % h); v.set(0, 0, 1, '%s_pressure_plate' % h)
        v.set(-1, 0, 0, stairs(h, 'east')); v.set(1, 0, 0, stairs(h, 'west'))
        v.set(0, -1, 0, stairs(h, 'south')); v.set(0, 1, 0, stairs(h, 'north'))
