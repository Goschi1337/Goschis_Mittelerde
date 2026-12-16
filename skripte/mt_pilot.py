"""Minas Tirith, Pilot: Ausschnitt am Haupttor (Tor 1, Osten) im echten Gelaendefenster, damit der Nutzer Stil und Geometrie im Spiel freigibt.

Aufruf: py mt_pilot.py ORDNER       (z. B. ../ergebnisse/Mittelerde-MinasTirith-Pilot)
    schreibt ORDNER/region/r.76.42.mca und r.76.43.mca, level.dat (welt_anlegen.py, mit Abnahmepruefung), INDEX.md,
    Bilder nach out/mt_pilot_*.png.

Inhalt (Sektor -95 bis +12 Grad, rho 124 bis 200, dazu die Zufahrt): Ringmauer 1 mit Haupttor, Zinnen, Strebepfeilern und zwei
Tuermchen, Mauer 2 mit Tor 2 und Torhaus, Mauer 3, Rampe von Ring 1 zu Tor 2, Felsnase (Bug) mit Tunnel der Ringgasse 2,
Haeuser aus mt_stil.haus() in den Parzellen von Ring 1 und 2, Pflaster, Strassenlaternen, Blumenbeete am Torplatz, aussen Wiese,
Bueschel, Zypressen und Olivenbaeume, gepflasterte Zufahrt. Jeder Block geht ueber ctx.setb/ctx.setze als zustaendiges Modul.
Ausserhalb des Sektors liegt nur das angepasste Gelaende (Plattformen ohne Mauern): Das ist der Pilot, nicht die Stadt.
"""
import math, os, random, subprocess, sys
import numpy as np
import mt_geom as G
import mt_stil as S
import elemente
from voxel import Vox, teile
import ort_minas_tirith as M

HIER = os.path.dirname(os.path.abspath(__file__))
D = math.radians
A0, A1 = D(-95), D(12)
RHO0, RHO1 = 124.0, 200.0
REG = [(76, 42), (76, 43)]      # neue Lage nach der Baynes-Anpassung (vorher 72 / 41 und 72 / 42)
X0, Z0, N = M.X0, M.Z0, M.N
RHO, ANG, RING, U, WW = G._RHO, G._ANG, G._RING, G._U, G._W
SPUR, STADT, GRENZ = G._SPUR, G._STADT, G._GRENZ
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
FACE = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}


def _wegmaske(pl, r):
    m = np.zeros((N, N), bool)
    for a, b in zip(pl[:-1], pl[1:]):
        n = int(math.hypot(b[0] - a[0], b[1] - a[1]) * 2) + 2
        for t in np.linspace(0, 1, n):
            m[int(math.floor(a[1] + (b[1] - a[1]) * t)) + G.WIN, int(math.floor(a[0] + (b[0] - a[0]) * t)) + G.WIN] = True
    from scipy import ndimage as ndi
    return ndi.distance_transform_edt(~m) <= r


ZUF = _wegmaske(G.WEGE[7], 2.6) & (U <= 245)
SEKTOR = ((ANG >= A0) & (ANG <= A1) & (RHO >= RHO0) & (RHO <= RHO1)) | (_wegmaske(G.WEGE[7], 14) & (U <= 250) & (U > 150))


def welt(rho, grad):
    """Weltzelle (x, z) zum verzerrten Radius rho und Winkel (Grad)."""
    a = D(grad)
    r = rho * float(G.warp(a))
    return int(math.floor(G.CX + r * math.cos(a))), int(math.floor(G.CZ + r * math.sin(a)))


def zellen(mask):
    zi, xi = np.nonzero(mask)
    return [(int(X0 + a), int(Z0 + b)) for a, b in zip(xi, zi)]


def ix(x, z):
    return z - Z0, x - X0


def nbmin(Z):
    p = np.pad(Z, 1, mode='edge')
    return np.minimum.reduce([p[1:-1, 2:], p[1:-1, :-2], p[2:, 1:-1], p[:-2, 1:-1]])


def name(b):
    return teile(b)[0]


def mauerstein(x, y, z):
    return S.palette(x, y, z, 'mauer')


def platte(b, typ='bottom'):
    return S.PLATTE[name(b)] + '[type=%s]' % typ


def mauerkrone(b):
    return S.MAUER[name(b)]


_FELS = ['stone', 'andesite', 'stone', 'diorite', 'calcite', 'andesite', 'stone', 'tuff']


def felsstein(x, y, z):
    """Gewachsener Fels der Felsnase: grosse Flecken, nach oben heller (Kalkstein)."""
    n = S._rausch(x, y, z, 7, 31)
    hell = S._rausch(x, y, z, 19, 32) + (y - 104) / 160.0
    if hell > .85:
        return 'calcite' if n < .5 else 'diorite'
    return _FELS[min(len(_FELS) - 1, int(n * len(_FELS)))]


