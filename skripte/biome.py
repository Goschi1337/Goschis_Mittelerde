#!/usr/bin/env python3
"""
Mittelerde-Welt, Phase 4: Biom- und Oberflaechenkarte (v6: Rahmen 55 x 40, Savanne, Dschungel, Rhun-Osten).

Eingabe (aus hoehenmodell.py, Ordner out/): hoehe_v6.npy, masken_v6.npz, regionen_v6.npz
Ausgabe (Ordner biom/):
  biom_v6.npy            uint8, Klassen-Nummer je Pixel (siehe biom_klassen.json)
  biom_v6.png            Farbkarte
  biom_klassen.json      Klasse -> Vanilla-Biom, Deckblock, Fuellblock, Bewuchs
  biom_code.png          Klassen-Nummer im roten Kanal, halbe Aufloesung (Web-Vorschau)
  biom_vorschau.jpg      Farbkarte fuer die Web-Vorschau
Raster wie das Hoehenmodell: 60 Pixel je 1.000 Bloecke.
"""
import json, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

R = 60
HERE = os.path.dirname(os.path.abspath(__file__))
OUT, BIO = os.path.join(HERE, 'out'), os.path.join(HERE, 'biom')
os.makedirs(BIO, exist_ok=True)
h = np.load(os.path.join(OUT, 'hoehe_v6.npy'))
m = np.load(os.path.join(OUT, 'masken_v6.npz'))
g = np.load(os.path.join(OUT, 'regionen_v6.npz'))
reg = {k: g[k].astype(np.float32) / 255 for k in g.files}
land, see, fluss, bach, sumpf, lava = (m[k] for k in ('land', 'see', 'fluss', 'bach', 'sumpf', 'lava'))
H, W = h.shape
yy = (np.arange(H)[:, None] + 0.5) / R * np.ones((1, W))
xx = (np.arange(W)[None, :] + 0.5) / R * np.ones((H, 1))
BPP = 1000.0 / R
gy, gx = np.gradient(h, BPP)
slope = np.degrees(np.arctan(np.hypot(gx, gy)))
d_in = ndi.distance_transform_edt(land) * BPP
d_out = ndi.distance_transform_edt(~land) * BPP

