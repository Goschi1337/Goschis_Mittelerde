#!/usr/bin/env python3
"""
Mittelerde-Welt, Phase 5: Regionsschreiber (Minecraft 1.21.1, Anvil-Format).

Liest Hoehenmodell, Masken, Wasserspiegel und Biomklassen und schreibt fertige Chunks (Status full)
als .mca-Dateien. Aufruf:
    python erzeuge.py RX0 RZ0 RX1 RZ1 [Ausgabeordner]
erzeugt alle Regionen r.RX.RZ.mca mit RX0<=RX<=RX1 und RZ0<=RZ<=RZ1 (Region = 512 x 512 Bloecke).
Welt-Koordinaten: x nach Osten, z nach Sueden, Ursprung oben links der Karte. Pixel = 16,667 Bloecke.
Noch ohne Baeume, Gras, Blumen und Bauwerke. Licht wird beim ersten Laden vom Server berechnet.
"""
import json, os, struct, sys, time, zlib
import numpy as np
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
BIO = os.path.join(HERE, 'biom')
BPP = 1000.0 / 60
DATA_VERSION = 3955            # Minecraft 1.21.1
MIN_Y, N_SEC = -64, 24

# ------------------------------------------------------------------ Eingaben
t0 = time.time()
MARG = 12                       # Randbreite der Regionsarrays (Baumkronen reichen in Nachbarchunks)
NREG = 512 + 2 * MARG
# Hoehen-Neuskalierung: Das Hoehenmodell war im Flachland zu hoch (Median 103). Ueber dem Meeresspiegel wird die
# Hoehe stueckweise linear gestaucht, die Gipfel bleiben bei 320. Wasserspiegel werden gleich behandelt.
RM_D = np.array([0, 8, 25, 40, 58, 99, 144, 206, 233, 257.0])
RM_V = np.array([0, 3, 8, 12, 17, 30, 60, 140, 185, 235.0])
SEA = 63
def remap(y):
    d = np.maximum(y - SEA, 0.0)
    return np.where(y > SEA, SEA + np.interp(d, RM_D, RM_V), y)
VER = os.environ.get('MITTELERDE_VER', 'v6')
HGT = remap(np.load(os.path.join(OUT, 'hoehe_%s.npy' % VER)).astype(np.float64))
CLS = np.load(os.path.join(BIO, 'biom_%s.npy' % VER))
M = np.load(os.path.join(OUT, 'masken_%s.npz' % VER))
LAVA = M['lava']
WL = remap(np.load(os.path.join(OUT, 'wasser_%s.npz' % VER))['wasserspiegel'].astype(np.float64))
K = {int(k): v for k, v in json.load(open(os.path.join(BIO, 'biom_klassen.json'), encoding='utf-8')).items()}
H_PX, W_PX = HGT.shape
HSPL = ndi.spline_filter(HGT, order=3)
# Seen: Pegel hoechstens so hoch wie das niedrigste Ufergelaende (Ueberlaufhoehe), sonst steht Wasser auf dem Hang
_lab, _nl = ndi.label(M['see'])
for _i in range(1, _nl + 1):
    _m = _lab == _i
    _ring = ndi.binary_dilation(_m, iterations=2) & ~ndi.binary_dilation(_m, iterations=0) & ~_m
    if _ring.any():
        _spill = float(np.percentile(HGT[_ring], 10)) - 0.5
        _cur = WL[_m & np.isfinite(WL)]
        if _cur.size and _spill < _cur.max():
            WL[_m] = np.minimum(np.where(np.isfinite(WL[_m]), WL[_m], _spill), _spill)
# Binnengewaesser (Fluss, Bach, See) mit Pegel. WLALL: Pegel des naechsten Binnengewaessers, DR: Abstand dazu in Pixeln.
_inl = (M['fluss'] | M['bach'] | M['see']) & np.isfinite(WL)
_d, _ix = ndi.distance_transform_edt(~_inl, return_indices=True)
WLALL = WL[_ix[0], _ix[1]]
DR = _d.astype(np.float32)
del _d, _ix
# Flusspegel entlang des Laufs geglaettet (Gefaelle statt Pixelstufen); Seen behalten ihren flachen Pegel
_rv = (M['fluss'] | M['bach']) & np.isfinite(WL)
_num = ndi.gaussian_filter(np.where(_rv, WL, 0).astype(np.float32), 1.2)
_den = ndi.gaussian_filter(_rv.astype(np.float32), 1.2)
WLRS = np.where(_den > 0.02, _num / np.maximum(_den, 1e-6), WLALL).astype(np.float32)
_gy, _gx = np.gradient(WLRS)
RGM = ndi.gaussian_filter((np.hypot(_gx, _gy) / BPP).astype(np.float32), 1.0)    # Flussgefaelle je Block
# Flussbreite waechst vom Quellkopf aus mit dem Einzugsgebiet: am Kopf schmal, ab dem 4-fachen der Schwelle voll breit
_ap = os.path.join(OUT, 'abfluss_%s.npz' % VER)
if os.path.exists(_ap):
    _sw = np.clip(np.sqrt(np.load(_ap)['abfluss'] / 30000.0) - 1.0, 0, 1)
else:
    _sw = np.ones(HGT.shape)
SWR = ndi.gaussian_filter(ndi.maximum_filter(np.where(M['fluss'], _sw, 0).astype(np.float32), size=5), 1.0)
DRR = ndi.distance_transform_edt(~(M['fluss'] | M['bach'])).astype(np.float32)     # Abstand zur Flussmitte (Pixel)
DRL = ndi.distance_transform_edt(~M['see']).astype(np.float32)                                             # Abstand zum See
LKD = ndi.distance_transform_edt(M['see']).astype(np.float32)          # Tiefe im See in Pixeln vom Ufer
LK = ndi.gaussian_filter(M['see'].astype(np.float32), 0.8)
FR = ndi.gaussian_filter(M['fluss'].astype(np.float32), 0.9)
ROCKF = ndi.gaussian_filter(np.isin(CLS, (11, 12)).astype(np.float32), 2.5)   # Naehe zu Fels, fuer weiche Uebergaenge
SNOWF = ndi.gaussian_filter((CLS == 11).astype(np.float32), 2.0)
FB = ndi.gaussian_filter(M['bach'].astype(np.float32), 0.8)

# ------------------------------------------------------------------ Bloecke und Biome
NAMES = ['minecraft:air', 'minecraft:stone', 'minecraft:deepslate', 'minecraft:bedrock', 'minecraft:water',
         'minecraft:lava', 'minecraft:magma_block', 'minecraft:andesite', 'minecraft:tuff', 'minecraft:gravel']
BID = {n: i for i, n in enumerate(NAMES)}
def bid(name):
    n = 'minecraft:' + name
    if n not in BID:
        BID[n] = len(NAMES); NAMES.append(n)
    return BID[n]
AIR, STONE, DEEP, BEDROCK, WATER, LAVA_B, MAGMA, ANDES, TUFF, GRAVEL = range(10)
DECK = np.zeros(256, np.int16); FILL = np.zeros(256, np.int16)
UWDECK = np.zeros(256, np.int16)                     # Deckblock unter Wasser
for i, v in K.items():
    DECK[i] = bid(v['deck']); FILL[i] = bid(v['fuell'])
    UWDECK[i] = bid('sand') if v['deck'] in ('grass_block', 'podzol', 'coarse_dirt', 'mud', 'snow_block') else bid(v['deck'])
