"""Stilbaukasten Minas Tirith (Filmstil, sauberer): Palette, Fassadenmodule, Daecher, Tuermchen, Banner, Laterne, Haus.

Koordinaten wie voxel.py: x nach Osten, y nach Sueden, z nach oben; z = 0 ist der erste Block ueber dem Boden, z < 0 liegt im Boden.
Jedes Bauteil gibt ein fertiges Vox zurueck (Bloecke aufgeloest, Treppenformen, Verbindungen gesetzt).

Material: Bauteile setzen intern Platzhalter '@art', '@art:stairs[...]', '@art:slab[...]', '@art:wall'. Erst am Ende loest _faerbe sie ueber
palette() in Weltkoordinaten auf. Wer ein Bauteil an der richtigen Weltstelle aufloesen will, gibt welt=(wx, wy, wz) mit: Weltposition des
lokalen Ursprungs (wx = Welt-x, wy = Welt-Y der Ebene z = 0, wz = Welt-z). Ohne welt gilt WELT0. Drehungen danach drehen das Muster mit.

Regeln (CLAUDE.md): Treppen facing = Anstiegsrichtung, Daecher massiv mit Ueberstand an Traufe und Giebel, Laternen nur auf Vollblock oder unter
Zaun, Scheiben flach in einer Wandebene, Mauern und Zaeune verbunden, Tueren von beiden Seiten erreichbar, nichts schwebt.
Aufruf: py mt_stil.py [PNG-Pfad]  schreibt einen Kontaktbogen (Standard out/mt_stil_kontakt.png).
"""
import math
import random

from voxel import Vox, teile
from bauten_rohan import stair_formen

try:
    import mt_geom as _geom
    Y_FUSS = _geom.BASE
    Y_KRONE = max(r['plattform_y'] for r in _geom.RINGE)
except ImportError:
    Y_FUSS, Y_KRONE = 100, 205      # shortcut: Platzhalter, solange mt_geom.py fehlt; danach BASE und hoechste Plattform aus mt_geom
