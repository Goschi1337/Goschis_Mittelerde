"""Elemente: Einzelbauten (Haeuser, Huetten, Tuerme, Muehlen, Hallen) in den Stilen Mittelerdes."""
import math

from katalog import elem, rnd, uni, wahl, gras_oben, rand_scheibe, baum_vox
from voxel import Vox, stairs, slab


BL = ['poppy', 'dandelion', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'red_tulip', 'allium']

# ---------------------------------------------------------------- Bausteine
def giebel(v, x0, y0, x1, y1, h, first, blk, ov=1):
    """Giebelwaende unter einem Satteldach schliessen."""
    if first == 'x':
        for k in range((y1 - y0 + 2 * ov) // 2 + 1):
            for y in range(y0 - ov + k + 1, y1 + ov - k):
                if y0 <= y <= y1:
                    for x in (x0, x1): v.set(x, y, h + k, blk)
    else:
        for k in range((x1 - x0 + 2 * ov) // 2 + 1):
            for x in range(x0 - ov + k + 1, x1 + ov - k):
                if x0 <= x <= x1:
                    for y in (y0, y1): v.set(x, y, h + k, blk)


def moebel(v, x0, y0, x1, y1, stil=0):
    """Einfache Einrichtung: Bett, Tisch, Regal, Truhe, Laterne."""
    w = x1 - x0 + 1; l = y1 - y0 + 1
    if w < 3 or l < 3: return
    v.set(x0 + 1, y0 + 1, 0, 'red_bed[facing=east,part=foot]'); v.set(x0 + 2, y0 + 1, 0, 'red_bed[facing=east,part=head]')
    v.set(x1 - 1, y0 + 1, 0, 'bookshelf'); v.set(x1 - 1, y0 + 1, 1, 'bookshelf') if w > 5 else None
    v.set(x1 - 1, y1 - 1, 0, 'chest[facing=west]')
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    v.set(cx, cy, 0, 'oak_fence'); v.set(cx, cy, 1, 'oak_pressure_plate'); v.set(cx, cy, 2, 'lantern[hanging=false]') if False else None
    v.set(cx - 1, cy, 0, stairs('oak', 'east')); v.set(cx + 1, cy, 0, stairs('oak', 'west'))
    v.set(cx, cy, 2, 'lantern[hanging=true]') if False else None


def kamin(v, x, y, zspitze, stein='stone_bricks'):
    for z in range(0, zspitze + 1): v.set(x, y, z, stein)
    v.set(x, y, zspitze + 1, 'campfire[lit=true,signal_fire=false]')


def haus(v, x0, y0, w, l, h, wand='oak_planks', ecke='oak_log[axis=y]', dach=('stairs', 'spruce'), boden='oak_planks', fenster='glass_pane',
         holz='oak', rahmen=None, sockel=None, schornstein=True, stock2=False, fenster_abstand=3, tuer_x=None, innen=True, ov=1):
    """Gebaeude auf dem Rechteck (x0, y0) mit Breite w (x) und Laenge l (y). Tuer zur Suedseite. Gibt die Dachspitze zurueck."""
    x1 = x0 + w - 1; y1 = y0 + l - 1
    v.fill(x0, y0, -1, x1, y1, -1, boden)
    for z in range(0, h): v.waende(x0, y0, z, x1, y1, z, wand)
    v.fill(x0 + 1, y0 + 1, 0, x1 - 1, y1 - 1, h - 1, 'air')
    for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        for z in range(0, h): v.set(x, y, z, ecke)
    if rahmen:
        for x in range(x0, x1 + 1):
            for y in (y0, y1): v.set(x, y, h - 1, rahmen.replace('axis=y', 'axis=x'))
        for y in range(y0, y1 + 1):
            for x in (x0, x1): v.set(x, y, h - 1, rahmen.replace('axis=y', 'axis=z'))
        for x in range(x0 + 4, x1, 4):
            for y in (y0, y1):
                for z in range(0, h - 1): v.set(x, y, z, ecke)
    if sockel:
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                if x in (x0, x1) or y in (y0, y1): v.set(x, y, 0, sockel)
    tx = (x0 + x1) // 2 if tuer_x is None else tuer_x
    stockz = 4 if stock2 else None
    if stock2:
        v.fill(x0 + 1, y0 + 1, stockz - 1 + 0, x1 - 1, y1 - 1, stockz - 1 + 0, boden)
    zf = [1] + ([stockz + 1] if stock2 else [])
    for z in zf:
        for x in range(x0 + 2, x1 - 1, fenster_abstand):
            if x != tx and abs(x - tx) > 1:
                v.set(x, y1, z, fenster); v.set(x, y0, z, fenster)
        for y in range(y0 + 2, y1 - 1, fenster_abstand):
            v.set(x0, y, z, fenster); v.set(x1, y, z, fenster)
    v.tuer(tx, y1, 0, 'south', holz)
    v.set(tx, y1 + 1, -1, 'cobblestone'); v.set(tx, y1 + 2, -1, 'dirt_path')
    v.set(tx - 1, y1 + 1, 0, 'lantern[hanging=false]') if False else None
    # Dach
    first = 'x' if w >= l else 'z'
    if dach[0] == 'stairs':
        mat = dach[1]
        for x in range(x0 - ov, x1 + ov + 1):
            for y in range(y0 - ov, y1 + ov + 1):
                if x in (x0, x1) or y in (y0, y1): v.set(x, y, h, rahmen.replace('[axis=y]', '') if rahmen else wand) if False else v.set(x, y, h, wand)
        top = v.satteldach(x0, y0, x1, y1, h, mat, first='x' if first == 'x' else 'z', ueberstand=ov, giebel=None)
        giebel(v, x0, y0, x1, y1, h, first, wand, ov)
    elif dach[0] == 'stroh':
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                if x in (x0, x1) or y in (y0, y1): v.set(x, y, h, wand)
        top = v.strohdach(x0, y0, x1, y1, h, first='x' if first == 'x' else 'z', ueberstand=ov, block=dach[1] if len(dach) > 1 else 'hay_block')
        giebel(v, x0, y0, x1, y1, h, first, wand, ov)
    else:
        top = v.pyramide(x0, y0, x1, y1, h, dach[1], ueberstand=ov)
    if schornstein and dach[0] != 'pyramide':
        kamin(v, x1 + 1, (y0 + y1) // 2, top, 'stone_bricks' if dach[0] == 'stairs' else 'cobblestone')
        v.set(x1, (y0 + y1) // 2, 0, 'cobblestone'); v.set(x1 - 1, (y0 + y1) // 2, 0, 'campfire[lit=true,signal_fire=false]') if False else None
    if innen: moebel(v, x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    return top


from bauteile import haus, giebel, vordach, ranken   # noqa: neue, detaillierte Fassung ueberschreibt die alte


def garten_zaun(v, x0, y0, x1, y1, tor_x, zaun='oak_fence'):
    for x in range(x0, x1 + 1):
        v.set(x, y0, 0, zaun); v.set(x, y1, 0, zaun)
    for y in range(y0, y1 + 1):
        v.set(x0, y, 0, zaun); v.set(x1, y, 0, zaun)
    v.set(tor_x, y1, 0, '%s_gate[facing=south,open=false]' % zaun)


def blumen(v, x0, y0, x1, y1, n=12, liste=None):
    for _ in range(n):
        v.put(rnd(v, x0, x1), rnd(v, y0, y1), 0, wahl(v, liste or ['poppy', 'dandelion', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'short_grass']))


# ---------------------------------------------------------------- Auenland und Hobbits
@elem('Einzelbauten', 'Hobbitbau (Smial)', 6)
def hobbitbau(v, i):
    """Hobbitbau: Erdhuegel mit senkrechter Fassade im Sueden (Ebene y = FY). Rundtuer mittig, zwei Rundfenster, begehbare Halle,
    Schlafkammer, Vorratsnische, Kamin durch den Huegel, Garten mit Zaun, Beeten und Weg."""
    FY = 7
    farbe = ['green', 'red', 'blue', 'yellow', 'lime', 'orange'][i % 6]
    # --- Huegel und Fassade
    v.ellipsoid(0, 0, 0, 14, 11, 9, 'dirt', ero=.05, nur_oben=True)
    for (x, y, z) in list(v.b):
        if y > FY: del v.b[(x, y, z)]
    gras_oben(v)
    # leichte Abwechslung der Fassade (grobe Erde, Wurzelwerk)
    for (x, y, z), b in list(v.b.items()):
        if y == FY and b == 'dirt' and v.r.random() < .14: v.b[(x, y, z)] = 'coarse_dirt'
    # --- Halle: Kasten, Decke mit Balken, Boden aus Planken
    for x in range(-6, 7):
        for y in range(FY - 7, FY):
            v.set(x, y, -1, 'oak_planks' if (x + y) % 3 else 'spruce_planks')
            for z in range(0, 4): v.set(x, y, z, 'air')
    # Schlafkammer hinter der Halle, Durchgang drei breit
    for x in range(-4, 5):
        for y in range(FY - 14, FY - 7):
            v.set(x, y, -1, 'spruce_planks')
            for z in range(0, 4): v.set(x, y, z, 'air')
    for x in (-1, 0, 1):
        for z in range(0, 3): v.set(x, FY - 8, z, 'air')
    for x in (-2, 2):
        for z in range(0, 3): v.set(x, FY - 8, z, 'dark_oak_log[axis=y]')
    for x in (-1, 0, 1): v.set(x, FY - 8, 3, 'dark_oak_log[axis=x]')
    # Vorratsnische seitlich der Halle (Ost)
    for x in range(7, 10):
        for y in range(FY - 6, FY - 2):
            v.set(x, y, -1, 'spruce_planks')
            for z in range(0, 3): v.set(x, y, z, 'air')
    for y in (FY - 4, FY - 5): v.set(6, y, 0, 'air'); v.set(6, y, 1, 'air')
    # Deckenbalken in der Halle
    for y in range(FY - 6, FY, 2):
        for x in range(-6, 7): v.set(x, y, 3, 'dark_oak_log[axis=x]')
    # Stuetzpfosten mit Eichenbalken, Wandfuss aus Brettern
    for y in (FY - 7, FY - 3):
        for x in (-6, 6):
            for z in range(0, 4): v.set(x, y, z, 'stripped_oak_log[axis=y]')
    # --- Fassade: Rundtuer (Mitte) in Ebene y = FY
    cx0, cz0 = 0, 1
    for x in range(-4, 5):
        for z in range(0, 6):
            d2 = x * x + (z - cz0) ** 2
            if d2 <= 4.5: v.set(x, FY, z, '%s_terracotta' % farbe)
            elif d2 <= 9.5: v.set(x, FY, z, 'oak_planks' if (x + z) % 2 else 'stripped_oak_log[axis=y]')
    for z in (0, 1): v.set(0, FY, z, 'air')
    v.tuer(0, FY, 0, 'south', 'spruce', 'left')
    v.set(1, FY, 1, 'gold_block')            # Tuerknauf
    # --- zwei Rundfenster, dahinter ist Halle
    for xc in (-5, 5):
        for x in range(xc - 3, xc + 4):
            for z in range(-1, 6):
                d2 = (x - xc) ** 2 + (z - 2) ** 2
                if d2 > 5.5 or z < 0: continue
                if d2 <= 1.5: v.set(x, FY, z, 'glass_pane')
                else: v.set(x, FY, z, 'oak_planks' if (x + z) % 2 else 'spruce_planks')
        v.set(xc, FY, -1, 'oak_planks') if False else None
    # --- Kamin: Steinsaeule im Huegel, Feuerstelle vor der Westwand der Halle
    kx, ky = -6, FY - 5
    top = max(z for z in range(0, 20) if v.get(kx, ky, z) not in (None, 'air') or z < 4)
    for z in range(0, 40):
        if v.get(kx, ky, z) in (None, 'air') and z > 4 and z > top: break
        v.set(kx, ky, z, 'stone_bricks')
    zt = max(z for z in range(0, 40) if v.get(kx, ky, z) == 'stone_bricks')
    v.set(kx, ky, zt + 1, 'campfire[lit=true,signal_fire=false]')
    v.set(kx + 1, ky, 0, 'campfire[lit=true,signal_fire=false]'); v.set(kx + 1, ky - 1, 0, 'stone_bricks'); v.set(kx + 1, ky + 1, 0, 'stone_bricks')
    v.set(kx + 1, ky, -1, 'stone_bricks')
    # --- Einrichtung Halle
    v.set(0, FY - 4, 0, 'spruce_fence'); v.set(0, FY - 4, 1, 'spruce_pressure_plate')
    v.set(-1, FY - 4, 0, 'oak_stairs[facing=east,half=bottom,shape=straight]'); v.set(1, FY - 4, 0, 'oak_stairs[facing=west,half=bottom,shape=straight]')
    v.set(0, FY - 2, 0, 'oak_stairs[facing=north,half=bottom,shape=straight]') if False else None
    for y in (FY - 6, FY - 5, FY - 2, FY - 1):
        v.set(6, y, 0, 'bookshelf'); v.set(6, y, 1, 'bookshelf') if y in (FY - 6, FY - 1) else None
    v.set(5, FY - 1, 0, 'barrel[facing=up]'); v.set(5, FY - 6, 0, 'chest[facing=west]')
    v.set(-3, FY - 1, 0, 'red_carpet'); v.set(-2, FY - 1, 0, 'red_carpet'); v.set(3, FY - 3, 0, 'red_carpet'); v.set(2, FY - 3, 0, 'red_carpet')
    v.set(-3, FY - 6, 0, 'crafting_table'); v.set(-3, FY - 3, 0, 'barrel[facing=up]') if False else None
    for y in (FY - 6, FY - 2): v.set(-2 if False else 0, y, 2, 'chain[axis=y]'); v.set(0, y, 1, 'lantern[hanging=true]')
    v.set(3, FY - 6, 0, 'flower_pot') if False else None
    # Nische: Fass, Saecke, Regale
    for (x, y) in ((8, FY - 5), (9, FY - 5), (9, FY - 4), (8, FY - 3)): v.set(x, y, 0, 'barrel[facing=up]')
    v.set(7, FY - 3, 0, 'hay_block[axis=y]'); v.set(9, FY - 3, 0, 'composter[level=3]'); v.set(9, FY - 6, 0, 'chest[facing=south]')
    v.set(8, FY - 6, 0, 'hay_block[axis=y]')
    # Schlafkammer
    v.set(-3, FY - 13, 0, 'red_bed[facing=south,part=foot]'.replace('foot', 'head')); v.set(-3, FY - 12, 0, 'red_bed[facing=south,part=foot]')
    v.set(3, FY - 13, 0, 'blue_bed[facing=south,part=head]'); v.set(3, FY - 12, 0, 'blue_bed[facing=south,part=foot]')
    v.set(0, FY - 13, 0, 'bookshelf'); v.set(0, FY - 13, 1, 'bookshelf'); v.set(-1, FY - 13, 0, 'chest[facing=south]'); v.set(1, FY - 13, 0, 'barrel[facing=up]')
    v.set(0, FY - 10, 0, 'red_carpet'); v.set(0, FY - 11, 0, 'red_carpet'); v.set(0, FY - 12, 0, 'red_carpet')
    v.set(-4, FY - 10, 0, 'flower_pot') if False else None
    v.set(0, FY - 11, 3, 'chain[axis=y]'); v.set(0, FY - 11, 2, 'lantern[hanging=true]')
    # Luftschacht/Lichtloch in der Schlafkammer
    v.set(0, FY - 13, 3, 'air')
    # --- Aussen: Weg, Laternenpfosten, Zaun, Beete, Bank, Briefkasten
    for y in range(FY + 1, FY + 12):
        for x in (-1, 0, 1): v.set(x, y, -1, 'dirt_path' if (x + y) % 2 or x == 0 else 'gravel')
    for x in (-4, 4):
        v.set(x, FY + 1, 0, 'spruce_fence'); v.set(x, FY + 1, 1, 'lantern[hanging=false]')
    # Zaun um den Garten (Tor in der Mitte)
    Z0, Z1 = FY + 3, FY + 11
    for x in range(-9, 10):
        v.set(x, Z1, 0, 'oak_fence')
    for y in range(Z0, Z1 + 1):
        v.set(-9, y, 0, 'oak_fence'); v.set(9, y, 0, 'oak_fence')
    v.set(0, Z1, 0, 'oak_fence_gate[facing=south,open=false]'); v.set(0, Z1, -1, 'dirt_path')
    # Beete
    kul = [['wheat[age=7]', 'carrots[age=7]', 'potatoes[age=7]', 'beetroots[age=3]', 'wheat[age=7]', 'carrots[age=7]'][(i + k) % 6] for k in range(4)]
    for k, (x0, x1) in enumerate(((-8, -3), (3, 8))):
        for y in range(Z0 + 1, Z1 - 1, 2):
            for x in range(x0, x1 + 1):
                v.set(x, y, -1, 'farmland[moisture=7]'); v.set(x, y, 0, kul[(k * 2 + (y // 2)) % 4])
    for y in (Z0 + 2, Z0 + 4, Z0 + 6):
        pass
    # Wasserstelle: Bottich (Fass mit Wasser = Kessel)
    v.set(-2, Z0 + 1, 0, 'cauldron[level=3]')
    # Bank links der Tuer, Briefkasten, Bienenstock
    v.set(-3, FY + 1, 0, 'oak_stairs[facing=south,half=bottom,shape=straight]') if False else None
    v.set(2, FY + 5, 0, 'oak_fence'); v.set(2, FY + 5, 1, 'oak_trapdoor[facing=north,half=bottom,open=true]') if False else v.set(2, FY + 5, 1, 'oak_sign[rotation=8]') if False else None
    v.set(7, Z0 + 1, 0, 'bee_nest') if False else None
    v.set(-7, FY + 2, 0, 'beehive[facing=south,honey_level=2]') if False else None
    # Blumen vor der Fassade und Efeu
    for _ in range(18): v.put(rnd(v, -9, 9), rnd(v, FY + 1, FY + 2), 0, wahl(v, BL + ['short_grass', 'fern']))
    # Efeu an der Fassade (haengt an Erde)
    for _ in range(10):
        x = rnd(v, -9, 9)
        if v.get(x, FY, 3) not in (None, 'air') and v.get(x, FY + 1, 3) in (None, 'air'): v.set(x, FY + 1, 3, 'vine[north=true]')
    # Baum hinter dem Huegel (kleiner Eichenstamm auf dem Dach)
    if i % 2 == 0:
        zt2 = max(z for z in range(0, 20) if v.get(3, -2, z) not in (None, 'air'))
        for z in range(zt2 + 1, zt2 + 6): v.set(3, -2, z, 'oak_log[axis=y]')
        v.ellipsoid(3, -2, zt2 + 6, 3, 3, 2.5, 'oak_leaves[distance=1,persistent=true]', ero=.4)


@elem('Einzelbauten', 'Auenland-Haus (Ziegel und Reet)', 6)
def auenlandhaus(v, i):
    haus(v, 0, 0, 9, 6, 4, wand=['bricks', 'white_terracotta', 'bricks'][i % 3], ecke='stripped_oak_log[axis=y]', dach=('stroh', 'hay_block'), boden='spruce_planks',
         rahmen='oak_log[axis=y]' if i % 3 == 1 else None, sockel='cobblestone', ov=1)
    garten_zaun(v, -2, -2, 11, 10, 4, 'oak_fence')
    blumen(v, -1, 8, 10, 9, 14)
    for x in range(-1, 11):
        v.set(x, 9, -1, 'dirt_path') if x == 4 else None
    v.set(-1, 2, 0, 'sweet_berry_bush[age=3]'); v.set(10, 1, 0, 'oak_fence'); v.set(10, 1, 1, 'oak_fence'); v.set(10, 1, 2, 'lantern[hanging=false]')


@elem('Einzelbauten', 'Bree-Haus (Fachwerk)', 6)
def breehaus(v, i):
    haus(v, 0, 0, 8, 7, 7, wand=['white_terracotta', 'bricks', 'smooth_sandstone'][i % 3], ecke='dark_oak_log[axis=y]', dach=('stairs', 'dark_oak' if i % 2 else 'spruce'),
         boden='spruce_planks', rahmen='dark_oak_log[axis=y]', sockel='stone_bricks', stock2=True, holz='spruce')
    # Obergeschoss leicht vorkragend: Balkenkopf
    for x in range(0, 8): v.set(x, 8, 3, 'dark_oak_slab[type=top]')
    v.schild(3, 8, 2, ['Haus Nr.', str(rnd(v, 1, 99))], wand_facing='south') if False else v.schild(4, 8, 2, ['Haus Nr. %d' % rnd(v, 1, 99)], wand_facing='south')
    v.set(1, 9, 0, 'barrel[facing=up]'); v.set(6, 9, 0, 'oak_fence'); v.set(6, 9, 1, 'lantern[hanging=false]') if False else None


@elem('Einzelbauten', 'Wirtshaus (Gasthof)', 4)
def wirtshaus(v, i):
    haus(v, 0, 0, 14, 9, 7, wand='white_terracotta', ecke='dark_oak_log[axis=y]', dach=('stairs', 'dark_oak'), boden='spruce_planks', rahmen='dark_oak_log[axis=y]',
         sockel='stone_bricks', stock2=True, holz='spruce', fenster_abstand=3, tuer_x=6, innen=False)
    for x in range(1, 13, 3):
        v.set(x, 1, 0, 'barrel[facing=up]') if x != 7 else None
    for x in range(3, 12): v.set(x, 2, 0, 'oak_slab[type=bottom]') if x % 2 == 0 else v.set(x, 2, 0, 'oak_fence')
    v.set(10, 5, 0, 'chest[facing=west]'); v.set(10, 4, 0, 'barrel[facing=up]')
    for (x, y) in ((4, 5), (8, 5), (4, 7), (8, 7)):
        v.set(x, y, 0, 'oak_fence'); v.set(x, y, 1, 'oak_pressure_plate'); v.set(x - 1, y, 0, stairs('oak', 'east')); v.set(x + 1, y, 0, stairs('oak', 'west'))
    v.schild(6, 10, 3, ['Zum Tanzenden', 'Pony'], wand_facing='south')
    # Stall und Hof
    v.fill(15, 0, 0, 15, 8, 0, 'oak_fence'); v.fill(15, 8, 0, 20, 8, 0, 'oak_fence'); v.fill(20, 0, 0, 20, 8, 0, 'oak_fence')
    v.set(17, 3, 0, 'hay_block[axis=y]'); v.set(18, 3, 0, 'hay_block[axis=y]')


@elem('Einzelbauten', 'Rohirrim-Langhaus', 4)
def langhaus(v, i):
    haus(v, 0, 0, 17, 8, 4, wand='spruce_planks', ecke='stripped_spruce_log[axis=y]', dach=('stroh', 'hay_block'), boden='stripped_spruce_log[axis=x]' if False else 'spruce_planks',
         rahmen='stripped_spruce_log[axis=y]', sockel='cobblestone', ov=2, tuer_x=8, innen=False, holz='spruce', schornstein=False, fenster_abstand=4)
    # Halle: Mittelherd, Baenke, Raeucherloch
    for x in range(5, 12): v.set(x, 4, -1, 'cobblestone') if False else None
    v.fill(7, 3, -1, 9, 4, -1, 'cobblestone'); v.set(8, 3, 0, 'campfire[lit=true,signal_fire=false]'); v.set(8, 4, 0, 'campfire[lit=true,signal_fire=false]') if False else None
    for x in range(2, 15):
        v.set(x, 1, 0, stairs('spruce', 'south')); v.set(x, 6, 0, stairs('spruce', 'north'))
    for x in (3, 7, 11): v.set(x, 3, 1, 'spruce_fence') if False else None
    for x in range(3, 15, 3):
        for z in range(1, 3): v.set(x, 3, z, 'stripped_spruce_log[axis=y]') if False else None
    # Giebelzier: gekreuzte Balken
    for dx in (-3, 20):
        pass
    for sx in (-2, 18):
        v.set(sx + 1 if sx < 0 else sx - 1, 3, 7 if False else 6, 'spruce_fence') if False else None
    v.fill(-2, 4, 6, -2, 4, 7, 'spruce_log[axis=y]') if False else None
    v.set(8, 8, 1, 'oak_fence') if False else None
    for x in (3, 13): v.set(x, 9, 0, 'barrel[facing=up]')
    for y in range(9, 13): v.set(8, y, -1, 'dirt_path')


@elem('Einzelbauten', 'Gondor-Haus (Stein)', 4)
def gondorhaus(v, i):
    w = [9, 10, 11, 9][i % 4]; l = [8, 9, 8, 10][i % 4]
    haus(v, 0, 0, w, l, 7, wand=['calcite', 'stone_bricks', 'calcite', 'smooth_stone'][i % 4], ecke='polished_andesite', dach=('stairs', 'deepslate_tile' if i % 2 else 'stone_brick'),
         boden='smooth_stone', holz='birch', sockel='polished_andesite', stock2=True, fenster_abstand=2, rahmen=None, vordach_=False, stil='stein', kamin_mat='stone_bricks')
    # Saeulenvorhalle mit Treppe und Balkon ueber dem Eingang
    tx = w // 2; y1 = l - 1
    for sx in (-3, 3):
        for z in range(0, 5): v.set(tx + sx, y1 + 3, z, 'quartz_pillar[axis=y]')
        v.set(tx + sx, y1 + 3, -1, 'polished_andesite')
    for x in range(tx - 3, tx + 4):
        v.set(x, y1 + 3, 5, 'smooth_quartz_slab[type=bottom]')
        for y in (y1 + 1, y1 + 2): v.set(x, y, 5, 'smooth_quartz_slab[type=bottom]')
        v.set(x, y1 + 3, 6, 'iron_bars') if abs(x - tx) <= 3 and x % 1 == 0 else None
    for x in range(tx - 3, tx + 4):
        v.set(x, y1 + 1, -1, 'stone_bricks'); v.set(x, y1 + 2, -1, 'stone_bricks'); v.set(x, y1 + 3, -1, 'stone_bricks')
    for x in (tx - 3, tx + 3):
        v.set(x, y1 + 4, 0, 'stone_brick_stairs[facing=south,half=bottom,shape=straight]')
    v.set(tx, y1, 4, 'air'); v.set(tx, y1, 5, 'air'); v.set(tx, y1, 6, 'air')
    v.tuer(tx, y1, 4, 'south', 'birch') if False else None
    # Laterne und Zypresse
    for dx in (-5, w + 4):
        for z in range(0, 3): v.set(dx, y1 + 3, z, 'stone_brick_wall')
        v.set(dx, y1 + 3, 3, 'lantern[hanging=false]')
    v.einfuegen(baum_vox('cypress', i), -4, y1 + 2, 0)
    v.einfuegen(baum_vox('cypress', i + 5), w + 3, y1 + 6, 0)


@elem('Einzelbauten', 'Elbenpavillon', 4)
def elbenpavillon(v, i):
    N = 6 if i % 2 == 0 else 8; R = 5.2 if N == 6 else 6.0; PH = 6
    # Boden: Stufen auf drei Seiten, Mosaik aus Quarz, Birke und Moos
    for x in range(-9, 10):
        for y in range(-9, 10):
            d = math.hypot(x, y)
            if d <= R + 2.4: v.set(x, y, -1, 'smooth_quartz' if d > R + .5 else 'polished_diorite')
            if d <= R + 1.5 and d > R - .6: v.set(x, y, 0, 'quartz_slab[type=bottom]') if False else None
            if d <= R - 1: v.set(x, y, -1, ['polished_diorite', 'smooth_quartz', 'birch_planks', 'moss_block'][int(d) % 4 if d > 1 else 1])
    for a in range(0, 360, 5):
        x = round(math.cos(math.radians(a)) * (R + 1.6)); y = round(math.sin(math.radians(a)) * (R + 1.6))
        v.set(x, y, 0, stairs('quartz', 'south' if y < -2 else 'north' if y > 2 else 'east' if x < 0 else 'west', 'bottom')) if False else v.set(x, y, -1, 'quartz_bricks')
    for k in range(N):
        a = k * 6.2832 / N
        x, y = round(math.cos(a) * R), round(math.sin(a) * R)
        v.set(x, y, 0, 'smooth_quartz'); v.set(x, y, 1, 'quartz_stairs[facing=%s,half=bottom,shape=straight]' % 'south') if False else None
        for z in range(0, PH): v.set(x, y, z, 'quartz_pillar[axis=y]')
        v.set(x, y, 0, 'polished_diorite'); v.set(x, y, PH - 1, 'chiseled_quartz_block'); v.set(x, y, PH, 'smooth_quartz')
        for (dx, dy, fc) in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')):
            v.set(x + dx, y + dy, PH - 1, stairs('quartz', {'west': 'east', 'east': 'west', 'north': 'south', 'south': 'north'}[fc], 'top'))
            v.set(x + dx, y + dy, 0, 'azalea') if False else None
        # bluehende Ranke am Pfeiler
        for z in range(1, PH - 1):
            if v.r.random() < .5:
                for (dx, dy, fc) in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')): v.put(x + dx, y + dy, z, 'vine[%s=true]' % fc) if v.r.random() < .3 else None
        # Hochbeet an der Basis
        for (dx, dy) in ((1, 1), (-1, -1)): v.put(x + dx, y + dy, 0, 'azalea' if v.r.random() < .5 else 'flowering_azalea')
    # Architrav: Ring aus Quarzbalken
    for a in range(0, 360, 3):
        x = round(math.cos(math.radians(a)) * R); y = round(math.sin(math.radians(a)) * R)
        v.set(x, y, PH + 1, 'quartz_slab[type=bottom]') if False else v.set(x, y, PH + 1, 'smooth_quartz_slab[type=top]' if False else 'quartz_bricks')
    # Kuppel aus oxidiertem Kupfer, spitz zulaufend wie ein Blatt
    for k in range(0, 9):
        r = (R + 1.2) * (1 - (k / 9.0) ** (1.4 if i < 2 else 1.0))
        if r < 0: break
        for x in range(-9, 10):
            for y in range(-9, 10):
                d = math.hypot(x, y)
                if d <= r + .35 and (d >= r - 1.0 or k == 0): v.set(x, y, PH + 2 + k, 'waxed_oxidized_copper' if k % 2 == 0 else 'waxed_weathered_copper')
    v.set(0, 0, PH + 11, 'lightning_rod[facing=up]'); v.set(0, 0, PH + 10, 'end_rod[facing=up]') if False else None
    # Innen: Sockel mit Schale, Baenke zwischen den Pfeilern, Haengelaternen
    v.set(0, 0, 0, 'smooth_quartz'); v.set(0, 0, 1, 'smooth_quartz'); v.set(0, 0, 2, 'lantern[hanging=false]') if i % 2 else v.set(0, 0, 2, 'soul_lantern[hanging=false]')
    for k in range(N):
        a = (k + .5) * 6.2832 / N
        x, y = round(math.cos(a) * (R - 1.5)), round(math.sin(a) * (R - 1.5))
        v.set(x, y, 0, stairs('birch', 'south' if y < 0 else 'north', 'bottom')) if False else v.set(x, y, 0, 'quartz_stairs[facing=%s,half=bottom,shape=straight]' % ('south' if y < -1 else 'north' if y > 1 else 'east' if x < 0 else 'west'))
        x2, y2 = round(math.cos(a) * R), round(math.sin(a) * R)
        v.set(x2, y2, PH - 2, 'chain[axis=y]'); v.set(x2, y2, PH - 3, 'lantern[hanging=true]')
    # Zugangsstufen auf vier Seiten
    for (dx, dy, fc) in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')):
        for k in range(1, 4):
            v.set(dx * round(R + k), dy * round(R + k), -1 if k > 1 else 0 if False else -1, 'quartz_stairs[facing=%s,half=bottom,shape=straight]' % fc if k == 1 else 'smooth_quartz')
    # Umgebung: Beet-Ring und Birken
    for _ in range(30):
        a = v.r.random() * 6.283; d = R + 3.2 + v.r.random() * 2.5
        v.put(round(math.cos(a) * d), round(math.sin(a) * d), 0, wahl(v, ['lily_of_the_valley', 'azure_bluet', 'allium', 'oxeye_daisy', 'fern', 'short_grass']))
    v.einfuegen(baum_vox('birch', i * 3), 9, 5, 0); v.einfuegen(baum_vox('blossom', i), -10, -4, 0)


@elem('Einzelbauten', 'Zwergentor (Felsportal)', 3)
def zwergentor(v, i):
    W = 17; H = 19; D = 16
    DS = ['deepslate_bricks', 'deepslate_bricks', 'polished_deepslate', 'cracked_deepslate_bricks', 'deepslate_tiles']
    # Felsmassiv mit unregelmaessigem Gipfel und Grasdecke
    for x in range(-W - 4, W + 5):
        for y in range(0, D + 6):
            kante = max(abs(x) - W, 0)
            hoehe = H + 5 + int(3 * math.sin(x * .35 + i) + 2 * math.sin(y * .6)) - kante * 2 - (D - y) // 3 * 0
            for z in range(-2, max(hoehe, 0)):
                if y <= 2 and abs(x) <= W and z < H: b = wahl(v, DS)
                else: b = wahl(v, ['stone', 'stone', 'andesite', 'tuff', 'deepslate'])
                v.set(x, y, z, b)
            if hoehe > 0: v.set(x, y, hoehe, 'grass_block' if y > 3 else 'stone'); 
    # Pilaster-Gliederung der Fassade
    for px in (-14, -9, 9, 14):
        for z in range(0, H - 2):
            for dy in (-1, 0):
                v.set(px, dy, z, 'polished_deepslate' if z % 6 else 'chiseled_deepslate')
        v.set(px, -1, H - 2, stairs('polished_deepslate', 'north', 'top')) if False else None
        v.set(px, -1, H - 2, 'chiseled_deepslate')
    for x in range(-W, W + 1):
        v.set(x, -1, H - 1, 'polished_blackstone_bricks'); v.set(x, -1, H - 2, 'chiseled_deepslate' if x % 2 == 0 else 'deepslate_tiles')
        v.set(x, -2, H - 1, stairs('polished_blackstone_brick', 'south', 'top')) if False else None
    # Portal: 9 breit, 12 hoch, Tunnel mit Haupthalle
    for x in range(-4, 5):
        for z in range(0, 12):
            for y in range(-1, D + 1): v.set(x, y, z, 'air')
    for z in range(0, 12):
        for sx in (-5, 5):
            v.set(sx, -1, z, 'polished_blackstone_bricks' if z % 3 else 'chiseled_polished_blackstone')
    for x in range(-5, 6):
        v.set(x, -1, 12, 'polished_blackstone_bricks'); v.set(x, -2, 12, 'chiseled_polished_blackstone' if x % 2 == 0 else 'gilded_blackstone')
        v.set(x, -2, 13, 'polished_blackstone_brick_slab[type=bottom]') if False else None
    for x in (-4, -3, 3, 4):
        v.set(x, -1, 11, stairs('polished_blackstone_brick', 'east' if x < 0 else 'west', 'top'))
    v.set(0, -1, 13, 'gilded_blackstone'); v.set(0, -1, 14, 'chiseled_deepslate')
    # Fallgatter hochgezogen: Eisenstaebe unter dem Sturz
    for x in range(-4, 5):
        v.set(x, -1, 10, 'iron_bars')
    # Haupthalle: 13 breit, Saeulenreihen, Feuerschalen
    for x in range(-6, 7):
        for y in range(3, D):
            for z in range(0, 10): v.set(x, y, z, 'air')
            v.set(x, y, -1, 'polished_blackstone_bricks' if (x + y) % 2 else 'polished_deepslate')
            v.set(x, y, 10, 'deepslate_tiles')
    for x in range(-4, 5):
        for y in range(0, 3):
            v.set(x, y, -1, 'polished_blackstone_bricks' if (x + y) % 2 else 'polished_deepslate')
    for px in (-4, 4):
        for py in (5, 9, 13):
            for z in range(0, 10): v.set(px, py, z, 'polished_deepslate' if z % 4 else 'chiseled_deepslate')
            v.set(px, py, 10, 'chiseled_deepslate')
            v.set(px + (1 if px < 0 else -1), py, 3, 'soul_lantern[hanging=false]') if False else None
            v.set(px + (1 if px < 0 else -1), py, 2, 'lantern[hanging=false]') if False else None
    for y in (4, 8, 12):
        v.set(0, y, 0, 'campfire[lit=true,signal_fire=false]'); v.set(0, y, -1, 'polished_blackstone_bricks')
        for dx in (-1, 1): v.set(dx, y, 0, stairs('polished_blackstone_brick', 'west' if dx > 0 else 'east'))
    for y in range(3, D): v.set(0, y, 10, 'chain[axis=y]') if False else None
    # Rueckwand der Halle mit Schmiedeesse und Lavarinne
    for x in range(-6, 7):
        for z in range(0, 9): v.set(x, D, z, 'polished_deepslate' if (x + z) % 3 else 'deepslate_bricks')
    for x in range(-2, 3):
        for z in range(0, 4): v.set(x, D, z, 'air')
        v.set(x, D - 1, 0, 'lava') if abs(x) < 2 else None
        v.set(x, D - 1, -1, 'blackstone')
    v.set(-2, D - 1, 0, 'polished_blackstone_bricks'); v.set(2, D - 1, 0, 'polished_blackstone_bricks')
    for x in (-5, 5): v.set(x, D - 1, 0, 'anvil[facing=east]'); v.set(x, D - 2, 0, 'blast_furnace[facing=south,lit=true]')
    # Zwei sitzende Zwergenstatuen in den Nischen links und rechts, 9 Bloecke hoch
    for sx in (-1, 1):
        cx = sx * 11
        for z in range(0, 3): 
            for x in range(cx - 2, cx + 3): v.set(x, -1, z, 'polished_blackstone_bricks')
        for x in range(cx - 2, cx + 3):
            for y in (-2, -3): v.set(x, y, 0, 'polished_blackstone_bricks')
        for x in range(cx - 2, cx + 3):
            for z in range(0, 3): v.set(x, -2, z, 'stone_bricks' if False else 'polished_andesite')
        for z in range(3, 9):
            for x in range(cx - 1, cx + 2): v.set(x, -2, z, 'polished_andesite')
        for x in range(cx - 1, cx + 2): v.set(x, -2, 9, 'andesite'); v.set(x, -2, 10, 'andesite') if abs(x - cx) < 1 else None
        for x in range(cx - 1, cx + 2):
            for z in range(10, 13): v.set(x, -2, z, 'polished_andesite' if z < 12 else 'andesite')
        v.set(cx, -3, 11, 'chiseled_stone_bricks'); v.set(cx, -3, 10, 'andesite')          # Nase und Bart
        for z in range(6, 10): v.set(cx, -3, z, 'oak_planks' if False else 'brown_terracotta')
        v.set(cx - 1, -3, 12, 'iron_block'); v.set(cx + 1, -3, 12, 'iron_block')             # Helm
        v.set(cx, -2, 13, 'iron_block')
        for x in (cx - 2, cx + 2): 
            for z in range(4, 9): v.set(x, -2, z, 'polished_andesite')
        v.set(cx, -3, 5, 'iron_block') if False else None
        v.set(cx - 2 if sx < 0 else cx + 2, -3, 8, 'iron_block'); v.set(cx - 2 if sx < 0 else cx + 2, -3, 9, 'iron_block')   # Axt
        v.set(cx - 2 if sx < 0 else cx + 2, -3, 10, 'iron_block')
        v.set(cx - 2 if sx < 0 else cx + 2, -4, 10, 'iron_block') if False else None
    # Treppe und Vorplatz
    for k in range(6):
        for x in range(-7 - k, 8 + k):
            v.set(x, -3 - k, -1 + 0, 'polished_blackstone_bricks') if False else None
            v.set(x, -3 - k, -1, 'polished_blackstone_bricks' if (x + k) % 2 else 'polished_deepslate')
            if k < 5: v.set(x, -3 - k, 0, 'air')
    for k in range(3):
        for x in range(-6, 7): v.set(x, -4 - k - 2, 0, 'polished_blackstone_brick_slab[type=bottom]') if False else None
    for x in (-8, 8):
        for z in range(0, 3): v.set(x, -3, z, 'polished_blackstone_brick_wall')
        v.set(x, -3, 3, 'lantern[hanging=false]')
    for y in range(-12, -2):
        v.set(0, y, -1, 'gilded_blackstone') if y % 3 == 0 else None
    # Runen-Fries ueber dem Portal
    for x in range(-W, W + 1):
        if abs(x) > 5 and x % 2 == 0: v.set(x, -1, H - 6, 'chiseled_polished_blackstone')
    v.drehen(2)


@elem('Einzelbauten', 'Haradrim-Zelt', 5)
def zelt(v, i):
    farben = [('red', 'yellow'), ('orange', 'white'), ('yellow', 'red'), ('red', 'white'), ('blue', 'white')][i % 5]
    R = 5; H = 6
    # Kuppelzelt mit Streifen, Eingang nach Sueden (y positiv) mit aufgerolltem Vorhang
    for z in range(0, H + 1):
        r = R * math.sqrt(max(0, 1 - (z / (H + .5)) ** 2)) + .2
        for x in range(-R - 1, R + 2):
            for y in range(-R - 1, R + 2):
                d = math.hypot(x, y)
                if d <= r and (d > r - 1.1 or z == H):
                    ang = int((math.degrees(math.atan2(y, x)) + 360) // 24) % 2
                    if y > 0 and abs(x) <= 1 and z < 4: continue
                    v.set(x, y, z, '%s_wool' % (farben[0] if ang == 0 else farben[1]))
    for x in (-2, -1, 1, 2):
        v.set(x, R - 1, 4, '%s_wool' % farben[0]) if False else None
    for x in (-2, 2):
        for z in range(0, 4): v.set(x, R, z, 'dark_oak_fence')
    for x in range(-2, 3): v.set(x, R, 4, 'dark_oak_slab[type=bottom]'); v.set(x, R + 1, 4, '%s_carpet' % farben[0])
    for z in range(0, 7): v.set(0, 0, z, 'dark_oak_fence')
    v.set(0, 0, 7, 'dark_oak_fence'); v.set(0, 0, 8, '%s_banner[rotation=8]' % farben[0])
    # Pfaehle, Abspannungen und Zierfransen
    for k in range(8):
        a = k * .785
        x, y = round(math.cos(a) * (R + 2)), round(math.sin(a) * (R + 2))
        v.set(x, y, 0, 'dark_oak_fence'); v.set(x, y, 1, 'dark_oak_fence')
        v.set(round(math.cos(a) * (R + 1)), round(math.sin(a) * (R + 1)), 0, 'dark_oak_fence') if False else None
    # Innenausstattung: Teppiche, Kissen, Bett, Kohlebecken, Truhen, Tee
    for x in range(-3, 4):
        for y in range(-3, 4):
            if math.hypot(x, y) <= 3.6: v.set(x, y, 0, ['red_carpet', 'orange_carpet', 'yellow_carpet'][(abs(x) + abs(y)) % 3] if max(abs(x), abs(y)) < 3 else 'brown_carpet')
    v.set(0, 0, 0, 'campfire[lit=true,signal_fire=false]') if False else None
    v.set(0, 0, 0, 'campfire[lit=true,signal_fire=false]'); v.set(1, 0, 0, stairs('dark_oak', 'west')) if False else None
    for (x, y, fc) in ((-2, 0, 'east'), (2, 0, 'west'), (0, -2, 'south')): v.set(x, y, 0, 'red_wool' if False else stairs('red_carpet', fc) if False else '%s_carpet' % 'red')
    v.set(-3, -2, 0, 'red_bed[facing=east,part=foot]'); v.set(-2, -2, 0, 'red_bed[facing=east,part=head]')
    v.set(3, -1, 0, 'chest[facing=west]'); v.set(3, 0, 0, 'barrel[facing=up]'); v.set(3, 1, 0, 'chest[facing=west]')
    v.set(-1, 2, 0, 'cauldron'); v.set(1, 2, 0, 'flower_pot'); v.set(1, -1, 0, 'oak_pressure_plate') if False else None
    v.set(0, -1, 1, 'lantern[hanging=false]') if False else v.set(0, 0, H - 1, 'chain[axis=y]'); v.set(0, 0, H - 2, 'lantern[hanging=true]') if False else None
    # Vor dem Zelt: Kamelsattel (Treppen), Wasserschlauch, Sand und Dornbuesche
    v.set(R + 3, 2, 0, stairs('brown_carpet', 'east')) if False else v.set(R + 3, 2, 0, 'brown_carpet')
    v.set(R + 3, 3, 0, 'hay_block[axis=y]'); v.set(R + 4, 3, 0, 'hay_block[axis=y]'); v.set(R + 3, 4, 0, 'barrel[facing=up]')
    v.set(-R - 2, R, 0, 'cauldron'); v.set(-R - 2, R, 1, 'lantern[hanging=false]') if False else None
    for _ in range(8): v.put(rnd(v, -8, 8), rnd(v, 6, 10), -1, wahl(v, ['sand', 'red_sand', 'sandstone']))
    for _ in range(6): v.put(rnd(v, -9, 9), rnd(v, -9, 9), 0, wahl(v, ['dead_bush', 'dead_bush', 'cactus']))


@elem('Einzelbauten', 'Orkhuette', 5)
def orkhuette(v, i):
    R = 4
    def schrott(): return wahl(v, ['dark_oak_planks', 'dark_oak_log[axis=y]', 'blackstone', 'spruce_planks', 'cobblestone', 'polished_blackstone', 'coal_block', 'iron_bars'])
    # Schiefe Waende aus Schrott: Hoehe schwankt, Luecken, Verstrebungen
    for x in range(-R, R + 1):
        for y in range(-R + 1, R):
            if max(abs(x), abs(y - 0)) == R or abs(y) == R - 1 and False:
                h = rnd(v, 3, 6)
                for z in range(0, h):
                    if v.r.random() < .88: v.set(x, y, z, schrott())
    for y in range(-R + 1, R):
        for x in (-R, R):
            for z in range(0, rnd(v, 3, 6)):
                if v.r.random() < .88: v.set(x, y, z, schrott())
    for x in range(-R, R + 1):
        for y in (-R + 1, R - 1):
            for z in range(0, rnd(v, 3, 6)):
                if v.r.random() < .88: v.set(x, y, z, schrott())
    for x in range(-R + 1, R):
        for y in range(-R + 2, R - 1): 
            for z in range(0, 7): v.set(x, y, z, 'air')
        for y in range(-R + 2, R - 1): v.set(x, y, -1, wahl(v, ['coarse_dirt', 'blackstone', 'gravel', 'coal_block']))
    # Eingang (Sueden) mit Fellvorhang und Pfaehlen mit Schaedeln
    for x in (-1, 0, 1):
        for z in range(0, 4): v.set(x, R - 1, z, 'air'); v.set(x, R, z, 'air') if False else None
    for x in (-1, 0, 1):
        v.set(x, R - 1, 3, 'dark_oak_log[axis=x]')
    for z in range(0, 3): v.set(0, R - 1, z, 'brown_wool' if z % 2 else 'black_wool') if False else None
    for sx in (-2, 2):
        for z in range(0, 5): v.set(sx, R + 1, z, 'dark_oak_fence')
        v.set(sx, R + 1, 5, 'skeleton_skull[rotation=%d]' % (8 if sx > 0 else 8)) if False else v.set(sx, R + 1, 5, 'wither_skeleton_skull[rotation=8]' if i % 2 else 'skeleton_skull[rotation=8]')
    # Dach: lose Bretter und Felle, mit Loch fuer den Rauch
    for x in range(-R - 1, R + 2):
        for y in range(-R, R + 1):
            if abs(x) < 2 and abs(y) < 2: continue
            if v.r.random() < .78: v.set(x, y, 6 if abs(x) + abs(y) < 7 else 5, wahl(v, ['dark_oak_slab[type=bottom]', 'blackstone_slab[type=bottom]', 'dark_oak_planks', 'brown_wool', 'cobblestone_slab[type=bottom]', 'black_wool']))
    # Innen: Feuer, Knochen, Beute, Schlaflager aus Fellen, Waffenstaender
    v.set(0, 0, 0, 'campfire[lit=true,signal_fire=false]'); v.set(0, 0, -1, 'blackstone')
    for (x, y) in ((1, 1), (-1, 1), (1, -1), (-1, -1)): v.set(x, y, 0, wahl(v, ['bone_block[axis=y]', 'coal_block', 'cobblestone_slab[type=bottom]']))
    v.set(-R + 1, -R + 2, 0, 'black_carpet'); v.set(-R + 2, -R + 2, 0, 'black_carpet'); v.set(-R + 1, -R + 3, 0, 'brown_carpet'); v.set(-R + 2, -R + 3, 0, 'brown_carpet')
    v.set(R - 1, -R + 2, 0, 'chest[facing=west]'); v.set(R - 1, -R + 3, 0, 'barrel[facing=up]'); v.set(R - 1, -R + 4, 0, 'cauldron')
    for k in range(3): v.set(-R + 1, R - 2 - k, 0, 'iron_bars'); v.set(-R + 1, R - 2 - k, 1, 'iron_bars') if k % 2 == 0 else None
    # Aussen: Knochenhaufen, Totholz, Spiesse, Beutefell, Russflecken
    for _ in range(12):
        x, y = rnd(v, -R - 3, R + 3), rnd(v, -R - 3, R + 4)
        if (x, y, 0) not in v.b: v.set(x, y, 0, wahl(v, ['bone_block[axis=y]', 'bone_block[axis=x]', 'dead_bush', 'coal_block', 'cobweb', 'dark_oak_log[axis=x]']))
    for x in range(-R - 3, R + 4):
        for y in range(-R - 2, R + 5):
            if (x, y, -1) not in v.b and v.r.random() < .3 and math.hypot(x, y) < R + 3.5: v.set(x, y, -1, wahl(v, ['coarse_dirt', 'blackstone', 'coal_block', 'gravel']))
    for z in range(0, 4): v.set(R + 3, -2, z, 'dark_oak_fence')
    v.set(R + 3, -2, 4, 'skeleton_skull[rotation=%d]' % rnd(v, 0, 15))
    v.set(-R - 2, 2, 0, 'anvil[facing=north]') if i % 2 else v.set(-R - 2, 2, 0, 'blast_furnace[facing=east,lit=true]')


@elem('Einzelbauten', 'Wachturm (Stein)', 6)
def wachturm(v, i):
    R = 3 if i % 3 else 4; H = rnd(v, 15, 19); rund = i % 2 == 1; dach = i % 3 == 0
    def wand_blk(z):
        p = max(0, .55 - z * .035)
        return wahl(v, ['mossy_stone_bricks', 'cracked_stone_bricks']) if v.r.random() < p else 'stone_bricks'
    for z in range(-2, H):
        for x in range(-R - 1, R + 2):
            for y in range(-R - 1, R + 2):
                wz = (max(abs(x), abs(y)) == R) if not rund else (R - 1.0 < math.hypot(x, y) <= R + .45)
                if wz: v.set(x, y, z, wand_blk(z))
                elif z == -1 and (max(abs(x), abs(y)) < R if not rund else math.hypot(x, y) < R): v.set(x, y, z, 'stone_bricks')
    # Sockel verbreitert (Anlauf) und Stuetzpfeiler an den Ecken
    for x in range(-R - 2, R + 3):
        for y in range(-R - 2, R + 3):
            d = max(abs(x), abs(y)) if not rund else math.hypot(x, y)
            if R + .5 < d <= R + 1.6 and z == 0 if False else R + .5 < d <= R + 1.6:
                v.set(x, y, -1, 'cobblestone'); v.set(x, y, 0, 'stone_brick_stairs[facing=%s,half=bottom,shape=straight]' % ('south' if y < -R * .5 else 'north' if y > R * .5 else 'east' if x < 0 else 'west'))
    # Geschossdecken, Schiessscharten und Innenleben
    ebenen = [5, 10, H - 3]
    for zf in ebenen:
        for x in range(-R + 1, R):
            for y in range(-R + 1, R):
                if rund and math.hypot(x, y) > R - 1: continue
                v.set(x, y, zf, 'spruce_planks' if (x + y) % 2 else 'oak_planks')
    for z in range(0, H - 3):
        if (z - 5) % 5 == 0: continue
        v.set(-R + 1 if not rund else -R + 1, R - 2 if False else -R + 1, z, 'ladder[facing=south]') if z not in ebenen else v.set(-R + 1, -R + 1, z, 'air')
    for zs in (3, 8, 12):
        if zs >= H - 4: continue
        for (x, y) in ((R, 0), (-R, 0), (0, -R)) if not rund else ((R - 0, 0), (-R, 0), (0, -R)):
            v.set(x, y, zs, 'air'); v.set(x, y, zs + 1, 'air')
            for k in (1, 2): v.set(x + (1 if x == R else -1 if x == -R else 0) * 0, y, zs, 'air')
    v.set(R - 1 if False else 0, 0, 6, 'lantern[hanging=true]') if False else None
    v.set(0, 0, 4, 'chain[axis=y]'); v.set(0, 0, 3, 'lantern[hanging=true]')
    v.set(1, 1, 0, 'barrel[facing=up]'); v.set(1, 0, 0, 'chest[facing=west]'); v.set(-1, 1, 6, 'red_bed[facing=east,part=foot]'); v.set(0, 1, 6, 'red_bed[facing=east,part=head]')
    v.set(1, -1, 6, 'crafting_table'); v.set(1, 0, 6, 'barrel[facing=up]')
    # Tuer mit Spitzbogen
    ty = R if not rund else R
    v.set(0, ty, 0, 'air'); v.set(0, ty, 1, 'air'); v.set(0, ty, 2, 'air')
    v.tuer(0, ty, 0, 'south', 'oak')
    v.set(-1, ty, 2, stairs('stone_brick', 'east', 'top')); v.set(1, ty, 2, stairs('stone_brick', 'west', 'top')); v.set(0, ty, 2, 'stone_bricks')
    v.set(-1, ty, 0, 'stone_bricks'); v.set(1, ty, 0, 'stone_bricks'); v.set(-1, ty, 1, 'stone_bricks'); v.set(1, ty, 1, 'stone_bricks')
    for sx in (-2, 2):
        v.set(sx, ty + 1, 0, 'stone_brick_wall'); v.set(sx, ty + 1, 1, 'stone_brick_wall'); v.set(sx, ty + 1, 2, 'lantern[hanging=false]')
    for k in range(3): v.set(0, ty + 1 + k, -1, 'stone_bricks'); v.set(0, ty + 1 + k, -2, 'cobblestone')
    v.set(0, ty + 1, 0, 'stone_brick_stairs[facing=south,half=bottom,shape=straight]') if False else None
    v.set(0, ty + 4, -1, 'dirt_path')
    # Obere Plattform: auskragender Kranz auf umgedrehten Stufen, Zinnen, Fackelkorb, Banner
    for x in range(-R - 2, R + 3):
        for y in range(-R - 2, R + 3):
            d = max(abs(x), abs(y)) if not rund else math.hypot(x, y)
            if R + .5 < d <= R + 1.6:
                fc = 'north' if y > R * .5 else 'south' if y < -R * .5 else 'west' if x > 0 else 'east'
                v.set(x, y, H - 2, stairs('stone_brick', {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}[fc], 'top'))
                v.set(x, y, H - 1, 'stone_bricks')
                if (x + y) % 2 == 0 and not dach: v.set(x, y, H, 'stone_bricks')
                elif not dach: v.set(x, y, H, 'stone_brick_slab[type=bottom]')
            elif d <= R + .45 and d > R - 1 and False: pass
    for x in range(-R - 1, R + 2):
        for y in range(-R - 1, R + 2):
            d = max(abs(x), abs(y)) if not rund else math.hypot(x, y)
            if d <= R + .45: v.set(x, y, H - 1, 'spruce_planks')
    for z in range(H - 3, H - 1): v.set(0, -R + 1, z, 'air') if False else None
    v.set(-R + 1, -R + 1, H - 3, 'air'); v.set(-R + 1, -R + 1, H - 2, 'air')
    if dach:
        for k in range(R + 3):
            r = R + 2.6 - k * 1.1
            if r < 0: break
            for x in range(-R - 3, R + 4):
                for y in range(-R - 3, R + 4):
                    d = max(abs(x), abs(y)) if not rund else math.hypot(x, y)
                    if (d <= r) and (d > r - 1.2 or k == 0): v.set(x, y, H + k, 'deepslate_tiles' if k % 2 else 'dark_oak_planks') if False else v.set(x, y, H + k, wahl(v, ['deepslate_tiles', 'deepslate_tiles', 'cobbled_deepslate']))
        v.set(0, 0, H + R + 3, 'lightning_rod[facing=up]')
        v.set(0, 0, H + R + 2, 'dark_oak_fence') if False else None
    else:
        v.set(0, 0, H, 'campfire[lit=true,signal_fire=false]'); v.set(1, 0, H, 'iron_bars') if False else None
        for (x, y) in ((R, R), (-R, R), (R, -R), (-R, -R)) if not rund else ((R, 0), (-R, 0), (0, R), (0, -R)):
            for z in range(H + 1, H + 4): v.set(x, y, z, 'dark_oak_fence' if z < H + 3 else 'dark_oak_fence')
            v.set(x, y, H + 4, ['red', 'blue', 'white', 'black'][i % 4] + '_banner[rotation=%d]' % (4 * ((x < 0) + 2 * (y < 0))) if False else 'lantern[hanging=false]')
    # Moos und Efeu an der Aussenwand
    for _ in range(26):
        z = rnd(v, 0, H - 3); a = v.r.random() * 6.283
        x, y = round(math.cos(a) * (R + 1)), round(math.sin(a) * (R + 1))
        if (x, y, z) not in v.b:
            f = 'west' if x > R - .5 and False else None
            for dx, dy, fc in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')):
                if v.get(x + dx, y + dy, z) not in (None, 'air') and 'stairs' not in v.get(x + dx, y + dy, z): v.put(x, y, z, 'vine[%s=true]' % fc); break


@elem('Einzelbauten', 'Wassermuehle', 3)
def wassermuehle(v, i):
    # Haus ohne Standardmoebel, Einrichtung folgt unten
    haus(v, 0, 0, 7, 8, 5, wand='white_terracotta', ecke='oak_log[axis=y]', dach=('stairs', 'spruce'), boden='oak_planks', rahmen='oak_log[axis=y]',
         sockel='stone_bricks', schornstein=False, innen=False, holz='spruce')
    # Kanal mit Mauerkanten auf der Ostseite
    for y in range(-3, 14):
        for x in range(8, 13):
            v.set(x, y, -1, 'water'); v.set(x, y, -2, 'water'); v.set(x, y, -3, 'gravel')
        for z in (-1, -2): v.set(7, y, z, 'stone_bricks'); v.set(13, y, z, 'stone_bricks')
        v.set(7, y, -3, 'stone_bricks'); v.set(13, y, -3, 'stone_bricks')
    cy, cz, R = 4, 2, 3
    # Achse vom Hauswand-Lager (x=6) bis zur Radmitte, durchgehend
    for x in range(6, 12): v.set(x, cy, cz, 'oak_log[axis=x]')
    # Rad: zwei Kraenze (x=9 und x=11) aus Planken, Speichen am Mittelkranz x=10
    import math as _m
    kranz = set()
    for a in range(0, 360, 6):
        y = cy + round(_m.cos(_m.radians(a)) * R); z = cz + round(_m.sin(_m.radians(a)) * R)
        kranz.add((y, z))
    for (y, z) in kranz:
        v.set(9, y, z, 'oak_planks'); v.set(11, y, z, 'oak_planks'); v.set(10, y, z, 'spruce_trapdoor[facing=east,half=bottom,open=true]')
    for k in range(8):
        a = _m.radians(k * 45)
        for r in range(1, R):
            y = cy + round(_m.cos(a) * r); z = cz + round(_m.sin(a) * r)
            v.set(10, y, z, 'oak_planks' if r % 2 else 'stripped_oak_log[axis=x]')
    # Speichen an die Kraenze anbinden (x=9, 11 auf der Mittellinie der Speiche)
    for k in range(8):
        a = _m.radians(k * 45)
        for r in range(1, R):
            y = cy + round(_m.cos(a) * r); z = cz + round(_m.sin(a) * r)
            v.set(9, y, z, 'oak_planks'); v.set(11, y, z, 'oak_planks')
    # Einrichtung: Mahlgang an der Achse, Saecke, Fass, Truhe, Leiter, Lampe
    v.set(5, cy, 0, 'grindstone[face=floor,facing=east]'); v.set(5, cy - 1, 0, 'barrel[facing=up]'); v.set(5, cy + 1, 0, 'barrel[facing=up]')
    v.set(1, 1, 0, 'hay_block[axis=y]'); v.set(1, 2, 0, 'hay_block[axis=y]'); v.set(2, 1, 0, 'hay_block[axis=y]'); v.set(1, 1, 1, 'hay_block[axis=y]')
    v.set(1, 4, 0, 'chest[facing=east]'); v.set(1, 5, 0, 'barrel[facing=up]'); v.set(1, 6, 0, 'composter[level=3]')
    v.set(2, 1, 1, 'white_carpet') if False else None
    v.set(3, 1, 0, 'crafting_table'); v.set(4, 1, 0, 'cauldron[level=2]')
    v.set(3, 3, 3, 'chain[axis=y]'); v.set(3, 3, 2, 'lantern[hanging=true]')
    v.set(5, 1, 0, 'bookshelf'); v.set(5, 1, 1, 'bookshelf')
    # Aussen: Saecke, Karre, Pfad
    v.set(0, 9, -1, 'dirt_path'); v.set(3, 9, -1, 'dirt_path'); v.set(3, 10, -1, 'dirt_path'); v.set(4, 9, -1, 'dirt_path')
    v.set(1, 9, 0, 'barrel[facing=up]'); v.set(2, 9, 0, 'hay_block[axis=y]')
    v.set(5, 9, 0, 'spruce_planks'); v.set(6, 9, 0, 'spruce_planks'); v.set(5, 9, 1, 'hay_block[axis=y]'); v.set(6, 9, 1, 'white_wool')


@elem('Einzelbauten', 'Windmuehle', 3)
def windmuehle(v, i):
    import math as _m
    H = 12
    # Rundturm: senkrechte Waende (Leitern brauchen Rueckhalt), unten Stein, oben Putz
    for z in range(-3, H):
        for x in range(-6, 7):
            for y in range(-6, 7):
                d = _m.hypot(x, y)
                if 3.1 < d <= 4.2:
                    if z < 3: m = wahl(v, ['stone_bricks', 'stone_bricks', 'mossy_stone_bricks', 'cobblestone'])
                    elif z < 5: m = 'stone_bricks'
                    else: m = 'calcite'
                    v.set(x, y, z, m)
    # Boeden: z=-1 (Erdgeschoss), z=4 und z=8 mit Leiterloch bei (2,-1)
    for z in (-1, 4, 8):
        for x in range(-4, 5):
            for y in range(-4, 5):
                if _m.hypot(x, y) <= 3.1 and (x, y) != (2, -1) or (z == -1 and _m.hypot(x, y) <= 3.1):
                    v.set(x, y, z, 'spruce_planks')
    # Deckel
    for x in range(-5, 6):
        for y in range(-5, 6):
            if _m.hypot(x, y) <= 4.9: v.set(x, y, H, 'spruce_planks')
    # Balkenring und Holzbaender
    for a in range(0, 360, 15):
        x = round(_m.cos(_m.radians(a)) * 3.6); y = round(_m.sin(_m.radians(a)) * 3.6)
        if v.get(x, y, 5) not in (None, 'air') and (a // 15) % 2 == 0: v.set(x, y, 5, 'dark_oak_log[axis=y]')
    # Tuer im Sueden, buendig, ohne Stufe
    for z in (0, 1): v.set(0, 4, z, 'air')
    v.tuer(0, 4, 0, 'south', 'spruce')
    for dx in (-1, 1):
        v.set(dx, 4, 0, 'stone_bricks'); v.set(dx, 4, 1, 'stone_bricks'); v.set(dx, 4, 2, 'stone_brick_stairs[facing=south,half=top,shape=straight]')
    v.set(0, 4, 2, 'stone_bricks')
    for y in range(5, 9): v.set(0, y, -1, 'cobblestone')
    for y in range(9, 14): v.set(0, y, -1, 'dirt_path')
    v.set(2, 5, 0, 'oak_fence'); v.set(2, 5, 1, 'lantern[hanging=false]')
    # Fenster (ins Mauerwerk)
    for z in (1, 6, 10):
        for (x, y) in ((3, 3), (-3, 3), (3, -3), (-3, -3), (4, 0), (-4, 0), (0, -4)):
            if v.get(x, y, z) not in (None, 'air'): v.set(x, y, z, 'glass_pane')
    # Leiter durch alle Geschosse bis z=9, haengt an der Ostwand
    for z in range(0, 10): v.set(2, -1, z, 'ladder[facing=west]')
    # Einrichtung Erdgeschoss
    v.set(0, 0, 0, 'grindstone[face=floor,facing=north]'); v.set(1, 0, 0, 'cauldron[level=2]')
    v.set(-2, 1, 0, 'hay_block[axis=y]'); v.set(-2, 2, 0, 'hay_block[axis=y]'); v.set(-2, 0, 0, 'barrel[facing=up]'); v.set(-2, -1, 0, 'barrel[facing=up]')
    v.set(-1, 2, 0, 'chest[facing=east]'); v.set(1, 2, 0, 'crafting_table')
    # Geschoss 2 (Mahlboden): Steine, Truhen, Saecke
    v.set(0, 0, 5, 'grindstone[face=floor,facing=east]'); v.set(-2, 1, 5, 'chest[facing=east]'); v.set(-2, 0, 5, 'barrel[facing=up]')
    v.set(1, 2, 5, 'hay_block[axis=y]'); v.set(-1, -2, 5, 'composter[level=4]')
    # Geschoss 3 (Wellenboden): Lagerbock, Bett fuer den Muellerburschen, Lampen
    v.set(-2, -1, 9, 'red_bed[facing=east,part=foot]'); v.set(-1, -1, 9, 'red_bed[facing=east,part=head]')
    v.set(0, 2, 9, 'bookshelf'); v.set(1, 2, 9, 'bookshelf')
    for z in (11,): v.set(0, 0, z, 'chain[axis=y]')
    v.set(0, 0, 10, 'lantern[hanging=true]')
    v.set(0, -1, 3, 'chain[axis=y]') if False else None
    # Kappe: gewoelbtes Dach aus Fichten- und Schwarzeichenplanken
    for k in range(1, 6):
        r = 4.6 - k * .85
        if r < 0: break
        for x in range(-5, 6):
            for y in range(-5, 6):
                d = _m.hypot(x, y)
                if d <= r + .3 and (d > r - 1.0 or r < 1.2): v.set(x, y, H + k, 'spruce_planks' if k % 2 else 'dark_oak_planks')
    top = H + 5
    for z in range(H + 1, top + 1):
        if v.get(0, 0, z) in (None, 'air'): v.set(0, 0, z, 'spruce_planks')
    v.set(0, 0, top + 1, 'spruce_fence'); v.set(0, 0, top + 2, 'lightning_rod[facing=up]')
    # Welle nach Norden (Tuer liegt im Sueden, der Weg bleibt frei), Nabe und Gitterfluegel, alles achsparallel und lueckenlos verbunden
    cz = H - 2; hy = -9
    for y in range(-4, hy - 1, -1): v.set(0, y, cz, 'dark_oak_log[axis=y]')
    v.set(0, hy, cz, 'dark_oak_log[axis=y]'); v.set(0, hy - 1, cz, 'stripped_dark_oak_log[axis=y]')
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sx, sz = -d[1], d[0]          # Segelseite: um 90 Grad gedreht
        for r in range(1, 9):
            v.set(d[0] * r, hy, cz + d[1] * r, 'spruce_fence')
        for r in range(2, 9):
            for q in (1, 2, 3):
                x, z = d[0] * r + sx * q, cz + d[1] * r + sz * q
                if r % 2 == 1 and q < 3: v.set(x, hy, z, 'white_wool' if r % 4 == 3 else 'light_gray_wool')   # Segeltuch in Streifen
                elif r % 2 == 0 or q == 3: v.set(x, hy, z, 'spruce_fence')                                   # Sprossen und Aussenholm
    # Umfeld und Boden: alle Fluegel bleiben mindestens 1 Block ueber dem Boden
    # Umfeld
    for a in range(0, 360, 9):
        x = round(_m.cos(_m.radians(a)) * 6.3); y = round(_m.sin(_m.radians(a)) * 6.3)
        if v.get(x, y, -1) is None and not (abs(x) <= 1 and y > 0): v.set(x, y, -1, 'cobblestone')
        if a % 36 == 0 and not (abs(x) <= 2 and y > 0): v.put(x, y, 0, 'stone_brick_slab[type=bottom]')
    for k in range(5):
        v.set(-7 + k % 3, 8 + k // 3, 0, wahl(v, ['hay_block[axis=y]', 'barrel[facing=up]', 'white_wool', 'chest[facing=south]']))
    # Karre mit Heu (Vollblock-Plattform, Zaunraeder)
    for x in (5, 6):
        for y in (10, 11): v.set(x, y, 0, 'spruce_planks')
    v.set(5, 10, 1, 'hay_block[axis=y]'); v.set(6, 10, 1, 'white_wool'); v.set(4, 10, 0, 'spruce_fence'); v.set(4, 11, 0, 'spruce_fence')
    for _ in range(14): v.put(rnd(v, -8, 8), rnd(v, 6, 12), 0, wahl(v, ['wheat[age=7]', 'wheat[age=7]', 'short_grass', 'dandelion']))


@elem('Einzelbauten', 'Schmiede', 4)
def schmiede(v, i):
    haus(v, 0, 0, 8, 7, 4, wand='stone_bricks', ecke='dark_oak_log[axis=y]', dach=('stairs', 'dark_oak'), boden='cobblestone', sockel='cobblestone', holz='spruce', innen=False)
    v.set(5, 1, 0, 'blast_furnace[facing=south,lit=true]'); v.set(6, 1, 0, 'smithing_table'); v.set(1, 1, 0, 'anvil[facing=east]'); v.set(2, 1, 0, 'grindstone[face=floor,facing=south]')
    v.set(1, 5, 0, 'cauldron'); v.set(6, 5, 0, 'barrel[facing=up]'); v.set(6, 4, 0, 'chest[facing=west]'); v.set(3, 3, 0, 'coal_block')
    # offener Anbau mit Esse
    v.fill(9, 1, -1, 12, 5, -1, 'cobblestone')
    for y in (1, 5):
        for z in range(0, 3): v.set(12, y, z, 'oak_log[axis=y]')
    v.fill(9, 1, 3, 12, 5, 3, 'spruce_slab[type=bottom]'); v.set(10, 3, 0, 'anvil[facing=north]'); v.set(11, 3, 0, 'blast_furnace[facing=west,lit=true]')
    v.set(8, 3, 0, 'air'); v.set(8, 3, 1, 'air')


@elem('Einzelbauten', 'Scheune', 3)
def scheune(v, i):
    haus(v, 0, 0, 14, 9, 5, wand='spruce_planks', ecke='dark_oak_log[axis=y]', dach=('stairs', 'spruce'), boden='coarse_dirt', rahmen='dark_oak_log[axis=y]', sockel='cobblestone', holz='spruce',
         tuer_x=7, innen=False, schornstein=False, fenster_abstand=4)
    # grosses Tor: zwei Torfluegel statt Tuer
    for z in range(0, 4):
        for x in (6, 7, 8): v.set(x, 8, z, 'air')
    v.set(5, 8, 3, 'spruce_planks') if False else None
    for x in (5, 9):
        for z in range(0, 4): v.set(x, 8, z, 'dark_oak_log[axis=y]')
    for x in (6, 7, 8): v.set(x, 8, 3, 'dark_oak_log[axis=x]')
    v.set(6, 8, 0, 'spruce_fence_gate[facing=south,open=false]'); v.set(8, 8, 0, 'spruce_fence_gate[facing=south,open=false]')
    for x in range(2, 12, 2):
        for y in range(2, 6): v.set(x, y, 0, 'hay_block[axis=y]') if (x + y) % 3 == 0 else None
    v.set(2, 6, 0, 'hay_block[axis=y]'); v.set(2, 6, 1, 'hay_block[axis=y]'); v.set(3, 6, 0, 'hay_block[axis=y]')
    for k in range(3): v.set(11, 2 + k * 2, 0, 'barrel[facing=up]')


@elem('Einzelbauten', 'Stall (offen)', 3)
def stall(v, i):
    for x in (0, 8):
        for y in (0, 5):
            for z in range(4): v.set(x, y, z, 'oak_log[axis=y]')
    v.fill(-1, -1, 4, 9, 6, 4, 'spruce_slab[type=bottom]') if False else v.satteldach(0, 0, 8, 5, 4, 'spruce', 'x', 1)
    for x in range(1, 8): v.set(x, 0, 0, 'oak_fence'); v.set(x, 0, 1, 'oak_fence') if x % 2 == 0 else None
    for x in range(0, 9): v.set(x, 5, 0, 'oak_planks'); v.set(x, 5, 1, 'oak_planks'); v.set(x, 5, 2, 'oak_planks')
    for x in (3, 6):
        for y in range(1, 5): v.set(x, y, 0, 'oak_fence')
    v.set(1, 4, 0, 'hay_block[axis=y]'); v.set(4, 4, 0, 'hay_block[axis=y]'); v.set(7, 4, 0, 'hay_block[axis=y]')
    v.set(1, 1, 0, 'water_cauldron[level=3]') if False else v.set(1, 1, 0, 'cauldron')


@elem('Einzelbauten', 'Schuppen und Holzstapel', 5)
def schuppen(v, i):
    haus(v, 0, 0, 5, 4, 3, wand='oak_planks', ecke='oak_log[axis=y]', dach=('stairs', 'oak'), boden='coarse_dirt', holz='oak', schornstein=False, innen=False, fenster_abstand=5)
    # Holzstapel
    for y in range(-4, -1):
        pass
    for k in range(4):
        for x in range(7, 11):
            if k < 4 - (x - 7) // 1 * 0:
                v.set(x, 0, k, 'oak_log[axis=z]'); v.set(x, 1, k, 'oak_log[axis=z]')
    for x in range(7, 11): v.set(x, 2, 0, 'oak_log[axis=z]') if x % 2 == 0 else None
    v.set(12, 1, 0, 'oak_log[axis=y]'); v.set(12, 1, 1, 'oak_log[axis=y]'); v.set(12, 1, 2, 'iron_block') if False else v.set(12, 2, 0, 'stripped_oak_log[axis=y]')


@elem('Einzelbauten', 'Fischerhuette auf Pfaehlen', 4)
def fischerhuette(v, i):
    """Huette auf Pfaehlen: Boden und Steg liegen auf Tuerhoehe (z = -1), Wasser eine Stufe tiefer."""
    for x in range(-9, 10):
        for y in range(-4, 12):
            if math.hypot(x / 9.5, (y - 4) / 8) <= 1:
                for k in range(3): v.set(x, y, -2 - k, 'water')
                v.set(x, y, -5, 'sand')
    for x in (-3, 3):
        for y in (0, 6):
            for z in range(-5, -1): v.set(x, y, z, 'oak_log[axis=y]')
    v.fill(-3, 0, -1, 3, 6, -1, 'spruce_planks')
    haus(v, -2, 1, 5, 5, 3, wand='spruce_planks', ecke='stripped_spruce_log[axis=y]', dach=('stairs', 'spruce'), boden='spruce_planks', schornstein=False, innen=False, holz='spruce', fenster_abstand=2)
    # Steg zum Ufer
    for y in range(7, 14):
        for x in (-1, 0, 1): v.set(x, y, -1, 'oak_planks')
        if y % 3 == 0:
            for z in range(-5, -1): v.set(2, y, z, 'oak_log[axis=y]')
    v.set(0, 8, 0, 'barrel[facing=up]'); v.set(-1, 9, 0, 'oak_fence'); v.set(-1, 9, 1, 'lantern[hanging=false]')
    # Einrichtung innen (Netz, Truhe, Bett, Laterne), Tuerlinie x=0 bleibt frei
    v.set(-1, 2, 0, 'red_bed[facing=west,part=head]'); v.set(0, 2, 0, 'red_bed[facing=west,part=foot]') if False else None
    v.set(1, 2, 0, 'chest[facing=west]'); v.set(-1, 4, 0, 'barrel[facing=up]'); v.set(1, 4, 0, 'crafting_table')
    v.set(0, 2, 2, 'lantern[hanging=true]') if False else None


@elem('Einzelbauten', 'Koehlerhuette mit Meiler', 3)
def koehler(v, i):
    for z in range(0, 5):
        r = 3 * (1 - z / 5) + .5
        for k in range(14):
            a = k * 6.283 / 14
            x, y = round(math.cos(a) * r), round(math.sin(a) * r)
            if not (abs(x) <= 1 and y > 0 and z < 3): v.set(x, y, z, 'oak_log[axis=y]' if z % 2 == 0 else 'spruce_log[axis=y]')
    v.ellipsoid(0, 0, 0, 3.6, 3.6, 5, 'coarse_dirt', nur_oben=True) if False else None
    for x in range(-2, 3):
        for y in range(-2, 3): v.set(x, y, -1, 'dirt')
    v.set(0, 0, 4, 'air'); v.set(0, 0, 5, 'campfire[lit=true,signal_fire=false]') if False else None
    v.ellipsoid(10, 0, 0, 4, 4, 3, 'coarse_dirt', nur_oben=True)
    v.set(10, 0, 3, 'campfire[lit=true,signal_fire=true]')
    for _ in range(8): v.set(rnd(v, 6, 14), rnd(v, -4, 4), 0, 'coal_block') if v.get(10, 0, 0) is None else None
    for k in range(4):
        v.set(-6, k - 3, 0, 'oak_log[axis=x]'); v.set(-6, k - 3, 1, 'oak_log[axis=x]') if k % 2 == 0 else None


@elem('Einzelbauten', 'Kapelle und Schrein', 4)
def kapelle(v, i):
    w, l, h = 7, 12, 7
    haus(v, 0, 0, w, l, h, wand='stone_bricks', ecke='stone_bricks', dach=('stairs', 'stone_brick' if i % 2 else 'deepslate_tile'), boden='stone_bricks', sockel='cobblestone',
         holz='spruce', schornstein=False, innen=False, fenster_abstand=2, tuer_x=3, details=False)
    x1, y1 = w - 1, l - 1
    # Farbfenster statt Glasscheiben, zweihoch, an den Langseiten
    farben = ['blue', 'red', 'yellow', 'purple', 'green', 'orange']
    for k, y in enumerate(range(2, l - 3, 2)):
        for x in (0, x1):
            c = farben[(k + i) % 6]
            v.set(x, y, 1, '%s_stained_glass_pane' % c); v.set(x, y, 2, '%s_stained_glass_pane' % c); v.set(x, y, 3, '%s_stained_glass_pane' % farben[(k + i + 2) % 6])
            v.set(x, y, 4, stairs('stone_brick', 'east' if x == 0 else 'west', 'top')) if False else None
    # Strebepfeiler aussen
    for y in range(2, l - 2, 3):
        for x in (-1, x1 + 1):
            for z in range(0, 5): v.set(x, y, z, 'stone_bricks')
            v.set(x, y, 5, stairs('stone_brick', 'east' if x < 0 else 'west'))
    # Glockenturm vor dem Schiff, Tuer auf der Turmsuedseite
    tx0, tx1, ty0, ty1 = 1, 5, l, l + 4
    TH = 13
    for z in range(-2, TH):
        for x in range(tx0, tx1 + 1):
            for y in range(ty0, ty1 + 1):
                if x in (tx0, tx1) or y in (ty0, ty1):
                    v.set(x, y, z, 'mossy_stone_bricks' if (v.r.random() < .12 and z < 8) else 'stone_bricks')
    for z in range(0, 12):
        for x in range(tx0 + 1, tx1): 
            for y in range(ty0 + 1, ty1): v.set(x, y, z, 'air')
    for (x, y) in ((tx0, ty0), (tx1, ty0), (tx0, ty1), (tx1, ty1)):
        for z in range(0, TH): v.set(x, y, z, 'chiseled_stone_bricks' if z % 5 == 4 else 'polished_andesite')
    v.set(w // 2, ty1, 0, 'air'); v.set(w // 2, ty1, 1, 'air'); v.set(w // 2, ty1, 2, 'air')
    v.tuer(w // 2, ty1, 0, 'south', 'spruce')
    v.set(w // 2 - 1, ty1, 2, stairs('stone_brick', 'east', 'top')); v.set(w // 2 + 1, ty1, 2, stairs('stone_brick', 'west', 'top'))
    for k in range(1, 4): v.set(w // 2, ty1 + k, -1, 'cobblestone'); v.set(w // 2, ty1 + k, -2, 'cobblestone')
    v.set(w // 2, ty1 + 1, 0, 'stone_brick_stairs[facing=north,half=bottom,shape=straight]')
    # Durchgang ins Schiff
    v.set(w // 2, l - 1, 0, 'air'); v.set(w // 2, l - 1, 1, 'air'); v.set(w // 2, l - 1, 2, 'air')
    v.set(w // 2, l, 0, 'air'); v.set(w // 2, l, 1, 'air')
    # Schallarkaden im Glockengeschoss mit Glocke
    for z in (8, 9):
        for dx in (2, 3, 4):
            v.set(dx, ty0, z, 'air'); v.set(dx, ty1, z, 'air')
        for dy in (l + 1, l + 2, l + 3):
            v.set(tx0, dy, z, 'air'); v.set(tx1, dy, z, 'air')
    v.set(3, ty0, 10, stairs('stone_brick', 'south', 'top')) if False else None
    for z in range(8, 12): v.set(3, l + 2, z, 'chain[axis=y]') if z > 9 else None
    v.set(3, l + 2, 9, 'bell[attachment=ceiling,facing=north]')
    for x in range(tx0, tx1 + 1):
        for y in range(ty0, ty1 + 1):
            v.set(x, y, 11, 'stone_bricks')
    # Spitzdach auf dem Turm
    for k in range(6):
        for x in range(tx0 - 1 + k, tx1 + 2 - k):
            for y in range(ty0 - 1 + k, ty1 + 2 - k):
                if x in (tx0 - 1 + k, tx1 + 1 - k) or y in (ty0 - 1 + k, ty1 + 1 - k):
                    fc = 'south' if y == ty0 - 1 + k else 'north' if y == ty1 + 1 - k else 'east' if x == tx0 - 1 + k else 'west'
                    v.set(x, y, 12 + k, stairs('deepslate_tile', fc))
                else: v.set(x, y, 12 + k, 'deepslate_tiles')
    # Kreuz auf der tatsaechlichen Dachspitze (aus dem hoechsten Block an der Turmmitte ermittelt)
    apex = max(z for z in range(10, 30) if v.get(3, l + 2, z) not in (None, 'air'))
    v.set(3, l + 2, apex + 1, 'dark_oak_fence'); v.set(3, l + 2, apex + 2, 'dark_oak_fence')
    v.set(3, l + 2, apex + 3, 'iron_bars'); v.set(2, l + 2, apex + 2, 'iron_bars'); v.set(4, l + 2, apex + 2, 'iron_bars')
    # Innenraum: roter Laeufer, Baenke, Altar, Kerzen, Kreuzgewoelbe aus Balken, Laternen
    for y in range(1, l - 2): v.set(3, y, 0, 'red_carpet')
    for y in range(3, l - 2, 2):
        for x in (1, 2): v.set(x, y, 0, stairs('spruce', 'east')) 
        for x in (4, 5): v.set(x, y, 0, stairs('spruce', 'west'))
    v.set(2, 1, 0, 'stone_bricks'); v.set(3, 1, 0, 'chiseled_stone_bricks'); v.set(4, 1, 0, 'stone_bricks'); v.set(3, 1, 1, 'candle[candles=4,lit=true]'); v.set(2, 1, 1, 'candle[candles=2,lit=true]'); v.set(4, 1, 1, 'candle[candles=2,lit=true]')
    v.set(3, 0, 2, 'air')
    for y in range(2, l - 1, 3):
        for x in (1, 5): v.set(x, y, h - 2, 'lantern[hanging=true]')
    for y in range(1, l - 1, 3):
        for x in range(1, 6): v.set(x, y, h - 1, 'dark_oak_log[axis=x]')
    v.set(3, 0, 0, 'lectern[facing=south]') if False else None
    # Friedhof seitlich mit Grabsteinen und Hecke
    for k in range(6):
        gx, gy = -5 + (k % 2) * -2, 2 + (k // 2) * 3
        v.set(gx, gy, 0, 'stone_bricks'); v.set(gx, gy, 1, 'stone_brick_slab[type=bottom]'); v.set(gx, gy + 1, -1, 'coarse_dirt')
        v.set(gx, gy + 1, 0, wahl(v, ['poppy', 'azure_bluet', 'moss_carpet']))
    for y in range(0, 14): v.set(-9, y, 0, 'oak_leaves[distance=1,persistent=true]'); v.set(-9, y, 1, 'oak_leaves[distance=1,persistent=true]') if y % 2 else None
    for y in range(-1, 5): v.put(-1 if False else 8, 0, 0, 'air')


@elem('Einzelbauten', 'Jagdhuette (Blockhaus)', 4)
def jagdhuette(v, i):
    haus(v, 0, 0, 7, 6, 3, wand='spruce_log[axis=x]' if False else 'spruce_planks', ecke='stripped_spruce_log[axis=y]', dach=('stairs', 'dark_oak'), boden='spruce_planks', rahmen='spruce_log[axis=y]',
         sockel='cobblestone', holz='spruce', fenster_abstand=3)
    # Trockengestell und Felle
    for x in (9, 12):
        for z in range(3): v.set(x, 1, z, 'oak_fence')
    for x in range(9, 13): v.set(x, 1, 2, 'oak_fence')
    v.set(10, 1, 1, 'white_wool'); v.set(11, 1, 1, 'brown_wool')
    v.set(-1, 1, 0, 'oak_log[axis=y]'); v.set(-1, 1, 1, 'oak_log[axis=y]'); v.set(-1, 2, 0, 'oak_log[axis=x]')
    for _ in range(5): v.put(rnd(v, -3, 9), rnd(v, 8, 10), 0, wahl(v, ['fern', 'short_grass', 'brown_mushroom']))


@elem('Einzelbauten', 'Elbenhaus im Baum (Talan)', 4)
def talan(v, i):
    """Talan: Riesenbirke mit 3x3-Stamm, runde Plattform mit Gelaender, Haus rings um den Stamm, Leiter an Stuetzpfosten,
    Seilbruecke zu einem zweiten Baum mit kleiner Plattform, Laternen, moderate Krone."""
    import math as _m
    H = 10 + (i % 2) * 2
    # Stamm und Wurzelanlaeufe
    for z in range(-2, H + 15):
        for x in (-1, 0, 1):
            for y in (-1, 0, 1): v.set(x, y, z, 'birch_log[axis=y]')
    for a in range(0, 360, 45):
        ca, sa = _m.cos(_m.radians(a)), _m.sin(_m.radians(a))
        if a == 90: continue    # Suedseite bleibt fuer die Leiter frei
        for r in range(2, 5):
            z = 0 if r < 4 else -1
            v.set(round(ca * r), round(sa * r), z, 'birch_log[axis=%s]' % ('x' if abs(ca) > abs(sa) else 'y'))
            if r == 2: v.set(round(ca * r), round(sa * r), 1, 'birch_log[axis=%s]' % ('x' if abs(ca) > abs(sa) else 'y')) if a % 90 == 0 else None
    # Plattform r=6,5 mit Tragbalken und Streben
    for x in range(-8, 9):
        for y in range(-8, 9):
            d = _m.hypot(x, y)
            if d <= 6.5: v.set(x, y, H, 'birch_planks' if (x + y) % 2 else 'stripped_birch_log[axis=%s]' % ('x' if abs(x) > abs(y) else 'y'))
            if 5.0 < d <= 6.5 and (x + y) % 2 == 0: v.set(x, y, H - 1, 'birch_log[axis=%s]' % ('x' if abs(x) > abs(y) else 'y'))
    for (sx, sy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        v.linie((sx * 2, sy * 2, H - 4), (sx * 5, sy * 5, H - 1), 'stripped_birch_log[axis=y]')
    # Haus um den Stamm: 9x9, Innenring zwei Bloecke breit
    for z in range(H + 1, H + 5):
        for x in range(-4, 5):
            for y in range(-4, 5):
                if max(abs(x), abs(y)) == 4: v.set(x, y, z, 'birch_planks')
                elif max(abs(x), abs(y)) >= 2: v.set(x, y, z, 'air')
    for (x, y) in ((-4, -4), (4, -4), (-4, 4), (4, 4), (0, -4), (0, 4), (-4, 0), (4, 0)):
        for z in range(H + 1, H + 5): v.set(x, y, z, 'stripped_birch_log[axis=y]')
    for z in range(H + 1, H + 5):
        for x in range(-3, 4):
            for y in range(-3, 4):
                if max(abs(x), abs(y)) >= 2: v.set(x, y, z, 'air')
    for z in (H + 2, H + 3):
        for k in (-2, 2):
            for (x, y) in ((k, -4), (k, 4), (-4, k), (4, k)):
                if (x, y) != (-2, 4): v.set(x, y, z, 'glass_pane')
    for k in (-2, 2):
        for (x, y) in ((k, -5), (k, 5), (-5, k), (5, k)):
            pass
    # Tuer im Sueden bei x=-2
    v.set(-2, 4, H + 1, 'air'); v.set(-2, 4, H + 2, 'air'); v.tuer(-2, 4, H + 1, 'south', 'birch', 'left')
    # Dach: gestufte Pyramide ueber 11x11, Stamm ragt hindurch
    for k in range(0, 6):
        for x in range(-5 + k, 6 - k):
            for y in range(-5 + k, 6 - k):
                if max(abs(x), abs(y)) == 5 - k:
                    if abs(x) == abs(y) and False: continue
                    fc = 'south' if y == -5 + k else 'north' if y == 5 - k else 'east' if x == -5 + k else 'west'
                    v.set(x, y, H + 5 + k, 'birch_stairs[facing=%s,half=bottom,shape=straight]' % fc)
                elif k > 0: v.set(x, y, H + 5 + k, 'birch_planks')
    for z in range(H + 1, H + 15):
        for x in (-1, 0, 1):
            for y in (-1, 0, 1): v.set(x, y, z, 'birch_log[axis=y]')
    # Inneneinrichtung (Ring um den Stamm)
    v.set(3, 0, H + 1, 'white_bed[facing=east,part=head]'); v.set(2, 0, H + 1, 'white_bed[facing=east,part=foot]')
    v.set(0, -3, H + 1, 'bookshelf'); v.set(-1, -3, H + 1, 'bookshelf'); v.set(1, -3, H + 1, 'bookshelf'); v.set(0, -3, H + 2, 'bookshelf')
    v.set(-3, 0, H + 1, 'chest[facing=east]'); v.set(-3, 1, H + 1, 'barrel[facing=up]'); v.set(-3, -1, H + 1, 'lectern[facing=east]')
    v.set(3, 2, H + 1, 'birch_fence'); v.set(3, 2, H + 2, 'birch_pressure_plate'); v.set(3, 3, H + 1, 'birch_stairs[facing=north,half=bottom,shape=straight]')
    v.set(2, 3, H + 1, 'flower_pot') if False else None
    for (x, y) in ((2, -2), (-2, -2), (2, 2)):
        v.set(x, y, H + 4, 'chain[axis=y]') if False else None
    v.set(2, -2, H + 4, 'lantern[hanging=true]'); v.set(-2, -2, H + 4, 'lantern[hanging=true]'); v.set(2, 2, H + 4, 'lantern[hanging=true]'); v.set(-3, 3, H + 4, 'lantern[hanging=true]')
    v.set(3, -3, H + 1, 'azalea') if False else None
    v.set(-3, 3, H + 1, 'moss_carpet'); v.set(-2, 3, H + 1, 'moss_carpet'); v.set(-3, 2, H + 1, 'moss_carpet')
    # Gelaender, Luecke an der Leiter
    for x in range(-8, 9):
        for y in range(-8, 9):
            d = _m.hypot(x, y)
            if 5.4 < d <= 6.5 and max(abs(x), abs(y)) > 4:
                v.set(x, y, H + 1, 'birch_fence')
                if (x + y) % 5 == 0: v.set(x, y, H + 2, 'lantern[hanging=false]')
    # Leiter direkt am Stamm (Suedseite), durch ein Bodenloch im Haus
    v.set(0, 2, H, 'air')
    for z in range(0, H + 2): v.set(0, 2, z, 'ladder[facing=south]')
    # zweiter Baum mit kleiner Plattform und Seilbruecke
    bx = 15; bz = H - 1
    for z in range(-2, bz + 9):
        for x in (bx, bx + 1):
            for y in (0, 1): v.set(x, y, z, 'birch_log[axis=y]')
    for x in range(bx - 3, bx + 5):
        for y in range(-3, 5):
            if _m.hypot(x - bx - .5, y - .5) <= 3.3: v.set(x, y, bz, 'birch_planks')
    for x in range(bx - 3, bx + 5):
        for y in range(-3, 5):
            d = _m.hypot(x - bx - .5, y - .5)
            if 2.6 < d <= 3.3 and not (x == bx - 3 and y in (0, 1)) and not (x == bx - 2 and y in (-1, 0, 1, 2)): v.set(x, y, bz + 1, 'birch_fence')
    v.set(bx + 2, 3, bz + 1, 'lantern[hanging=false]') if v.get(bx + 2, 3, bz + 1) not in (None, 'air') else None
    v.set(bx + 3, 0, bz + 1, 'barrel[facing=up]'); v.set(bx + 3, 1, bz + 1, 'chest[facing=west]')
    # Bruecke: Planken zwischen Plattformrand (x=6) und zweitem Baum (x=bx-2); Zaun beidseitig, Seile als Ketten oben
    for x in range(7, bx - 2):
        z = bz + (H - bz) * (1 - (x - 7) / max(1, (bx - 2 - 7))) if False else (H if x < 10 else bz) if False else H - (1 if x >= 11 else 0)
        for y in (0, 1): v.set(x, y, z, 'birch_slab[type=top]' if False else 'birch_planks')
        for y in (-1, 2): v.set(x, y, z + 1, 'birch_fence')
    for y in (0, 1): v.set(10, y, H, 'birch_planks')
    # Krone: moderat, weiter oben, Aeste als Stuetzen
    zc = H + 12
    for a in range(0, 360, 60):
        ca, sa = _m.cos(_m.radians(a + i * 20)), _m.sin(_m.radians(a + i * 20))
        v.linie((round(ca * 2), round(sa * 2), H + 8), (round(ca * 6), round(sa * 6), zc - 1), 'birch_log[axis=y]')
    v.ellipsoid(0, 0, zc, 8, 8, 4, 'birch_leaves[distance=1,persistent=true]', ero=.5)
    v.ellipsoid(0, 0, zc + 2, 5, 5, 3, 'flowering_azalea_leaves[distance=1,persistent=true]', ero=.7)
    v.ellipsoid(bx + .5, .5, bz + 9, 5, 5, 3, 'birch_leaves[distance=1,persistent=true]', ero=.5)
    for z in range(bz + 1, bz + 9):
        for x in (bx, bx + 1):
            for y in (0, 1): v.set(x, y, z, 'birch_log[axis=y]')
    # Ranken, Pilze, Farn am Fuss
    for _ in range(10): v.put(rnd(v, -5, 5), rnd(v, -5, 5), 0, wahl(v, ['fern', 'short_grass', 'brown_mushroom', 'red_mushroom', 'azure_bluet', 'lily_of_the_valley']))
    # hellere Waende wirken lebendig: Efeu am Stamm
    for _ in range(10):
        z = rnd(v, 1, H - 2); x = rnd(v, -1, 1)
        if v.get(x, 2, z) in (None, 'air'): v.set(x, 2, z, 'vine[north=true]')


