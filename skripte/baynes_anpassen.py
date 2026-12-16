#!/usr/bin/env python3
"""Passt karte_daten.json an die Baynes-Karte an (Stand 16.12.2026).

Eingabe:  karte_daten_vor_baynes.json (Stand vor der Anpassung, bleibt unveraendert)
Ausgabe:  karte_daten.json (ersetzt die Datei, die hoehenmodell.py und biome.py lesen)

Zwei Stufen:
 1. Lokale Korrekturen aus docs/abgleich_baynes_karte.md, Abschnitt 4 (Kueste, Fluesse, Seen, Gebirge, Waelder, Gebiete, Orte),
    in den bisherigen Koordinaten. Dazu die fehlenden Orte aus Abschnitt 3.3.
 2. Verzerrung aller Punkte mit baynes_warp.wp, sodass die Ankerorte (Minas Tirith, Edoras, ...) genau auf ihrer Baynes-Lage liegen.
Die Ankerorte selbst werden danach exakt auf ihre Baynes-Position gesetzt. Aman und Numenor bleiben unveraendert.
Reihenfolge von chains, areas, forests, lakes, tints bleibt erhalten, Neues kommt ans Ende (hoehenmodell.py und biome.py lesen nach Index).
"""
import copy, json, os, re
import numpy as np
from baynes_warp import wpl, ANKER_NEU

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'karte_daten_vor_baynes.json'), encoding='utf-8'))
O = copy.deepcopy(D)


def named(lst, n):
    return next(i for i, e in enumerate(lst) if e.get('n') == n)


def set_site(n, x, y, t=None):
    for s in D['sites']:
        if s['n'] == n:
            s['x'], s['y'] = x, y
            if t is not None:
                s['t'] = t
            return
    D['sites'].append({'n': n, 'x': x, 'y': y, 't': t if t is not None else 3})


def set_river(n, p, w=None, frm=None, to=None, neu=False):
    r = {'n': n, 'w': w, 'p': p, 'from': frm, 'to': to}
    if neu or all(e['n'] != n for e in D['rivers']):
        D['rivers'].append(r)
        return
    i = named(D['rivers'], n)
    r['w'] = r['w'] if w is not None else D['rivers'][i]['w']
    D['rivers'][i] = r


# ------------------------------------------------------------------ Stufe 1: lokale Korrekturen
# --- Kueste. Der Westen (Index 0 bis 25: Lindon bis Anfalas) wird nach der Verzerrung direkt in Baynes-Koordinaten gesetzt (siehe KUESTE_WEST).
c0 = D['coast']
assert c0[14] == [11.7, 15.3] and c0[24] == [25, 24.6] and c0[25] == [26.2, 26.1] and c0[26] == [27.8, 25.3], (c0[24], c0[25], c0[26])
coast = c0[26:]
# K7: Umbar-Foerde
i = coast.index([31, 27.8])
assert coast[i + 1] == [31.4, 29], coast[i + 1]
coast[i:i + 2] = [[31.0, 27.8], [30.6, 28.2], [31.2, 28.4], [30.7, 28.7], [31.4, 29.0]]
D['coast'] = coast
D['gulf'] = []

# --- Gebirge (Index wie in hoehenmodell.py: CH)
ch = D['chains']
ch[3] = {'p': [[27.8, 4.3], [30, 4.1], [32, 4.3], [34, 4.4], [35.6, 4.1], [37.6, 4.2]]}
ch[5] = {'p': [[39.6, 7.6], [41.0, 7.3], [42.6, 7.5], [44.2, 7.8]]}
ch[7] = {'p': [[23.4, 22], [25.4, 21.6], [27.2, 21.1], [29, 21.4], [31, 21.9], [32.4, 22.1]]}
ch[9] = {'p': [[34.9, 20.0], [37.0, 19.9], [39.5, 20.3], [41.6, 20.7], [44.0, 20.9], [46.4, 21.0]]}
ch[11] = {'p': [[19.1, 8.6], [19.3, 9.6], [19.6, 10.4]]}
ch[15] = {'p': [[46.4, 24.8], [45.4, 26.2], [42.2, 26.4]]}
D['chains'] += [{'n': 'Düsterwaldgebirge', 'p': [[31.0, 8.6], [32.2, 8.9], [33.5, 9.2]]},
                {'n': 'Sporn von Barad-dûr', 'p': [[39.5, 20.3], [39.4, 21.4], [39.4, 22.2]]}]

