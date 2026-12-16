"""Edoras mit Meduseld im echten Kartengelaende.
Aufruf: python ort_edoras.py Ausgabeordner   (schreibt region/ mit r.63.39 und r.64.39, danach welt_anlegen.py)
Ort in Weltkoordinaten (Endrahmen): Mitte x 32.540, z 20.350. u = Ost, w = Sued relativ zur Mitte, Y 74 ist die Ebene.
Alles Zufaellige ist ueber feste Seeds deterministisch.
"""
import sys, os, math, random, collections, glob, importlib, time, json
import numpy as np
import erzeuge as E
import katalog
from voxel import Vox, stairs, slab
from bauteile import giebel
import bauten_rohan as BR
from begehbar import frei
from scipy import ndimage as _ndi
for _m in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kat_*.py'))):
    importlib.import_module(os.path.basename(_m)[:-3])

CX, CZ = 32540, 20350       # neue Lage nach der Baynes-Anpassung (16.12.2026); vorher 34800, 20200
BASE = 74
WIN = 230
REGIONEN = [(63, 39), (64, 39)]
# Hoehenprofil des Huegels: (Radius im verzerrten Mass, Hoehe ueber BASE). Flache Ringe tragen Haeuser, Rampen sind hoechstens 45 Grad steil.
RS = np.array([0, 31, 37, 55, 61, 79, 84, 101, 105, 119, 127, 1e9])
HS = np.array([22, 22, 17, 17, 12, 12, 7, 7, 3, 3, 0, 0], float)
RINGE = [(37, 55), (61, 79), (84, 101), (105, 119)]
PAL_R = 117.0          # Radius der Aussenpalisade
TOP_R = 31.5          # Radius der Zaunkante oben
rng = random.Random(3955)
PN = 2.7
_PH2 = [rng.uniform(0, 6.283) for _ in range(3)]
_PH = [rng.uniform(0, 6.283) for _ in range(3)]
# Grabhuegel: neun auf der noerdlichen, sieben auf der suedlichen Strassenseite, zwischen Tor und Furt, in zwei Reihen versetzt
HUEGEL = [(u_, w_ + rng.randint(-1, 1), 3.2 + rng.random() * 1.3, 2.4 + rng.random() * 1.3) for (u_, w_) in
          [(148, -20), (157, -20), (166, -20), (175, -20), (184, -20), (152, -31), (161, -31), (170, -31), (179, -31),
           (151, 20), (160, 20), (169, 20), (178, 20), (155, 31), (164, 31), (173, 31)]]


# Strassenmittellinie: weiche S-Kurve vom Tor (u=131) zum Meduseld (u=20), danach sanfter Bogen zur Furt
FURT_U = 200
def rw(u):
    if u <= GATE_NOM:
        t = (u - 24) / (GATE_NOM - 24.0)
        return 7.0 * math.sin(2 * math.pi * np.clip(t, 0, 1)) * (1 if 0 < t < 1 else 0)
    t = (u - GATE_NOM) / (FURT_U - GATE_NOM + 0.0)
    return -6.0 * math.sin(math.pi * float(np.clip(t, 0, 1)))


def warp(ang):
    return 1 + 0.07 * np.sin(2 * ang + _PH[0]) + 0.05 * np.sin(3 * ang + _PH[1]) + 0.03 * np.sin(5 * ang + _PH[2]) + \
        0.022 * np.sin(7 * ang + _PH2[0]) + 0.014 * np.sin(11 * ang + _PH2[1]) + 0.01 * np.sin(17 * ang + _PH2[2])


def rprime(u, w):
    r = np.hypot(u, w)
    rn = (np.abs(u) ** PN + np.abs(w) ** PN) ** (1.0 / PN)
    return rn / warp(np.arctan2(w, u)), r


def kontur(ang, rm):
    """Punkt (u, w) auf der Kontur mit rprime == rm bei Winkel ang."""
    c, s_ = math.cos(ang), math.sin(ang)
    rn = (abs(c) ** PN + abs(s_) ** PN) ** (1.0 / PN)
    r = rm * warp(ang) / rn
    return r * c, r * s_


GATE_NOM = next(uu for uu in range(150, 60, -1) if PAL_R <= float(rprime(float(uu), 0.0)[0]) < PAL_R + 1.8)


# ------------------------------------------------------------------ Gelaende
def gelaende():
    """Liefert (Sbase, Smod, RA) fuer das Fenster. Index [z - z0, x - x0]."""
    n = 2 * WIN + 1
    x0, z0 = CX - WIN, CZ - WIN
    Sb = np.zeros((n, n), np.int32)
    RW = np.full((n, n), -999, np.int32)      # vorhandenes Wasser der Region (z. B. der Fluss an der Muendung)
    RA = {}
    for (rx, rz) in REGIONEN:
        RA[(rx, rz)] = A = E.region_arrays(rx, rz)
        ax0, az0 = rx * 512 - E.MARG, rz * 512 - E.MARG
        for iz in range(n):
            pass
        xs = np.arange(x0, x0 + n); zs = np.arange(z0, z0 + n)
        mx = (xs >> 9) == rx; mz = (zs >> 9) == rz
        if not mx.any() or not mz.any():
            continue
        sub = A['S'][np.ix_(zs[mz] - az0, xs[mx] - ax0)]
        Sb[np.ix_(mz, mx)] = sub
        rwl = A['wl'][np.ix_(zs[mz] - az0, xs[mx] - ax0)]
        RW[np.ix_(mz, mx)] = np.where(rwl > sub, rwl, -999)      # nur echtes Wasser, nicht der trockene Uferstreifen
    xs = np.arange(x0, x0 + n)[None, :] - CX
    zs = np.arange(z0, z0 + n)[:, None] - CZ
    u = np.broadcast_to(xs, (n, n)).astype(float); w = np.broadcast_to(zs, (n, n)).astype(float)
    rp, r = rprime(u, w)
    prof = BASE + np.interp(rp, RS, HS)
    wt = np.clip((147 - rp) / 20.0, 0, 1)
    # Rampen unregelmaessig: Rauschen nur dort, wo das Profil geneigt ist (flache Ringe bleiben exakt eben)
    from scipy import ndimage as _nd
    gy, gx = np.gradient(prof)
    steil = np.clip(np.hypot(gx, gy) * 3.0, 0, 1)
    steil = _nd.gaussian_filter(steil, 1.2)
    rnd = _nd.gaussian_filter(np.random.RandomState(8).randn(n, n), 3.0) * 7.0
    prof = prof + rnd * steil * 1.4
    S = Sb + wt * (prof - Sb)
    S = np.rint(S).astype(np.int32)
    # Grabhuegel: weiche Kuppen
    for (mu, mw, mr, mh) in HUEGEL:
        d = np.hypot(u - mu, w - mw)
        bump = mh * (0.5 + 0.5 * np.cos(np.pi * np.minimum(d / mr, 1.0)))
        S = S + np.rint(np.where(d < mr, bump, 0)).astype(np.int32)
    # Hauptstrasse: Streifen entlang der Ostachse, hoechstens 1 Block Steigung je Block
    hc = {}
    prev = None
    for uu in range(150, 20, -1):
        rp0 = float(rprime(float(uu), rw(uu))[0])
        tgt = int(round(BASE + np.interp(rp0, RS, HS)))
        h = tgt if prev is None else min(tgt, prev + 1)
        hc[uu] = h; prev = h
    for uu in range(150, 20, -1):
        c0 = int(round(rw(uu)))
        for ww in range(c0 - 7, c0 + 8):
            xi, zi = uu + WIN, ww + WIN
            f = float(np.clip((5.0 - abs(ww - rw(uu))) / 2.5, 0, 1))
            S[zi, xi] = int(round(S[zi, xi] * (1 - f) + hc[uu] * f))
    # Snowbourn: Bach suedlich des Huegels, fliesst von West nach Ost (Pegel faellt stufenweise)
    global BACH
    pts = [(-30, 235), (-15, 185), (40, 168), (110, 160), (160, 150), (190, 100), (200, 40), (200, -30), (210, -110), (217, -240)]
    pl = []
    for (a, b) in zip(pts[:-1], pts[1:]):
        for t in np.linspace(0, 1, 200, endpoint=False):
            pl.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    pl = np.array(pl)
    # Mittelachse glaetten (laufender Mittelwert), damit der Lauf Kurven statt Knicke hat
    k = 40
    pl = np.stack([np.convolve(np.pad(pl[:, i], k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), mode='valid') for i in (0, 1)], 1)
    pl = pl + np.stack([3.0 * np.sin(np.arange(len(pl)) / 23.0), 2.2 * np.sin(np.arange(len(pl)) / 31.0 + 1)], 1)
    ds = np.full((n, n), 999.0); lvl_at = np.zeros((n, n))
    lv = 99
    levels = []
    for (pu, pw) in pl:
        gi = int(round(pw)) + WIN, int(round(pu)) + WIN
        g = int(Sb[max(0, min(n - 1, gi[0])), max(0, min(n - 1, gi[1]))]) - 1
        levels.append(g)
    levels = np.array(levels)
    # stetiger Pegel: faellt stromabwaerts um 1 Block je 150 Bloecke (oder staerker, wenn das Gelaende es verlangt)
    lf = []; cur = None; prev_p = None
    for (pu, pw), g_ in zip(pl, levels):
        step = 0.0 if prev_p is None else math.hypot(pu - prev_p[0], pw - prev_p[1])
        cur = float(g_) if cur is None else min(cur - step / 150.0, float(g_) + 0.0)
        lf.append(cur); prev_p = (pu, pw)
    levels = np.array(lf)
    if (RW > -900).any():
        levels = np.maximum(levels, RW.max())      # Bach nie tiefer als der Fluss, in den er muendet (sonst Wasserwaende)
    # Pegel hoechstens 1 Block Gefaelle je 12 Bloecke, mindestens nicht ueber Ufer
    for i in range(len(levels)):
        pass
    for idx in range(0, len(pl), 2):
        pu, pw = pl[idx]; L = levels[idx]
        r_ = 14
        for dz in range(-r_, r_ + 1):
            for dx in range(-r_, r_ + 1):
                xi = int(round(pu)) + dx + WIN; zi = int(round(pw)) + dz + WIN
                if not (0 <= xi < n and 0 <= zi < n): continue
                d = math.hypot(xi - WIN - pu, zi - WIN - pw)
                if d < ds[zi, xi]: ds[zi, xi] = d; lvl_at[zi, xi] = L
    WL = np.full((n, n), -999, np.int32); FBW = np.zeros((n, n)); WN = np.full((n, n), -999, np.int32); LEV = np.zeros((n, n), np.int8)
    wide = 3.2
    for zi in range(n):
        for xi in range(n):
            d = ds[zi, xi]
            if d > 12 or RW[zi, xi] > -900: continue      # Muendung: das Flusswasser bleibt unveraendert
            # ganze Bloecke, nur Quellbloecke: Wasseroberkante = oberster Sandblock des Ufers
            L = int(math.floor(float(lvl_at[zi, xi]) + 0.5))
            lev = 0
            furt = abs(zi - WIN - rw(xi - WIN)) <= 4 and abs(xi - WIN - FURT_U) <= 14      # Furt der Strasse durch den Snowbourn
            if d <= wide and furt:
                S[zi, xi] = L - 1
                WL[zi, xi] = L; FBW[zi, xi] = 0.5; WN[zi, xi] = L; LEV[zi, xi] = lev
            elif d <= wide and zi < n - 5:             # am Fensterrand endet der Bach: dort Boeschung statt offenes Wasser
                S[zi, xi] = L - 2 + (1 if d > 2.0 else 0)
                WL[zi, xi] = L; LEV[zi, xi] = lev
                FBW[zi, xi] = 0.5; WN[zi, xi] = L
            else:
                f = float(np.clip((d - wide) / (12 - wide), 0, 1))
                bank = L + 1                                   # nur die Boeschung weiter aussen; der Uferrand folgt unten
                S[zi, xi] = int(round(bank * (1 - f) + S[zi, xi] * f))
                if d <= 6: FBW[zi, xi] = 0.5; WN[zi, xi] = L
    # Uferrand (2 Bloecke breit): oberster Block auf Hoehe des Wassers
    bach = WL > -900
    dist, (iz, ix) = _nd.distance_transform_edt(~bach, return_indices=True)
    rand = ~bach & (RW <= -900) & (dist < 2.9)
    S[rand] = WL[iz[rand], ix[rand]]
    if (RW > -900).any():                                    # Muendung: auch am Fluss liegt der Uferrand auf Wasserhoehe
        dr, (jz, jx) = _nd.distance_transform_edt(RW <= -900, return_indices=True)
        ufer = ~bach & (RW <= -900) & (dr < 1.5) & (dist < 13) & (S > RW[jz, jx])
        ufer &= _nd.maximum_filter(WL, 3) <= RW[jz, jx]      # nicht dort, wo hoeheres Bachwasser anliegt
        S[ufer] = RW[jz, jx][ufer]
    BACH = (WL, FBW, WN, LEV)
    return Sb, S, RA, hc


