"""Elemente: Gewaesser, Ufer, Landwirtschaft, Wege und Bruecken."""
import math

from katalog import elem, rnd, uni, wahl, gras_oben, rand_scheibe, baum_vox, kurve_xy
from voxel import stairs, slab


def becken(v, flaeche, tiefe, boden='gravel', rand=None):
    """Wasserbecken in den Boden schneiden: Wasser bis z=-1, Boden unten, Randzellen aus Material rand."""
    fl = set(flaeche)
    for (x, y) in fl:
        for k in range(tiefe):
            v.set(x, y, -1 - k, 'water')
        v.set(x, y, -1 - tiefe, wahl(v, boden) if isinstance(boden, list) else boden)
    if rand:
        for (x, y) in fl:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = (x + dx, y + dy)
                if p not in fl:
                    v.set(p[0], p[1], -1, wahl(v, rand) if isinstance(rand, list) else rand)
    return fl


def stroemung(v, L, breite, tiefe, amp, rand=('sand', 'gravel', 'coarse_dirt'), x0=0):
    """Geschwungener Bachlauf entlang x. Gibt die Mittellinie zurueck."""
    kv = kurve_xy(v, L, amp)
    for x in range(L + 1):
        cy = round(kv[x]); w = breite // 2
        for y in range(cy - w, cy + w + 1):
            for k in range(tiefe): v.set(x0 + x, y, -1 - k, 'water')
            v.set(x0 + x, y, -1 - tiefe, wahl(v, ['gravel', 'gravel', 'sand', 'cobblestone']))
        for y in (cy - w - 1, cy + w + 1): v.set(x0 + x, y, -1, wahl(v, list(rand)))
    return kv


# ---------------------------------------------------------------- Gewaesser
@elem('Gewaesser', 'Quelltopf', 5)
def quelltopf(v, i):
    fl = rand_scheibe(v, 0, 0, uni(v, 2, 3.2), wob=.3)
    becken(v, fl, 2, ['clay', 'gravel'], ['mossy_cobblestone', 'stone', 'cobblestone'])
    for x in range(1, 8): v.set(x + 2, 0, -1, 'water'); v.set(x + 2, 0, -2, 'gravel'); v.set(x + 2, -1, -1, 'coarse_dirt'); v.set(x + 2, 1, -1, 'coarse_dirt')
    for _ in range(5): v.put(rnd(v, -3, 3), rnd(v, -3, 3), 0, wahl(v, ['fern', 'moss_carpet', 'brown_mushroom']))
    v.ellipsoid(-2, -1, 0, 1.4, 1.2, 1.2, 'mossy_cobblestone', ero=.3, zmin=0)


@elem('Gewaesser', 'Tuempel', 6)
def tuempel(v, i):
    fl = rand_scheibe(v, 0, 0, uni(v, 4, 7), uni(v, 3, 6), wob=.35)
    becken(v, fl, rnd(v, 2, 3), ['clay', 'gravel', 'sand'], [['sand', 'gravel', 'clay', 'mud'][i % 4], 'coarse_dirt'])
    wl = [(x, y) for x, y in fl]
    for x, y in wl:
        if v.r.random() < .12: v.set(x, y, 0, 'lily_pad')
    rand = [p for p in {(x + dx, y + dy) for x, y in fl for dx in (-1, 0, 1) for dy in (-1, 0, 1)} if p not in set(fl)]
    for x, y in rand:
        if v.r.random() < .15: v.set(x, y, 0, wahl(v, ['short_grass', 'fern', 'tall_grass[half=lower]']))


@elem('Gewaesser', 'Schilfguertel', 5)
def schilf(v, i):
    for x in range(-6, 7):
        for y in range(-4, 5):
            if v.r.random() > .85 or math.hypot(x / 6.5, y / 4.5) > 1: continue
            if (x + y) % 2 == 0:
                v.set(x, y, -1, wahl(v, ['sand', 'dirt']))
                for k in range(rnd(v, 2, 4)): v.set(x, y, k, 'sugar_cane[age=%d]' % rnd(v, 0, 15))
            else:
                v.set(x, y, -1, 'water'); v.set(x, y, -2, 'mud')
    for _ in range(4): v.put(rnd(v, -6, 6), rnd(v, -4, 4), -1, 'water')


