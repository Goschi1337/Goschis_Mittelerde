"""Elementbibliothek, Teil 1: Baumgenerator.

Ein Baum ist ein Rezept: Art, Zufallszahlen und Parameterbereiche ergeben eine Voxelvorlage
{(x, y, z): Blockname}. x und y sind waagerecht, z ist oben, (0, 0, 0) ist der Stammfuss direkt ueber dem Boden.
Jede Art wird in `ANZAHL` Varianten erzeugt. Die Erzeugung ist deterministisch (Seed je Art und Variante).
Vorlagen reichen waagerecht hoechstens bis +-MAXR, damit sie in die Chunk-Raender der Regionsschreibers passen.
"""
import math
import random

MAXR = 10
ANZAHL = 16
LEAFSTATE = '[distance=1,persistent=true]'


def _axis(d):
    ax, ay, az = abs(d[0]), abs(d[1]), abs(d[2])
    if az >= max(ax, ay):
        return None
    return 'x' if ax >= ay else 'z'


# Querschnitte in der Ebene senkrecht zur Stammrichtung
QUER = {1: [(0, 0)], 2: [(0, 0), (1, 0), (0, 1), (1, 1)], 3: [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]}


class Baum:
    def __init__(s, rnd, wood, leaf):
        s.r = rnd
        s.wood = wood
        s.leaf = leaf
        s.logs = {}
        s.leaves = set()
        s.extra = {}

    def log(s, x, y, z, axis=None):
        s.logs[(x, y, z)] = s.wood + '_log' + ('' if axis is None else '[axis=%s]' % axis)

    def line(s, p0, p1, w=1, step=0.3):
        d = tuple(b - a for a, b in zip(p0, p1))
        n = max(1, int(math.sqrt(sum(c * c for c in d)) / step))
        axis = _axis(d)
        for i in range(n + 1):
            t = i / n
            x, y, z = (int(round(p0[k] + d[k] * t)) for k in range(3))
            for u, v in QUER[w]:
                if axis is None:
                    s.log(x + u, y + v, z, None)
                elif axis == 'x':
                    s.log(x, y + u, z + v, 'x')
                else:
                    s.log(x + u, y, z + v, 'z')

    def trunk(s, pts, w=1):
        for a, b in zip(pts, pts[1:]):
            s.line(a, b, w)

    def blob(s, c, rx, ry, rz, ero=0.35):
        for x in range(int(c[0] - rx - 1), int(c[0] + rx + 2)):
            for y in range(int(c[1] - ry - 1), int(c[1] + ry + 2)):
                for z in range(int(c[2] - rz - 1), int(c[2] + rz + 2)):
                    d = ((x - c[0]) / rx) ** 2 + ((y - c[1]) / ry) ** 2 + ((z - c[2]) / rz) ** 2
                    if d + ero * s.r.random() <= 1.0:
                        s.leaves.add((x, y, z))

    def fertig(s):
        v = {}
        for p in s.leaves:
            v[p] = s.leaf + '_leaves' + LEAFSTATE
        v.update(s.extra)
        v.update(s.logs)
        out = {}
        for (x, y, z), b in v.items():
            if abs(x) <= MAXR and abs(y) <= MAXR and z >= 0:
                out[(x, y, z)] = b
        return out


def kurve(r, h, lean, ang, wob=0.0, step=2):
    """Stammlinie von (0,0,0) nach oben mit Neigung und leichtem Schlangenlauf."""
    ph = r.random() * 6.283
    pts = []
    zs = list(range(0, h + 1, step))
    if zs[-1] != h:
        zs.append(h)
    for z in zs:
        t = z / h
        o = lean * t * t + wob * math.sin(ph + t * 4.0) * t
        pts.append((math.cos(ang) * o + math.sin(ang) * wob * 0.4 * math.sin(ph + t * 3.0) * t, math.sin(ang) * o, float(z)))
    return pts


def bei(pts, z):
    for a, b in zip(pts, pts[1:]):
        if a[2] <= z <= b[2]:
            t = (z - a[2]) / max(1e-9, b[2] - a[2])
            return tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
    return pts[-1]


def ast(b, base, a, L, rise, w=1):
    tip = (base[0] + math.cos(a) * L, base[1] + math.sin(a) * L, base[2] + rise)
    b.line(base, tip, w)
    return tip


# ---------------------------------------------------------------- Details
FACE = {(1, 0): 'west', (-1, 0): 'east', (0, 1): 'north', (0, -1): 'south'}