# ------------------------------------------------------------------ Weltspeicher
W = {}            # (x, y, z) -> block
BE = []           # Schilder
BAUTEIL = set()   # Positionen aus setze() und Pfahlwand, fuer die Kollisionspruefung
KOLL = []         # (x, y, z), an denen ein Bauwerk ein frueheres ueberschreibt
OCC = set()       # belegte Spalten (x, z)
SM = None         # Smod
BACH = None       # (Wasserspiegel, Uferbreite, Pegel) des Bachs


def boden(x, z):
    return int(SM[z - (CZ - WIN), x - (CX - WIN)])


def setb(x, y, z, b, occ=True):
    W[(x, y, z)] = b
    if occ: OCC.add((x, z))


def setze(v, wx, wz, y0, fundament=True):
    """Vox mit Bodenflaeche z=-1 auf Hoehe y0 an (wx, wz) setzen. Fundament und Abtrag bei Hang."""
    if fundament:
        cols = {(x, y) for (x, y, z) in v.b if z == -1}
        for (x, y) in cols:
            g = boden(wx + x, wz + y)
            for yy in range(g + 1, y0):
                if (wx + x, yy, wz + y) not in W: setb(wx + x, yy, wz + y, 'cobblestone', False)
            for yy in range(y0 + 1, g + 1):
                setb(wx + x, yy, wz + y, 'air', False)
    neu = set()
    for (x, y, z), b in v.b.items():
        p = (wx + x, y0 + 1 + z, wz + y)
        if b != 'air':
            if p in BAUTEIL and W.get(p, 'air') not in ('air', b) and p[1] > boden(p[0], p[2]): KOLL.append(p)
            neu.add(p)
        setb(*p, b)
    BAUTEIL.update(neu)
    for (x, y, z, zl) in v.be:
        BE.append((wx + x, y0 + 1 + z, wz + y, zl))


