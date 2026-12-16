#!/usr/bin/env python3
"""Abnahmepruefung einer fertigen Welt: liest region/*.mca zurueck und zaehlt jede bekannte Fehlerart.

    python pruefe_welt.py WELTORDNER          Ausgabe je Pruefung, Rueckgabewert 1 bei Fehlern

welt_anlegen.py ruft diese Pruefung bei jeder neuen Welt auf. Jeder neue Fehler aus einer Spielpruefung bekommt hier eine eigene Pruefung.
Nicht pruefbar (bleibt Sichtpruefung): Aussehen, Blockvariation, eckige Formen, gerade Wege, Treppenrichtung, fehlende Gebaeudearten.
"""
import glob, io, json, os, re, struct, sys, zlib
import numpy as np
from scipy import ndimage as ndi


def _nbt(f):
    def rd(t):
        if t in (1, 2, 3, 4, 5, 6):
            c = '>' + 'bhiqfd'[t - 1]; return struct.unpack(c, f.read(struct.calcsize(c)))[0]
        if t == 7: return f.read(rd(3))
        if t == 8: return f.read(struct.unpack('>H', f.read(2))[0]).decode()
        if t == 9:
            s = f.read(1)[0]; return [rd(s) for _ in range(rd(3))]
        if t == 10:
            d = {}
            while True:
                s = f.read(1)[0]
                if s == 0: return d
                k = rd(8); d[k] = rd(s)
        if t == 11: n = rd(3); return np.frombuffer(f.read(4 * n), '>i4')
        if t == 12: n = rd(3); return np.frombuffer(f.read(8 * n), '>i8')
        raise ValueError(t)
    t = f.read(1)[0]; rd(8); return rd(t)


def lade(welt):
    """-> V[y+64, z, x] (Index in states), states [(name, {eigenschaften})], Ursprung (x, z), Blockentity-Positionen."""
    files = sorted(glob.glob(os.path.join(welt, 'region', 'r.*.mca')))
    if not files: sys.exit('Keine Regionsdateien in ' + welt)
    rr = [tuple(map(int, re.search(r'r\.(-?\d+)\.(-?\d+)\.mca', p).groups())) for p in files]
    x0 = min(a for a, _ in rr) * 512; z0 = min(b for _, b in rr) * 512
    nx = (max(a for a, _ in rr) + 1) * 512 - x0; nz = (max(b for _, b in rr) + 1) * 512 - z0
    V = np.zeros((384, nz, nx), np.int16); states = [('air', {})]; ix = {('air', ()): 0}; be = {}; da = np.zeros((nz, nx), bool)
    for p in files:
        d = open(p, 'rb').read()
        for i in range(1024):
            off = int.from_bytes(d[i * 4:i * 4 + 3], 'big') * 4096
            if not off: continue
            n = int.from_bytes(d[off:off + 4], 'big')
            c = _nbt(io.BytesIO(zlib.decompress(d[off + 5:off + 4 + n])))
            x = c['xPos'] * 16 - x0; z = c['zPos'] * 16 - z0
            da[z:z + 16, x:x + 16] = True
            for e in c.get('block_entities', []): be[(e['x'], e['y'], e['z'])] = e.get('id', '')
            for s in c['sections']:
                bs = s.get('block_states')
                if not bs: continue
                pal = []
                for e in bs['palette']:
                    name = e['Name'].split(':')[-1]; pr = e.get('Properties', {})
                    k = (name, tuple(sorted(pr.items())))
                    if k not in ix: ix[k] = len(states); states.append((name, pr))
                    pal.append(ix[k])
                pal = np.array(pal, np.int16)
                if 'data' not in bs: a = np.full(4096, pal[0])
                else:
                    b = max(4, (len(pal) - 1).bit_length()); per = 64 // b
                    L = bs['data'].astype(np.uint64)
                    a = pal[((L[:, None] >> (np.arange(per, dtype=np.uint64) * np.uint64(b))) & np.uint64((1 << b) - 1)).ravel()[:4096].astype(int)]
                y = s['Y'] * 16 + 64
                V[y:y + 16, z:z + 16, x:x + 16] = a.reshape(16, 16, 16)
    return V, states, (x0, z0), be, da


def schiebe(a, dz, dx):
    """wie np.roll, aber ohne Umbruch am Rand (frei werdende Zellen sind 0/False)."""
    r = np.roll(a, (dz, dx), (-2, -1))
    if dz == 1: r[..., 0, :] = 0
    if dz == -1: r[..., -1, :] = 0
    if dx == 1: r[..., :, 0] = 0
    if dx == -1: r[..., :, -1] = 0
    return r