# ------------------------------------------------------------------ Felsnase
def fels_hw(x, z):
    zi, xi = ix(x, z)
    if not SPUR[zi, xi]:
        return -1.0
    rho = RHO[zi, xi]
    return float(G._sp_hw(U[zi, xi])) * min(1.0, max(0.3, (154.5 - rho) / 24 + 0.3))      # Bug laeuft keilfoermig spitz zu


def ist_fels(x, y, z):
    hw = fels_hw(x, z)
    if hw < 0 or y > G.FELSNASE['hoehe']:
        return False
    zi, xi = ix(x, z)
    if y <= ZS[zi, xi]:
        return abs(WW[zi, xi]) <= hw                                   # unter der Plattform kein Auswaschen
    anzug = 0.12 * hw * (y - ZS[zi, xi]) / 70.0                        # Flanken leicht geboescht, oben schmaler
    rippe = 2.6 * S._rausch(x, y / 5.0, z, 3, 77) + 0.8 * S._rausch(x, y, z, 2, 78)     # senkrechte Felsrippen
    return abs(WW[zi, xi]) <= hw - anzug - rippe


def im_tunnel(x, y, z):
    t = G.FELSNASE['tunnel'][0]                                        # Ring 2, die einzige Tunnelstelle im Ausschnitt
    zi, xi = ix(x, z)
    d = abs(RHO[zi, xi] - t['rho'])
    return t['y'] < y <= t['y'] + t['hoehe'] and (d <= 2.5 if y < t['y'] + t['hoehe'] else d <= 1.5)


def felsnase(ctx):
    n = 0
    t = G.FELSNASE['tunnel'][0]
    Zm = nbmin(ZS)
    for (x, z) in zellen(SEKTOR & SPUR):
        zi, xi = ix(x, z)
        for y in range(int(min(Zm[zi, xi], ZS[zi, xi] - 1)), G.FELSNASE['hoehe'] + 1):
            if im_tunnel(x, y, z) or (y == ZS[zi, xi] and im_tunnel(x, y + 1, z)):
                if y == ZS[zi, xi]:
                    continue                                           # Tunnelboden: Pflaster bleibt
                ctx.setb('gelaende', x, y, z, 'air'); continue
            if ist_fels(x, y, z):
                ctx.setb('gelaende', x, y, z, felsstein(x, y, z)); n += 1
        if ist_fels(x, G.FELSNASE['hoehe'], z):
            ctx.setb('gelaende', x, G.FELSNASE['hoehe'], z, S.palette(x, G.FELSNASE['hoehe'], z, 'boden'))     # Krone: Pflaster der Zitadelle
    # Tunnelportale: Bogenring aus Zierstein an den Stirnseiten, Laternen an der Decke
    for (x, z) in zellen(SEKTOR & SPUR):
        zi, xi = ix(x, z)
        d = abs(RHO[zi, xi] - t['rho'])
        if d > 3.5:
            continue
        for y in range(t['y'] + 1, t['y'] + t['hoehe'] + 2):
            if not ist_fels(x, y, z) or im_tunnel(x, y, z):
                continue
            if any(not ist_fels(x, y, z + s) and not im_tunnel(x, y, z + s) for s in (-1, 1)):
                ctx.setb('gelaende', x, y, z, S.palette(x, y, z, 'zier'))
    zs = sorted({z for (x, z) in zellen(SEKTOR & SPUR) if abs(RHO[ix(x, z)] - t['rho']) <= .5 and im_tunnel(x, t['y'] + t['hoehe'], z)
                and ist_fels(x, t['y'] + t['hoehe'] + 1, z)})
    for z in zs[2:-2:6]:
        x = next(x for (x, zz) in zellen(SEKTOR & SPUR) if zz == z and abs(RHO[ix(x, z)] - t['rho']) <= .5)
        ctx.setb('gelaende', x, t['y'] + t['hoehe'], z, 'lantern[hanging=true]')
    # Bruestung auf der Krone (gehoert der Zitadelle)
    yk = G.FELSNASE['hoehe']
    for (x, z) in zellen(SEKTOR & SPUR):
        if ist_fels(x, yk, z) and any(not ist_fels(x + a, yk, z + b) for a, b in NB4):
            b = mauerstein(x, yk + 1, z)
            ctx.setb('zitadelle', x, yk + 1, z, b if (x + z) % 3 else mauerkrone(b))
    return n


# ------------------------------------------------------------------ Gelaende: Pflaster und Stuetzmauern
def pflaster(ctx):
    Zm = nbmin(ZS)
    n = 0
    for (x, z) in zellen(SEKTOR & (STADT | GRENZ)):
        zi, xi = ix(x, z)
        if ist_fels(x, int(ZS[zi, xi]) + 1, z) and not im_tunnel(x, int(ZS[zi, xi]) + 1, z):
            continue
        for y in range(int(Zm[zi, xi]) + 1, int(ZS[zi, xi])):          # Terrassenkante: Stuetzmauer statt Erde
            ctx.setb('gelaende', x, y, z, mauerstein(x, y, z))
        y = int(ZS[zi, xi])
        ctx.setb('gelaende', x, y, z, S.palette(x, y, z, 'boden')); n += 1
    return n