# ------------------------------------------------------------------ Meduseld
def meduseld():
    v = Vox(11)
    L0, L1, Y0, Y1, H = -22, 21, -9, 9, 8
    pl = ['stone_bricks', 'cobblestone', 'mossy_cobblestone', 'stone_bricks']
    for x in range(L0 - 3, L1 + 5):
        for y in range(Y0 - 3, Y1 + 4):
            v.set(x, y, -1, v.r.choice(pl))
    v.fill(L0, Y0, -1, L1, Y1, -1, 'spruce_planks')
    wm = ['spruce_planks', 'dark_oak_planks', 'spruce_planks', 'stripped_spruce_log[axis=y]', 'oak_planks']
    for z in range(0, H):
        for x in range(L0, L1 + 1):
            for y in (Y0, Y1): v.set(x, y, z, v.r.choice(wm) if z >= 2 else v.r.choice(['stone_bricks', 'cobblestone', 'mossy_stone_bricks', 'andesite']))
        for y in range(Y0, Y1 + 1):
            for x in (L0, L1): v.set(x, y, z, v.r.choice(wm) if z >= 2 else v.r.choice(['stone_bricks', 'cobblestone', 'mossy_stone_bricks', 'andesite']))
    v.fill(L0 + 1, Y0 + 1, 0, L1 - 1, Y1 - 1, H - 1, 'air')
    for x in range(L0, L1 + 1):
        for y in (Y0, Y1): v.set(x, y, 0, 'cobblestone')
    for y in range(Y0, Y1 + 1):
        for x in (L0, L1): v.set(x, y, 0, 'cobblestone')
    for x in range(L0, L1 + 1, 4):
        for y in (Y0, Y1):
            for z in range(0, H): v.set(x, y, z, 'dark_oak_log[axis=y]')
    for (x, y) in ((L0, Y0), (L1, Y0), (L0, Y1), (L1, Y1)):
        for z in range(0, H): v.set(x, y, z, 'dark_oak_log[axis=y]')
    for x in range(L0 + 2, L1, 4):
        for y in (Y0, Y1):
            for z in (4, 5): v.set(x, y, z, 'glass_pane')
    for x in range(L0, L1 + 1):
        for y in (Y0, Y1): v.set(x, y, H - 1, 'dark_oak_log[axis=x]')
    # Binder und Laternen
    for x in range(L0 + 2, L1, 4):
        for y in range(Y0 + 1, Y1): v.set(x, y, H - 1, 'dark_oak_log[axis=z]')
        for y in (-3, 3):
            v.set(x, y, H - 2, 'chain[axis=y]'); v.set(x, y, H - 3, 'lantern[hanging=true]')
    # Saeulenreihen
    for x in range(L0 + 4, L1 - 3, 4):
        for y in (-6, 6):
            for z in range(0, H - 1): v.set(x, y, z, 'stripped_dark_oak_log[axis=y]')
            v.set(x, y, 0, 'dark_oak_planks'); v.set(x, y, H - 2, 'dark_oak_planks')
    # Dach
    top = BR.dach(v, L0, Y0, L1, Y1, H, 'reet', ov=2, gov=2, first='x')
    BR.giebel_wand(v, L0, Y0, L1, Y1, H, 'spruce_planks', 2)
    for xg in (L0, L1):                                   # Giebel: Fenster und Zierbalken
        for d in range(1, 5): v.set(xg, 0, H + d, 'dark_oak_log[axis=y]') if d < 3 else None
        v.set(xg, 0, H + 3, 'glass_pane'); v.set(xg, 1, H + 3, 'glass_pane'); v.set(xg, -1, H + 3, 'glass_pane')
        v.set(xg, 0, H + 1, 'dark_oak_planks'); v.set(xg, 0, H + 2, 'dark_oak_planks')
    # Giebelzier: hoher Firstpfosten mit goldener Spitze und zwei Paaren Pferdekopf-Streben, fest auf dem First
    for xe in (L0, L1):
        BR.giebelzier(v, xe, 0, top, n=4, gold=True)
    # Tuer, Gold am Sturz, Laternen
    for y, hinge in ((-1, 'left'), (0, 'right'), (1, 'left')):     # dreifaches Tor genau in der Mitte der Giebelseite (y = 0)
        v.tuer(L1, y, 0, 'east', 'dark_oak', hinge)
        v.set(L1, y, 2, 'dark_oak_planks')
    v.set(L1, -2, 2, 'gold_block'); v.set(L1, 2, 2, 'gold_block')
    for y in (-3, 3): v.set(L1 + 1, y, 3, 'lantern[hanging=false]') if False else None
    # Vorbau
    for y in (-4, 4):
        for z in range(0, 6): v.set(L1 + 3, y, z, 'stripped_dark_oak_log[axis=y]')
        v.set(L1 + 3, y, 6, 'dark_oak_planks')
        v.set(L1 + 3, y, 0, 'dark_oak_planks')
    for y in range(-5, 6): v.set(L1 + 3, y, 5, 'dark_oak_log[axis=z]') if abs(y) <= 4 else None
    for x in range(L1 + 1, L1 + 4):                    # Pultdach des Vorbaus: steigt zur Halle hin (nach Westen), darunter geschlossene Unterseite
        for y in range(-5, 6):
            zt = 6 + (L1 + 3 - x)
            v.set(x, y, zt, stairs('spruce', 'west'))
            for zz in range(6, zt): v.set(x, y, zz, 'dark_oak_planks')
    for y in (-3, 3): v.set(L1 + 3, y, 4, 'lantern[hanging=true]')
    # Inneneinrichtung: Feuerstellen, Tische, Baenke
    for xf in (-14, -5, 4, 13):
        v.fill(xf - 1, -1, -1, xf + 1, 1, -1, 'cobblestone')
        v.set(xf, 0, 0, 'campfire[lit=true,signal_fire=false]')
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)): v.set(xf + dx, dy, 0, 'stone_brick_wall')
    for sg, fc_t, fc_o in ((1, 'south', 'north'), (-1, 'north', 'south')):
        for x in range(L0 + 8, L1 - 4):
            if abs(x - -1) <= 1: continue
            v.set(x, sg * 3, 1, 'dark_oak_slab[type=top]')
            if x % 2 == 0: v.set(x, sg * 3, 0, 'spruce_fence')
            if x % 3 == 0: v.set(x, sg * 3, 2, v.r.choice(['candle[candles=1,lit=true]', 'flower_pot', 'air']))
            v.set(x, sg * 2, 0, stairs('spruce', fc_t))
            v.set(x, sg * 4, 0, stairs('spruce', fc_o))
    # Thron-Podest im Westen
    v.fill(L0 + 1, -6, 0, L0 + 5, 6, 0, 'spruce_planks')
    v.fill(L0 + 1, -4, 1, L0 + 3, 4, 1, 'stripped_spruce_log[axis=z]')
    v.fill(L0 + 1, -3, 1, L0 + 1, 3, 1, 'dark_oak_planks')
    v.set(L0 + 2, 0, 2, stairs('dark_oak', 'east'))
    v.fill(L0 + 1, -1, 2, L0 + 1, 1, 5, 'dark_oak_planks')
    v.set(L0 + 1, 0, 6, 'gold_block')
    for y in (-1, 1): v.set(L0 + 2, y, 2, 'dark_oak_fence')
    for y in list(range(-6, -3)) + list(range(4, 7)):
        for z in range(1, 7): v.set(L0 + 1, y, z, 'green_wool')
    for y in (-6, -3, 4, 6):
        pass
    # Gruene Laeufer im Mittelgang
    for x in range(L0 + 6, L1 - 1):
        for y in (-1, 1):
            if (x - (-14)) % 9 in (0, 1, 2, 8) or (x - -5) % 9 == 0: continue
    # Wandbehaenge, Truhen, Waffenstaender, Bettnischen
    for k in range(0, 10):
        xb = L0 + 3 + 4 * k
        if xb > L1 - 3: break
        if any(abs(xb - xc_) <= 2 for xc_ in (-14, -3, 8)): continue          # Fluegeldurchgaenge freihalten
        v.set(xb, Y0 + 1, 3, 'green_wall_banner[facing=south]'); v.set(xb, Y1 - 1, 3, 'green_wall_banner[facing=north]')
        v.set(xb, Y0 + 1, 2, 'yellow_wall_banner[facing=south]') if False else None
    for y in (-7, 7):
        for x in range(L0 + 8, L1 - 6, 6):
            v.set(x, y, 0, 'barrel[facing=up]') if x % 12 == 0 else v.set(x, y, 0, 'chest[facing=%s]' % ('south' if y < 0 else 'north'))
    for x in (L0 + 7, L1 - 7):
        for y in (-8, 8):
            v.set(x, y, 0, 'bookshelf'); v.set(x, y, 1, 'bookshelf'); v.set(x, y, 2, 'lantern[hanging=false]')
    for y in (-8, 8):
        for x in range(L0 + 2, L0 + 5):
            v.set(x, y, 0, 'red_bed[facing=east,part=foot]' if False else 'red_carpet')
    for yb in (-6, 6):
        v.set(L0 + 2, yb, 0, 'white_wool'); v.set(L0 + 2, yb, 1, 'red_carpet')
    # Seitenfluegel (je drei links und rechts, wie im Film): quer gestellte Giebelhaeuser an der Halle
    for sg in (-1, 1):
        for xc in (-14, -3, 8):
            yw = sg * 15
            for x in range(xc - 3, xc + 4):
                for y in range(1, 9):
                    v.set(x, sg * (8 + y), -1, v.r.choice(pl))
            for x in range(xc - 2, xc + 3):
                for z in range(0, 5): v.set(x, sg * 9, z, 'air')              # Durchgang von der Halle
            for x in range(xc - 2, xc + 3):
                for y in range(10, 15):
                    v.set(x, sg * y, -1, 'spruce_planks')
                    for z in range(0, 5): v.set(x, sg * y, z, 'air')
                    v.set(x, sg * y, 0, 'red_carpet') if x == xc else None
            for z in range(0, 5):
                for y in range(10, 16):
                    for x in (xc - 3, xc + 3):
                        v.set(x, sg * y, z, v.r.choice(wm) if z >= 2 else v.r.choice(['stone_bricks', 'cobblestone', 'mossy_stone_bricks']))
                for x in range(xc - 3, xc + 4):
                    v.set(x, yw, z, v.r.choice(wm) if z >= 2 else v.r.choice(['stone_bricks', 'cobblestone', 'mossy_stone_bricks']))
            for (x, y) in ((xc - 3, yw), (xc + 3, yw)):
                for z in range(0, 5): v.set(x, y, z, 'dark_oak_log[axis=y]')
            for z in range(0, 5):
                v.set(xc, yw, z, 'air') if False else None
            v.set(xc, yw, 2, 'glass_pane'); v.set(xc, yw, 3, 'glass_pane')
            v.set(xc - 1, yw, 2, 'gold_block'); v.set(xc + 1, yw, 2, 'gold_block')
            ylo, yhi = min(sg * 11, sg * 15), max(sg * 11, sg * 15)
            BR.dach(v, xc - 3, ylo, xc + 3, yhi, 5, 'reet', ov=1, gov=1, first='y')
            BR.giebel_wand(v, xc - 3, yw, xc + 3, yw, 5, 'spruce_planks', 1, first='y')
            v.set(xc, yw, 5, 'dark_oak_planks'); v.set(xc, yw, 6, 'gold_block')
            v.set(xc - 2, sg * 14, 0, 'barrel[facing=up]'); v.set(xc - 2, sg * 14, 1, 'lantern[hanging=false]')
            v.set(xc + 2, sg * 14, 0, 'chest[facing=%s]' % ('south' if sg < 0 else 'north'))
    # Dachreiter (kleiner Laternenaufsatz) auf dem First, wie im Film
    xm = (L0 + L1) // 2
    for yy in (-1, 0, 1):
        for xx in range(xm - 1, xm + 2):
            for zz in (top - 2, top - 1):
                if (xx, yy, zz) not in v.b or v.b[(xx, yy, zz)] == 'air': v.set(xx, yy, zz, 'dark_oak_planks')
    for xx in range(xm - 1, xm + 2):
        for yy in (-1, 0, 1):
            ecke = abs(xx - xm) == 1 and abs(yy) == 1
            for zz in (top, top + 1):
                if xx == xm and yy == 0: v.set(xx, yy, zz, 'air')
                elif ecke: v.set(xx, yy, zz, 'dark_oak_log[axis=y]')
                else: v.set(xx, yy, zz, 'glass_pane' if zz == top + 1 else 'spruce_planks')
    v.set(xm, 0, top - 1, 'dark_oak_planks'); v.set(xm, 0, top, 'lantern[hanging=false]')
    for xx in range(xm - 2, xm + 3):
        for yy in range(-2, 3):
            if abs(xx - xm) == 2 and abs(yy) == 2: continue
            if abs(xx - xm) <= 1 and abs(yy) <= 1: continue
            fc = 'east' if xx - xm == -2 else 'west' if xx - xm == 2 else 'south' if yy == -2 else 'north'
            v.set(xx, yy, top + 2, stairs('dark_oak', fc))
    for xx in range(xm - 1, xm + 2):
        for yy in range(-1, 2): v.set(xx, yy, top + 2, 'dark_oak_planks')
    v.set(xm, 0, top + 3, 'dark_oak_slab[type=bottom]')
    # Rueckwand: Kranz aus Schilden (Sperrholz) und Zierbalken
    for y in range(-8, 9):
        v.set(L0 + 1, y, H - 2, 'stripped_dark_oak_log[axis=z]')
    v.verbinde()
    return v, (L0, L1, Y0, Y1)


