#!/usr/bin/env python3
"""Erweitert karte_daten.json (Entwurfsrahmen 45 x 30) auf den Rahmen 55 x 40 (Endrahmen 60 x 40):
Rhun (Osten, Orocarni, Ostkueste) und Harad (Wueste, Savanne, Dschungel, Suedkueste) werden angehaengt.
Alle bisherigen Koordinaten bleiben gueltig. Liest die gesicherte v5-Fassung (karte_daten_v5.json) und schreibt karte_daten.json."""
import json, os, copy
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'karte_daten_v5.json'), encoding='utf-8'))
D['rahmen'] = {'breite': 55, 'hoehe': 40, 'hinweis': 'Entwurfsrahmen; Endrahmen 60 x 40 durch den Westmeer-Einschub (ozean).'}

import math, random
def wiggle(pts, amp, wl, seed, step=0.35):
    """Verdichtet eine Linie und verschiebt sie seitlich mit glattem Rauschen (Maander, Kuestenlinie). Endpunkte bleiben fest."""
    rs = random.Random(seed)
    P = []
    for a, b in zip(pts[:-1], pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / step))
        for k in range(n): P.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    P.append(tuple(pts[-1]))
    s = [0.0]
    for i in range(1, len(P)): s.append(s[-1] + math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]))
    ph = [rs.uniform(0, 6.28) for _ in range(3)]
    out = []
    for i, p in enumerate(P):
        a = P[max(0, i - 1)]; b = P[min(len(P) - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]; L = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / L, tx / L
        t = s[i]
        off = amp * (.6 * math.sin(t / wl * 6.283 + ph[0]) + .3 * math.sin(t / (wl * .43) * 6.283 + ph[1]) + .5 * math.sin(t / (wl * 2.3) * 6.283 + ph[2]))
        w = min(1.0, i / 3.0, (len(P) - 1 - i) / 3.0)
        out.append([round(p[0] + nx * off * w, 3), round(p[1] + ny * off * w, 3)])
    return out

# ---- Kueste: statt der geraden Schliessung (46,31)/(46,-1) laeuft die Kueste um Harad und Rhun herum
_tail = [[31.9, 33.0], [32.4, 35.0], [33.9, 36.9], [36.4, 38.1], [39.5, 38.9], [43.0, 38.6], [46.5, 39.1], [49.8, 38.8],
                           [52.2, 37.6], [53.6, 35.2], [54.0, 32.0], [53.4, 28.6], [53.9, 25.0], [53.5, 21.5], [54.0, 17.5], [53.4, 13.5],
                           [53.9, 9.5], [53.4, 5.5], [53.8, 1.5], [53.6, -1]]
_tail = wiggle([D['coast'][-1]] + _tail, 0.55, 2.6, 5, 0.5)[1:]
_tail = [[min(max(x, 31.2), 54.7), min(y, 39.5)] for x, y in _tail]
D['coast'] = D['coast'] + _tail

# ---- Gebiete (tints): Eis, Rhun, Harad nach Osten und Sueden verlaengern; neu: Savanne, Dschungel
for t in D['tints']:
    if t['n'] == 'ice':
        t['p'] = [[9.4, -1], [56, -1], [56, 2.4], [50, 2.9], [46, 2.2], [40, 2.8], [34, 2.1], [28, 2.9], [22, 2.1], [16, 2.8], [10, 2.5]]
    elif t['n'] == 'rhun':
        t['p'] = [[38.5, 8], [46, 4.2], [52, 3.6], [56, 3.6], [56, 21.0], [46, 21.0], [41.8, 19.8], [38.7, 17.2], [38.8, 12.5]]
    elif t['n'] == 'harad':
        t['p'] = [[31.6, 27.4], [36, 27], [40, 27.4], [46, 26.6], [56, 26.4], [56, 31.6], [50, 32.0], [40, 31.5], [32.6, 31.4], [31.8, 29.2], [31.5, 28.2]]
D['tints'] += [
    {'n': 'savanne', 'p': [[31.8, 31.0], [40, 31.2], [50, 31.6], [56, 31.4], [56, 36.2], [50, 36.4], [43, 35.6], [37, 35.0], [32.2, 35.3], [31.5, 33.0]], 'c': '#c8b866'},
    {'n': 'dschungel', 'p': [[32.0, 34.6], [37, 34.3], [43, 34.9], [50, 35.6], [56, 35.4], [56, 41], [31, 41], [31.2, 37.0]], 'c': '#2e6b3a'},
]

# ---- Fluesse (Entwurfskoordinaten)
_R = [
    {'n': 'Ostzufluss (Cuiviénen)', 'w': 0.05, 'p': [[49.8, 13.1], [48.2, 13.5], [46.4, 14.1], [44.8, 14.9], [43.3, 14.9], [42.2, 14.4]], 'from': 'Cuiviénen', 'to': 'Meer von Rhun'},
    {'n': 'Harnen', 'w': 0.06, 'p': [[52.6, 26.8], [49.5, 27.6], [46.0, 28.9], [42.0, 29.6], [38.8, 30.1], [35.8, 29.5], [33.2, 29.2], [31.7, 29.3]], 'from': None, 'to': None},
    {'n': 'Großer Strom des Südens', 'w': 0.08, 'p': [[52.8, 33.4], [50.0, 34.3], [46.5, 35.4], [43.0, 35.4], [39.5, 36.1], [36.8, 36.7], [34.9, 37.2]], 'from': None, 'to': None},
]
for r_ in _R:
    if r_['n'] != 'Ostzufluss (Cuiviénen)':
        r_['p'] = wiggle(r_['p'], 0.22, 2.6, __import__('zlib').crc32(r_['n'].encode()) % 1000, 0.4)
D['rivers'] += _R
D['lakes'] += [[49.4, 13.1, 0.4, 0.3]]

# ---- Gebirge (Reihenfolge = CH in hoehenmodell.py)
D['chains'] += [
    {'n': 'Orocarni', 'p': [[51.2, 3.8], [51.5, 7.0], [51.1, 10.0], [51.8, 13.5], [51.6, 17.0], [50.8, 20.2]]},
    {'n': 'Ered Harmal', 'p': [[48.5, 22.6], [50.2, 25.0], [51.8, 27.8], [53.0, 30.0]]},
    {'n': 'Berge des Südens', 'p': [[36.0, 34.5], [38.5, 35.6], [41.0, 34.6]]},
]

# ---- Waelder (Index 9, 10 -> Klasse 23 in biome.py)
D['forests'] += [{'p': [[46.6, 4.8], [49.6, 4.6], [50.2, 7.2], [47.8, 8.0]]}, {'p': [[40.8, 17.8], [43.4, 17.4], [44.0, 19.0], [41.4, 19.6]]}]

# ---- Gebiete mit Relief (areas)
for a in D['areas']:
    if a['n'] == 'Khand':
        a['p'] = [[43.8, 21.2], [48, 20.8], [52.0, 21.6], [52.8, 26.0], [48, 26.8], [43.8, 25.8]]
D['areas'] += [
    {'n': 'Rhûn-Hügelland', 'p': [[45.0, 5.2], [49.5, 5.0], [50.2, 8.4], [46.4, 9.0]], 'kind': 'huegel', 'amp': 18, 'c': '#c9bf8a', 'k': 0.35},
    {'n': 'Ostlinge-Steppe', 'p': [[44.8, 14.8], [49.0, 14.6], [50.0, 18.8], [45.2, 19.2]], 'kind': 'ebene', 'amp': 0.7, 'c': '#c9c58a', 'k': 0.3},
    {'n': 'Savannenhügel', 'p': [[39.0, 32.6], [44.4, 32.4], [44.6, 34.4], [39.4, 34.6]], 'kind': 'huegel', 'amp': 14, 'c': '#bfae62', 'k': 0.35},
]

# ---- Orte (n, x, y, t) mit Beschreibung fuer die Karte
NEU = [
    ('Rhûn-Lager', 47.5, 12.0, 2, 'Großes Lager der Ostlinge östlich des Meeres von Rhûn: Zelte, Wagen, Pferdeherden.'),
    ('Ostlinge-Zeltstadt', 49.2, 17.0, 2, 'Hauptlager der Ostlinge, Zeltstadt mit Versammlungsplatz und Wagenburg.'),
    ('Wagenfahrer-Lager', 45.6, 16.8, 3, 'Lager der Wagenfahrer, die immer wieder nach Gondor ziehen.'),
    ('Fischerlager am Meer von Rhûn', 43.4, 15.6, 3, 'Kleines Lager am Ostufer des Meeres von Rhûn.'),
    ('Cuiviénen', 49.4, 13.1, 3, 'Das Wasser des Erwachens, kleiner See am Fuß der Orocarni.'),
    ('Orocarni', 51.5, 9.0, 3, 'Die Roten Berge im fernen Osten.'),
    ('Khand-Festung', 48.4, 23.6, 2, 'Burg der Variags von Khand auf dem Hochland östlich von Mordor.'),
    ('Ered Harmal', 51.2, 26.4, 3, 'Gebirge zwischen Khand und Harad.'),
    ('Cobas', 33.0, 33.2, 2, 'Südlicher Hafen der Haradrim an der Westküste von Harad.'),
    ('Haradrim-Basar', 38.8, 31.1, 2, 'Handelsstadt der Haradrim am Rand der Wüste.'),
    ('Oasenstadt am Harnen', 45.2, 29.0, 2, 'Stadt an einer großen Oase am Harnen.'),
    ('Karawanenrast', 40.5, 28.9, 3, 'Rastplatz an der großen Karawanenstraße durch die Wüste.'),
    ('Mûmakil-Weidegründe', 44.5, 33.6, 3, 'Savanne, in der die Mûmakil in Herden ziehen.'),
    ('Pfahlstadt am Großen Strom', 45.6, 36.2, 2, 'Pfahlbaustadt der Dschungelvölker am Großen Strom des Südens.'),
    ('Dschungeldorf', 41.5, 37.0, 3, 'Dorf im Urwald von Fern-Harad.'),
    ('Dschungeltempel', 49.6, 37.4, 3, 'Verwitterte Tempelanlage tief im Dschungel.'),
    ('Südhafen', 38.8, 38.0, 3, 'Kleiner Hafen an der Südküste.'),
]
for n, x, y, t, _ in NEU:
    D['sites'].append({'n': n, 'x': x, 'y': y, 't': t})
D['sites_neu_beschreibung'] = {n: b for n, _, _, _, b in NEU}

# ---- Strassen
D['roads'] += [
    [[37.9, 14.9], [40.0, 16.5], [43.4, 15.6], [45.6, 16.8], [49.2, 17.0]],
    [[45.6, 16.8], [47.5, 12.0]],
    [[49.2, 17.0], [49.4, 13.1]],
    [[31.2, 28.5], [33.0, 28.9], [36.0, 29.8], [38.8, 31.1], [42.0, 30.4], [45.2, 29.0], [48.4, 25.4], [48.4, 23.6]],
    [[38.8, 31.1], [40.5, 28.9]],
    [[38.8, 31.1], [39.0, 34.0], [41.5, 37.0]],
    [[45.2, 29.0], [44.5, 33.6], [45.6, 36.2], [49.6, 37.4]],
    [[33.0, 33.2], [36.0, 32.2], [38.8, 31.1]],
]
json.dump(D, open(os.path.join(HERE, 'karte_daten.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=None)
print('ok', len(D['sites']), 'Orte,', len(D['rivers']), 'Fluesse,', len(D['chains']), 'Ketten')