# ------------------------------------------------------------------ Ringmauern und Tore
def _tor_zelle(k, x, z, extra=0.0):
    zi, xi = ix(x, z)
    lat = WW[zi, xi] if k == 1 else U[zi, xi]                          # Tor 1 Achse Ost, Tor 2 Achse Nord
    near = (ANG[zi, xi] > -0.3 and ANG[zi, xi] < 0.3) if k == 1 else (ANG[zi, xi] < -1.3 and ANG[zi, xi] > -1.85)
    return near and abs(lat) <= 2.5 + extra, abs(lat)


def mauer(ctx, k):
    r = G.RINGE[k - 1]
    R, MD, yp = r['radius'], r['mauer_d'], r['plattform_y']
    krone = yp + r['mauer_h']
    band = SEKTOR & (RHO >= R - MD) & (RHO <= R)
    n = 0
    torhaus = 6 if k == 2 else 0
    for (x, z) in zellen(band):
        zi, xi = ix(x, z)
        g = int(ZS[zi, xi])
        if ist_fels(x, g + 1, z):
            continue
        aussen = any(RHO[zi + b, xi + a] > R for a, b in NB4)
        innen = any(RHO[zi + b, xi + a] < R - MD for a, b in NB4)
        th, lat = _tor_zelle(k, x, z, torhaus) if k in (1, 2) else (False, 9)
        top = krone + (6 if th and k == 2 else 0)
        for y in range(g + 1, top + 1):
            b = mauerstein(x, y, z)
            if (aussen or innen) and (y - yp) % 6 == 5:
                b = S.palette(x, y, z, 'zier')                          # Gesimsband
            ctx.setb('gelaende', x, y, z, b); n += 1
        if aussen or (innen and th and k == 2):                         # Zinnen aussen (am Torhaus beidseitig)
            arc = int(round(ANG[zi, xi] * R))
            if arc % 3 != 2:
                b = mauerstein(x, top + 1, z)
                ctx.setb('gelaende', x, top + 1, z, b); ctx.setb('gelaende', x, top + 2, z, platte(S.palette(x, top + 2, z, 'zier')))
        elif innen and k == 1:                                          # Bruestung zum Wehrgang
            ctx.setb('gelaende', x, top + 1, z, mauerkrone(mauerstein(x, top + 1, z)))
    # Strebepfeiler an der Aussenseite von Mauer 1
    if k == 1:
        for (x, z) in zellen(SEKTOR & (RHO > R) & (RHO <= R + 1.2)):
            zi, xi = ix(x, z)
            arc = int(round(ANG[zi, xi] * R))
            if arc % 16 not in (0, 1) or abs(WW[zi, xi]) < 14 and ANG[zi, xi] > -.3:
                continue
            g = int(ZS[zi, xi])
            for y in range(g + 1, krone - 3):
                ctx.setb('gelaende', x, y, z, S.palette(x, y, z, 'pfeiler') if y > g + 1 else mauerstein(x, y, z))
            ctx.setb('gelaende', x, krone - 3, z, S.palette(x, krone - 3, z, 'zier'))
    return n


def tor(ctx, k):
    """Toroeffnung (6 breit) mit Bogenschultern, Sturz aus Zierstein, Bannern aussen und innen."""
    r = G.RINGE[k - 1]
    R, MD = r['radius'], r['mauer_d']
    hoch = 8 if k == 1 else 5
    band = SEKTOR & (RHO >= R - MD - .5) & (RHO <= R + .5)
    aus = (1, 0) if k == 1 else (0, -1)                                # Richtung nach aussen
    for (x, z) in zellen(band):
        ok, lat = _tor_zelle(k, x, z)
        if not ok:
            continue
        g = int(ZS[ix(x, z)])
        schulter = lat > 2
        for y in range(g + 1, g + hoch + 1):
            ctx.setb('gelaende', x, y, z, 'air')
        if schulter:
            f = ('north' if WW[ix(x, z)] < 0 else 'south') if k == 1 else ('west' if U[ix(x, z)] < 0 else 'east')
            b = S.palette(x, g + hoch, z, 'zier')
            ctx.setb('gelaende', x, g + hoch, z, S.TREPPE[name(b)] + '[facing=%s,half=top,shape=straight]' % f)
        ctx.setb('gelaende', x, g + hoch + 1, z, S.palette(x, g + hoch + 1, z, 'zier'))
    # Banner neben dem Tor an Aussen- und Innenseite
    n = 0
    for (x, z) in zellen(band):
        zi, xi = ix(x, z)
        ok, lat = _tor_zelle(k, x, z, 2.1)
        if not ok or lat < 4 or lat > 4.6:
            continue
        g = int(ZS[zi, xi])
        y = g + (7 if k == 1 else 8)
        for sg in (1, -1):
            dx, dz = aus[0] * sg, aus[1] * sg
            if ctx.W.get((x, y, z), 'air') != 'air' and ctx.W.get((x + dx, y, z + dz)) is None and RHO[zi + dz, xi + dx] * sg > (R if sg > 0 else -(R - MD)):
                if G.owner(x + dx, y, z + dz) == 'gelaende' and ZS[zi + dz, xi + dx] < y - 2:
                    ctx.setb('gelaende', x + dx, y, z + dz, 'white_wall_banner[facing=%s]' % FACE[(dx, dz)]); n += 1
    return n


