"""Werkzeugkasten fuer die Elementbibliothek: Voxelvorlagen bauen, drehen, verbinden.

Koordinaten: x nach Osten, y nach Sueden, z nach oben. z = 0 ist der erste Block ueber dem Boden, z < 0 liegt im Boden.
Bloecke sind Strings der Form 'name' oder 'name[eigenschaft=wert,...]' (ohne 'minecraft:'). 'air' loescht beim Setzen.
"""
import math
import random

RICHT = [(0, -1, 'north'), (1, 0, 'east'), (0, 1, 'south'), (-1, 0, 'west')]
DREHUNG = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}   # 90 Grad im Uhrzeigersinn von oben
GEGEN = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}


def teile(blk):
    if '[' not in blk:
        return blk, {}
    n, p = blk[:-1].split('[')
    return n, dict(kv.split('=') for kv in p.split(','))


def baue(n, p):
    if not p:
        return n
    return n + '[' + ','.join('%s=%s' % (k, p[k]) for k in sorted(p)) + ']'


def mit(blk, **kw):
    n, p = teile(blk)
    p.update({k: str(v).lower() if isinstance(v, bool) else str(v) for k, v in kw.items()})
    return baue(n, p)


def drehe_block(blk, k=1):
    n, p = teile(blk)
    for _ in range(k % 4):
        q = {}
        for key, val in p.items():
            if key == 'facing' and val in DREHUNG:
                q[key] = DREHUNG[val]
            elif key == 'axis' and val in ('x', 'z'):
                q[key] = 'z' if val == 'x' else 'x'
            elif key in DREHUNG and val in ('true', 'false', 'low', 'tall', 'none', 'side', 'up'):   # Verbindungen, Efeu
                q[DREHUNG[key]] = val
            else:
                q[key] = val
        # Verbindungsschluessel nach der Drehung neu zuordnen: north->east usw.
        p = q
    return baue(n, p)


def stairs(mat, facing, half='bottom'):
    return '%s_stairs[facing=%s,half=%s,shape=straight]' % (mat, facing, half)


def slab(mat, typ='bottom'):
    return '%s_slab[type=%s]' % (mat, typ)


_VOLL = {'stone_brick': 'stone_bricks', 'deepslate_tile': 'deepslate_tiles', 'brick': 'bricks', 'cobblestone': 'cobblestone', 'mossy_cobblestone': 'mossy_cobblestone',
         'smooth_quartz': 'smooth_quartz', 'sandstone': 'sandstone', 'stone': 'stone', 'mud_brick': 'mud_bricks'}
def _voll(mat):
    return _VOLL.get(mat, mat + '_planks')


