"""Katalog der Elementbibliothek: Register, Hilfsfunktionen, Baeume als Voxelvorlagen.

Jedes Element ist eine Funktion f(v, i), die in den Voxelkasten v die Variante i baut. Kategorien siehe KATEGORIEN.
"""
import math
import random

import elemente
from voxel import Vox, stairs, slab, mit

KAT = []
KATEGORIEN = {}


def elem(kat, name, n=6, text=''):
    def deko(f):
        KAT.append(dict(kat=kat, name=name, n=n, f=f, text=text or f.__doc__ or ''))
        KATEGORIEN.setdefault(kat, []).append(name)
        return f
    return deko


def erzeuge(e, i):
    v = Vox(seed='%s-%d' % (e['name'], i))
    e['f'](v, i)
    bereinige(v)
    v.verbinde()
    return v


def baum_vox(art, i, drehung=0):
    """Baum aus elemente.py als Vox (Stamm bei 0,0)."""
    v = Vox()
    t = elemente.baum_varianten(art)[i % elemente.ANZAHL]
    for p, b in t.items():
        v.b[p] = b
    return v


def rnd(v, a, b):
    return v.r.randint(a, b)


def uni(v, a, b):
    return v.r.uniform(a, b)


def wahl(v, liste):
    return v.r.choice(liste)


def gras_oben(v, erde='dirt', gras='grass_block'):
    """Oberste Bloecke jeder Erdsaeule zu Gras machen (fuer Huegel)."""
    top = {}
    for (x, y, z), b in v.b.items():
        if b == erde and ((x, y) not in top or z > top[(x, y)]):
            top[(x, y)] = z
    for (x, y), z in top.items():
        v.b[(x, y, z)] = gras


def rand_scheibe(v, cx, cy, r, ry=None, wob=0.25, n=5):
    """Unregelmaessige Flaeche als Liste von (x, y) mit Randrauschen."""
    ry = r if ry is None else ry
    ph = [v.r.random() * 6.283 for _ in range(3)]
    out = []
    for x in range(int(cx - r * 1.5 - 2), int(cx + r * 1.5 + 3)):
        for y in range(int(cy - ry * 1.5 - 2), int(cy + ry * 1.5 + 3)):
            a = math.atan2((y - cy) / max(ry, .1), (x - cx) / max(r, .1))
            m = 1 + wob * (math.sin(2 * a + ph[0]) * .5 + math.sin(3 * a + ph[1]) * .3 + math.sin(5 * a + ph[2]) * .2)
            if ((x - cx) / r) ** 2 + ((y - cy) / ry) ** 2 <= m * m:
                out.append((x, y))
    return out


def kurve_xy(v, laenge, amp, wellen=1.5):
    """Mittellinie y(x) fuer geschwungene Wege und Baeche."""
    ph = v.r.random() * 6.283
    return {x: amp * math.sin(ph + x / max(laenge, 1) * 6.283 * wellen) for x in range(laenge + 1)}


def finde(name):
    for e in KAT:
        if e['name'] == name:
            return e
    raise KeyError(name)


def platziere(v, name, i, cx, cy, drehung=0, oz=0):
    """Element `name`, Variante i, mit der Mitte seines Grundrisses nach (cx, cy) setzen, um drehung * 90 Grad gedreht."""
    o = erzeuge(finde(name), i)
    x0, y0, z0, x1, y1, z1 = o.grenzen()
    mx, my = (x0 + x1) // 2, (y0 + y1) // 2
    p = Vox(); p.b = {(x - mx, y - my, z): b for (x, y, z), b in o.b.items()}; p.be = [(x - mx, y - my, z, t) for (x, y, z, t) in o.be]
    v.einfuegen(p, cx, cy, oz, drehung)
    return o


def palisade(v, x0, y0, x1, y1, h=4, tore=(), holz='spruce'):
    """Pfahlwand um ein Rechteck; tore: Liste (x, y) von Luecken."""
    for x in range(x0, x1 + 1):
        for y in (y0, y1):
            if (x, y) in tore: continue
            hh = h + (1 if (x * 7 + y) % 3 == 0 else 0)
            for z in range(hh): v.set(x, y, z, '%s_log[axis=y]' % holz)
            v.set(x, y, hh, '%s_fence' % holz) if (x + y) % 2 == 0 else None
    for y in range(y0 + 1, y1):
        for x in (x0, x1):
            if (x, y) in tore: continue
            hh = h + (1 if (x * 7 + y) % 3 == 0 else 0)
            for z in range(hh): v.set(x, y, z, '%s_log[axis=y]' % holz)
            v.set(x, y, hh, '%s_fence' % holz) if (x + y) % 2 == 0 else None