def tuerme_tor1(ctx):
    r = G.RINGE[0]
    krone = r['plattform_y'] + r['mauer_h']
    rm = r['radius'] - r['mauer_d'] / 2.0
    n = 0
    for w in (-8, 8):
        u = rm * float(G.warp(math.atan2(w, rm)))
        x, z = int(round(G.CX + u)), G.CZ + w
        v = S.tuermchen(9, True, welt=(x, krone + 1, z))
        ctx.setze('gelaende', v, x, z, krone); n += 1
    return n


def rampe(ctx):
    """Stufen auf der Rampe zu Tor 2 (facing = Anstiegsrichtung), Bruestung an der Aussenkante."""
    rp = G.RINGE[1]['rampe']
    lo, hi = sorted((rp['winkel_von'], rp['winkel_ende']))
    band = SEKTOR & (RHO > rp['rho_innen']) & (RHO <= rp['rho_aussen'] + 1) & (ANG >= lo - .01) & (ANG <= hi + .01)
    st = br = 0
    for (x, z) in zellen(band):
        zi, xi = ix(x, z)
        g = int(ZS[zi, xi])
        if g <= rp['y_von']:
            continue
        a = ANG[zi, xi]
        aus = [(dx, dz) for dx, dz in NB4 if ZS[zi + dz, xi + dx] <= g - 2]
        if aus:
            ctx.setb('gelaende', x, g + 1, z, mauerkrone(mauerstein(x, g + 1, z))); br += 1
            continue
        tx, tz = rp['richtung'] * -math.sin(a), rp['richtung'] * math.cos(a)        # Anstiegsrichtung entlang der Gasse
        d = (int(np.sign(tx)), 0) if abs(tx) >= abs(tz) else (0, int(np.sign(tz)))
        if ZS[zi + d[1], xi + d[0]] == g + 1:
            b = S.palette(x, g + 1, z, 'boden')
            ctx.setb('gelaende', x, g + 1, z, S.TREPPE[name(b)] + '[facing=%s,half=bottom,shape=straight]' % FACE[d]); st += 1
    return st, br


# ------------------------------------------------------------------ Haeuser
def _parzellen():
    out = []
    for p in G.PARZELLEN:
        c = np.mean(np.asarray(p['poly'], float), 0)
        a = math.atan2(c[1], c[0])
        if p['ring'] in (1, 2) and D(-93) <= a <= D(10):
            out.append((p, a))
    return out


def haeuser(ctx):
    alle = {pp['id']: G.zellen(pp['poly']) for pp in G.PARZELLEN}
    fremd = set().union(*alle.values())
    belegt = set()
    gesetzt = []
    for p, a in _parzellen():
        mine = alle[p['id']]
        ci, cj = -math.cos(a), -math.sin(a)                            # Tuer zur Gasse (nach innen)
        k = (1 if ci < 0 else 3) if abs(ci) >= abs(cj) else (2 if cj < 0 else 0)
        geschosse = [2, 3][p['id'] % 2] if p['ring'] == 1 else 3
        cx = int(round(np.mean([c[0] for c in mine]))); cz = int(round(np.mean([c[1] for c in mine])))
        y0 = ctx.boden(cx, cz)
        fertig = False
        for B, T in sorted({(b, t) for b in range(5, 12) for t in range(5, 9)}, key=lambda q: -q[0] * q[1] - q[0]):
            if fertig:
                break
            v = S.haus(B, T, geschosse, 100 + p['id'], welt=(cx, y0 + 1, cz)).gedreht(k)
            fp = {(x, y) for (x, y, z), b in v.b.items() if z >= 0 and b != 'air'}
            mx = sum(x for x, _ in fp) // len(fp); my = sum(y for _, y in fp) // len(fp)
            for ox in range(-3, 4):
                for oz in range(-3, 4):
                    wx, wz = cx - mx + ox, cz - my + oz
                    cells = {(wx + x, wz + y) for x, y in fp}
                    if cells & belegt or (cells & fremd) - mine:
                        continue
                    if any(ctx.boden(*c) != y0 for c in cells) or not ctx.passt(p['modul'], v, wx, wz, y0):
                        continue
                    ctx.setze(p['modul'], v, wx, wz, y0)
                    belegt |= {(x + a_, z + b_) for x, z in cells for a_ in (-1, 0, 1) for b_ in (-1, 0, 1)}
                    gesetzt.append(dict(parzelle=p['id'], ring=p['ring'], breite=B, tiefe=T, geschosse=geschosse, drehung=k, x=wx, z=wz, y=y0))
                    fertig = True
                    break
                if fertig:
                    break
        if not fertig:
            ctx.log.append('Haus: kein Platz in Parzelle %d' % p['id'])
    return gesetzt, belegt


