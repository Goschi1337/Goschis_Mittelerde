#!/usr/bin/env python3
"""Schreibt die Kartendaten aus karte_daten.json in karte/mittelerde-karte.html (Endrahmen 60 x 40, seit der Baynes-Anpassung 16.12.2026).

Ersetzt die Datenbloecke coast, gulf, tints, forests, rivers, lakes, chains, roads, sites. Die Gestaltung (Farben und Baumzahl der Waelder,
Dichte der Gebirgsketten, Beschriftungsversatz und Notiz der Orte) bleibt aus dem bisherigen HTML erhalten und wird nach Index bzw. Namen uebernommen.
Die Beschriftungen (labels) stehen in karte_labels.json (Endrahmen) und werden hier ebenfalls eingesetzt.
Aufruf: py karte_html.py
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(HERE, '..', 'karte', 'mittelerde-karte.html')
D = json.load(open(os.path.join(HERE, 'karte_daten.json'), encoding='utf-8'))
LAB = json.load(open(os.path.join(HERE, 'karte_labels.json'), encoding='utf-8'))
s = open(HTML, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
s = s.replace('\r\n', '\n')


def num(v):
    t = ('%.3f' % v).rstrip('0').rstrip('.')
    return t if t not in ('-0', '') else '0'


def pts(p):
    return '[' + ','.join('[%s,%s]' % (num(x), num(y)) for x, y in p) + ']'


def block(name, text):
    """Ersetzt 'var NAME=...;' (ein- oder mehrzeilig bis zum ersten ';' am Zeilenende)."""
    global s
    m = re.search(r'var %s=.*?;\n' % name, s, re.S)
    assert m, name
    s = s[:m.start()] + text + '\n' + s[m.end():]


def alt(name):
    m = re.search(r'var %s=.*?;\n' % name, s, re.S)
    return m.group(0)


# ---- Stil aus dem bisherigen HTML
wald_stil = [(c, t, int(n)) for c, t, n in re.findall(r"c:'(#[0-9a-f]+)',t:'(#[0-9a-f]+)',n:(\d+)", alt('forests'))]
kette_stil = [(float(a), float(b)) for a, b in re.findall(r'st:([\d.]+),s:([\d.]+)', alt('chains'))]
sites_alt = {}
for m in re.finditer(r"^ \[(\"[^\"]*\"|'[^']*'),([-\d.]+),([-\d.]+),(\d),('(?:[^'\\]|\\.)*'|\"[^\"]*\")((?:,[^\]]*)?)\],?$", alt('sites'), re.M):
    sites_alt[m.group(1)[1:-1]] = (m.group(5), m.group(6))

block('coast', 'var coast=' + pts(D['coast']) + ';')
block('gulf', 'var gulf=' + pts(D['gulf']) + ';')

# ---- Toenungen: Rahmenflaechen, dann Gebiete, dann Mordor
flach = {'ice', 'rhun', 'harad', 'savanne', 'dschungel'}
reihe = ['ice', 'rhun', 'harad', 'savanne', 'dschungel', 'shire', 'rohan', 'gondor', 'brown', 'marsh', 'dagorlad']
tl = []
byn = {t['n']: t for t in D['tints']}
for n in reihe:
    t = byn[n]
    tl.append(" {n:'%s',p:%s,c:'%s'%s}" % (n, pts(t['p']), t['c'], ',s:1' if n in flach else ''))
for a in D['areas']:
    tl.append(" {n:%s,p:%s,c:'%s'}" % (json.dumps(a['n'].lower(), ensure_ascii=False), pts(a['p']), a['c']))
for n in ('mordor', 'gorgoroth'):
    t = byn[n]
    tl.append(" {n:'%s',p:%s,c:'%s'}" % (n, pts(t['p']), t['c']))
block('tints', 'var tints=[\n' + ',\n'.join(tl) + '\n];')

fl = []
for i, f in enumerate(D['forests']):
    c, t, n = wald_stil[i] if i < len(wald_stil) else ('#4f8a4a', '#386a38', 16)
    fl.append(" {p:%s,c:'%s',t:'%s',n:%d}" % (pts(f['p']), c, t, n))
block('forests', 'var forests=[\n' + ',\n'.join(fl) + '\n];')
block('rivers', 'var rivers=[\n' + ',\n'.join(' {w:%s,p:%s}' % (num(r['w'] or 0.04), pts(r['p'])) for r in D['rivers']) + '\n];')
block('lakes', 'var lakes=[' + ','.join('[%s,%s,%s,%s]' % tuple(num(v) for v in l) for l in D['lakes']) + '];')
cl = []
for i, c in enumerate(D['chains']):
    st, sz = kette_stil[i] if i < len(kette_stil) else (0.34, 0.2)
    cl.append(' {p:%s,st:%s,s:%s}' % (pts(c['p']), num(st), num(sz)))
block('chains', 'var chains=[\n' + ',\n'.join(cl) + '\n];')
block('roads', 'var roads=[\n' + ',\n'.join(' ' + pts(r) for r in D['roads']) + '\n];')

# ---- Orte
S = []
neu = D.get('sites_neu_beschreibung', {})
for st in D['sites']:
    n = st['n']
    if n in sites_alt:
        note, rest = sites_alt[n]
    else:
        note, rest = json.dumps(neu.get(n, 'Landmarke nach der Baynes-Karte.' if st['t'] == 3 else 'Ort nach der Baynes-Karte.'), ensure_ascii=False), ',.2,.45,\'start\',1' if st['t'] == 3 else ',.2,.45,\'start\''
    S.append(" [%s,%s,%s,%d,%s%s]" % (json.dumps(n, ensure_ascii=False), num(st['x']), num(st['y']), st['t'], note, rest))
m = re.search(r"var S3=.*?;\n", s)
block('sites', 'var sites=[\n' + ',\n'.join(S) + '\n];')

# ---- Beschriftungen
lab = ' ' + ','.join('[%s,%s,%s,%s,%s]' % (json.dumps(a, ensure_ascii=False), num(b), num(c), num(d), json.dumps(e)) for a, b, c, d, e in LAB)
m = re.search(r'var labels=\[[^\n]*\n.*?\n\];\n', s, re.S)
assert m, 'labels'
s = s[:m.start()] + 'var labels=[ // Text, x, y, Groesse, Stil\n' + lab + '\n];\n' + s[m.end():]

# ---- Kein Westmeer-Einschub mehr im Skript, Orte mit fester Lage
s = re.sub(r'var XI=8\.55,XW=5\.0;', 'var XI=8.55,XW=0.0;                    // Einschub ist seit der Baynes-Anpassung in den Daten enthalten', s)
s = s.replace("labels.forEach(function(l){if(l[0]!=='NÚMENOR')l[1]=sx(l[1]);});", '')
site = {st['n']: st for st in D['sites']}
sk = site['Schicksalsberg']
s = s.replace('<circle cx="42.6" cy="23.3" r=".9"', '<circle cx="%s" cy="%s" r=".9"' % (num(sk['x']), num(sk['y'])))
s = s.replace('all.push({x:42.6,y:23.3,s:.62});', 'all.push({x:%s,y:%s,s:.62});' % (num(sk['x']), num(sk['y'])))
tf = site['Tolfalas']
s = re.sub(r'<ellipse cx="35\.3" cy="27\.2" rx="\.5" ry="\.32"', '<ellipse cx="%s" cy="%s" rx=".5" ry=".32"' % (num(tf['x']), num(tf['y'])), s)
s = s.replace('<ellipse cx="13.9" cy="5.6" rx=".3" ry=".22"', '<ellipse cx="8.9" cy="5.6" rx=".3" ry=".22"')
# Gebiete bleiben auf das Land beschnitten (die Rahmenflaechen reichen ueber den Kartenrand)
if 'id="landclip"' not in s:
    s = s.replace("gTerr.innerHTML=t;", "gTerr.innerHTML='<clipPath id=\"landclip\"><path d=\"'+landPath+'\"/></clipPath><g clip-path=\"url(#landclip)\">'+t+'</g>';")
open(HTML, 'w', encoding='utf-8', newline='').write(s.replace('\n', nl))
print('ok:', len(D['sites']), 'Orte', len(D['rivers']), 'Fluesse', len(tl), 'Toenungen')
