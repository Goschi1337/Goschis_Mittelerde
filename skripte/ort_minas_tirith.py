"""Minas Tirith: Rahmen (Gelaende im Fenster, Schreibwaechter, Module zusammenfuegen, Pruefungen, Regionen schreiben).
Vorbild ort_edoras.py. Geometrie und Zustaendigkeit kommen aus mt_geom.py, der Stil aus mt_stil.py (beide schreibgeschuetzt).

Aufruf: py ort_minas_tirith.py OUT [--module gelaende,ringe_1_3,...]
    schreibt OUT/region/r.*.mca (mt_geom.REGIONEN), OUT/paletten.json, OUT/minas_tirith_info.json; danach welt_anlegen.py.

Gelaende: das Hoehenfeld im Fenster ist mt_geom.ZIEL() (Plattformen eben, Rampen in ganzen Stufen, Sattel als Grat zum Mindolluin,
weicher Rand von 60 Bloecken mit Kosinus ins Naturgelaende, Ausblendung am Fensterrand). Der Sattelgrat traegt die Felsnase in den Hang,
dort ist der Hang ab 52 Grad Fels (Neigung wird aus dem neuen Hoehenfeld berechnet). Mauern, Felsnase und Bauten setzen die Module.

Module: mt_<name>.py mit bau(ctx) -> dict (Zaehler). Reihenfolge fest (mt_geom.OWNERS). Fehlt eine Datei, wird das Modul uebersprungen und
im Protokoll vermerkt. Jeder Schreibzugriff laeuft ueber Ctx.setb / Ctx.setze und wird gegen mt_geom.owner geprueft.
"""
import collections, importlib, json, os, sys, time
import numpy as np
import mt_geom as G
from begehbar import frei

REIHENFOLGE = list(G.OWNERS)          # gelaende, ringe_1_3, ringe_4_6, zitadelle, umland
X0, Z0 = G.CX - G.WIN, G.CZ - G.WIN
N = 2 * G.WIN + 1


class ZustaendigkeitsFehler(Exception):
    pass


class Ctx:
    """Gemeinsamer Bauzustand. W: (x, Y, z) -> Block. S: Hoehenfeld des Fensters [z - Z0, x - X0] (oberster fester Block)."""

    def __init__(self):
        self.S = G.ZIEL().copy()
        self.W = {}
        self.BE = []                 # Schilder (x, y, z, zeilen)
        self.log = []
        self.kollisionen = []        # Bauteil ueberschreibt ein frueheres Bauteil
        self.laternen = []           # (x, Boden, z, dx, dz) der Strassenlaternen fuer pruefe_welt
        self.pfahlspitzen = []
        self.bauteil = set()         # Positionen aus setze()

    def boden(self, x, z):
        xi, zi = x - X0, z - Z0
        if not (0 <= xi < N and 0 <= zi < N):
            raise ValueError('ausserhalb des Fensters: %d %d' % (x, z))
        return int(self.S[zi, xi])

    def _pruefe(self, modul, x, y, z):
        o = G.owner(x, y, z)
        if o != modul:
            raise ZustaendigkeitsFehler('%s schreibt (%d, %d, %d), zustaendig ist %s' % (modul, x, y, z, o))

    def setb(self, modul, x, y, z, block):
        self._pruefe(modul, x, y, z)
        self.W[(x, y, z)] = block

    def setze(self, modul, vox, wx, wz, y0):
        """Vox mit Bodenebene z = -1 auf Y = y0 an (wx, wz) setzen (Vox-y = Welt-z). Bloecke unter der Bodenebene (z < 0), die in
        fremden Zellen liegen, sind Fundament und gehoeren dem Gelaende: sie entfallen. Jeder andere fremde Block bricht ab, bevor
        etwas geschrieben ist. Ueberschreibt ein Block ein frueheres Bauteil mit anderem Inhalt, wird das als Kollision gemeldet."""
        neu = []
        for (x, y, z), b in vox.b.items():
            p = (wx + x, y0 + 1 + z, wz + y)
            if G.owner(*p) != modul:
                if z < 0:
                    continue
                self._pruefe(modul, *p)
            neu.append((p, b))
        for p, b in neu:
            if b != 'air' and p in self.bauteil and self.W.get(p, 'air') not in ('air', b):
                self.kollisionen.append(p)
            self.W[p] = b
            if b != 'air':
                self.bauteil.add(p)
        for (x, y, z, zl) in vox.be:
            self.BE.append((wx + x, y0 + 1 + z, wz + y, zl))
        return len(neu)

    def passt(self, modul, vox, wx, wz, y0):
        """True, wenn setze() ohne Fehler und ohne Kollision ginge (fuer die Platzsuche)."""
        for (x, y, z), b in vox.b.items():
            p = (wx + x, y0 + 1 + z, wz + y)
            if z >= 0 and G.owner(*p) != modul:
                return False
            if b != 'air' and self.W.get(p, 'air') != 'air' and p[1] > self.boden(p[0], p[2]):
                return False
        return True