@elem('Gewaesser', 'Furt', 4)
def furt(v, i):
    stroemung(v, 22, 5, 2, 0.8)
    for x in range(8, 15):
        for y in range(-3, 4):
            if y in (-2, 0, 2) and (x + y) % 2 == 0 or v.r.random() < .12:
                v.set(x, y, -1, wahl(v, ['stone', 'cobblestone', 'mossy_cobblestone', 'andesite']))
    for x in range(9, 14):
        for y in range(-4, 5): v.set(x, y, -3, 'gravel')


@elem('Gewaesser', 'Bachlauf', 5)
def bach(v, i):
    stroemung(v, 28, rnd(v, 2, 3), 2, uni(v, 1.5, 3), x0=-14)
    for _ in range(10): v.put(rnd(v, -14, 14), rnd(v, -4, 4), 0, wahl(v, ['fern', 'short_grass', 'cobblestone', 'brown_mushroom']))


@elem('Gewaesser', 'Wasserfall mit Gumpe', 3)
def wasserfall(v, i):
    H = rnd(v, 6, 10)
    for x in range(-6, 7):
        for y in range(-4, 1):
            for z in range(0, H):
                if abs(x) > 2 or y < -1 or True: v.set(x, y, z, wahl(v, ['stone', 'stone', 'andesite', 'mossy_cobblestone', 'tuff']) if z < H - 1 else 'grass_block')
    for x in range(-1, 2):
        for y in range(-4, 1):
            v.set(x, y, H - 1, 'water'); v.set(x, y, H - 2, 'stone')
    # Kante: Wasser faellt in Saeulen
    for x in range(-1, 2):
        for z in range(0, H - 1): v.set(x, 1, z, 'air')
        v.set(x, 0, H - 1, 'water')
        for z in range(0, H - 1): v.set(x, 0, z, 'air'); v.set(x, 1, z, 'water[level=8]')
        v.set(x, 1, H - 1, 'water[level=1]')
    for x in range(-5, 6):
        for y in range(2, 8):
            d = math.hypot(x / 4.6, (y - 4) / 3.2)
            if d <= 1:
                for z in range(-1, 0): pass
                for k in range(3): v.set(x, y, -1 - k, 'water')
                v.set(x, y, -4, 'gravel')
            elif d <= 1.3: v.set(x, y, -1, wahl(v, ['stone', 'mossy_cobblestone', 'sand']))
    for _ in range(6): v.put(rnd(v, -5, 5), rnd(v, 2, 8), 0, wahl(v, ['fern', 'moss_carpet']))
    v.set(0, 2, -1, 'water'); v.set(0, 2, 0, 'air')
    for x in range(-1, 2): v.set(x, 1, -1, 'water'); v.set(x, 1, -2, 'water')


@elem('Gewaesser', 'Biberdamm', 3)
def biberdamm(v, i):
    stroemung(v, 20, 3, 2, 0.6, x0=-10)
    for y in range(-3, 4):
        for x in range(0, 3):
            for z in range(-1, 1 + (1 if abs(y) < 2 else 0)):
                v.set(x, y, z, wahl(v, ['oak_log[axis=z]', 'oak_log[axis=x]', 'stripped_oak_log[axis=z]', 'mud']))
    fl = rand_scheibe(v, -5, 0, 5, 3.5, wob=.3)
    for (x, y) in fl:
        if x < -1:
            for k in range(2): v.set(x, y, -1 - k, 'water')
            v.set(x, y, -3, 'mud')
    v.ellipsoid(-6, 0, 0, 2.6, 2.4, 2, 'oak_log[axis=x]', ero=.2, nur_oben=True)
    for x in range(-9, -3):
        for y in range(-3, 4):
            if v.get(x, y, 0) is None and False: pass
    for p, b in list(v.b.items()):
        if b == 'oak_log[axis=x]' and v.r.random() < .3: v.b[p] = wahl(v, ['mud', 'stripped_oak_log[axis=x]'])