def wurzelanlauf(b, n, laenge, hoch=False):
    """Wurzeln, die am Stammfuss waagerecht auslaufen."""
    fuss = [p for p in b.logs if p[2] == 0]
    if not fuss:
        return
    for _ in range(n):
        x, y, _z = b.r.choice(fuss)
        dx, dy = b.r.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        for k in range(1, laenge + 1):
            p = (x + dx * k, y + dy * k, 0)
            if p in b.logs:
                continue
            b.log(p[0], p[1], 0, 'x' if dx else 'z')
        if hoch and (x + dx, y + dy, 0) not in fuss:
            q = (x + dx, y + dy, 1)
            if q not in b.logs:
                b.log(q[0], q[1], 1, None)


def efeu(b, n, zmax):
    """Efeu am Stamm: Reben an Stammseiten, nur dort wo der Stamm daneben steht."""
    cand = [p for p in b.logs if 1 <= p[2] <= zmax]
    for _ in range(n):
        x, y, z = b.r.choice(cand)
        dx, dy = b.r.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        for k in range(b.r.randint(2, 6)):
            zz = z - k
            if (x, y, zz) not in b.logs or (x + dx, y + dy, zz) in b.logs:
                break
            b.extra[(x + dx, y + dy, zz)] = 'vine[%s=true]' % FACE[(dx, dy)]


def baumpilz(b, n, zmax, block='brown_mushroom_block'):
    cand = [p for p in b.logs if 1 <= p[2] <= zmax]
    for _ in range(n):
        x, y, z = b.r.choice(cand)
        dx, dy = b.r.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        p = (x + dx, y + dy, z)
        if p not in b.logs and p not in b.extra and (x, y, z - 1) in b.logs:
            b.extra[p] = block


def moos(b, anteil):
    """Moos auf waagerechten Aesten und Wurzeln."""
    for (x, y, z), n in list(b.logs.items()):
        if ('axis=x' in n or 'axis=z' in n) and b.r.random() < anteil:
            p = (x, y, z + 1)
            if p not in b.logs and p not in b.leaves and p not in b.extra:
                b.extra[p] = 'moss_carpet'


def hoehle(b, zlo, zhi):
    """Einstieg in den Stamm: ein bis zwei Stammbloecke seitlich entfernen."""
    fuss = [p for p in b.logs if zlo <= p[2] <= zhi]
    if not fuss:
        return
    # aeusserste Stammbloecke in eine Richtung
    dx, dy = b.r.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
    best = max(fuss, key=lambda p: p[0] * dx + p[1] * dy)
    for z in range(zlo, zlo + b.r.randint(1, 2)):
        b.logs.pop((best[0], best[1], z), None)


def haengestraehnen(b, n, lmin, lmax, leaf=None):
    """Blattstraehnen, die vom Kronenrand nach unten haengen (Weide, Birke)."""
    unten = [p for p in b.leaves if (p[0], p[1], p[2] - 1) not in b.leaves and p[2] > 2]
    if not unten:
        return
    for _ in range(n):
        x, y, z = b.r.choice(unten)
        for k in range(1, b.r.randint(lmin, lmax) + 1):
            p = (x, y, z - k)
            if p[2] < 1 or p in b.logs:
                break
            b.leaves.add(p)


# ---------------------------------------------------------------- Arten
def eiche(r):
    b = Baum(r, 'oak', 'oak')
    h = r.randint(7, 12)
    w = 2 if (h >= 10 and r.random() < .45) else 1
    pts = kurve(r, h, r.uniform(0, 1.6), r.random() * 6.283, r.uniform(0, 1.0))
    b.trunk(pts, w)
    top = pts[-1]
    for _ in range(r.randint(3, 5)):
        base = bei(pts, r.uniform(.45, .75) * h)
        tip = ast(b, base, r.random() * 6.283, r.uniform(3, 6), r.uniform(1, 3.5))
        b.blob(tip, r.uniform(2.7, 4.0), r.uniform(2.7, 4.0), r.uniform(2.2, 3.0))
    b.blob((top[0], top[1], top[2] + 1.5), r.uniform(2.8, 3.8), r.uniform(2.8, 3.8), r.uniform(2.2, 3.0))
    wurzelanlauf(b, r.randint(2, 4), r.randint(1, 2), hoch=w > 1)
    if r.random() < .3: efeu(b, r.randint(1, 3), int(h * .6))
    if r.random() < .25: baumpilz(b, r.randint(1, 2), int(h * .5))
    if r.random() < .3: moos(b, .35)
    return b


