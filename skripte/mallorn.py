#!/usr/bin/env python3
"""Mallorn-Varianten aus Vanilla-Bloecken als isometrische Voxel-Vorschau (biom/mallorn_*.png)."""
import os, random, math
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'biom')
COL = {  # ungefaehre Blockfarben
    'birch_log': (216, 213, 200), 'stripped_birch_log': (197, 176, 118), 'birch_leaves': (112, 160, 76),
    'yellow_concrete_powder': (232, 199, 54), 'yellow_stained_glass': (229, 229, 51), 'honeycomb_block': (229, 148, 29),
    'grass_block': (104, 150, 62), 'dirt': (134, 96, 67), 'hay_block': (190, 150, 20), 'orange_concrete_powder': (227, 131, 31),
}
ALPHA = {'yellow_stained_glass': 0.55}

def tree(seed, trunk, crown_fn, hh=15, cz=20, rx=9, rz=6.5):
    rnd = random.Random(seed)
    v = {}
    for x in range(-9, 10):
        for y in range(-9, 10):
            v[(x, y, 0)] = 'grass_block'
    # Stamm 3x3, Wurzelanlauf
    for z in range(1, hh + 1):
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                v[(x, y, z)] = trunk
    for z in (1, 2):
        for d in (-2, 2):
            for t in (-1, 0, 1):
                v[(d, t, z)] = trunk; v[(t, d, z)] = trunk
    # Krone: abgeflachtes Ellipsoid mit Luecken, dazu Aeste
    for x in range(-rx - 1, rx + 2):
        for y in range(-rx - 1, rx + 2):
            for z in range(cz - 8, cz + 9):
                d = (x / rx) ** 2 + (y / rx) ** 2 + ((z - cz) / rz) ** 2
                if d <= 1.0 and rnd.random() > 0.06 + 0.5 * max(0, d - .75):
                    if (x, y, z) not in v:
                        v[(x, y, z)] = crown_fn(rnd)
    for ang in range(0, 360, 60):
        for r in range(2, 7):
            x = int(round(math.cos(math.radians(ang)) * r)); y = int(round(math.sin(math.radians(ang)) * r)); z = hh - 1 + r // 2
            v[(x, y, z)] = trunk
    return v

def render(vox, path, size=12):
    S = 2
    a, b, c = size * S * 0.866, size * S * 0.5, size * S
    W = Hh = 460 * S
    ox, oy = W / 2, Hh * 0.74
    img = Image.new('RGBA', (W, Hh), (222, 236, 244, 255))
    dr = ImageDraw.Draw(img, 'RGBA')
    def P(x, y, z):
        return (ox + (x - y) * a, oy + (x + y) * b - z * c)
    items = sorted(vox.items(), key=lambda kv: kv[0][0] + kv[0][1] + kv[0][2])
    for (x, y, z), t in items:
        al = ALPHA.get(t, 1.0)
        base = COL[t]
        j = 1 + 0.07 * (((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)) % 100 / 100 - .5) * 2
        def face(mult, pts, test):
            n = vox.get(test)
            if n is not None and (ALPHA.get(n, 1.0) >= 1.0 or n == t):
                return
            col = tuple(int(max(0, min(255, base[i] * mult * j))) for i in range(3)) + (int(255 * al),)
            dr.polygon(pts, fill=col)
            dr.line(pts + [pts[0]], fill=(0, 0, 0, 40 if al >= 1 else 70), width=1)
        face(1.00, [P(x, y, z + 1), P(x + 1, y, z + 1), P(x + 1, y + 1, z + 1), P(x, y + 1, z + 1)], (x, y, z + 1))
        face(0.82, [P(x, y + 1, z + 1), P(x + 1, y + 1, z + 1), P(x + 1, y + 1, z), P(x, y + 1, z)], (x, y + 1, z))
        face(0.66, [P(x + 1, y, z + 1), P(x + 1, y + 1, z + 1), P(x + 1, y + 1, z), P(x + 1, y, z)], (x + 1, y, z))
    img.convert('RGB').resize((W // S, Hh // S), Image.LANCZOS).save(path)

V = {
 'a': ('Goldpulver', 'birch_log', lambda r: 'yellow_concrete_powder'),
 'b': ('Gold-Laub-Mix', 'birch_log', lambda r: r.choice(['yellow_concrete_powder'] * 6 + ['birch_leaves'] * 3 + ['hay_block'])),
 'c': ('Goldglas', 'stripped_birch_log', lambda r: 'yellow_stained_glass'),
}
for k, (name, trunk, fn) in V.items():
    render(tree(5, trunk, fn), os.path.join(OUT, 'mallorn_%s.png' % k))
    print(k, name)