@elem('Gewaesser', 'Meeresboden mit Wrack', 3)
def meeresboden(v, i):
    R = 12
    for x in range(-R, R + 1):
        for y in range(-R, R + 1):
            d = math.hypot(x, y)
            if d <= R:
                t = d / R; tiefe = int(7 * (1 - t * t) + 1)
                for k in range(tiefe): v.set(x, y, -1 - k, 'water')
                v.set(x, y, -1 - tiefe, wahl(v, ['sand', 'sand', 'gravel']))
                if v.r.random() < .08 and tiefe > 2: v.set(x, y, -tiefe, 'seagrass')
                elif v.r.random() < .03 and tiefe > 3:
                    for k in range(rnd(v, 2, min(5, tiefe))): v.set(x, y, -tiefe + k, 'kelp_plant' if k < 2 or False else 'kelp[age=%d]' % rnd(v, 0, 24)) if False else v.set(x, y, -tiefe + k, 'kelp_plant')
                    v.set(x, y, -tiefe + k + 1, 'kelp[age=20]')
                elif v.r.random() < .02 and tiefe > 2:
                    v.set(x, y, -1 - tiefe, wahl(v, ['tube_coral_block', 'brain_coral_block', 'bubble_coral_block', 'fire_coral_block', 'horn_coral_block']))
    # Schiffswrack
    for x in range(-6, 7):
        for y in range(-2, 3):
            d = (x / 6.5) ** 2 + (y / 2.6) ** 2
            if 0.45 < d <= 1 and True:
                for z in range(-7, -3):
                    if z - (-7) < 3 + (3 if abs(x) > 3 else 0) - (1 if v.r.random() < .3 else 0): v.set(x, y, z, 'dark_oak_planks') if z == -7 or abs(y) >= 2 or abs(x) >= 5 else v.set(x, y, z, 'dark_oak_planks')
    for x in range(-5, 6, 2):
        for y in (-2, 2):
            for z in range(-6, -3): v.set(x, y, z, 'dark_oak_log[axis=y]')
    for z in range(-7, -2): v.set(0, 0, z, 'dark_oak_log[axis=y]')
    for z in range(-2, 0): v.set(0, 0, z, 'water')
    v.set(2, 0, -6, 'chest[facing=south]')
    v.set(-2, 1, -6, 'sea_pickle[pickles=3]')


@elem('Gewaesser', 'Mangroven im Flachwasser', 4)
def mangrove(v, i):
    fl = rand_scheibe(v, 0, 0, 9, 8, wob=.2)
    for (x, y) in fl:
        v.set(x, y, -1, 'water'); v.set(x, y, -2, 'mud')
    for k in range(rnd(v, 3, 5)):
        tx, ty = rnd(v, -5, 5), rnd(v, -4, 4); H = rnd(v, 5, 8)
        for z in range(-1, H): v.set(tx, ty, z, 'mangrove_log[axis=y]')
        for a in range(rnd(v, 5, 7)):
            ang = a * 1.05 + uni(v, 0, 1); L = rnd(v, 2, 4)
            for s in range(1, L + 1):
                x = tx + round(math.cos(ang) * s); y = ty + round(math.sin(ang) * s)
                z = -1 + (L - s) // 2 + 1
                v.set(x, y, z, 'mangrove_roots[waterlogged=true]' if z <= -1 else 'mangrove_roots[waterlogged=false]')
                v.set(x, y, z - 1, 'mangrove_roots[waterlogged=true]')
        v.ellipsoid(tx, ty, H + .5, 3.2, 3.2, 2.2, 'mangrove_leaves[distance=1,persistent=true]', ero=.4)
        for z in range(-1, H): v.set(tx, ty, z, 'mangrove_log[axis=y]')


@elem('Gewaesser', 'Moor', 4)
def moor(v, i):
    for x, y in rand_scheibe(v, 0, 0, 10, 9, wob=.25):
        r = v.r.random()
        if r < .35: v.set(x, y, -1, 'water'); v.set(x, y, -2, 'mud')
        elif r < .7: v.set(x, y, -1, 'mud')
        else: v.set(x, y, -1, 'moss_block')
        if r > .7 and v.r.random() < .5: v.set(x, y, 0, wahl(v, ['moss_carpet', 'fern', 'dead_bush', 'brown_mushroom']))
        elif .35 <= r <= .7 and v.r.random() < .15: v.set(x, y, 0, wahl(v, ['dead_bush', 'brown_mushroom']))
    for k in range(3): v.einfuegen(baum_vox('dead', i * 3 + k), rnd(v, -6, 6), rnd(v, -5, 5), 0)


