#!/usr/bin/env python3
"""Verzerrung der Kartenkoordinaten auf die Baynes-Karte (Tolkien Society), Stand 16.12.2026.

Alte Entwurfskoordinaten (x nach Osten, y nach Sueden, Einheit 1.000 Bloecke) -> neue Koordinaten, in denen die Ankerorte genau dort
liegen, wo sie nach der affinen Abbildung der Baynes-Karte liegen (docs/abgleich_baynes_karte.md, Abschnitt 1.2).
Zwischen den Ankern interpoliert eine Thin-Plate-Spline. Der Rahmen ist an den Raendern, in Aman/Numenor und an der Einschubnaht
festgehalten.

wp(x, y) -> (x', y'); wpl(liste) bildet eine Punktliste ab.  Aufruf als Skript: Pruefung auf Faltungen (Jacobi-Determinante).
"""
import numpy as np
from scipy.interpolate import RBFInterpolator

# (Name, alte x, alte y, neue x, neue y). Alt = Lage in unserer bisherigen Karte (bzw. in der Rahmenlage der lokalen Korrekturen), neu = Baynes affin.
ANKER = [
    ('Minas Tirith', 32.0, 22.2, 34.19, 22.67),
    ('Osgiliath', 33.0, 22.6, 34.77, 22.54),
    ('Schicksalsberg', 37.6, 23.3, 37.51, 21.38),
    ('Barad-dûr', 39.4, 22.6, 39.40, 21.51),
    ('Einsamer Berg', 35.6, 6.8, 33.80, 7.39),
    ('Esgaroth', 34.9, 7.9, 33.90, 8.19),
    ('Dol Guldur', 31.3, 12.8, 30.77, 14.36),
    ('Lothlórien', 28.7, 14.4, 27.70, 14.69),
    ('Westtor von Moria', 26.1, 13.4, 25.10, 13.45),
    ('Bruchtal', 24.4, 10.7, 25.62, 10.07),
    ('Isengart', 26.4, 19.3, 24.44, 18.27),
    ('Edoras', 29.8, 20.2, 27.54, 20.35),
    ('Helms Klamm', 27.9, 20.0, 25.72, 19.78),
    ('Bree', 17.4, 11.4, 18.28, 10.95),
    ('Hobbingen', 13.7, 11.3, 15.20, 10.79),
    ('Graue Anfurten', 12.0, 10.9, 10.86, 11.00),
    ('Fornost', 16.6, 7.2, 17.92, 8.69),
    ('Wetterspitze', 19.6, 10.5, 20.50, 10.19),
    ('Umbar', 31.2, 28.5, 29.94, 33.24),
    ('Dol Amroth', 28.0, 25.2, 26.99, 24.68),
    ('Rauros-Fälle', 31.5, 18.7, 31.63, 19.76),
    ('Karrik', 28.6, 8.7, 28.79, 9.31),
    ('Schwarzes Tor', 35.6, 20.1, 35.62, 19.84),
    ('Minas Morgul', 34.9, 22.9, 36.08, 22.49),
    ('Cair Andros', 33.0, 20.7, 34.24, 21.73),
    ('Pelargir', 33.2, 26.0, 33.54, 25.24),
    ('Gundabad', 25.2, 4.5, 25.74, 6.04),
    ('Carn Dûm', 21.5, 4.0, 21.16, 4.93),
    ('Tharbad', 20.9, 15.4, 20.55, 14.28),     # alt = Lage nach der lokalen Korrektur (V-F4), nicht die frueheren 17,8 / 17,6
]
ANKER_NEU = {n: (nx, ny) for n, ox, oy, nx, ny in ANKER}

# Festgehaltene Punkte (Verschiebung 0): Rahmenrand, Westmeer-Naht (x = 8,6), Aman, Numenor, Ostrand
_PIN = []
for xx in range(0, 56, 5):
    _PIN += [(xx, -1.0), (xx, 41.0)]
for yy in range(-1, 42, 2):
    _PIN += [(0.0, yy), (55.0, yy), (50.0, yy)]
_PIN += [(40.0, 41.0), (45.0, 40.0), (50.0, 40.0), (35.0, 41.0), (30.0, 41.0), (25.0, 41.0), (45.0, -1.0), (31.0, 40.0), (36.0, 40.0), (41.0, 40.0)]
_PIN += [(3.0, 10.0), (4.5, 12.0), (3.0, 16.0), (4.5, 18.0), (2.0, 14.0), (6.2, 25.0), (5.0, 24.5), (7.5, 25.5), (7.2, 13.6), (5.3, 16.5), (6.7, 13.6)]
_PIN += [(20.0, 41.0), (15.0, 41.0), (10.0, 41.0), (22.0, 30.0), (22.0, 33.0), (25.0, 33.0), (25.0, 38.0), (18.0, 28.0), (14.0, 24.0)]

_PIN = sorted(set((float(a), float(b)) for a, b in _PIN))
_src = np.array([(ox, oy) for _, ox, oy, _, _ in ANKER] + _PIN, float)
_dst = np.array([(nx, ny) for _, _, _, nx, ny in ANKER] + _PIN, float)
_rbf = RBFInterpolator(_src, _dst - _src, kernel='thin_plate_spline', smoothing=0.0)


def wp(x, y):
    d = _rbf(np.array([[x, y]], float))[0]
    return float(x + d[0]), float(y + d[1])


def wpl(pts):
    a = np.asarray(pts, float).reshape(-1, 2)
    return a + _rbf(a)


def wp_arr(x, y):
    """Arrays gleicher Form -> (x', y')."""
    a = np.stack([np.ravel(x), np.ravel(y)], 1).astype(float)
    b = a + _rbf(a)
    return b[:, 0].reshape(np.shape(x)), b[:, 1].reshape(np.shape(x))


if __name__ == '__main__':
    gx, gy = np.meshgrid(np.arange(0, 55.01, 0.1), np.arange(-1, 41.01, 0.1))
    nx, ny = wp_arr(gx, gy)
    nx = nx.reshape(gx.shape); ny = ny.reshape(gx.shape)
    dxdx = np.gradient(nx, 0.1, axis=1); dxdy = np.gradient(nx, 0.1, axis=0)
    dydx = np.gradient(ny, 0.1, axis=1); dydy = np.gradient(ny, 0.1, axis=0)
    det = dxdx * dydy - dxdy * dydx
    print('Jacobi-Determinante: min %.3f, max %.3f' % (det.min(), det.max()))
    bad = det <= 0.05
    print('Zellen mit det <= 0,05:', int(bad.sum()))
    if bad.any():
        iy, ix = np.nonzero(bad)
        print('erste Stellen:', [(round(float(gx[a, b]), 1), round(float(gy[a, b]), 1), round(float(det[a, b]), 2)) for a, b in list(zip(iy, ix))[:15]])
    print('Gelaendepunkte nach Westen ueber x = 8,6 verschoben:', int((nx[:, gx[0] >= 8.6] < 8.6).sum()))
    for n, ox, oy, nxx, nyy in ANKER:
        px, py = wp(ox, oy)
        assert abs(px - nxx) < 1e-6 and abs(py - nyy) < 1e-6, n