# ------------------------------------------------------------------ Laternen
_LAT = {}


def laterne(ctx, x, z, arm):
    """Strassenlaterne aus mt_stil: Pfosten- und Armspalte frei, Boden eben, 2 Bloecke ringsum frei von Bauwerken."""
    k = {'east': 0, 'south': 1, 'west': 2, 'north': 3}[arm]
    dx, dz = {'east': (1, 0), 'south': (0, 1), 'west': (-1, 0), 'north': (0, -1)}[arm]
    g = ctx.boden(x, z)
    for (a, c) in ((x, z), (x + dx, z + dz)):
        if abs(ctx.boden(a, c) - g) > 0 or any(ctx.W.get((a, y, c), 'air') != 'air' for y in range(g + 1, g + 8)):
            return False
        for i in range(-2, 3):
            for j in range(-2, 3):
                if ctx.boden(a + i, c + j) > g + 1 or any(ctx.W.get((a + i, y, c + j), 'air').split('[')[0] not in M._PFL for y in range(g + 2, g + 7)):
                    return False
    if any(abs(x - lx) + abs(z - lz) < 10 for (lx, _, lz, _, _) in ctx.laternen):
        return False
    if k not in _LAT:
        _LAT[k] = S.laterne_pfosten().gedreht(k)
    v = _LAT[k]
    modul = G.owner(x, g + 1, z)
    if modul in ('frei',) or not ctx.passt(modul, v, x, z, g):
        return False
    ctx.setze(modul, v, x, z, g)
    ctx.laternen.append((x, g, z, dx, dz))
    return True


def laternen(ctx):
    n = 0
    for wi in (1, 2):                                                  # Ringgassen 1 und 2: Mitte der Gasse, Arm laengs
        pl = G.WEGE[wi]
        for (u, w) in pl:
            a = math.atan2(w, u)
            if not (A0 + .05 <= a <= A1 - .05):
                continue
            x, z = int(math.floor(G.CX + u)), int(math.floor(G.CZ + w))
            arm = ('north' if a > -math.pi / 4 else 'west')
            if SEKTOR[ix(x, z)]:
                n += laterne(ctx, x, z, arm)
    for sg in (-1, 1):                                                  # Zufahrt: beidseits versetzt
        for (u, w) in G.WEGE[7][::4]:
            x, z = int(math.floor(G.CX + u)), int(math.floor(G.CZ + w)) + sg * 5
            if u < 200 and SEKTOR[ix(x, z)]:
                n += laterne(ctx, x, z, 'east')
    for grad in (-4, 4):                                               # Torplatz
        n += laterne(ctx, *welt(159, grad), 'north' if grad > 0 else 'south')
    return n


# ------------------------------------------------------------------ Bewuchs
_BLUMEN = ['azure_bluet', 'oxeye_daisy', 'white_tulip', 'lily_of_the_valley', 'cornflower', 'azure_bluet']


def beete(ctx):
    """Zwei Blumenbeete am Torplatz: Rand aus Mauersteinen, Erde mit Gras und weissen Blumen."""
    n = 0
    r = random.Random(9161)
    for grad in (-7, 6):
        x0, z0 = welt(162, grad)
        cells = [(x0 + i, z0 + j) for i in range(-2, 2) for j in range(-2, 2)]
        if any(ctx.W.get((x, ctx.boden(x, z) + 1, z), 'air') != 'air' or G.owner(x, ctx.boden(x, z) + 1, z) != 'ringe_1_3' for x, z in cells):
            ctx.log.append('Beet bei %d Grad: kein Platz' % grad); continue
        for (x, z) in cells:
            g = ctx.boden(x, z)
            rand = x in (x0 - 2, x0 + 1) or z in (z0 - 2, z0 + 1)
            if rand:
                ctx.setb('ringe_1_3', x, g + 1, z, mauerkrone(mauerstein(x, g + 1, z)))
            else:
                ctx.setb('gelaende', x, g, z, 'grass_block[snowy=false]')
                ctx.setb('ringe_1_3', x, g + 1, z, r.choice(_BLUMEN)); n += 1
    return n