# --- Seen (Index wie in D['lakes'])
D['lakes'][0] = [14.1, 7.4, 0.3, 0.7]
D['lakes'][2] = [44.8, 14.8, 2.6, 1.5]
D['lakes'][3] = [43.3, 24.9, 1.8, 0.6]

# --- Fluesse
rv = D['rivers']
rv[named(rv, 'Anduin, Oberlauf')]['p'][0] = [28.0, 5.0]
set_river('Lhun', [[12.0, 4.5], [12.2, 7.0], [12.1, 8.6], [11.8, 9.8], [11.6, 10.4]])
set_river('Baranduin', [[14.15, 8.1], [14.4, 9.4], [14.8, 10.4], [14.95, 11.2], [15.2, 12.2], [16.0, 13.0], [16.9, 13.7], [17.2, 14.1], [16.6, 14.9], [15.6, 15.6], [14.6, 16.0], [14.0, 16.1]], frm='Evendim')
set_river('Withywindle', [[16.8, 12.5], [16.2, 12.5], [15.7, 12.55], [15.5, 12.5]])
# Hoarwell/Mitheithel/Glanduin/Gwathlo werden ersetzt
for n_ in ('Hoarwell', 'Mitheithel', 'Glanduin', 'Gwathlo'):
    rv.pop(named(rv, n_))
set_river('Hoarwell (Mitheithel)', [[22.6, 6.5], [22.3, 10], [22.5, 14], [22.55, 15.05]], 0.05)
set_river('Bruinen (Lautwasser)', [[24.5, 10.8], [23.3, 12], [22.5, 14]], 0.05)
set_river('Glanduin', [[25.9, 14.2], [25.5, 14.55], [24.4, 14.8], [23.4, 15.0], [22.55, 15.05]], 0.05)
set_river('Gwathlo', [[22.55, 15.05], [21.6, 15.1], [20.9, 15.4], [19.9, 16.2], [19.0, 17.2], [18.5, 18.4], [18.1, 19.5]], 0.07)
set_river('Isen', [[26.2, 19.3], [25.9, 20.2], [25.2, 20.4], [24.2, 20.8], [22.6, 21.0], [20.6, 21.2], [19.15, 21.3]])
set_river('Lefnui', [[21.9, 22.9], [22.2, 24.0], [22.4, 24.9]], 0.04)
set_river('Adorn', [[26.3, 21.0], [25.5, 21.1], [24.6, 20.87]], 0.04)
set_river('Limklar', [[28.7, 15.4], [29.3, 15.3], [29.95, 15.3]], 0.04)
set_river('Nimrodel', [[26.7, 14.4], [27.4, 14.3], [28.0, 13.9]], 0.03)
set_river('Waldfluss', [[30.2, 4.6], [30.0, 5.2], [30.4, 6.3], [31.6, 6.9], [32.6, 7.2], [33.5, 7.5], [34.3, 7.7], [34.6, 7.8]], 0.05, to='Esgaroth-See')
set_river('Verwunschener Fluss', [[31.6, 8.4], [31.4, 7.6], [31.5, 7.0]], 0.03)
set_river('Celduin', [[35.0, 8.6], [36.5, 9.8], [37.9, 10.9], [39.5, 11.6], [40.9, 12.2], [42.0, 13.0], [42.6, 13.7], [42.9, 13.9]], 0.06, frm='Esgaroth-See', to='Meer von Rhun')
set_river('Carnen', [[41.9, 7.8], [41.2, 10.1], [40.9, 12.2]], 0.05)
set_river('Eilend, Oberlauf', [[35.6, 6.95], [35.7, 7.35], [35.4, 7.5], [35.1, 7.3]], 0.04, to='Esgaroth-See')
set_river('Ostzufluss (Cuiviénen)', [[49.8, 13.1], [48.2, 13.5], [47.4, 14.0]], 0.05, frm='Cuiviénen', to='Meer von Rhun')
set_river('Ringló', [[29.4, 22.5], [29.6, 24.0], [28.9, 24.7], [28.1, 24.95], [27.7, 25.0]], 0.04)
set_river('Celos', [[31.4, 22.4], [31.5, 23.6], [31.47, 25.0]], 0.03)
set_river('Serni', [[31.0, 23.4], [30.9, 24.6], [30.7, 25.5]], 0.03)
set_river('Ciril', [[28.2, 22.6], [28.6, 23.5], [29.55, 23.9]], 0.03)

