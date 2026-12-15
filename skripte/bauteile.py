"""Detaillierter Hausbau: Fundament, Fachwerk, Fenster mit Blumenkaesten, Vordach, Gauben, Kamin, Ranken, Einrichtung, Anbauten.
Alle Haeuser haben die Tuer auf der Suedseite (y = y1). z = 0 ist der Boden des Erdgeschosses."""
import math

from voxel import stairs, slab, Vox

BLUMEN = ['poppy', 'dandelion', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'red_tulip', 'allium', 'pink_tulip']
LAUB = 'oak_leaves[distance=1,persistent=true]'


def _r(v, a, b): return v.r.randint(a, b)
def _w(v, l): return v.r.choice(l)


def fundament(v, x0, y0, x1, y1, mat, hoehe=1):
    """Sockel aus Bruchstein: abgesenkt in den Boden, leicht bemoost, 1 Block ueber die Wand hinaus nur an den Ecken."""
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                for z in range(-2, hoehe):
                    m = mat
                    if v.r.random() < .22: m = _w(v, ['mossy_cobblestone', 'cobblestone', 'andesite']) if mat == 'cobblestone' else _w(v, ['mossy_stone_bricks', 'cracked_stone_bricks', mat])
                    v.set(x, y, z, m)


def fenster(v, x, y, z, seite, glas='glass_pane', blume=True, laden=True, holz='spruce'):
    """Fenster mit Rahmen aus Bruechen: Glas bei z, Blumenkasten darunter vor der Wand. seite: 'n','s','o','w' (Lage der Wand)."""
    v.set(x, y, z, glas)
    dx, dy = {'n': (0, -1), 's': (0, 1), 'o': (1, 0), 'w': (-1, 0)}[seite]
    if blume:
        v.set(x + dx, y + dy, z - 1 if z > 0 else z, '%s_slab[type=top]' % holz)
        v.set(x + dx, y + dy, z, v.r.choice(BLUMEN))
    if laden:
        # Laeden als Brett-Paerchen aus Zaunstuecken rechts und links vor der Wand
        px, py = (1, 0) if seite in ('n', 's') else (0, 1)
        for sgn in (-1, 1):
            v.set(x + dx + sgn * px, y + dy + sgn * py, z, '%s_fence' % holz) if False else None


def ranken(v, x0, y0, x1, y1, h, dichte=.08):
    for x in range(x0, x1 + 1):
        for z in range(0, h):
            if v.r.random() < dichte * (1 + (1 - z / h)):
                v.put(x, y0 - 1, z, 'vine[south=true]')
            if v.r.random() < dichte * (1 + (1 - z / h)):
                v.put(x, y1 + 1, z, 'vine[north=true]')
    for y in range(y0, y1 + 1):
        for z in range(0, h):
            if v.r.random() < dichte * (1 + (1 - z / h)): v.put(x0 - 1, y, z, 'vine[east=true]')
            if v.r.random() < dichte * (1 + (1 - z / h)): v.put(x1 + 1, y, z, 'vine[west=true]')


def vordach(v, tx, y1, holz='oak', h=3):
    """Kleines Vordach ueber der Tuer mit Pfosten, Stufe und Bank."""
    for sx in (-2, 2):
        for z in range(0, h): v.set(tx + sx, y1 + 2, z, '%s_fence' % holz)
    for dx in range(-2, 3):
        v.set(tx + dx, y1 + 1, h, '%s_slab[type=bottom]' % holz)
        v.set(tx + dx, y1 + 2, h, '%s_slab[type=bottom]' % holz)
    v.set(tx - 2, y1 + 1, h, stairs(holz, 'east')); v.set(tx + 2, y1 + 1, h, stairs(holz, 'west'))
    v.set(tx, y1 + 1, -1, '%s_slab[type=top]' % 'cobblestone' if False else 'cobblestone_slab[type=top]') if False else None
    v.set(tx, y1 + 2, -1, 'cobblestone'); v.set(tx, y1 + 3, -1, 'cobblestone'); v.set(tx, y1 + 1, -1, 'cobblestone')
    v.set(tx - 1, y1 + 1, 0, 'lantern[hanging=false]') if False else None
    v.set(tx, y1 + 2, h - 1, 'lantern[hanging=true]')
    v.set(tx - 3, y1 + 1, 0, stairs(holz, 'east')) if False else None