def buche(r):
    b = Baum(r, 'oak', 'oak')
    h = r.randint(11, 17)
    w = 2 if (r.random() < .35) else 1
    pts = kurve(r, h, r.uniform(0, 1.2), r.random() * 6.283, r.uniform(0, .6), step=3)
    b.trunk(pts, w)
    top = pts[-1]
    cz = top[2] - h * 0.18
    rx = r.uniform(4.8, 6.2)
    b.blob((top[0], top[1], cz), rx, rx * r.uniform(.85, 1.1), r.uniform(4.2, 5.4), ero=0.5)
    for _ in range(r.randint(3, 4)):
        a = r.random() * 6.283
        d = r.uniform(2.0, 3.0)
        b.blob((top[0] + math.cos(a) * d, top[1] + math.sin(a) * d, cz + r.uniform(-1.5, 1.5)), 3.4, 3.4, 2.8, ero=0.5)
    for _ in range(r.randint(1, 3)):   # einzelne Astansaetze unter der Krone
        base = bei(pts, r.uniform(.5, .62) * h)
        tip = ast(b, base, r.random() * 6.283, r.uniform(2, 3), r.uniform(1, 2))
        b.blob(tip, 2.6, 2.6, 2.0, ero=.5)
    wurzelanlauf(b, r.randint(3, 5), r.randint(1, 2), hoch=w > 1)
    if r.random() < .25: moos(b, .3)
    return b


def birke(r):
    b = Baum(r, 'birch', 'birch')
    h = r.randint(8, 14)
    a0 = r.random() * 6.283
    pts = kurve(r, h, r.uniform(.3, 1.8), a0, r.uniform(.2, 1.1))
    b.trunk(pts, 1)
    tops = [pts[-1]]
    if r.random() < .3:      # Zwillingsstamm
        a1 = a0 + r.uniform(2.2, 4.0)
        p2 = kurve(r, int(h * r.uniform(.7, .9)), r.uniform(1.5, 3.0), a1, .3)
        b.trunk(p2, 1)
        tops.append(p2[-1])
    for top in tops:
        b.blob((top[0], top[1], top[2] + 1.2), r.uniform(1.8, 2.5), r.uniform(1.8, 2.5), r.uniform(2.6, 3.4), ero=.45)
        for _ in range(r.randint(1, 3)):
            base = bei(pts, r.uniform(.55, .85) * top[2]) if top is tops[0] else top
            tip = ast(b, base, r.random() * 6.283, r.uniform(2, 3), r.uniform(.5, 2))
            b.blob(tip, r.uniform(1.8, 2.4), r.uniform(1.8, 2.4), r.uniform(1.6, 2.2), ero=.45)
    haengestraehnen(b, r.randint(2, 6), 1, 2)
    if r.random() < .2: baumpilz(b, 1, int(h * .5))
    return b


def weide(r):
    b = Baum(r, 'oak', 'oak')
    h = r.randint(5, 8)
    w = 2 if r.random() < .4 else 1
    pts = kurve(r, h, r.uniform(1.0, 2.8), r.random() * 6.283, r.uniform(.3, 1.0))
    b.trunk(pts, w)
    for _ in range(r.randint(3, 5)):
        base = bei(pts, r.uniform(.55, .85) * h)
        tip = ast(b, base, r.random() * 6.283, r.uniform(2.5, 4), r.uniform(.5, 2))
        b.blob(tip, r.uniform(2.5, 3.2), r.uniform(2.5, 3.2), r.uniform(1.8, 2.4), ero=.4)
    top = pts[-1]
    b.blob((top[0], top[1], top[2] + 1.2), 3.0, 3.0, 2.2, ero=.4)
    haengestraehnen(b, r.randint(28, 45), 2, 6)
    wurzelanlauf(b, r.randint(2, 4), r.randint(1, 2), hoch=w > 1)
    if r.random() < .3: moos(b, .3)
    return b


def fichte(r):
    b = Baum(r, 'spruce', 'spruce')
    h = r.randint(12, 22)
    pts = kurve(r, h, r.uniform(0, .8), r.random() * 6.283, r.uniform(0, .3), step=4)
    b.trunk(pts, 1)
    z0 = r.randint(2, 4)
    rmax = r.uniform(3.0, 4.6)
    schief = r.uniform(.0, .45)
    for z in range(z0, h + 1):
        t = (z - z0) / max(1, h - z0)
        rb = rmax * (1 - t) ** 0.88 + 0.4
        radius = rb if (z - z0) % 2 == 0 else rb * 0.42
        c = bei(pts, z)
        for x in range(-int(radius) - 1, int(radius) + 2):
            for y in range(-int(radius) - 1, int(radius) + 2):
                d = math.hypot(x, y)
                if d <= radius * (0.85 + 0.3 * r.random()) + 0.2 and (x, y) != (0, 0):
                    b.leaves.add((int(round(c[0])) + x, int(round(c[1])) + y, z))
                    if d > radius - 1.0 and r.random() < .55 and z > z0:
                        b.leaves.add((int(round(c[0])) + x, int(round(c[1])) + y, z - 1))
    top = pts[-1]
    b.leaves.add((int(round(top[0])), int(round(top[1])), int(top[2]) + 1))
    b.leaves.add((int(round(top[0])), int(round(top[1])), int(top[2]) + 2))
    b.leaves.add((int(round(top[0])), int(round(top[1])), int(top[2])))
    for p in [q for q in b.logs if q[2] >= h - 1]:
        b.logs.pop(p)
    wurzelanlauf(b, r.randint(1, 3), 1)
    return b