# --- Waelder (Index bleibt, Neues am Ende)
fo = D['forests']
fo[3] = {'p': [[15.6, 11.5], [16.6, 11.6], [16.8, 12.3], [16.0, 12.7], [15.6, 12.5]]}
fo[4] = {'p': [[17.6, 10.5], [18.4, 10.3], [18.5, 10.8], [17.7, 11.1]]}
fo.append({'p': [[28.7, 20.2], [29.3, 20.2], [29.3, 20.7], [28.7, 20.7]]})      # Firienwald (Index 11)

# --- Toenungen
tn = D['tints']
tn[named(tn, 'shire')]['p'] = [[12.8, 10.0], [15.2, 10.0], [15.4, 12.2], [16.6, 13.4], [17.0, 14.0], [15.6, 13.6], [12.9, 12.2]]
tn[named(tn, 'mordor')]['p'] = [[35.8, 19.9], [38, 19.6], [41.6, 20.2], [44.5, 20.4], [46.4, 20.8], [46.8, 23.0], [46.4, 25.0], [45.4, 26.4], [42.2, 26.6], [38.6, 26.9], [35.6, 26.6], [35.4, 24.4]]
tn[named(tn, 'marsh')]['p'] = [[33.2, 18.8], [34.6, 18.6], [35.2, 19.3], [35.0, 19.9], [33.6, 19.9]]
tn[named(tn, 'brown')]['p'] = [[31.8, 14.8], [33.9, 14.9], [34.0, 16.4], [32.2, 16.6]]
tn[named(tn, 'dagorlad')]['p'] = [[34.8, 17.8], [38.2, 17.8], [38.6, 19.4], [35.0, 19.6]]

# --- Gebiete (Index bleibt, Neues am Ende)
ar = D['areas']
def set_area(n, p, **kw):
    i = named(ar, n)
    ar[i]['p'] = p
    ar[i].update(kw)
set_area('Hollin', [[23.4, 13.6], [25.7, 13.6], [25.9, 15.2], [23.6, 15.4]])
set_area('Hügelgräber', [[16.5, 12.1], [17.6, 11.9], [17.9, 13.0], [16.9, 13.2]])
set_area('Schlimmheide', [[34.8, 4.6], [37.2, 4.6], [37.3, 5.6], [34.9, 5.7]])
set_area('Núrn', [[40.9, 23.6], [45.4, 23.7], [45.8, 25.8], [40.6, 25.6]])
set_area('Khand', [[46.9, 21.2], [48, 20.8], [52.0, 21.6], [52.8, 26.0], [48, 26.8], [46.6, 26.0]])
set_area('Ostlinge-Steppe', [[44.6, 16.4], [49.0, 15.6], [50.0, 18.8], [45.2, 19.2]])
NEU_A = [
    ('Wold', [[29.2, 15.9], [30.3, 15.8], [30.4, 17.0], [29.3, 17.2]], 'huegel', 8, '#bcd08a', 0.35),
    ('Westemnet', [[28.9, 18.0], [30.0, 17.8], [30.2, 19.4], [29.0, 19.4]], 'nur', 0, '#b6d684', 0.3),
    ('Ostemnet', [[30.3, 17.2], [31.4, 17.4], [31.6, 18.9], [30.4, 19.0]], 'nur', 0, '#b6d684', 0.3),
    ('Anórien', [[30.6, 20.4], [32.2, 20.3], [32.6, 21.8], [30.8, 21.6]], 'nur', 0, '#c3d884', 0.3),
    ('Druwaith Iaur', [[19.6, 21.6], [22.4, 21.3], [22.6, 22.6], [19.8, 23.2]], 'huegel', 18, '#a3a878', 0.4),
    ('Andrast', [[19.4, 23.4], [21.0, 23.2], [21.0, 25.2], [19.7, 25.4]], 'huegel', 22, '#a3a878', 0.4),
    ('Pinnath Gelin', [[24.6, 22.8], [26.4, 22.7], [26.6, 23.6], [24.8, 23.8]], 'huegel', 20, '#a9bd7c', 0.4),
    ('Lamedon', [[28.6, 22.3], [30.2, 22.3], [30.2, 23.2], [28.7, 23.3]], 'huegel', 12, '#b7d57e', 0.35),
    ('Belfalas', [[27.6, 24.2], [29.6, 24.3], [29.6, 25.3], [27.9, 25.2]], 'nur', 0, '#c9da8c', 0.3),
    ('Nordhöhen', [[16.2, 7.6], [18.0, 7.4], [18.2, 8.6], [16.4, 8.9]], 'huegel', 20, '#a9bd7c', 0.4),
    ('Südhöhen', [[17.8, 11.8], [19.2, 11.6], [19.3, 12.6], [17.9, 12.8]], 'huegel', 16, '#a9bd7c', 0.4),
    ('Abendrot-Hügel', [[13.3, 5.0], [15.0, 4.8], [15.1, 6.0], [13.4, 6.2]], 'huegel', 18, '#a9bd7c', 0.4),
]
for n, p, kind, amp, c, k in NEU_A:
    ar.append({'n': n, 'p': p, 'kind': kind, 'amp': amp, 'c': c, 'k': k})