# ---------------------------------------------------------------- Nachbearbeitung: nichts darf schweben
from voxel import teile, baue
from begehbar import frei

_STUETZ = ('campfire', 'candle', 'torch', 'pressure_plate', 'carpet', 'flower_pot', 'skull', 'banner', 'sign', 'cake', 'short_grass', 'tall_grass', 'fern', 'large_fern',
           'dead_bush', 'poppy', 'dandelion', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'red_tulip', 'pink_tulip', 'allium', 'lily_of_the_valley', 'lilac', 'sapling',
           'brown_mushroom', 'red_mushroom', 'sweet_berry_bush', 'wheat', 'carrots', 'potatoes', 'beetroots', 'moss_carpet', 'azalea', 'pink_petals', 'lantern', 'fence', 'cobblestone_wall',
           'stone_brick_wall', 'polished_blackstone_brick_wall', 'sugar_cane', 'cactus', 'bell', 'chest', 'barrel', 'bed', 'anvil', 'cauldron', 'composter', 'grindstone', 'furnace', 'crafting_table')
_ZART = ('campfire', 'candle', 'torch', 'pressure_plate', 'carpet', 'flower_pot', 'skull', 'banner', 'sign', 'cake', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush',
         'poppy', 'dandelion', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'red_tulip', 'pink_tulip', 'allium', 'lily_of_the_valley', 'lilac', 'sapling', 'brown_mushroom',
         'red_mushroom', 'sweet_berry_bush', 'wheat', 'carrots', 'potatoes', 'beetroots', 'moss_carpet', 'azalea', 'pink_petals', 'sugar_cane', 'lantern', 'fence', 'wall',
         'chest', 'barrel', 'bed', 'anvil', 'cauldron', 'composter', 'grindstone', 'furnace', 'crafting_table', 'cactus', 'bell')

_STRIKT = ('campfire', 'candle', 'torch', 'pressure_plate', 'carpet', 'flower_pot', 'skull', 'cake', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush',
           'poppy', 'dandelion', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'red_tulip', 'pink_tulip', 'allium', 'lily_of_the_valley', 'lilac', 'sapling', 'brown_mushroom',
           'red_mushroom', 'sweet_berry_bush', 'wheat', 'carrots', 'potatoes', 'beetroots', 'moss_carpet', 'azalea', 'pink_petals', 'sugar_cane', 'lantern')


def _ist(n, liste):
    return any(n == k or n.endswith('_' + k) for k in liste)

def _unten_ok(v, x, y, z):
    """Steht der Block bei (x, y, z) auf etwas Tragendem? Ist es eine untere Halbplatte, wird sie zur oberen (buendig)."""
    u = v.b.get((x, y, z - 1))
    if u is None:
        return z - 1 < 0          # gewachsener Boden (nur fuer z = 0 und darunter)
    if u == 'air': return False
    n, p = teile(u)
    if n.endswith('_slab'):
        # Halbplatte unter Feuer/Zaun/Laterne: durch Vollblock ersetzen (obere Platte wuerde nach unten eine halbe Luecke lassen)
        from voxel import _VOLL
        base = n[:-5]
        voll = _VOLL.get(base) or (base if base.endswith(('_planks', 'bricks', 'cobblestone', 'stone', 'sandstone', 'tiles', 'blackstone', 'andesite', 'granite', 'diorite', 'quartz')) else base + '_planks')
        if base.endswith('_brick'): voll = base + 's'
        v.b[(x, y, z - 1)] = voll; return True
    if _ist(n, ('campfire', 'candle', 'torch', 'carpet', 'pressure_plate')): return False
    if n.endswith('_leaves') and False: return False
    return True

