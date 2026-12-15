"""Siedlungen fuer Rhun, die Savanne, die Wueste und den Dschungel (Erweiterung vom 15.12.2026).

Gebaut wie die Doerfer in kat_siedlung.py mit der Klasse Dorf: unregelmaessige Grenze, geschwungene Wege, Gebaeude zum Weg gedreht.
Die Einzelbauten kommen aus kat_tropen_steppe.py (dieses Modul wird danach geladen).
"""
import math

from katalog import elem, rnd, uni, wahl, platziere, baum_vox
from kat_siedlung import Dorf, _mit_bewuchs, _BEW
from katalog import KAT as _KAT

_BEW.update({
    'Ostlinge-Lager': dict(dichte=.5, pal='steppe'), 'Savannenkraal': dict(dichte=.55, pal='savanne'),
    'Dschungeldorf': dict(dichte=.75, pal='dschungel'), 'Haradrim-Wuestenstadt': dict(dichte=.25, pal='karg'),
})


@elem('Siedlungen', 'Ostlinge-Lager (Jurten und Wagenburg)', 3, 'Rundzelte um eine Feuerstelle, Wagenring, Pferdekoppeln, Standarten')
def ostlingelager(v, i):
    d = Dorf(v, 32, 26)
    d.platz(0, 0, 6, ('coarse_dirt', 'dirt_path', 'gravel', 'coarse_dirt'))
    v.set(0, 0, 0, 'campfire[lit=true,signal_fire=false]')
    for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)): v.set(dx, dy, 0, 'spruce_log[axis=x]' if dx else 'spruce_log[axis=z]')
    platziere(v, 'Standarte der Ostlinge', i, 0, -4, 0); d.sperre(0, -4, 2)
    d.strasse([(0, 26), (3, 16), (-2, 8), (0, 2)], 3, ('dirt_path', 'coarse_dirt', 'gravel'))
    n = 0
    for k in range(40):
        if n >= 6 + i: break
        if d.suche('Ostlinge-Jurte', (k + i) % 5, 0, 0, 11, 24, ziel=(0, 0), n=10): n += 1
    # Wagenring am Rand
    for k in range(18):
        a = k / 18 * 6.283 + uni(v, -.1, .1)
        r = d.rand(a) * .98
        x, y = math.cos(a) * d.rx * r, math.sin(a) * d.ry * r
        if abs(x) < 5 and y > 0: continue                                      # Zugang
        tang = abs(math.sin(a)) < .7                                           # Wagen laengs der Tangente
        if d.frei_kreis(x, y, 4):
            platziere(v, 'Ostlinge-Planwagen', (k + i) % 5, round(x), round(y), 0 if tang else 1)
            d.sperre(x, y, 4.2)
    for k in range(2 + i % 2):
        d.suche('Pferdekoppel (Rundpferch)', k + i, 0, 0, 14, 24, ziel=(0, 0), n=25)
    for k in range(2): d.suche('Standarte der Ostlinge', k + i, 0, 0, 8, 22, ziel=(0, 0), n=15)
    d.suche('Ziehbrunnen mit Schwengel', i, 0, 0, 5, 16, ziel=(0, 0), n=20)
    d.baeume(rnd(v, 1, 3), ('birch', 'oak'))


@elem('Siedlungen', 'Savannenkraal (Rundhuetten mit Dornenhecke)', 3, 'Rundhuetten um ein Viehgehege, Dornenhecke, Ziehbrunnen, Termitenhuegel und Schirmakazien')
def savannenkraal(v, i):
    d = Dorf(v, 30, 26)
    d.platz(0, 0, 8.5, ('coarse_dirt', 'dirt_path', 'coarse_dirt', 'gravel'))
    platziere(v, 'Pferdekoppel (Rundpferch)', i, 0, 0, 0)
    d.sperre(0, 0, 10)
    K = d.strasse([(0, 30), (-2, 20), (1, 12)], 3, ('dirt_path', 'coarse_dirt', 'dirt_path'))
    n = 0
    for k in range(60):
        if n >= 8 + i: break
        if d.suche('Savannen-Rundhuette', (k + i) % 5, 0, 0, 13, 22, ziel=(0, 0), n=10): n += 1
    d.suche('Ziehbrunnen mit Schwengel', i, 0, 0, 12, 20, ziel=(0, 0), n=25)
    for k in range(2): d.suche('Termitenhuegel', k + i, 0, 0, 14, 28, n=15)
    d.grenze('dorn', hoehe=3)
    d.baeume(rnd(v, 3, 5), ('acacia', 'acacia', 'baobab'), aussen=True)


