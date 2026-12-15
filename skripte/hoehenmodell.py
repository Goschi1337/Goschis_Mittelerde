#!/usr/bin/env python3
"""
Mittelerde-Welt, Schritt 3: Hoehenmodell Version 6 (Rahmen 55 x 40, Rhun und Harad angehaengt). Das Ergebnis wird im Skript selbst mit der freigegebenen Fassung v5 verbunden (siehe Abschnitt Verbinden).

Liest karte_daten.json (aus dem freigegebenen Kartenentwurf) und erzeugt:
  out/hoehe_v6.npy       Hoehe als float32, Y-Werte (Meeresspiegel = 63)
  out/hoehe_v6.png       16-Bit-Graustufen, Wert = (Y + 64) * 100
  out/masken_v6.npz      land, see, fluss, lava
  out/relief_v6.png      Reliefkarte (Schummerung + Hoehenfarben)
  out/hoehe_code.png     8-Bit-Codierung fuer die Web-Vorschau (R = Hoch-, G = Tiefbyte)

Raster: 60 Pixel pro 1.000 Bloecke, also 1 Pixel = 16,7 Bloecke (2700 x 1800 Pixel).
Koordinaten der Karte: x nach Osten, y nach Sueden, Einheit 1.000 Bloecke, Ursprung oben links.
"""
import json, math, os, sys, time
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

R = 60                      # Pixel pro 1.000 Bloecke
K = R / 30.0
W, H = 55 * R, 40 * R                 # Entwurfsrahmen 55 x 40 (Endrahmen 60 x 40 nach dem Westmeer-Einschub)
EXTW, EXTH = 10 * R, 10 * R          # Streifen im Osten und Sueden, die zum freigegebenen Rahmen 45 x 30 hinzukommen
BPP = 1000.0 / R            # Bloecke pro Pixel
SEA = 63
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
D = json.load(open(os.path.join(HERE, 'karte_daten.json'), encoding='utf-8'))
t0 = time.time()


def log(*a):
    print('[%5.1fs]' % (time.time() - t0), *a, flush=True)


# ---------------------------------------------------------------- Geometrie
def cr(p, closed=False, steps=10):
    """Catmull-Rom wie in der Kartenvorschau, als dichte Punktliste."""
    n = len(p)
    def P(i):
        return p[i % n] if closed else p[max(0, min(n - 1, i))]
    out = []
    last = n if closed else n - 1
    for i in range(last):
        a, b, c, e = P(i - 1), P(i), P(i + 1), P(i + 2)
        for s in range(steps):
            t = s / steps
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * b[k]) + (-a[k] + c[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t2 + (-a[k] + 3 * b[k] - 3 * c[k] + e[k]) * t3) for k in (0, 1)))
    out.append(tuple(p[0] if closed else p[-1]))
    return out


def poly_mask(pts):
    im = Image.new('L', (W, H), 0)
    ImageDraw.Draw(im).polygon([(x * R, y * R) for x, y in pts], fill=255)
    return np.array(im) > 0


def ellipse_mask(cx, cy, rx, ry):
    im = Image.new('L', (W, H), 0)
    ImageDraw.Draw(im).ellipse([(cx - rx) * R, (cy - ry) * R, (cx + rx) * R, (cy + ry) * R], fill=255)
    return np.array(im) > 0


def line_mask(pts, width_px=1):
    im = Image.new('L', (W, H), 0)
    ImageDraw.Draw(im).line([(x * R, y * R) for x, y in pts], fill=255, width=width_px, joint='curve')
    return np.array(im) > 0


def dist_to(mask):
    """Abstand in Bloecken zum naechsten True-Pixel."""
    return ndi.distance_transform_edt(~mask) * BPP