def aussen(ctx):
    """Umland vor der Mauer: Wiese (Gras, Blumen, Bueschel), Zypressen und Olivenbaeume, gepflasterte Zufahrt."""
    r = random.Random(1661)
    Zm = nbmin(ZS)
    feld = SEKTOR & ~STADT & ~GRENZ
    n = 0
    for (x, z) in zellen(feld):
        zi, xi = ix(x, z)
        g = int(ZS[zi, xi])
        if (x, g, z) in ctx.W or ctx.W.get((x, g + 1, z), 'air') != 'air':
            continue                                                    # Laternensockel und Bauteile nicht ueberschreiben
        if ZUF[zi, xi]:
            ctx.setb('umland', x, g, z, S.palette(x, g, z, 'boden')); continue
        if g - Zm[zi, xi] >= 2:
            continue                                                    # steile Stelle: Naturboden bleibt
        ctx.setb('umland', x, g, z, 'grass_block[snowy=false]')
        q = r.random()
        if q < .30:
            ctx.setb('umland', x, g + 1, z, 'short_grass'); n += 1
        elif q < .34:
            ctx.setb('umland', x, g + 1, z, 'tall_grass[half=lower]'); ctx.setb('umland', x, g + 2, z, 'tall_grass[half=upper]'); n += 1
        elif q < .38:
            ctx.setb('umland', x, g + 1, z, r.choice(_BLUMEN + ['dandelion', 'poppy'])); n += 1
    # Baeume: auf ebener Wiese, Abstand zu Mauer, Zufahrt und Laternen
    arten = [('cypress', elemente.baum_varianten('cypress')), ('olive', elemente.baum_varianten('olive'))]
    kand = [c for c in zellen(feld & (RHO >= 188)) if not ZUF[ix(*c)]]
    r.shuffle(kand)
    baeume, besetzt = [], set()
    for (x, z) in kand:
        if len(baeume) >= 12:
            break
        art, vs = arten[len(baeume) % 3 == 2]
        t = vs[r.randrange(len(vs))]
        v = Vox(); v.b = dict(t)
        fp = {(a, b) for (a, b, c) in t}
        g = ctx.boden(x, z)
        cells = {(x + a, z + b) for a, b in fp}
        stamm = {(x + a, z + b) for (a, b, c), blk in t.items() if c == 0}
        if any(ctx.boden(*c) != g or ctx.W.get((c[0], g, c[1]), '').split('[')[0] != 'grass_block' or ZUF[ix(*c)] for c in stamm):
            continue
        if any(not (g - 3 <= ctx.boden(*c) <= g + 1) or c in besetzt for c in cells):
            continue
        if any(abs(x - lx) + abs(z - lz) < 7 for (lx, _, lz, _, _) in ctx.laternen):
            continue
        for c in cells:                                                 # Bewuchs unter der Krone weg
            for y in (ctx.boden(*c) + 1, ctx.boden(*c) + 2):
                if ctx.W.get((c[0], y, c[1])):
                    ctx.setb('umland', c[0], y, c[1], 'air')
        if not ctx.passt('umland', v, x, z, g):
            continue
        ctx.setze('umland', v, x, z, g)
        besetzt |= {(a + i, b + j) for a, b in cells for i in range(-3, 4) for j in range(-3, 4)}
        baeume.append((art, x, z))
    return n, baeume


# ------------------------------------------------------------------ Bilder
_EXTRA = [('grass_block', (96, 150, 64)), ('short_grass', (110, 165, 70)), ('tall_grass', (110, 165, 70)), ('leaves', (60, 110, 55)),
          ('spruce_log', (80, 60, 40)), ('acacia_log', (110, 90, 70)), ('dirt', (120, 90, 60)), ('tuff', (110, 112, 102)),
          ('flower', (230, 230, 120)), ('azure', (200, 210, 240)), ('tulip', (240, 240, 240)), ('daisy', (240, 240, 220)), ('lily', (240, 240, 240)),
          ('poppy', (200, 40, 40)), ('dandelion', (240, 220, 40)), ('cornflower', (80, 100, 220)), ('gravel', (130, 125, 120)), ('water', (50, 80, 200)),
          ('deepslate', (70, 70, 75)), ('coarse_dirt', (110, 80, 55)), ('mushroom', (150, 110, 80))]


def farbe(n):
    for k, c in _EXTRA + S._FARBE:
        if k in n:
            return c
    h = (hash(n) % 60) + 100
    return (h, h, h)