# ------------------------------------------------------------------ Module
def lade_module(namen, log):
    out = []
    for n in namen:
        try:
            out.append((n, importlib.import_module('mt_' + n)))
        except ModuleNotFoundError as e:
            if e.name != 'mt_' + n:
                raise
            log.append('Modul mt_%s.py fehlt, uebersprungen' % n)
    return out


def baue(ctx, mods):
    erg = {}
    for n, m in mods:
        t = time.time()
        erg[n] = m.bau(ctx) or {}
        ctx.log.append('%s: %s (%.1f s)' % (n, erg[n], time.time() - t))
    return erg


# ------------------------------------------------------------------ Nachbearbeitung (wie ort_edoras.py, auf Ctx)
_PFL = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'red_tulip', 'allium',
        'lily_of_the_valley', 'sweet_berry_bush', 'moss_carpet', 'air', 'dead_bush', 'white_tulip', 'pink_tulip')


def _stuetze(ctx, x, y, z):
    b = ctx.W.get((x, y, z))
    if b is None:
        return y <= ctx.boden(x, z)
    return not frei(b) and 'slab[type=bottom]' not in b and not b.startswith(('lantern', 'candle', 'flower_pot'))


def laternen_im_laub(ctx):
    n = 0
    for p in [p for p, b in ctx.W.items() if b.startswith('lantern')]:
        if any('leaves' in ctx.W.get((p[0] + a, p[1] + b, p[2] + c), '') for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0))):
            ctx.W[p] = 'air'; n += 1
    ctx.log.append('Laternen im Laub entfernt: %d' % n)
    return n


def validiere(ctx):
    """Ketten, Laternen, Kerzen, Toepfe, Teppiche, Druckplatten ohne Halt entfernen und melden."""
    W = ctx.W; weg = []
    zaun = ('_fence', 'iron_bars')
    for (x, y, z), b in list(W.items()):
        n = b.split('[')[0]
        if n.startswith('candle') or n in ('flower_pot', 'campfire') or n.startswith('potted_') or n.endswith(('carpet', 'pressure_plate')) or (n == 'lantern' and 'hanging=true' not in b):
            if not _stuetze(ctx, x, y - 1, z) and not W.get((x, y - 1, z), '').split('[')[0].endswith(zaun):
                weg.append(((x, y, z), b))
        elif n == 'chain':
            if W.get((x, y + 1, z), '').startswith('chain'):
                continue                                          # nur das oberste Glied pruefen
            if not _stuetze(ctx, x, y + 1, z) and not W.get((x, y + 1, z), '').split('[')[0].endswith(zaun):
                weg.append(((x, y, z), b))
        elif n == 'lantern':
            ob = W.get((x, y + 1, z), '')
            if not (ob.startswith('chain') or _stuetze(ctx, x, y + 1, z) or ob.split('[')[0].endswith(zaun)):
                weg.append(((x, y, z), b))
    for p, b in weg:
        W.pop(p, None)
    ctx.log.append('validiere: %d Teile ohne Halt entfernt %s' % (len(weg), weg[:10]))
    return weg