def kiefer(r):
    b = Baum(r, 'spruce', 'spruce')
    h = r.randint(9, 16)
    pts = kurve(r, h, r.uniform(.5, 2.4), r.random() * 6.283, r.uniform(.2, 1.2))
    b.trunk(pts, 1)
    top = pts[-1]
    b.blob((top[0], top[1], top[2] + 1), r.uniform(2.4, 3.2), r.uniform(2.4, 3.2), r.uniform(1.4, 1.9), ero=.5)
    for _ in range(r.randint(3, 6)):
        base = bei(pts, r.uniform(.55, .95) * h)
        tip = ast(b, base, r.random() * 6.283, r.uniform(2.5, 5), r.uniform(0, 2))
        b.blob(tip, r.uniform(2.0, 3.0), r.uniform(2.0, 3.0), r.uniform(1.1, 1.6), ero=.5)
    wurzelanlauf(b, r.randint(1, 3), 1)
    if r.random() < .15: baumpilz(b, 1, int(h * .4))
    return b


def uralte_eiche(r):
    """Uralter Baum: Stamm aus 5 Bloecken im Querschnitt, tiefe waagerechte Aeste, Hoehle, Moos, Efeu, Pilze."""
    b = Baum(r, 'dark_oak', 'oak')
    h = r.randint(9, 13)
    pts = kurve(r, h, r.uniform(0, 1.4), r.random() * 6.283, r.uniform(0, .6), step=3)
    mid = int(h * .5)
    b.trunk([p for p in pts if p[2] <= mid] + [bei(pts, mid)], 3)
    b.trunk([bei(pts, mid)] + [p for p in pts if p[2] > mid], 2)
    top = pts[-1]
    for _ in range(r.randint(4, 6)):
        base = bei(pts, r.uniform(.5, .72) * h)
        tip = ast(b, base, r.random() * 6.283, r.uniform(4.5, 6.5), r.uniform(.3, 2.2), 2 if r.random() < .5 else 1)
        b.blob(tip, r.uniform(3.0, 3.6), r.uniform(3.0, 3.6), r.uniform(2.4, 3.0), ero=.4)
        if r.random() < .6:
            t2 = ast(b, tip, r.random() * 6.283, r.uniform(1.5, 2.5), r.uniform(.5, 1.5))
            b.blob(t2, 2.4, 2.4, 2.0, ero=.4)
    b.blob((top[0], top[1], top[2] + 1.5), r.uniform(3.4, 4.4), r.uniform(3.4, 4.4), r.uniform(2.6, 3.2), ero=.4)
    wurzelanlauf(b, r.randint(5, 7), r.randint(2, 3), hoch=True)
    if r.random() < .6: hoehle(b, 1, 3)
    moos(b, .5)
    efeu(b, r.randint(3, 6), int(h * .7))
    baumpilz(b, r.randint(1, 3), int(h * .55))
    return b


def zypresse(r):
    b = Baum(r, 'spruce', 'spruce')
    h = r.randint(9, 15)
    pts = kurve(r, h, r.uniform(0, .8), r.random() * 6.283, r.uniform(0, .25), step=3)
    b.trunk(pts, 1)
    rm = r.uniform(1.5, 2.2)
    for z in range(2, h + 2):
        t = min(1.0, (z - 1) / (h * 0.98))
        rad = rm * (math.sin(math.pi * t) ** 0.7) + (0.3 if z < h else 0)
        c = bei(pts, min(z, h))
        for x in range(-3, 4):
            for y in range(-3, 4):
                if math.hypot(x, y) <= rad and (r.random() > .18 or z >= h - 1):
                    b.leaves.add((int(round(c[0])) + x, int(round(c[1])) + y, z))
    return b


def olive(r):
    b = Baum(r, 'acacia', 'acacia')
    h = r.randint(3, 5)
    a0 = r.random() * 6.283
    for k in range(r.randint(2, 3)):
        a = a0 + k * r.uniform(1.6, 2.6)
        pts = kurve(r, h + r.randint(0, 1), r.uniform(1.8, 3.4), a, r.uniform(.2, .8), step=1)
        b.trunk(pts, 2 if (k == 0 and r.random() < .35) else 1)
        top = pts[-1]
        b.blob((top[0], top[1], top[2] + .8), r.uniform(2.4, 3.4), r.uniform(2.4, 3.4), r.uniform(1.6, 2.2), ero=.55)
    wurzelanlauf(b, r.randint(1, 3), 1)
    return b