# --- Strassen
ro = D['roads']
assert ro[1][0] == [17.8, 17.6] and ro[11][0] == [17.8, 17.6] and ro[12][0] == [37.9, 14.9] and ro[3][0] == [28.5, 9]
ro[1] = [[20.9, 15.4], [18.8, 13.6], [17.6, 12.2], [17.4, 11.4], [16.9, 8.6]]
ro[11] = [[20.9, 15.4], [22.4, 16.8], [23.8, 18.4], [25.2, 20.4], [26.4, 19.3]]
ro[3] = [[28.6, 8.9], [30.4, 7.9], [32.2, 7.6], [33.6, 7.4], [34.6, 7.8]]
ro[12] = [[41.8, 14.2], [42.9, 16.0], [45.6, 16.8], [49.2, 17.0]]
ro.append([[28.6, 9.3], [30.4, 9.5], [32.4, 9.7], [34.1, 9.9]])                      # Alte Waldstrasse
ro.append([[34.2, 22.8], [34.6, 24.5], [35.0, 26.0], [35.0, 26.6], [35.4, 27.5], [36.0, 29.8]])   # Harad-Strasse

# --- Orte: Korrekturen
for n, x, y, t in [('Kap Forochel', 12.6, 1.9, 3), ('Annúminas', 13.85, 8.05, 3), ('Fornost', 16.9, 8.6, 2), ('Tom Bombadils Haus', 16.6, 12.3, 3),
                   ('Hügelgräber', 17.1, 12.6, 3), ('Tharbad', 20.9, 15.4, 2), ('Eregion', 24.6, 14.7, 3), ('Furt des Bruinen', 23.9, 11.2, 3),
                   ('Thranduils Hallen', 33.6, 7.4, 2), ('Dorwinion', 41.8, 14.2, 3), ('Fischerlager am Meer von Rhûn', 42.9, 16.0, 3),
                   ('Dáins Hallen', 41.0, 7.6, 3), ('Schlimmheide', 36.0, 5.1, 3), ('Linhir', 30.6, 25.8, 3), ('Turmberge', 12.9, 11.6, 3),
                   ('Rabenberg', 35.95, 7.1, 3), ('Dol Guldur', 31.0, 13.6, 1), ('Rhosgobel', 29.6, 10.8, 3), ('Tolfalas', 30.0, 26.4, 3),
                   ('Argonath', 30.6, 16.5, 3), ('Umbar', 31.25, 28.5, 2)]:
    set_site(n, x, y, t)

# --- Orte: fehlende (Abschnitt 3.3 des Berichts)
md = open(os.path.join(HERE, '..', 'docs', 'abgleich_baynes_karte.md'), encoding='utf-8').read()
blk = md.split('### 3.3')[1].split('```json')[1].split('```')[0]
neu_sites = [json.loads(m) for m in re.findall(r'\{[^{}]*\}', blk)]
vorh = {s['n'] for s in D['sites']}
for s in neu_sites:
    if s['n'] not in vorh:
        D['sites'].append(s)
D['sites_neu_beschreibung'].update({
    'Lond Daer': 'Verfallener númenórischer Hafen an der Gwathlo-Mündung.',
    'Sarn-Furt': 'Steinfurt des Baranduin an der Südspitze des Auenlands, von Waldläufern bewacht.',
    'Schwanfleet': 'Sumpfland Nîn-in-Eilph am Zusammenfluss von Glanduin und Mitheithel.',
    'Framsburg': 'Hauptort der Éothéod an den Quellen des Anduin.',
    'Tumladen': 'Tal in Lossarnach zwischen Celos und Sirith.',
    'Edhellond': 'Alter Elbenhafen an der Mündung von Morthond und Ringló.',
    'Isenmündung': 'Befestigte Schlucht Carach Angren am Südausgang von Udûn.',
    'Wrack von Arveduis Schiff': 'Easter Egg: Wrack in der Eisbucht von Forochel.'})