def schwebend(ctx):
    """Jeder gesetzte Block muss ueber Flaechenkontakt mit dem Boden verbunden sein; lose Gruppen werden entfernt und gemeldet."""
    W = ctx.W
    struct = {p for p, b in W.items() if b.split('[')[0] not in _PFL}
    seen = set(); q = collections.deque()
    for (x, y, z) in struct:
        if y <= ctx.boden(x, z) + 1 or any(ctx.boden(x + a, z + b) >= y for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            seen.add((x, y, z)); q.append((x, y, z))
    while q:
        x, y, z = q.popleft()
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            n = (x + d[0], y + d[1], z + d[2])
            if n in struct and n not in seen:
                seen.add(n); q.append(n)
    lose = sorted(struct - seen)
    lose_b = [(p, W.pop(p)) for p in lose]
    ctx.log.append('schwebend: %d Bloecke entfernt %s' % (len(lose), lose_b[:10]))
    return lose_b


def verbindungen(ctx):
    """Endgueltige Zustaende aller Mauern, Scheiben und Zaeune, wenn alles gebaut ist (wie mauern_und_scheiben in ort_edoras.py)."""
    W = ctx.W
    R = (('east', 1, 0), ('north', 0, -1), ('south', 0, 1), ('west', -1, 0))
    nicht_voll = ('air', 'lantern', 'chain', 'lightning_rod') + _PFL

    def fest(x, y, z):
        b = W.get((x, y, z))
        if b is None:
            return y <= ctx.boden(x, z)
        n = b.split('[')[0]
        return not (n in nicht_voll or n.startswith('potted_') or n.endswith(('_stairs', '_slab', '_door', '_trapdoor', '_fence', '_fence_gate', '_leaves', '_banner',
                                                                            '_sign', '_carpet', 'candle', 'torch', '_bed', '_pressure_plate')))
    for (x, y, z), b in list(W.items()):
        n = b.split('[')[0]
        if n.endswith('_wall') and not n.endswith(('_wall_sign', '_wall_banner')):
            s = {k for k, dx, dz in R if fest(x + dx, y, z + dz) or W.get((x + dx, y, z + dz), '').split('[')[0].endswith('_wall')}
            oben = W.get((x, y + 1, z), 'air')
            up = not (s in ({'north', 'south'}, {'east', 'west'}) and oben == 'air')
            W[(x, y, z)] = '%s[%s,up=%s,waterlogged=false]' % (n, ','.join('%s=%s' % (k, 'low' if k in s else 'none') for k, _, _ in R), 'true' if up else 'false')
        elif n.endswith('glass_pane'):
            sch = {k for k, dx, dz in R if W.get((x + dx, y, z + dz), '').split('[')[0].endswith('glass_pane')}
            s = sch | {k for k, dx, dz in R if fest(x + dx, y, z + dz)}
            ow = len(s & {'east', 'west'}); ns = len(s & {'north', 'south'})
            if bool(sch & {'east', 'west'}) != bool(sch & {'north', 'south'}):      # Nachbarscheibe nur auf einer Achse: Fenster laeuft dort weiter
                ow, ns = (1, 0) if sch & {'east', 'west'} else (0, 1)
            achse = ('east', 'west') if ow >= ns else ('north', 'south')
            W[(x, y, z)] = '%s[%s,waterlogged=false]' % (n, ','.join('%s=%s' % (k, 'true' if k in achse else 'false') for k, _, _ in R))
        elif n.endswith('_fence'):
            s = {k for k, dx, dz in R if fest(x + dx, y, z + dz) or W.get((x + dx, y, z + dz), '').split('[')[0].endswith(('_fence', '_fence_gate'))}
            W[(x, y, z)] = '%s[%s,waterlogged=false]' % (n, ','.join('%s=%s' % (k, 'true' if k in s else 'false') for k, _, _ in R))


def nachbearbeitung(ctx):
    laternen_im_laub(ctx)
    weg = validiere(ctx)
    lose = schwebend(ctx)
    verbindungen(ctx)
    return weg, lose


# ------------------------------------------------------------------ Regionen schreiben
def in_buckets(ctx):
    ec = collections.defaultdict(lambda: ([], []))
    for (x, y, z), b in ctx.W.items():
        ec[(x >> 4, z >> 4)][0].append((x, y, z, b))
    for (x, y, z, zl) in ctx.BE:
        ec[(x >> 4, z >> 4)][1].append((x, y, z, zl))
    return dict(ec)


def schreibe(ctx, out, regionen=None, info=None):
    import erzeuge as E
    regionen = regionen or G.REGIONEN
    os.makedirs(os.path.join(out, 'region'), exist_ok=True)
    ec = in_buckets(ctx)
    for (rx, rz) in regionen:
        t1 = time.time()
        A = E.region_arrays(rx, rz)
        ax0, az0, n = rx * 512 - E.MARG, rz * 512 - E.MARG, E.NREG
        xs = np.arange(ax0, ax0 + n); zs = np.arange(az0, az0 + n)
        mx = (xs >= X0) & (xs < X0 + N); mz = (zs >= Z0) & (zs < Z0 + N)
        A['S'][np.ix_(mz, mx)] = ctx.S[np.ix_(zs[mz] - Z0, xs[mx] - X0)]
        gy, gx = np.gradient(A['S'].astype(np.float64))                    # Neigung aus dem neuen Hoehenfeld: steile Hangteile werden Fels
        A['slope'] = np.degrees(np.arctan(np.hypot(gx, gy)))
        uu = (xs[None, :] - G.CX + 0.5); ww = (zs[:, None] - G.CZ + 0.5)
        rho = np.hypot(uu, ww) / G.warp(np.arctan2(ww, uu))
        A['clear'] = rho <= G.RINGE[0]['radius'] + 8                       # keine Zufallsbaeume in der Stadt und an der Mauer
        dk, _, _ = E.surface(A, (slice(None), slice(None)))
        A['soil'] = (dk == E.GRASS_B) | (dk == E.PODZOL_B) | (dk == E.DIRT)
        A['elem_chunks'] = ec
        chunks = {(cx, cz): E.build_chunk(A, cx, cz, rx, rz, 0) for cz in range(32) for cx in range(32)}
        p = os.path.join(out, 'region', 'r.%d.%d.mca' % (rx, rz))
        E.write_region(p, chunks)
        ctx.log.append('r.%d.%d.mca %.1f MB, %.0f s' % (rx, rz, os.path.getsize(p) / 1e6, time.time() - t1))
        print(ctx.log[-1], flush=True)
    json.dump({'bloecke': E.NAMES, 'biome': E.BIOMES}, open(os.path.join(out, 'paletten.json'), 'w'), indent=1)
    d = dict(mitte=(G.CX, G.CZ), base=G.BASE, regionen=regionen, kollisionen=ctx.kollisionen, pfahlspitzen=ctx.pfahlspitzen,
             laternen=ctx.laternen, protokoll=ctx.log)
    d.update(info or {})
    json.dump(d, open(os.path.join(out, 'minas_tirith_info.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False, default=str)


def main(out, module=None):
    t0 = time.time()
    ctx = Ctx()
    namen = [n for n in REIHENFOLGE if module is None or n in module]
    unbekannt = [n for n in (module or []) if n not in REIHENFOLGE]
    if unbekannt:
        sys.exit('unbekannte Module: %s (erlaubt: %s)' % (unbekannt, REIHENFOLGE))
    erg = baue(ctx, lade_module(namen, ctx.log))
    weg, lose = nachbearbeitung(ctx)
    schreibe(ctx, out, info=dict(module=erg, ohne_halt=len(weg), schwebend=len(lose)))
    for z in ctx.log:
        print(z)
    print('Bloecke %d, Kollisionen %d, fertig %.0f s' % (len(ctx.W), len(ctx.kollisionen), time.time() - t0))
    return ctx


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    mods = None
    if '--module' in a:
        i = a.index('--module'); mods = a[i + 1].split(','); del a[i:i + 2]
    main(a[0], mods)