def pinie(r):
    b = Baum(r, 'acacia', 'oak')
    h = r.randint(8, 13)
    pts = kurve(r, h, r.uniform(.4, 2.2), r.random() * 6.283, r.uniform(.2, .9), step=3)
    b.trunk(pts, 1)
    top = pts[-1]
    b.blob((top[0], top[1], top[2] + 1.2), r.uniform(4.6, 6.0), r.uniform(4.6, 6.0), r.uniform(1.5, 2.1), ero=.5)
    for _ in range(r.randint(2, 3)):
        base = bei(pts, r.uniform(.75, .95) * h)
        tip = ast(b, base, r.random() * 6.283, r.uniform(2.5, 4.5), r.uniform(1, 2.5))
        b.blob(tip, r.uniform(2.6, 3.6), r.uniform(2.6, 3.6), r.uniform(1.1, 1.5), ero=.5)
    wurzelanlauf(b, r.randint(1, 3), 1)
    return b


def palme(r):
    b = Baum(r, 'jungle', 'jungle')
    h = r.randint(7, 12)
    pts = kurve(r, h, r.uniform(1.0, 3.2), r.random() * 6.283, r.uniform(0, .5), step=2)
    b.trunk(pts, 1)
    top = pts[-1]
    n = r.randint(7, 9)
    a0 = r.random() * 6.283
    for k in range(n):
        a = a0 + k * 6.283 / n + r.uniform(-.2, .2)
        L = r.randint(4, 6)
        ca, sa = math.cos(a), math.sin(a)
        for t in range(1, L + 1):
            x = int(round(top[0] + ca * t)); y = int(round(top[1] + sa * t))
            z = int(round(top[2] + 1 - 0.13 * t * t + (0.6 if t < 3 else 0)))
            b.leaves.add((x, y, z))
            if 1 < t < L:
                for sgn in (-1, 1):
                    if r.random() < .9:
                        b.leaves.add((int(round(x - sa * sgn)), int(round(y + ca * sgn)), z))
                        if t > 2 and r.random() < .5:
                            b.leaves.add((int(round(x - sa * sgn)), int(round(y + ca * sgn)), z - 1))
    b.leaves.add((int(round(top[0])), int(round(top[1])), int(top[2]) + 1))
    return b


def totbaum(r):
    wood = r.choice(['oak', 'oak', 'spruce', 'birch', 'dark_oak'])
    b = Baum(r, wood, 'oak')
    h = r.randint(7, 14)
    pts = kurve(r, h, r.uniform(0, 1.6), r.random() * 6.283, r.uniform(0, .8))
    hb = max(5, int(h * r.uniform(.75, 1.0)))
    w = 2 if (h >= 9 and r.random() < .4) else 1
    b.trunk([p for p in pts if p[2] <= hb] + [bei(pts, hb)], w)
    for _ in range(r.randint(2, 4)):
        base = bei(pts, r.uniform(.4, .95) * hb)
        ast(b, base, r.random() * 6.283, r.uniform(2, 4.5), r.uniform(-1, 2.5))
    if r.random() < .5:   # abgebrochene Spitze: schraeger Stumpf
        t = bei(pts, hb)
        b.line(t, (t[0] + r.uniform(-1.5, 1.5), t[1] + r.uniform(-1.5, 1.5), t[2] + 1), 1)
    wurzelanlauf(b, r.randint(1, 3), 1)
    baumpilz(b, r.randint(1, 3), int(hb * .7))
    if r.random() < .5: moos(b, .3)
    return b


def kirsche(r):
    b = Baum(r, 'cherry', 'cherry')
    h = r.randint(5, 8)
    pts = kurve(r, h, r.uniform(.5, 2.0), r.random() * 6.283, r.uniform(.3, 1.0))
    b.trunk(pts, 1)
    for _ in range(r.randint(3, 5)):
        base = bei(pts, r.uniform(.5, .8) * h)
        tip = ast(b, base, r.random() * 6.283, r.uniform(2.5, 4), r.uniform(.5, 2))
        b.blob(tip, r.uniform(2.6, 3.4), r.uniform(2.6, 3.4), r.uniform(1.8, 2.4), ero=.4)
    top = pts[-1]
    b.blob((top[0], top[1], top[2] + 1.2), 3.0, 3.0, 2.2, ero=.4)
    wurzelanlauf(b, r.randint(2, 3), 1)
    return b


def bluete(r):
    b = Baum(r, 'oak', 'flowering_azalea')
    h = r.randint(4, 6)
    pts = kurve(r, h, r.uniform(0, 1.2), r.random() * 6.283, r.uniform(0, .5))
    b.trunk(pts, 1)
    top = pts[-1]
    b.blob((top[0], top[1], top[2] + 1.0), r.uniform(2.8, 3.4), r.uniform(2.8, 3.4), r.uniform(2.2, 2.8), ero=.4)
    for _ in range(r.randint(1, 3)):
        a = r.random() * 6.283
        b.blob((top[0] + math.cos(a) * 2, top[1] + math.sin(a) * 2, top[2]), 2.2, 2.2, 1.8, ero=.4)
    return b


