"""Elemente: Dorfer und Siedlungen, zusammengesetzt aus Einzelbauten, Wegen und Landschaftselementen."""
import math

from katalog import elem, rnd, uni, wahl, platziere, palisade, baum_vox, rand_scheibe
from voxel import stairs, slab


def strasse(v, x0, x1, y, breite=3, mat=('dirt_path', 'dirt_path', 'coarse_dirt')):
    for x in range(x0, x1 + 1):
        for dy in range(-(breite // 2), breite // 2 + 1):
            v.set(x, y + dy, -1, wahl(v, list(mat)))


def baeume(v, n, x0, y0, x1, y1, arten=('oak', 'birch', 'beech')):
    """Setzt Baeume nur dorthin, wo sie keinen bestehenden Block ueberschreiben (Leitern, Stege, Waende bleiben heil)."""
    from begehbar import frei
    for _ in range(n):
        t = baum_vox(wahl(v, list(arten)), rnd(v, 0, 15))
        for _versuch in range(25):
            ox, oy = rnd(v, x0, x1), rnd(v, y0, y1)
            if all((b2 == 'air' or v.b.get((p[0] + ox, p[1] + oy, p[2])) is None or frei(v.b.get((p[0] + ox, p[1] + oy, p[2]))))
                   for p, b2 in t.b.items() if p[2] >= 0):
                v.einfuegen(t, ox, oy, 0); break



# ------------------------------------------------------------------ organischer Dorfbau
# Statt Rastern und Rechtecken: geschwungene Hauptstrasse mit Abzweigen, unregelmaessiger Platz, Haeuser entlang der Wege mit der Tuer
# zum naechsten Weg gedreht, runde Gaerten und Felder, eine verwinkelte Grenze (Hecke, Palisade, Mauer) mit Toren an den Wegen.

_FP = {}


def _radius(name, i):
    key = (name, i)
    if key not in _FP:
        from katalog import erzeuge, finde
        x0, y0, z0, x1, y1, z1 = erzeuge(finde(name), i).grenzen()
        _FP[key] = max(x1 - x0, y1 - y0) / 2.0 * .8 + 1.0
    return _FP[key]


def _tuerdrehung(dx, dy):
    """Drehung k, sodass die Tuer (Suedseite, +y) in Richtung (dx, dy) zeigt."""
    if abs(dx) > abs(dy): return 1 if dx < 0 else 3
    return 0 if dy > 0 else 2


class Dorf:
    def __init__(s, v, rx, ry, phase=None):
        s.v = v; s.rx = rx; s.ry = ry; s.belegt = {}; s.weg = []; v._dorf = s
        r = v.r
        s.ph = phase if phase is not None else [r.uniform(0, 6.28) for _ in range(4)]
        s.amp = [r.uniform(.05, .12), r.uniform(.03, .08), r.uniform(.02, .05)]

    def rand(s, a):
        """Normierter Radius der unregelmaessigen Grenze bei Winkel a."""
        return 1 + s.amp[0] * math.sin(3 * a + s.ph[0]) + s.amp[1] * math.sin(5 * a + s.ph[1]) + s.amp[2] * math.sin(8 * a + s.ph[2])

    def innen(s, x, y, f=1.0):
        a = math.atan2(y / s.ry, x / s.rx)
        return math.hypot(x / s.rx, y / s.ry) <= s.rand(a) * f

    def sperre(s, x, y, r):
        for dx in range(-int(r) - 1, int(r) + 2):
            for dy in range(-int(r) - 1, int(r) + 2):
                if dx * dx + dy * dy <= r * r: s.belegt[(round(x) + dx, round(y) + dy)] = 1

    def frei_kreis(s, x, y, r):
        for dx in range(-int(r) - 1, int(r) + 2):
            for dy in range(-int(r) - 1, int(r) + 2):
                if dx * dx + dy * dy <= r * r and (round(x) + dx, round(y) + dy) in s.belegt: return False
        return True

    def kurve(s, pts, n=None):
        """Catmull-Rom durch die Stuetzpunkte, dicht abgetastet."""
        P = [pts[0]] + list(pts) + [pts[-1]]
        out = []
        for k in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[k - 1], P[k], P[k + 1], P[k + 2]
            L = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) * 1.4))
            for t in range(L):
                u = t / L
                out.append(tuple(.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * u + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * u * u + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * u ** 3) for c in (0, 1)))
        out.append(tuple(pts[-1]))
        return out

    def strasse(s, pts, breite=3, mat=('dirt_path', 'dirt_path', 'coarse_dirt', 'gravel')):
        v = s.v
        K = s.kurve(pts)
        for (x, y) in K:
            r = breite / 2.0
            for dx in range(-int(r) - 1, int(r) + 2):
                for dy in range(-int(r) - 1, int(r) + 2):
                    if dx * dx + dy * dy <= r * r + .3:
                        v.set(round(x) + dx, round(y) + dy, -1, wahl(v, list(mat)))
            s.sperre(x, y, r + .8)
        s.weg += K
        return K

    def platz(s, cx, cy, r, mat=('cobblestone', 'gravel', 'dirt_path', 'stone')):
        v = s.v
        for x in range(int(cx - r - 3), int(cx + r + 4)):
            for y in range(int(cy - r - 3), int(cy + r + 4)):
                a = math.atan2(y - cy, x - cx)
                rr = r * (1 + .12 * math.sin(4 * a + s.ph[3]) + .06 * math.sin(7 * a + s.ph[0]))
                if math.hypot(x - cx, y - cy) <= rr:
                    v.set(x, y, -1, wahl(v, list(mat)))
        s.sperre(cx, cy, r + 1)

    def blob(s, cx, cy, rx, ry, f, sperre=True):
        """Unregelmaessige Flaeche; f(x, y, rand) setzt Bloecke. rand ist 0 bis 1 (0 = Mitte)."""
        v = s.v
        ph = v.r.uniform(0, 6.28)
        for x in range(int(cx - rx - 3), int(cx + rx + 4)):
            for y in range(int(cy - ry - 3), int(cy + ry + 4)):
                a = math.atan2((y - cy) / ry, (x - cx) / rx)
                k = 1 + .16 * math.sin(3 * a + ph) + .09 * math.sin(5 * a + ph * 2)
                d = math.hypot((x - cx) / rx, (y - cy) / ry) / k
                if d <= 1: f(x, y, d)
        if sperre: s.sperre(cx, cy, max(rx, ry) * .9)

    def haus(s, name, var, x, y, ziel=None, reserve=0):
        """Haus mit der Tuer zu `ziel` (Standard: naechster Wegpunkt) drehen und setzen, wenn Platz ist."""
        if ziel is None:
            ziel = min(s.weg, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2) if s.weg else (0, 0)
        r = _radius(name, var)
        if not s.frei_kreis(x, y, r): return False
        platziere(s.v, name, var, round(x), round(y), _tuerdrehung(ziel[0] - x, ziel[1] - y))
        s.sperre(x, y, r + reserve)
        return True

    def haeuser_am_weg(s, K, liste, n, abstand=(6.5, 10), schritt=5, f_innen=.9):
        """Haeuser links und rechts der Kurve K (mehrere Durchgaenge, bis n gesetzt sind)."""
        v = s.v; gesetzt = 0; k = 0
        for _durchgang in range(6):
            idx = list(range(2, len(K) - 2, max(2, schritt - _durchgang // 2))); v.r.shuffle(idx)
            for j in idx:
                if gesetzt >= n: return gesetzt
                p, q = K[j], K[min(len(K) - 1, j + 2)]
                tx, ty = q[0] - p[0], q[1] - p[1]
                L = math.hypot(tx, ty) or 1
                nx, ny = -ty / L, tx / L
                sides = [-1, 1]; v.r.shuffle(sides)
                for side in sides:
                    nm, vr = liste[k % len(liste)]
                    d = max(v.r.uniform(*abstand), _radius(nm, vr) + 3.6 + v.r.uniform(0, 2.5))
                    x, y = p[0] + nx * d * side + tx / L * v.r.uniform(-2, 2), p[1] + ny * d * side + ty / L * v.r.uniform(-2, 2)
                    if not s.innen(x, y, f_innen): continue
                    name, var = liste[k % len(liste)]
                    if s.haus(name, var, x, y, ziel=p): gesetzt += 1; k += 1; break
        return gesetzt

    def grenze(s, art='hecke', tore_an_wegen=True, hoehe=3):
        """Verwinkelte Grenze entlang des unregelmaessigen Randes; an den Wegen bleibt eine Luecke (Tor)."""
        v = s.v
        n = int(2 * math.pi * max(s.rx, s.ry) * 1.6)
        done = set()
        for t in range(n):
            a = t / n * 2 * math.pi
            r = s.rand(a)
            x = round(math.cos(a) * s.rx * r); y = round(math.sin(a) * s.ry * r)
            if (x, y) in done: continue
            done.add((x, y))
            if tore_an_wegen and any((x - p[0]) ** 2 + (y - p[1]) ** 2 < 4.0 ** 2 for p in s.weg): 
                if art in ('palisade', 'mauer', 'lehmmauer', 'dorn') and any((x - p[0]) ** 2 + (y - p[1]) ** 2 < 4.2 ** 2 for p in s.weg):
                    continue
                if art in ('hecke', 'zaun') : continue
            if art == 'hecke':
                v.set(x, y, -1, 'grass_block'); v.set(x, y, 0, 'oak_leaves[distance=1,persistent=true]')
                if (x * 3 + y) % 3: v.set(x, y, 1, 'oak_leaves[distance=1,persistent=true]')
            elif art == 'palisade':
                hh = hoehe + (1 if (x * 7 + y * 3) % 4 == 0 else 0)
                for z in range(hh): v.set(x, y, z, 'spruce_log[axis=y]')
                if (x + y) % 2 == 0: v.set(x, y, hh, 'spruce_fence')
            elif art == 'mauer':
                for z in range(hoehe): v.set(x, y, z, 'stone_bricks' if z < hoehe - 1 else 'stone_brick_slab[type=bottom]' if False else 'stone_bricks')
                v.set(x, y, hoehe, 'stone_brick_wall') if (x + y) % 2 == 0 else None
            elif art == 'zaun':
                v.set(x, y, 0, 'oak_fence')
            elif art == 'lehmmauer':
                for z in range(hoehe): v.set(x, y, z, wahl(v, ['mud_bricks', 'mud_bricks', 'sandstone', 'packed_mud']))
                v.set(x, y, hoehe, 'sandstone_wall' if (x + y) % 2 == 0 else 'sandstone_slab[type=bottom]')
            elif art == 'dorn':
                # Dornenhecke der Savanne: Akazienlaub, Dornbuesche und Totholz, unregelmaessig hoch
                v.set(x, y, 0, wahl(v, ['acacia_leaves[distance=1,persistent=true]', 'acacia_leaves[distance=1,persistent=true]', 'sweet_berry_bush[age=3]', 'dead_bush']))
                if v.r.random() < .55: v.set(x, y, 1, wahl(v, ['acacia_leaves[distance=1,persistent=true]', 'acacia_fence', 'dead_bush']))
                if v.r.random() < .2: v.set(x, y, 2, 'acacia_leaves[distance=1,persistent=true]')

    def laternen(s, K, abstand=7, versatz=2.4):
        v = s.v
        for j in range(0, len(K) - 1, abstand):
            p, q = K[j], K[min(len(K) - 1, j + 1)]
            tx, ty = q[0] - p[0], q[1] - p[1]; L = math.hypot(tx, ty) or 1
            side = 1 if (j // abstand) % 2 else -1
            x, y = round(p[0] - ty / L * versatz * side), round(p[1] + tx / L * versatz * side)
            if (x, y) not in s.belegt or True:
                v.set(x, y, 0, 'oak_fence'); v.set(x, y, 1, 'lantern[hanging=false]')

    def baeume(s, n, arten, rmin=0, aussen=False):
        v = s.v
        from begehbar import frei as _fr
        for _ in range(n):
            t = baum_vox(wahl(v, list(arten)), rnd(v, 0, 15))
            for _v in range(30):
                a = v.r.uniform(0, 6.28); d = v.r.uniform(rmin, 1.15 if aussen else .95)
                ox, oy = round(math.cos(a) * s.rx * d), round(math.sin(a) * s.ry * d)
                if not s.frei_kreis(ox, oy, 3): continue
                if all(v.b.get((p[0] + ox, p[1] + oy, p[2])) is None or _fr(v.b.get((p[0] + ox, p[1] + oy, p[2]))) for p, b2 in t.b.items() if p[2] >= 0 and b2 != 'air'):
                    v.einfuegen(t, ox, oy, 0); s.sperre(ox, oy, 2); break

    def beet_suche(s, r, art='ackerland', n=40, f=.85):
        v = s.v
        for _ in range(n):
            a = v.r.uniform(0, 6.28); dd = v.r.uniform(.25, f)
            x, y = math.cos(a) * s.rx * dd, math.sin(a) * s.ry * dd
            if s.innen(x, y, f) and s.beet(x, y, r, art): return True
        return False

    def beet(s, x, y, r, art='ackerland'):
        """Runder Garten oder Acker."""
        v = s.v
        if not s.frei_kreis(x, y, r): return False
        kul = ['wheat[age=7]', 'carrots[age=7]', 'potatoes[age=7]', 'beetroots[age=3]']
        kk = v.r.choice(kul)
        def f(px, py, d):
            if art == 'ackerland':
                if d > .88: v.set(px, py, -1, 'coarse_dirt') if v.r.random() < .5 else None; return
                if abs(px - x) % 4 == 3: v.set(px, py, -1, 'water' if False else 'dirt_path'); return
                v.set(px, py, -1, 'farmland[moisture=7]'); v.set(px, py, 0, kk)
            elif art == 'wiese':
                v.put(px, py, 0, wahl(v, ['poppy', 'dandelion', 'short_grass', 'cornflower', 'oxeye_daisy', 'short_grass']))
            elif art == 'obst':
                if v.r.random() < .08: v.set(px, py, 0, 'sweet_berry_bush[age=3]')
        s.blob(x, y, r, r * v.r.uniform(.7, 1.0), f)
        if art == 'ackerland' and r >= 4:
            v.set(round(x), round(y), -1, 'water')
        return True

    def bewuchs(s, dichte=.55, pal='wiese', f=1.0, nur_gras=False, aussen=2):
        """Streut Gras, hohes Gras, Farne und Blumen auf alle freien Bodenzellen im Dorf (auch ausserhalb der Grenze um `aussen` Bloecke)."""
        v = s.v
        P = {
            'wiese': [('short_grass', 50), ('tall_grass', 12), ('fern', 3), ('dandelion', 5), ('poppy', 4), ('cornflower', 3), ('oxeye_daisy', 4), ('azure_bluet', 3), ('short_grass', 20)],
            'wald': [('short_grass', 35), ('fern', 25), ('large_fern', 8), ('tall_grass', 10), ('azure_bluet', 3), ('lily_of_the_valley', 4), ('poppy', 2)],
            'karg': [('short_grass', 45), ('dead_bush', 12), ('fern', 3)],
            'oase': [('short_grass', 45), ('tall_grass', 18), ('fern', 6), ('dandelion', 4), ('azure_bluet', 4)],
            'steppe': [('short_grass', 55), ('tall_grass', 14), ('dandelion', 4), ('cornflower', 3), ('allium', 1), ('short_grass', 20)],
            'savanne': [('short_grass', 45), ('tall_grass', 28), ('dead_bush', 4), ('dandelion', 3), ('short_grass', 15)],
            'dschungel': [('fern', 30), ('large_fern', 12), ('short_grass', 25), ('tall_grass', 10), ('azure_bluet', 2), ('lily_of_the_valley', 3)],
        }[pal]
        tot = sum(w for _, w in P)
        ok_unten = (None, 'grass_block', 'dirt', 'coarse_dirt', 'podzol')
        R = int(max(s.rx, s.ry) * 1.2) + aussen + 4
        for x in range(-R, R + 1):
            for y in range(-R, R + 1):
                if not s.innen(x, y, f + aussen / max(s.rx, s.ry)): continue
                b1 = v.b.get((x, y, -1))
                if nur_gras and b1 != 'grass_block': continue
                if b1 not in ok_unten: continue
                if any(v.b.get((x, y, z)) is not None for z in (0, 1)): continue
                if any(v.b.get((x, y, z), '').startswith(('water', 'sand', 'red_sand')) for z in (-2, -3)): continue
                if v.r.random() > dichte * (1.0 if (x, y) not in s.belegt else .6): continue
                t = v.r.uniform(0, tot)
                for n, w in P:
                    t -= w
                    if t <= 0: break
                if n in ('tall_grass', 'large_fern'):
                    v.b[(x, y, 0)] = n + '[half=lower]'; v.b[(x, y, 1)] = n + '[half=upper]'
                else:
                    v.b[(x, y, 0)] = n

    def suche(s, name, var, cx, cy, rmin, rmax, ziel=None, n=60):
        v = s.v
        for _ in range(n):
            a = v.r.uniform(0, 6.28); d = v.r.uniform(rmin, rmax)
            x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
            if s.innen(x, y, .93) and s.haus(name, var, x, y, ziel=ziel): return True
        return False


def _hauptweg(d, y0=0, schlaengel=6, n=5, bogen=0.0):
    """Stuetzpunkte einer geschwungenen West-Ost-Strasse durch die Mitte."""
    v = d.v; rx = d.rx
    pts = []
    for k in range(n):
        t = k / (n - 1)
        x = -rx * 1.05 + 2 * rx * 1.05 * t
        y = y0 + v.r.uniform(-schlaengel, schlaengel) + bogen * math.sin(t * math.pi)
        pts.append((x, y))
    pts[n // 2] = (pts[n // 2][0], y0 + v.r.uniform(-2, 2))
    return pts


def _nebenweg(d, K, winkel, laenge, breite=2, mat=('dirt_path', 'coarse_dirt')):
    v = d.v
    j = v.r.randrange(len(K) // 4, 3 * len(K) // 4)
    x, y = K[j]
    pts = [(x, y)]
    for k in range(1, 4):
        a = winkel + v.r.uniform(-.35, .35)
        x += math.cos(a) * laenge / 3; y += math.sin(a) * laenge / 3
        pts.append((x, y))
    return d.strasse(pts, breite, mat)


@elem('Siedlungen', 'Hobbingen (Auenlanddorf)', 3)
def hobbingen(v, i):
    d = Dorf(v, 52, 40)
    for k, (x, y) in enumerate([(-38, -26), (-13, -31), (14, -30), (38, -24)]):
        d.haus('Hobbitbau (Smial)', (k + i) % 6, x + v.r.uniform(-3, 3), y + v.r.uniform(-3, 3), ziel=(x, 4))
    K = d.strasse(_hauptweg(d, 6, 4), 3, ('dirt_path', 'dirt_path', 'coarse_dirt'))
    K3 = _nebenweg(d, K, 1.57, 24, 2)
    d.platz(K[len(K) // 2][0], K[len(K) // 2][1], 5)
    px, py = K[len(K) // 2]
    platziere(v, 'Brunnen', i, round(px), round(py), 0)
    d.haeuser_am_weg(K, [('Auenland-Haus (Ziegel und Reet)', (i + k) % 6) for k in range(6)], 5, abstand=(9, 12), schritt=7)
    d.haeuser_am_weg(K3, [('Auenland-Haus (Ziegel und Reet)', (i + 2 + k) % 6) for k in range(3)], 2, abstand=(8, 10), schritt=5)
    d.suche('Tuempel', i, 24, 26, 2, 12)
    for k in range(4): d.beet_suche(v.r.uniform(4, 6.5), ('ackerland', 'wiese', 'ackerland', 'ackerland')[k])
    d.laternen(K, 8)
    d.baeume(16, ('oak', 'beech', 'birch'))
    d.grenze('hecke')


@elem('Siedlungen', 'Bree (Strassendorf mit Hecke)', 3)
def bree(v, i):
    d = Dorf(v, 52, 36)
    K = d.strasse(_hauptweg(d, 0, 6, 6), 5, ('cobblestone', 'gravel', 'dirt_path', 'cobblestone'))
    _nebenweg(d, K, -1.4, 22, 3); _nebenweg(d, K, 1.7, 22, 3)
    mx, my = K[len(K) // 2]
    d.platz(mx, my, 6, ('cobblestone', 'stone', 'gravel'))
    platziere(v, 'Brunnen', i, round(mx), round(my), 0)
    d.suche('Wirtshaus (Gasthof)', i, mx, my, 10, 16, ziel=(mx, my))
    d.suche('Schmiede', i, mx, my, 14, 24)
    d.haeuser_am_weg(K, [('Bree-Haus (Fachwerk)', (i + k) % 6) for k in range(6)], 12, abstand=(7, 10), schritt=4)
    for k in range(4): d.beet_suche(v.r.uniform(3.5, 5), 'ackerland')
    d.laternen(K, 7)
    d.baeume(10, ('oak', 'beech'))
    d.grenze('hecke')


@elem('Siedlungen', 'Rohan-Dorf (Palisade und Langhaeuser)', 3)
def rohan(v, i):
    d = Dorf(v, 44, 34)
    for x in range(-44, 45):
        for y in range(-34, 35):
            if d.innen(x, y, .98) and v.r.random() < .22: v.set(x, y, -1, wahl(v, ['coarse_dirt', 'dirt_path', 'grass_block']))
    d.platz(0, 0, 8, ('dirt_path', 'coarse_dirt', 'gravel'))
    platziere(v, 'Brunnen', i, 0, 0, 0)
    K1 = d.strasse([(-46, 4), (-22, -2), (0, 0), (24, 3), (46, -3)], 3)
    K2 = d.strasse([(0, -36), (3, -18), (0, 0), (-4, 18), (0, 36)], 3)
    d.suche('Rohirrim-Langhaus', i, 0, -6, 10, 14, ziel=(0, 0))
    big = [('Rohirrim-Langhaus', (i + k) % 6) for k in range(3)]
    d.haeuser_am_weg(K1 + K2, big, 4, abstand=(10, 14), schritt=9)
    d.suche('Scheune', i, -20, -14, 2, 8); d.suche('Stall (offen)', i, 22, -14, 2, 8)
    d.suche('Heu und Stroh', 0, 26, 10, 2, 6); d.suche('Heu und Stroh', 2, -26, 10, 2, 6)
    d.beet_suche(5, 'wiese'); d.beet_suche(5.5, 'ackerland'); d.beet_suche(4.5, 'ackerland')
    d.laternen(K1, 9)
    d.grenze('palisade', hoehe=4)
    for k in range(10):
        a = k / 10 * 6.2832 + .2; r = d.rand(a)
        x, y = round(math.cos(a) * d.rx * r), round(math.sin(a) * d.ry * r)
        if any((x - p[0]) ** 2 + (y - p[1]) ** 2 < 36 for p in d.weg) or k % 2: continue
        for z in range(7): v.set(x, y, z, 'spruce_log[axis=y]')
        v.set(x, y, 7, 'campfire[lit=true,signal_fire=false]')
    platziere(v, 'Weide mit Zaun', i, 58, 0, 0)


@elem('Siedlungen', 'Gondor-Dorf (Steinhaeuser und Mauer)', 3)
def gondordorf(v, i):
    d = Dorf(v, 60, 40)
    K = d.strasse(_hauptweg(d, 0, 5, 5), 5, ('stone_bricks', 'stone_bricks', 'cobblestone', 'polished_andesite'))
    mx, my = K[len(K) // 2]
    d.platz(mx, my, 7, ('polished_andesite', 'stone_bricks', 'smooth_stone'))
    platziere(v, 'Brunnen', i + 1, round(mx), round(my), 0)
    _nebenweg(d, K, -1.2, 24, 3, ('stone_bricks', 'cobblestone')); _nebenweg(d, K, 1.9, 24, 3, ('stone_bricks', 'cobblestone'))
    d.haeuser_am_weg(K, [('Gondor-Haus (Stein)', (i + k) % 4) for k in range(5)], 12, abstand=(8, 11), schritt=6, f_innen=.88)
    for k, a in enumerate((3.5, 5.9)):
        r = d.rand(a)
        platziere(v, 'Wachturm (Stein)', i + k, round(math.cos(a) * d.rx * r * .97), round(math.sin(a) * d.ry * r * .97), 0) if True else None
    d.laternen(K, 8)
    d.baeume(9, ('cypress', 'oak'))
    d.grenze('mauer', hoehe=3)


@elem('Siedlungen', 'Pfahldorf im Wasser (Seestadt)', 2)
def pfahldorf(v, i):
    """Pfahldorf: unregelmaessiger See, Stege und Huetten auf Tuerhoehe (z = -1), Wasser eine Stufe tiefer, geschwungene Stege."""
    d = Dorf(v, 40, 28)
    for x in range(-46, 47):
        for y in range(-34, 35):
            if d.innen(x, y, 1.0):
                for k in range(3): v.set(x, y, -2 - k, 'water')
                v.set(x, y, -5, wahl(v, ['sand', 'gravel', 'sand']))
    pos = [(-24, -12), (-6, -16), (14, -12), (26, 2), (-22, 8), (0, 12), (18, 14)]
    huetten = []
    for k, (x, y) in enumerate(pos):
        x += v.r.uniform(-2, 2); y += v.r.uniform(-2, 2)
        platziere(v, 'Fischerhuette auf Pfaehlen', k % 4, round(x), round(y), 0 if y > -2 else 0)
        huetten.append((x, y))
    # Tuer liegt im Sueden (+y) jeder Huette: Steg davor, Stege untereinander als geschwungener Ring
    tuer = [(x, y + 5) for (x, y) in huetten]
    ring = d.kurve([(0, 0)] + [tuer[j] for j in (0, 1, 2, 3, 6, 5, 4)] + [tuer[0]]) if False else None
    def steg(pts, breite=2):
        for (x, y) in d.kurve(pts):
            for dx in range(-1, 2):
                for dy in range(-1, 2):
                    if breite == 2 and dx * dx + dy * dy > 1: continue
                    v.set(round(x) + dx, round(y) + dy, -1, 'oak_planks')
            if round(x) % 5 == 0 and round(y) % 2 == 0:
                for z in range(-5, -1): v.set(round(x) + 1, round(y) + 1, z, 'oak_log[axis=y]')
    mitte = (0, 0)
    for (tx, ty) in tuer: steg([(tx, ty), ((tx + mitte[0]) / 2 + v.r.uniform(-3, 3), (ty + mitte[1]) / 2 + v.r.uniform(-3, 3)), mitte])
    for r in (7,):
        pass
    for a in range(0, 360, 8):
        x = round(math.cos(math.radians(a)) * 6); y = round(math.sin(math.radians(a)) * 5)
        for dx in (0, 1): v.set(x + dx, y, -1, 'oak_planks')
    for k in range(5): v.set(round(math.cos(k * 1.2566) * 6), round(math.sin(k * 1.2566) * 5) - 1, 0, 'oak_fence') if False else None
    for k in range(6):
        a = k * 1.047; x, y = round(math.cos(a) * 6), round(math.sin(a) * 5)
        v.set(x, y, 0, 'oak_fence'); v.set(x, y, 1, 'lantern[hanging=false]')
    # Steg zum Ufer im Sueden
    steg([(0, 6), (3, 14), (-2, 22), (2, 30)])


@elem('Siedlungen', 'Fischerdorf am Strand', 3)
def fischerdorf(v, i):
    ph = v.r.uniform(0, 6.28)
    kueste = lambda x: 13 + math.sin(x * .13 + ph) * 3 + math.sin(x * .31 + ph * 2) * 1.3
    for x in range(-42, 43):
        for y in range(-24, 28):
            k = kueste(x)
            if y > k:
                for z in range(3): v.set(x, y, -1 - z, 'water')
                v.set(x, y, -4, 'sand')
            elif y > k - 6: v.set(x, y, -1, wahl(v, ['sand', 'sand', 'gravel', 'sand']))
    d = Dorf(v, 46, 22)
    K = d.strasse([(-46, -2), (-22, 1), (0, -2), (22, 2), (46, -1)], 3, ('dirt_path', 'gravel', 'coarse_dirt'))
    d.baeume(4, ('oak', 'pine'), rmin=.4)
    for x in range(-30, 31):
        for y in range(-24, 24):
            if y > 12 and False: pass
    for k in range(8):
        for _ in range(40):
            x = v.r.uniform(-38, 38); y = v.r.uniform(-16, 8)
            if y < kueste(x) - 9 and d.innen(x, y, 1.0) and d.haus('Schuppen und Holzstapel', k, x, y, ziel=(x, kueste(x))): break
    d.suche('Auenland-Haus (Ziegel und Reet)', i, -6, -14, 2, 10, ziel=(0, 6)); d.suche('Auenland-Haus (Ziegel und Reet)', i + 1, 14, -14, 2, 10, ziel=(0, 6))
    # Trockengestelle fuer Netze, geschwungen am Strand
    for k in range(4):
        x0 = -30 + k * 17 + v.r.uniform(-2, 2); y0 = kueste(x0) - 5
        for t in range(6):
            x = round(x0 + t); y = round(y0 + math.sin(t * .5) * 1.2)
            if t in (0, 5):
                for z in range(3): v.set(x, y, z, 'oak_fence')
            else: v.set(x, y, 2, 'oak_fence'); v.set(x, y + 1, 1, 'cobweb') if t % 2 else None
    for x in range(-3, 4):
        for y in range(round(kueste(x)) - 3, round(kueste(x)) + 9): v.set(x, y, -1, 'oak_planks') if abs(x) <= 1 and y > kueste(x) - 1 else None
    for _ in range(14):
        x = rnd(v, -34, 34); y = round(kueste(x)) - rnd(v, 1, 5)
        v.put(x, y, 0, wahl(v, ['barrel[facing=up]', 'oak_log[axis=x]', 'dead_bush']))
    d.laternen(K, 9)


@elem('Siedlungen', 'Waldlager (Waldmenschen)', 3)
def waldlager(v, i):
    d = Dorf(v, 30, 26)
    d.blob(0, 0, 18, 15, lambda x, y, r: v.set(x, y, -1, wahl(v, ['podzol', 'coarse_dirt', 'grass_block', 'podzol'])) if r > .35 else v.set(x, y, -1, wahl(v, ['dirt_path', 'coarse_dirt'])), sperre=False)
    platziere(v, 'Rastplatz mit Feuerstelle', 0, 0, 0, 0); d.sperre(0, 0, 6)
    for k in range(6):
        d.suche('Jagdhuette (Blockhaus)', k % 4, 0, 0, 12, 20, ziel=(0, 0))
    d.suche('Heu und Stroh', 1, 20, 14, 2, 4)
    d.baeume(14, ('spruce', 'pine', 'birch'), rmin=.55, aussen=True)
    for k in range(14):
        a = v.r.uniform(0, 6.28); dd = v.r.uniform(2, 24)
        v.put(round(math.cos(a) * dd), round(math.sin(a) * dd * .8), 0, wahl(v, ['oak_log[axis=x]', 'fern', 'brown_mushroom', 'sweet_berry_bush[age=3]']))


@elem('Siedlungen', 'Elbenhain', 3)
def elbenhain(v, i):
    d = Dorf(v, 40, 32)
    spots = [(-18, -12), (14, -16), (4, 14)]
    for k, (x, y) in enumerate(spots):
        x += v.r.uniform(-3, 3); y += v.r.uniform(-3, 3)
        d.haus('Elbenhaus im Baum (Talan)', (k + i) % 4, x, y, ziel=(0, 0))
    d.suche('Elbenpavillon', i, 0, 0, 2, 7, ziel=(0, 14)); d.suche('Elbenpavillon', i + 1, -24, 14, 2, 6)
    d.suche('Quelltopf', i, 22, 12, 1, 7)
    # Spiralweg aus Moos und Quarz, verbindet die Haeuser
    for k in range(60):
        a = k * .13; r = 5 + k * .45
        x, y = round(math.cos(a) * r * .9), round(math.sin(a) * r * .65)
        for dx in (0, 1): v.set(x + dx, y, -1, 'moss_block' if k % 3 else 'smooth_quartz')
    for (x, y) in spots:
        d.strasse([(0, 0), (x * .5 + v.r.uniform(-4, 4), y * .5 + v.r.uniform(-4, 4)), (x, y + 4)], 1, ('moss_block', 'dirt_path', 'smooth_quartz'))
    d.baeume(14, ('birch', 'beech', 'cherry'))
    d.grenze('zaun') if False else None


@elem('Siedlungen', 'Zwergenvorposten', 3)
def zwergenposten(v, i):
    d = Dorf(v, 36, 26)
    platziere(v, 'Zwergentor (Felsportal)', i, 0, -12, 0); d.sperre(0, -12, 14)
    K = d.strasse([(0, -2), (4, 6), (-3, 14), (0, 24)], 4, ('polished_andesite', 'stone_bricks', 'polished_andesite'))
    d.suche('Wachturm (Stein)', 1, -24, 4, 2, 6, ziel=(0, 6)); d.suche('Wachturm (Stein)', 3, 24, 4, 2, 6, ziel=(0, 6))
    d.suche('Schmiede', i, -10, 14, 2, 8, ziel=(0, 14))
    for k in range(6):
        a = 0.25 + k * .5236 * .93
        x, y = round(math.cos(a) * 29), round(math.sin(a) * 18) + 2
        for dd in range(-5, 5):
            aa = a + dd * .06
            xx, yy = round(math.cos(aa) * 29), round(math.sin(aa) * 18) + 2
            if abs(xx) < 5: continue
            v.set(xx, yy, 0, 'polished_blackstone_bricks'); v.set(xx, yy, 1, 'polished_blackstone_brick_wall') if (xx + yy) % 2 == 0 else None
    for k in range(7): v.put(rnd(v, -14, 14), rnd(v, 4, 14), 0, wahl(v, ['barrel[facing=up]', 'anvil[facing=east]', 'coal_block', 'iron_block']))


@elem('Siedlungen', 'Orklager', 3)
def orklager(v, i):
    d = Dorf(v, 32, 24)
    d.blob(0, 0, 30, 22, lambda x, y, r: v.set(x, y, -1, wahl(v, ['coarse_dirt', 'coal_block', 'blackstone', 'gravel', 'coarse_dirt'])) if v.r.random() < .5 else None, sperre=False)
    K = d.strasse([(0, 24), (3, 12), (-3, 2), (2, -10)], 3, ('coarse_dirt', 'gravel', 'blackstone'))
    for k in range(7):
        d.suche('Orkhuette', k % 5, 0, 0, 8, 22, ziel=(0, 0))
    for k in range(3):
        x, y = v.r.uniform(-8, 8), v.r.uniform(-2, 10)
        if d.frei_kreis(x, y, 2.5):
            v.set(round(x), round(y), 0, 'campfire[lit=true,signal_fire=false]'); d.sperre(x, y, 3)
            for dx, dy in ((2, 0), (-2, 0)): v.set(round(x) + dx, round(y) + dy, 0, 'dark_oak_log[axis=x]')
    d.grenze('palisade', hoehe=5)
    for k in range(14):
        a = v.r.uniform(.2, 2.9); r = d.rand(a)
        x, y = round(math.cos(a) * d.rx * r * 1.25), round(math.sin(a) * d.ry * r * 1.25)
        for z in range(rnd(v, 2, 4)): v.set(x, y, z, 'dark_oak_fence')
        v.set(x, y, 4, 'skeleton_skull[rotation=%d]' % rnd(v, 0, 15)) if v.r.random() < .4 else None


@elem('Siedlungen', 'Haradrim-Oase', 3)
def oase(v, i):
    d = Dorf(v, 26, 22)
    ph = v.r.uniform(0, 6.28)
    for x in range(-28, 29):
        for y in range(-24, 25):
            a = math.atan2(y / 22, x / 26); r = math.hypot(x / 26, y / 22)
            k = 1 + .1 * math.sin(3 * a + ph) + .06 * math.sin(6 * a)
            if r / k > 1.0: continue
            n = r / k
            v.set(x, y, -1, 'grass_block' if n < .5 and v.r.random() < .85 else 'coarse_dirt' if n < .66 and v.r.random() < .3 else wahl(v, ['sand', 'sand', 'sand', 'red_sand']))
    d.blob(0, 0, 6.5, 5.2, lambda x, y, r: (v.set(x, y, -2, 'water'), v.set(x, y, -1, 'water')) if r < .8 else v.set(x, y, -1, 'sand'), sperre=False)
    d.sperre(0, 0, 7)
    for k in range(5): d.suche('Haradrim-Zelt', k, 0, 0, 12, 20, ziel=(0, 0))
    for k in range(8):
        a = k * .785 + v.r.uniform(-.2, .2); dd = v.r.uniform(7.5, 9.5)
        x, y = round(math.cos(a) * dd), round(math.sin(a) * dd * .8)
        if (x, y) in d.belegt and False: continue
        v.einfuegen(baum_vox('palm', rnd(v, 0, 15)), x, y, 0)
    for _ in range(16):
        a = v.r.uniform(0, 6.28); dd = v.r.uniform(8, 24)
        x, y = round(math.cos(a) * dd), round(math.sin(a) * dd * .85)
        if d.innen(x, y, 1.0) and (x, y) not in d.belegt: v.put(x, y, 0, wahl(v, ['dead_bush', 'dead_bush', 'cactus']))


@elem('Siedlungen', 'Gehoeft (Einzelhof)', 4)
def gehoeft(v, i):
    d = Dorf(v, 36, 28)
    K = d.strasse([(0, 30), (-3, 18), (2, 8), (-2, 0)], 3, ('dirt_path', 'coarse_dirt'))
    d.haus('Auenland-Haus (Ziegel und Reet)' if i % 2 else 'Bree-Haus (Fachwerk)', i, -6, -6, ziel=(0, 10))
    d.suche('Scheune', i, 16, -6, 2, 6, ziel=(0, 6)); d.suche('Stall (offen)', i, 20, 12, 2, 6, ziel=(0, 6))
    d.suche('Brunnen', i, 4, 4, 0, 4); d.suche('Heu und Stroh', i, 28, 4, 1, 4)
    d.beet_suche(8, 'ackerland'); d.beet_suche(5.5, 'ackerland'); d.beet_suche(4, 'wiese')
    d.suche('Gemuesegarten', i, -28, 6, 0, 3)
    d.baeume(8, ('oak', 'beech'))
    d.grenze('zaun') if False else None


# ------------------------------------------------------------------ Bodenbewuchs in allen Siedlungen
# Nach dem Bau jeder Siedlung wachsen auf allen freien Bodenzellen Gras, hohes Gras, Farne und Blumen (vorher wirkten Doerfer kahl).
_BEW = {
    'Hobbingen': dict(dichte=.7), 'Bree': dict(dichte=.55), 'Rohan': dict(dichte=.6), 'Gondor-Dorf': dict(dichte=.5),
    'Pfahldorf': dict(dichte=.6), 'Fischerdorf': dict(dichte=.45), 'Waldlager': dict(dichte=.6, pal='wald'),
    'Elbenhain': dict(dichte=.75, pal='wald'), 'Zwergenvorposten': dict(dichte=.35, pal='karg'),
    'Orklager': dict(dichte=.3, pal='karg'), 'Haradrim-Oase': dict(dichte=.6, pal='oase', nur_gras=True),
    'Gehoeft': dict(dichte=.65),
}


def _mit_bewuchs(e):
    f0 = e['f']
    kw = next((k for n, k in _BEW.items() if e['name'].startswith(n)), dict(dichte=.55))
    def f(v, i):
        f0(v, i)
        d = getattr(v, '_dorf', None)
        if d is not None: d.bewuchs(**kw)
    e['f'] = f


from katalog import KAT as _KAT
for _e in _KAT:
    if _e['kat'] == 'Siedlungen' and not _e.get('_bew') and _e['f'].__module__ == __name__ and _e['name'] not in ('Weide mit Zaun',):
        _mit_bewuchs(_e); _e['_bew'] = True