# Wenige Vanilla-Biome, damit die Grasfarbe ruhig bleibt (Tafelland, Wald, Taiga usw. je ein Biom)
MERGE = {13: 'minecraft:plains', 19: 'minecraft:forest', 20: 'minecraft:forest', 21: 'minecraft:forest',
         22: 'minecraft:forest', 33: 'minecraft:forest', 24: 'minecraft:plains', 25: 'minecraft:plains',
         26: 'minecraft:plains', 27: 'minecraft:plains', 32: 'minecraft:plains', 23: 'minecraft:forest'}
for i, v in K.items():
    if i in MERGE: v['biom'] = MERGE[i]
BIOMES = sorted({v['biom'] for v in K.values()})
BIOME_OF_CLASS = np.zeros(256, np.int16)
for i, v in K.items():
    BIOME_OF_CLASS[i] = BIOMES.index(v['biom'])
MORDOR = {14, 15}
DIRT = bid('dirt'); GRASS_B = bid('grass_block'); PODZOL_B = bid('podzol'); SNOW_B = bid('snow_block'); SAND_ID = bid('sand'); SANDST = bid('sandstone')
BASALT, BLACKST = bid('basalt'), bid('blackstone')
GRASSDECK = np.zeros(256, bool)
for i, v in K.items():
    if v['deck'] in ('grass_block', 'podzol'): GRASSDECK[i] = True
    if i == 13: FILL[i] = DIRT
    if i == 7: DECK[i] = GRASS_B; FILL[i] = DIRT                              # Hochland: unter dem Gras liegt Erde

def _smooth_bio():
    """Biomkarte global glaetten (Mehrheit im 5x5-Fenster), damit keine bunten Fleckchen entstehen."""
    p = os.path.join(BIO, 'bio_glatt_%s_%d.npy' % (VER, len(BIOMES)))
    if os.path.exists(p):
        return np.load(p)
    B = BIOME_OF_CLASS[CLS]
    best = np.zeros(B.shape, np.float32); out = np.zeros(B.shape, np.uint8)
    for b_ in range(len(BIOMES)):
        f = ndi.uniform_filter((B == b_).astype(np.float32), 5)
        m = f > best; out[m] = b_; best[m] = f[m]
    np.save(p, out)
    return out
BIOSM = _smooth_bio()

# ------------------------------------------------------------------ Rauschen (stetig ueber Regionsgrenzen)
def vnoise(bx, bz, scale, seed):
    x = bx / scale; z = bz / scale
    ix = np.floor(x).astype(np.int64); iz = np.floor(z).astype(np.int64)
    fx = x - ix; fz = z - iz
    fx = fx * fx * (3 - 2 * fx); fz = fz * fz * (3 - 2 * fz)
    def r(a, b):
        hsh = (a * 374761393 + b * 668265263 + seed * 1442695041) & 0xFFFFFFFF
        hsh = ((hsh ^ (hsh >> 13)) * 1274126177) & 0xFFFFFFFF
        return (hsh & 0xFFFF) / 65535.0 * 2 - 1
    v00, v10, v01, v11 = r(ix, iz), r(ix + 1, iz), r(ix, iz + 1), r(ix + 1, iz + 1)
    return (v00 * (1 - fx) + v10 * fx) * (1 - fz) + (v01 * (1 - fx) + v11 * fx) * fz

# ------------------------------------------------------------------ NBT
def _s(t): 
    b = t.encode('utf-8'); return struct.pack('>H', len(b)) + b
def t_short(n, v): return b'\x02' + _s(n) + struct.pack('>h', v)
def t_byte(n, v): return b'\x01' + _s(n) + struct.pack('>b', v)
def t_int(n, v): return b'\x03' + _s(n) + struct.pack('>i', v)
def t_long(n, v): return b'\x04' + _s(n) + struct.pack('>q', v)
def t_str(n, v): return b'\x08' + _s(n) + _s(v)
def t_larr(n, a): return b'\x0c' + _s(n) + struct.pack('>i', len(a)) + np.asarray(a, dtype='>u8').tobytes()
def t_comp(n, body): return b'\x0a' + _s(n) + body + b'\x00'
def t_list_comp(n, bodies): return b'\x09' + _s(n) + b'\x0a' + struct.pack('>i', len(bodies)) + b''.join(b + b'\x00' for b in bodies)
def t_list_empty(n): return b'\x09' + _s(n) + b'\x00' + struct.pack('>i', 0)
def t_list_str(n, items): return b'\x09' + _s(n) + b'\x08' + struct.pack('>i', len(items)) + b''.join(_s(i) for i in items)

