"""Kontaktbogen der Katalogelemente (schraege Ansicht). Aufruf: python vorschau_kat.py ORDNER [Kategorie-Teilstring ...] [--n=2]"""
import sys, os, glob, importlib
from PIL import Image, ImageDraw
import katalog
from voxel import teile
for m in sorted(glob.glob('kat_*.py')): importlib.import_module(m[:-3])

FARBEN = [('mossy_stone_brick', (105, 125, 95)), ('stone_brick', (125, 125, 128)), ('polished_blackstone', (50, 45, 55)), ('deepslate_brick', (60, 60, 66)), ('mossy_cobble', (95, 120, 90)), ('smooth_quartz', (238, 234, 228)), ('water', (60, 100, 200)), ('lava', (240, 110, 20)), ('leaves', (70, 130, 45)), ('azalea', (110, 150, 60)), ('grass_block', (100, 160, 60)),
 ('moss', (90, 120, 45)), ('hay', (200, 170, 60)), ('dried_kelp', (80, 90, 50)), ('log', (100, 75, 45)), ('wood', (100, 75, 45)), ('planks', (170, 135, 80)),
 ('fence', (140, 105, 60)), ('door', (130, 95, 55)), ('sand', (225, 210, 150)), ('gravel', (130, 125, 120)), ('dirt', (125, 90, 60)), ('farmland', (95, 65, 40)),
 ('path', (150, 120, 70)), ('podzol', (90, 65, 30)), ('mud', (70, 55, 50)), ('clay', (160, 165, 185)), ('snow', (245, 248, 250)), ('ice', (150, 190, 240)),
 ('bone', (230, 225, 200)), ('basalt', (60, 60, 65)), ('blackstone', (45, 40, 48)), ('deepslate', (70, 70, 75)), ('tuff', (110, 110, 100)),
 ('brick', (150, 90, 80)), ('stone', (130, 130, 130)), ('andesite', (140, 140, 140)), ('granite', (160, 110, 95)), ('diorite', (190, 190, 190)),
 ('cobble', (115, 115, 115)), ('calcite', (230, 230, 225)), ('quartz', (235, 230, 225)), ('wool', (235, 235, 235)), ('concrete', (210, 210, 210)),
 ('terracotta', (160, 100, 80)), ('copper', (200, 120, 80)), ('gold', (240, 200, 60)), ('iron', (190, 190, 190)), ('lantern', (255, 210, 120)),
 ('campfire', (255, 150, 40)), ('glass', (190, 225, 235)), ('mushroom', (190, 60, 50)), ('flower', (230, 80, 120)), ('tulip', (230, 80, 120)), ('poppy', (210, 40, 40)),
 ('cane', (120, 190, 90)), ('wheat', (210, 190, 80)), ('carrots', (230, 140, 40)), ('potatoes', (190, 170, 90)), ('beetroots', (150, 40, 60)),
 ('pumpkin', (230, 140, 30)), ('melon', (120, 180, 60)), ('kelp', (50, 120, 60)), ('seagrass', (50, 140, 70)), ('coral', (230, 90, 150)),
 ('dripstone', (130, 105, 85)), ('sign', (180, 150, 100)), ('barrel', (130, 100, 60)), ('chest', (150, 105, 50)), ('beehive', (210, 170, 70)), ('fern', (60, 120, 50)), ('grass', (90, 150, 60)),
 ('dead_bush', (130, 100, 60)), ('vine', (50, 110, 40)), ('web', (230, 230, 230)), ('stairs', (140, 140, 140)), ('slab', (140, 140, 140)), ('wall', (125, 125, 125)), ('bars', (150, 150, 155))]
def farbe(n, tief):
    n = teile(n)[0]
    c = (255, 0, 255)
    for k, col in FARBEN:
        if k in n: c = col; break
    if n.endswith('_wool') or n.endswith('_concrete') or n.endswith('terracotta'):
        for nm, col in (('red', (190, 50, 45)), ('orange', (230, 130, 40)), ('yellow', (230, 200, 60)), ('green', (80, 130, 50)), ('lime', (130, 200, 50)), ('blue', (60, 80, 190)), ('brown', (110, 75, 45)), ('black', (30, 30, 35)), ('gray', (90, 90, 95)), ('white', (235, 235, 235)), ('pink', (230, 140, 170)), ('purple', (130, 60, 170))):
            if n.startswith(nm): c = col
    f = 1.0 - 0.02 * tief
    return tuple(int(max(0, min(255, k * f))) for k in c)

def blatt(kat, elemente, ordner, nvar, S=5):
    S = SK
    cells = []
    for e in elemente:
        for i in range(min(nvar, e['n'])):
            v = katalog.erzeuge(e, i)
            x0, y0, z0, x1, y1, z1 = v.grenzen()
            w = (x1 - x0 + 1) + 0.45 * (y1 - y0 + 1); h = (z1 - z0 + 1) + 0.3 * (y1 - y0 + 1)
            cells.append((e['name'], i, v, (x0, y0, z0, x1, y1, z1), w, h))
    colw = int(max(c[4] for c in cells) * S) + 24
    rowh = int(max(c[5] for c in cells) * S) + 34
    cols = max(1, min(6, 1800 // colw)); rows = -(-len(cells) // cols)
    img = Image.new('RGB', (cols * colw, rows * rowh), (205, 218, 230)); dr = ImageDraw.Draw(img)
    for k, (nm, i, v, (x0, y0, z0, x1, y1, z1), w, h) in enumerate(cells):
        ox = (k % cols) * colw + 12; oy = (k // cols) * rowh + 22 + int(h * S)
        dr.text((ox - 6, oy - int(h * S) - 18), '%s %d' % (nm[:30], i), fill=(20, 20, 20))
        dr.rectangle([ox - 4, oy - int(0.3 * (y1 - y0 + 1) * S) - 2 * S, ox + int(w * S) + 4, oy + 2], outline=None)
        for (x, y, z), b in sorted(v.b.items(), key=lambda kv: (kv[0][1], kv[0][2])):
            if b == 'air': continue
            yy = y1 - y
            sx = ox + (x - x0 + 0.45 * yy) * S; sy = oy - (z - z0 + 0.3 * yy) * S
            dr.rectangle([sx, sy - S, sx + S - 1, sy - 1], fill=farbe(b, yy))
    p = os.path.join(ordner, 'kat_%s.png' % kat.replace(' ', '_'))
    img.save(p); print(p, img.size)

SK = 5
if __name__ == '__main__':
    ordner = sys.argv[1]; os.makedirs(ordner, exist_ok=True)
    SK = int(([a for a in sys.argv[2:] if a.startswith('--S=')] or ['--S=5'])[0][4:])
    nur = [a[4:] for a in sys.argv[2:] if a.startswith('--e=')]
    teil = [a for a in sys.argv[2:] if not a.startswith('--')]
    nvar = int(([a for a in sys.argv[2:] if a.startswith('--n=')] or ['--n=2'])[0][4:])
    for kat, namen in katalog.KATEGORIEN.items():
        if teil and not any(t.lower() in kat.lower() for t in teil): continue
        blatt(kat, [e for e in katalog.KAT if e['kat'] == kat and (not nur or any(n.lower() in e['name'].lower() for n in nur))], ordner, nvar)