def bilder(welt, pfad=os.path.join(HIER, 'out')):
    from PIL import Image, ImageDraw
    import pruefe_welt as P
    V, st, (ox, oz), _, _ = P.lade(welt)
    names = [n for n, _ in st]
    pal = np.array([farbe(n) for n in names], float)
    luft = np.array([n in ('air', 'cave_air') for n in names])
    H = V.shape[0]
    xs0, xs1 = G.CX - 30 - ox, G.CX + 250 - ox
    zs0, zs1 = G.CZ - 200 - oz, G.CZ + 60 - oz
    sub = V[:, zs0:zs1, xs0:xs1]
    out = []
    # Draufsicht
    nl = ~luft[sub]
    top = H - 1 - np.argmax(nl[::-1], 0)
    tb = np.take_along_axis(sub, top[None], 0)[0]
    img = pal[tb] * (0.55 + 0.45 * ((top - top.min()) / max(1, top.max() - top.min())))[..., None]
    gy, gx = np.gradient(top.astype(float))
    img *= np.clip(1 - 0.06 * (gx + gy), .6, 1.3)[..., None]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize(((xs1 - xs0) * 4, (zs1 - zs0) * 4), Image.NEAREST)
    ImageDraw.Draw(im).text((6, 6), 'Pilot Draufsicht, Norden oben, x %d..%d, z %d..%d' % (xs0 + ox, xs1 + ox, zs0 + oz, zs1 + oz), fill=(0, 0, 0))
    p = os.path.join(pfad, 'mt_pilot_draufsicht.png'); im.save(p); out.append(p)
    # Querschnitt durch das Haupttor (z = CZ), Blick nach Norden
    zq = G.CZ - oz
    sl = V[:, zq, xs0:xs1]
    y0, y1 = 70 + 64, 185 + 64
    img = pal[sl[y0:y1]][::-1]
    img[luft[sl[y0:y1]][::-1]] = (190, 210, 235)
    im = Image.fromarray(img.astype(np.uint8)).resize(((xs1 - xs0) * 5, (y1 - y0) * 5), Image.NEAREST)
    ImageDraw.Draw(im).text((6, 6), 'Querschnitt z %d (Haupttor), Westen links, Y %d..%d' % (G.CZ, y0 - 64, y1 - 64), fill=(0, 0, 0))
    p = os.path.join(pfad, 'mt_pilot_querschnitt_tor.png'); im.save(p); out.append(p)
    # Schraegansichten (Maler-Algorithmus, nur sichtbare Bloecke)
    for name_, vorn in (('ost', 'ost'), ('nordost', 'nordost')):
        p = os.path.join(pfad, 'mt_pilot_schraeg_%s.png' % name_)
        _schraeg(sub, luft, pal, p, vorn); out.append(p)
    nah = V[:, G.CZ - 70 - oz:G.CZ + 30 - oz, G.CX + 110 - ox:G.CX + 215 - ox]       # Nahansicht Haupttor und Torplatz
    p = os.path.join(pfad, 'mt_pilot_nah_tor.png'); _schraeg(nah, luft, pal, p, 'ost', s=6); out.append(p)
    return out


def _schraeg(sub, luft, pal, pfad, vorn, s=3):
    from PIL import Image
    H, NZ_, NX_ = sub.shape
    lm = luft[sub]
    sicht = ~lm & (np.roll(lm, -1, 0) | np.roll(lm, 1, 1) | np.roll(lm, -1, 1) | np.roll(lm, 1, 2) | np.roll(lm, -1, 2))
    sicht[:70 + 64] = False
    yy, zz, xx = np.nonzero(sicht)
    if vorn == 'ost':                                                   # Blick nach Westen: rechts = Norden
        tiefe = xx; h = (NZ_ - zz) + 0.5 * xx; v = -yy + 0.35 * xx
    else:                                                               # Blick nach Suedwesten
        tiefe = xx - zz; h = (xx + zz) * 0.7; v = -yy + 0.25 * (xx - zz)
    o = np.lexsort((yy, tiefe))
    h = (h - h.min()) * s; v = (v - v.min()) * s
    W_, H_ = int(h.max()) + s + 1, int(v.max()) + s + 1
    img = np.full((H_, W_, 3), (190, 210, 235), np.uint8)
    col = pal[sub[yy, zz, xx]]
    oben = lm[np.minimum(yy + 1, H - 1), zz, xx]
    col = col * np.where(oben, 1.08, 0.85)[:, None]
    col = np.clip(col, 0, 255).astype(np.uint8)
    hi, vi = h.astype(int), v.astype(int)
    for i in o:
        img[vi[i]:vi[i] + s, hi[i]:hi[i] + s] = col[i]
    Image.fromarray(img).save(pfad)


# ------------------------------------------------------------------ Hauptprogramm
ZS = None