@elem('Siedlungen', 'Dschungeldorf auf Stelzen', 3, 'Stelzenhaeuser, verbunden durch Bohlenstege, zentrale Plattform, Banyan und Bambus')
def dschungeldorf(v, i):
    d = Dorf(v, 30, 26)
    HZ = 3
    # Zentrale Plattform
    zent = (0, 0)
    for x in range(-6, 7):
        for y in range(-6, 7):
            if math.hypot(x, y) <= 6.2:
                v.set(x, y, HZ, 'bamboo_planks' if (x + y) % 5 else 'bamboo_mosaic')
    for (x, y) in ((-5, -3), (5, -3), (-5, 3), (5, 3), (0, -6), (0, 6), (-3, 5), (3, 5), (-3, -5), (3, -5)):
        for z in range(-1, HZ): v.set(x, y, z, 'jungle_log[axis=y]')
    for k in range(40):
        a = k / 40 * 6.283
        x, y = round(math.cos(a) * 6.2), round(math.sin(a) * 6.2)
        if abs(x) <= 1 and y > 0: continue
        v.set(x, y, HZ + 1, 'bamboo_fence')
    v.set(0, 0, HZ + 1, 'campfire[lit=true,signal_fire=false]'); v.set(0, 0, HZ, 'stone')
    for dx, dy in ((2, 1), (-2, -1), (1, -2)): v.set(dx, dy, HZ + 1, 'hay_block[axis=y]')
    for z in range(0, HZ + 1): v.set(0, 7, z, 'ladder[facing=south]')
    d.sperre(0, 0, 8)
    pos = []
    for k in range(60):
        if len(pos) >= 7 + i: break
        a = uni(v, 0, 6.28); r = uni(v, 13, 22)
        x, y = math.cos(a) * r, math.sin(a) * r * .9
        if not d.innen(x, y, .9) or not d.frei_kreis(x, y, 5.5): continue
        if any(math.hypot(x - p[0], y - p[1]) < 11 for p in pos): continue
        if d.haus('Dschungel-Stelzenhaus', (k + i) % 5, x, y, ziel=zent, reserve=1):
            pos.append((round(x), round(y)))

    # Bohlenstege von jedem Haus zur Mitte: erst in x, dann in y, auf Hoehe des Hausbodens, mit Gelaender und Stuetzen
    def steg(p0, p1):
        pts = []
        x, y = p0
        sx = 1 if p1[0] > x else -1
        while x != p1[0]: x += sx; pts.append((x, y))
        sy = 1 if p1[1] > y else -1
        while y != p1[1]: y += sy; pts.append((x, y))
        for k, (x, y) in enumerate(pts):
            if math.hypot(x - p0[0], y - p0[1]) < 3.7 or math.hypot(x, y) < 6.5: continue
            if (x, y, HZ) in v.b: continue
            v.set(x, y, HZ, 'bamboo_planks')
            d.sperre(x, y, 1.5)
            if k % 4 == 0:
                for z in range(-1, HZ): v.put(x, y, z, 'jungle_log[axis=y]')
        for (x, y) in pts:
            if math.hypot(x - p0[0], y - p0[1]) < 3.7 or math.hypot(x, y) < 6.5: continue
            if v.b.get((x, y, HZ)) != 'bamboo_planks': continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if (q[0], q[1], HZ) not in v.b and (q[0], q[1], HZ + 1) not in v.b and v.r.random() < .9:
                    v.set(q[0], q[1], HZ + 1, 'bamboo_fence')
    for p in pos: steg(p, (0, 0))
    d.baeume(rnd(v, 6, 9), ('jungle', 'banyan', 'bamboo', 'palm'), rmin=.3, aussen=True)
    d.baeume(rnd(v, 3, 5), ('bamboo',), rmin=.3, aussen=True)


@elem('Siedlungen', 'Haradrim-Wuestenstadt (Lehmziegel und Basar)', 2, 'Mauerring aus Lehm, Turmhaeuser, Basarplatz mit Staenden, Ziehbrunnen, Palmen')
def wuestenstadt(v, i):
    d = Dorf(v, 38, 30)
    # Hauptstrasse und Platz
    d.platz(0, 0, 9.5, ('sandstone', 'cut_sandstone', 'smooth_sandstone', 'sand', 'sandstone'))
    K = d.strasse([(-40, 2), (-22, -2), (-8, 0), (8, 0), (24, 3), (40, 0)], 4, ('sandstone', 'smooth_sandstone', 'sand', 'dirt_path'))
    K2 = d.strasse([(0, 31), (-2, 20), (0, 9)], 3, ('sandstone', 'sand', 'dirt_path'))
    platziere(v, 'Ziehbrunnen mit Schwengel', i, 0, 0, 0); d.sperre(0, 0, 5)
    n = 0
    for k in range(10):
        a = k / 10 * 6.283 + uni(v, -.15, .15); r = 8.2
        x, y = math.cos(a) * r, math.sin(a) * r
        if d.frei_kreis(x, y, 3.2):
            platziere(v, 'Basarstand', (k + i) % 6, round(x), round(y), 0 if y < 0 else 2 if abs(y) > abs(x) else 1 if x < 0 else 3)
            d.sperre(x, y, 3.5); n += 1
    d.haeuser_am_weg(K, [('Haradrim-Turmhaus (Lehmziegel)', 0), ('Haradrim-Turmhaus (Lehmziegel)', 1), ('Haradrim-Turmhaus (Lehmziegel)', 2), ('Haradrim-Turmhaus (Lehmziegel)', 3)], 10, abstand=(7, 10), schritt=5)
    d.haeuser_am_weg(K2, [('Haradrim-Turmhaus (Lehmziegel)', 1), ('Haradrim-Turmhaus (Lehmziegel)', 3), ('Haradrim-Zelt', 0), ('Haradrim-Zelt', 1)], 4, abstand=(6, 9), schritt=5)
    for k in range(4): d.suche('Haradrim-Zelt', k + i, 0, 0, 20, 33, ziel=(0, 0), n=20)
    d.grenze('lehmmauer', hoehe=4)
    for k in range(10):
        a = uni(v, 0, 6.28); r = uni(v, .35, 1.0)
        x, y = math.cos(a) * d.rx * r, math.sin(a) * d.ry * r
        if d.innen(x, y, .95) and d.frei_kreis(x, y, 3):
            v.einfuegen(baum_vox('palm', rnd(v, 0, 15)), round(x), round(y), 0); d.sperre(x, y, 2)


for _e in _KAT:
    if _e['kat'] == 'Siedlungen' and not _e.get('_bew') and _e['f'].__module__ == __name__:
        _mit_bewuchs(_e); _e['_bew'] = True