def pack(vals, bits):
    """Indizes in Long-Werte packen, Eintraege ueberspannen keine Longs (ab 1.16)."""
    per = 64 // bits
    n = len(vals)
    L = -(-n // per)
    a = np.zeros(L * per, np.uint64); a[:n] = vals
    a = a.reshape(L, per) << (np.arange(per, dtype=np.uint64) * np.uint64(bits))
    return np.bitwise_or.reduce(a, axis=1)

# ------------------------------------------------------------------ Hash, Pflanzen, Baeume
def H01(a, b, seed):
    """Zufallszahl [0,1) aus ganzzahligen Koordinaten (Arrays), stetig reproduzierbar ueber Chunkgrenzen."""
    h = (np.asarray(a, np.int64) * 374761393 + np.asarray(b, np.int64) * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = h ^ (h >> 16)
    return (h & 0xFFFFFF) / float(0x1000000)

import random
LEAF = lambda n: bid(n + '_leaves[distance=1,persistent=true]')
def _tpl(v):
    k = list(v.keys())
    return (np.array([p[0] for p in k], np.int32), np.array([p[1] for p in k], np.int32),
            np.array([p[2] for p in k], np.int32), np.array([bid(v[p]) if isinstance(v[p], str) else v[p] for p in k], np.int16))
def _put(v, x, y, z, b):
    if (x, y, z) not in v: v[(x, y, z)] = b
def t_oak(rnd, wood, h, big=False):
    v = {}
    lf = wood + '_leaves[distance=1,persistent=true]'
    for z in range(h): v[(0, 0, z)] = wood + '_log'
    for z, r in ((h - 3, 2), (h - 2, 2), (h - 1, 1), (h, 1)):
        for x in range(-r, r + 1):
            for y in range(-r, r + 1):
                if abs(x) == r and abs(y) == r and (r == 2 and rnd.random() < 0.6 or r == 1 and (z == h or rnd.random() < 0.4)): continue
                if z == h and abs(x) + abs(y) > 1: continue
                _put(v, x, y, z, lf)
    return v
def t_darkoak(rnd, h):
    v = {}
    for z in range(h): v[(0, 0, z)] = 'dark_oak_log'
    for z, r2 in ((h - 2, 10), (h - 1, 10), (h, 9), (h + 1, 5)):
        for x in range(-3, 4):
            for y in range(-3, 4):
                if x * x + y * y <= r2 and rnd.random() > 0.12: _put(v, x, y, z, 'dark_oak_leaves[distance=1,persistent=true]')
    return v
def t_spruce(rnd, h):
    v = {}
    for z in range(h + 1): v[(0, 0, z)] = 'spruce_log'
    seq = [0, 1, 1, 2, 1, 2, 3, 2, 3, 3, 2, 3]
    for k in range(h):
        z = h + 1 - k
        if z < 2: break
        r = seq[k] if k < len(seq) else (3 if k % 2 == 0 else 2)
        for x in range(-r, r + 1):
            for y in range(-r, r + 1):
                if x * x + y * y <= r * r + (1 if r > 1 else 0): _put(v, x, y, z, 'spruce_leaves[distance=1,persistent=true]')
    return v
def t_cypress(rnd, h):
    v = {}
    for z in range(h): v[(0, 0, z)] = 'spruce_log'
    for z in range(2, h + 2):
        r = 0 if z >= h else 1
        for x in range(-r, r + 1):
            for y in range(-r, r + 1):
                if abs(x) + abs(y) <= r and (z < h - 2 or rnd.random() > 0.2 or r == 0): _put(v, x, y, z, 'spruce_leaves[distance=1,persistent=true]')
    return v
def t_acacia(rnd, h):
    v = {}
    for z in range(h): v[(0, 0, z)] = 'acacia_log'
    for z, r2 in ((h, 9), (h + 1, 4)):
        for x in range(-3, 4):
            for y in range(-3, 4):
                if x * x + y * y <= r2 and rnd.random() > 0.1: _put(v, x, y, z, 'acacia_leaves[distance=1,persistent=true]')
    return v
def t_mallorn(rnd):
    """Mallorn, Variante B (Gold-Laub-Mix): Stamm aus Birkenstamm, Krone aus gelbem Betonpulver, Birkenlaub und Heuballen."""
    hh = rnd.randint(13, 18); cz = hh + 5; rx = rnd.randint(7, 9); rzz = 6.5
    v = {}
    for z in range(hh + 1):
        for x in (-1, 0, 1):
            for y in (-1, 0, 1): v[(x, y, z)] = 'birch_log'
    for z in (0, 1):
        for d in (-2, 2):
            for t in (-1, 0, 1): v[(d, t, z)] = 'birch_log'; v[(t, d, z)] = 'birch_log'
    crown = {}
    for x in range(-rx - 1, rx + 2):
        for y in range(-rx - 1, rx + 2):
            for z in range(cz - 8, cz + 9):
                d = (x / rx) ** 2 + (y / rx) ** 2 + ((z - cz) / rzz) ** 2
                if d <= 1.0 and rnd.random() > 0.06 + 0.5 * max(0, d - .75) and (x, y, z) not in v:
                    crown[(x, y, z)] = rnd.choice(['pow'] * 6 + ['lea'] * 3 + ['hay'])
    for ang in range(0, 360, 60):
        for r in range(2, 7):
            x = int(round(math.cos(math.radians(ang)) * r)); y = int(round(math.sin(math.radians(ang)) * r)); z = hh - 1 + r // 2
            v[(x, y, z)] = 'birch_log'; crown.pop((x, y, z), None)
    for (x, y, z), k in crown.items():
        below = (x, y, z - 1) in v or (x, y, z - 1) in crown
        v[(x, y, z)] = 'birch_leaves[distance=1,persistent=true]' if (k == 'lea' or not below) else ('yellow_concrete_powder' if k == 'pow' else 'hay_block')
    return v
import math
_r = random.Random(4711)
import elemente
SPECIES = ['oak', 'beech', 'birch', 'willow', 'spruce', 'pine', 'ancient', 'cypress', 'olive', 'stonepine', 'palm', 'dead', 'jungle', 'baobab', 'acacia', 'bamboo', 'banyan']
TEMPL = {art: [_tpl(v) for v in elemente.baum_varianten(art)] for art in SPECIES}
TEMPL['mallorn'] = [_tpl(t_mallorn(_r)) for _ in range(6)]
# Baeume: Klasse -> (Dichte je 5x5-Zelle, Gewichte je Art in der Reihenfolge von SPECIES, Baumgrenze Y)
#          oak  beech birch willow spruce pine ancient cypress olive stonepine palm dead jungle baobab acacia bamboo banyan
def _w(**k): return tuple(k.get(a, 0) for a in SPECIES)
TREES = {10: (.22, _w(spruce=.85, pine=.15), 215), 13: (.03, _w(oak=.35, beech=.15, birch=.1, spruce=.3, pine=.1), 230),
         17: (.08, _w(oak=.2, beech=.2, pine=.1, olive=.1, stonepine=.1, birch=.3), 120),
         18: (.40, _w(spruce=.3, oak=.2, beech=.2, pine=.15, ancient=.05, birch=.1), 200),
         19: (.40, _w(oak=.4, beech=.25, birch=.15, ancient=.05, pine=.05, spruce=.1), 200), 20: (.05, _w(birch=.6, beech=.4), 200),
         21: (.30, _w(oak=.5, beech=.3, birch=.1, ancient=.1), 200), 22: (.12, _w(oak=.2, cypress=.5, olive=.3), 200),
         23: (.35, _w(oak=.35, beech=.2, birch=.3, spruce=.1, pine=.05), 215), 24: (.03, _w(oak=.6, birch=.2, beech=.2), 200),
         25: (.004, _w(oak=.7, beech=.3), 200), 26: (.04, _w(cypress=.7, olive=.2, oak=.1), 200),
         27: (.004, _w(oak=.5, beech=.2, birch=.3), 215), 28: (.004, _w(olive=.5, pine=.3, palm=.2), 200),
         30: (.03, _w(acacia=.55, baobab=.06, olive=.15, palm=.15, stonepine=.09), 200), 32: (.015, _w(birch=.5, beech=.3, oak=.2), 215),
         33: (.08, _w(oak=.4, olive=.2, cypress=.4), 200),
         35: (.55, _w(jungle=.4, banyan=.12, bamboo=.2, palm=.12, willow=.08, dead=.03, ancient=.05), 215)}
TP = np.zeros(256); TLINE = np.zeros(256); SPW = np.zeros((256, len(SPECIES)))
for c, (p, w, tl) in TREES.items():
    TP[c] = p; TLINE[c] = tl; SPW[c] = np.cumsum(np.array(w, float) / max(sum(w), 1e-9))
# Mallorn-Raster (18 Bloecke): Lothlorien dicht, Aman locker
MALLORN = {20: 0.55, 32: 0.2}
MP = np.zeros(256)
for c, p in MALLORN.items(): MP[c] = p
# Bodenbewuchs je Klasse: Gras, hohes Gras, Blume, Farn, Busch, Totholz, Pilz, Kaktus
G = {}
def _g(cl, gr=0, tall=0, fl=0, fern=0, bush=0, dead=0, mush=0, cact=0):
    for c in (cl if isinstance(cl, (list, tuple)) else [cl]): G[c] = (gr, tall, fl, fern, bush, dead, mush, cact)
_g([24, 33, 22], .45, .08, .10, 0, .006)
_g([27, 25, 26], .38, .07, .025, 0, .004)
_g(32, .40, .06, .12, 0, .002)
_g(20, .35, .05, .08, .02, .004)
_g([19, 21, 23], .25, .03, .015, .10, .010)
_g(18, .08, .01, 0, .05, 0, 0, .012)
_g(13, .22, .02, .01, .08, .006)
_g(10, .05, 0, 0, .12, 0)
_g([16, 28, 30], .25, .04, .004, 0, .004, .008)
_g(17, .15, .12, .008, 0, 0, .004)
_g(35, .10, .10, .02, .22, .14, .004, .02)
_g(29, 0, 0, 0, 0, 0, .015, 0, .003)
_g([31, 14], 0, 0, 0, 0, 0, .008)
GP = np.zeros((256, 8))
for c, t in G.items(): GP[c] = t
GPC = np.cumsum(GP, axis=1)
FLOW_N = ['dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'red_tulip', 'allium']
FLOW_G = ['dandelion', 'azure_bluet', 'lily_of_the_valley', 'oxeye_daisy', 'dandelion']
FL_N = np.array([bid(n) for n in FLOW_N]); FL_G = np.array([bid(n) for n in FLOW_G])
P_GRASS, P_TALLL, P_TALLU = bid('short_grass'), bid('tall_grass[half=lower]'), bid('tall_grass[half=upper]')
P_FERN, P_LFL, P_LFU = bid('fern'), bid('large_fern[half=lower]'), bid('large_fern[half=upper]')
P_BUSH, P_DEAD, P_MUSH1, P_MUSH2, P_CACT = bid('oak_leaves[distance=1,persistent=true]'), bid('dead_bush'), bid('red_mushroom'), bid('brown_mushroom'), bid('cactus')
P_SEAGRASS, SAND_ID, SANDST = bid('seagrass'), bid('sand'), bid('sandstone')
for nm in ('stone', 'andesite', 'tuff', 'gravel'): bid(nm)
LOGS = {bid(n) for n in ('oak_log', 'birch_log', 'spruce_log', 'dark_oak_log', 'acacia_log')}
FLOW = [WATER] + [bid('water[level=%d]' % k) for k in range(1, 9)]       # Index = Stufe, 8 = fallend
_PFLANZEN = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'seagrass', 'red_mushroom', 'brown_mushroom', 'dandelion', 'poppy',
             'cornflower', 'oxeye_daisy', 'azure_bluet', 'red_tulip', 'allium', 'lily_of_the_valley', 'moss_carpet', 'vine', 'sweet_berry_bush',
             'wheat', 'carrots', 'potatoes', 'torch', 'cobweb', 'lantern', 'flower_pot', 'candle')
_NB = 0
FLUIDM = PLANTM = LEAFM = None
_GP = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'red_tulip',
       'allium', 'lily_of_the_valley', 'sweet_berry_bush', 'dead_bush', 'red_mushroom', 'brown_mushroom', 'wheat', 'carrots', 'potatoes', 'seagrass')
_SOIL = ('grass_block', 'dirt', 'podzol', 'coarse_dirt', 'rooted_dirt', 'moss_block', 'mycelium', 'farmland', 'sand', 'red_sand', 'mud', 'clay', 'snow_block')
_GPM = {}
def _bodenpflanzen_pruefen(ids):
    """Gras, Blumen und Farne duerfen nur auf Erde, Gras, Moos oder Sand stehen (oder auf der unteren Haelfte derselben Pflanze).
    Auf Stein, Pflaster, Planken, Kies, Pfaden und in der Luft werden sie entfernt; das trifft Zufallsbewuchs, der unter von Hand gesetzten Bloecken stehengeblieben ist."""
    key = len(NAMES)
    if _GPM.get('k') != key:
        gp = np.zeros(key + 1, bool); ok = np.zeros(key + 1, bool)
        for i, nm in enumerate(NAMES):
            base = nm.split('[')[0].replace('minecraft:', '')
            if base in _GP: gp[i] = True; ok[i] = True
            if base in _SOIL: ok[i] = True
        _GPM.update(k=key, gp=gp, ok=ok)
    gp = _GPM['gp']; ok = _GPM['ok']
    for _ in range(2):
        below = np.concatenate([np.full((1,) + ids.shape[1:], AIR, ids.dtype), ids[:-1]], 0)
        bad = gp[ids] & ~ok[below]
        if not bad.any(): break
        ids[bad] = AIR


def _masks():
    """Block-Masken fuer alle bisher registrierten Bloecke neu anlegen (Elemente fuehren neue Bloecke ein)."""
    global _NB, FLUIDM, PLANTM, LEAFM
    if _NB == len(NAMES) and FLUIDM is not None: return
    _NB = len(NAMES)
    FLUIDM = np.zeros(_NB + 1, bool); PLANTM = np.zeros(_NB + 1, bool); LEAFM = np.zeros(_NB + 1, bool)
    for _i in FLOW: FLUIDM[_i] = True
    for i, nm in enumerate(NAMES):
        base = nm.split('[')[0].replace('minecraft:', '')
        if base in _PFLANZEN: PLANTM[i] = True
        if base.endswith('_leaves'): LEAFM[i] = True
_masks()

# ------------------------------------------------------------------ Region berechnen
def region_arrays(rx, rz):
    """Alle Spaltenwerte einer Region plus MARG Bloecke Rand: Oberflaeche S, Klasse, Biom, Wasserspiegel, Lava."""
    n = NREG
    bx = rx * 512 - MARG + np.arange(n)[None, :] + 0.5
    bz = rz * 512 - MARG + np.arange(n)[:, None] + 0.5
    bx = np.broadcast_to(bx, (n, n)); bz = np.broadcast_to(bz, (n, n))
    px = bx / BPP - 0.5; pz = bz / BPP - 0.5
    hh = ndi.map_coordinates(HSPL, [pz, px], order=3, mode='nearest', prefilter=False)
    dxw = 15 * vnoise(bx, bz, 37, 21) + 5 * vnoise(bx, bz, 9, 23)
    dzw = 15 * vnoise(bx, bz, 37, 22) + 5 * vnoise(bx, bz, 9, 24)
    ix = np.clip(np.rint((bx + dxw) / BPP - 0.5).astype(int), 0, W_PX - 1)
    iz = np.clip(np.rint((bz + dzw) / BPP - 0.5).astype(int), 0, H_PX - 1)
    cls = CLS[iz, ix]
    # Biom: nur grosse Verschiebung, auf geglaetteter Karte
    bxw = bx + 25 * vnoise(bx, bz, 150, 25); bzw = bz + 25 * vnoise(bx, bz, 150, 26)
    bio = BIOSM[np.clip(np.rint(bzw / BPP - 0.5).astype(int), 0, H_PX - 1), np.clip(np.rint(bxw / BPP - 0.5).astype(int), 0, W_PX - 1)]
    lava = LAVA[np.clip(np.rint(pz).astype(int), 0, H_PX - 1), np.clip(np.rint(px).astype(int), 0, W_PX - 1)]
    wlv_l = ndi.map_coordinates(WLALL, [pz, px], order=1, mode='nearest')
    wlv_r = ndi.map_coordinates(WLRS, [pz, px], order=1, mode='nearest')
    dr = ndi.map_coordinates(DR, [pz, px], order=1, mode='nearest')
    lkd = ndi.map_coordinates(LKD, [pz, px], order=1, mode='nearest')
    lk = ndi.map_coordinates(LK, [pz, px], order=1, mode='nearest')
    fr = ndi.map_coordinates(FR, [pz, px], order=1, mode='nearest')
    fb = ndi.map_coordinates(FB, [pz, px], order=1, mode='nearest')
    wlv = np.where(lk > 0.25, wlv_l, wlv_r)
    swv = np.clip(ndi.map_coordinates(SWR, [pz, px], order=1, mode='nearest') * 1.0, 0, 1)
    tb = 0.20 - 0.10 * swv; tc = 0.32 - 0.07 * swv             # Schwellen auf der geglaetteten Maske: schmal am Quellkopf, breit flussabwaerts
    sea = hh < SEA - 0.5
    # Feindetail, stetig ueber Regionen; im Gebirge kraeftig mit Graten
    rough = 0.35 + np.clip((hh - 100) / 150.0, 0, 1) * 1.65
    det = (2.6 * vnoise(bx, bz, 64, 1) + 1.3 * vnoise(bx, bz, 17, 2) + 0.55 * vnoise(bx, bz, 5, 3)) * rough
    det = det + 16 * np.clip((hh - 120) / 100.0, 0, 1) * (1 - np.abs(vnoise(bx, bz, 110, 5)) * 2 + 0.2)
    det = np.where(sea, 0.8 * vnoise(bx, bz, 40, 4), det)
    inl = ~sea
    S = hh + det
    # Taeler: das Gelaende steigt vom Gewaesser aus hoechstens mit 0,6 Bloecken je Block an (kein Canyon)
    drr = ndi.map_coordinates(DRR, [pz, px], order=1, mode='nearest')
    drl = ndi.map_coordinates(DRL, [pz, px], order=1, mode='nearest')
    db = np.minimum(np.maximum(drr * BPP - (6.0 + 15.0 * swv), 0.0), drl * BPP)      # Abstand zum Ufer, nicht zur Flussmitte
    cap = wlv + 0.5 + 0.5 * db
    wgt = 1.0 - np.clip((db - 90.0) / 110.0, 0, 1)
    S = np.where(inl, S - wgt * np.maximum(S - cap, 0.0), S)
    S = np.floor(S + 0.5).astype(np.int32)
    lvl = np.rint(wlv).astype(np.int32)
    # Fluesse und Baeche: Rinne mit sanften Ufern
    bank_r = np.clip((fr - tb) / (tc - tb), 0, 1); bank_b = np.clip((fb - 0.2) / 0.28, 0, 1)
    tgt_r = lvl + 0.0 - bank_r * 2.0
    tgt_b = lvl + 0.0 - bank_b * 1.5
    riv = (fr > tb) & inl; bch = (fb > 0.2) & inl
    S = np.where(riv, np.minimum(S, np.rint(np.where(fr >= tc, lvl - 2, tgt_r)).astype(np.int32)), S)
    S = np.where(bch, np.minimum(S, np.rint(np.where(fb >= 0.48, lvl - 1, tgt_b)).astype(np.int32)), S)
    # Seen: flache Ufer, Boden bis 7 Bloecke tief
    lake = (lk > 0.45) & inl
    depth = 1 + np.clip(lkd * BPP * 0.12, 0, 6)
    S = np.where(lake, np.minimum(S, np.rint(lvl - depth).astype(np.int32)), S)
    # kleiner Damm: Uferzellen knapp unter dem Pegel auf Pegelhoehe heben (hoechstens 3 Bloecke)
    dam = inl & ~lake & (drl * BPP < 40) & (S < lvl) & (S >= lvl - 3) & (drl * BPP > 0)
    S = np.where(dam, lvl, S)
    # Ausserhalb des Wassers nie unter dem Pegel: sonst entstehen eckige Wasserbecken
    wet = riv | bch | lake
    # Talform: vom tatsaechlichen Wasserrand aus steigt das Land hoechstens mit 0,6 Bloecken je Block (keine Steilufer)
    wd2, wi2 = ndi.distance_transform_edt(~wet, return_indices=True)
    cap2 = lvl[wi2[0], wi2[1]] - 0.2 + 0.5 * wd2
    wg2 = 1.0 - np.clip((wd2 - 90.0) / 110.0, 0, 1)
    S = np.where(inl & ~wet & wet.any(), np.floor(S - wg2 * np.maximum(S - cap2, 0.0) + 0.5).astype(np.int32), S)
    # Wasseroberflaeche: stetiger Pegel e; der oberste Block wird als fliessendes Wasser (Stufe 1 bis 7) geschrieben,
    # damit der Fluss dem Gefaelle folgt und fliessend aussieht. Seen und Meer bleiben Quellbloecke.
    gmv = ndi.map_coordinates(RGM, [pz, px], order=1, mode='nearest')
    e = np.where(gmv > 0.02, wlv, np.rint(wlv)) + 0.889            # Gefaelle: stetiger Pegel, flach: ganze Bloecke
    yt = np.floor(e); hf = e - yt
    low = hf < 0.0555; hi = hf >= 0.833
    lev = np.where(hi | low, 0, np.clip(np.rint(8 - 9 * hf), 1, 7)).astype(np.int8)
    wtop = np.where(low, yt - 1, yt).astype(np.int32)
    rvc = (riv | bch) & ~lake
    wlr = np.where(sea, SEA, np.where(lake, lvl, np.where(rvc, wtop, -999))).astype(np.int32)
    wlev = np.where(rvc & ~sea, lev, 0).astype(np.int8)
    # Wasserfaelle: faellt der Pegel zum Nachbarn um 2 oder mehr, entsteht dort eine fallende Wassersaeule
    ft = np.full(wlr.shape, -999, np.int32)
    for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        nb = np.roll(wlr, sh, (0, 1))
        hit = (wlr > -900) & (nb > -900) & (wlr != SEA) & (nb - wlr >= 2) & (nb - wlr <= 60)
        ft = np.where(hit, np.maximum(ft, nb), ft)
    # Wasserdaemme: trockene Zellen am Ufer, die knapp unter dem Pegel liegen, auf Pegelhoehe heben (Levee, hoechstens 6 Bloecke)
    # Uferboeschung: liegt das Land neben dem Wasser tiefer als der Pegel, wird es als sanfter Hang (Neigung 0,6) bis zur Wasserkante angehoben,
    # nie als senkrechte Mauer. Ist der Unterschied groesser als 10 Bloecke, entsteht stattdessen ein Wasserfall.
    wat = (wlr > -900) & (wlr != SEA)
    wdist, widx = ndi.distance_transform_edt(~wat, return_indices=True)
    wnear = wlr[widx[0], widx[1]]
    dike = np.ceil(wnear - 0.6 * wdist + 0.2).astype(np.int32)
    dk = wat.any() & ~wat & inl & (wdist <= 18) & (S < dike) & (S >= wnear - 10)
    S = np.where(dk, dike, S)
    # Bleibt das Ufergelaende mehr als 6 Bloecke unter dem Pegel (Klippe), faellt dort das Wasser als Wasserfall hinunter
    for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        nb = np.roll(wlr, sh, (0, 1)); nbS = np.roll(S, sh, (0, 1))
        hit = (wlr <= -900) & (nb > -900) & (nb != SEA) & (S < nb - 10) & (nb - S <= 70) & inl
        ft = np.where(hit, np.maximum(ft, nb), ft)
    S = np.clip(S, MIN_Y + 6, 318)
    gy, gx = np.gradient(S.astype(np.float64))
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    rf = ndi.map_coordinates(ROCKF, [pz, px], order=1, mode='nearest'); sf = ndi.map_coordinates(SNOWF, [pz, px], order=1, mode='nearest')
    A = dict(S=S, cls=cls, bio=bio, wl=wlr, wlev=wlev, ft=ft, lava=lava, slope=slope, bx=bx, bz=bz, fr=fr, fb=fb, lk=lk, tb=tb, rf=rf, sf=sf, wnear=np.where(wat.any() & (wdist < 40), wnear, -999), wdist=np.where(wat.any(), wdist, 999.0).astype(np.float32))
    dk, _, _ = surface(A, (slice(None), slice(None)))
    A['soil'] = (dk == GRASS_B) | (dk == PODZOL_B) | (dk == DIRT)
    return A

def anchors(X0, Z0, cell, expand, seed):
    ci0 = (X0 - expand) // cell; ci1 = (X0 + 16 + expand) // cell
    cj0 = (Z0 - expand) // cell; cj1 = (Z0 + 16 + expand) // cell
    ci, cj = np.meshgrid(np.arange(ci0, ci1 + 1), np.arange(cj0, cj1 + 1))
    ci = ci.ravel(); cj = cj.ravel()
    tx = ci * cell + (H01(ci, cj, seed) * cell).astype(np.int64)
    tz = cj * cell + (H01(ci, cj, seed + 1) * cell).astype(np.int64)
    k = (tx >= X0 - expand) & (tx < X0 + 16 + expand) & (tz >= Z0 - expand) & (tz < Z0 + 16 + expand)
    return tx[k], tz[k]

def stamp(ids, T, tx, tz, s, X0, Z0):
    dx = tx + T[0] - X0; dz = tz + T[1] - Z0; yy = s + 1 + T[2] - MIN_Y
    m = (dx >= 0) & (dx < 16) & (dz >= 0) & (dz < 16) & (yy >= 0) & (yy < 384)
    if not m.any(): return
    yy, dz, dx, b = yy[m], dz[m], dx[m], T[3][m]
    cur = ids[yy, dz, dx]
    free = (cur == AIR) | PLANTM[cur]
    ids[yy[free], dz[free], dx[free]] = b[free]

def stammfuss_ok(A, T, tx, tz, ox, oz):
    """Alle untersten Stammbloecke (auch schiefe und dicke Staemme) stehen auf Erde und 4 Bloecke vom Wasser weg."""
    m = (T[2] == 0) & np.array([('_log' in NAMES[i] or '_wood' in NAMES[i]) for i in T[3]], bool)
    ax = tx + T[0][m] - ox; az = tz + T[1][m] - oz
    h, w = A['soil'].shape
    k = (ax >= 0) & (ax < w) & (az >= 0) & (az < h)
    return bool(A['soil'][az[k], ax[k]].all() and (A['wdist'][az[k], ax[k]] >= 4).all())

def vegetation(ids, A, S, cls, wl, slope, bx, bz, cx, cz, rx, rz, grassy):
    X0 = (rx * 32 + cx) * 16; Z0 = (rz * 32 + cz) * 16
    under = wl > S
    ground = grassy & ~under & (slope < 40)
    bxi = np.floor(bx).astype(np.int64); bzi = np.floor(bz).astype(np.int64)
    # Bodenbewuchs
    r = H01(bxi, bzi, 31)
    cum = GPC[cls]                                              # (16,16,8)
    kind = (r[..., None] >= cum).sum(-1)                        # 0 Gras .. 7 Kaktus, 8 nichts
    r2 = H01(bxi, bzi, 32)
    flo = np.where(np.isin(cls, (20, 32))[..., None][..., 0], FL_G[(r2 * len(FL_G)).astype(int) % len(FL_G)], FL_N[(r2 * len(FL_N)).astype(int) % len(FL_N)])
    sandy = np.isin(cls, (29, 31, 16))
    blk = np.zeros(S.shape, np.int16); up = np.zeros(S.shape, np.int16)
    gm = ground & (kind == 0); blk[gm] = P_GRASS
    tm = ground & (kind == 1); blk[tm] = P_TALLL; up[tm] = P_TALLU
    fm = ground & (kind == 2); blk[fm] = flo[fm]
    nm = ground & (kind == 3)
    big = nm & (r2 > 0.6); blk[nm] = P_FERN; blk[big] = P_LFL; up[big] = P_LFU
    bm = ground & (kind == 4); blk[bm] = P_BUSH; up[bm & (r2 > 0.6)] = P_BUSH
    dm = (kind == 5) & ~under & (np.isin(cls, (16, 28, 30, 29, 31)) | ground); blk[dm] = P_DEAD
    mm = ground & (kind == 6) & (cls == 18); blk[mm] = np.where(r2[mm] > 0.5, P_MUSH1, P_MUSH2)
    cm = (kind == 7) & (cls == 29) & ~under; blk[cm] = P_CACT
    up[cm & (r2 > 0.4)] = P_CACT
    # Seegras im flachen Meer
    sg = under & (wl - S <= 8) & (wl - S >= 1) & np.isin(cls, (1, 3)) & (r < 0.07)
    blk[sg] = P_SEAGRASS
    zi, xi = np.nonzero(blk)
    ids[S[zi, xi] + 1 - MIN_Y, zi, xi] = blk[zi, xi]
    zu, xu = np.nonzero((up > 0) & (blk > 0))
    ids[S[zu, xu] + 2 - MIN_Y, zu, xu] = up[zu, xu]
    # Baeume (kleine Raster 5x5), Anker auch ausserhalb des Chunks wegen der Kronen
    ox, oz = rx * 512 - MARG, rz * 512 - MARG
    if A.get('show') is not None:        # Baumgarten: feste Baumliste statt Zufallsverteilung (Testwelt der Elementbibliothek)
        for t_x, t_z, sp, vi in A['show']:
            if X0 - 11 <= t_x < X0 + 16 + 11 and Z0 - 11 <= t_z < Z0 + 16 + 11:
                s_ = int(A['S'][t_z - oz, t_x - ox])
                stamp(ids, TEMPL[sp][vi], t_x, t_z, s_, X0, Z0)
                if X0 <= t_x < X0 + 16 and Z0 <= t_z < Z0 + 16: ids[s_ - MIN_Y, t_z - Z0, t_x - X0] = DIRT
        return
    tx, tz = anchors(X0, Z0, 5, 11, 41)
    ax, az = tx - ox, tz - oz
    s_a = A['S'][az, ax]; c_a = A['cls'][az, ax]
    soil = A['soil']
    ok = GRASSDECK[c_a] & soil[az, ax] & (A['wl'][az, ax] <= s_a) & (A['slope'][az, ax] < 35) & (s_a <= TLINE[c_a])
    gv = vnoise(tx, tz, 140, 27)
    pr = np.where(c_a == 27, 0.004 + 0.20 * (gv > 0.2), TP[c_a])
    pr = np.where(c_a == 24, 0.03 + 0.18 * (vnoise(tx, tz, 60, 28) > 0.45), pr)
    ok &= H01(tx, tz, 42) < pr
    ok &= A['wdist'][az, ax] >= 4          # Abstand zum Wasser: keine Staemme oder Wurzeln im Fluss oder am Ufer
    if A.get('clear') is not None: ok &= ~A['clear'][az, ax]      # Ort-Paket: keine Zufallsbaeume auf Ortsflaechen (ganze Baeume, keine abgeschnittenen)
    if ok.any():
        for t_x, t_z, s_, c_ in zip(tx[ok], tz[ok], s_a[ok], c_a[ok]):
            sp = SPECIES[int(np.searchsorted(SPW[c_], H01(t_x, t_z, 43), side='right').clip(0, len(SPECIES) - 1))]
            wn_ = A['wnear'][t_z - oz, t_x - ox]
            if wn_ > -900 and abs(s_ - wn_) <= 4 and sp in ('oak', 'beech', 'birch', 'ancient') and H01(t_x, t_z, 45) < 0.45: sp = 'willow'
            elif c_ == 18 and H01(t_x, t_z, 46) < 0.06: sp = 'dead'   # Totholz nur im Duesterwald: sonst wirken kahle Eichenstaemme wie abgeschnittene Kronen
            vs = TEMPL[sp]
            T_ = vs[int(H01(t_x, t_z, 44) * len(vs))]
            if not stammfuss_ok(A, T_, t_x, t_z, ox, oz): continue
            stamp(ids, T_, t_x, t_z, s_, X0, Z0)
            if X0 <= t_x < X0 + 16 and Z0 <= t_z < Z0 + 16: ids[s_ - MIN_Y, t_z - Z0, t_x - X0] = DIRT
    # Mallorn (grosse Kronen, Raster 18x18)
    tx, tz = anchors(X0, Z0, 18, 11, 51)
    ax, az = tx - ox, tz - oz
    s_a = A['S'][az, ax]; c_a = A['cls'][az, ax]
    ok = (MP[c_a] > 0) & GRASSDECK[c_a] & soil[az, ax] & (A['wl'][az, ax] <= s_a) & (A['slope'][az, ax] < 30) & (H01(tx, tz, 52) < MP[c_a])
    ok &= A['wdist'][az, ax] >= 4          # Abstand zum Wasser: keine Staemme oder Wurzeln im Fluss oder am Ufer
    if A.get('clear') is not None: ok &= ~A['clear'][az, ax]
    for t_x, t_z, s_ in zip(tx[ok], tz[ok], s_a[ok]):
        vs = TEMPL['mallorn']
        stamp(ids, vs[int(H01(t_x, t_z, 53) * len(vs))], t_x, t_z, s_, X0, Z0)
        if X0 <= t_x < X0 + 16 and Z0 <= t_z < Z0 + 16: ids[s_ - MIN_Y, t_z - Z0, t_x - X0] = DIRT

_PAL = {}
def pal_entry(i):
    e = _PAL.get(i)
    if e is None:
        nm = NAMES[i]
        if '[' in nm:
            base, pr = nm[:-1].split('[')
            props = dict(p.split('=') for p in pr.split(','))
            e = t_str('Name', base) + t_comp('Properties', b''.join(t_str(k, v) for k, v in sorted(props.items())))
        else:
            e = t_str('Name', nm)
        _PAL[i] = e
    return e

def surface(A, sl):
    """Deck- und Fuellblock der Oberflaeche fuer den Ausschnitt sl; gemeinsam fuer Chunks und Baumplatzierung."""
    S = A['S'][sl]; cls = A['cls'][sl]; wl = A['wl'][sl]; slope = A['slope'][sl]
    bx = A['bx'][sl]; bz = A['bz'][sl]
    under = wl > S
    deck = np.where(under, UWDECK[cls], DECK[cls]).astype(np.int16)
    fill = FILL[cls].astype(np.int16)
    gd = GRASSDECK[cls]
    rf = A['rf'][sl]; sf = A['sf'][sl]
    nz = 0.6 * (0.5 + 0.5 * vnoise(bx, bz, 7, 17)) + 0.4 * H01(np.floor(bx), np.floor(bz), 61)
    # Ufer: Sand am Wasser
    bank = ((A['fr'][sl] > A['tb'][sl] * 0.7) | (A['fb'][sl] > 0.15) | (A['lk'][sl] > 0.25)) & ~under & (cls != 0) & (np.abs(S - A['wnear'][sl]) <= 2)
    steep = (slope > np.where(gd, 52, 36)) & ~under
    pick = vnoise(bx, bz, 3.1, 11)
    rock = np.where(vnoise(bx, bz, 23, 11) > 0.45, ANDES, STONE).astype(np.int16)
    morrock = np.where(pick > 0.2, BASALT, BLACKST).astype(np.int16)
    steep_block = np.where(np.isin(cls, list(MORDOR)), morrock, rock)
    deck = np.where(steep, steep_block, deck)
    fill = np.where(steep, steep_block, fill)
    # weiche Uebergaenge Gras <-> Fels <-> Schnee: Flecken statt harter Klassengrenze
    p_rock = np.clip((rf - 0.12) / 0.40, 0, 1)
    to_rock = gd & ~under & ~steep & (nz < p_rock)
    deck = np.where(to_rock, rock, deck); fill = np.where(to_rock, STONE, fill)
    p_grass = np.clip((0.85 - rf) / 0.40, 0, 1)
    to_grass = (cls == 12) & ~under & (slope < 38) & (nz < p_grass) & (rf < 0.85)
    deck = np.where(to_grass, GRASS_B, deck); fill = np.where(to_grass, DIRT, fill)
    to_snow = (cls == 12) & ~under & ~to_grass & (sf + (nz - 0.5) * 0.5 > 0.5)
    to_stone = (cls == 11) & (sf + (nz - 0.5) * 0.5 < 0.35)
    deck = np.where(to_snow, SNOW_B, np.where(to_stone, rock, deck))
    fill = np.where(to_stone, STONE, fill)
    deck = np.where(bank & (deck != STONE) & (cls != 11) & (cls != 12) & ~np.isin(cls, list(MORDOR)), SAND_ID, deck)
    fill = np.where(bank & (deck == SAND_ID), SANDST, fill)
    # Felsflaechen abwechslungsreich: Andesit, Tuff, Kies in Flecken
    rk = (deck == STONE) & ~under
    rm = rock
    deck = np.where(rk, rm, deck)
    return deck, fill, under

def _iarr(n, v): return b'\x0b' + _s(n) + struct.pack('>i', len(v)) + b''.join(struct.pack('>i', k) for k in v)

def _be_typ(b):
    """Blockname (mit oder ohne Zustand) -> Blockentity-Id oder None."""
    n = b.split('[')[0]
    if n in ('campfire', 'soul_campfire'): return 'campfire'
    if n in ('chest', 'trapped_chest'): return n
    if n in ('barrel', 'furnace', 'smoker', 'blast_furnace', 'lectern', 'brewing_stand', 'bell', 'jukebox', 'hopper', 'dispenser', 'dropper', 'ender_chest', 'enchanting_table'): return n
    if n.endswith('_bed'): return 'bed'
    if n.endswith('_banner'): return 'banner'
    if n in ('beehive', 'bee_nest'): return 'beehive'
    return None


def _block_entities(schilder, camps=()):
    """Schilder und weitere Blockentities. camps: (x, y, z, blockname). Ohne Eintrag werden Truhen, Betten, Banner,
    Glocken und Lagerfeuer erst beim ersten Ansehen/Anklicken sichtbar bzw. aktiv."""
    if not schilder and not camps: return t_list_empty('block_entities')
    bodies = []
    for (wx, wy, wz, bn) in camps:
        k = _be_typ(bn)
        pos = t_int('x', wx) + t_int('y', wy) + t_int('z', wz)
        if k == 'campfire':
            bodies.append(t_str('id', 'minecraft:campfire') + pos + t_list_empty('Items') +
                          _iarr('CookingTimes', [0, 0, 0, 0]) + _iarr('CookingTotalTimes', [0, 0, 0, 0]))
        elif k in ('chest', 'trapped_chest', 'barrel', 'hopper', 'dispenser', 'dropper'):
            bodies.append(t_str('id', 'minecraft:' + k) + pos + t_list_empty('Items'))
        elif k in ('furnace', 'smoker', 'blast_furnace'):
            bodies.append(t_str('id', 'minecraft:' + k) + pos + t_list_empty('Items') + t_short('lit_time_remaining', 0) +
                          t_short('cooking_time_spent', 0) + t_short('cooking_total_time', 0) + t_short('lit_total_time', 0))
        elif k == 'brewing_stand':
            bodies.append(t_str('id', 'minecraft:brewing_stand') + pos + t_list_empty('Items') + t_short('BrewTime', 0) + t_byte('Fuel', 0))
        elif k in ('lectern', 'bell', 'jukebox', 'ender_chest', 'enchanting_table', 'bed', 'banner'):
            bodies.append(t_str('id', 'minecraft:' + k) + pos)
        elif k == 'beehive':
            bodies.append(t_str('id', 'minecraft:beehive') + pos + t_list_empty('bees'))
    for (wx, wy, wz, zl) in schilder:
        zl = list(zl)[:4]; zl += [''] * (4 - len(zl))
        msgs = [json.dumps(t, ensure_ascii=False) for t in zl]
        front = t_str('color', 'black') + t_byte('has_glowing_text', 0) + t_list_str('messages', msgs)
        back = t_str('color', 'black') + t_byte('has_glowing_text', 0) + t_list_str('messages', [json.dumps('')] * 4)
        bodies.append(t_str('id', 'minecraft:sign') + t_int('x', wx) + t_int('y', wy) + t_int('z', wz) + t_byte('is_waxed', 1) +
                      t_comp('front_text', front) + t_comp('back_text', back))
    return t_list_comp('block_entities', bodies)

def build_chunk(A, cx, cz, rx, rz, now):
    """Chunk (cx,cz) = Index 0..31 in der Region. Gibt komprimierte NBT-Bytes zurueck."""
    x0, z0 = cx * 16 + MARG, cz * 16 + MARG
    sl = (slice(z0, z0 + 16), slice(x0, x0 + 16))
    S = A['S'][sl]; cls = A['cls'][sl]; wl = A['wl'][sl]; lava = A['lava'][sl]; slope = A['slope'][sl]
    bx = A['bx'][sl]; bz = A['bz'][sl]
    y = (np.arange(MIN_Y, MIN_Y + 384))[:, None, None]
    S3 = S[None]
    solid = y <= S3
    dep = S3 - y
    # Gestein: Tiefenschiefer unter dem Uebergang bei Y ~0 bis 8
    dsl = (4 + 5 * vnoise(bx, bz, 24, 7)).astype(np.int32)
    ids = np.where(solid, np.where(y < dsl[None], DEEP, STONE), AIR).astype(np.int16)
    bed = (y == MIN_Y) | ((y < MIN_Y + 5) & (vnoise(bx[None], bz[None] + y * 7, 1.3, 9) > (y - MIN_Y) * 0.5 - 1.0))
    ids = np.where(solid & bed, BEDROCK, ids)
    # Oberflaeche: Gras, 3 bis 4 Bloecke Erde, dann Stein
    deck, fill, under = surface(A, sl)
    fd = 3 + (vnoise(bx, bz, 11, 12) > 0.1).astype(np.int32)
    mid = (dep >= 1) & (dep <= fd[None]) & solid & (y > MIN_Y + 8)
    ids = np.where(mid, fill[None], ids)
    ids = np.where((dep == 0) & solid, deck[None], ids)
    # Lava am Vulkan
    lv = lava & ~under
    ids = np.where(lv[None] & solid & (dep <= 1), LAVA_B, ids)
    ids = np.where(lv[None] & solid & (dep >= 2) & (dep <= 3), MAGMA, ids)
    # Wasser
    ids = np.where((~solid) & (y <= wl[None]), WATER, ids)
    # Fliessendes Wasser: oberster Block je Fluss/Bachspalte, Wasserfaelle als fallende Saeulen
    lv_c = A['wlev'][sl]
    zi, xi = np.nonzero((lv_c > 0) & (wl > S))
    if len(zi): ids[wl[zi, xi] - MIN_Y, zi, xi] = np.array(FLOW)[lv_c[zi, xi]]
    ft = A['ft'][sl]
    fm = ft > np.maximum(wl, S)
    if fm.any():
        fz, fx = np.nonzero(fm)
        for z_, x_ in zip(fz, fx):
            y0, y1 = max(wl[z_, x_], S[z_, x_]) + 1 - MIN_Y, ft[z_, x_] - MIN_Y
            ids[y0:y1 + 1, z_, x_] = FLOW[8]
            ids[y1, z_, x_] = FLOW[1]
    # Bewuchs
    vegetation(ids, A, S, cls, wl, slope, bx, bz, cx, cz, rx, rz, (deck == GRASS_B) | (deck == PODZOL_B))
    # Elemente aus der Bibliothek (ueberschreiben alles, auch mit Luft) und Schilder
    schilder = []; camps = []
    ec = A.get('elem_chunks')
    if ec:
        X0c = (rx * 32 + cx) * 16; Z0c = (rz * 32 + cz) * 16
        bl, sch = ec.get((rx * 32 + cx, rz * 32 + cz), ((), ()))
        for (wx, wy, wz, b) in bl:
            if MIN_Y <= wy < MIN_Y + 384:
                ids[wy - MIN_Y, wz - Z0c, wx - X0c] = bid(b)
                if _be_typ(b): camps.append((wx, wy, wz, b))
        schilder = list(sch)
    _masks()
    _bodenpflanzen_pruefen(ids)
    # Hoehenkarten
    nonair = ids != AIR
    blocking = nonair & ~PLANTM[ids]
    def topof(m):
        return np.where(m.any(0), 384 - np.argmax(m[::-1], axis=0), 0)
    hmap = lambda a: pack(a.reshape(-1).astype(np.uint64), 9)
    heightmaps = (t_larr('MOTION_BLOCKING', hmap(topof(blocking))) + t_larr('WORLD_SURFACE', hmap(topof(nonair))) +
                  t_larr('OCEAN_FLOOR', hmap(topof(blocking & ~FLUIDM[ids]))) +
                  t_larr('MOTION_BLOCKING_NO_LEAVES', hmap(topof(blocking & ~LEAFM[ids]))))
    bio = A['bio'][sl][2::4, 2::4]                              # 4 x 4
    sections = []
    for sy in range(N_SEC):
        sub = ids[sy * 16:(sy + 1) * 16]
        u, inv = np.unique(sub, return_inverse=True)
        bs = t_list_comp('palette', [pal_entry(int(b)) for b in u])
        if len(u) > 1:
            bits = max(4, int(len(u) - 1).bit_length())
            bs += t_larr('data', pack(inv.reshape(-1).astype(np.uint64), bits))
        bn = bio[None].repeat(4, axis=0)
        ub, invb = np.unique(bn, return_inverse=True)
        bp = t_list_str('palette', [BIOMES[int(b)] for b in ub])
        if len(ub) > 1:
            bp += t_larr('data', pack(invb.reshape(-1).astype(np.uint64), max(1, int(len(ub) - 1).bit_length())))
        sections.append(t_byte('Y', sy - 4) + t_comp('block_states', bs) + t_comp('biomes', bp))
    body = (t_int('DataVersion', DATA_VERSION) + t_int('xPos', rx * 32 + cx) + t_int('zPos', rz * 32 + cz) + t_int('yPos', -4) +
            t_str('Status', 'minecraft:full') + t_long('LastUpdate', 0) + t_long('InhabitedTime', 0) + t_byte('isLightOn', 0) +
            t_list_comp('sections', sections) + t_comp('Heightmaps', heightmaps) + _block_entities(schilder, camps) +
            t_comp('structures', t_comp('References', b'') + t_comp('starts', b'')) +
            t_list_empty('fluid_ticks') + t_list_empty('block_ticks'))
    nbt = b'\x0a' + _s('') + body + b'\x00'
    return zlib.compress(nbt, 6)

def write_region(path, chunks):
    """chunks: dict (cx,cz) -> komprimierte NBT-Bytes."""
    header = bytearray(8192); body = bytearray(); sector = 2
    now = int(time.time())
    for (cx, cz), data in chunks.items():
        rec = struct.pack('>iB', len(data) + 1, 2) + data
        n = -(-len(rec) // 4096)
        rec += b'\x00' * (n * 4096 - len(rec))
        idx = cx + cz * 32
        header[idx * 4:idx * 4 + 4] = struct.pack('>I', (sector << 8) | n)
        header[4096 + idx * 4:4096 + idx * 4 + 4] = struct.pack('>I', now)
        body += rec; sector += n
    with open(path, 'wb') as f:
        f.write(header); f.write(body)

def main():
    rx0, rz0, rx1, rz1 = (int(a) for a in sys.argv[1:5])
    outdir = sys.argv[5] if len(sys.argv) > 5 else os.path.join(HERE, 'welt', 'region')
    os.makedirs(outdir, exist_ok=True)
    for rz in range(rz0, rz1 + 1):
        for rx in range(rx0, rx1 + 1):
            t1 = time.time()
            A = region_arrays(rx, rz)
            t2 = time.time()
            chunks = {(cx, cz): build_chunk(A, cx, cz, rx, rz, 0) for cz in range(32) for cx in range(32)}
            p = os.path.join(outdir, 'r.%d.%d.mca' % (rx, rz))
            write_region(p, chunks)
            print('r.%d.%d.mca: %.1f MB, Raster %.1f s, Chunks %.1f s (%.0f ms je Chunk)' % (rx, rz, os.path.getsize(p) / 1e6, t2 - t1, time.time() - t2, (time.time() - t2) / 1024 * 1000), flush=True)
    json.dump({'bloecke': NAMES, 'biome': BIOMES}, open(os.path.join(os.path.dirname(outdir), 'paletten.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