# ---------------------------------------------------------------- Arten fuer Rhun, Savanne und Dschungel (v6)
def _strebe(b, x0, y0, x1, y1, dx, dy, laenge, hoehe):
    """Brettwurzel: waagerecht vom Stammrand nach aussen, nach aussen hin niedriger (Stuetzwurzel der Urwaldriesen)."""
    for k in range(1, laenge + 1):
        hh = max(1, hoehe - (k * hoehe) // (laenge + 1) - (1 if k > 1 else 0))
        for z in range(hh):
            b.log(x0 + dx * k, y0 + dy * k, z, None)
            if k <= 2 and dx != 0 and dy != 0:
                b.log(x0 + dx * k, y0 + dy * (k - 1), z, None)


def urwaldriese(r):
    """Dschungelriese: 2x2-Stamm, Brettwurzeln, breite flache Krone, Lianen am Stamm und Haengestraehnen."""
    b = Baum(r, 'jungle', 'jungle')
    h = r.randint(15, 24)
    pts = kurve(r, h, r.uniform(0, 1.8), r.random() * 6.283, r.uniform(0, .8), step=3)
    hb = int(h * r.uniform(.8, .9))
    b.trunk([p for p in pts if p[2] <= hb] + [bei(pts, hb)], 2)
    for (x0, y0, dx, dy) in ((0, 0, -1, -1), (1, 0, 1, -1), (0, 1, -1, 1), (1, 1, 1, 1)):
        if r.random() < .85:
            _strebe(b, x0, y0, x0, y0, dx, dy, r.randint(2, 4), r.randint(3, 5))
    for (x0, y0, dx, dy) in ((0, 0, -1, 0), (1, 1, 1, 0), (0, 0, 0, -1), (1, 1, 0, 1)):
        if r.random() < .45:
            _strebe(b, x0, y0, x0, y0, dx, dy, r.randint(1, 3), r.randint(2, 3))
    top = pts[-1] if pts[-1][2] <= hb else bei(pts, hb)
    for _ in range(r.randint(3, 5)):
        base = bei(pts, r.uniform(.6, .9) * hb)
        tip = ast(b, base, r.random() * 6.283, r.uniform(3.5, 5), r.uniform(1, 3))
        b.blob(tip, r.uniform(3.2, 4.2), r.uniform(3.2, 4.2), r.uniform(1.6, 2.2), ero=.5)
    b.blob((top[0] + .5, top[1] + .5, top[2] + 1.2), r.uniform(4.2, 5.6), r.uniform(4.2, 5.6), r.uniform(2.0, 2.8), ero=.5)
    efeu(b, r.randint(6, 12), int(hb * .85))
    haengestraehnen(b, r.randint(10, 20), 1, 4)
    if r.random() < .5: moos(b, .35)
    return b


def baobab(r):
    """Affenbrotbaum: massiger runder Stamm (Radius 2 bis 3), oben wenige dicke Aeste mit lichten, flachen Laubschirmen."""
    b = Baum(r, 'acacia', 'acacia')
    h = r.randint(8, 12)
    ph = r.random() * 6.283
    for z in range(h + 1):
        rad = 2.35 + .35 * math.sin(ph + z * .5) - .07 * z + (.5 if z < 2 else 0)
        rad = max(rad, 1.5)
        for x in range(-4, 5):
            for y in range(-4, 5):
                if x * x + y * y <= rad * rad:
                    b.log(x, y, z, None)
    top = (0.0, 0.0, float(h))
    for k in range(r.randint(4, 6)):
        a = k * 6.283 / 6 + r.uniform(-.3, .3)
        L = r.uniform(3.5, 5.5)
        tip = ast(b, (math.cos(a) * 1.2, math.sin(a) * 1.2, top[2] - 1), a, L, r.uniform(2, 4), 1)
        if r.random() < .5:
            tip2 = ast(b, tip, a + r.uniform(-.8, .8), r.uniform(1.5, 2.5), r.uniform(1, 2.2), 1)
            tip = tip2
        b.blob((tip[0], tip[1], tip[2] + .5), r.uniform(2.3, 3.0), r.uniform(2.3, 3.0), r.uniform(.8, 1.2), ero=.9)
    if r.random() < .3: hoehle(b, 1, 2)
    return b


def akazie(r):
    """Schirmakazie: schlanker, schiefer Stamm, Gabelung, flache weite Schirmkrone."""
    b = Baum(r, 'acacia', 'acacia')
    h = r.randint(5, 8)
    pts = kurve(r, h, r.uniform(.8, 2.6), r.random() * 6.283, r.uniform(.2, .9), step=1)
    hb = max(3, int(h * r.uniform(.55, .7)))
    b.trunk([p for p in pts if p[2] <= hb] + [bei(pts, hb)], 1)
    base = bei(pts, hb)
    n = r.randint(2, 3)
    a0 = r.random() * 6.283
    for k in range(n):
        a = a0 + k * 6.283 / n + r.uniform(-.4, .4)
        tip = ast(b, base, a, r.uniform(2, 3.2), r.uniform(2, 3.2))
        b.blob((tip[0], tip[1], tip[2] + .6), r.uniform(3.2, 4.6), r.uniform(3.2, 4.6), r.uniform(.8, 1.1), ero=.55)
    wurzelanlauf(b, r.randint(0, 2), 1)
    return b


def bambus(r):
    """Bambushain: Horst aus 4 bis 8 Halmen verschiedener Hoehe."""
    b = Baum(r, 'jungle', 'jungle')
    n = r.randint(4, 8)
    zellen = [(x, y) for x in range(-2, 3) for y in range(-2, 3) if x * x + y * y <= 5]
    r.shuffle(zellen)
    for (x, y) in zellen[:n]:
        H = r.randint(7, 13)
        for z in range(H):
            lv = 'large' if z >= H - 2 else 'small' if z >= H - 4 else 'none'
            b.extra[(x, y, z)] = 'bamboo[age=%d,leaves=%s,stage=0]' % (1 if z >= 1 else 0, lv)
    return b


def banyan(r):
    """Banyan oder Wuergefeige: breite Krone auf kurzem Stamm, vom Kronenrand haengen Luftwurzeln als Staemme bis zum Boden."""
    b = Baum(r, 'mangrove' if r.random() < .0 else 'jungle', 'jungle')
    h = r.randint(7, 10)
    pts = kurve(r, h, r.uniform(0, 1.2), r.random() * 6.283, r.uniform(0, .6), step=2)
    b.trunk(pts, 2)
    top = pts[-1]
    tips = []
    for k in range(r.randint(4, 6)):
        a = k * 6.283 / 5 + r.uniform(-.4, .4)
        base = bei(pts, r.uniform(.6, .9) * h)
        tip = ast(b, base, a, r.uniform(4, 6.5), r.uniform(0, 2))
        tips.append(tip)
        b.blob((tip[0], tip[1], tip[2] + .8), r.uniform(3.0, 3.8), r.uniform(3.0, 3.8), r.uniform(1.4, 1.9), ero=.5)
    b.blob((top[0] + .5, top[1] + .5, top[2] + 1.0), 3.8, 3.8, 2.2, ero=.5)
    for tip in tips:
        if r.random() < .8:
            x, y = int(round(tip[0])), int(round(tip[1]))
            for z in range(int(tip[2]) - 1, -1, -1):
                if (x, y, z) in b.logs: break
                b.log(x, y, z, None)
    for _ in range(r.randint(2, 4)):
        a = r.random() * 6.283; d = r.uniform(2.5, 4.5)
        x, y = int(round(math.cos(a) * d)), int(round(math.sin(a) * d))
        zt = int(top[2] - 3)
        for z in range(zt, -1, -1): b.log(x, y, z, None)
    wurzelanlauf(b, r.randint(2, 4), 2)
    efeu(b, r.randint(2, 5), h)
    return b


ARTEN = {
    'oak': eiche, 'beech': buche, 'birch': birke, 'willow': weide, 'spruce': fichte, 'pine': kiefer,
    'ancient': uralte_eiche, 'cherry': kirsche, 'blossom': bluete, 'cypress': zypresse, 'olive': olive, 'stonepine': pinie, 'palm': palme, 'dead': totbaum,
    'jungle': urwaldriese, 'baobab': baobab, 'acacia': akazie, 'bamboo': bambus, 'banyan': banyan,
}
ARTNAMEN = {
    'oak': 'Eiche', 'beech': 'Buche', 'birch': 'Birke', 'willow': 'Trauerweide', 'spruce': 'Fichte', 'pine': 'Waldkiefer',
    'ancient': 'Uralter Baum', 'cherry': 'Kirschbaum', 'blossom': 'Bluetenbaum', 'cypress': 'Zypresse', 'olive': 'Olive', 'stonepine': 'Pinie', 'palm': 'Dattelpalme', 'dead': 'Totholzbaum',
    'jungle': 'Urwaldriese', 'baobab': 'Affenbrotbaum', 'acacia': 'Schirmakazie', 'bamboo': 'Bambushain', 'banyan': 'Banyan (Wuergefeige)',
}


_N6 = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]


