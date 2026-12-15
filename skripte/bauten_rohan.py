"""Rohan-Bauten fuer Edoras: Langhaeuser, Kleinhaeuser, Stallungen, Speicher, Schmiede, Brunnen, Koppeln, Laternen.
Jedes Gebaeude ist ein Vox: Boden bei z = -1, Tuer zur Suedseite (+y). Kein Heuballen auf Daechern: Daecher sind glatte Treppendaecher
(Schindeln aus Fichte und Schwarzeiche, Reet-Optik aus Bambus-Mosaik, Rasensoden aus Moos).
"""
import math, random
from voxel import Vox, stairs, slab

# ---------------------------------------------------------------- Materialien
FUND = ['cobblestone', 'mossy_cobblestone', 'stone_bricks', 'andesite', 'cobblestone', 'stone']
WAND = [['spruce_planks', 'spruce_planks', 'oak_planks', 'stripped_spruce_log[axis=y]'],
        ['dark_oak_planks', 'spruce_planks', 'dark_oak_planks'],
        ['oak_planks', 'birch_planks', 'oak_planks', 'spruce_planks']]
BLUMEN = ['red_tulip', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'poppy', 'dandelion']

DAECHER = {
    'schindel_dunkel': [('dark_oak', 'dark_oak_planks', 5), ('spruce', 'spruce_planks', 2), ('stripped_dark_oak', 'x', 0)],
    'schindel_fichte': [('spruce', 'spruce_planks', 6), ('dark_oak', 'dark_oak_planks', 2)],
    'reet': [('bamboo_mosaic', 'bamboo_mosaic', 7), ('bamboo', 'bamboo_planks', 2), ('jungle', 'jungle_planks', 1)],
    'soden': [('mossy_cobblestone', 'mossy_cobblestone', 0)],
    'birke': [('birch', 'birch_planks', 6), ('spruce', 'spruce_planks', 1)],
}
FIRST = {'schindel_dunkel': 'dark_oak', 'schindel_fichte': 'spruce', 'reet': 'bamboo_mosaic', 'birke': 'birch'}


def wahl(r, liste):
    return r.choice(liste)


def wgt(r, liste):
    tot = sum(w for _, _, w in liste if w > 0)
    q = r.random() * tot
    for (a, b, w) in liste:
        if w <= 0: continue
        q -= w
        if q <= 0: return a, b
    return liste[0][0], liste[0][1]


# ---------------------------------------------------------------- Dach
def dach(v, x0, y0, x1, y1, z, art, ov=1, gov=1, first='x'):
    """Treppendach (Firstrichtung x oder y) ueber dem Rechteck. Gibt (Firsthoehe z) zurueck."""
    r = v.r
    pal = DAECHER[art]
    if first == 'x':
        a0, a1, b0, b1 = y0 - ov, y1 + ov, x0 - gov, x1 + gov
    else:
        a0, a1, b0, b1 = x0 - ov, x1 + ov, y0 - gov, y1 + gov
    lo, hi, l = a0, a1, 0
    def put(b, a, zz, blk):
        if first == 'x': v.set(b, a, zz, blk)
        else: v.set(a, b, zz, blk)
    nl = (('south', 'north') if first == 'x' else ('east', 'west'))
    while lo <= hi:
        for b in range(b0, b1 + 1):
            if art == 'soden':
                blk = r.choice(['moss_block', 'moss_block', 'grass_block', 'moss_block'])
                put(b, lo, z + l, blk); put(b, hi, z + l, blk)
                if lo + 1 < hi: put(b, lo + 1, z + l, 'moss_block'); put(b, hi - 1, z + l, 'moss_block')
                if r.random() < .12: put(b, lo, z + l + 1, r.choice(['short_grass', 'fern', 'oxeye_daisy']))
                continue
            sm, fb = wgt(r, pal)
            if lo == hi:
                put(b, lo, z + l, ('%s_slab[type=bottom]' % sm))
            else:
                put(b, lo, z + l, stairs(sm, nl[0])); put(b, hi, z + l, stairs(sm, nl[1]))
                if lo + 1 < hi:        # Fuellblock neben der Stufe, genau unter der naechsten Stufenreihe: Dach ohne Hohlraeume
                    put(b, lo + 1, z + l, fb); put(b, hi - 1, z + l, fb)
        lo += 1; hi -= 1; l += 1
    return z + l