def kamin(v, x, ycen, zspitze, mat='stone_bricks', breit=False):
    """Gemauerter Schornstein ausserhalb der Giebelwand, mit Absatz und Kappe."""
    for z in range(-1, zspitze + 1):
        v.set(x, ycen, z, mat)
        if z < 2 and breit:
            for dy in (-1, 1): v.set(x, ycen + dy, z, mat)
    v.set(x, ycen, zspitze + 1, '%s_slab[type=bottom]' % mat.replace('_bricks', '_brick') if mat == 'stone_bricks' else 'cobblestone_slab[type=bottom]')
    v.set(x, ycen, zspitze + 2, 'campfire[lit=true,signal_fire=false]')
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        v.set(x + dx, ycen + dy, zspitze, mat) if v.r.random() < .0 else None


def gaube(v, cx, y, z0, mat, wand, fenster_blk='glass_pane', first='x'):
    """Kleine Dachgaube (3 breit) auf der Suedseite des Daches. y = Wandkante auf der Suedseite, z0 = Hoehe, wo sie ansetzt."""
    for dx in (-1, 0, 1):
        for z in range(z0, z0 + 2): v.set(cx + dx, y, z, wand)
    v.set(cx, y, z0, fenster_blk)
    v.set(cx - 1, y, z0 + 2, stairs(mat, 'east')); v.set(cx + 1, y, z0 + 2, stairs(mat, 'west')); v.set(cx, y, z0 + 2, slab(mat, 'bottom'))
    for dx in (-1, 1):
        v.set(cx + dx, y + 1, z0, stairs(mat, 'south')) if False else None
    for dx in (-1, 0, 1): v.set(cx + dx, y + 1, z0 + 2, stairs(mat, 'south'))


def einrichten(v, x0, y0, x1, y1, h, stil, stock2=False):
    """Erdgeschoss einrichten: Bett, Kamin, Tisch, Regale, Truhe, Spinnweben-freier Boden mit Teppich, Deckenlaterne."""
    w = x1 - x0 + 1; l = y1 - y0 + 1
    if w < 4 or l < 4: return
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    # Kamin-Innenseite an der Ostwand
    v.set(x1 - 1, cy, 0, 'bricks' if stil != 'stein' else 'stone_bricks'); v.set(x1 - 1, cy, 1, 'air')
    v.set(x1 - 1, cy, 0, 'campfire[lit=true,signal_fire=false]') if False else None
    # Boden-Teppich
    for x in range(cx - 1, cx + 2):
        for y in range(cy - 1, cy + 2): v.set(x, y, 0, 'red_carpet' if stil != 'orks' else 'black_carpet')
    # Tisch mit Stuehlen
    v.set(cx, cy, 0, 'oak_fence'); v.set(cx, cy, 1, 'oak_pressure_plate'); v.set(cx, cy, 2, 'candle[candles=2,lit=true]') if False else v.set(cx, cy + 0, 2, 'air')
    v.set(cx - 1, cy, 0, stairs('oak', 'east')); v.set(cx + 1, cy, 0, stairs('oak', 'west'))
    v.set(cx, cy + 1, 0, stairs('oak', 'north')) if False else None
    # Bett
    v.set(x0 + 1, y0 + 1, 0, 'red_bed[facing=south,part=foot]'); v.set(x0 + 1, y0 + 2, 0, 'red_bed[facing=south,part=head]') if False else None
    v.set(x0 + 1, y0 + 1, 0, 'red_bed[facing=east,part=foot]'); v.set(x0 + 2, y0 + 1, 0, 'red_bed[facing=east,part=head]')
    v.set(x0 + 1, y0 + 2, 0, 'chest[facing=south]') if l > 5 else None
    # Regal, Werkbank, Ofen
    for k, b in enumerate(['bookshelf', 'bookshelf', 'barrel[facing=up]']):
        v.set(x1 - 1 - (k if False else 0), y0 + 1 + k if y0 + 1 + k < y1 - 1 else y0 + 1, 0, b) if False else None
    v.set(x0 + 1, y1 - 1, 0, 'crafting_table'); v.set(x0 + 2, y1 - 1, 0, 'furnace[facing=south,lit=false]') if w > 5 else None
    v.set(x1 - 1, y0 + 1, 0, 'bookshelf'); v.set(x1 - 1, y0 + 1, 1, 'bookshelf'); v.set(x1 - 2, y0 + 1, 0, 'bookshelf') if w > 6 else None
    v.set(x1 - 1, y1 - 1, 0, 'barrel[facing=up]'); v.set(x1 - 2, y1 - 1, 0, 'barrel[facing=up]') if w > 6 else None
    v.set(x1 - 1, y1 - 1, 1, 'flower_pot')
    # Deckenlaterne an Kette
    v.set(cx, cy, h - 1, 'chain[axis=y]'); v.set(cx, cy, h - 2, 'lantern[hanging=true]')
    # Hocker und Regal an der Nordwand: Bilder aus Buchstuetzen
    for x in range(x0 + 3, x1 - 2, 3):
        v.set(x, y0 + 1, 2, 'lantern[hanging=false]') if False else None
    if stock2 and w > 5 and l > 4:
        # Leiter zur Empore
        for z in range(0, 4): v.set(x0 + 1, y0 + 1 if False else y1 - 2, z, 'ladder[facing=east]')