def noise(scale_px, seed):
    """Skala in Pixeln bei R=30 (also 33,3 Bloecke je Einheit); intern mit K auf das Raster umgerechnet.
    Das weisse Rauschen im alten Rahmen (45 x 30) ist exakt das von v5 (gleicher Zufallsgenerator, gleiche Reihenfolge), im neuen
    Streifen kommen unabhaengige Zufallszahlen dazu, danach wird ueber den ganzen Rahmen gefiltert. So gibt es keine Naht und keine
    Nullstellen-Geraden; das Gelaende im alten Rahmen aendert sich nur in Randnaehe leicht (v5 gilt dort ohnehin, siehe unten).
    Der alte Rahmen ist hier W - EXTW breit (auch nach dem Westmeer-Einschub)."""
    s_ = scale_px * K
    f = max(1, int(s_ // 5))
    H0_, W0_ = H - EXTH, W - EXTW
    hh0, ww0 = -(-H0_ // f), -(-W0_ // f)
    hh, ww = -(-H // f), -(-W // f)
    white = np.random.RandomState(seed + 9001).standard_normal((hh, ww)).astype(np.float32)
    white[:hh0, :ww0] = np.random.RandomState(seed).standard_normal((hh0, ww0)).astype(np.float32)
    n = ndi.gaussian_filter(white, s_ / f, mode='reflect')
    if f > 1:
        n = ndi.zoom(n, f, order=3)[:H, :W]
    n[:, -1] = n[:, -2]; n[-1, :] = n[-2, :]       # ndi.zoom (mode constant) verfaelscht die letzte Zeile und Spalte
    return (n / (n.std() * 2.0)).astype(np.float32)


def ridged(scale_px, seed):
    return 1.0 - np.clip(np.abs(noise(scale_px, seed)) * 1.6, 0, 1)   # Grate = 1


def soft(mask, sigma=8):
    return np.clip(ndi.gaussian_filter(mask.astype(np.float32), sigma * K), 0, 1)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- Land und Meer
log('Land und Meer')
coast = cr([tuple(q) for q in D['coast']], False)       # die Kueste laeuft jetzt um Harad und Rhun herum bis zum Nordrand
land = poly_mask(coast)
land |= poly_mask(cr([tuple(q) for q in D['aman']], True))
land |= poly_mask(cr([tuple(q) for q in D['numenor']], True))
for e in [(7.2, 13.6, .6, .9), (8.9, 5.6, .3, .22), (30.3, 27.2, .5, .32)]:
    land |= ellipse_mask(*e)
land &= ~poly_mask(cr([tuple(q) for q in D['gulf']], True))
lake_any = np.zeros_like(land)
# Seen liegen auf Land (Meer von Rhun, Langer See, ...). Das Meer von Nurnen liegt in Mordor.
d_in = ndi.distance_transform_edt(land) * BPP
d_out = ndi.distance_transform_edt(~land) * BPP

# ---------------------------------------------------------------- Basisgelaende
log('Basisgelaende')
n_big, n_mid, n_small = noise(90, 1), noise(18, 2), noise(5, 3)
coastal = np.clip(d_in / 600.0, 0, 1)
base = 64 + 12 * (1 - np.exp(-d_in / 800.0)) + 26 * (1 - np.exp(-d_in / 7000.0))
base = base + coastal * (10 * n_big + 5 * n_mid + 1.5 * n_small)
seabed = 60 - 42 * (1 - np.exp(-d_out / 2500.0)) + 1.5 * n_mid
h = np.where(land, base, seabed).astype(np.float32)

# ---------------------------------------------------------------- Regionen
log('Regionen')
reg = {}
for t in D['tints']:
    pts = [tuple(q) for q in t['p']]
    straight = t['n'] in ('ice', 'rhun', 'harad')
    reg[t['n']] = soft(poly_mask(pts if straight else cr(pts, True)) & land, 8)
for f_i, f in enumerate(D['forests']):
    reg['wald%d' % f_i] = soft(poly_mask(cr([tuple(q) for q in f['p']], True)) & land, 6)

rough = ridged(25, 11)
h += reg['ice'] * (10 + 22 * rough)
h += reg['rhun'] * (12 + 6 * n_mid + 9 * n_big)
dunes = ridged(12, 12)
h = h * (1 - reg['harad']) + reg['harad'] * (70 + 12 * dunes + 4 * n_mid)
# Fern-Harad: Savanne (sanfte Huegel) und Dschungel (feucht, zerfurcht)
h = h * (1 - .85 * reg['savanne']) + .85 * reg['savanne'] * (74 + 9 * n_mid + 6 * n_big)
h = h * (1 - .85 * reg['dschungel']) + .85 * reg['dschungel'] * (72 + 14 * n_mid + 10 * n_big + 18 * rough)
h += reg['shire'] * 6 * n_mid
h += reg['rohan'] * 10
h += reg['gondor'] * 6
h = h * (1 - .6 * reg['brown']) + .6 * reg['brown'] * 72
h = h * (1 - reg['dagorlad']) + reg['dagorlad'] * (84 + 2.0 * n_mid)
mordor_floor = 74 + 8 * noise(8, 21)
h = h * (1 - .95 * reg['mordor']) + .95 * reg['mordor'] * mordor_floor
h = h * (1 - .9 * reg['gorgoroth']) + .9 * reg['gorgoroth'] * (72 + 6 * noise(8, 22))
h += reg['wald0'] * 8 * (0.6 + n_mid)          # Duesterwald: huegelig

# ---------------------------------------------------------------- Gebirgsketten
log('Gebirge')
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# Grat-Rauschen: mehrere Massstaebe, Grate = 1. Gibt Kaemme, Grate und Taeler statt glatter Kuppen.
rd = [ridged(s_, 60 + i) for i, s_ in enumerate((30, 15, 8, 4))]       # 1.000, 500, 267, 133 Bloecke
crest = np.clip(0.34 * rd[0] + 0.34 * rd[1] + 0.24 * rd[2] + 0.08 * rd[3], 0, 1)
shape = 0.10 + 0.90 * np.clip(crest * 2.2, 0, 1) ** 1.6
along = noise(25, 31)
#       Gipfel-Y, Kernhalbbreite, Fusshalbbreite (Bloecke); None = ersetzt durch Mordor-Wall
CH = [(190, 480, 1200), (190, 480, 1200), (270, 620, 1500), (245, 560, 1400), (225, 480, 1200), (190, 420, 1000), (250, 560, 1400),
      (266, 600, 1500), None, None, (140, 320, 800), (112, 220, 600), (118, 240, 650), (118, 240, 650), (292, 540, 1300), None, None,
      (236, 450, 1100), (196, 380, 900), (190, 340, 900)]       # Orocarni, Ered Harmal, Berge des Suedens
assert len(CH) == len(D['chains']), (len(CH), len(D['chains']))
hm = np.zeros_like(h)
for spec, ch in zip(CH, D['chains']):
    if spec is None:
        continue
    peak, wc, wf = spec
    d = dist_to(line_mask(cr([tuple(q) for q in ch['p']], False), 1))
    core = np.exp(-(d / wc) ** 2.4)
    skirt = np.exp(-(d / wf) ** 2)
    A = peak - 96.0
    mod = 0.88 + 0.22 * (0.5 + 0.5 * along)
    raw = core * shape
    raw = raw / np.percentile(raw[raw > 0.05], 99.7)          # Grate erreichen den Zielwert
    hm = np.maximum(hm, A * mod * (np.minimum(raw, 1.0) * 0.88 + 0.12 * skirt))
taper = smoothstep(0, 450, d_in)          # Berge fallen zur Kueste hin ab, keine Steilwand ins Meer
h = h + hm * land * taper

# Einzelgipfel: Name, x, y, Gipfel-Y, Radius (Bloecke), Gratzahl.  Steile Pyramiden mit Graten.
PEAKS = [('Erebor', 35.6, 6.8, 250, 720, 5), ('Mindolluin', 31.5, 21.8, 278, 650, 4), ('Wetterspitze', 19.6, 10.5, 112, 260, 3),
         ('Amon Hen', 30.7, 17.7, 118, 230, 3), ('Amon Lhaw', 31.9, 17.1, 118, 230, 3), ('Caradhras', 26.1, 11.8, 288, 520, 5),
         ('Gundabad', 25.2, 4.5, 276, 650, 5), ('Dwimorberg', 28.3, 21.7, 240, 380, 4), ('Taniquetil', 4.5, 12.0, 320, 800, 6), ('Adlerhorst', 26.4, 8.3, 262, 320, 3),
         ('Eilenach', 30.6, 20.95, 150, 260, 0), ('Nardol', 30.25, 20.95, 150, 260, 0), ('Erelas', 29.9, 20.9, 150, 260, 0),
         ('Min-Rimmon', 29.55, 20.75, 155, 270, 0), ('Calenhad', 29.25, 20.6, 160, 280, 0), ('Halifirien', 28.95, 20.45, 178, 380, 2), ('Barad-dur Sporn', 39.4, 22.6, 128, 380, 0)]
ang_n = noise(14, 51)
for name, x, y, py, rad, nr in PEAKS:
    dx, dy = xx - x * R, yy - y * R
    d = np.hypot(dx, dy) * BPP
    h0 = float(h[int(y * R), int(x * R)])
    A = max(py - h0, 10)
    t = np.clip(1 - d / rad, 0, 1)
    arete = (1 - 0.30 * (1 - t) * (0.5 - 0.5 * np.cos(nr * np.arctan2(dy, dx) + 3 * ang_n))) if nr else 1.0
    bump = A * t ** 1.25 * arete * (1 - 0.15 * (1 - t) * (1 - crest)) * np.maximum(taper, 0.15 + 0.85 * smoothstep(0, 1, t))
    h = np.where(land & (bump > 0), np.maximum(h, h0 + bump), h)
# Meneltarma: Saeule mit ebenem Gipfel (Heiligtum)
dm = np.hypot(xx - 6.2 * R, yy - 24.8 * R) * BPP
h0m = 66.0
men = h0m + 184.0 * smoothstep(520, 120, dm) ** 1.1
men = np.where(dm < 110, 250.0, men)
h = np.maximum(h, np.where(land & (dm < 600), men, h))

# ---------------------------------------------------------------- Mordor: Ringgebirge
log('Mordor')
mp = next(t['p'] for t in D['tints'] if t['n'] == 'mordor')
mord = poly_mask(cr([tuple(q) for q in mp], True)) & land
sgn = (ndi.distance_transform_edt(mord) - ndi.distance_transform_edt(~mord)) * BPP      # > 0 innen
sgn = sgn + 420 * noise(40, 71) + 200 * noise(12, 72)                                   # Rand unregelmaessig
theta = np.arctan2(yy - 23.2 * R, xx - 39.0 * R)
amp = 0.80 + 0.20 * np.cos(theta + 3 * np.pi / 4)           # NW hoch, SO niedriger
WIN, WOUT = 300.0, 1500.0
v = np.where(sgn >= 0, 1 - smoothstep(0, WIN, sgn), 1 - smoothstep(0, WOUT, -sgn))
wall = 235.0 * amp * v * (0.30 + 0.70 * np.clip(crest * 2.2, 0, 1) ** 1.3) * (0.85 + 0.30 * (0.5 + 0.5 * along))
# Paesse und Taeler: Morannon, Cirith Ungol, Morgultal
notch = np.zeros_like(h)
for nx, ny, nr_ in [(35.6, 20.1, 520), (35.0, 21.7, 300), (34.9, 22.9, 420)]:
    notch = np.maximum(notch, np.exp(-(np.hypot(xx - nx * R, yy - ny * R) * BPP / nr_) ** 2))
wall *= (1 - 0.85 * notch)
# Morgai: innerer Grat im Westen
w_w = smoothstep(0.1, 0.8, -np.cos(theta))
morgai = 85.0 * w_w * np.exp(-((sgn - 800) / 260) ** 2) * shape * (0.5 + 0.5 * (0.5 + 0.5 * noise(20, 73)))
h = h + (wall + morgai) * land
h = np.where(land & (h > 286) & (np.abs(sgn) < 1500), 286 + 0.35 * (h - 286), h)    # Wall bleibt unter dem Vulkan

# ---------------------------------------------------------------- Schicksalsberg
log('Schicksalsberg')
VX, VY = 37.6 * R, 23.3 * R
rv = np.hypot(xx - VX, yy - VY) * BPP
ang = np.arctan2(yy - VY, xx - VX)
RV, RC = 1100.0, 150.0                         # Fussradius des Kegels, Kraterradius
floor = 74.0
AV = 305.0 - floor                            # Kraterrand = Y 305
xs = np.clip((rv - RC) / (RV - RC), 0, 1)
gully = 0.5 + 0.5 * np.cos(11 * ang + 3.0 * noise(30, 44))
cone = ((AV - 60) * (1 - xs) ** 1.7 + 60 * (1 - xs) ** 7) * (0.88 + 0.24 * gully)
cone = np.where(rv < RC, AV - 72 * np.clip(1 - rv / RC, 0, 1) ** 0.8, cone)
cone = np.where(rv >= RV, 0, cone)
cone = cone + 7 * noise(4, 41) * np.clip(1 - rv / RV, 0, 1)
# Strebepfeiler und Aschemantel: macht den Berg zum Massiv
sp = (0.5 + 0.5 * np.cos(5 * ang + 2.0 * noise(25, 45))) ** 2.2
spurs = 110.0 * sp * smoothstep(400, 1300, rv) * (1 - smoothstep(2200, 3800, rv))
apron = 55.0 * np.clip(1 - rv / 4200.0, 0, 1) ** 2
# Bruch nach Ostsuedost (25 Grad), Lava fliesst Richtung Barad-dur
th = math.radians(25)
dang = np.abs(((ang - th + np.pi) % (2 * np.pi)) - np.pi)
wedge = 1 - smoothstep(math.radians(5), math.radians(16), dang)
cap = np.clip((235.0 - floor) - 0.20 * (rv - RC), 0, None)
cone_b = np.where((rv > RC * 0.6) & (rv < 1900), np.minimum(cone, cap), cone)
cone = cone * (1 - wedge) + cone_b * wedge
spurs = spurs * (1 - wedge)
h = h + (np.maximum(cone, 0) + spurs + apron) * land
lava = (rv < RC * 0.85) | ((dang < math.radians(4)) & (rv >= RC * 0.85) & (rv < 1900))

# ---------------------------------------------------------------- Umland Mordors: Emyn Muil, Moore
log('Umland')
EMYN = [[31.8, 15.4], [34.2, 15.5], [34.5, 17.2], [32.8, 17.6], [31.6, 16.8]]
em = soft(poly_mask(cr(EMYN, True)) & land, 6)
reg['emyn'] = em
h += em * (20 + 42 * np.clip(crest * 2.2, 0, 1) ** 1.2)            # zerklueftete Felsplatte
hs_ = ndi.zoom(ndi.gaussian_filter(h[::8, ::8], 6), 8, order=1)[:H, :W]          # grosse Glaettung
AREAS = D['areas']
for i_, a_ in enumerate(AREAS):
    am = soft(poly_mask(cr([tuple(q) for q in a_['p']], True)) & land, 5) * (1 - reg['mordor'])
    reg['area%d' % i_] = am
    if a_['kind'] == 'huegel':
        h += am * a_['amp'] * (0.35 + 0.65 * (0.5 + 0.5 * noise(9, 100 + i_)) + 0.25 * noise(3, 130 + i_))
    elif a_['kind'] == 'ebene':
        h = h * (1 - a_['amp'] * am) + a_['amp'] * am * (hs_ + 0.4 * noise(4, 160 + i_))
MARSH = [[[x, y] for x, y in next(t['p'] for t in D['tints'] if t['n'] == 'marsh')],          # Totensuempfe
         [[31.6, 19.4], [32.8, 19.2], [33.0, 20.2], [31.8, 20.3]],                              # Entwasser-Delta
         [[15.2, 18.3], [17.0, 18.0], [17.4, 19.4], [15.6, 20.0]],                              # Schwanenfleet
         [[27.6, 12.0], [28.9, 11.7], [29.2, 12.8], [27.8, 13.0]],                              # Gladdenfelder
         [[32.5, 25.6], [34.2, 25.4], [34.5, 26.6], [32.7, 26.9]],                              # Delta der Anduin
         [[34.8, 9.4], [36.2, 9.2], [36.6, 10.6], [35.0, 10.8]]]                                # Lange Marschen
marsh_core = np.zeros_like(land)
for mp_ in MARSH:
    marsh_core |= poly_mask(cr([tuple(q) for q in mp_], True)) & land
reg['marsh'] = soft(marsh_core, 6)
reg['wald8'] = reg['wald8'] * (1 - smoothstep(-1200, -300, sgn))     # Ithilien reicht nicht nach Mordor hinein
hs_ = ndi.zoom(ndi.gaussian_filter(h[::8, ::8], 6), 8, order=1)[:H, :W]
Gm = np.maximum(hs_ - 1.0, SEA + 4.0)
mw = reg['marsh']
h = h * (1 - 0.92 * mw) + 0.92 * mw * (Gm + 0.5 * noise(3, 80))
pools = (noise(3, 81) > 0.10) & (mw > 0.6)
pool_level = np.where(pools, Gm - 0.7, np.nan).astype(np.float32)
h = np.where(pools, Gm - 2.4, h)

# ---------------------------------------------------------------- Gewaesser
log('Gewaesser')
LAKES = [('Evendim', 15.9, 7.2, .6, .35), ('Esgaroth-See', 34.9, 7.8, .35, .65), ('Meer von Rhun', 40.5, 14.3, 1.7, 1.0),
         ('Meer von Nurnen', 41.7, 27.9, 1.4, .55), ('Nen Hithoel', 31.3, 17.4, .5, .9), ('Spiegelsee', 27.1, 13.5, .17, .12),
         ('Cuiviénen', 49.4, 13.1, .4, .3)]
LK = {}
for i, (nm, cx, cy, rx, ry) in enumerate(LAKES):
    q = ((xx - cx * R) / (rx * R)) ** 2 + ((yy - cy * R) / (ry * R)) ** 2
    m = (q < 1 + 0.5 * noise(8, 90 + i) + 0.2 * noise(3, 95 + i)) & land
    ys_, xs_ = np.nonzero(m)
    y0, y1, x0, x1 = max(0, ys_.min() - 120), min(H, ys_.max() + 120), max(0, xs_.min() - 120), min(W, xs_.max() + 120)
    sub = m[y0:y1, x0:x1]
    dl = ndi.distance_transform_edt(~sub)
    ring = (dl > 0) & (dl <= 30) & land[y0:y1, x0:x1]
    LK[nm] = dict(m=m, box=(y0, y1, x0, x1), level=float(np.percentile(h[y0:y1, x0:x1][ring], 2)))
LK['Meer von Rhun']['level'] = min(LK['Meer von Rhun']['level'], LK['Esgaroth-See']['level'] - 12)
LK['Meer von Nurnen']['level'] = min(LK['Meer von Nurnen']['level'], 70.0)
for nm in LK:
    LK[nm]['level'] = max(LK[nm]['level'], SEA + 3.0)
    log('  See', nm, 'Wasserspiegel Y', round(LK[nm]['level'], 1))
lake_big = np.zeros_like(land)
for nm, L in LK.items():
    y0, y1, x0, x1 = L['box']
    m = L['m'][y0:y1, x0:x1]
    lv = L['level']
    ins = ndi.distance_transform_edt(m) * BPP
    out = ndi.distance_transform_edt(~m) * BPP
    hh = h[y0:y1, x0:x1]
    bowl = lv - 1.5 - 10 * np.clip(ins / 300.0, 0, 1) ** 0.7
    tgt = lv + 0.9 + 0.02 * out                      # flache Uferboeschung, nur niedrige Stellen werden angehoben
    ringv = np.where(hh < tgt, tgt, hh)
    ringv = np.where(hh > lv + 25, hh - (hh - (lv + 25)) * (1 - smoothstep(0, 300, out)), ringv)   # hohe Ufer fallen sanft zum See ab
    hh = np.where(m, bowl, np.where(out < 200, ringv, hh))
    h[y0:y1, x0:x1] = hh
    lake_big[y0:y1, x0:x1] |= m
lake_any |= lake_big

# Kanonische Fluesse: Bett fliesst monoton bergab, Seen als Zwangspunkte
def line_px(pts):
    pl = np.array(cr([tuple(q) for q in pts], False, 40)) * R
    seg = np.hypot(*np.diff(pl, axis=0).T)
    t = np.concatenate([[0], np.cumsum(seg)])
    tt = np.arange(0, t[-1], 0.5)
    xs_ = np.interp(tt, t, pl[:, 0]); ys_ = np.interp(tt, t, pl[:, 1])
    ix = np.clip(np.round(xs_).astype(int), 0, W - 1); iy = np.clip(np.round(ys_).astype(int), 0, H - 1)
    keep = np.ones(len(ix), bool); keep[1:] = (ix[1:] != ix[:-1]) | (iy[1:] != iy[:-1])
    return iy[keep], ix[keep]
hb = h.copy()
burn = np.zeros_like(land)
out_start = {}
for rv_ in D['rivers']:
    iy, ix = line_px(rv_['p'])
    ok = ~lake_big[iy, ix]
    iy, ix = iy[ok], ix[ok]
    if len(iy) < 3:
        continue
    g = hb[iy, ix] - 1.0
    cap = LK[rv_['from']]['level'] - 0.6 if rv_.get('from') else 1e9
    bed = np.minimum.accumulate(np.minimum(g, cap))
    if rv_.get('to'):
        flo = LK[rv_['to']]['level'] + 0.4 + 0.002 * np.arange(len(iy) - 1, -1, -1)
        bed = np.maximum(bed, flo)
    hb[iy, ix] = np.minimum(hb[iy, ix], bed)
    burn[iy, ix] = True
    if rv_.get('from'):
        out_start[rv_['from']] = (iy[0], ix[0])

# Regen: Gebirge nass, Mordor und Harad trocken
rain = (0.7 + 0.9 * smoothstep(90, 260, h)) * (1 - .88 * reg['harad']) * (1 - .55 * reg['savanne']) * (1 + .7 * reg['dschungel']) * (1 - .45 * reg['rhun']) * (1 - .4 * reg['ice']) * (1 - .97 * reg['mordor']) * (1 - .8 * reg['area%d' % next(i_ for i_, a_ in enumerate(AREAS) if a_['n'] == 'Khand')])
rain = np.where(land, rain, 0).astype(np.float32)
seed = (~land) | lake_big
key = np.where(lake_big, 0, hb).astype(np.float32)
for nm, L in LK.items():
    key[L['m']] = L['level']
import subprocess
import tempfile
tmp = os.path.join(tempfile.gettempdir(), 'hy_')
key.tofile(tmp + 'h.f32'); seed.astype(np.uint8).tofile(tmp + 's.u8'); rain.tofile(tmp + 'w.f32')
subprocess.check_call([os.path.join(HERE, 'hydro.exe' if os.name == 'nt' else 'hydro'), str(W), str(H), tmp + 'h.f32', tmp + 's.u8', tmp + 'w.f32', tmp + 'F.f32', tmp + 'D.i8', tmp + 'A.f32'])
F = np.fromfile(tmp + 'F.f32', np.float32).reshape(H, W)
DR = np.fromfile(tmp + 'D.i8', np.int8).reshape(H, W)
A = np.fromfile(tmp + 'A.f32', np.float32).reshape(H, W)
log('Abfluss berechnet, max Einzugsgebiet', int(A[land].max()), 'Pixel')
# Seen mit Ausfluss reichen ihren Zufluss an den Fluss darunter weiter
DXY = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
for nm in ('Esgaroth-See', 'Evendim', 'Nen Hithoel', 'Spiegelsee'):
    if nm not in out_start:
        continue
    vol = float(A[LK[nm]['m']].sum())
    y, x = out_start[nm]
    for _ in range(20000):
        A[y, x] += vol
        d_ = DR[y, x]
        if d_ < 0 or not land[y, x]:
            break
        y, x = y + DXY[d_][1], x + DXY[d_][0]

# Natuerliche Becken werden zu Seen (nur in feuchten Gegenden)
dep = F - hb
cand = (dep > 2.5) & land & ~lake_big & (rain > 0.55) & ~(pools)
lab, nlab = ndi.label(cand, structure=np.ones((3, 3)))
nat = np.zeros_like(land)
if nlab:
    areas = ndi.sum(cand, lab, range(1, nlab + 1))
    mx = ndi.maximum(dep, lab, range(1, nlab + 1))
    com = ndi.center_of_mass(cand, lab, range(1, nlab + 1))
    def _neu(i):
        cy_, cx_ = com[i]
        return cx_ >= W - EXTW or cy_ >= H - EXTH
    good = [i + 1 for i in range(nlab) if areas[i] >= 150 and mx[i] >= 4.0
            and (not _neu(i) or (areas[i] >= 400 and mx[i] >= 7.0 and reg['ice'][int(com[i][0]), int(com[i][1])] < 0.2))]
    nat = np.isin(lab, good)
log('  natuerliche Seen:', len(good) if nlab else 0)

# Flussnetz
T_RIVER, T_STREAM = 30000.0, 9000.0
dry = reg['mordor'] > 0.35                                  # in Mordor fliesst nur der Morgulduin
net = (((A >= T_RIVER) & ~dry) | burn) & land & ~lake_big & ~nat
stream = (A >= T_STREAM) & ~net & ~dry & land & ~lake_big & ~nat
Wd = np.where(net, 7.0 + 0.10 * np.sqrt(A), 0).astype(np.float32)
DEP = 2.0 + np.minimum(6.0, 0.012 * np.sqrt(A))
BED = np.maximum(F - DEP, SEA - 0.8).astype(np.float32)      # nie tiefer als der Meeresspiegel
dist_, (iy_, ix_) = ndi.distance_transform_edt(~net, return_indices=True)
d_b = dist_ * BPP
wn = Wd[iy_, ix_]
bn = BED[iy_, ix_]
sb = 0.25 / (1 + wn / 30.0)
target = np.where(d_b <= 0.5 * wn, bn, bn + 2.5 + sb * np.maximum(d_b - 0.5 * wn, 0))
cmax = 10 + 0.15 * wn
vw = 3.0 * wn + 60.0
cut_amt = np.clip(h - (bn + 2.5), 0, cmax) * (1 - smoothstep(0.5 * wn, vw, d_b))
cut_amt = ndi.gaussian_filter(cut_amt, 1.6)                # glaettet Streifen an Voronoi-Grenzen
in_ch = (d_b <= 0.5 * wn) & land & ~lake_big & ~nat
h = np.where(land & ~lake_big & ~nat, np.where(in_ch, np.minimum(h, bn), h - cut_amt), h)
river = in_ch
river_wl = np.where(river, np.maximum(bn + np.minimum(2.0, 1.5 + 0.012 * wn), SEA + 0.3), np.nan).astype(np.float32)
h = np.where(stream, np.minimum(h, F - 1.2), h)
h = np.where(nat, np.minimum(h, F - 1.5), h)
lake_nat_wl = np.where(nat, F, np.nan).astype(np.float32)
log('  Flussnetz: %d Kanalzellen, %d Bachzellen' % (net.sum(), stream.sum()))
sumpf = pools
lake_water = lake_big | nat | pools
wl = np.full((H, W), np.nan, np.float32)
wl[~land] = SEA
for nm, L in LK.items():
    wl[L['m']] = L['level']
wl = np.where(np.isfinite(lake_nat_wl), lake_nat_wl, wl)
wl = np.where(np.isfinite(pool_level), pool_level, wl)
wl = np.where(np.isfinite(river_wl), river_wl, wl)
bach = stream

# ---------------------------------------------------------------- Westmeer verbreitern, Meerestiefe
# Zwischen Aman/Numenor und dem Festland wird ein Streifen Ozean eingefuegt. Alle Koordinaten der
# Kartendaten bleiben im Entwurfsrahmen (45 x 30); ab x = 8,55 liegt in den fertigen Rastern alles
# um 5,0 weiter ostwaerts. Der Streifen ist reines Meer.
log('Westmeer verbreitern')
XC, XWP = int(round(8.55 * R)), int(round(5.0 * R))
SHIFT_X0, SHIFT_W = 8.55, 5.0
def sxm(x):
    return x + SHIFT_W if x >= SHIFT_X0 else x
def ins(a):
    return np.concatenate([a[:, :XC], np.repeat(a[:, XC - 1:XC], XWP, axis=1), a[:, XC:]], axis=1)
assert not land[:, XC - 1].any(), 'Einschubspalte liegt auf Land'
# Speicher: alle Zwischenfelder, die nach dem Einschub nicht mehr gebraucht werden, vorher freigeben (8 GB Arbeitsspeicher)
_keep = {'A', 'bach', 'd_in', 'd_out', 'dep', 'h', 'lake_water', 'land', 'lava', 'mw', 'river', 'seabed', 'sgn', 'shape', 'sumpf', 'wl'}
for k_ in list(globals()):
    v_ = globals()[k_]
    if isinstance(v_, np.ndarray) and v_.shape == (H, W) and k_ not in _keep and not k_.startswith('_') and k_ != 'reg':
        del globals()[k_]
import gc; gc.collect()
for k_, v_ in list(globals().items()):
    if isinstance(v_, np.ndarray) and v_.shape == (H, W):
        globals()[k_] = ins(v_)
for k_ in list(reg):
    reg[k_] = ins(reg[k_])
W = W + XWP
# Meeresboden: Schelf, Hang, Tiefsee, in der Mitte des Westmeers eine Rinne
d_out = ndi.distance_transform_edt(~land) * BPP
dep = 3.0 + 92.0 * np.tanh((d_out / 3000.0) ** 1.1)
dep = dep + 18.0 * np.exp(-((d_out - 4800.0) / 2200.0) ** 2)
nz = noise(40, 77) * 4.0 + noise(10, 78) * 1.5
seabed = 63.0 - dep + nz * np.clip(dep / 60.0, 0.2, 1.0)
seabed = np.minimum(seabed, 60.5)
h = np.where(land, h, seabed).astype(np.float32)
log('Meer: tiefster Punkt Y %.0f' % h[~land].min())

# ---------------------------------------------------------------- Verbinden mit der freigegebenen Fassung v5
# Im alten Rahmen (3000 x 1800 Pixel im Endrahmen) gelten die Daten von v5 unveraendert. Die beiden letzten Zeilen und Spalten
# (Randartefakt von ndi.zoom in v5) und alles ausserhalb kommen aus v6; die Hoehendifferenz an der Naht klingt ueber 60 Pixel
# (1.000 Bloecke) ab, damit es keine Stufe gibt.
log('Verbinden mit v5')
H5_, W5_ = 30 * R, 50 * R
_h5 = np.load(os.path.join(OUT, 'hoehe_v5.npy')); _m5 = np.load(os.path.join(OUT, 'masken_v5.npz'))
_w5 = np.load(os.path.join(OUT, 'wasser_v5.npz'))['wasserspiegel']; _a5 = np.load(os.path.join(OUT, 'abfluss_v5.npz'))['abfluss']
_g5 = np.load(os.path.join(OUT, 'regionen_v5.npz'))
assert _h5.shape == (H5_, W5_) and W == W5_ + EXTW and H == H5_ + EXTH, (_h5.shape, W, H)
# v5 gilt bis Zeile 1700 (28,3 im Entwurfsrahmen) und Spalte 2930 (48,8 Endrahmen): dahinter liegen Khand und die Wueste Harads, deren
# v5-Raender (Teiche am Kartenrand, abgeschnittene Fluesse) nicht zur erweiterten Karte passen und die Wasserlaeufe des Ostens und Suedens kreuzen.
_trust = np.zeros((H, W), bool); _trust[:1700, :2930] = True
_dist, (_iy, _ix) = ndi.distance_transform_edt(~_trust, return_indices=True)
_fade = 1.0 - smoothstep(0, 60, _dist)
def _pad(a_, fill):
    o_ = np.full((H, W), fill, a_.dtype); o_[:a_.shape[0], :a_.shape[1]] = a_; return o_
_dh = np.zeros((H, W), np.float32); _dh[:H5_, :W5_] = _h5 - h[:H5_, :W5_]
_dh = ndi.gaussian_filter(_dh, 6)               # glatt, sonst entstehen Streifen entlang der Naht
_dh = _dh[_iy, _ix] * _fade
_wd = _dh
h = np.where(_trust, _pad(_h5, 0), h + _dh).astype(np.float32)
land = np.where(_trust, _pad(_m5['land'], False), land)
lake_water = np.where(_trust, _pad(_m5['see'], False), lake_water)
river = np.where(_trust, _pad(_m5['fluss'], False), river)
bach = np.where(_trust, _pad(_m5['bach'], False), bach)
sumpf = np.where(_trust, _pad(_m5['sumpf'], False), sumpf)
lava = np.where(_trust, _pad(_m5['lava'], False), lava)
wl = np.where(_trust, _pad(_w5.astype(np.float32), np.nan), wl + np.where(np.isfinite(wl), _wd, 0)).astype(np.float32)
A = np.where(_trust, _pad(_a5.astype(np.float32), 0), A).astype(np.float32)
for _k in _g5.files:
    reg[_k] = np.where(_trust, _pad(_g5[_k].astype(np.float32) / 255, 0), reg[_k]).astype(np.float32)
for _n in ('_h5', '_m5', '_w5', '_a5', '_g5', '_dist', '_iy', '_ix', '_dh', '_wd'):
    globals().pop(_n, None)
sea_mask = ~land
# ---------------------------------------------------------------- Abschluss
h = np.where(land, np.maximum(h, SEA + 1.0 * (d_in > 0) * (~lake_water) * (~river)), h)
h = np.clip(h, -60, 320).astype(np.float32)
sea_mask = ~land
np.save(os.path.join(OUT, 'hoehe_v6.npy'), h)
np.savez_compressed(os.path.join(OUT, 'masken_v6.npz'), land=land, see=lake_water, fluss=river, bach=bach, sumpf=sumpf, lava=lava)
np.savez_compressed(os.path.join(OUT, 'wasser_v6.npz'), wasserspiegel=wl)
np.savez_compressed(os.path.join(OUT, 'abfluss_v6.npz'), abfluss=A.astype(np.float32))       # Einzugsgebiet je Pixel, fuer die Flussbreite am Quellkopf
v16 = np.clip((h + 64) * 100, 0, 65535).astype(np.uint16)
Image.fromarray(v16).save(os.path.join(OUT, 'hoehe_v6.png'))
v16c = v16[::2, ::2]                      # Web-Vorschau: halbe Aufloesung
code = np.zeros(v16c.shape + (3,), np.uint8)
code[..., 0] = (v16c >> 8).astype(np.uint8)
code[..., 1] = (v16c & 255).astype(np.uint8)
Image.fromarray(code).save(os.path.join(OUT, 'hoehe_code.png'))
log('Hoehe: min %.0f  max %.0f  Land %.1f %%' % (h.min(), h.max(), 100 * land.mean()))

# ---------------------------------------------------------------- Relief
log('Relief')
def lerp_stops(x, stops):
    xs = np.array([s[0] for s in stops], np.float32)
    cs = np.array([s[1] for s in stops], np.float32)
    out = np.zeros(x.shape + (3,), np.float32)
    for k in range(3):
        out[..., k] = np.interp(x, xs, cs[:, k])
    return out
def hexc(s):
    return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
land_c = lerp_stops(h, [(60, hexc('#7da35a')), (80, hexc('#9fbc6c')), (110, hexc('#c4c783')), (150, hexc('#b19f74')),
                        (200, hexc('#857a70')), (250, hexc('#9a928a')), (285, hexc('#c9c9cc')), (312, hexc('#f4f4f6'))])
sea_c = lerp_stops(h, [(-50, hexc('#0a1d36')), (-20, hexc('#10294a')), (10, hexc('#1b4a75')), (35, hexc('#2d6a95')), (52, hexc('#5a9cc0')), (63, hexc('#9cc7dc'))])
col = np.where(land[..., None], land_c, sea_c)
def tint(c, m, rgb, k):
    return c * (1 - k * m[..., None]) + np.array(rgb, np.float32) * k * m[..., None]
col = tint(col, reg['harad'], hexc('#dcc07c'), .75)
col = tint(col, reg['savanne'], hexc('#c8b866'), .5)
col = tint(col, reg['dschungel'], hexc('#2e6b3a'), .55)
col = tint(col, reg['rhun'], hexc('#cdbf86'), .5)
col = tint(col, reg['ice'], hexc('#eef4f7'), .7)
col = tint(col, reg['mordor'], hexc('#6a5850'), .75)
mw = (smoothstep(-1800, 200, sgn) * land).astype(np.float32)
col = tint(col, mw, hexc('#3b302c'), .72)
col = tint(col, reg['gorgoroth'], hexc('#54443e'), .6)
col = tint(col, reg['rohan'], hexc('#a9d070'), .35)
col = tint(col, reg['shire'], hexc('#8cc85a'), .5)
col = tint(col, reg['wald0'], hexc('#2f5a3a'), .55)
for k in (1, 2, 3, 4, 5, 6, 8):
    col = tint(col, reg['wald%d' % k], hexc('#3f7a45'), .45)
col = tint(col, reg['wald2'], hexc('#c9b24a'), .35)
col = tint(col, reg['marsh'], hexc('#86936a'), .6)
col = tint(col, reg['dagorlad'], hexc('#a89b78'), .5)
for i_, a_ in enumerate(AREAS):
    col = tint(col, reg['area%d' % i_], hexc(a_['c']), a_['k'])
col = tint(col, reg['emyn'], hexc('#9a8f78'), .45)
water_lake = lake_water
col[water_lake] = np.array(hexc('#5f9fc3'), np.float32)
col[(bach | ndi.binary_dilation(river, iterations=1)) & land & ~water_lake] = np.array(hexc('#4f8fb5'), np.float32)
col[lava & land] = np.array(hexc('#ff6a1a'), np.float32)
# Schummerung
gy, gx = np.gradient(h * 2.0, BPP)
az, alt = math.radians(315), math.radians(42)
slope = np.arctan(np.hypot(gx, gy))
aspect = np.arctan2(-gx, gy)
shade = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
shade = np.clip(shade, 0, 1)
slope_deg = np.degrees(np.arctan(np.hypot(*np.gradient(h, BPP))))
rock = smoothstep(24, 42, slope_deg) * land * (h > 90)
col = col * (1 - .55 * rock[..., None]) + np.array(hexc('#6b625b'), np.float32) * .55 * rock[..., None]
fac = 0.45 + 0.85 * shade
img = np.clip(col * fac[..., None], 0, 255).astype(np.uint8)
im = Image.fromarray(img)
im.save(os.path.join(OUT, 'relief_v6_roh.png'))

# Beschriftete Fassung mit Raster und Wahrzeichen
dr = ImageDraw.Draw(im)
try:
    from PIL import ImageFont
    fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
    fnb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
except Exception:
    fnt = fnb = None
for gx_ in range(5, 60, 5):
    dr.line([(gx_ * R, 0), (gx_ * R, H)], fill=(255, 255, 255, 90), width=1)
    dr.text((gx_ * R + 3, 2), '%d.000' % gx_, fill=(255, 255, 255), font=fnt)
for gy_ in range(5, 40, 5):
    dr.line([(0, gy_ * R), (W, gy_ * R)], fill=(255, 255, 255, 90), width=1)
    dr.text((3, gy_ * R + 2), '%d.000' % gy_, fill=(255, 255, 255), font=fnt)
for s in D['sites']:
    if s['t'] == 1:
        x, y = sxm(s['x']) * R, s['y'] * R
        dr.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(194, 53, 47), outline=(255, 255, 255))
        dr.text((x + 7, y - 8), s['n'], fill=(255, 255, 255), font=fnb, stroke_width=2, stroke_fill=(0, 0, 0))
im.save(os.path.join(OUT, 'relief_v6.png'))
Image.open(os.path.join(OUT, 'relief_v6_roh.png')).convert('RGB').save(os.path.join(OUT, 'relief.jpg'), quality=88)
# Regionsmasken fuer die Biomzuordnung (0 bis 255)
np.savez_compressed(os.path.join(OUT, 'regionen_v6.npz'), **{k_: np.clip(v_ * 255, 0, 255).astype(np.uint8) for k_, v_ in reg.items()})
log('fertig')