# ------------------------------------------------------------------ Stufe 2: Verzerrung
def warp_pts(p):
    return [[round(float(x), 3), round(float(y), 3)] for x, y in wpl(p)]

AMAN_ORTE = {'Taniquetil', 'Valmar', 'Tirion', 'Alqualondë', 'Avallónë', 'Armenelos', 'Meneltarma', 'Rómenna', 'Andúnië'}
D['coast'] = warp_pts(D['coast'])
for t in D['tints']:
    if t['n'] in ('ice', 'rhun', 'harad', 'savanne', 'dschungel'):
        continue                                          # Rahmenpolygone, reichen ueber den Kartenrand hinaus
    t['p'] = warp_pts(t['p'])
for k in ('forests', 'chains', 'areas'):
    for j, e in enumerate(D[k]):
        if k == 'chains' and j == 14:
            continue                                      # Taniquetil-Kette in Aman bleibt
        e['p'] = warp_pts(e['p'])
for e in D['rivers']:
    e['p'] = warp_pts(e['p'])
D['roads'] = [warp_pts(r) for r in D['roads']]
for l in D['lakes']:
    l[0], l[1] = [round(float(v), 3) for v in wpl([[l[0], l[1]]])[0]]
for s in D['sites']:
    if s['n'] in AMAN_ORTE:
        continue
    s['x'], s['y'] = [round(float(v), 3) for v in wpl([[s['x'], s['y']]])[0]]
    if s['n'] in ANKER_NEU:
        s['x'], s['y'] = ANKER_NEU[s['n']]
# Rahmenpolygone: nur die Punkte innerhalb des Rahmens verzerren (Randpunkte bei x oder y am Rand bleiben)
for t in D['tints']:
    if t['n'] in ('ice', 'rhun', 'harad', 'savanne', 'dschungel'):
        out = []
        for x, y in t['p']:
            if x >= 55.5 or y >= 40.5 or y <= -0.5:
                out.append([x, y])
            else:
                nx, ny = wpl([[x, y]])[0]
                out.append([round(float(nx), 3), round(float(ny), 3)])
        t['p'] = out

# ------------------------------------------------------------------ Stufe 3: Westen direkt nach der Baynes-Karte (affine Lage, abgelesen im entzerrten Bild)
# Lindon, Forochel, Golf von Lhun, Minhiriath, Eryn Vorn, Enedwaith bis Andrast. Hier gibt es keine Anker, die Verzerrung waere eine Extrapolation.
KUESTE_WEST = [[17.8, -1], [17.7, 0.6], [16.9, 1.8], [16.5, 2.8], [17.0, 3.4], [15.6, 3.6], [13.6, 3.7], [13.5, 4.2], [14.4, 4.4], [14.6, 4.9], [13.2, 5.0],
               [12.1, 4.8], [12.1, 4.3], [12.4, 3.9], [11.6, 3.3], [10.6, 3.3], [9.6, 3.7], [8.4, 4.2], [7.2, 4.8], [6.2, 5.4], [5.4, 6.3], [5.0, 7.3],
               [4.4, 8.3], [4.0, 9.2], [4.4, 10.1], [5.3, 10.7], [5.2, 11.6], [5.8, 12.6], [6.6, 13.7], [7.7, 14.4], [9.0, 15.1], [10.4, 15.3],
               [11.8, 15.2], [13.2, 15.3], [13.4, 16.2], [13.3, 17.2], [13.9, 18.0], [15.0, 18.8], [16.2, 18.7], [17.1, 18.6], [17.3, 19.6],
               [17.4, 20.6], [17.7, 21.5], [18.0, 22.4], [18.5, 23.3], [18.4, 24.2], [17.6, 25.0], [16.6, 25.7], [16.9, 26.2], [18.3, 25.7],
               [19.5, 25.0], [20.2, 24.5], [21.5, 24.3], [23.0, 24.2], [24.5, 24.3], [26.0, 24.6]]
D['coast'] = KUESTE_WEST + D['coast']
D['gulf'] = [[5.0, 10.4], [7.0, 10.5], [8.6, 10.45], [9.8, 10.5], [10.8, 10.75], [10.95, 11.2], [9.8, 11.4], [8.2, 11.4], [6.8, 11.6], [5.0, 11.6]]
D['chains'][0] = {'p': [[10.4, 4.1], [9.2, 4.7], [8.2, 5.9], [7.9, 7.4], [8.3, 9.0], [8.7, 10.4]]}
D['chains'][1] = {'p': [[11.3, 12.2], [10.6, 13.0], [9.9, 13.8], [9.9, 14.5]]}
D['chains'][7]['p'] = [[18.5, 23.3], [19.8, 22.4], [21.5, 21.8]] + D['chains'][7]['p']
D['forests'][7] = {'p': [[13.7, 16.0], [14.4, 16.4], [14.7, 17.2], [14.3, 17.9], [13.8, 17.3]]}


