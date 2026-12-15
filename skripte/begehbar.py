"""Pruefungen fuer Elemente: Begehbarkeit (Spieler 1 x 2 Bloecke, Stufen bis 1 Block) und Stuetzung (nichts schwebt)."""
import collections
from voxel import teile

FREI = ('air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'poppy', 'dandelion', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'red_tulip', 'pink_tulip',
        'allium', 'lily_of_the_valley', 'lilac', 'sapling', 'mushroom', 'ladder', 'vine', 'torch', 'sign', 'banner', 'button', 'pressure_plate', 'carpet', 'moss_carpet',
        'candle', 'skull', 'door', 'fence_gate', 'trapdoor', 'sweet_berry_bush', 'wheat', 'carrots', 'potatoes', 'beetroots', 'chain', 'lantern', 'end_rod', 'cobweb',
        'seagrass', 'kelp', 'water', 'flower_pot', 'azalea', 'pink_petals', 'rail', 'lightning_rod', 'sugar_cane', 'snow')
def frei(b):
    if b is None: return True
    n = teile(b)[0]
    if n == 'snow_block': return False
    return any(n == k or n.endswith('_' + k) or n.endswith(k) and k in ('carpet', 'sapling', 'door', 'banner', 'sign', 'skull', 'candle') for k in FREI)

def begehbar(v, rand=3):
    """Gibt die Menge erreichbarer Standpunkte (x, y, z) zurueck, ausgehend von einem freien Bodenpunkt ausserhalb der Grundflaeche."""
    x0, y0, z0, x1, y1, z1 = v.grenzen()
    B = v.b
    def blk(x, y, z):
        b = B.get((x, y, z))
        if b is None and z < 0: return 'stone'     # gewachsener Boden
        return b
    def fest(x, y, z): return not frei(blk(x, y, z))
    def leiter(x, y, z):
        b = B.get((x, y, z)); return b is not None and teile(b)[0] == 'ladder'
    def steh(x, y, z):
        if leiter(x, y, z): return True
        return fest(x, y, z - 1) and frei(blk(x, y, z)) and frei(blk(x, y, z + 1))
    start = None
    for r in range(rand, rand + 6):
        for x in range(x0 - r, x1 + r + 1):
            for y in (y1 + r, y0 - r):
                if steh(x, y, 0): start = (x, y, 0); break
            if start: break
        if start: break
    if not start: return set(), start
    seen = {start}; q = collections.deque([start])
    lo = (x0 - rand - 8, y0 - rand - 8); hi = (x1 + rand + 8, y1 + rand + 8)
    while q:
        x, y, z = q.popleft()
        if leiter(x, y, z):
            for nz in (z - 1, z + 1):
                if -2 <= nz <= z1 + 2 and (x, y, nz) not in seen and (leiter(x, y, nz) or (nz > z and steh(x, y, nz)) or (nz < z and steh(x, y, nz))):
                    seen.add((x, y, nz)); q.append((x, y, nz))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if not (lo[0] <= nx <= hi[0] and lo[1] <= ny <= hi[1]): continue
            for dz in (0, 1, -1, -2, -3):
                nz = z + dz
                if nz > z1 + 1 or nz < -2: continue
                if not steh(nx, ny, nz): continue
                if dz == 1 and not frei(blk(x, y, z + 2)): continue      # beim Hochsteigen Kopffreiheit am Start
                if dz == 0 or dz == 1:
                    pass
                if (nx, ny, nz) in seen: continue
                # Hindernis zwischen: bei Absprung muss der Durchgang frei sein
                if dz < 0 and not (frei(blk(nx, ny, z)) and frei(blk(nx, ny, z + 1))): continue
                seen.add((nx, ny, nz)); q.append((nx, ny, nz)); break
    return seen, start

def innen_erreichbar(v, rand=2):
    x0, y0, z0, x1, y1, z1 = v.grenzen()
    seen, start = begehbar(v)
    n = sum(1 for (x, y, z) in seen if x0 + rand <= x <= x1 - rand and y0 + rand <= y <= y1 - rand and 0 <= z <= 6)
    return n, len(seen)


def tuerpruefung(v):
    """Pro Tuer: Liegen beide Seiten (aussen/innen) in der erreichbaren Menge? Liefert Liste von Meldungen."""
    seen, start = begehbar(v)
    st = {(x, y, z) for x, y, z in seen}
    meld = []
    for (x, y, z), b in v.b.items():
        n, p = teile(b)
        if not n.endswith('_door') or p.get('half') != 'lower' or n.startswith('iron'): continue
        for ax in ((0, 1), (1, 0)):
            a = (x - ax[0], y - ax[1]); c = (x + ax[0], y + ax[1])
            sa = [(a[0], a[1], zz) for zz in (z - 1, z, z + 1) if (a[0], a[1], zz) in st]
            sc = [(c[0], c[1], zz) for zz in (z - 1, z, z + 1) if (c[0], c[1], zz) in st]
            wa = frei(v.b.get((a[0], a[1], z))) ; wc = frei(v.b.get((c[0], c[1], z)))
            if wa and wc:
                if not (sa and sc): meld.append(((x, y, z), 'Seite nicht erreichbar', bool(sa), bool(sc)))
                break
        else:
            meld.append(((x, y, z), 'Tuer ohne freie Gegenseiten'))
    return meld