def haus(v, x0, y0, w, l, h, wand='oak_planks', ecke='oak_log[axis=y]', dach=('stairs', 'spruce'), boden='oak_planks', fenster_blk='glass_pane',
         holz='oak', rahmen=None, sockel=None, schornstein=True, stock2=False, fenster_abstand=3, tuer_x=None, innen=True, ov=1, details=True, ranken_dichte=.0,
         vordach_=None, gauben=None, kamin_mat=None, stil='normal', laden=True, blumen=True, tonne=True, holzstapel=True):
    x1 = x0 + w - 1; y1 = y0 + l - 1
    # Boden und Fundament
    v.fill(x0, y0, -1, x1, y1, -1, boden)
    if sockel: fundament(v, x0, y0, x1, y1, sockel)
    # Waende mit leichter Streuung zwischen zwei Verwandten (Verwitterung)
    for z in range(0, h):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                if x in (x0, x1) or y in (y0, y1):
                    if not (sockel and z == 0): v.set(x, y, z, wand)
    v.fill(x0 + 1, y0 + 1, 0, x1 - 1, y1 - 1, h - 1, 'air')
    # Ecken
    for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        for z in range(0, h): v.set(x, y, z, ecke)
    # Fachwerk
    if rahmen:
        for x in range(x0, x1 + 1):
            for y in (y0, y1):
                v.set(x, y, h - 1, rahmen.replace('axis=y', 'axis=x'))
                if stock2: v.set(x, y, 3, rahmen.replace('axis=y', 'axis=x'))
        for y in range(y0, y1 + 1):
            for x in (x0, x1):
                v.set(x, y, h - 1, rahmen.replace('axis=y', 'axis=z'))
                if stock2: v.set(x, y, 3, rahmen.replace('axis=y', 'axis=z'))
        for x in range(x0 + 4, x1 - 1, 4):
            for y in (y0, y1):
                for z in range(0, h - 1): v.set(x, y, z, ecke)
        for y in range(y0 + 4, y1 - 1, 4):
            for x in (x0, x1):
                for z in range(0, h - 1): v.set(x, y, z, ecke)
        # Streben (Diagonalbalken) an den Giebelfeldern der Langseiten
        for x in range(x0 + 1, x1):
            if (x - x0) % 4 in (1, 3) and h >= 5 and stock2 is False and False:
                pass
    tx = (x0 + x1) // 2 if tuer_x is None else tuer_x
    # Zwischendecke
    stockz = 4
    if stock2:
        v.fill(x0 + 1, y0 + 1, stockz - 1, x1 - 1, y1 - 1, stockz - 1, boden)
        # Treppenloch und Treppe
        for k in range(3):
            v.set(x0 + 1, y1 - 1 - k, stockz - 1, 'air')
            v.set(x0 + 1, y1 - 1 - k, k, stairs(holz, 'north'))
    # Fenster
    zf = [1] + ([stockz + 1] if stock2 else [])
    for z in zf:
        for x in range(x0 + 2, x1 - 1, fenster_abstand):
            if abs(x - tx) > 2:
                fenster(v, x, y1, z, 's', fenster_blk, blumen and z == 1, laden, holz)
            fenster(v, x, y0, z, 'n', fenster_blk, False, False, holz)
        for y in range(y0 + 2, y1 - 1, fenster_abstand):
            fenster(v, x0, y, z, 'w', fenster_blk, False, False, holz); fenster(v, x1, y, z, 'o', fenster_blk, False, False, holz)
    # Tuer, Tuerrahmen, Stufen, Pfad
    v.set(tx, y1, 0, 'air')
    v.tuer(tx, y1, 0, 'south', holz)
    v.set(tx - 1, y1, 2, stairs('stone_brick' if sockel else 'oak', 'east')) if False else None
    for dz in range(0, 3):
        v.set(tx - 1, y1, dz, ecke if dz < 2 else wand) if False else None
    v.set(tx, y1 + 1, -1, 'cobblestone'); v.set(tx, y1 + 2, -1, 'cobblestone'); v.set(tx, y1 + 3, -1, 'dirt_path')
    if vordach_ if vordach_ is not None else (details and w >= 8):
        vordach(v, tx, y1, holz, 3)
    # Dach
    first = 'x' if w >= l else 'z'
    top = h
    if dach[0] == 'stairs':
        mat = dach[1]
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                if x in (x0, x1) or y in (y0, y1): v.set(x, y, h, wand)
        top = v.satteldach(x0, y0, x1, y1, h, mat, first=first, ueberstand=ov, giebel=None)
        giebel(v, x0, y0, x1, y1, h, first, wand, ov)
        # Giebelfenster
        mid = (x0 + x1) // 2 if first == 'z' else (y0 + y1) // 2
        if first == 'x':
            for gx in (x0, x1): v.set(gx, mid, h + 1, fenster_blk)
        else:
            for gy in (y0, y1): v.set(mid, gy, h + 1, fenster_blk)
        # Dachbalken am Giebelrand (Ortgang)
        if rahmen:
            for k in range(0, top - h):
                pass
        # Gauben
        ng = _r(v, 0, 2) if gauben is None else gauben
        if first == 'x' and w >= 9 and ng and not stock2:
            pass
    elif dach[0] == 'stroh':
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                if x in (x0, x1) or y in (y0, y1): v.set(x, y, h, wand)
        top = v.strohdach(x0, y0, x1, y1, h, first=first, ueberstand=ov, block=dach[1] if len(dach) > 1 else 'hay_block')
        giebel(v, x0, y0, x1, y1, h, first, wand, ov)
        mid = (y0 + y1) // 2
        if first == 'x':
            for gx in (x0, x1): v.set(gx, mid, h + 1, fenster_blk)
    else:
        top = v.pyramide(x0, y0, x1, y1, h, dach[1], ueberstand=ov)
    # Kamin
    if schornstein and dach[0] != 'pyramide':
        km = kamin_mat or ('stone_bricks' if dach[0] == 'stairs' else 'cobblestone')
        kamin(v, x1 + 1, (y0 + y1) // 2, top + 1, km, breit=True)
        v.set(x1, (y0 + y1) // 2, 0, 'bricks'); v.set(x1, (y0 + y1) // 2, 1, 'air') if False else None
        v.set(x1 - 1, (y0 + y1) // 2, 0, 'campfire[lit=true,signal_fire=false]')
        v.set(x1 - 1, (y0 + y1) // 2, 1, 'air')
        for dy in (-1, 1): v.set(x1 - 1, (y0 + y1) // 2 + dy, 0, stairs('stone_brick', 'west') if False else 'stone_brick_stairs[facing=west,half=bottom,shape=straight]')
    # Aussendetails
    if details:
        if tonne:
            bx = x0 - 1; by = y1 - 1
            v.set(bx, by, 0, 'barrel[facing=up]'); v.set(bx, by - 1, 0, 'water_cauldron[level=3]')
        if holzstapel and w >= 6:
            for xx in range(x1 - 3, x1):
                for z in range(0, 2): v.put(xx, y0 - 1, z, 'oak_log[axis=y]' if False else 'oak_log[axis=x]')
            v.put(x1 - 2, y0 - 1, 2, 'oak_log[axis=x]')
        if ranken_dichte: ranken(v, x0, y0, x1, y1, h, ranken_dichte)
        # Laterne neben der Tuer
        v.set(tx + 2, y1 + 1, 0, 'oak_fence'); v.set(tx + 2, y1 + 1, 1, 'oak_fence'); v.set(tx + 2, y1 + 1, 2, 'lantern[hanging=false]')
        # Gras und Blumen am Fuss der Wand
        for x in range(x0 - 1, x1 + 2):
            for y in (y0 - 1, y1 + 1):
                if v.r.random() < .35: v.put(x, y, 0, _w(v, ['short_grass', 'fern', 'poppy', 'dandelion', 'cornflower']))
    if innen: einrichten(v, x0, y0, x1, y1, h, stil, stock2)
    return top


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