def river_end(n, pts, tail=True):
    """Ersetzt die letzten Punkte eines Flusses (Muendung an der neuen Kueste)."""
    r = D['rivers'][named(D['rivers'], n)]
    r['p'] = r['p'][:-len(pts)] + pts if tail else pts + r['p'][len(pts):]


D['rivers'][named(D['rivers'], 'Baranduin')]['p'] = D['rivers'][named(D['rivers'], 'Baranduin')]['p'][:-3] + [[14.2, 13.8], [13.5, 14.6], [13.3, 15.25]]
D['rivers'][named(D['rivers'], 'Gwathlo')]['p'] = [[22.3, 14.3], [21.4, 14.2], [20.55, 14.3], [19.6, 14.9], [18.6, 16.0], [17.8, 17.2], [17.2, 18.5]]
D['rivers'][named(D['rivers'], 'Isen')]['p'] = D['rivers'][named(D['rivers'], 'Isen')]['p'][:-2] + [[18.6, 20.1], [17.4, 20.4]]
D['rivers'][named(D['rivers'], 'Lefnui')]['p'] = [[18.8, 22.4], [18.2, 23.3], [18.4, 24.1]]
for n, pts in (('Andrast', [[16.8, 24.9], [18.4, 24.2], [18.6, 25.4], [17.2, 26.0]]), ('Druwaith Iaur', [[17.6, 20.8], [20.6, 20.7], [20.8, 22.4], [17.9, 22.6]]),
               ('Pinnath Gelin', [[22.2, 22.4], [24.8, 22.3], [25.0, 23.6], [22.4, 23.6]]), ('Anfalas', [[21.8, 23.6], [25.5, 23.8], [26.5, 24.4], [22.0, 24.5]])):
    D['areas'][named(D['areas'], n)]['p'] = pts
for n, x, y in (('Lond Daer', 17.3, 18.8), ('Kap Andrast', 17.0, 26.0), ('Kap Forochel', 12.1, 4.3), ('Turmberge', 12.9, 11.6)):
    for s in D['sites']:
        if s['n'] == n:
            s['x'], s['y'] = x, y

# ------------------------------------------------------------------ Stufe 4: Endrahmen 60 x 40 (Westmeer-Einschub eingerechnet)
# Alle Koordinaten ausser Aman/Numenor gelten ab jetzt im fertigen Raster (x + 5,0). hoehenmodell.py fuegt kein Meer mehr ein.
def sh(p):
    return [[round(x + 5.0, 3), y] for x, y in p]

D['coast'] = sh(D['coast'])
D['gulf'] = sh(D['gulf'])
for t in D['tints']:
    t['p'] = sh(t['p'])
for k in ('forests', 'areas'):
    for e in D[k]:
        e['p'] = sh(e['p'])
for j, e in enumerate(D['chains']):
    if j != 14:
        e['p'] = sh(e['p'])
for e in D['rivers']:
    e['p'] = sh(e['p'])
D['roads'] = [sh(r) for r in D['roads']]
for l in D['lakes']:
    l[0] = round(l[0] + 5.0, 3)
for s in D['sites']:
    if s['n'] not in AMAN_ORTE:
        s['x'] = round(s['x'] + 5.0, 3)
D['rahmen'] = {'breite': 60, 'hoehe': 40, 'hinweis': 'Endrahmen 60 x 40. Seit dem 16.12.2026 stehen alle Koordinaten ausser Aman und Numenor im fertigen Raster (kein Einschub mehr). Angepasst an die Baynes-Karte (baynes_anpassen.py, baynes_warp.py).'}
D['ozean'] = {'einschub_ab_x': 8.55, 'einschub_breite': 0.0, 'hinweis': 'Der Westmeer-Einschub ist in die Koordinaten eingerechnet (alles ausser Aman und Numenor um +5,0 verschoben).'}
json.dump(D, open(os.path.join(HERE, 'karte_daten.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=None)
print('ok:', len(D['sites']), 'Orte,', len(D['rivers']), 'Fluesse,', len(D['chains']), 'Ketten,', len(D['areas']), 'Gebiete,', len(D['forests']), 'Waelder')