def giebel_wand(v, x0, y0, x1, y1, z, blk, ov, balken='dark_oak_log', first='x'):
    """Giebelwaende schliessen (Dreieck), mit Zierbalken."""
    if first == 'x':
        for k in range((y1 - y0 + 2 * ov) // 2 + 1):
            for y in range(y0 - ov + k + 1, y1 + ov - k):
                if y0 <= y <= y1:
                    for x in (x0, x1): v.set(x, y, z + k, blk)
    else:
        for k in range((x1 - x0 + 2 * ov) // 2 + 1):
            for x in range(x0 - ov + k + 1, x1 + ov - k):
                if x0 <= x <= x1:
                    for y in (y0, y1): v.set(x, y, z + k, blk)


# ---------------------------------------------------------------- Waende
def fachwerk(v, x0, y0, x1, y1, h, mats, post='dark_oak_log[axis=y]', abstand=3):
    r = v.r
    for z in range(0, h):
        for x in range(x0, x1 + 1):
            for y in (y0, y1):
                v.set(x, y, z, r.choice(mats))
        for y in range(y0, y1 + 1):
            for x in (x0, x1):
                v.set(x, y, z, r.choice(mats))
    for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        for z in range(0, h): v.set(x, y, z, post)
    for x in range(x0 + abstand, x1, abstand):
        for y in (y0, y1):
            for z in range(0, h): v.set(x, y, z, post)
    for y in range(y0 + abstand, y1, abstand):
        for x in (x0, x1):
            for z in range(0, h): v.set(x, y, z, post)
    # Riegel
    for x in range(x0, x1 + 1):
        for y in (y0, y1): v.set(x, y, h - 1, 'stripped_dark_oak_log[axis=x]')
    for y in range(y0, y1 + 1):
        for x in (x0, x1): v.set(x, y, h - 1, 'stripped_dark_oak_log[axis=z]')


def sockel(v, x0, y0, x1, y1, art=None):
    r = v.r
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                v.set(x, y, 0, r.choice(FUND))


def fenster(v, x, y, z, seite, rand=True):
    """Fenster mit Rahmen, Sohlbank mit Blumenkasten (aussen), Sturz."""
    r = v.r
    v.set(x, y, z, 'glass_pane')
    dx, dy = {'s': (0, 1), 'n': (0, -1), 'o': (1, 0), 'w': (-1, 0)}[seite]
    v.set(x + dx, y + dy, z - 1 + 0, 'spruce_slab[type=top]') if False else None
    # Blumenkasten: Platte unter dem Fenster (oberes Halbblock), Blumen darauf, an der Aussenwand
    v.set(x + dx, y + dy, z - 1, 'spruce_slab[type=top]')
    v.set(x + dx, y + dy, z, r.choice(BLUMEN))


def tuer_vorbau(v, tx, y1, h_wand, art, bank=True):
    """Vordach ueber der Tuer (Pultdach), zwei Pfosten, Stufe, Bank, Faesser."""
    r = v.r
    for dx in (-2, 2):
        for z in range(0, 3): v.set(tx + dx, y1 + 2, z, 'stripped_dark_oak_log[axis=y]')
        v.set(tx + dx, y1 + 2, -1, 'cobblestone')
    for dx in range(-2, 3):
        v.set(tx + dx, y1 + 2, 3, 'dark_oak_planks')
        v.set(tx + dx, y1 + 1, 3, stairs('spruce', 'north'))
        v.set(tx + dx, y1 + 3, 3, stairs('spruce', 'north')) if False else None
        v.set(tx + dx, y1 + 1, -1, 'cobblestone')
    for dx in range(-1, 2):
        v.set(tx + dx, y1 + 2, -1, 'stone_bricks')
        v.set(tx + dx, y1 + 3, -1, 'cobblestone')
    v.set(tx - 1, y1 + 2, 3, 'lantern[hanging=true]') if False else None
    v.set(tx - 2, y1 + 2, 2, 'lantern[hanging=true]')
    if bank:
        v.set(tx + 3, y1 + 1, 0, stairs('spruce', 'south'))
        v.set(tx - 3, y1 + 1, 0, 'barrel[facing=up]')
        v.set(tx - 3, y1 + 2, 0, 'barrel[facing=up]') if r.random() < .5 else None


SCHORN = ['stone_bricks', 'stone_bricks', 'cobblestone', 'andesite', 'mossy_stone_bricks', 'stone_bricks', 'cracked_stone_bricks']


def schornstein(v, x, y, z0, zc, rich=-1):
    """Schornstein an der Giebelwand in Kreuzform: ein Zugblock in der Mitte, je ein Block an drei Seiten (die vierte Seite ist die Hauswand),
    insgesamt 3 Bloecke breit. Unten sitzt das Herdfeuer im Zug, zum Hausinneren oeffnet sich die Wand zu einer Feuerstelle (2 Bloecke hoch).
    Der Zug bleibt bis ueber das Dach frei, der Rauch steigt aus der offenen Mitte auf. zc = oberste Steinlage, darueber ein Kranz aus Halbplatten.
    x: Zugzelle neben der Wand, rich=-1 Schornstein westlich des Hauses, +1 oestlich."""
    r = v.r if getattr(v, 'r', None) else random.Random(x * 7 + y)
    arme = [(x + rich, y), (x, y - 1), (x, y + 1)]
    for (ax, ay) in arme:
        for z in range(z0 - 1, zc + 1):
            v.set(ax, ay, z, 'cobblestone' if z < z0 + 2 else r.choice(SCHORN))
        v.set(ax, ay, zc + 1, 'stone_brick_slab[type=bottom]')
    v.set(x, y, z0 - 1, 'cobblestone')
    v.set(x, y, z0, 'campfire[lit=true,signal_fire=false]')
    for z in range(z0 + 1, zc + 2): v.set(x, y, z, 'air')
    v.set(x - rich, y, z0, 'air'); v.set(x - rich, y, z0 + 1, 'air')          # Feuerstelle zum Hausinneren
    v.set(x - rich, y, z0 - 1, 'cobblestone')
    for dy in (-1, 1): v.set(x - rich, y + dy, z0, 'stone_bricks')            # Wangen der Feuerstelle


def giebelzier(v, x, y, top, n=2, gold=False):
    """Pferdekopf-Y auf dem Giebelende: Stamm auf dem First, zwei Arme, die schraeg nach aussen und oben laufen.
    Jede Stufe besteht aus zwei uebereinander liegenden Bloecken, damit sie Flaechenkontakt zur naechsten hat (reine Diagonalen schweben).
    top = erste Zelle ueber dem First (Firstzeile liegt bei top-1)."""
    for d in range(0, n + 1):
        for s_ in ((0,) if d == 0 else (-1, 1)):
            yy = y + s_ * d
            for zz in (top + d - 1, top + d):
                v.set(x, yy, zz, 'dark_oak_planks')
    if gold:
        for s_ in (-1, 1): v.set(x, y + s_ * n, top + n, 'gold_block')
        v.set(x, y, top + 1, 'gold_block')


def moebel(v, x0, y0, x1, y1, seed_r):
    r = seed_r
    # Feuerstelle an der Westwand
    cy = (y0 + y1) // 2
    for dy in (-1, 0, 1): v.set(x0, cy + dy, -1, 'stone_bricks')              # Herdplatte vor der Feuerstelle des Schornsteins (kein zweites Feuer ohne Zug)
    # Betten, Truhen, Regale, Tisch mit Stuehlen
    by = y0
    for k in range(0, 2):
        yy = y0 + k * 2
        if yy + 1 <= y1 - 1:
            v.set(x1, yy, 0, 'red_bed[facing=west,part=head]' if False else 'red_carpet')
    v.set(x1, y0, 0, 'barrel[facing=up]'); v.set(x1, y1, 0, 'chest[facing=west]')
    for x in range(x0 + 3, x1 - 2, 3):
        v.set(x, y0, 0, 'bookshelf') if r.random() < .4 else v.set(x, y0, 0, 'barrel[facing=up]')
        v.set(x, y0, 1, 'lantern[hanging=false]') if r.random() < .3 else None
    tx = (x0 + x1) // 2
    v.set(tx, cy, 0, 'spruce_fence'); v.set(tx, cy, 1, 'spruce_pressure_plate')
    v.set(tx - 1, cy, 0, stairs('spruce', 'east')); v.set(tx + 1, cy, 0, stairs('spruce', 'west'))
    v.set(tx, cy + 1, 0, stairs('spruce', 'north')) if cy + 1 < y1 else None


# ---------------------------------------------------------------- Langhaus
def langhaus(seed, L=None, B=None, dach_art=None, stock=False):
    r = random.Random(seed); v = Vox(seed); v.r = r
    L = L or r.choice([13, 15, 17, 19]); B = B or r.choice([7, 8, 9])
    h = r.choice([4, 4, 5])
    art = dach_art or r.choice(['schindel_dunkel', 'schindel_fichte', 'reet', 'schindel_dunkel', 'birke', 'soden'])
    mats = r.choice(WAND)
    x0, y0, x1, y1 = 0, 0, L - 1, B - 1
    v.fill(x0, y0, -1, x1, y1, -1, r.choice(['spruce_planks', 'dark_oak_planks', 'spruce_planks']))
    for x in range(x0, x1 + 1):                       # Bodenmuster
        if x % 3 == 0: v.fill(x, y0 + 1, -1, x, y1 - 1, -1, 'stripped_spruce_log[axis=z]')
    fachwerk(v, x0, y0, x1, y1, h, mats, abstand=r.choice([3, 4]))
    sockel(v, x0, y0, x1, y1)
    v.fill(x0 + 1, y0 + 1, 0, x1 - 1, y1 - 1, h - 1, 'air')
    # Fenster in den Gefachen
    for x in range(x0 + 2, x1 - 1, 3 if L < 16 else 4):
        for z in (2,):
            if x % 3 and False: continue
            if abs(x - (L // 2)) <= 1: continue
            fenster(v, x, y0, z, 'n'); fenster(v, x, y1, z, 's')
    for y in range(y0 + 2, y1 - 1, 3):
        fenster(v, x0, y, 2, 'w')
        if r.random() < .6: fenster(v, x1, y, 2, 'o')
    tx = L // 2
    # Tuer: zwei Tuerfluegel, Sturz
    v.fill(tx, y1, 0, tx, y1, 1, 'air')
    v.tuer(tx, y1, 0, 'south', r.choice(['spruce', 'dark_oak', 'oak']))
    v.set(tx, y1, 2, 'stripped_dark_oak_log[axis=x]')
    tuer_vorbau(v, tx, y1, h, art)
    # Dach: Fichtenschindeln, Bambus-Reet oder Rasensoden
    top = dach(v, x0, y0, x1, y1, h, art, ov=1, gov=1, first='x')
    giebel_wand(v, x0, y0, x1, y1, h, r.choice(['spruce_planks', 'oak_planks']), 1)
    # Giebelzier: Pferdekopf-Balken (gekreuzt) und Fenster
    pass  # Giebel-Y nur am Haupthaus (Wunsch des Nutzers 15.12.2026)
    for xe in (x0, x1):
        v.set(xe, (y0 + y1) // 2, h + 1, 'glass_pane')
    # Schornstein an der Westwand
    kx = x0 - 1; ky = (y0 + y1) // 2
    schornstein(v, kx, ky, 0, top + 1)
    moebel(v, x0 + 1, y0 + 1, x1 - 1, y1 - 1, r)
    # Holzstapel an der Nordwand, Fass
    for k in range(0, 4):
        for z in range(0, 2):
            v.set(x0 + 3 + k, y0 - 1, z, 'stripped_spruce_log[axis=z]' if r.random() < .8 else 'spruce_log[axis=z]')
    v.set(x1 - 1, y0 - 1, 0, 'barrel[facing=up]')
    # Zaeunchen an den Seiten, Blumen und Struch
    for k in range(r.randint(2, 4)):
        px = r.randint(x0 - 2, x1 + 2); py = r.choice([y0 - 2, y1 + 4])
        v.put(px, py, 0, r.choice(BLUMEN + ['short_grass', 'fern']))
    v.verbinde()
    return v


# ---------------------------------------------------------------- Kleinhaus
def kate(seed):
    r = random.Random(seed); v = Vox(seed); v.r = r
    L, B, h = r.choice([8, 9, 10]), r.choice([6, 7]), 4
    x0, y0, x1, y1 = 0, 0, L - 1, B - 1
    mats = r.choice(WAND)
    art = r.choice(['soden', 'schindel_fichte', 'reet', 'birke'])
    v.fill(x0, y0, -1, x1, y1, -1, 'spruce_planks')
    fachwerk(v, x0, y0, x1, y1, h, mats, abstand=3)
    sockel(v, x0, y0, x1, y1)
    v.fill(x0 + 1, y0 + 1, 0, x1 - 1, y1 - 1, h - 1, 'air')
    tx = L // 2
    for x in range(x0 + 2, x1 - 1, 3):
        if abs(x - tx) <= 1: continue
        fenster(v, x, y0, 2, 'n'); fenster(v, x, y1, 2, 's')
    v.tuer(tx, y1, 0, 'south', 'spruce')
    v.set(tx, y1, 2, 'stripped_dark_oak_log[axis=x]')
    for dx in (-1, 1): v.set(tx + dx, y1 + 1, -1, 'cobblestone')
    v.set(tx, y1 + 1, -1, 'stone_bricks'); v.set(tx, y1 + 2, -1, 'cobblestone')
    v.set(tx - 2, y1 + 1, 0, 'barrel[facing=up]'); v.set(tx + 2, y1 + 1, 0, 'lantern[hanging=false]') if False else None
    top = dach(v, x0, y0, x1, y1, h, art, ov=1, gov=1, first='x')
    giebel_wand(v, x0, y0, x1, y1, h, 'spruce_planks', 1)
    schornstein(v, x0 - 1, (y0 + y1) // 2, 0, top + 1)
    moebel(v, x0 + 1, y0 + 1, x1 - 1, y1 - 1, r)
    for k in range(2): v.put(r.randint(x0 - 1, x1 + 1), y1 + 3, 0, r.choice(BLUMEN))
    v.verbinde()
    return v


# ---------------------------------------------------------------- Stall
def stall(seed, boxen=5):
    r = random.Random(seed); v = Vox(seed); v.r = r
    L = boxen * 4 + 1; B = 13; h = 5
    x0, y0, x1, y1 = 0, 0, L - 1, B - 1
    mats = ['spruce_planks', 'dark_oak_planks', 'spruce_planks', 'oak_planks']
    v.fill(x0, y0, -1, x1, y1, -1, 'coarse_dirt')
    for x in range(x0 + 1, x1):
        v.fill(x, y0 + 4, -1, x, y1 - 4, -1, r.choice(['gravel', 'cobblestone', 'dirt_path', 'gravel']))
    fachwerk(v, x0, y0, x1, y1, h, mats, abstand=4)
    sockel(v, x0, y0, x1, y1)
    v.fill(x0 + 1, y0 + 1, 0, x1 - 1, y1 - 1, h - 1, 'air')
    # Toeffnungen an beiden Giebelenden (grosse Tore) und Mitteltor an der Suedseite
    for y in range(y0 + 5, y1 - 4):
        for z in range(0, 4):
            for x in (x0, x1): v.set(x, y, z, 'air')
    for x in (x0, x1):
        for y in range(y0 + 4, y1 - 3):
            v.set(x, y, 4, 'dark_oak_planks') if x else v.set(x, y, 4, 'dark_oak_planks')
    # Boxen: Trennwaende aus Zaun, Tuer als Zauntor, Heu und Trog
    for side in (0, 1):
        ys = y0 + 1 if side == 0 else y1 - 1
        yb = y0 + 4 if side == 0 else y1 - 4
        yl = y0 + 1 if side == 0 else y1 - 4
        for k in range(boxen):
            bx0 = x0 + 1 + k * 4; bx1 = bx0 + 3
            for x in range(bx0, bx1 + 1):
                if x == bx0 + 1 or x == bx0 + 2: v.set(x, yb, 0, 'spruce_fence_gate[facing=south,open=false]' if side == 0 else 'spruce_fence_gate[facing=north,open=false]')
                else: v.set(x, yb, 0, 'spruce_fence'); v.set(x, yb, 1, 'spruce_fence')
            for y in (range(y0 + 1, y0 + 4) if side == 0 else range(y1 - 3, y1)):
                v.set(bx0, y, 0, 'spruce_fence'); v.set(bx0, y, 1, 'spruce_fence')
            # Heu im Trog an der Aussenwand, Stroh am Boden
            fy = y0 + 1 if side == 0 else y1 - 1
            v.set(bx0 + 1, fy, 0, 'hay_block'); v.set(bx0 + 2, fy, 0, 'hay_block') if r.random() < .5 else v.set(bx0 + 2, fy, 0, 'cauldron')
            for x in range(bx0 + 1, bx0 + 4):
                for y in (range(y0 + 2, y0 + 4) if side == 0 else range(y1 - 3, y1 - 1)):
                    if r.random() < .5: v.set(x, y, -1, 'hay_block' if False else 'coarse_dirt')
    v.set(x1, y0 + 4, 0, 'spruce_fence')
    # Futterkammer-Regale und Sattelstaender
    for x in range(x0 + 2, x1 - 1, 8):
        v.set(x, y0 + 6, 0, 'spruce_fence'); v.set(x, y0 + 6, 1, 'spruce_fence'); v.set(x, y0 + 6, 2, 'spruce_trapdoor[facing=south,open=false,half=bottom]') if False else None
        v.set(x + 1, y0 + 6, 0, 'barrel[facing=up]')
    # Laternen im Mittelgang
    for x in range(x0 + 3, x1 - 1, 5):
        for yy in range(y0 + 1, y1): v.set(x, yy, h - 1, 'dark_oak_log[axis=z]')      # Querbalken, an dem die Kette haengt
        v.set(x, (y0 + y1) // 2, h - 2, 'chain[axis=y]'); v.set(x, (y0 + y1) // 2, h - 3, 'lantern[hanging=true]')
    # Fenster
    for x in range(x0 + 2, x1 - 1, 4):
        fenster(v, x, y0, 3, 'n') if False else v.set(x, y0, 3, 'glass_pane'); v.set(x, y1, 3, 'glass_pane')
    # Dach, Heuboden-Luke im Giebel
    art = r.choice(['schindel_dunkel', 'schindel_fichte'])
    top = dach(v, x0, y0, x1, y1, h, art, ov=2, gov=1, first='x')
    giebel_wand(v, x0, y0, x1, y1, h, 'spruce_planks', 2)
    for xe in (x0, x1):
        for z in (h + 1, h + 2): v.set(xe, (y0 + y1) // 2, z, 'air')
        v.set(xe, (y0 + y1) // 2, h + 3, 'dark_oak_planks')
    for xe in (x0 - 1, x1 + 1):
        pass  # Giebel-Y nur am Haupthaus
    # Trog vor dem Stall und Anbindepfosten
    tx = (x0 + x1) // 2
    v.set(tx - 2, y1 + 2, 0, 'spruce_slab[type=bottom]'); v.set(tx - 1, y1 + 2, 0, 'spruce_slab[type=bottom]'); v.set(tx, y1 + 2, 0, 'spruce_slab[type=bottom]')
    for dx in (-3, 1):
        v.set(tx + dx, y1 + 2, 0, 'spruce_fence'); v.set(tx + dx, y1 + 2, 1, 'spruce_fence')
    v.verbinde()
    return v


# ---------------------------------------------------------------- Speicher auf Staenderfuessen
def speicher(seed):
    r = random.Random(seed); v = Vox(seed); v.r = r
    L, B, h = 7, 6, 3
    for (x, y) in ((1, 1), (L - 2, 1), (1, B - 2), (L - 2, B - 2), (L // 2, 1), (L // 2, B - 2)):
        v.set(x, y, -1, 'stone_bricks'); v.set(x, y, 0, 'stone_brick_slab[type=top]') if False else v.set(x, y, 0, 'andesite')
    v.fill(0, 0, 1, L - 1, B - 1, 1, 'spruce_planks')
    for z in range(2, 2 + h): v.waende(0, 0, z, L - 1, B - 1, z, r.choice(['oak_planks', 'spruce_planks']))
    v.fill(1, 1, 2, L - 2, B - 2, 1 + h, 'air')
    for (x, y) in ((0, 0), (L - 1, 0), (0, B - 1), (L - 1, B - 1)):
        for z in range(2, 2 + h): v.set(x, y, z, 'dark_oak_log[axis=y]')
    v.tuer(L // 2, B - 1, 2, 'south', 'spruce')
    for k in range(0, 3): v.set(L // 2, B + k, k - 1 + 0, stairs('spruce', 'south')) if False else None
    for k, yy in enumerate((B, B + 1)): v.set(L // 2, yy, 0 - k, stairs('cobblestone', 'south'))
    v.set(L // 2, B, 0, stairs('spruce', 'south')); v.set(L // 2, B + 1, -1, 'cobblestone')
    top = dach(v, 0, 0, L - 1, B - 1, 2 + h, r.choice(['schindel_fichte', 'reet', 'schindel_dunkel']), ov=1, gov=1, first='x')
    giebel_wand(v, 0, 0, L - 1, B - 1, 2 + h, 'spruce_planks', 1)
    v.set(1, B - 2, 2, 'barrel[facing=up]'); v.set(L - 2, 1, 2, 'chest[facing=south]')
    v.set(2, 2, 2, 'barrel[facing=up]')
    for x in range(1, L - 1):
        v.set(x, 2, 2 + h - 2, 'dark_oak_planks') if False else None
    v.verbinde()
    return v


# ---------------------------------------------------------------- Schmiede
def schmiede(seed):
    r = random.Random(seed); v = Vox(seed); v.r = r
    L, B, h = 11, 8, 4
    x0, y0, x1, y1 = 0, 0, L - 1, B - 1
    v.fill(x0, y0, -1, x1, y1, -1, 'stone_bricks')
    fachwerk(v, x0, y0, x1, y1, h, ['dark_oak_planks', 'spruce_planks', 'cobblestone'], abstand=3)
    sockel(v, x0, y0, x1, y1)
    v.fill(x0 + 1, y0 + 1, 0, x1 - 1, y1 - 1, h - 1, 'air')
    # offene Suedseite: Esse und Werkstatt
    for x in range(x0 + 2, x1 - 1):
        for z in range(0, h - 1): v.set(x, y1, z, 'air')
    for x in (x0 + 2, x1 - 2):
        for z in range(0, h): v.set(x, y1, z, 'dark_oak_log[axis=y]')
    # Esse
    v.fill(x0 + 1, y0 + 1, -1, x0 + 3, y0 + 3, -1, 'bricks')
    v.fill(x0 + 1, y0 + 1, 0, x0 + 3, y0 + 3, 0, 'bricks'); v.set(x0 + 2, y0 + 2, 0, 'campfire[lit=true,signal_fire=false]')
    v.fill(x0 + 1, y0 + 1, 1, x0 + 3, y0 + 3, 3, 'bricks'); v.set(x0 + 2, y0 + 2, 1, 'air'); v.set(x0 + 2, y0 + 2, 2, 'air')
    v.set(x0 + 2, y0 + 3, 1, 'iron_bars'); v.set(x0 + 2, y0 + 3, 2, 'iron_bars')
    v.set(x0 + 2, y0 + 2, 3, 'air')
    v.set(x0 + 2, y0 + 2, 4, 'air')
    v.set(x0 + 6, y0 + 2, 0, 'anvil[facing=east]'); v.set(x0 + 6, y0 + 2, -1, 'stone_bricks')
    v.set(x0 + 8, y0 + 2, 0, 'cauldron'); v.set(x0 + 8, y0 + 4, 0, 'grindstone[face=floor,facing=north]')
    v.set(x1 - 1, y0 + 1, 0, 'barrel[facing=up]'); v.set(x1 - 1, y0 + 2, 0, 'chest[facing=west]')
    for x in range(x0 + 4, x1 - 2): v.set(x, y0, 2, 'iron_bars') if x % 2 else None
    top = dach(v, x0, y0, x1, y1, h, 'schindel_dunkel', ov=1, gov=1, first='x')
    giebel_wand(v, x0, y0, x1, y1, h, 'dark_oak_planks', 1)
    # Schornstein ueber der Esse: 3x3-Schacht, in der Mitte ein freier Zug, den der Rauch des Herdfeuers nimmt
    for z in range(4, top + 2):
        for dx in (1, 2, 3):
            for dy in (1, 2, 3):
                if (dx, dy) == (2, 2): v.set(x0 + 2, y0 + 2, z, 'air'); continue
                v.set(x0 + dx, y0 + dy, z, r.choice(SCHORN))
    for dx in (1, 2, 3):
        for dy in (1, 2, 3):
            if (dx, dy) != (2, 2):
                v.set(x0 + dx, y0 + dy, top + 2, 'stone_bricks'); v.set(x0 + dx, y0 + dy, top + 3, 'stone_brick_slab[type=bottom]')
    v.set(x0 + 2, y0 + 2, top + 2, 'air'); v.set(x0 + 2, y0 + 2, top + 3, 'air')
    for k in range(3): v.set(x1 - 2 + 0, y1 + 1 + k, 0, 'iron_bars') if False else None
    v.set(x1 + 1, y1 - 2, 0, 'barrel[facing=up]'); v.set(x1 + 1, y1 - 3, 0, 'stone_brick_wall')
    v.verbinde()
    return v


# ---------------------------------------------------------------- Brunnen
def brunnen(seed):
    r = random.Random(seed); v = Vox(seed); v.r = r
    for x in range(-4, 5):
        for y in range(-4, 5):
            d = math.hypot(x, y)
            if d <= 3.6: v.set(x, y, -1, r.choice(['stone_bricks', 'cobblestone', 'mossy_cobblestone', 'andesite']))
            if 2.0 < d <= 3.0:
                v.set(x, y, 0, r.choice(['stone_bricks', 'mossy_stone_bricks', 'cobblestone']))
            if 2.6 < d <= 3.0 and r.random() < .5: v.set(x, y, 0, 'stone_brick_slab[type=bottom]') if False else None
            if d <= 2.0:
                v.set(x, y, -1, 'water'); v.set(x, y, -2, 'water'); v.set(x, y, -3, 'stone_bricks')
    for x in range(-4, 5):
        for y in range(-4, 5):
            d = math.hypot(x, y)
            if 3.0 < d <= 3.6: v.set(x, y, -1, 'cobblestone')
    # Rand: Platten und Mauerkrone
    for x in range(-4, 5):
        for y in range(-4, 5):
            d = math.hypot(x, y)
            if 2.0 < d <= 3.0: v.set(x, y, 1, 'stone_brick_slab[type=bottom]') if (x + y) % 2 == 0 else None
    for (x, y) in ((-3, 0), (3, 0), (0, -3), (0, 3)):
        v.set(x, y, 0, 'stone_bricks')
    # Pfosten und Dach
    for (x, y) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        for z in range(1, 5): v.set(x, y, z, 'stripped_dark_oak_log[axis=y]')
        v.set(x, y, 0, 'cobblestone_wall')
    top = dach(v, -2, -2, 2, 2, 5, 'schindel_dunkel', ov=1, gov=1, first='x')
    giebel_wand(v, -2, -2, 2, 2, 5, 'spruce_planks', 1)
    v.set(0, 0, top - 1, 'dark_oak_planks') if False else None
    # Welle, Kette, Eimer
    v.set(-2, 0, 4, 'stripped_spruce_log[axis=z]') if False else None
    for y in range(-2, 3): v.set(0, y, 4, 'stripped_spruce_log[axis=z]')
    v.set(0, 0, 3, 'chain[axis=y]'); v.set(0, 0, 2, 'chain[axis=y]'); v.set(0, 0, 1, 'cauldron') if False else None
    v.set(0, 0, 1, 'lantern[hanging=true]') if False else None
    # Weg zum Brunnen: Pflaster
    for k in range(4, 8): v.set(0, k, -1, r.choice(['stone_bricks', 'cobblestone', 'gravel']))
    for dx in (-1, 1):
        for k in range(4, 7): v.set(dx, k, -1, r.choice(['cobblestone', 'gravel', 'coarse_dirt']))
    v.verbinde()
    return v


# ---------------------------------------------------------------- Koppel
def koppel(seed, R=7):
    r = random.Random(seed); v = Vox(seed); v.r = r
    pts = []
    for k in range(0, 160):
        a = k / 160 * 6.2832
        x = int(round((R + 1.5) * math.cos(a))); y = int(round(R * math.sin(a)))
        if (x, y) not in pts: pts.append((x, y))
    for (x, y) in pts:
        if y >= R - 1 and abs(x) <= 1: continue
        v.set(x, y, 0, 'spruce_fence'); v.set(x, y, 1, 'spruce_fence') if (x + y) % 3 else v.set(x, y, 1, 'spruce_fence')
        if (x * 3 + y) % 5 == 0:
            v.set(x, y, 0, 'stripped_spruce_log[axis=y]'); v.set(x, y, 1, 'stripped_spruce_log[axis=y]'); v.set(x, y, 2, 'spruce_fence')
    v.set(-1, R, 0, 'spruce_fence_gate[facing=south,open=false]'); v.set(0, R, 0, 'spruce_fence_gate[facing=south,open=false]')
    # Trog, Heuraufe, Anbindepfosten
    v.set(-3, -R + 2, 0, 'spruce_slab[type=bottom]'); v.set(-2, -R + 2, 0, 'spruce_slab[type=bottom]')
    v.set(3, -R + 2, 0, 'hay_block'); v.set(4, -R + 2, 0, 'hay_block'); v.set(3, -R + 3, 0, 'hay_block') if r.random() < .5 else None
    for x in (-5, 5): v.set(x, 0, 0, 'spruce_fence'); v.set(x, 0, 1, 'spruce_fence'); v.set(x, 0, 2, 'lantern[hanging=false]')
    for k in range(5): v.put(r.randint(-5, 5), r.randint(-4, 4), 0, 'short_grass')
    v.verbinde()
    return v


# ---------------------------------------------------------------- Strassenlaterne (direkt in den Weltspeicher)
def lampe_vox(arm='east', seed=0):
    """Strassenlaterne in zwei Varianten, beide aus festen, verbundenen Bloecken:
    A: Pfosten mit Arm aus Zaun, Laterne haengt am Arm. B: Steinpfeiler mit Laterne obenauf."""
    r = random.Random(seed)
    v = Vox()
    dx, dy = {'east': (1, 0), 'west': (-1, 0), 'north': (0, -1), 'south': (0, 1)}[arm]
    v.set(0, 0, -1, 'cobblestone')
    wall = r.choice(['cobblestone_wall', 'mossy_cobblestone_wall', 'stone_brick_wall'])
    if r.random() < 0.5:
        hoch = r.choice([4, 5])
        v.set(0, 0, 0, wall)
        for z in range(1, hoch): v.set(0, 0, z, r.choice(['stripped_spruce_log[axis=y]', 'stripped_spruce_log[axis=y]', 'spruce_log[axis=y]']))
        v.set(0, 0, hoch, 'spruce_log[axis=y]')
        v.set(dx, dy, hoch, 'spruce_fence'); v.set(dx, dy, hoch - 1, 'lantern[hanging=true]')
        v.set(0, 0, hoch + 1, 'spruce_slab[type=bottom]')
    else:
        hoch = r.choice([2, 3])
        for z in range(0, hoch): v.set(0, 0, z, wall if z else r.choice(['cobblestone', 'stone_bricks']))
        v.set(0, 0, hoch, 'lantern[hanging=false]')
    v.verbinde()
    return v


# ---------------------------------------------------------------- Tuerme (rund)
def rundturm(seed, R=3.6, h=11):
    r = random.Random(seed); v = Vox(seed); v.r = r
    for x in range(-6, 7):
        for y in range(-6, 7):
            d = math.hypot(x, y)
            if d <= R + 0.3: v.set(x, y, -1, 'cobblestone')
            if R - 0.9 < d <= R + 0.3:
                for z in range(0, h):
                    base = z < 3
                    v.set(x, y, z, r.choice(['cobblestone', 'mossy_cobblestone', 'stone_bricks', 'andesite']) if base else r.choice(['spruce_planks', 'dark_oak_planks', 'spruce_planks', 'oak_planks']))
            elif d <= R - 0.9:
                for z in range(0, h): v.set(x, y, z, 'air')
    for k in range(8):
        a = k * math.pi / 4 + .39
        x = int(round((R - .3) * math.cos(a))); y = int(round((R - .3) * math.sin(a)))
        for z in range(0, h): v.set(x, y, z, 'dark_oak_log[axis=y]')
    for z in (5, 8):
        for k in range(8):
            a = k * math.pi / 4
            x = int(round((R - .2) * math.cos(a))); y = int(round((R - .2) * math.sin(a)))
            v.set(x, y, z, 'air')
    for a in (math.pi / 8, 5 * math.pi / 8, 9 * math.pi / 8, 13 * math.pi / 8):
        x = int(round((R - .2) * math.cos(a))); y = int(round((R - .2) * math.sin(a)))
        v.set(x, y, 6, 'iron_bars')
    # Kegeldach aus Treppen
    zz = h
    rr = R + 1.4
    while rr > 0.5:
        for x in range(-6, 7):
            for y in range(-6, 7):
                d = math.hypot(x, y)
                if rr - 1.0 < d <= rr:
                    f = 'east' if abs(x) >= abs(y) and x < 0 else 'west' if abs(x) >= abs(y) else 'south' if y < 0 else 'north'
                    v.set(x, y, zz, stairs('dark_oak', f))
                elif d <= rr - 1.0:
                    v.set(x, y, zz, 'dark_oak_planks')
        rr -= 1.0; zz += 1
    v.set(0, 0, zz, 'spruce_fence'); v.set(0, 0, zz + 1, 'spruce_fence'); v.set(0, 0, zz + 2, 'lantern[hanging=false]')
    stair_formen(v)
    v.verbinde()
    return v


_CCW = {'north': 'west', 'west': 'south', 'south': 'east', 'east': 'north'}
_OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
_VEC = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
import re as _re
def _st(b):
    m = _re.match(r'^(\w+_stairs)\[facing=(\w+),half=(\w+),shape=(\w+)\]$', b or '')
    return m.groups() if m else None


def stair_formen(v):
    """Eck- und Innenecken-Formen der Treppen nach den Regeln des Spiels berechnen (sonst steht jede Treppe gerade)."""
    neu = {}
    for (x, y, z), b in v.b.items():
        t = _st(b)
        if not t: continue
        name, f, half, _ = t
        def nb(d):
            dx, dy = _VEC[d]
            return _st(v.b.get((x + dx, y + dy, z)))
        def kann(d):
            o = nb(d)
            return not (o and o[1] == f and o[2] == half)
        form = 'straight'
        o = nb(f)
        if o and o[2] == half and _VEC[o[1]] != _VEC[f] and o[1] not in (f, _OPP[f]) and kann(_OPP[o[1]]):
            form = 'outer_left' if o[1] == _CCW[f] else 'outer_right'
        else:
            o = nb(_OPP[f])
            if o and o[2] == half and o[1] not in (f, _OPP[f]) and kann(o[1]):
                form = 'inner_left' if o[1] == _CCW[f] else 'inner_right'
        if form != 'straight': neu[(x, y, z)] = '%s[facing=%s,half=%s,shape=%s]' % (name, f, half, form)
    v.b.update(neu)