class Vox:
    def __init__(s, seed=0):
        s.b = {}
        s.be = []          # Blockentities: (x, y, z, [zeilen]) fuer Schilder
        s.r = random.Random(seed)

    # ---- Grundoperationen
    def set(s, x, y, z, blk):
        s.b[(int(x), int(y), int(z))] = blk

    def put(s, x, y, z, blk):          # nur setzen, wenn frei
        s.b.setdefault((int(x), int(y), int(z)), blk)

    def get(s, x, y, z):
        return s.b.get((int(x), int(y), int(z)))

    def fill(s, x0, y0, z0, x1, y1, z1, blk):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    s.b[(x, y, z)] = blk

    def box(s, x0, y0, z0, x1, y1, z1, blk, hohl=False):
        x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1); z0, z1 = min(z0, z1), max(z0, z1)
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    if hohl and x0 < x < x1 and y0 < y < y1 and z0 < z < z1:
                        s.b[(x, y, z)] = 'air'
                    else:
                        s.b[(x, y, z)] = blk

    def waende(s, x0, y0, z0, x1, y1, z1, blk):
        """Nur die senkrechten Aussenwaende (Boden und Decke bleiben offen)."""
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                if x in (x0, x1) or y in (y0, y1):
                    for z in range(z0, z1 + 1):
                        s.b[(x, y, z)] = blk

    def scheibe(s, cx, cy, z, r, blk, ry=None, ero=0.0):
        ry = r if ry is None else ry
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            for y in range(int(cy - ry - 1), int(cy + ry + 2)):
                if ((x - cx) / max(r, .01)) ** 2 + ((y - cy) / max(ry, .01)) ** 2 + ero * s.r.random() <= 1.0:
                    s.b[(x, y, z)] = blk

    def zylinder(s, cx, cy, z0, z1, r, blk, hohl=False):
        for z in range(z0, z1 + 1):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                for y in range(int(cy - r - 1), int(cy + r + 2)):
                    d = math.hypot(x - cx, y - cy)
                    if d <= r + 0.25 and not (hohl and d < r - 0.8):
                        s.b[(x, y, z)] = blk if not (hohl and d < r - 0.8) else 'air'

    def ellipsoid(s, cx, cy, cz, rx, ry, rz, blk, ero=0.0, nur_oben=False, zmin=None):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            for y in range(int(cy - ry - 1), int(cy + ry + 2)):
                for z in range(int(cz - rz - 1), int(cz + rz + 2)):
                    if nur_oben and z < cz:
                        continue
                    if zmin is not None and z < zmin:
                        continue
                    d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2
                    if d + ero * s.r.random() <= 1.0:
                        s.b[(x, y, z)] = blk

    def linie(s, p0, p1, blk, dicke=1):
        d = [b - a for a, b in zip(p0, p1)]
        n = max(1, int(max(abs(c) for c in d) * 2))
        for i in range(n + 1):
            t = i / n
            x, y, z = (int(round(p0[k] + d[k] * t)) for k in range(3))
            s.b[(x, y, z)] = blk
            if dicke > 1:
                for dx, dy in ((1, 0), (0, 1), (1, 1)):
                    s.b[(x + dx, y + dy, z)] = blk

    def streu(s, blk_liste, flaeche, anteil, z, nur_auf=None):
        """Zufaellig Bloecke aus blk_liste auf Zellen der Flaeche (Liste von (x,y)) in Hoehe z setzen."""
        for x, y in flaeche:
            if s.r.random() < anteil:
                if nur_auf is None or s.b.get((x, y, z - 1)) in nur_auf:
                    s.b[(x, y, z)] = s.r.choice(blk_liste)

    def schild(s, x, y, z, zeilen, wand_facing=None, stehend_drehung=0, holz='oak'):
        """Schild mit Text. wand_facing gesetzt: Wandschild, sonst Standschild mit Drehung 0 bis 15."""
        if wand_facing:
            s.b[(x, y, z)] = '%s_wall_sign[facing=%s]' % (holz, wand_facing)
        else:
            s.b[(x, y, z)] = '%s_sign[rotation=%d]' % (holz, stehend_drehung)
        s.be.append((x, y, z, list(zeilen)))

    def tuer(s, x, y, z, facing, holz='oak', scharnier='left', offen=False):
        s.b[(x, y, z)] = '%s_door[facing=%s,half=lower,hinge=%s,open=%s]' % (holz, facing, scharnier, str(offen).lower())
        s.b[(x, y, z + 1)] = '%s_door[facing=%s,half=upper,hinge=%s,open=%s]' % (holz, facing, scharnier, str(offen).lower())

    # ---- Dach
    def satteldach(s, x0, y0, x1, y1, z, mat, first='x', ueberstand=1, giebel=None, mat_voll=None):
        """Satteldach ueber dem Rechteck. first='x': Firstrichtung entlang x (Neigung nach Norden und Sueden).
        mat: Material der Stufen (z. B. 'spruce'), mat_voll: Block fuer Firstkante und Giebel (Standard Planken)."""
        voll = mat_voll or _voll(mat)
        if first == 'x':
            a0, a1 = y0 - ueberstand, y1 + ueberstand
            b0, b1 = x0 - ueberstand, x1 + ueberstand
        else:
            a0, a1 = x0 - ueberstand, x1 + ueberstand
            b0, b1 = y0 - ueberstand, y1 + ueberstand
        zz = z
        lo, hi = a0, a1
        while lo <= hi:
            for b in range(b0, b1 + 1):
                if lo == hi:
                    p = (b, lo) if first == 'x' else (lo, b)
                    s.b[(p[0], p[1], zz)] = slab(mat, 'bottom') if giebel is None else voll
                else:
                    for a, fc in ((lo, 'south' if first == 'x' else 'east'), (hi, 'north' if first == 'x' else 'west')):
                        p = (b, a) if first == 'x' else (a, b)
                        s.b[(p[0], p[1], zz)] = stairs(mat, fc)
                    # Fuellung zwischen den Stufen als Innenraum nicht noetig
            lo += 1; hi -= 1; zz += 1
        return zz

    def pyramide(s, x0, y0, x1, y1, z, mat, ueberstand=1):
        x0 -= ueberstand; y0 -= ueberstand; x1 += ueberstand; y1 += ueberstand
        zz = z
        while x0 <= x1 and y0 <= y1:
            for x in range(x0, x1 + 1):
                for y in range(y0, y1 + 1):
                    if x in (x0, x1) or y in (y0, y1):
                        fc = None
                        if y == y0: fc = 'south'
                        elif y == y1: fc = 'north'
                        elif x == x0: fc = 'east'
                        else: fc = 'west'
                        s.b[(x, y, zz)] = stairs(mat, fc)
                    else:
                        s.b[(x, y, zz)] = _voll(mat)
            x0 += 1; y0 += 1; x1 -= 1; y1 -= 1; zz += 1
        return zz

    def strohdach(s, x0, y0, x1, y1, z, first='x', ueberstand=1, block='hay_block'):
        """Reetdach aus Heuballen, stufig, mit Dicke 2."""
        if first == 'x':
            a0, a1, b0, b1 = y0 - ueberstand, y1 + ueberstand, x0 - ueberstand, x1 + ueberstand
        else:
            a0, a1, b0, b1 = x0 - ueberstand, x1 + ueberstand, y0 - ueberstand, y1 + ueberstand
        zz = z; lo, hi = a0, a1
        while lo <= hi:
            for b in range(b0, b1 + 1):
                for a in range(lo, hi + 1):
                    if a in (lo, lo + 1, hi, hi - 1) or lo == hi:
                        p = (b, a) if first == 'x' else (a, b)
                        s.b[(p[0], p[1], zz)] = block
            lo += 1; hi -= 1; zz += 1
        return zz

    # ---- Zerfall
    def zerfall(s, staerke, moos=0.3, ranken=0.0, trümmer=True):
        """Ruine: Mauerwerk bricht von oben her ab, Kronen sind unregelmaessig, schwebende Bloecke werden entfernt (Zusammenhang zum Boden),
        Steine werden rissig und bemoost, ueber die Reste waechst Efeu, Truemmerhaufen liegen am Fuss der Waende."""
        if not s.b:
            return
        import math as _m
        xs = [x for (x, _, _) in s.b]; ys = [y for (_, y, _) in s.b]
        zmax = max(z for (_, _, z) in s.b); zmin = 0
        ph = [s.r.uniform(0, 6.3) for _ in range(4)]
        def kron(x, y):
            f = .5 + .25 * _m.sin(x * .45 + ph[0]) + .2 * _m.sin(y * .5 + ph[1]) + .15 * _m.sin((x + y) * .9 + ph[2]) + .1 * (s.r.random() - .5)
            return zmax * (1 - staerke * (1.05 - f))
        ersatz = {'stone_bricks': ['cracked_stone_bricks', 'mossy_stone_bricks', 'stone_bricks'], 'cobblestone': ['mossy_cobblestone', 'cobblestone'],
                  'bricks': ['bricks', 'cobblestone', 'mossy_cobblestone'], 'calcite': ['calcite', 'stone_bricks', 'mossy_stone_bricks'],
                  'white_terracotta': ['white_terracotta', 'terracotta', 'cobblestone'], 'smooth_stone': ['smooth_stone', 'stone', 'mossy_cobblestone']}
        zu = []
        for (x, y, z), blk in list(s.b.items()):
            if blk == 'air' or z < 0:
                continue
            n, p = teile(blk)
            weich = n.endswith('planks') or n.endswith('_door') or n.endswith('glass_pane') or n.endswith('bed') or n in ('bookshelf', 'chest', 'barrel', 'lantern', 'carpet')
            lim = kron(x, y) - (1.5 if weich else 0)
            if z > lim or (z > 0 and s.r.random() < staerke * .06):
                if not n.endswith('leaves'): zu.append((x, y, z, blk))
                s.b[(x, y, z)] = 'air'
                continue
            if n in ersatz and s.r.random() < moos + .15:
                s.b[(x, y, z)] = s.r.choice(ersatz[n])
            elif n.endswith('_stairs') and z > lim - 2 and s.r.random() < .5:
                s.b[(x, y, z)] = 'cobblestone_slab[type=bottom]' if s.r.random() < .5 else 'mossy_cobblestone_slab[type=bottom]'
        # Zusammenhang: nur Bloecke behalten, die ueber Nachbarn mit dem Boden verbunden sind
        fest = {p for p, b in s.b.items() if b != 'air'}
        start = [p for p in fest if p[2] <= 0]
        ok = set(start); st = list(start)
        while st:
            x, y, z = st.pop()
            for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
                if q in fest and q not in ok: ok.add(q); st.append(q)
        for p in fest - ok:
            if teile(s.b[p])[0].endswith('leaves'): continue
            zu.append(p + (s.b[p],)); s.b[p] = 'air'
        if trümmer and zu:
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
            for (x, y, z, blk) in zu:
                if s.r.random() > .55: continue
                # fallen Richtung Aussenkante, hoechstens 3 Bloecke daneben
                dx = 0 if x0 < x < x1 else (-1 if x <= x0 else 1); dy = 0 if y0 < y < y1 else (-1 if y <= y0 else 1)
                t = s.r.randint(0, 3)
                px, py = x + dx * t + s.r.randint(-1, 1), y + dy * t + s.r.randint(-1, 1)
                n = teile(blk)[0]
                b = s.r.choice(['cobblestone', 'mossy_cobblestone', 'cobblestone_slab[type=bottom]', 'stone_brick_slab[type=bottom]', 'gravel', 'andesite']) if not n.endswith('planks') and 'log' not in n else ('oak_planks' if s.r.random() < .5 else 'oak_log[axis=x]' if 'log' in n or True else 'oak_planks')
                zz = 0
                while s.b.get((px, py, zz), 'air') != 'air' and zz < 3: zz += 1
                if (px, py, zz - 1) in s.b or zz == 0:
                    s.b[(px, py, zz)] = b
        if ranken:
            for (x, y, z), b in list(s.b.items()):
                if b != 'air' and s.r.random() < ranken:
                    for q, f in (((x + 1, y, z), 'west'), ((x - 1, y, z), 'east'), ((x, y + 1, z), 'north'), ((x, y - 1, z), 'south')):
                        if q not in s.b and s.r.random() < .5: s.b[q] = 'vine[%s=true]' % f; break
        # Bewuchs auf Resten und im Inneren
        for (x, y, z), b in list(s.b.items()):
            if z == 0 and b != 'air' and s.r.random() < .12 and (x, y, 1) not in s.b:
                s.b[(x, y, 1)] = s.r.choice(['moss_carpet', 'fern', 'short_grass', 'brown_mushroom'])
        for _ in range(int(len(xs) ** .5 * 2)):
            px, py = s.r.randint(min(xs), max(xs)), s.r.randint(min(ys), max(ys))
            if (px, py, 0) not in s.b: s.b[(px, py, -1)] = s.r.choice(['moss_block', 'coarse_dirt', 'podzol', 'mossy_cobblestone'])
            if (px, py, 0) not in s.b and s.r.random() < .5: s.b[(px, py, 0)] = s.r.choice(['fern', 'short_grass', 'dandelion', 'poppy', 'large_fern[half=lower]' if False else 'fern'])

    def einfuegen(s, o, ox=0, oy=0, oz=0, drehung=0, luft=True):
        for (x, y, z), blk in o.b.items():
            if blk == 'air' and not luft:
                continue
            nx, ny = x, y
            for _ in range(drehung % 4):
                nx, ny = -ny, nx
            s.b[(nx + ox, ny + oy, z + oz)] = drehe_block(blk, drehung)
        for (x, y, z, zl) in o.be:
            nx, ny = x, y
            for _ in range(drehung % 4):
                nx, ny = -ny, nx
            s.be.append((nx + ox, ny + oy, z + oz, zl))

    def drehen(s, k):
        """Das ganze Element um k mal 90 Grad drehen (in place)."""
        o = s.gedreht(k); s.b = o.b; s.be = o.be

    def gedreht(s, k):
        o = Vox(); o.r = s.r
        o.einfuegen(s, 0, 0, 0, k)
        return o

    def verbinde(s):
        """Zaeune, Mauern, Scheiben und Gitter mit ihren Nachbarn verbinden; Schilder-Faces bleiben."""
        feste = set()
        for p, blk in s.b.items():
            n = teile(blk)[0]
            if blk != 'air' and not n.endswith(('_carpet', 'torch', 'grass', 'fern', 'flower', 'vine', 'sign', 'wheat', 'carrots', 'potatoes', 'beetroots', 'lily_pad', 'snow', 'cobweb', 'sugar_cane', 'bush')):
                feste.add(p)
        for (x, y, z), blk in list(s.b.items()):
            n, pr = teile(blk)
            if n.endswith('_fence') or n.endswith('_wall') and not n.endswith('_wall_sign') and 'wall_torch' not in n or n in ('glass_pane', 'iron_bars') or n.endswith('_glass_pane'):
                wand = n.endswith('_wall') and not n.endswith('wall_sign')
                for dx, dy, fc in RICHT:
                    nb = s.b.get((x + dx, y + dy, z))
                    nn = teile(nb)[0] if nb else ''
                    ok = (x + dx, y + dy, z) in feste and nn != 'air'
                    if n.endswith('_fence'):
                        ok = ok and ('fence' in nn or not nn.endswith(('_stairs', '_slab', '_door', '_trapdoor')))
                    if wand:
                        pr[fc] = ('low' if ok else 'none')
                    else:
                        pr[fc] = 'true' if ok else 'false'
                if wand:
                    oben = s.b.get((x, y, z + 1))
                    seiten = {k for k in ('north', 'south', 'east', 'west') if pr[k] != 'none'}
                    gerade = seiten in ({'north', 'south'}, {'east', 'west'})      # nur dann darf der Mittelpfosten fehlen
                    pr['up'] = 'false' if gerade and not (oben and oben != 'air') else 'true'
                s.b[(x, y, z)] = baue(n, pr)
        return s

    def grenzen(s):
        xs = [p[0] for p in s.b]; ys = [p[1] for p in s.b]; zs = [p[2] for p in s.b]
        return min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)