def baue_pilot():
    global ZS
    ctx = M.Ctx()
    ZS = ctx.S
    z = {}
    z['pflaster'] = pflaster(ctx)
    z['mauer'] = [mauer(ctx, k) for k in (1, 2, 3)]
    z['felsnase'] = felsnase(ctx)
    z['tor_banner'] = [tor(ctx, k) for k in (1, 2)]
    z['tuermchen'] = tuerme_tor1(ctx)
    z['rampe_stufen_bruestung'] = rampe(ctx)
    gesetzt, _ = haeuser(ctx)
    z['haeuser'] = len(gesetzt)
    z['beete'] = beete(ctx)
    z['laternen'] = laternen(ctx)
    z['bewuchs'], baeume = aussen(ctx)
    z['baeume'] = len(baeume)
    ctx.log.append('Pilot vor Nachbearbeitung: %s' % z)
    print(ctx.log[-1], flush=True)
    weg, lose = M.nachbearbeitung(ctx)
    z['laternen_nachher'] = len(ctx.laternen)
    return ctx, z, gesetzt, baeume, weg, lose


def main(ordner):
    ctx, z, gesetzt, baeume, weg, lose = baue_pilot()
    for l in ctx.log:
        print(l)
    M.schreibe(ctx, ordner, REG, info=dict(pilot=z, haeuser=gesetzt, baeume=baeume, ohne_halt=len(weg), schwebend=len(lose)))
    sx, sz = welt(212, 0)
    sy = ctx.boden(sx, sz) + 1
    index(ordner, ctx, sx, sy, sz, z)
    rc = subprocess.call([sys.executable, os.path.join(HIER, 'welt_anlegen.py'), ordner, str(sx), str(sy), str(sz), '0', '0', '59999968',
                          'Mittelerde-MinasTirith-Pilot'])
    print('welt_anlegen Rueckgabewert', rc)
    for p in bilder(ordner):
        print(p)
    return rc


def index(ordner, ctx, sx, sy, sz, z):
    t = G.FELSNASE['tunnel'][0]
    tun = next((x, zz) for (x, zz) in zellen(SEKTOR & SPUR) if abs(RHO[ix(x, zz)] - t['rho']) <= .5 and im_tunnel(x, t['y'] + 1, zz))
    r1, r2 = G.RINGE[0], G.RINGE[1]
    tor2 = (G.CX, G.CZ - int(r2['radius'] * float(G.warp(-math.pi / 2))) - 3)
    rmp = G.RINGE[1]['rampe']
    am = (rmp['winkel_von'] + rmp['winkel_bis']) / 2
    ra = (int(G.CX + 157 * float(G.warp(am)) * math.cos(am)), int(G.CZ + 157 * float(G.warp(am)) * math.sin(am)))
    tp = [('Spawn vor dem Haupttor (Zufahrt)', sx, sy, sz),
          ('Torplatz hinter Tor 1',) + (welt(160, 0)[0], G.BASE + 1, welt(160, 0)[1]),
          ('Wehrgang auf Mauer 1', G.CX + int(176 * float(G.warp(.15)) * math.cos(.15)), r1['plattform_y'] + r1['mauer_h'] + 1, G.CZ + int(176 * float(G.warp(.15)) * math.sin(.15))),
          ('Ringgasse 1 mit Haeusern', G.CX + int(158 * math.cos(D(-20)) * float(G.warp(D(-20)))), G.BASE + 1, G.CZ + int(158 * math.sin(D(-20)) * float(G.warp(D(-20))))),
          ('Rampe zu Tor 2', ra[0], ctx.boden(*ra) + 1, ra[1]),
          ('Tor 2 (Ring 2)', tor2[0], ctx.boden(*tor2) + 1, tor2[1]),
          ('Tunnel durch die Felsnase (Ring 2)', tun[0], t['y'] + 1, tun[1]),
          ('Krone der Felsnase', welt(140, 0)[0], G.FELSNASE['hoehe'] + 1, G.CZ)]
    s = ['# Mittelerde-MinasTirith-Pilot (%s)' % __import__('time').strftime('%d.%m.%Y'), '',
         'Pilot-Ausschnitt am Haupttor von Minas Tirith zur Freigabe von Stil und Geometrie. Nicht im Spiel geprueft.', '',
         'Server: Ordner in den Server kopieren, `level-name=Mittelerde-MinasTirith-Pilot` setzen. Regionen r.76.42 und r.76.43.',
         'Weltgrenze offen (59.999.968). Ausserhalb des Sektors (-95 bis +12 Grad um die Mitte %d / %d) liegen nur die' % (G.CX, G.CZ),
         'Plattformen des Gelaendes ohne Mauern und Haeuser: Das ist Absicht, gebaut wird dort spaeter von den Modulen.', '',
         '## Teleportbefehle', '']
    s += ['- %s: `/tp @s %d %d %d`' % q for q in tp]
    s += ['', '## Inhalt', '', '- Haeuser: %d, Strassenlaternen: %d, Baeume: %d, Tuermchen: %d' % (z['haeuser'], z['laternen_nachher'], z['baeume'], z['tuermchen']),
          '- Zaehler: `%s`' % z]
    open(os.path.join(ordner, 'INDEX.md'), 'w', encoding='utf-8').write('\n'.join(s) + '\n')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