# ------------------------------------------------------------------ Palisade, Tor, Zaun
def ringlinie(r0, dicke=1.0):
    zellen = []
    for z in range(CZ - WIN, CZ + WIN + 1):
        for x in range(CX - WIN, CX + WIN + 1):
            rp, _ = rprime(x - CX, z - CZ)
            if r0 <= rp < r0 + dicke: zellen.append((x, z, rp))
    return zellen


def palisade(torb=4):
    """Pfahlwand: Hoehe, Holzart und Fuss wechseln, Querbalken, Steinfuss, spitze und abgeflachte Kronen."""
    n = 0
    r = random.Random(61)
    arten = ['spruce_log[axis=y]', 'spruce_log[axis=y]', 'dark_oak_log[axis=y]', 'stripped_spruce_log[axis=y]', 'oak_log[axis=y]', 'spruce_log[axis=y]']
    fuss = ['cobblestone', 'mossy_cobblestone', 'stone_bricks', 'andesite', 'cobblestone']
    zellen = ringlinie(PAL_R, 1.8)
    for (x, z, rp) in zellen:
        u, w = x - CX, z - CZ
        if u > 0 and abs(w - rw(u)) <= torb + 0.5: continue
        g = boden(x, z)
        hh = 5 + (1 if r.random() < .35 else 0) + (1 if r.random() < .15 else 0)
        art = r.choice(arten)
        setb(x, g, z, r.choice(fuss))
        for k in range(1, hh + 1):
            setb(x, g + k, z, art)
        t = r.random()
        if t < .4: setb(x, g + hh + 1, z, 'spruce_fence'); SPITZEN.add((x, g + hh + 1, z))
        elif t < .55: setb(x, g + hh + 1, z, 'spruce_slab[type=bottom]')
        # Querbalken an der Innenflaeche
        if rp < PAL_R + 0.9:
            ax = 'z' if abs(u) > abs(w) else 'x'
            for kz in (2, 4):
                if r.random() < .9: setb(x, g + kz, z, 'dark_oak_log[axis=%s]' % ax)
        n += 1
    # Laternen an Pfosten, Banner-Stangen sparsam
    for (x, z, rp) in zellen[::23]:
        u, w = x - CX, z - CZ
        if u > 0 and abs(w - rw(u)) <= torb + 2: continue
        g = boden(x, z)
        tm = max((yy for yy in range(g + 4, g + 10) if (x, yy, z) in W), default=None)
        if tm is not None:
            setb(x, tm, z, 'spruce_fence'); SPITZEN.add((x, tm, z))   # Laterne braucht einen vollen Block oder Zaun darunter, keine Halbplatte
            setb(x, tm + 1, z, 'lantern[hanging=false]')
    return n


def wehrgang(torb=4):
    """Laufsteg an der Innenseite der Palisade (Y = Boden + 4) mit Leitern; Bruecke am Tor."""
    band = {}
    for z in range(CZ - WIN, CZ + WIN + 1):
        for x in range(CX - WIN, CX + WIN + 1):
            rp, _ = rprime(x - CX, z - CZ)
            if PAL_R - 2.4 <= rp < PAL_R:
                u, w = x - CX, z - CZ
                if u > 0 and abs(w - rw(u)) <= torb + 1: continue
                band[(x, z)] = rp
    for (x, z), rp in band.items():
        g = boden(x, z)
        setb(x, g + 4, z, 'spruce_planks' if (x + z) % 3 else 'dark_oak_planks')
        for k in range(1, 4):
            if (x, g + k, z) not in W: pass
    # Leitern: an zwoelf Stellen, Platte dort offen; Ruecken ist die Palisade
    kandidaten = []
    for ang in np.linspace(0, 2 * math.pi, 48, endpoint=False):
        du, dw = kontur(ang, PAL_R - 1.0)
        x = int(round(CX + du)); z = int(round(CZ + dw))
        if du > 0 and abs(dw - rw(du)) <= torb + 4: continue
        kandidaten.append((x, z))
    n = 0
    for (x, z) in kandidaten[::4]:
        # Palisadenzelle in Richtung nach aussen suchen
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            px, pz = x + d[0], z + d[1]
            g = boden(x, z)
            if (px, g + 3, pz) in W and 'log' in W[(px, g + 3, pz)] and (x, z) in band:
                face = {(1, 0): 'west', (-1, 0): 'east', (0, 1): 'north', (0, -1): 'south'}[d]
                for k in range(1, 5):
                    setb(x, g + k, z, 'ladder[facing=%s]' % face)
                n += 1
                break
    # Bruecke ueber dem Tor
    for x in range(CX + 90, CX + 160):
        c = int(round(rw(x - CX)))
        for dz in range(c - torb - 1, c + torb + 2):
            rp, _ = rprime(x - CX, dz)
            if PAL_R - 2.4 <= rp < PAL_R + 1.8:
                setb(x, boden(x, CZ + dz) + 4, CZ + dz, 'spruce_planks')
    return n


GATE_U = None
def torhaus():
    """Tor: zwei Rundtuerme, Torbogen aus Schwarzeichenstaemmen, Banner, Laternen, offene Torfluegel."""
    global GATE_U
    ug = None
    for uu in range(150, 60, -1):
        rp, _ = rprime(float(uu), rw(uu))
        if PAL_R <= rp < PAL_R + 1.8: ug = uu; break
    assert ug is not None
    GATE_U = ug
    for k, sgn in enumerate((-1, 1)):
        v = BR.rundturm(20 + k)
        yc = CZ + int(round(rw(ug))) + sgn * 8
        xc = CX + ug + 1
        g = max(boden(xc + dx, yc + dz) for dx in (-4, 4) for dz in (-4, 4))
        setze(v, xc, yc, g)
    # Bogen und Torfluegel
    c = CZ + int(round(rw(ug)))
    xc = CX + ug
    g0 = boden(xc, c)
    for dz in (-3, 3):
        for kx in (0, 1):
            for k in range(1, 8): setb(xc + kx, g0 + k, c + dz, 'dark_oak_log[axis=y]' if k < 7 else 'stripped_dark_oak_log[axis=y]')
    for dz in range(-3, 4):
        for kx in (0, 1):
            setb(xc + kx, g0 + 8, c + dz, 'dark_oak_log[axis=z]')
            setb(xc + kx, g0 + 9, c + dz, 'spruce_planks')
    for dz in (-2, 2):
        setb(xc + 1, g0 + 7, c + dz, stairs('dark_oak', 'south' if dz > 0 else 'north', 'top'))
    setb(xc + 1, g0 + 7, c + 3, 'dark_oak_planks') if False else None
    # Torfluegel (offen, an die Pfosten geklappt)
    for k in range(1, 5):
        setb(xc, g0 + k, c - 3 - 1, 'spruce_planks'); setb(xc, g0 + k, c + 3 + 1, 'spruce_planks')
    # Banner und Laternen am Torbogen
    for kx in (0, 1):                                  # Banner haengen an den Innenseiten der Torpfosten
        setb(xc + kx, g0 + 5, c - 2, 'green_wall_banner[facing=south]'); setb(xc + kx, g0 + 5, c + 2, 'green_wall_banner[facing=north]')
    setb(xc, g0 + 7, c, 'chain[axis=y]'); setb(xc, g0 + 6, c, 'lantern[hanging=true]')
    # Wehrgang-Bruecke ueber dem Tor
    for dz in range(-8, 9):
        setb(xc, g0 + 4 + 0, c + dz, 'spruce_planks') if abs(dz) > 3 else None
    return ug


LATERNEN = []     # (x, Boden, z, Armrichtung) der Strassenlaternen, fuer die Abnahmepruefung
ZAUN = set()      # Pfosten des Gipfelzauns (werden am Ende verbunden)
SPITZEN = set()   # Pfahlspitzen der Palisade: stehen absichtlich einzeln


def zaun_verbinden():
    for (x, y, z) in ZAUN:
        if W.get((x, y, z), '').split('[')[0] != 'spruce_fence': continue
        pr = []
        for s, dx, dz in (('east', 1, 0), ('north', 0, -1), ('south', 0, 1), ('west', -1, 0)):
            nb = W.get((x + dx, y, z + dz))
            ok = nb.startswith('spruce_fence') if nb is not None else y <= boden(x + dx, z + dz)
            pr.append('%s=%s' % (s, 'true' if ok else 'false'))
        W[(x, y, z)] = 'spruce_fence[%s,waterlogged=false]' % ','.join(pr)