PFLANZEN = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet',
            'red_tulip', 'pink_tulip', 'allium', 'lily_of_the_valley', 'lilac', 'sweet_berry_bush', 'red_mushroom', 'brown_mushroom')
ERDE = ('grass_block', 'dirt', 'podzol', 'coarse_dirt', 'rooted_dirt', 'moss_block', 'mycelium', 'farmland', 'sand', 'red_sand', 'mud', 'clay', 'snow_block')
NATUR = ('grass_block', 'dirt', 'podzol', 'coarse_dirt', 'sand', 'sandstone', 'stone', 'andesite', 'gravel', 'clay', 'mud')
FB = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def pruefe(welt, zeigen=4):
    V, st, (ox, oz), be, da = lade(welt)
    H, NZ, NX = V.shape
    names = [n for n, _ in st]
    def maske(f): return np.array([bool(f(n, p)) for n, p in st])
    def wo(y, z, x): return (int(x) + ox, int(y) - 64, int(z) + oz)
    def b(y, z, x):
        if 0 <= y < H and 0 <= z < NZ and 0 <= x < NX: return st[V[y, z, x]]
        return ('?', {})
    LUFT = maske(lambda n, p: n == 'air')
    WASSER = maske(lambda n, p: n == 'water')
    PFL = maske(lambda n, p: n in PFLANZEN)
    fehler, warnung = {}, {}
    def melde(ziel, name, liste):
        if liste: ziel[name] = liste

    # ---- Pflanzen nur auf Boden
    pm = PFL[V]; unten = np.concatenate([np.zeros_like(V[:1]), V[:-1]])
    oben_haelfte = maske(lambda n, p: n in PFLANZEN and p.get('half') == 'upper')[V]
    bad = pm & ~maske(lambda n, p: n in ERDE)[unten] & ~(oben_haelfte & PFL[unten])
    melde(fehler, 'Pflanze nicht auf Erde/Gras/Sand (Gras auf Stein, Wasser, Luft)', [wo(*q) for q in zip(*np.nonzero(bad))])

    # ---- Schwebendes: alles muss mit dem Grundgestein zusammenhaengen
    fest = ~(LUFT | WASSER)[V]
    lab, _ = ndi.label(fest)
    rand = np.concatenate([np.unique(f) for f in (lab[0], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1])])     # am Ausschnittrand abgeschnitten: nicht pruefbar
    lose = fest & ~np.isin(lab, rand[rand > 0])
    melde(fehler, 'Schwebender Block (kein Flaechenkontakt zum Boden)', [wo(*q) + (names[V[tuple(q)]],) for q in np.argwhere(lose)])
    del lab, lose

    # ---- Halt von Einzelteilen
    halb_unten = lambda n, p: n.endswith('_slab') and p.get('type') == 'bottom'
    halt = []
    teile = maske(lambda n, p: n in ('lantern', 'campfire', 'chain', 'flower_pot', 'vine', 'ladder', 'torch', 'wall_torch') or n.endswith(('_carpet', 'candle', '_wall_banner', '_fence')))
    for y, z, x in np.argwhere(teile[V]):
        n, p = st[V[y, z, x]]; u = b(y - 1, z, x); o = b(y + 1, z, x)
        schlecht = False
        if n == 'lantern' and p.get('hanging') == 'true': schlecht = o[0] == 'air'
        elif n in ('lantern', 'campfire', 'flower_pot', 'torch') or n.endswith(('_carpet', 'candle')): schlecht = u[0] in ('air', 'water') or halb_unten(*u)
        elif n.endswith('_fence'): schlecht = halb_unten(*u)
        elif n == 'chain' and p.get('axis', 'y') == 'y': schlecht = o[0] == 'air'
        elif n in ('ladder', 'wall_torch') or n.endswith('_wall_banner'):
            dx, dz = FB[p.get('facing', 'north')]; schlecht = b(y, z - dz, x - dx)[0] == 'air'
        elif n == 'vine':
            seiten = [s for s in FB if p.get(s) == 'true']
            schlecht = not any(b(y, z + FB[s][1], x + FB[s][0])[0] != 'air' for s in seiten) and o[0] not in ('vine',) and p.get('up') != 'true'
        if schlecht: halt.append(wo(y, z, x) + (n,))
    melde(fehler, 'Teil ohne Halt (Halbplatte darunter, Luft dahinter)', halt)

    # ---- Zaeune, Scheiben, Gitter verbunden
    zaun = maske(lambda n, p: n.endswith(('_fence', '_pane')) or n == 'iron_bars')
    offen = []
    einzeln = set()                                  # Pfahlspitzen: stehen laut Bauskript absichtlich einzeln
    for p in glob.glob(os.path.join(welt, '*_info.json')):
        einzeln |= {tuple(q) for q in json.load(open(p, encoding='utf-8')).get('pfahlspitzen', [])}
    for y, z, x in np.argwhere(zaun[V]):
        n, p = st[V[y, z, x]]
        for s, (dx, dz) in FB.items():
            m = b(y, z + dz, x + dx)[0]
            art = '_fence' if n.endswith('_fence') else '_pane'
            if (m.endswith(art) or (art == '_pane' and m == 'iron_bars')) and p.get(s) != 'true':
                if wo(y, z, x) not in einzeln: offen.append(wo(y, z, x) + (n,))
                break
    melde(fehler, 'Zaun/Scheibe steht einzeln statt verbunden', offen)

    # ---- Tueren begehbar (beide Seiten 1 x 2 frei, Stufe hoechstens 1)
    frei = maske(lambda n, p: n in ('air',) + PFLANZEN or n.endswith(('_carpet', '_door', '_banner', '_sign', 'ladder', 'torch', 'candle')))
    zu = []
    for y, z, x in np.argwhere(maske(lambda n, p: n.endswith('_door') and p.get('half') == 'lower')[V]):
        dx, dz = FB[st[V[y, z, x]][1].get('facing', 'north')]
        for sg in (1, -1):
            zz, xx = z + sg * dz, x + sg * dx
            if not (0 <= zz < NZ and 0 <= xx < NX): continue
            gerade = frei[V[y, zz, xx]] and frei[V[y + 1, zz, xx]]
            stufe = not frei[V[y, zz, xx]] and frei[V[y + 1, zz, xx]] and frei[V[y + 2, zz, xx]] and frei[V[y + 2, z, x]]
            if not (gerade or stufe): zu.append(wo(y, z, x) + (names[V[y, zz, xx]],)); break
    melde(fehler, 'Tuer versperrt', zu)

    # ---- Blockentities
    bem = maske(lambda n, p: n in ('campfire', 'soul_campfire', 'chest', 'barrel', 'furnace', 'smoker', 'blast_furnace', 'lectern', 'brewing_stand', 'bell', 'hopper', 'beehive') or n.endswith(('_bed', '_banner', '_sign')))
    melde(fehler, 'Blockentity fehlt (Block unsichtbar oder inaktiv)', [wo(*q) for q in np.argwhere(bem[V]) if wo(*q) not in be])

    # ---- Aktive Bloecke: wirken im Spiel wie gedacht
    aus, rauch = [], []
    for y, z, x in np.argwhere(maske(lambda n, p: n in ('campfire', 'soul_campfire'))[V]):
        p = st[V[y, z, x]][1]
        if p.get('lit') == 'false' or p.get('waterlogged') == 'true': aus.append(wo(y, z, x))
        if p.get('signal_fire') == 'true' and b(y - 1, z, x)[0] != 'hay_block': aus.append(wo(y, z, x))
        if b(y + 1, z, x)[0] != 'air': rauch.append(wo(y, z, x))
    melde(fehler, 'Lagerfeuer aus, unter Wasser oder Signalfeuer ohne Heuballen', aus)
    melde(fehler, 'Lagerfeuer ohne freien Rauchabzug', rauch)
    falsch = []
    for pos, typ in be.items():
        y, z, x = pos[1] + 64, pos[2] - oz, pos[0] - ox
        n = b(y, z, x)[0]
        soll = 'campfire' if n.endswith('campfire') else next((t for t in ('bed', 'banner', 'sign') if n.endswith('_' + t)), 'beehive' if n == 'bee_nest' else n)
        if typ.split(':')[-1] != soll: falsch.append(pos + (n, typ))
    melde(fehler, 'Blockentity passt nicht zum Block', falsch)
    laubm = maske(lambda n, p: n.endswith('_leaves'))[V]
    nah = maske(lambda n, p: n.endswith(('_log', '_wood')))[V]
    for _ in range(6): nah = nah | (ndi.binary_dilation(nah) & laubm)
    fest_laub = maske(lambda n, p: n.endswith('_leaves') and p.get('persistent') == 'true')[V]
    melde(fehler, 'Laub verwelkt im Spiel (nicht dauerhaft und zu weit vom Stamm)', [wo(*q) for q in np.argwhere(laubm & ~fest_laub & ~nah)])
    faellt = maske(lambda n, p: n in ('sand', 'red_sand', 'gravel') or n.endswith('_concrete_powder'))[V]
    faellt[1:] &= LUFT[V[:-1]]; faellt[0] = False
    melde(fehler, 'Sand/Kies/Betonpulver ueber Luft (faellt beim naechsten Block-Update)', [wo(*q) for q in np.argwhere(faellt)])
    del laubm, nah, fest_laub, faellt

    # ---- Mauern und Scheiben: sichtbare, sinnvolle Formen
    mauer, scheibe = [], []
    for y, z, x in np.argwhere(maske(lambda n, p: n.endswith('_wall') and not n.endswith(('_wall_sign', '_wall_banner')) and p.get('up') == 'false')[V]):
        p = st[V[y, z, x]][1]
        if {k for k in FB if p.get(k, 'none') != 'none'} not in ({'north', 'south'}, {'east', 'west'}): mauer.append(wo(y, z, x))
    melde(fehler, 'Mauer ohne Pfosten und ohne gerade Verbindung (unsichtbar oder halb)', mauer)
    for y, z, x in np.argwhere(maske(lambda n, p: n.endswith('glass_pane'))[V]):
        p = st[V[y, z, x]][1]
        if (p.get('north') == 'true' or p.get('south') == 'true') and (p.get('east') == 'true' or p.get('west') == 'true'): scheibe.append(wo(y, z, x))
    melde(fehler, 'Glasscheibe als Kreuz oder Ecke statt flach im Fenster', scheibe)

    # ---- Strassenlaternen mit Abstand zu Gebaeuden (Positionen aus dem Bauskript)
    nah = []
    frei_l = maske(lambda n, p: n in ('air',) + PFLANZEN + NATUR or n.endswith('_leaves'))[V]
    for p in glob.glob(os.path.join(welt, '*_info.json')):
        for lx, g, lz, dx, dz in json.load(open(p, encoding='utf-8')).get('laternen', []):
            sp = [(lx, lz), (lx + dx, lz + dz)]
            ring = {(a + i, c + j) for a, c in sp for i in range(-2, 3) for j in range(-2, 3)} - set(sp)
            stufe = lambda y, z, x: b(y, z, x)[0].endswith('_stairs') and b(y - 1, z, x)[0] in NATUR      # Wegstufe im Hang, kein Bauwerk
            if any(not frei_l[g + 64 + h, c - oz, a - ox] and not stufe(g + 64 + h, c - oz, a - ox) for a, c in ring for h in range(2, 7)): nah.append((lx, g, lz))
    melde(fehler, 'Strassenlaterne zu nah an einem Bauwerk', nah)

    # ---- Laternen im Laub
    laub = maske(lambda n, p: n.endswith('_leaves'))
    melde(fehler, 'Laterne im Laub', [wo(y, z, x) for y, z, x in np.argwhere(maske(lambda n, p: n == 'lantern')[V])
                                     if any(b(y + a, z + c, x + d)[0].endswith('_leaves') for a, c, d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))])

    # ---- Kamine mit Feuer: vier Seiten, eine Lage hoeher als das Feuer
    kamin = []
    for y, z, x in np.argwhere(maske(lambda n, p: n == 'campfire' and p.get('signal_fire') == 'true')[V]):
        if b(y - 1, z, x)[0] != 'hay_block': continue
        if any(b(y + h, z + dz, x + dx)[0] == 'air' for h in (0, 1) for dx, dz in NB4): kamin.append(wo(y, z, x))
    melde(fehler, 'Schornstein ohne vier gleich hohe Seiten', kamin)

    # ---- Baeume: Stammfuss auf Erde, Abstand zum Wasser
    holz = maske(lambda n, p: n.endswith(('_log', '_wood', '_leaves')))
    hm = holz[V]; lab, nl = ndi.label(hm, np.ones((3, 3, 3)))
    hat_laub = np.zeros(nl + 1, bool); hat_laub[np.unique(lab[laub[V]])] = True
    nass = WASSER[V].any(0)
    abstand = ndi.distance_transform_edt(~nass) if nass.any() else np.full((NZ, NX), 999.0)
    stamm = maske(lambda n, p: n.endswith(('_log', '_wood')) and not n.startswith('stripped') and p.get('axis', 'y') == 'y')
    fuss = stamm[V] & maske(lambda n, p: n in NATUR)[unten] & hat_laub[lab]
    am_wasser, auf_fels = [], []
    for y, z, x in np.argwhere(fuss):
        oben = y
        while oben + 1 < H and names[V[oben + 1, z, x]].endswith(('_log', '_wood')): oben += 1
        if not laub[V[max(oben - 1, 0):oben + 3, max(z - 1, 0):z + 2, max(x - 1, 0):x + 2]].any(): continue      # Pfahl oder Balken, kein Baum
        if abstand[z, x] < 4: am_wasser.append(wo(y, z, x))
        if st[unten[y, z, x]][0] not in ERDE[:6]: auf_fels.append(wo(y, z, x))
    melde(fehler, 'Baum im Wasser oder naeher als 4 Bloecke', am_wasser)
    melde(fehler, 'Baum auf Stein, Sand oder Kies', auf_fels)
    del lab, hm, fuss

    # ---- Wasser: Ufer buendig, keine Waende, keine Sperren
    wm = WASSER[V]
    wtop = np.where(nass, H - 1 - np.argmax(wm[::-1], 0), -999)
    gel = maske(lambda n, p: n in NATUR)[V]
    ufer = []
    tief = {}
    hoechstes = np.max([schiebe(wtop + 1000, dz, dx) for dz, dx in NB4], axis=0) - 1000    # an Wasserstufen gilt das hoehere Wasser
    for dz, dx in NB4:
        nw = hoechstes
        for z, x in np.argwhere(~nass & schiebe(nass, dz, dx) & da):
            w = nw[z, x]
            col = gel[max(w - 6, 0):w + 9, z, x]
            if not col.any(): continue
            top = w
            if gel[w, z, x]:
                while gel[top + 1, z, x]: top += 1
            else:
                while top > 0 and not gel[top, z, x]: top -= 1
            if top != w and LUFT[V[top + 1, z, x]] | PFL[V[top + 1, z, x]]: tief[(z, x)] = wo(w, z, x) + (int(top - w),)
    melde(fehler, 'Ufer nicht auf Wasserhoehe (letzte Zahl: Bloecke darueber/darunter)', sorted(tief.values()))
    wand, stufe = [], []
    for dz, dx in NB4:
        luft_daneben = wm & schiebe(LUFT[V], dz, dx)
        for y, z, x in np.argwhere(luft_daneben):
            zz, xx = z - dz, x - dx
            if not (0 <= zz < NZ and 0 <= xx < NX): continue
            (stufe if wm[y - 1, zz, xx] else wand).append(wo(y, z, x))
    melde(fehler, 'Wasserwand (Wasser mit Luft daneben)', sorted(set(wand)))
    melde(warnung, 'Gefaellestufe im Wasser (1 Block, fliesst nach Block-Update)', sorted(set(stufe)))
    wl, n = ndi.label(nass)
    gross = [i for i in range(1, n + 1) if (wl == i).sum() >= 100]
    sperre = []
    if len(gross) > 1:
        felder = [ndi.distance_transform_edt(wl != i) for i in gross]
        for a in range(len(gross)):
            for c in range(a + 1, len(gross)):
                s = felder[a] + felder[c]
                k = np.unravel_index(np.argmin(s), s.shape)
                if s[k] <= 30: sperre.append((int(k[1]) + ox, int(k[0]) + oz, int(s[k])))
    melde(fehler, 'Gewaesser fast verbunden, aber getrennt (x, z, Abstand)', sperre)

    # ---- Protokoll des Bauskripts vollstaendig: fehlt eine Liste, liefe die zugehoerige Pruefung still ins Leere
    infos = glob.glob(os.path.join(welt, '*_info.json'))
    if not infos: warnung['Kein *_info.json: Kollisionen und Laternenabstand NICHT geprueft'] = [os.path.basename(os.path.abspath(welt))]
    for p in infos:
        i = json.load(open(p, encoding='utf-8'))
        melde(fehler, 'Liste fehlt in %s (Pruefung liefe leer)' % os.path.basename(p), [k for k in ('kollisionen', 'pfahlspitzen', 'laternen') if k not in i])

    # ---- Bauwerke ineinander (Protokoll des Bauskripts)
    for p in glob.glob(os.path.join(welt, '*_info.json')):
        melde(fehler, 'Bauwerke ineinander oder in der Aussenwand', json.load(open(p, encoding='utf-8')).get('kollisionen', []))

    print('=== Abnahmepruefung %s ===' % os.path.basename(os.path.abspath(welt)))
    for art, d in (('FEHLER', fehler), ('WARNUNG', warnung)):
        for name, l in d.items():
            print('%-7s %6d  %s  z. B. %s' % (art, len(l), name, l[:zeigen]))
    print('Ergebnis: %d Fehlerarten, %d Warnungen' % (len(fehler), len(warnung)))
    return len(fehler)


if __name__ == '__main__':
    sys.exit(1 if pruefe(sys.argv[1]) else 0)