WELT0 = (0, (Y_FUSS + Y_KRONE) // 2, 0)

# ---------------------------------------------------------------- Palette
ARTEN = ('mauer', 'haus', 'dach', 'boden', 'pfeiler', 'zier', 'kupfer')     # kupfer: nur Tuermchen
_WEISS = {
    'mauer': ['calcite', 'smooth_stone', 'polished_diorite', 'stone_bricks'],
    'haus': ['smooth_quartz', 'calcite', 'quartz_bricks', 'polished_diorite', 'quartz_block'],
    'boden': ['smooth_stone', 'polished_diorite', 'calcite', 'polished_andesite'],
    'pfeiler': ['quartz_pillar[axis=y]', 'quartz_pillar[axis=y]', 'smooth_quartz'],
    'zier': ['chiseled_quartz_block', 'quartz_bricks', 'smooth_quartz'],
    'dach': ['deepslate_tiles', 'polished_deepslate', 'deepslate_tiles', 'oxidized_cut_copper'],     # Schiefer grau, einzelne Kupferdaecher
    'kupfer': ['oxidized_cut_copper', 'waxed_weathered_cut_copper', 'oxidized_cut_copper'],
}
_GRAU = {
    'mauer': ['stone_bricks', 'andesite', 'cracked_stone_bricks', 'polished_andesite'],
    'haus': ['stone_bricks', 'smooth_stone', 'diorite', 'calcite'],
    'boden': ['polished_andesite', 'andesite', 'stone_bricks', 'cobblestone'],
    'pfeiler': ['polished_diorite', 'smooth_stone', 'polished_diorite'],
    'zier': ['polished_diorite', 'chiseled_stone_bricks', 'polished_diorite'],
    'dach': ['deepslate_tiles', 'cobbled_deepslate', 'polished_deepslate'],
    'kupfer': ['waxed_weathered_cut_copper', 'oxidized_cut_copper'],
}
_AKZENT = {'mauer': ['diorite', 'cracked_stone_bricks', 'andesite'], 'haus': ['white_concrete', 'diorite', 'calcite'],
           'boden': ['stone_bricks', 'andesite', 'diorite'], 'pfeiler': [], 'zier': [], 'dach': [], 'kupfer': []}
_SALZ = {a: 101 * (i + 1) for i, a in enumerate(ARTEN)}


def _h(ix, iy, iz, s):
    n = ((ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791) ^ (s * 2654435761)) & 0xffffffff
    n = (n ^ (n >> 15)) * 2246822519 & 0xffffffff
    n = (n ^ (n >> 13)) * 3266489917 & 0xffffffff
    return (n ^ (n >> 16)) / 4294967296.0


def _rausch(x, y, z, sk, s):
    """Wertrauschen (trilinear, geglaettet) in Weltkoordinaten: stetig, deterministisch, Werte 0 bis 1."""
    fx, fy, fz = x / sk, y / sk, z / sk
    ix, iy, iz = math.floor(fx), math.floor(fy), math.floor(fz)
    tx, ty, tz = (t * t * (3 - 2 * t) for t in (fx - ix, fy - iy, fz - iz))
    c = [[[_h(ix + i, iy + j, iz + k, s) for k in (0, 1)] for j in (0, 1)] for i in (0, 1)]
    l = lambda a, b, t: a + (b - a) * t
    return l(l(l(c[0][0][0], c[0][0][1], tz), l(c[0][1][0], c[0][1][1], tz), ty),
             l(l(c[1][0][0], c[1][0][1], tz), l(c[1][1][0], c[1][1][1], tz), ty), tx)


def _wetter(y):
    """Verwitterung 0 (oben, Zitadelle) bis 1 (Mauerfuss, unterster Ring). Laeuft ueber die Hoehe, Module uebergeben keinen Ring."""
    return min(1.0, max(0.0, (Y_KRONE - y) / max(1, Y_KRONE - Y_FUSS)))


def palette(x, y, z, art):
    """Block fuer die Weltzelle (x, Y = y, z) und die Bauteilart. Grosse Flecken aus Wertrauschen, nach unten grauer, dazu wenige Einsprengsel."""
    if art not in _WEISS:
        raise ValueError('unbekannte Art %r' % art)
    s, w = _SALZ[art], _wetter(y)
    liste = (_GRAU if _rausch(x, y, z, 11, s + 1) < .3 + .38 * w else _WEISS)[art]
    n = _rausch(x, y, z, 15, s)
    blk = liste[min(len(liste) - 1, int(max(0.0, (n - .25) / .5) * len(liste)))]
    akz = _AKZENT[art]
    if akz and _h(x, y, z, s + 2) < .03 + .03 * w:
        blk = akz[int(_h(x, y, z, s + 3) * len(akz))]
    return blk


# Formen der Palettenbloecke
_STEIN = ['quartz_block', 'smooth_quartz', 'quartz_bricks', 'quartz_pillar', 'chiseled_quartz_block', 'calcite', 'smooth_stone', 'stone_bricks',
          'cracked_stone_bricks', 'chiseled_stone_bricks', 'diorite', 'polished_diorite', 'andesite', 'polished_andesite', 'stone', 'cobblestone',
          'white_concrete', 'oxidized_cut_copper', 'waxed_weathered_cut_copper', 'deepslate_tiles', 'polished_deepslate', 'cobbled_deepslate']
_FAM = {'quartz_block': 'quartz', 'smooth_quartz': 'smooth_quartz', 'quartz_bricks': 'quartz', 'quartz_pillar': 'quartz', 'chiseled_quartz_block': 'quartz',
        'calcite': 'polished_diorite', 'smooth_stone': 'stone', 'stone_bricks': 'stone_brick', 'cracked_stone_bricks': 'stone_brick',
        'chiseled_stone_bricks': 'stone_brick', 'diorite': 'diorite', 'polished_diorite': 'polished_diorite', 'andesite': 'andesite',
        'polished_andesite': 'polished_andesite', 'stone': 'stone', 'cobblestone': 'cobblestone', 'white_concrete': 'smooth_quartz',
        'oxidized_cut_copper': 'oxidized_cut_copper', 'waxed_weathered_cut_copper': 'waxed_weathered_cut_copper', 'deepslate_tiles': 'deepslate_tile',
        'polished_deepslate': 'polished_deepslate', 'cobbled_deepslate': 'cobbled_deepslate'}
TREPPE = {k: f + '_stairs' for k, f in _FAM.items()}
PLATTE = {k: ('smooth_stone_slab' if k == 'smooth_stone' else f + '_slab') for k, f in _FAM.items()}
MAUER = {k: ('stone_brick_wall' if f in ('stone_brick', 'stone') else 'andesite_wall' if 'andesite' in f else 'cobblestone_wall' if f == 'cobblestone'
             else f + '_wall' if 'deepslate' in f else 'diorite_wall') for k, f in _FAM.items()}
_FORM = {'stairs': TREPPE, 'slab': PLATTE, 'wall': MAUER}

_SONST = {'air', 'glass_pane', 'dark_oak_door', 'dark_oak_fence', 'dark_oak_stairs', 'dark_oak_pressure_plate', 'lantern', 'chain', 'lightning_rod',
          'white_banner', 'white_wall_banner', 'light_gray_banner', 'light_gray_wall_banner', 'white_bed', 'light_gray_bed', 'chest', 'barrel',
          'bookshelf', 'light_gray_carpet', 'white_carpet', 'potted_azure_bluet', 'potted_white_tulip', 'potted_oxeye_daisy', 'potted_fern'}
ERLAUBT = set(_STEIN) | set(TREPPE.values()) | set(PLATTE.values()) | set(MAUER.values()) | _SONST


def _tr(art, facing, half='bottom'):
    return '@%s:stairs[facing=%s,half=%s,shape=straight]' % (art, facing, half)


def _pl(art, typ='bottom'):
    return '@%s:slab[type=%s]' % (art, typ)


# ---------------------------------------------------------------- Aufloesen und Abschluss
def _faerbe(v, welt):
    wx, wy, wz = welt or WELT0
    for p, b in list(v.b.items()):
        if not b.startswith('@'):
            continue
        kopf, _, zust = b.partition('[')
        art, _, form = kopf[1:].partition(':')
        blk = palette(wx + p[0], wy + p[2], wz + p[1], art)
        if form:
            blk = _FORM[form][teile(blk)[0]] + ('[' + zust if zust else '')
        v.b[p] = blk


def _deko(b):
    n = teile(b)[0]
    return n in ('lantern', 'chain', 'lightning_rod') or n.startswith('potted_') or n.endswith(('_banner', '_bed', '_carpet', '_door', '_pressure_plate'))


def _verbinde(v):
    """Vox.verbinde, ohne dass Mauern und Zaeune an Laternen, Ketten, Bannern, Tueren usw. andocken."""
    weg = {p: b for p, b in v.b.items() if _deko(b)}
    for p in weg:
        del v.b[p]
    v.verbinde()
    v.b.update(weg)


def _scheiben_flach(v):
    """Eine Scheibe liegt in genau einer Wandebene: die schwaechere Achse wird getrennt (pruefe_welt: keine Kreuz- oder Eckscheiben)."""
    for p, b in list(v.b.items()):
        n, pr = teile(b)
        if not n.endswith('glass_pane'):
            continue
        ns = (pr.get('north') == 'true') + (pr.get('south') == 'true')
        ew = (pr.get('east') == 'true') + (pr.get('west') == 'true')
        if ns and ew:
            for k in (('east', 'west') if ns > ew else ('north', 'south')):
                pr[k] = 'false'
            v.b[p] = n + '[' + ','.join('%s=%s' % (k, pr[k]) for k in sorted(pr)) + ']'


def _fertig(v, welt):
    _faerbe(v, welt)
    stair_formen(v)
    _verbinde(v)
    _scheiben_flach(v)
    return v


# ---------------------------------------------------------------- Pruefung
def _traegt(b):
    """Block traegt eine stehende Laterne, Kerze, Teppich oder Topf (voller Block, obere Platte, Zaun, Mauer)."""
    if not b or b == 'air':
        return False
    n, p = teile(b)
    if n.endswith('_slab'):
        return p.get('type') != 'bottom'
    if n.endswith('_stairs'):
        return p.get('half') == 'top'
    return not (_deko(b) or n.endswith(('glass_pane', '_trapdoor')) or n in ('iron_bars',))


def pruefe_blocks(blocks):
    """Meldungen zu einem Blockwoerterbuch {(x, y, z): block}: fremde Bloecke, Platzhalter, Laternen ohne Halt, Kreuzscheiben, halbe Mauern,
    Zaun auf unterer Platte, Wandbanner ohne Wand."""
    m = []
    R = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
    for (x, y, z), b in blocks.items():
        if b == 'air':
            continue
        n, p = teile(b)
        wo = '%s bei %s' % (b, (x, y, z))
        if n.startswith('@'):
            m.append('Platzhalter nicht aufgeloest: ' + wo); continue
        if n not in ERLAUBT:
            m.append('Block nicht erlaubt: ' + wo)
        if n.endswith('_stairs') and 'facing' not in p:
            m.append('Treppe ohne Richtung: ' + wo)
        if n.endswith('glass_pane') and 'true' in (p.get('north'), p.get('south')) and 'true' in (p.get('east'), p.get('west')):
            m.append('Scheibe als Kreuz oder Ecke: ' + wo)
        if n.endswith('_wall') and p.get('up') == 'false' and {k for k in R if p.get(k, 'none') != 'none'} not in ({'north', 'south'}, {'east', 'west'}):
            m.append('Mauer ohne Pfosten und ohne gerade Verbindung: ' + wo)
        unten = blocks.get((x, y, z - 1))
        if n == 'lantern' and p.get('hanging') == 'true':
            o = blocks.get((x, y, z + 1))
            if not o or o == 'air':
                m.append('Haengende Laterne ohne Halt: ' + wo)
        elif n in ('lantern', 'flower_pot') or n.startswith('potted_') or n.endswith(('_carpet', 'candle')):
            if not (_traegt(unten) or (unten is None and z - 1 < 0)):
                m.append('Teil ohne tragenden Block darunter: ' + wo)
        if n.endswith('_fence') and unten and teile(unten)[0].endswith('_slab') and teile(unten)[1].get('type') == 'bottom':
            m.append('Zaun auf unterer Platte: ' + wo)
        if n.endswith('_wall_banner'):
            dx, dy = R[p.get('facing', 'north')]
            h = blocks.get((x - dx, y - dy, z))
            if not h or h == 'air':
                m.append('Wandbanner ohne Wand: ' + wo)
    return m


# ---------------------------------------------------------------- Rohbauteile (Platzhalter)
def _fenster_roh(v, cx, zg, hg):
    """Schmales Fenster: Glas zg..zg+hg-1, Sturz aus Zierstein, Sohlbank (untere Platte) vor der Wand."""
    for z in range(zg, zg + hg):
        v.set(cx, 0, z, 'glass_pane')
    v.set(cx, 0, zg + hg, '@zier')
    v.set(cx, 1, zg - 1, _pl('zier'))


def _bogen_roh(v, cx, zg):
    """Dreiteiliges Bogenfenster (3 breit, 3 hoch): Bogenansaetze aus umgedrehten Stufen, Schlussstein, Sohlbank."""
    for x in (cx - 1, cx, cx + 1):
        for z in (zg, zg + 1):
            v.set(x, 0, z, 'glass_pane')
        v.set(x, 1, zg - 1, _pl('zier'))
    v.set(cx, 0, zg + 2, 'glass_pane')
    v.set(cx - 1, 0, zg + 2, _tr('zier', 'west', 'top'))
    v.set(cx + 1, 0, zg + 2, _tr('zier', 'east', 'top'))
    v.set(cx, 0, zg + 3, '@zier')


def _pilaster(b, r, tuer_x=None):
    s = r.choice([3, 4]) if b >= 7 else b - 1
    pil = [0] + list(range(s, b - 2, s)) + [b - 1]
    if tuer_x is not None:
        pil = [p for p in pil if p in (0, b - 1) or abs(p - tuer_x) >= 2]
    return pil


def _fassade_roh(b, zb, r, tuer_x=None, streben=False, unten=True):
    """Wand der Breite b in der Ebene y = 0, aussen +y. zb = Geschossunterkanten [0, z1, ..., H]. Eckpfeiler, Pilaster (oder Strebepfeiler),
    Sockel, Gurt- und Traufgesims, Fenster je Joch, Zahnschnitt. Der Joch mit tuer_x bleibt im Erdgeschoss fuer das Portal frei."""
    v = Vox(); H = zb[-1]; n = len(zb) - 1
    pil = _pilaster(b, r, tuer_x)
    v.pil = pil
    for x in range(b):
        if unten:
            v.set(x, 0, -1, '@mauer')
        for z in range(H):
            v.set(x, 0, z, '@mauer' if z == 0 and unten else '@haus')
    for x in (0, b - 1):
        for z in range(1 if unten else 0, H):
            v.set(x, 0, z, '@pfeiler')
    if unten:
        for x in range(-1, b + 1):
            v.set(x, 1, 0, _tr('mauer', 'north'))                  # Sockelschraege steigt zur Wand
    for p in pil[1:-1]:
        if unten:
            v.set(p, 1, 0, '@mauer')
        for z in range(1 if unten else 0, H):
            v.set(p, 1, z, '@pfeiler' if not streben else '@mauer')
        if streben:                                                # Strebepfeiler: unten zwei tief, mit Wasserschlag
            hb = max(2, H // 2)
            for z in range(0, hb):
                v.set(p, 2, z, '@mauer')
            v.set(p, 2, hb, _tr('mauer', 'north'))
    for k in range(n):
        z0, h = zb[k], zb[k + 1] - zb[k]
        for pa, pb in zip(pil, pil[1:]):
            w = pb - pa - 1
            if w <= 0:
                continue
            if k == 0 and tuer_x is not None and pa < tuer_x < pb:
                for x in (tuer_x - 3, tuer_x + 3):
                    if pa < x < pb:
                        _fenster_roh(v, x, z0 + 1, min(3, h - 2))
                continue
            c = pa + 1 + (w - 1) // 2
            if w >= 3 and h >= 5 and (k == 1 or n == 1 or r.random() < .35):
                _bogen_roh(v, c, z0 + 1)
            elif h >= 3:
                _fenster_roh(v, c, z0 + 1, min(3, h - 2))
    for zk in zb[1:]:                                              # Gurtgesims je Decke, oben Traufgesims; Ecken laufen herum
        for x in range(-1, b + 1):
            v.set(x, 1, zk - 1, _tr('zier', 'north', 'top'))
    for x in range(1, b - 1):                                      # Zahnschnitt unter dem Traufgesims
        if x % 2 == 0 and v.get(x, 1, H - 2) is None and v.get(x, 0, H - 2) == '@haus':
            v.set(x, 1, H - 2, _pl('zier', 'top'))
    return v


def _giebel_roh(l, b, first, ov=1, gov=1):
    """Satteldach ueber x 0..l-1, y 0..b-1 ab z = 0 (Traufhoehe). Stufen steigen zum First, neben jeder Stufe ein Fuellblock auf gleicher
    Hoehe; unter der Dachflaeche ist die Grundflaeche voll (Giebeldreieck aus Wandstein), Ueberstand 1 an Traufe und Giebel."""
    v = Vox()
    A, L = (b, l) if first == 'x' else (l, b)
    put = (lambda q, a, z, blk: v.set(q, a, z, blk)) if first == 'x' else (lambda q, a, z, blk: v.set(a, q, z, blk))
    nl = ('south', 'north') if first == 'x' else ('east', 'west')
    lo, hi, z, oben = -ov, A - 1 + ov, 0, {}
    while lo <= hi:
        for q in range(-gov, L + gov):
            if lo == hi:
                put(q, lo, z, _pl('dach'))
            else:
                put(q, lo, z, _tr('dach', nl[0])); put(q, hi, z, _tr('dach', nl[1]))
        oben[lo] = oben[hi] = z
        lo += 1; hi -= 1; z += 1
    for a, zs in oben.items():
        for q in range(-gov, L + gov):
            if 0 <= a < A and 0 <= q < L:
                for zz in range(0, zs):
                    put(q, a, zz, '@haus')
            elif zs >= 1:
                put(q, a, zs - 1, '@dach')
    if (A + 2 * ov) % 2:                                            # Firstspitzen auf den Giebelenden
        for q in (-gov, L + gov - 1):
            put(q, lo - 1, z - 1, '@dach'); put(q, lo - 1, z, 'lightning_rod[facing=up]')
    return v


def _walm_roh(x0, y0, x1, y1, ov=1):
    """Walmdach: jede Lage ein Ring aus Stufen, die nach innen steigen, innen voll. Endet in einem Firstgrat oder einer Spitze."""
    v = Vox()
    a, b, c, d, z = x0 - ov, y0 - ov, x1 + ov, y1 + ov, 0
    while a <= c and b <= d:
        for x in range(a, c + 1):
            for y in range(b, d + 1):
                if not (x in (a, c) or y in (b, d)):
                    v.set(x, y, z, '@haus'); continue
                if a == c and b == d:
                    v.set(x, y, z, '@dach'); v.set(x, y, z + 1, 'lightning_rod[facing=up]')
                elif b == d:
                    f = 'east' if x == a else 'west' if x == c else None
                    v.set(x, y, z, _tr('dach', f) if f else _pl('dach'))
                elif a == c:
                    f = 'south' if y == b else 'north' if y == d else None
                    v.set(x, y, z, _tr('dach', f) if f else _pl('dach'))
                else:
                    v.set(x, y, z, _tr('dach', 'south' if y == b else 'north' if y == d else 'east' if x == a else 'west'))
        a += 1; b += 1; c -= 1; d -= 1; z += 1
    return v


def _innen(x, y):
    """Richtung zur Mitte (0, 0) fuer Kegel- und Konsolringe."""
    if abs(x) >= abs(y):
        return 'west' if x > 0 else 'east'
    return 'north' if y > 0 else 'south'


R_TURM = 2.05


def _turm_roh(h, kupfer, R=R_TURM):
    """Rundes Tuermchen um (0, 0), Schaft 5 breit (R = 2,05) oder 3 breit (R = 1,05), z 0..h-1, Gurtbaender, Schlitznischen, Konsolkranz,
    Kupferkegel mit Blitzableiter oder Zinnenkranz mit Banner."""
    v = Vox()
    zellen = [(x, y, math.hypot(x, y)) for x in range(-4, 5) for y in range(-4, 5)]
    rk = R + 1.1
    for x, y, d in zellen:
        if d <= R:
            v.set(x, y, -1, '@mauer')
            for z in range(h):
                v.set(x, y, z, '@mauer' if z == 0 else '@zier' if z % 5 == 4 else '@haus')
        elif d <= rk:
            v.set(x, y, h - 1, _tr('zier', _innen(x, y), 'top'))     # Konsolkranz
    if R >= 2:
        for z in range(2, h - 3, 5):                                 # Schlitznischen in den vier Hauptrichtungen
            for x, y in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                v.set(x, y, z, 'air'); v.set(x, y, z + 1, 'air')
    z = h
    if kupfer:
        radien = [rk]
        while radien[-1] - 1 > 1:
            radien += [radien[-1] - 1] * 2                           # steiler Kegel: je Radius erst voller Block, darueber die Stufe
        for i, rr in enumerate(radien):
            voll = i % 2 == 1
            for x, y, d in zellen:
                if d <= rr:
                    v.set(x, y, z, '@kupfer' if voll or d <= rr - 1 else _tr('kupfer', _innen(x, y)))
            z += 1
        v.set(0, 0, z, '@kupfer'); v.set(0, 0, z + 1, 'lightning_rod[facing=up]')
    else:
        for x, y, d in zellen:
            if R < d <= rk:
                v.set(x, y, z, '@mauer')
                if int((math.atan2(y, x) + math.pi) / (2 * math.pi) * 12) % 2 == 0:
                    v.set(x, y, z + 1, '@mauer')
        v.set(0, 0, z, 'white_banner[rotation=0]')
    return v


def _erker_roh():
    """Erker 3 breit, 2 tief vor der Wand (Wand bei y = 0 nicht enthalten), Glas z 0..2, Konsolen darunter, Walmdach gegen die Wand."""
    v = Vox()
    for x in (-1, 0, 1):
        for y in (1, 2):
            v.set(x, y, -1, '@zier')
        v.set(x, 1, -2, _tr('zier', 'north', 'top'))
    v.set(0, 1, -3, _tr('zier', 'north', 'top'))
    v.set(0, 2, -2, _tr('zier', 'north', 'top'))
    for z in range(0, 3):
        for x in (-1, 1):
            v.set(x, 2, z, '@pfeiler'); v.set(x, 1, z, 'glass_pane')
        v.set(0, 2, z, 'glass_pane'); v.set(0, 1, z, 'air')
    for (x, y, z), blk in _walm_roh(-1, -2, 1, 2).b.items():         # Dach bis in die Wand gedacht, Wandteil abgeschnitten
        if y >= 1:
            v.set(x, y, z + 3, '@dach' if y == 1 and 'facing=north' in blk else blk)     # oberste Stufe stoesst an die Wand: voller Block
    return v


def _balkon_roh(breite):
    """Balkon vor der Wand (y = 0 nicht enthalten): Platte 2 tief auf Konsolen, Brustwehr aus Mauersteinen, Pflanztoepfe."""
    v = Vox()
    for x in range(breite):
        for y in (1, 2):
            v.set(x, y, 0, '@zier'); v.set(x, y, 1, 'air')
        v.set(x, 1, -1, _tr('zier', 'north', 'top'))
        v.set(x, 2, 1, '@zier:wall')
    for x in (0, breite - 1):
        v.set(x, 1, 1, '@zier:wall')
    v.set(0, 2, 2, 'potted_azure_bluet'); v.set(breite - 1, 2, 2, 'potted_white_tulip')
    return v


# ---------------------------------------------------------------- Oeffentliche Bauteile
def fassade(breite, hoehe, seed, welt=None):
    """Hauswand breite x hoehe in der Ebene y = 0, Schmuckseite nach +y (Sueden), Fundament bei z = -1. Geschosshoehen aus dem Seed."""
    r = random.Random(seed)
    zb, rest = [0], hoehe
    while rest > 0:
        h = r.choice([5, 6]) if len(zb) == 1 else r.choice([4, 5])
        if rest - h < 4:
            h = rest
        zb.append(zb[-1] + h); rest -= h
    return _fertig(_fassade_roh(breite, zb, r), welt)


def pfeiler(h, welt=None):
    """Schmaler Pfeiler 1 x 1, Hoehe h (z 0..h-1): Sockel mit Stufen ringsum, Quarzschaft, Kapitell mit umgedrehten Stufen."""
    v = Vox()
    v.set(0, 0, -1, '@mauer'); v.set(0, 0, 0, '@mauer')
    for f, (dx, dy) in (('west', (1, 0)), ('east', (-1, 0)), ('north', (0, 1)), ('south', (0, -1))):
        v.set(dx, dy, 0, _tr('mauer', f))
        v.set(dx, dy, h - 1, _tr('zier', f, 'top'))
    for z in range(1, h - 1):
        v.set(0, 0, z, '@pfeiler')
    v.set(0, 0, h - 1, '@zier')
    return _fertig(v, welt)


def fensterbogen(welt=None):
    """Bogenfenster in der Wandebene y = 0, Mitte x = 0, Glas ab z = 0 (3 breit, 3 hoch), Sohlbank bei y = 1, z = -1."""
    v = Vox(); _bogen_roh(v, 0, 0)
    return _fertig(v, welt)


def balkon(breite, welt=None):
    """Balkon x 0..breite-1 vor einer Wand bei y = 0 (Wand nicht enthalten), Boden bei z = 0, Bruestung z = 1."""
    return _fertig(_balkon_roh(breite), welt)


def erker(welt=None):
    """Erker x -1..1, y 1..2 vor einer Wand bei y = 0 (nicht enthalten), Glas z 0..2, Konsolen bis z = -3, Kupferdach bis z = 5."""
    return _fertig(_erker_roh(), welt)


def dach_giebel(l, b, welt=None):
    """Satteldach ueber x 0..l-1, y 0..b-1, Traufe bei z = 0, First laengs der laengeren Seite."""
    return _fertig(_giebel_roh(l, b, 'x' if l >= b else 'y'), welt)


def dach_walm(l, b, welt=None):
    """Walmdach ueber x 0..l-1, y 0..b-1, Traufe bei z = 0."""
    return _fertig(_walm_roh(0, 0, l - 1, b - 1), welt)


def tuermchen(h, kupfer=True, welt=None):
    """Rundes Tuermchen um (0, 0), Durchmesser 5 (Kranz 7), Schaft h hoch, kupfer: spitzer Kupferkegel, sonst Zinnen mit Banner."""
    return _fertig(_turm_roh(h, kupfer), welt)


def zinne(l, welt=None):
    """Zinnenkranz entlang x 0..l-1 in der Ebene y = 0: Bruestung z = 0, Zinnen z = 1 (2 breit, 1 Luecke), Deckplatte z = 2."""
    v = Vox()
    for x in range(l):
        v.set(x, 0, -1, '@mauer'); v.set(x, 0, 0, '@mauer')
        if x % 3 != 2 or x in (0, l - 1):
            v.set(x, 0, 1, '@mauer'); v.set(x, 0, 2, _pl('zier'))
    return _fertig(v, welt)


def banner(farbe, welt=None):
    """Wandbanner (weiss oder silber) vor einem Wandstueck bei y = 0, Banner bei (0, 1, 1) nach Sueden, Konsole darueber."""
    f = {'weiss': 'white', 'white': 'white', 'silber': 'light_gray', 'light_gray': 'light_gray'}[farbe]
    v = Vox()
    for z in (-1, 0, 1):
        v.set(0, 0, z, '@haus')
    v.set(0, 0, 2, '@zier')
    v.set(0, 1, 1, '%s_wall_banner[facing=south]' % f)
    v.set(0, 1, 2, _tr('zier', 'north', 'top'))
    return _fertig(v, welt)


def laterne_pfosten():
    """Die einzige Strassenlaterne: Steinsockel, Pfosten aus Dioritmauer, Zierkopf, Zaunarm nach Osten, haengende Laterne. Feste Bloecke."""
    v = Vox()
    v.set(0, 0, -1, 'polished_andesite'); v.set(0, 0, 0, 'polished_andesite')
    for z in (1, 2, 3):
        v.set(0, 0, z, 'diorite_wall')
    v.set(0, 0, 4, 'chiseled_quartz_block')
    v.set(0, 0, 5, 'smooth_quartz_slab[type=bottom]')
    v.set(1, 0, 4, 'dark_oak_fence')
    v.set(1, 0, 3, 'lantern[hanging=true]')
    _verbinde(v)
    return v


# ---------------------------------------------------------------- Haus
def _koerper(v, B, T, zbs, oz, r, tuer_x=None, streben=False):
    """Baukoerper B x T ab Hoehe oz: vier Fassaden, Geschossboeden, Innenraeume, Decke. Gibt die Fassade der Vorderseite zurueck."""
    unten = oz == 0
    vorne = _fassade_roh(B, zbs, r, tuer_x, unten=unten)
    for f, k, ox, oy in ((vorne, 0, 0, T - 1), (_fassade_roh(B, zbs, r, unten=unten), 2, B - 1, 0),
                         (_fassade_roh(T, zbs, r, streben=streben, unten=unten), 1, 0, 0),
                         (_fassade_roh(T, zbs, r, streben=streben, unten=unten), 3, B - 1, T - 1)):
        v.einfuegen(f, ox, oy, oz, k)
    for k in range(len(zbs) - 1):
        for x in range(1, B - 1):
            for y in range(1, T - 1):
                v.set(x, y, oz + zbs[k] - 1, '@boden')
                for z in range(oz + zbs[k], oz + zbs[k + 1] - 1):
                    v.set(x, y, z, 'air')
    for x in range(1, B - 1):
        for y in range(1, T - 1):
            v.set(x, y, oz + zbs[-1] - 1, '@haus')
    return vorne


def _einrichten(v, B, T, h0, r):
    """Erdgeschoss: Bett, Truhe, Fass, Regal, Tisch mit Stuehlen, Teppich, Laterne an der Kette. Tuerinnenseite bleibt frei."""
    x0, y0, x1, y1 = 1, 1, B - 2, T - 2
    farbe = r.choice(['white', 'light_gray'])
    v.set(x0 + 1, y0, 0, '%s_bed[facing=west,occupied=false,part=foot]' % farbe)
    v.set(x0, y0, 0, '%s_bed[facing=west,occupied=false,part=head]' % farbe)
    if x0 + 2 < x1:
        v.set(x0 + 2, y0, 0, 'chest[facing=south]')
    v.set(x1, y0, 0, 'barrel[facing=up]')
    if y1 - y0 >= 4:
        v.set(x1, y0 + 1, 0, 'bookshelf'); v.set(x1, y0 + 1, 1, 'bookshelf')
    cx, cy = (x0 + x1) // 2, (y0 + y1 + 1) // 2
    v.set(cx, cy, 0, 'dark_oak_fence'); v.set(cx, cy, 1, 'dark_oak_pressure_plate')
    v.set(cx - 1, cy, 0, 'dark_oak_stairs[facing=west,half=bottom,shape=straight]')    # Lehne vom Tisch weg
    v.set(cx + 1, cy, 0, 'dark_oak_stairs[facing=east,half=bottom,shape=straight]')
    for x in range(cx - 1, cx + 2):
        for y in (cy - 1, cy + 1):
            if x0 <= x <= x1 and y0 <= y <= y1 and v.get(x, y, 0) in (None, 'air'):
                v.set(x, y, 0, 'light_gray_carpet')
    v.set(cx, cy, h0 - 2, 'chain[axis=y]'); v.set(cx, cy, h0 - 3, 'lantern[hanging=true]')


def haus(breite, tiefe, geschosse, seed, welt=None):
    """Stadthaus breite (x) x tiefe (y), Tuer auf der Suedseite (y = tiefe-1) auf Bodenhoehe z = 0. Geschosshoehen verschieden, Pilaster oder
    Strebepfeiler, Bogenfenster, Erker, Balkon, Banner, Erkertuermchen an der vorderen Ecke, oberstes Geschoss teils zurueckgesetzt mit Terrasse,
    Kupferdach (Sattel oder Walm). Das Erdgeschoss ist ein begehbarer, eingerichteter Raum; obere Geschosse sind geschlossen und beleuchtet."""
    assert breite >= 5 and tiefe >= 5 and geschosse >= 1
    r = random.Random(seed)
    B, T, n = breite, tiefe, geschosse
    hs = [r.choice([5, 6])] + [r.choice([4, 5]) for _ in range(n - 1)]
    zb = [0]
    for h in hs:
        zb.append(zb[-1] + h)
    H = zb[-1]
    rueck = n >= 2 and T >= 8 and r.random() < .45
    turm = n >= 2 and r.random() < .6
    tseite = r.choice([0, 1])
    tx = (B - 3 if tseite == 0 else 2) if turm else r.randint(2, B - 3)
    streben = r.random() < .4
    v = Vox(seed)

    # Baukoerper, bei Ruecksprung das oberste Geschoss 2 Bloecke zurueck mit Terrasse und Bruestung
    zlo = zb[:-1] if rueck else zb
    vorne = _koerper(v, B, T, zlo, 0, r, tx, streben)
    Tt = T
    if rueck:
        Tt = T - 2
        _koerper(v, B, Tt, [0, hs[-1]], zb[-2], r)
        for x in range(B):
            v.set(x, T - 1, zb[-2], '@zier:wall')
        for x in (0, B - 1):
            v.set(x, T - 2, zb[-2], '@zier:wall')

    # Dach
    if r.random() < .45:
        d = _walm_roh(0, 0, B - 1, Tt - 1)
    else:
        d = _giebel_roh(B, Tt, 'x' if B >= Tt else 'y')
    v.einfuegen(d, 0, 0, H)

    # Portal mit Tuer, Saeulen, Sturz, Dreiecksgiebel, Laterne
    y1 = T - 1
    v.tuer(tx, y1, 0, 'south', 'dark_oak')
    v.set(tx, y1, 2, '@zier')
    for dx in (-1, 1):
        for z in range(0, 3):
            v.set(tx + dx, T, z, '@pfeiler')
        v.set(tx + dx, T, -1, '@mauer')
    for z in range(0, 3):
        v.set(tx, T, z, 'air')
    for dx in (-1, 0, 1):
        v.set(tx + dx, T, 3, '@zier')
    v.set(tx - 1, T, 4, _tr('zier', 'east')); v.set(tx + 1, T, 4, _tr('zier', 'west')); v.set(tx, T, 4, '@zier')
    v.set(tx, T, 2, 'lantern[hanging=true]')
    for dy in (0, 1, 2):
        v.set(tx, T + dy, -1, '@boden')

    # Erker und Balkon an den Jochen der Vorderseite (nicht ueber dem Tuermchen)
    def frei_joch(pa, pb):
        return not turm or (pa >= 3 if tseite == 0 else pb <= B - 4)
    joche = [(pa, pb) for pa, pb in zip(vorne.pil, vorne.pil[1:]) if pb - pa - 1 >= 3 and frei_joch(pa, pb)]
    stock = list(range(1, len(zlo) - 1))
    r.shuffle(stock)
    if joche and stock and r.random() < .55:
        k = stock.pop(); pa, pb = r.choice(joche); c = pa + 1 + (pb - pa - 2) // 2
        v.einfuegen(_erker_roh(), c, y1, zb[k])
        for z in range(zb[k], zb[k] + 3):
            v.set(c, y1, z, 'air')
    if joche and stock and r.random() < .6:
        k = stock.pop(); pa, pb = r.choice(joche)
        v.einfuegen(_balkon_roh(pb - pa - 1), pa + 1, y1, zb[k] - 1)

    # Banner an den Pilastern unter dem Traufgesims des unteren Baukoerpers
    if r.random() < .55:
        farbe = r.choice(['white', 'light_gray'])
        zt = zlo[-1] - 2
        for p in vorne.pil[1:-1]:
            if v.get(p, T, zt) == '@pfeiler' and v.get(p, T + 1, zt) is None and v.get(p, T + 1, zt - 1) is None:
                v.set(p, T + 1, zt, '%s_wall_banner[facing=south]' % farbe)

    # Erkertuermchen an der vorderen Ecke auf Konsolen, ragt ueber das Dach
    if turm:
        cx = -1 if tseite == 0 else B
        z0 = zb[1]
        R = R_TURM if B >= 10 and n >= 3 else 1.05                  # kleine Haeuser bekommen das schlanke Tuermchen
        ht = H - z0 + (5 if R > 2 else 4)
        for (x, y, z), blk in _turm_roh(ht, True, R).b.items():
            if z >= 0:
                v.set(cx + x, T + y, z0 + z, blk)
        for x in range(-2, 3):
            for y in range(-2, 3):
                d = math.hypot(x, y)
                if d <= R:
                    v.put(cx + x, T + y, z0 - 1, '@zier' if d <= 1.05 else _tr('zier', _innen(x, y), 'top'))
                if d <= 1.05:
                    v.put(cx + x, T + y, z0 - 2, '@zier' if d == 0 else _tr('zier', _innen(x, y), 'top'))
        v.put(cx, T, z0 - 3, _tr('zier', 'east' if tseite == 0 else 'west', 'top'))

    # Einrichtung: Erdgeschoss voll, obere Geschosse mit Laterne gegen Dunkelheit
    _einrichten(v, B, T, hs[0], r)
    for k in range(1, n):
        tt = Tt if (rueck and k == n - 1) else T
        v.set(B // 2, (tt - 1) // 2, zb[k], 'lantern[hanging=false]')
        v.set(1, 1, zb[k], 'barrel[facing=up]')
    return _fertig(v, welt)


# ---------------------------------------------------------------- Kontaktbogen
_FARBE = [('deepslate_tile', (72, 72, 78)), ('polished_deepslate', (80, 80, 84)), ('cobbled_deepslate', (86, 86, 90)), ('oxidized_cut_copper', (78, 160, 132)), ('weathered_cut_copper', (104, 150, 108)), ('lightning_rod', (196, 118, 82)),
          ('smooth_quartz', (241, 238, 232)), ('quartz_pillar', (236, 232, 222)), ('chiseled_quartz', (222, 216, 204)), ('quartz_bricks', (230, 226, 218)),
          ('quartz', (236, 232, 224)), ('calcite', (222, 225, 222)), ('white_concrete', (250, 250, 250)), ('polished_diorite', (198, 198, 200)),
          ('diorite', (186, 186, 184)), ('smooth_stone', (166, 166, 166)), ('cracked_stone_brick', (112, 112, 112)), ('chiseled_stone_brick', (120, 120, 120)),
          ('stone_brick', (126, 126, 126)), ('polished_andesite', (138, 141, 140)), ('andesite', (134, 134, 132)), ('cobblestone', (110, 110, 110)),
          ('stone', (124, 124, 124)), ('glass_pane', (60, 78, 96)), ('door', (66, 46, 30)), ('fence', (60, 44, 28)), ('dark_oak', (70, 50, 32)),
          ('lantern', (255, 196, 80)), ('chain', (60, 60, 70)), ('white_wall_banner', (250, 250, 250)), ('white_banner', (250, 250, 250)),
          ('light_gray', (168, 168, 168)), ('white_bed', (240, 240, 240)), ('chest', (150, 105, 50)), ('barrel', (130, 100, 60)),
          ('bookshelf', (120, 90, 55)), ('potted', (200, 80, 120))]


def _farbe(b, tief, oben_frei):
    n = teile(b)[0]
    c = next((col for k, col in _FARBE if k in n), (255, 0, 255))
    f = (1.0 - 0.025 * tief) * (1.08 if oben_frei else 1.0)
    if n.endswith(('_stairs', '_slab', '_wall')):
        f *= .93
    return tuple(int(max(0, min(255, k * f))) for k in c)


def kontaktbogen(pfad, S=6):
    from PIL import Image, ImageDraw
    teile_ = [('fassade 11x14', fassade(11, 14, 1)), ('fassade 15x18', fassade(15, 18, 4)), ('pfeiler 7', pfeiler(7)), ('fensterbogen', fensterbogen()),
              ('balkon 5', balkon(5)), ('erker', erker()), ('dach_giebel 9x7', dach_giebel(9, 7)), ('dach_walm 9x7', dach_walm(9, 7)),
              ('tuermchen 10 kupfer', tuermchen(10, True)), ('tuermchen 8 zinnen', tuermchen(8, False)), ('zinne 10', zinne(10)),
              ('banner weiss', banner('weiss')), ('banner silber', banner('silber')), ('laterne', laterne_pfosten())]
    for i, (b, t, g) in enumerate([(5, 5, 1), (7, 6, 2), (9, 8, 3), (11, 9, 2), (6, 9, 3), (13, 10, 4), (8, 7, 2), (10, 12, 3), (9, 9, 3), (12, 8, 3)]):
        teile_.append(('haus %dx%dx%d s%d' % (b, t, g, i + 1), haus(b, t, g, i + 1)))
    zellen = []
    for name, v in teile_:
        x0, y0, z0, x1, y1, z1 = v.grenzen()
        zellen.append((name, v, (x0, y0, z0, x1, y1, z1), (x1 - x0 + 1) + .45 * (y1 - y0 + 1), (z1 - z0 + 1) + .3 * (y1 - y0 + 1)))
    cols = 5
    reihen = [zellen[i:i + cols] for i in range(0, len(zellen), cols)]
    colw = int(max(c[3] for c in zellen) * S) + 20
    hoehen = [int(max(c[4] for c in rr) * S) + 30 for rr in reihen]
    img = Image.new('RGB', (cols * colw, sum(hoehen)), (196, 212, 228)); dr = ImageDraw.Draw(img)
    oy0 = 0
    for rr, rh in zip(reihen, hoehen):
        for k, (name, v, (x0, y0, z0, x1, y1, z1), w, h) in enumerate(rr):
            ox = k * colw + 10; oy = oy0 + rh - 8
            dr.text((ox, oy0 + 4), name, fill=(20, 20, 20))
            for (x, y, z), b in sorted(v.b.items(), key=lambda kv: (kv[0][1], kv[0][2])):
                if b == 'air':
                    continue
                yy = y1 - y
                sx = ox + (x - x0 + .45 * yy) * S; sy = oy - (z - z0 + .3 * yy) * S
                oben = v.b.get((x, y, z + 1), 'air') == 'air'
                dr.rectangle([sx, sy - S, sx + S - 1, sy - 1], fill=_farbe(b, yy, oben))
        oy0 += rh
    img.save(pfad)
    return img.size


if __name__ == '__main__':
    import os, sys
    p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'mt_stil_kontakt.png')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    print(p, kontaktbogen(p))