def mauern_und_scheiben():
    """Endgueltige Verbindungszustaende aller Mauern und Glasscheiben, nachdem alles gesetzt ist."""
    R = (('east', 1, 0), ('north', 0, -1), ('south', 0, 1), ('west', -1, 0))
    nicht_voll = ('air', 'lantern', 'chain', 'short_grass', 'tall_grass', 'fern', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium')
    def fest(x, y, z):
        b = W.get((x, y, z))
        if b is None: return y <= boden(x, z)
        n = b.split('[')[0]
        return not (n in nicht_voll or n.endswith(('_stairs', '_slab', '_door', '_trapdoor', '_fence', '_fence_gate', '_leaves', '_banner', '_sign', '_carpet', 'candle', 'torch')))
    for (x, y, z), b in list(W.items()):
        n = b.split('[')[0]
        if n.endswith('_wall') and not n.endswith(('_wall_sign', '_wall_banner')):
            s = {k for k, dx, dz in R if fest(x + dx, y, z + dz)}
            oben = W.get((x, y + 1, z), 'air')
            up = not (s in ({'north', 'south'}, {'east', 'west'}) and oben == 'air')
            W[(x, y, z)] = '%s[%s,up=%s,waterlogged=false]' % (n, ','.join('%s=%s' % (k, 'low' if k in s else 'none') for k, _, _ in R), 'true' if up else 'false')
        elif n.endswith('glass_pane'):
            s = {k for k, dx, dz in R if fest(x + dx, y, z + dz)}
            # ein Fenster liegt in genau einer Wandebene: die Achse mit den meisten Anschluessen gewinnt
            ow = len(s & {'east', 'west'}); ns = len(s & {'north', 'south'})
            achse = ('east', 'west') if ow >= ns else ('north', 'south')
            W[(x, y, z)] = '%s[%s,waterlogged=false]' % (n, ','.join('%s=%s' % (k, 'true' if k in achse else 'false') for k, _, _ in R))


def oberer_zaun():
    """Niedriger Holzzaun mit Pfosten am Gipfelrand, Luecken an Treppe und Wegen."""
    zellen = []
    for (x, z, rp) in ringlinie(TOP_R, 1.3):
        u, w = x - CX, z - CZ
        if u > 0 and abs(w - rw(u)) <= 3: continue
        zellen.append((x, z))
    ring = set(zellen)
    for (x, z) in sorted(ring):                              # schraege Stellen: Zwischenpfosten, sonst beruehren sich die Pfosten nur ueber Eck
        for dx, dz in ((1, 1), (1, -1)):
            if (x + dx, z + dz) in ring and (x + dx, z) not in ring and (x, z + dz) not in ring:
                ring.add((x + dx, z))
    for (x, z) in sorted(ring):
        g = boden(x, z)
        nachbarn = [boden(x + dx, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + dx, z + dz) in ring]
        top = max([g] + nachbarn) + 1                        # Hoehenstufe: Pfosten hochziehen, bis er den hoeheren Nachbarn trifft
        if (x * 3 + z * 5) % 4 == 0: top = max(top, g + 2)
        for y in range(g + 1, top + 1):
            setb(x, y, z, 'spruce_fence'); ZAUN.add((x, y, z))
        if (x * 3 + z * 5) % 4 == 0 and (x + z) % 3 == 0: setb(x, top + 1, z, 'lantern[hanging=false]')


# ------------------------------------------------------------------ Strassen
def pfad_block(x, z, g, blk):
    """Bodenbelag setzen und den Bewuchs darueber entfernen."""
    if (x, z) in OCC or any((x, yy, z) in W for yy in (g, g + 1, g + 2)): return      # nie durch Gebaeude oder Bauteile
    setb(x, g, z, blk)
    setb(x, g + 1, z, 'air', False); setb(x, g + 2, z, 'air', False)


def lampe(x, z, g, arm):
    """Strassenlaterne setzen: Pfostenspalte und Armspalte muessen frei sein (kein Block von g+1 bis g+7), der Boden dort eben (hoechstens 1 Block Unterschied),
    kein Wasser. Das Umfeld ausserhalb dieser beiden Spalten darf Hang, Pfad oder Mauer sein."""
    dx, dy = {'east': (1, 0), 'west': (-1, 0), 'north': (0, -1), 'south': (0, 1)}[arm]
    for (cx_, cz_) in ((x, z), (x + dx, z + dy)):
        if any((cx_, yy, cz_) in W for yy in range(g + 1, g + 8)): return False
        if abs(boden(cx_, cz_) - g) > 1: return False
        if BACH[0][cz_ - (CZ - WIN), cx_ - (CX - WIN)] > -900: return False
    for (cx_, cz_) in ((x, z), (x + dx, z + dy)):               # Abstand zu Gebaeuden und Bauteilen: 2 Bloecke ringsum frei
        for a in range(-2, 3):
            for c in range(-2, 3):
                if any(W.get((cx_ + a, yy, cz_ + c), 'air') != 'air' and W[(cx_ + a, yy, cz_ + c)].split('[')[0] not in _PFL for yy in range(g + 2, g + 7)): return False
    LATERNEN.append((x, g, z, dx, dy))
    v = BR.lampe_vox(arm, x * 31 + z * 17)
    for (ddx, ddy, dz), b in v.b.items():
        setb(x + ddx, g + 1 + dz, z + ddy, b)
    return True


def strasse():
    """Hauptstrasse als Kurve: Stufen auf den Rampen, Kies, Pflaster und Spurrillen, unregelmaessiger Rand."""
    r = random.Random(77)
    letzte = {}
    for uu in range(226, 27, -1):
        if BRU and BRU[0] <= uu <= BRU[1]: continue                          # dort liegt die Bruecke
        c = rw(uu)
        c0 = int(round(c))
        br = 2 + (1 if math.sin(uu / 7.0) > 0.3 else 0)
        for ww in range(c0 - br - 1, c0 + br + 2):
            d = abs(ww - c)
            if d > br + 0.2:
                if r.random() < .4 and d < br + 1.2:
                    x, z = CX + uu, CZ + ww
                    pfad_block(x, z, boden(x, z), r.choice(['coarse_dirt', 'dirt_path', 'gravel']))
                continue
            x, z = CX + uu, CZ + ww
            if BACH[0][z - (CZ - WIN), x - (CX - WIN)] > -900: continue       # nie ins Wasser bauen
            g = boden(x, z)
            if uu <= 150:
                g1 = boden(x + 1, z)
                if (x, z) in OCC or any((x, yy, z) in W for yy in (g, g + 1, g + 2)): continue
                if g > g1 and uu > 20:
                    setb(x, g, z, 'cobblestone_stairs[facing=west,half=bottom,shape=straight]')   # Aufstieg nach Westen, zum Hang hin
                    setb(x, g + 1, z, 'air', False); setb(x, g + 2, z, 'air', False)
                    continue
            rut = abs(ww - c0) in (1,) and uu % 2 == 0
            b = r.choice(['coarse_dirt', 'gravel', 'gravel', 'cobblestone', 'dirt_path', 'dirt_path', 'mossy_cobblestone', 'stone']) if not rut else 'coarse_dirt'
            if d > br - 1 and r.random() < .35: b = 'dirt_path'
            pfad_block(x, z, g, b)
        if uu % 11 == 0 and uu < FURT_U - 6:
            for sg in (-1, 1):
                ww = c0 + sg * (br + 2)
                x, z = CX + uu, CZ + ww
                if BACH[0][z - (CZ - WIN), x - (CX - WIN)] < -900:
                    lampe(x, z, boden(x, z), 'west' if sg > 0 else 'east') if False else lampe(x, z, boden(x, z), 'north' if sg > 0 else 'south')


BRU = None
def bruecke():
    """Holzbruecke ueber den Snowbourn an der Stelle der Strasse: Deck 5 Bloecke breit auf Uferhoehe, Pfaehle bis zum Bachbett,
    Gelaender aus Zaun mit Pfosten und Laternen, Widerlager aus Bruchstein an beiden Ufern."""
    global BRU
    WLb = BACH[0]
    cs = lambda u: int(round(rw(u)))
    wat = lambda u, dz=0: WLb[CZ + cs(u) + dz - (CZ - WIN), CX + u - (CX - WIN)] > -900
    ws = [u for u in range(FURT_U - 30, FURT_U + 31) if any(wat(u, d) for d in (-2, 0, 2))]
    if not ws:
        BRU = None; return
    u0, u1 = min(ws) - 2, max(ws) + 2
    BRU = (u0, u1)
    yd = max(boden(CX + u, CZ + cs(u) + d) for u in (u0 - 1, u0, u1, u1 + 1) for d in (-2, 0, 2))
    wmax = max(int(WLb[CZ + cs(u) + d - (CZ - WIN), CX + u - (CX - WIN)]) for u in ws for d in (-2, 0, 2) if wat(u, d))
    yd = max(yd, wmax + 2)                                  # Deck immer ueber dem Wasser
    r = random.Random(91)
    rail = Vox()
    for u in range(u0, u1 + 1):
        c = cs(u)
        for d in range(-2, 3):
            x, z = CX + u, CZ + c + d
            setb(x, yd, z, r.choice(['spruce_planks', 'spruce_planks', 'dark_oak_planks', 'oak_planks']) if (u - u0) % 4 else 'stripped_dark_oak_log[axis=z]')
            setb(x, yd + 1, z, 'air', False); setb(x, yd + 2, z, 'air', False); setb(x, yd + 3, z, 'air', False)
            # Unterbau: Widerlager an den Ufern, sonst offen
            if u <= u0 + 1 or u >= u1 - 1:
                for y in range(boden(x, z) + 1, yd):
                    setb(x, y, z, r.choice(['cobblestone', 'mossy_cobblestone', 'stone_bricks']))
        for d in (-3, 3):
            x, z = CX + u, CZ + c + d
            g = boden(x, z)
            for y in range(g + 1, yd):
                if g < yd - 1 and (u <= u0 + 1 or u >= u1 - 1): setb(x, y, z, 'cobblestone')
            rail.b[(x, z, yd)] = 'spruce_planks'                     # Auflage des Gelaenders
            rail.b[(x, z, yd + 1)] = 'spruce_fence'
        if (u - u0) % 3 == 1:                                         # Pfaehle bis zum Bachbett
            for d in (-2, 2):
                x, z = CX + u, CZ + c + d
                if wat(u, d):
                    for y in range(boden(x, z), yd): setb(x, y, z, 'stripped_spruce_log[axis=y]')
    # Pfosten am Gelaender: alle 4 Bloecke ein Stamm, an den Enden mit Laterne
    for u in list(range(u0, u1 + 1, 4)) + [u1]:
        c = cs(u)
        for d in (-3, 3):
            x, z = CX + u, CZ + c + d
            rail.b[(x, z, yd + 1)] = 'dark_oak_log[axis=y]'; rail.b[(x, z, yd + 2)] = 'dark_oak_log[axis=y]'
            if u in (u0, u1) or u == list(range(u0, u1 + 1, 4))[len(range(u0, u1 + 1, 4)) // 2]:
                rail.b[(x, z, yd + 3)] = 'lantern[hanging=false]'
    rail.verbinde()
    for (x, z, y), b in rail.b.items(): setb(x, y, z, b)
    print('Bruecke u %d..%d, Deck Y %d' % (u0, u1, yd))


def ringwege():
    """Pfade in der Ringmitte, geschwungen durch Rauschen; Strassenlaternen mit Arm; keine Pfade durch Gebaeude."""
    r = random.Random(33)
    for (lo, hi) in RINGE[:3]:
        rm = (lo + hi) / 2
        ph = r.uniform(0, 6.28)
        for ang in np.linspace(0, 2 * math.pi, 2400, endpoint=False):
            off = 3.0 * math.sin(5 * ang + ph) + 1.6 * math.sin(9 * ang + 2 * ph)
            du, dw = kontur(ang, rm + off)
            x = int(round(CX + du)); z = int(round(CZ + dw))
            if (x, z) in OCC: continue
            if abs(z - CZ - rw(x - CX)) <= 4 and x > CX: continue
            for dx in (0, 1):
                xx = x + dx
                if (xx, z) in OCC: continue
                g = boden(xx, z)
                pfad_block(xx, z, g, random.Random(xx * 17 + z).choice(['gravel', 'dirt_path', 'dirt_path', 'coarse_dirt', 'cobblestone']))
    # Laternen entlang der Ringe
    for (lo, hi) in RINGE[:3]:
        rm = (lo + hi) / 2
        for ang in np.linspace(0, 2 * math.pi, 40, endpoint=False):
            du, dw = kontur(ang, rm - 2.5)
            x = int(round(CX + du)); z = int(round(CZ + dw))
            if (x, z) in OCC or abs(z - CZ - rw(x - CX)) <= 5 and x > CX: continue
            if any((x + a, z + b) in OCC for a in (-1, 0, 1) for b in (-1, 0, 1)): continue
            lampe(x, z, boden(x, z), 'east' if abs(du) < abs(dw) else 'north')


# ------------------------------------------------------------------ Haeuser
def platz_frei(rect, belegt):
    x0, z0, x1, z1 = rect
    for (a0, b0, a1, b1) in belegt:
        if x0 < a1 + 2 and x1 > a0 - 2 and z0 < b1 + 2 and z1 > b0 - 2: return False
    return True


STAT = collections.Counter()
_ZC = {}
def zvar(name, var, dreh):
    k = (name, var, dreh)
    if k not in _ZC:
        o = katalog.erzeuge(katalog.finde(name), var)
        x0, y0, z0, x1, y1, z1 = o.grenzen()
        mx, my = (x0 + x1) // 2, (y0 + y1) // 2
        p = Vox(); p.b = {(x - mx, y - my, z): b for (x, y, z), b in o.b.items()}; p.be = [(x - mx, y - my, z, t) for (x, y, z, t) in o.be]
        q = p.gedreht(dreh)
        _ZC[k] = (q, q.grenzen())
    return _ZC[k]
BAUTEN = {
    'langhaus': lambda s_: BR.langhaus(s_),
    'wirtshaus': lambda s_: BR.langhaus(s_, L=21, B=10, dach_art='schindel_dunkel'),
    'kate': lambda s_: BR.kate(s_),
    'stall': lambda s_: BR.stall(s_, boxen=5),
    'stall3': lambda s_: BR.stall(s_, boxen=3),
    'speicher': lambda s_: BR.speicher(s_),
    'schmiede': lambda s_: BR.schmiede(s_),
    'koppel': lambda s_: BR.koppel(s_, R=7),
    'brunnen': lambda s_: BR.brunnen(s_),
}
_ZB = {}
def zvar_b(name, seed, dreh):
    k = (name, seed, dreh)
    if k not in _ZB:
        o = BAUTEN[name](seed)
        x0, y0, z0, x1, y1, z1 = o.grenzen()
        mx, my = (x0 + x1) // 2, (y0 + y1) // 2
        p = Vox(); p.b = {(x - mx, y - my, z): b for (x, y, z), b in o.b.items()}; p.be = [(x - mx, y - my, z, t) for (x, y, z, t) in o.be]
        q = p.gedreht(dreh)
        _ZB[k] = (q, q.grenzen())
    return _ZB[k]


def haeuser(reserviert):
    belegt = list(reserviert)
    plan = {
        0: ['wirtshaus', 'schmiede', 'langhaus', 'langhaus', 'stall3', 'kate', 'langhaus', 'kate', 'kate', 'speicher', 'langhaus', 'kate'],
        1: ['langhaus'] * 9 + ['kate'] * 4 + ['speicher'] * 3 + ['stall3'],
        2: ['langhaus'] * 10 + ['kate'] * 6 + ['speicher'] * 3 + ['stall3'] * 2 + ['schmiede'],
        3: ['stall', 'stall', 'koppel', 'koppel', 'koppel', 'speicher', 'speicher', 'kate', 'kate', 'stall3', 'koppel'],
    }
    gesetzt = []
    for k, (lo, hi) in enumerate(RINGE):
        rm = (lo + hi) / 2.0
        r0 = random.Random(77 + k)
        liste = list(plan[k])
        gross = [n for n in liste if n in ('wirtshaus', 'stall', 'schmiede', 'langhaus')]
        klein = [n for n in liste if n not in gross]
        for name in gross + klein:                      # grosse zuerst, kleine fuellen die Luecken
            ok = False
            ai = list(np.linspace(0, 2 * math.pi, 500, endpoint=False)); r0.shuffle(ai)
            for ang in ai:
                var = r0.randrange(1, 9999)
                du, dw = kontur(ang, rm)
                px = int(round(CX + du)); pz = int(round(CZ + dw))
                u, w = px - CX, pz - CZ
                if abs(u) >= abs(w): dreh = 1 if u > 0 else 3
                else: dreh = 0 if w < 0 else 2
                q, (a0, b0, c0, a1, b1, c1) = zvar_b(name, var, dreh)
                rect = (px + a0, pz + b0, px + a1, pz + b1)
                ecken_ok = True
                for (ex, ez) in ((rect[0], rect[1]), (rect[2], rect[1]), (rect[0], rect[3]), (rect[2], rect[3]), (px, pz)):
                    rp, _ = rprime(ex - CX, ez - CZ)
                    tol = 3.0 if name in ('stall', 'stall3', 'koppel') else -0.5
                    if not (lo - tol <= rp <= hi + tol): ecken_ok = False
                if not ecken_ok: STAT['ecke'] += 1; continue
                # Strassenstreifen (Kurve) und Brunnenplatz frei halten
                if any(abs(zz - CZ - rw(xx - CX)) < 8 for xx in range(rect[0], rect[2] + 1, 2) for zz in (rect[1], rect[3], (rect[1] + rect[3]) // 2) if xx > CX + 15 and xx < CX + 215): STAT['strasse'] += 1; continue
                if not platz_frei(rect, belegt): STAT['belegt'] += 1; continue
                if any((xx, zz) in PALZ for xx in range(rect[0] - 1, rect[2] + 2) for zz in range(rect[1] - 1, rect[3] + 2)): STAT["palisade"] += 1; continue
                g = boden(px, pz)
                tolg = 2 if name in ('stall', 'stall3', 'koppel') else 0
                if any(abs(boden(ex, ez) - g) > tolg for ex in (rect[0], rect[2]) for ez in (rect[1], rect[3])): STAT['flach'] += 1; continue
                belegt.append(rect)
                setze(q, px, pz, g)
                gesetzt.append((name, px - CX, pz - CZ, g))
                ok = True
                break
            if not ok: print('  kein Platz:', name, 'Ring', k)
    return gesetzt, belegt


# ------------------------------------------------------------------ Baeume im Ort und am Bach
def baeume(belegt):
    r = random.Random(4242)
    names = ['Baum: Eiche', 'Baum: Buche', 'Baum: Birke', 'Baum: Eiche', 'Baum: Birke']
    n = 0
    versuche = 0
    while n < 34 and versuche < 4000:
        versuche += 1
        zone = r.random()
        if zone < 0.7:
            rp_t = r.uniform(38, 118); ang = r.uniform(0, 6.283)
            du, dw = kontur(ang, rp_t)
        else:
            du, dw = r.uniform(-200, 200), 0
            idx = None
            continue
        px, pz = int(CX + du), int(CZ + dw)
        u, w = du, dw
        if u > 0 and abs(w) < 9: continue
        rp, _ = rprime(u, w)
        # nur in flachen Ringen, nicht im Gipfel-Bereich vor Meduseld
        if rp < 33: continue
        if any(lo + 1 <= rp <= hi - 1 for (lo, hi) in RINGE) is False: continue
        name = r.choice(names)
        var = r.randrange(katalog.finde(name)['n'])
        q, (a0, b0, c0, a1, b1, c1) = zvar(name, var, 0)
        rect = (px + a0, pz + b0, px + a1, pz + b1)
        rr = [rprime(ex - CX, ez - CZ)[0] for ex in (rect[0], rect[2]) for ez in (rect[1], rect[3])]
        if not all(any(lo + 0.5 <= v_ <= hi - 0.5 for (lo, hi) in RINGE) for v_ in rr): continue
        if any(rect[0] <= x_ <= rect[2] and rect[1] <= z_ <= rect[3] for (x_, z_) in ((CX + 20, CZ),)): continue
        if not platz_frei(rect, belegt): continue
        g = boden(px, pz)
        if any(boden(ex, ez) != g for ex in (rect[0], rect[2]) for ez in (rect[1], rect[3])): continue
        if any((x_, z_) in OCC for x_ in range(rect[0], rect[2] + 1) for z_ in range(rect[1], rect[3] + 1)): continue
        belegt.append(rect)
        setze(q, px, pz, g, fundament=False)
        n += 1
    # Weiden und Erlen am Bach
    WLb, FBb, WNb, LVb = BACH
    _dist = _ndi.distance_transform_edt(WLb < -900)
    zs, xs = np.nonzero((WLb < -900) & (_dist >= 4) & (_dist <= 9) & (np.abs(np.arange(WLb.shape[1])[None, :] - WIN) < WIN - 10) & (np.abs(np.arange(WLb.shape[0])[:, None] - WIN) < WIN - 10))
    cand = list(zip(xs, zs)); r.shuffle(cand)
    m = 0
    for (xi, zi) in cand:
        if m >= 40: break
        px, pz = xi - WIN + CX, zi - WIN + CZ
        name = r.choice(['Baum: Weide', 'Baum: Weide', 'Baum: Birke'])
        var = r.randrange(katalog.finde(name)['n'])
        q, (a0, b0, c0, a1, b1, c1) = zvar(name, var, 0)
        rect = (px + a0, pz + b0, px + a1, pz + b1)
        if not platz_frei(rect, belegt): continue
        gg = boden(px, pz)
        if any(boden(ex, ez) != gg for ex in (rect[0], rect[2]) for ez in (rect[1], rect[3])): continue     # Baum nur auf ebenem Boden, sonst schweben Wurzeln
        if any((x_, z_) in OCC for x_ in range(rect[0] - 1, rect[2] + 2) for z_ in range(rect[1] - 1, rect[3] + 2)): continue
        belegt.append(rect)
        setze(q, px, pz, boden(px, pz), fundament=False); m += 1
    print('Baeume', n, 'am Bach', m)


# ------------------------------------------------------------------ Bewuchs der Flaechen
def bewuchs():
    """Bodenbewuchs: Gras, Blumen, Farn und Struecher auf den Hangflaechen und im ganzen Umfeld bis zum Fensterrand."""
    r = random.Random(555)
    for z in range(CZ - WIN, CZ + WIN + 1):
        for x in range(CX - WIN, CX + WIN + 1):
            if (x, z) in OCC: continue
            u, w = x - CX, z - CZ
            rp, rr = rprime(u, w)
            in_hh = u > 140 and any(math.hypot(u - mu, w - mw) < mr + 1 for (mu, mw, mr, mh) in HUEGEL)
            if BACH[0][z - (CZ - WIN), x - (CX - WIN)] > -900: continue
            g = boden(x, z)
            if (x, g + 1, z) in W: continue
            if W.get((x, g, z)) is not None and not W[(x, g, z)].startswith(('grass_block', 'dirt', 'podzol', 'moss_block', 'coarse_dirt')): continue
            q = r.random()
            if in_hh:
                if q < 0.45: setb(x, g + 1, z, r.choice(['oxeye_daisy', 'azure_bluet', 'lily_of_the_valley', 'oxeye_daisy']), False)
                elif q < 0.6: setb(x, g + 1, z, 'short_grass', False)
            elif rp < 135:
                # Ort und Umfeld: dichter als das Grundrauschen
                if q < 0.30: setb(x, g + 1, z, 'short_grass', False)
                elif q < 0.34: setb(x, g + 1, z, 'tall_grass[half=lower]', False); setb(x, g + 2, z, 'tall_grass[half=upper]', False)
                elif q < 0.36: setb(x, g + 1, z, r.choice(['dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium']), False)
                elif q < 0.365: setb(x, g + 1, z, r.choice(['fern', 'large_fern[half=lower]']), False) if False else setb(x, g + 1, z, 'fern', False)
                elif q < 0.37 and any(lo + 0.3 < rp < lo + 2 for lo in (37, 61, 84)): setb(x, g + 1, z, 'sweet_berry_bush[age=3]', False)


def mauern():
    """Niedrige Stuetzmauern (Natursteinmix) mit Luecken am oberen Rand der Terrassenboeschungen, Buesche am Fuss."""
    r = random.Random(808)
    for top in (31, 55, 79, 101):
        for (x, z, rp) in ringlinie(float(top) - 0.6, 1.2):
            if (x, z) in OCC: continue
            u, w = x - CX, z - CZ
            if u > 0 and abs(w - rw(u)) <= 5: continue
            if r.random() < .38: continue
            g = boden(x, z)
            if (x, g + 1, z) in W: continue
            setb(x, g + 1, z, r.choice(['cobblestone_wall', 'mossy_cobblestone_wall', 'stone_brick_wall', 'cobblestone_wall']))
            if r.random() < .15: setb(x, g + 2, z, r.choice(['lantern[hanging=false]', 'azalea', 'flowering_azalea']))
    for foot in (37, 61, 84):
        for (x, z, rp) in ringlinie(float(foot) + 0.3, 1.0):
            if (x, z) in OCC: continue
            u, w = x - CX, z - CZ
            if u > 0 and abs(w - rw(u)) <= 6: continue
            if r.random() < .10:
                g = boden(x, z)
                if (x, g + 1, z) in W: continue
                setb(x, g + 1, z, 'oak_leaves[persistent=true,distance=1]'); setb(x, g + 2, z, 'oak_leaves[persistent=true,distance=1]') if r.random() < .5 else None


# ------------------------------------------------------------------ Sonstiges auf dem Gipfel
def gipfel(sm_hall):
    r = random.Random(9)
    # zwei Brunnen auf dem Gipfel, Fahnenmasten mit gruenen Wimpeln, Bank und Futtertrog vor der Halle
    rects = []
    for sd, sg in ((3, -1), (4, 1)):
        gefunden = None
        for dz in (24, 26, 28, 30, 22, 32, 34):
            for dx in (-8, -2, 6, 14, -14, 22):
                x, z = CX + dx, CZ + sg * dz
                g = boden(x, z)
                if any(abs(boden(x + i, z + j) - g) > 1 for i in (-5, 0, 5) for j in (-5, 0, 5)): continue
                if any((x + i, z + j) in OCC or (x + i, z + j) in W for i in range(-6, 7) for j in range(-6, 7)): continue
                if rprime(x - CX, z - CZ)[0] > 30: continue
                gefunden = (x, z); break
            if gefunden: break
        if not gefunden: print('Brunnen: kein Platz'); continue
        x, z = gefunden
        v = BR.brunnen(sd)
        setze(v, x, z, boden(x, z))
        rects.append((x - 6, z - 6, x + 6, z + 6))
        print('Brunnen bei u %d w %d' % (x - CX, z - CZ))
    for (dx, dz) in ((27, -10), (27, 10), (-28, 0)):
        x, z = CX + dx, CZ + dz
        g = boden(x, z)
        for k in range(1, 10): setb(x, g + k, z, 'stripped_spruce_log[axis=y]' if k < 8 else 'spruce_fence')
        for k, (a, b) in enumerate(((1, 9), (2, 9), (3, 9), (1, 8), (2, 8), (1, 7))):
            setb(x + a, g + b, z, 'green_wool' if (a + b) % 3 else 'white_wool')
        setb(x, g, z, 'cobblestone')
    return rects


# ------------------------------------------------------------------ Pruefung auf schwebende Teile
def _stuetze(x, y, z):
    b = W.get((x, y, z))
    if b is None: return y <= boden(x, z)
    return not frei(b) and 'slab[type=bottom]' not in b and not b.startswith(('lantern', 'candle', 'flower_pot'))


def validiere():
    """Entfernt Ketten, Laternen, Kerzen, Toepfe und Teppiche ohne Halt und meldet sie. Ketten brauchen oben einen festen Block."""
    weg = []
    for (x, y, z), b in list(W.items()):
        n = b.split('[')[0]
        if n.startswith('candle') or n in ('flower_pot', 'campfire') or n.endswith('carpet') or n.endswith('pressure_plate') or (n == 'lantern' and 'hanging=true' not in b):
            if n == 'lantern' and 'hanging=true' in b: continue
            if not _stuetze(x, y - 1, z): weg.append(((x, y, z), b))
        elif n == 'chain':
            yy = y
            while W.get((x, yy + 1, z), '').startswith('chain'): yy += 1
            if W.get((x, y - 1, z), '').startswith('chain'): continue       # nur das oberste Glied pruefen
            if not _stuetze(x, yy + 1, z) and not W.get((x, yy + 1, z), '').startswith(('spruce_fence', 'iron_bars')): weg.append(((x, y, z), b))
        elif n == 'lantern' and 'hanging=true' in b:
            ob = W.get((x, y + 1, z), '')
            if not (ob.startswith('chain') or _stuetze(x, y + 1, z) or ob.startswith(('spruce_fence', 'iron_bars'))): weg.append(((x, y, z), b))
    for (p, b) in weg:
        W.pop(p, None)
        # haengende Laterne mit entferntem Kettenglied: auch die Laterne darunter entfernen
        x, y, z = p
        while W.get((x, y - 1, z), '').startswith(('chain', 'lantern')) and ('hanging=true' in W.get((x, y - 1, z), '') or W.get((x, y - 1, z), '').startswith('chain')):
            y -= 1; W.pop((x, y, z), None)
    print('Pruefung: %d Teile ohne Halt entfernt' % len(weg))
    for p, b in weg[:20]: print('   ', p, b, 'unten:', W.get((p[0], p[1] - 1, p[2])), 'terrain', boden(p[0], p[2]))
    return len(weg)


_PFL = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'red_tulip', 'allium',
        'lily_of_the_valley', 'sweet_berry_bush', 'moss_carpet', 'air', 'dead_bush')


def schwebend():
    """Verbindungspruefung: Jeder gesetzte Block muss ueber Flaechenkontakt mit dem Boden oder dem Hang verbunden sein.
    Nicht verbundene Gruppen (schwebende Hoerner, Kronenreste, einzelne Ketten, Fallen ohne Halt) werden entfernt und gemeldet."""
    struct = {p for p, b in W.items() if b.split('[')[0] not in _PFL}
    seen = set(); q = collections.deque()
    for (x, y, z) in struct:
        if y <= boden(x, z) + 1 or any(boden(x + a, z + b) >= y for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            seen.add((x, y, z)); q.append((x, y, z))
    while q:
        x, y, z = q.popleft()
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            n = (x + d[0], y + d[1], z + d[2])
            if n in struct and n not in seen: seen.add(n); q.append(n)
    lose = struct - seen
    global _LOSE
    _LOSE = {p: W[p] for p in lose}
    for p in lose: W.pop(p, None)
    print('Verbindungspruefung: %d schwebende Bloecke entfernt' % len(lose))
    for p in sorted(lose)[:15]: print('    ', p, W.get(p) if p in W else _LOSE.get(p))
    return len(lose)


# ------------------------------------------------------------------ Hauptprogramm
def in_buckets():
    ec = collections.defaultdict(lambda: ([], []))
    for (x, y, z), b in W.items():
        ec[(x >> 4, z >> 4)][0].append((x, y, z, b))
    for (x, y, z, zl) in BE:
        ec[(x >> 4, z >> 4)][1].append((x, y, z, zl))
    return dict(ec)


def main(out):
    global SM
    t0 = time.time()
    Sb, SM, RA, hc = gelaende()
    print('Gelaende %.1f s, Smod %d..%d' % (time.time() - t0, SM.min(), SM.max()), flush=True)
    # Meduseld
    v, (L0, L1, Y0, Y1) = meduseld()
    hx, hz = CX - 2, CZ
    gH = boden(hx, hz)
    P = 3                                                      # Steinpodest unter der Halle (im Film steht sie auf einem Sockel)
    y0 = gH + P
    pm = ['stone_bricks', 'stone_bricks', 'mossy_stone_bricks', 'cobblestone', 'stone_bricks', 'andesite', 'cracked_stone_bricks']
    rr = random.Random(5)
    setze(v, hx, hz, y0, fundament=False)
    for x in range(L0 - 3, L1 + 5):
        for y in range(Y0 - 8, Y1 + 9):
            gg = boden(hx + x, hz + y)
            for yy in range(min(gg, y0 - P) + 1, y0):
                setb(hx + x, yy, hz + y, rr.choice(pm), False)
    for k in range(3):                                         # Freitreppe nach Osten, Stufen steigen nach Westen
        for y in range(-5, 6):
            wx_ = hx + L1 + 5 + k
            for yy in range(gH, y0 - k):
                setb(wx_, yy, hz + y, rr.choice(pm), False)
            setb(wx_, y0 - k, hz + y, 'stone_brick_stairs[facing=west,half=bottom,shape=straight,waterlogged=false]')
    for y in (-6, 6):                                          # Treppenwangen
        for k in range(3):
            for yy in range(gH, y0 - k + 1): setb(hx + L1 + 5 + k, yy, hz + y, 'stone_bricks', False)
            setb(hx + L1 + 5 + k, y0 - k + 1, hz + y, 'stone_brick_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]')
    res = [(hx + L0 - 4, hz + Y0 - 9, hx + L1 + 9, hz + Y1 + 9)]
    print('Meduseld bei', hx, hz, 'Y', gH, 'Podest', y0, flush=True)
    res += gipfel(None)
    n = palisade(); ug = torhaus(); oberer_zaun(); nl = wehrgang(); print('Leitern', nl)
    global PALZ
    BAUTEIL.update(p for p, b in W.items() if b != 'air')
    PALZ = set(OCC)                       # Pfahlwand, Tor, Wehrgang: Haeuser halten 4 Bloecke Abstand
    print('Palisade', n, 'Pfosten, Tor bei u', ug, flush=True)
    gesetzt, belegt = haeuser(res)
    print('Haeuser', len(gesetzt), dict(STAT), flush=True)
    mauern(); bruecke(); strasse(); ringwege(); baeume(belegt); bewuchs()
    for p in [p for p, b in W.items() if b.startswith('lantern')]:            # keine Laterne im Laub
        if any('leaves' in W.get((p[0] + dx, p[1] + dy, p[2] + dz), '') for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0))):
            W[p] = 'air'; print('Laterne im Laub entfernt', p)
    for (x, y, z) in [p for p, b in W.items() if b.startswith('lantern')]:    # auch Zufallsbuesche des Gelaendes nicht an Laternen
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0)):
            p = (x + dx, y + dy, z + dz)
            if p not in W and p[1] > boden(p[0], p[2]): W[p] = 'air'
    validiere()
    schwebend()
    zaun_verbinden()
    mauern_und_scheiben()
    print('Bloecke', len(W), flush=True)
    ec = in_buckets()
    os.makedirs(os.path.join(out, 'region'), exist_ok=True)
    x0, z0 = CX - WIN, CZ - WIN
    clear = {}
    for (rx, rz) in REGIONEN:
        A = RA[(rx, rz)]
        ax0, az0 = rx * 512 - E.MARG, rz * 512 - E.MARG
        n = E.NREG
        # Gelaende ins Regionsraster schreiben
        xs = np.arange(ax0, ax0 + n); zs = np.arange(az0, az0 + n)
        mx = (xs >= x0) & (xs < x0 + 2 * WIN + 1); mz = (zs >= z0) & (zs < z0 + 2 * WIN + 1)
        sub = SM[np.ix_(zs[mz] - z0, xs[mx] - x0)]
        A['S'][np.ix_(mz, mx)] = sub
        cm = np.zeros((n, n), bool)
        uu = xs[None, :] - CX; ww = zs[:, None] - CZ
        rp, _ = rprime(np.broadcast_to(uu, (n, n)).astype(float), np.broadcast_to(ww, (n, n)).astype(float))
        cm = rp < 138
        for (mu, mw, mr, mh) in HUEGEL:
            cm |= np.hypot(uu - mu, ww - mw) < mr + 4
        cm |= (np.abs(ww) <= 6) & (uu > 0) & (uu <= 230)
        # Rohan ist Grasland (Folde): offene Ebene um den Ort bis zum Fensterrand, dort ausgeduennt
        dd = np.hypot(uu, ww) + 0 * ww
        cm |= (dd < 200)
        A['clear'] = cm
        A['slope'][np.ix_(mz, mx)] = 0
        WLb, FBb, WNb, LVb = BACH
        sw = WLb[np.ix_(zs[mz] - z0, xs[mx] - x0)]
        m_ = sw > -900
        for key, arr in (('wl', sw), ('fb', FBb[np.ix_(zs[mz] - z0, xs[mx] - x0)]), ('wnear', WNb[np.ix_(zs[mz] - z0, xs[mx] - x0)])):
            cur = A[key][np.ix_(mz, mx)]
            if key == 'fb': A[key][np.ix_(mz, mx)] = np.maximum(cur, arr)
            else: A[key][np.ix_(mz, mx)] = np.where(arr > -900, arr, cur)
        A['wlev'][np.ix_(mz, mx)] = np.where(m_, LVb[np.ix_(zs[mz] - z0, xs[mx] - x0)], A['wlev'][np.ix_(mz, mx)])
        cl_ = A['clear']; cl_[np.ix_(mz, mx)] |= (FBb[np.ix_(zs[mz] - z0, xs[mx] - x0)] > 0)
        A['elem_chunks'] = ec
        t1 = time.time()
        chunks = {(cx, cz): E.build_chunk(A, cx, cz, rx, rz, 0) for cz in range(32) for cx in range(32)}
        p = os.path.join(out, 'region', 'r.%d.%d.mca' % (rx, rz))
        E.write_region(p, chunks)
        print('r.%d.%d.mca %.1f MB, %.0f s' % (rx, rz, os.path.getsize(p) / 1e6, time.time() - t1), flush=True)
    json.dump({'bloecke': E.NAMES, 'biome': E.BIOMES}, open(os.path.join(out, 'paletten.json'), 'w'), indent=1)
    info = dict(mitte=(CX, CZ), meduseld=(hx, gH, hz), tor_u=ug, haeuser=gesetzt, kollisionen=KOLL, laternen=LATERNEN, pfahlspitzen=sorted(p for p in SPITZEN if W.get(p) == 'spruce_fence'), huegelhoehe=int(SM[WIN, WIN]))
    json.dump(info, open(os.path.join(out, 'edoras_info.json'), 'w'), indent=1)
    np.save(os.path.join(out, 'smod.npy'), SM)
    print('fertig %.0f s' % (time.time() - t0))


if __name__ == '__main__':
    main(sys.argv[1])