@elem('Gewaesser', 'Watt mit Prielen', 3)
def watt(v, i):
    for x in range(-14, 15):
        for y in range(-10, 11):
            v.set(x, y, -1, wahl(v, ['sand', 'sand', 'mud']))
    for k in range(4):
        ph = uni(v, 0, 6); y0 = rnd(v, -7, 7)
        for x in range(-14, 15):
            y = round(y0 + math.sin(ph + x * .3) * 2 + (k - 1.5) * 0)
            for dy in (0, 1): v.set(x, y + dy, -1, 'water'); v.set(x, y + dy, -2, 'sand')
    for _ in range(10): v.put(rnd(v, -14, 14), rnd(v, -10, 10), 0, 'dead_bush')


@elem('Gewaesser', 'Duene mit Treibholz', 4)
def duene(v, i):
    ph = uni(v, 0, 6)
    for x in range(-10, 11):
        for y in range(-7, 8):
            h = 3 - math.hypot(x / 4, y / 3.2) + math.sin(ph + x * .6) * .3
            if h > 0:
                for z in range(-1, int(h)): v.set(x, y, z, 'sand')
            else: v.set(x, y, -1, wahl(v, ['sand', 'gravel']))
    def frei(x, y):   # erste freie Hoehe ueber dem Sand
        h = 3 - math.hypot(x / 4, y / 3.2)
        return max(int(h), 0) if h > 0 else 0
    for _ in range(rnd(v, 2, 4)):
        x, y = rnd(v, -8, 8), rnd(v, -5, 5); L = rnd(v, 3, 6); ax = wahl(v, 'xz'); w = wahl(v, ['oak', 'spruce', 'birch'])
        zellen = [(x + (k if ax == 'x' else 0), y + (k if ax == 'z' else 0)) for k in range(L)]
        zl = max(frei(cx, cy) for cx, cy in zellen)           # Stamm liegt auf dem hoechsten Punkt auf
        for cx, cy in zellen:
            for z in range(-1, zl): v.set(cx, cy, z, 'sand')   # Sand darunter, damit nichts schwebt
            v.set(cx, cy, zl, 'stripped_%s_log[axis=%s]' % (w, ax))
    for _ in range(10):
        x, y = rnd(v, -8, 8), rnd(v, -5, 5)
        v.put(x, y, frei(x, y), 'dead_bush')


# ---------------------------------------------------------------- Bruecken und Stege
def kanal(v, L, breite=5, tiefe=2, x0=0):
    w = breite // 2
    for x in range(x0, x0 + L):
        for y in range(-w, w + 1):
            for k in range(tiefe): v.set(x, y, -1 - k, 'water')
            v.set(x, y, -1 - tiefe, 'gravel')
        for y in (-w - 1, w + 1): v.set(x, y, -1, 'coarse_dirt')