def verbinde_baum(t, maxlen=7):
    """Macht jeden Baum flaechenverbunden: Teile, die nur ueber Kanten/Ecken oder gar nicht am Stamm haengen, werden ueber eine kurze
    Bruecke (Holz, wenn eine Seite Holz ist, sonst Laub) angebunden; ist die Luecke groesser als maxlen, wird der Teil entfernt."""
    t = {p: b for p, b in t.items() if b != 'air'}
    for _runde in range(40):
        ok = {p for p in t if p[2] <= 0}
        st = list(ok)
        while st:
            x, y, z = st.pop()
            for d in _N6:
                q = (x + d[0], y + d[1], z + d[2])
                if q in t and q not in ok: ok.add(q); st.append(q)
        rest = set(t) - ok
        if not rest: break
        # kleinste Komponente der losen Teile
        p0 = next(iter(rest)); comp = {p0}; st = [p0]
        while st:
            x, y, z = st.pop()
            for d in _N6:
                q = (x + d[0], y + d[1], z + d[2])
                if q in rest and q not in comp: comp.add(q); st.append(q)
        best = None
        mainl = list(ok)
        for p in comp:
            for q in mainl:
                dd = abs(p[0] - q[0]) + abs(p[1] - q[1]) + abs(p[2] - q[2])
                if best is None or dd < best[0]: best = (dd, p, q)
        if best is None or best[0] - 1 > maxlen:
            for p in comp: del t[p]
            continue
        _, p, q = best
        holz = 'log' in t[p] or 'log' in t[q] or 'wood' in t[p] or 'wood' in t[q]
        islog = lambda b: 'log' in b or 'wood' in b
        vorlage = (t[p] if islog(t[p]) else t[q]) if holz else t[p]
        if holz: vorlage = vorlage.replace('axis=x', 'axis=y').replace('axis=z', 'axis=y')
        x, y, z = p
        pfad = []
        for ax in (2, 0, 1):
            while (x, y, z)[ax] != q[ax]:
                v = [x, y, z]; v[ax] += 1 if q[ax] > v[ax] else -1; x, y, z = v
                pfad.append((x, y, z))
        for c in pfad[:-1]:
            if c not in t: t[c] = vorlage
    return t