def stuetzen(v):
    """Setzt Dinge, die einen Untergrund brauchen, auf diesen (Halbplatten werden buendig), versenkt oder entfernt haltlose Teile."""
    for p, b in sorted(v.b.items(), key=lambda kv: kv[0][2]):
        if b == 'air': continue
        n, pr = teile(b)
        if n == 'lantern' or n == 'soul_lantern':
            if pr.get('hanging') == 'true':
                if v.b.get((p[0], p[1], p[2] + 1), 'air') == 'air': v.b[p] = baue(n, dict(pr, hanging='false'))
                else: continue
        if not _ist(n, _ZART) and n not in ('soul_lantern',): continue
        x, y, z = p
        if _unten_ok(v, x, y, z): continue
        if not _ist(n, _STRIKT):
            continue        # Zaeune, Moebel usw. duerfen seitlich haengen (Fluegel, Stege); nur Halbplatten darunter werden ersetzt
        # herabsetzen auf die naechste tragende Flaeche innerhalb 3 Bloecken, sonst weg
        for dz in (1, 2, 3):
            u = v.b.get((x, y, z - dz - 1))
            if (u is not None and u != 'air' and not _ist(teile(u)[0], _ZART)) or (z - dz - 1 < 0 and (x, y, z - dz - 1) not in v.b and z - dz >= 0):
                del v.b[p]; v.b[(x, y, z - dz)] = b; break
        else:
            del v.b[p]

def schweben_entfernen(v):
    """Alles, was nicht (auch nur ueber Kanten) mit dem Boden zusammenhaengt, wird entfernt. Ranken brauchen eine Wand in Blickrichtung."""
    fest = {p for p, b in v.b.items() if b != 'air'}
    nb = [(dx, dy, dz) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) if (dx, dy, dz) != (0, 0, 0) and abs(dx) + abs(dy) + abs(dz) <= 2]
    ok = {p for p in fest if p[2] <= 0}
    st = list(ok)
    while st:
        x, y, z = st.pop()
        for dx, dy, dz in nb:
            q = (x + dx, y + dy, z + dz)
            if q in fest and q not in ok: ok.add(q); st.append(q)
    for p in fest - ok: del v.b[p]
    # Ranken: nur mit Wandblock auf der besetzten Seite
    R = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
    for p, b in list(v.b.items()):
        n, pr = teile(b)
        if n != 'vine': continue
        keep = {k: 'true' for k, val in pr.items() if val == 'true' and k in R and v.b.get((p[0] + R[k][0], p[1] + R[k][1], p[2]), 'air') not in ('air',) and not _ist(teile(v.b[(p[0] + R[k][0], p[1] + R[k][1], p[2])])[0], ('vine', 'fence', 'wall', 'bars', 'pane'))}
        if keep: v.b[p] = baue('vine', {k: 'true' for k in keep})
        else: del v.b[p]

def _voll_block(b):
    if b is None or b == 'air': return False
    n = teile(b)[0]
    return not (frei(b) or n.endswith('_stairs') or n.endswith('_slab') or n.endswith('fence') or n.endswith('_wall'))

def tuer_frei(v):
    """Raeumt Durchgang vor und hinter jeder Tuer frei (je zwei Bloecke hoch). Stufen, Halbplatten, Zaeune und Moebel direkt an der Tuer werden entfernt;
    liegt darunter ein Vollblock, ist der Eintritt damit buendig."""
    for p, b in list(v.b.items()):
        n, pr = teile(b)
        if not n.endswith('_door') or pr.get('half') != 'lower' or n.startswith('iron'): continue
        x, y, z = p
        achsen = []
        for ax in ((0, 1), (1, 0)):
            w1 = _voll_block(v.b.get((x - ax[1], y - ax[0], z))) and _voll_block(v.b.get((x + ax[1], y + ax[0], z)))
            achsen.append(w1)
        # Wandachse: beide Seitenbloecke voll. ax=(0,1) heisst Durchgang entlang y; Wand dann entlang x.
        if achsen[0] and not achsen[1]: ax = (0, 1)
        elif achsen[1] and not achsen[0]: ax = (1, 0)
        else: ax = (0, 1)
        for sgn in (-1, 1):
            for k in (1, 2):
                for dz in (0, 1):
                    q = (x + sgn * ax[0] * k, y + sgn * ax[1] * k, z + dz)
                    c = v.b.get(q)
                    if c is not None and c != 'air' and not frei(c): v.b[q] = 'air'
                    elif c is not None and c != 'air' and dz == 0 and teile(c)[0] in ('ladder', 'vine', 'torch'): v.b[q] = 'air'

def bereinige(v):
    stuetzen(v); schweben_entfernen(v); tuer_frei(v); stuetzen(v)