# ---- Gebietsgrenzen verwackeln: die Regionsmasken stammen aus geraden Polygonen der Karte
H5, W5 = 1800, 3000   # Rahmen der freigegebenen Karte v5 (oben links im v6-Rahmen)
_DIST = np.hypot(np.maximum(np.arange(W)[None, :] - (W5 - 1), 0), np.maximum(np.arange(H)[:, None] - (H5 - 1), 0)).astype(np.float32)
def _noise(sig, seed):
    # Im v5-Rahmen ist das Rauschen genau das von v5 (gleicher Startwert, gleiche Form, auch der Randeffekt des Filters).
    # Ausserhalb gilt eigenes Rauschen, das ueber den Abstand zur v5-Kante (Abklingen ueber 1,5 sigma) stetig anschliesst.
    f = max(1, int(sig // 4))
    s5 = (-(-H5 // f), -(-W5 // f)); s6 = (-(-H // f), -(-W // f))
    w5 = np.random.RandomState(seed).standard_normal(s5).astype(np.float32)
    w = np.random.RandomState(seed + 7919).standard_normal(s6).astype(np.float32)
    w[:s5[0], :s5[1]] = w5
    n5 = ndi.zoom(ndi.gaussian_filter(w5, sig / f), f, order=1)[:H5, :W5]
    sd = n5.std() * 2.0
    n5 = n5 / sd
    n6 = ndi.zoom(ndi.gaussian_filter(w, sig / f), f, order=1)[:H, :W] / sd
    delta = np.pad(n5 - n6[:H5, :W5], ((0, H - H5), (0, W - W5)), mode='edge')
    out = n6 + delta * np.exp(-_DIST / (1.5 * sig))
    out[:H5, :W5] = n5
    return out
dxw = 30 * _noise(60, 11) + 8 * _noise(14, 12)
dyw = 30 * _noise(60, 13) + 8 * _noise(14, 14)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def warp(a):
    return ndi.map_coordinates(a, [YY + dyw, XX + dxw], order=1, mode='nearest')
reg = {k_: warp(v_) for k_, v_ in reg.items()}
yy = warp(yy.astype(np.float32)); xx = warp(xx.astype(np.float32))

# ---- Klassen: Nummer -> (Name, Vanilla-Biom, Farbe, Deckblock, Fuellblock, Bewuchs)
K = {}
def k(i, name, biome, col, top, fill, veg):
    K[i] = dict(name=name, biom=biome, farbe=col, deck=top, fuell=fill, bewuchs=veg)
k(0, 'Tiefsee', 'minecraft:deep_ocean', '#0e2a4d', 'gravel', 'stone', 'Seegras selten, Kelp fehlt')
k(1, 'Meer', 'minecraft:ocean', '#2b6a9c', 'sand', 'sandstone', 'Seegras, Kelp in Buchten')
k(2, 'Eismeer', 'minecraft:frozen_ocean', '#9fc3d6', 'packed_ice', 'stone', 'Eisschollen, Eisberge')
k(3, 'Küstengewässer kalt', 'minecraft:cold_ocean', '#3f7fa8', 'gravel', 'stone', 'Seegras, Kelp')
k(4, 'Strand', 'minecraft:beach', '#e8dca8', 'sand', 'sandstone', 'keiner')
k(5, 'Schneestrand', 'minecraft:snowy_beach', '#f0f6f8', 'snow_block', 'sand', 'keiner')
k(6, 'Felsküste', 'minecraft:stony_shore', '#8a8f94', 'stone', 'stone', 'keiner')
k(7, 'Fluss', 'minecraft:river', '#4f8fb5', 'sand', 'clay', 'Schilf, Seerosen')
k(8, 'Eisfluss', 'minecraft:frozen_river', '#b7d4e0', 'ice', 'gravel', 'keiner')
k(9, 'Forodwaith (Eiswüste)', 'minecraft:snowy_plains', '#eaf1f4', 'snow_block', 'dirt', 'kein Baum, Eiszapfen vereinzelt')
k(10, 'Nordland (Angmar, Forochel)', 'minecraft:snowy_taiga', '#c9d8d6', 'podzol', 'dirt', 'Fichten, Schneedecke')
k(11, 'Schneegipfel', 'minecraft:frozen_peaks', '#f4f4f6', 'snow_block', 'stone', 'keiner')
k(12, 'Felsgipfel', 'minecraft:stony_peaks', '#9a928a', 'stone', 'stone', 'keiner, Geröllhalden')
k(13, 'Hochland und Hügel', 'minecraft:windswept_hills', '#a8a78a', 'grass_block', 'stone', 'wenig Bäume, Farn, Heidekraut')
k(14, 'Mordor, Aschegebirge', 'minecraft:badlands', '#4a3e38', 'blackstone', 'basalt', 'tote Sträucher, kein Gras')
k(15, 'Gorgoroth, Aschewüste', 'minecraft:badlands', '#2f2724', 'gray_concrete_powder', 'blackstone', 'keiner, Magmablöcke am Vulkan')
k(16, 'Dagorlad, Ödland', 'minecraft:savanna', '#a89b78', 'coarse_dirt', 'dirt', 'tote Sträucher, trockenes Gras')
k(17, 'Sumpf, Moor', 'minecraft:swamp', '#6f8559', 'mud', 'clay', 'Schilf, Seerosen, tote Bäume')
k(18, 'Düsterwald', 'minecraft:dark_forest', '#2f5a3a', 'podzol', 'dirt', 'dunkle Eichen, Pilze, Spinnweben')
k(19, 'Fangorn', 'minecraft:forest', '#3b6e3f', 'grass_block', 'dirt', 'uralte Eichen und Buchen, Farn, dicht')
k(20, 'Lothlórien (Mallorn)', 'minecraft:birch_forest', '#c9b24a', 'grass_block', 'dirt', 'Mallorn-Bäume, Elanor-Blumen')
k(21, 'Alter Wald', 'minecraft:forest', '#365f3a', 'grass_block', 'dirt', 'knorrige Eichen, Moos, Nebel')
k(22, 'Ithilien', 'minecraft:flower_forest', '#7aa85a', 'grass_block', 'dirt', 'Zypressen, Kräuter, Blumen')
k(23, 'Wald', 'minecraft:forest', '#4a7f47', 'grass_block', 'dirt', 'Eichen, Birken')
k(24, 'Auenland', 'minecraft:plains', '#8cc85a', 'grass_block', 'dirt', 'Obstbäume, Hecken, Blumen')
k(25, 'Rohan, Grasmeer', 'minecraft:plains', '#a9d070', 'grass_block', 'dirt', 'hohes Gras, einzelne Bäume')
k(26, 'Gondor', 'minecraft:meadow', '#b9d48a', 'grass_block', 'dirt', 'Zypressen und Olivenhaine, Weinberge')
k(27, 'Grasland (Eriador, Enedwaith, Wilderland)', 'minecraft:plains', '#9fbc6c', 'grass_block', 'dirt', 'Haine, Hecken')
k(28, 'Rhûn, Steppe', 'minecraft:savanna', '#cdbf86', 'grass_block', 'coarse_dirt', 'trockenes Gras, wenig Bäume')
k(29, 'Harad, Wüste', 'minecraft:desert', '#e3c47f', 'sand', 'sandstone', 'Kakteen, tote Sträucher')
k(30, 'Harad, Savanne', 'minecraft:savanna', '#c9b36a', 'grass_block', 'coarse_dirt', 'Schirmakazien-ähnliche Bäume, trockenes Gras')
k(31, 'Khand', 'minecraft:badlands', '#b9764a', 'red_sand', 'terracotta', 'tote Sträucher')
k(32, 'Aman, Eressëa', 'minecraft:meadow', '#d8e4a8', 'grass_block', 'dirt', 'weiße und goldene Blumen, Mallorn')
k(33, 'Númenor', 'minecraft:flower_forest', '#a9d89a', 'grass_block', 'dirt', 'Blumen, Obstbäume, Zypressen')
k(34, 'Eis und Felsstrand Aman', 'minecraft:stony_shore', '#a8aaa8', 'stone', 'stone', 'keiner')
k(35, 'Harad, Dschungel', 'minecraft:jungle', '#2e6b3a', 'grass_block', 'dirt', 'Urwaldriesen, Lianen, Farn, dichtes Unterholz')

c = np.zeros((H, W), np.uint8)

# ---- Land: Grundklasse
c[land] = 27                                         # Nordwest-Gras
c[land & (reg['gondor'] > .5)] = 26
c[land & (reg['rohan'] > .5)] = 25
c[land & (reg['shire'] > .5)] = 24
c[land & (reg['rhun'] > .5)] = 28
harad = reg['harad'] > .5
sav = reg['savanne'] > .5
dsc = reg['dschungel'] > .5
c[land & harad & (yy > 28.4)] = 29
c[land & harad & (yy <= 28.4)] = 30
c[land & sav] = 30
c[land & dsc] = 35
# Weiche Baender statt gerader Streifen (nur ausserhalb des freigegebenen v5-Bereichs):
# Die Grenzen Savanne / Wueste / Savanne / Dschungel laufen ueber eine verwackelte Breitenkoordinate,
# dazu kommt feines Rauschen fuer fleckige Uebergangszonen. Nahe am v5-Bereich klingt das Verwackeln aus.
_tr = np.zeros((H, W), bool); _tr[:1700, :2930] = True
_dtr = ndi.distance_transform_edt(~_tr).astype(np.float32)
_fd = np.clip(_dtr / 150.0, 0, 1); _fd = _fd * _fd * (3 - 2 * _fd)
_t = yy + _fd * (1.5 * _noise(260, 31) + 0.8 * _noise(90, 32) + 0.4 * _noise(40, 35)) + _fd * 0.45 * _noise(14, 33)
_np = _noise(70, 34) * _fd
_u = land & (harad | sav | dsc | ((yy > 28.4) & (c == 27) & (_t > 28.4)))   # auch Randstreifen ausserhalb der Polygone
_k = np.full((H, W), 30, np.uint8)
_k[_t > 28.4] = 29
_k[_t > 31.5] = 30
_k[_t > 34.9] = 35
_k[(_k == 30) & (_t > 31.5) & (_np > .5)] = 29           # Wuestenflecken in der Savanne
_k[(_k == 29) & (_np < -.5)] = 30                         # Savannenflecken in der Wueste
_k[(_k == 35) & (_t < 35.6) & (_np > .45)] = 30            # Lichtungen am Dschungelrand
c[_u] = _k[_u]
c[land & (reg['ice'] > .5)] = 9
thr = 5.4 + 1.0 * _noise(90, 21)                     # Kaltgrenze, unregelmaessig
c[land & (yy < thr) & (xx > 13) & (reg['ice'] <= .5)] = 10
# Kuesten- und Sondergebiete aus den Flaechen (Reihenfolge wie in karte_daten.json: areas)
A = json.load(open(os.path.join(HERE, 'karte_daten.json'), encoding='utf-8'))['areas']
for i, a in enumerate(A):
    mk = land & (reg['area%d' % i] > .5)
    n = a['n']
    if n in ('Dunland', 'Hollin', 'Hügelgräber', 'Emyn Arnen', 'Schlimmheide'):
        c[mk] = 13 if n != 'Schlimmheide' else 27
    elif n == 'Khand':
        c[mk] = 31
    elif n == 'Núrn':
        c[mk] = 28
    elif n in ('Rhûn-Hügelland', 'Ostlinge-Steppe'):
        c[mk] = 28
    elif n == 'Savannenhügel':
        c[mk] = 30
    elif n in ('Lossarnach', 'Lebennin', 'Pelennor', 'Anfalas'):
        c[mk] = 26
    elif n == 'Harondor':
        c[mk] = 30
c[land & (reg['emyn'] > .5)] = 13
c[land & (reg['brown'] > .5) & (c == 27)] = 16
c[land & (reg['dagorlad'] > .5)] = 16
# Waelder
wald_klasse = {0: 18, 1: 19, 2: 20, 3: 21, 4: 23, 5: 23, 6: 23, 7: 23, 8: 22, 9: 23, 10: 23}
for i, kl in wald_klasse.items():
    c[land & (reg['wald%d' % i] > .5)] = kl
# Aman, Eressea, Numenor, Himling
aman = land & (xx < 8.55)
c[aman] = 32
c[aman & (yy > 22.2)] = 33
# Mordor (Wall, Ebene, Vulkan)
c[land & (reg['mordor'] > .35)] = 14
c[land & (reg['gorgoroth'] > .35)] = 15
c[land & lava] = 15
# Gebirge nach Hoehe und Gelaende (nicht in Mordor)
mord = (c == 14) | (c == 15)
hoch = land & ~mord
c[hoch & (h >= 150) & (slope > 11) & ~aman] = 13
c[hoch & (h >= 200) & (slope > 14)] = 12
c[hoch & (h >= 252) & (reg['mordor'] < .02)] = 11
c[hoch & (h >= 215) & (slope > 28)] = 12
# Aman: Pelori mit Schnee
c[aman & (h >= 230)] = 11
# Moore
c[land & sumpf] = 17
c[land & (reg['marsh'] > .55) & (h < 80)] = 17
# Kueste
strand = land & (d_in < 130) & (h < 67) & (slope < 12) & ~mord
c[strand] = 4
c[strand & (yy < 4.2)] = 5
fels = land & (d_in < 200) & (slope >= 14) & (h < 120) & ~mord
c[fels] = 6
# Gewaesser auf Land
c[land & (see | fluss | bach)] = 7
c[land & (see | fluss | bach) & (yy < 3.2)] = 8
# Meer
see_m = ~land
c[see_m] = 1
c[see_m & (h < 22)] = 0
c[see_m & (yy < 2.6)] = 2
c[see_m & (yy >= 2.6) & (yy < 5.5) & (h >= 22)] = 3
c[see_m & (yy >= 2.6) & (yy < 5.5) & (h < 22)] = 0

# ---- Verbinden mit der freigegebenen Biomkarte v5: im v5-Bereich (Zeilen < 1700, Spalten < 2930) bleibt sie unveraendert
c5 = np.load(os.path.join(BIO, 'biom_v5.npy'))
_t = np.zeros((H, W), bool); _t[:1700, :2930] = True
c = np.where(_t, np.pad(c5, ((0, H - c5.shape[0]), (0, W - c5.shape[1]))), c).astype(np.uint8)
# ---- Kanon vor Karte: Edoras liegt in offenem Grasland (Folde), dort kein Wald
_e = (slice(int(18500 / BPP), int(20900 / BPP)), slice(int(33600 / BPP), int(37400 / BPP)))
c[_e] = np.where(c[_e] == 23, 25, c[_e])
np.save(os.path.join(BIO, 'biom_v6.npy'), c)
json.dump({str(i): v for i, v in K.items()}, open(os.path.join(BIO, 'biom_klassen.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
pal = np.zeros((256, 3), np.uint8)
for i, v in K.items():
    pal[i] = [int(v['farbe'][j:j + 2], 16) for j in (1, 3, 5)]
img = pal[c]
# Schummerung fuer Lesbarkeit
az, alt = np.radians(315), np.radians(42)
sl = np.arctan(np.hypot(gx * 2, gy * 2)); asp = np.arctan2(-gx * 2, gy * 2)
sh = np.clip(np.sin(alt) * np.cos(sl) + np.cos(alt) * np.sin(sl) * np.cos(az - asp), 0, 1)
shaded = np.clip(img.astype(np.float32) * (0.72 + 0.5 * sh[..., None]), 0, 255).astype(np.uint8)
Image.fromarray(img).save(os.path.join(BIO, 'biom_v6.png'))
Image.fromarray(shaded).resize((1500, 1000), Image.LANCZOS).save(os.path.join(BIO, 'biom_vorschau.jpg'), quality=90)
code = np.zeros((H // 2, W // 2, 3), np.uint8); code[..., 0] = c[::2, ::2]
Image.fromarray(code).save(os.path.join(BIO, 'biom_code.png'))
tot = H * W
print('Klassenanteile (Prozent der Gesamtflaeche):')
for i in sorted(K):
    n = int((c == i).sum())
    if n: print('%2d %-34s %5.2f' % (i, K[i]['name'], 100 * n / tot))