def baum_varianten(art, n=ANZAHL, seed=4711):
    """n Varianten einer Art als Liste von Voxelvorlagen."""
    out = []
    for i in range(n):
        r = random.Random('%s-%d-%d' % (art, seed, i))
        out.append(verbinde_baum(ARTEN[art](r).fertig()))
    return out


if __name__ == '__main__':
    # Vorschau: Kontaktbogen je Art als PNG, schraege Ansicht
    import os
    import sys
    from PIL import Image, ImageDraw

    def farbe(name, tief):
        n = name.split('[')[0].replace('minecraft:', '')
        base = {
            'oak_leaves': (86, 140, 50), 'birch_leaves': (128, 167, 85), 'spruce_leaves': (60, 100, 60), 'acacia_leaves': (110, 150, 60),
            'jungle_leaves': (60, 150, 40), 'oak_log': (110, 85, 50), 'birch_log': (225, 225, 215), 'spruce_log': (70, 52, 32),
            'dark_oak_log': (55, 40, 25), 'acacia_log': (120, 110, 100), 'jungle_log': (95, 80, 45), 'vine': (40, 110, 30),
            'brown_mushroom_block': (150, 110, 80), 'moss_carpet': (90, 110, 40), 'bamboo': (150, 170, 60),
        }.get(n, (255, 0, 255))
        f = 1.0 - 0.025 * tief
        return tuple(int(max(0, min(255, c * f))) for c in base)

    ordner = sys.argv[1] if len(sys.argv) > 1 else 'vorschau'
    os.makedirs(ordner, exist_ok=True)
    S = 7
    arten = sys.argv[2:] or list(ARTEN)
    for art in arten:
        vs = baum_varianten(art)
        zell = 22 * S
        W, H = 4 * zell * 2 // 2 + 8, 4 * (30 * S) + 8
        img = Image.new('RGB', (4 * 24 * S, 4 * 34 * S), (200, 215, 230))
        dr = ImageDraw.Draw(img)
        for i, v in enumerate(vs):
            ox = (i % 4) * 24 * S + 12 * S
            oy = (i // 4) * 34 * S + 32 * S
            for (x, y, z), nm in sorted(v.items(), key=lambda kv: -kv[0][1]):
                sx = ox + (x + 0.45 * y) * S
                sy = oy - (z + 0.3 * y) * S
                dr.rectangle([sx, sy - S, sx + S - 1, sy - 1], fill=farbe(nm, y + 10))
            dr.line([ox - 6 * S, oy, ox + 6 * S, oy], fill=(90, 130, 60), width=2)
        img.save(os.path.join(ordner, 'baum_%s.png' % art))
        print(art, len(vs), 'Varianten, Bloecke je Baum Mittel %d' % (sum(len(v) for v in vs) / len(vs)))