@elem('Bruecken und Stege', 'Holzsteg', 4)
def steg(v, i):
    L = rnd(v, 7, 11); kanal(v, L + 4, 5, 2, -2)
    for x in range(-1, L + 1):
        for y in (-1, 0, 1): v.set(x, y, 0, 'oak_slab[type=bottom]') if False else v.set(x, y, -1, 'oak_planks') if x in (-1, L) else v.set(x, y, 0 - 1 + 1, 'oak_planks') if False else v.set(x, y, 0, 'oak_planks')
    for x in range(0, L + 1, 3):
        for y in (-2, 2): v.set(x, y, 0, 'oak_log[axis=y]'); v.set(x, y, -1, 'oak_log[axis=y]')
    for x in range(0, L):
        v.set(x, -2, 1, 'oak_fence'); v.set(x, 2, 1, 'oak_fence')
    for x in range(-1, L + 1): v.set(x, -2, 0, 'oak_planks'); v.set(x, 2, 0, 'oak_planks')
    v.set(L // 2, 0, 1, 'lantern[hanging=false]') if i % 2 else None


@elem('Bruecken und Stege', 'Holzbruecke gewoelbt', 4)
def holzbruecke(v, i):
    L = 14; kanal(v, L + 6, 5, 2, -3)
    for x in range(0, L + 1):
        t = x / L; h = int(round(math.sin(t * math.pi) * 2.2))
        for y in (-1, 0, 1):
            v.set(x, y, h, 'spruce_planks')
            for z in range(0, h): v.set(x, y, z, 'air') if False else None
        for y in (-2, 2):
            v.set(x, y, h + 1, 'spruce_fence'); v.set(x, y, h, 'spruce_planks')
        if x % 4 == 0:
            for y in (-2, 2):
                for z in range(-1, h + 1): v.set(x, y, z, 'spruce_log[axis=y]')
    for y in (-1, 0, 1):
        for x in range(0, L + 1, 2):
            for z in range(-1, int(round(math.sin(x / L * math.pi) * 2.2))): v.put(x, y, z, 'air')
    for x in (0, L):
        for y in (-2, 2): v.set(x, y, 2, 'lantern[hanging=false]') if False else None


@elem('Bruecken und Stege', 'Steinbruecke (Bogen)', 4)
def steinbruecke(v, i):
    L = 15; kanal(v, L + 8, 7, 3, -4)
    for x in range(0, L + 1):
        t = x / L; h = int(round(math.sin(t * math.pi) * 3))
        for y in range(-2, 3):
            for z in range(-1, h + 1):
                inbogen = (x - L / 2) ** 2 / (L / 2 - 1.5) ** 2 + (z + 1) ** 2 / 5.5 ** 2 < 1 and abs(y) <= 1
                if not inbogen: v.set(x, y, z, wahl(v, ['stone_bricks', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks']) if z < h else 'stone_bricks')
        for y in (-2, 2): v.set(x, y, h + 1, 'stone_brick_wall')
    for y in range(-3, 4): v.set(-1, y, 0, 'stone_brick_slab[type=bottom]'); v.set(L + 1, y, 0, 'stone_brick_slab[type=bottom]')
    for x in (0, L):
        for y in (-2, 2): v.set(x, y, 2, 'lantern[hanging=false]') if False else v.set(x, y, (int(round(math.sin(x / L * math.pi) * 3)) + 2), 'lantern[hanging=false]')


@elem('Bruecken und Stege', 'Haengebruecke', 3)
def haengebruecke(v, i):
    L = 16; D = 9
    for x in range(-3, L + 4):
        for y in range(-5, 6):
            for z in range(-1 - D, 3): v.set(x, y, z, 'air') if 0 <= x <= L else None
            v.set(x, y, -1 - D, 'stone') if 0 <= x <= L else None
    for x in range(0, L + 1):
        for y in range(-5, 6): v.set(x, y, -1 - D, 'stone')
        for y in (-5, 5):
            for z in range(-1 - D, -1): v.set(x, y, z, 'stone') if y else None
    for x in range(-3, 0):
        for y in range(-5, 6): v.set(x, y, -1, 'grass_block')
    for x in range(L + 1, L + 4):
        for y in range(-5, 6): v.set(x, y, -1, 'grass_block')
    for x in range(-1, L + 2):
        sag = -int(round(math.sin((x + 1) / (L + 2) * math.pi) * 1.5)) if False else 0
        for y in (0,): v.set(x, y, -1 if False else 0, 'oak_planks') if False else v.set(x, y, 0, 'oak_slab[type=top]')
        for y in (-1, 1): v.set(x, y, 0, 'oak_slab[type=top]') if x % 2 else v.set(x, y, 0, 'oak_planks')
    for x in range(-1, L + 2):
        for y in (-2, 2):
            v.set(x, y, 1, 'oak_fence'); v.set(x, y, 0, 'chain[axis=z]') if False else None
    for x in (-1, L + 1):
        for y in (-2, 2):
            for z in range(0, 4): v.set(x, y, z, 'stripped_oak_log[axis=y]')
    for x in range(-1, L + 2): v.set(x, -2, 2, 'oak_fence') if x in (-1, L + 1) else None
    for x in range(-3, L + 4):
        for y in (-5, 5): pass


@elem('Bruecken und Stege', 'Anleger mit Hafenbecken', 3)
def anleger(v, i):
    for x in range(-8, 9):
        for y in range(0, 12):
            if math.hypot(x / 8.5, (y - 6) / 6) <= 1:
                for k in range(3): v.set(x, y, -1 - k, 'water')
                v.set(x, y, -4, 'sand')
    for y in range(-2, 9):
        for x in (-1, 0, 1): v.set(x, y, 0, 'oak_planks') if y >= 0 else v.set(x, y, 0, 'oak_planks')
    for y in range(1, 9, 3):
        for x in (-2, 2):
            for z in range(-4, 2): v.set(x, y, z, 'oak_log[axis=y]')
    for y in range(1, 9, 3): v.set(-2, y, 2, 'lantern[hanging=false]') if y == 4 else None
    v.set(2, 0, 1, 'barrel[facing=up]'); v.set(2, 1, 1, 'barrel[facing=up]'); v.set(-2, 0, 1, 'barrel[facing=up]')
    for y in range(0, 9): v.set(-2, y, 1, 'oak_fence') if y % 3 == 1 else None


# ---------------------------------------------------------------- Landwirtschaft
@elem('Landwirtschaft', 'Getreidefeld', 6)
def feld(v, i):
    art = ['wheat', 'wheat', 'carrots', 'potatoes', 'beetroots', 'wheat'][i % 6]
    maxa = 3 if art == 'beetroots' else 7
    for y in range(-5, 6):
        for x in range(-7, 8):
            if y % 4 == 0 and True:
                v.set(x, y, -1, 'water'); continue
            v.set(x, y, -1, 'farmland[moisture=7]')
            v.set(x, y, 0, '%s[age=%d]' % (art, max(0, maxa - rnd(v, 0, 2) if v.r.random() < .4 else maxa)))
    for x in range(-8, 9): v.set(x, -6, 0, 'oak_fence'); v.set(x, 6, 0, 'oak_fence')
    for y in range(-6, 7): v.set(-8, y, 0, 'oak_fence'); v.set(8, y, 0, 'oak_fence')
    v.set(0, 6, 0, 'oak_fence_gate[facing=south,open=false]')
    v.set(10, 5, 0, 'hay_block[axis=y]'); v.set(10, 6, 0, 'hay_block[axis=y]'); v.set(10, 5, 1, 'hay_block[axis=y]')


@elem('Landwirtschaft', 'Gemuesegarten', 4)
def garten(v, i):
    arten = ['carrots[age=7]', 'potatoes[age=7]', 'beetroots[age=3]', 'wheat[age=7]', 'pumpkin', 'melon']
    for bx in range(2):
        for by in range(3):
            a = arten[(bx * 3 + by + i) % 6]
            for x in range(bx * 6 - 6, bx * 6 - 1):
                for y in range(by * 4 - 6, by * 4 - 3):
                    if a in ('pumpkin', 'melon'):
                        v.set(x, y, -1, 'grass_block'); v.set(x, y, 0, a) if (x + y) % 2 == 0 else None
                    else:
                        v.set(x, y, -1, 'farmland[moisture=7]'); v.set(x, y, 0, a)
    for y in range(-6, 6): v.set(0, y, -1, 'dirt_path')
    for x in range(-7, 7): v.set(x, -7, 0, 'oak_fence'); v.set(x, 6, 0, 'oak_fence')
    for y in range(-7, 7): v.set(-7, y, 0, 'oak_fence'); v.set(6, y, 0, 'oak_fence')
    v.set(0, 6, 0, 'oak_fence_gate[facing=south,open=false]'); v.set(0, 6, -1, 'dirt_path')
    v.set(-7 + 1, 5, 0, 'composter[level=4]'); v.set(5, 5, 0, 'barrel[facing=up]')
    v.set(3, 0, 0, 'oak_fence'); v.set(3, 0, 1, 'oak_fence'); v.set(3, 0, 2, 'carved_pumpkin[facing=south]'); v.set(2, 0, 1, 'oak_fence'); v.set(4, 0, 1, 'oak_fence')


@elem('Landwirtschaft', 'Weinberg am Hang', 3)
def weinberg(v, i):
    for y in range(-10, 11):
        for x in range(-9, 10):
            h = max(0, (y + 10) // 4)
            for z in range(-1, h): v.set(x, y, z, 'dirt')
            v.set(x, y, h - 1 if h > 0 else -1, 'grass_block')
            if h > 0 and y % 4 == 0: v.set(x, y, h - 1, 'cobblestone_wall') if False else None
    for y in range(-9, 11, 3):
        h = max(0, (y + 10) // 4)
        for x in range(-8, 9):
            v.set(x, y, h, 'dark_oak_fence') if x % 4 == 0 else None
            if x % 4 != 0: v.set(x, y, h, 'oak_leaves[distance=1,persistent=true]')
            else: v.set(x, y, h + 1, 'dark_oak_fence')
    for y in range(-10, 11, 4):
        if y > -10:
            h = max(0, (y + 10) // 4)
            for x in range(-9, 10): v.set(x, y - 1, h - 1 if h else -1, 'stone_brick_wall') if False else None


@elem('Landwirtschaft', 'Obstwiese', 4)
def obstwiese(v, i):
    arten = ['cherry', 'blossom', 'oak', 'cherry']
    for gx in range(-2, 3):
        for gy in range(-1, 2):
            if (gx + gy) % 2 == 0 or v.r.random() < .3:
                art = arten[(i + gx + gy) % 4]
                v.einfuegen(baum_vox(art, rnd(v, 0, 15)), gx * 7 + rnd(v, -1, 1), gy * 7 + rnd(v, -1, 1), 0)
    for _ in range(20): v.put(rnd(v, -14, 14), rnd(v, -9, 9), 0, 'pink_petals[flower_amount=2,facing=east]') if i % 2 == 0 else v.put(rnd(v, -14, 14), rnd(v, -9, 9), 0, 'short_grass')


@elem('Landwirtschaft', 'Weide mit Zaun', 4)
def weide(v, i):
    for x in range(-8, 9):
        v.set(x, -6, 0, 'oak_fence'); v.set(x, 6, 0, 'oak_fence') if abs(x) > 1 else v.set(x, 6, 0, 'oak_fence_gate[facing=south,open=false]')
    for y in range(-6, 7): v.set(-8, y, 0, 'oak_fence'); v.set(8, y, 0, 'oak_fence')
    for x in range(-8, 9):
        v.set(x, -6, 1, 'oak_fence') if False else None
    v.fill(3, -4, 0, 5, -4, 0, 'oak_slab[type=bottom]'); v.fill(3, -5, 0, 5, -5, 0, 'oak_slab[type=bottom]')
    for x in range(3, 6): v.set(x, -4, -1, 'water') if False else None
    v.set(4, -4, 0, 'water_cauldron[level=3]'); v.set(-6, 3, 0, 'hay_block[axis=y]'); v.set(-6, 4, 0, 'hay_block[axis=y]'); v.set(-5, 4, 0, 'hay_block[axis=y]')
    for _ in range(12): v.put(rnd(v, -7, 7), rnd(v, -5, 5), 0, wahl(v, ['dandelion', 'short_grass', 'oxeye_daisy']))


@elem('Landwirtschaft', 'Zaeune und Mauern', 8)
def zaeune(v, i):
    art = i % 8
    L = rnd(v, 10, 16)
    for x in range(L):
        if art == 0: v.set(x, 0, 0, 'oak_fence')
        elif art == 1: v.set(x, 0, 0, 'spruce_fence'); v.set(x, 0, 1, 'spruce_fence') if x % 4 == 0 else None
        elif art == 2: v.set(x, 0, 0, 'dark_oak_fence' if x % 3 else 'dark_oak_log[axis=y]')
        elif art == 3:
            h = rnd(v, 1, 2); m = wahl(v, ['cobblestone_wall', 'mossy_cobblestone_wall'])
            for z in range(h): v.set(x, 0, z, m)
            if v.r.random() < .25: v.set(x, 0, h, 'moss_carpet')
        elif art == 4:
            for z in range(rnd(v, 1, 3)): v.set(x, 0, z, wahl(v, ['andesite_wall', 'cobblestone_wall', 'stone_brick_wall']))
        elif art == 5: v.set(x, 0, 0, 'oak_fence'); v.set(x, 0, 1, 'oak_trapdoor[facing=north,half=bottom,open=true]') if False else v.set(x, 0, 1, 'oak_fence') if x % 2 == 0 else None
        elif art == 6: v.set(x, 0, 0, 'bamboo_fence'); v.set(x, 0, 1, 'bamboo_fence') if False else None
        else:
            v.set(x, 0, 0, 'oak_fence'); v.set(x, 1, 0, 'oak_fence') if False else None
    if art == 7:
        v.set(L // 2, 0, 0, 'oak_fence_gate[facing=north,open=false]')
        for x in range(L): v.set(x, 0, 1, 'oak_fence') if False else None
    for y in range(1, 6): v.set(L - 1, y, 0, 'oak_fence') if art in (0, 2, 5) else None
    if art in (3, 4): v.set(L // 2, 0, 0, 'air'); v.set(L // 2, 0, 1, 'air')


@elem('Landwirtschaft', 'Heu und Stroh', 6)
def heu(v, i):
    art = i % 3
    if art == 0:     # Heumiete
        for x in range(-4, 5):
            for y in range(-2, 3):
                h = int(3 - math.hypot(x / 2.3, y / 1.1) * 1.0 + .5)
                for z in range(max(0, h)): v.set(x, y, z, 'hay_block[axis=x]')
    elif art == 1:   # Strohballenstapel
        for x in range(4):
            for z in range(4 - x):
                v.set(x, 0, z, 'hay_block[axis=y]'); v.set(x, 1, z, 'hay_block[axis=y]')
    else:            # Heuschober: vier Pfosten, Dach, Heu
        for x in (-2, 2):
            for y in (-2, 2):
                for z in range(5): v.set(x, y, z, 'oak_log[axis=y]')
        v.fill(-3, -3, 5, 3, 3, 5, 'spruce_slab[type=bottom]')
        v.fill(-1, -1, 6, 1, 1, 6, 'spruce_slab[type=bottom]')
        v.ellipsoid(0, 0, 0, 2, 2, 4, 'hay_block[axis=y]', ero=.0, nur_oben=True)


@elem('Landwirtschaft', 'Vogelscheuche', 3)
def vogelscheuche(v, i):
    for z in range(3): v.set(0, 0, z, 'oak_fence')
    v.set(-1, 0, 2, 'oak_fence'); v.set(1, 0, 2, 'oak_fence')
    v.set(0, 0, 1, 'hay_block[axis=y]'); v.set(0, 0, 3, 'carved_pumpkin[facing=south]')
    v.set(0, 0, 4, 'oak_pressure_plate') if i % 2 else v.set(0, 0, 4, 'brown_carpet')
    for x in range(-3, 4):
        for y in range(-3, 4): v.set(x, y, -1, 'farmland[moisture=7]'); v.set(x, y, 0, 'wheat[age=7]') if (x, y) != (0, 0) and abs(x) + abs(y) > 1 and v.get(x, y, 0) is None else None


@elem('Landwirtschaft', 'Bienenstand', 3)
def bienen(v, i):
    for x in range(-2, 3):
        v.set(x, 0, 0, 'oak_planks') if False else None
    for x in (-3, 0, 3):
        for z in range(2): v.set(x, 0, z, 'oak_fence')
    v.fill(-4, 0, 2, 4, 0, 2, 'spruce_planks')
    for x in (-3, 0, 3):
        v.set(x, 0, 3, 'beehive[facing=south,honey_level=%d]' % rnd(v, 0, 5)) if True else None
    v.fill(-4, 0, 4, 4, 0, 4, 'spruce_slab[type=bottom]')
    for _ in range(12): v.put(rnd(v, -5, 5), rnd(v, -4, 4), 0, wahl(v, ['cornflower', 'dandelion', 'allium', 'lilac[half=lower]']))


@elem('Landwirtschaft', 'Terrassenfeld', 3)
def terrassen(v, i):
    for t in range(4):
        for x in range(-9, 10):
            for y in range(-3 + t * -3, 0 + t * -3 + 0):
                pass
    for t in range(4):
        y0 = t * 4 - 8
        for y in range(y0, y0 + 4):
            for x in range(-9, 10):
                for z in range(-1, t): v.set(x, y, z, 'dirt')
                v.set(x, y, t - 1, 'farmland[moisture=7]' if y > y0 else 'grass_block')
                if y > y0: v.set(x, y, t, wahl(v, ['wheat[age=7]', 'carrots[age=7]', 'potatoes[age=7]'])) if t % 2 == 0 else v.set(x, y, t, 'wheat[age=6]')
        for x in range(-9, 10):
            for z in range(-1, t): v.set(x, y0, z, wahl(v, ['cobblestone', 'mossy_cobblestone', 'stone']))
    for y in range(-8, 8): v.set(-10, y, 0, 'air')
