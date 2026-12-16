"""Minas Tirith: Geometrievorgabe (Daten und Hilfsfunktionen, schreibgeschuetzt fuer alle Bau-Module).
Fassung 2 (16.12.2026) nach dem Pilot: Massstab waagerecht 1,2, D-foermige Ringe an einer Bergwand, Laternenraster.

Standort (gemessen an out/hoehe_v6.npy nach remap() und an erzeuge.region_arrays):
- Mindolluin-Gipfel bei Welt x 36.500, z 21.800 (Y 210). Der Kartenpunkt (x 37.000, z 22.200) liegt auf dem Grat,
  der vom Gipfel nach Osten zieht (Y etwa 173); dort ist kein Platz.
- Die Stadt steht am Osthang des Gipfels: Mitte CX 36.720, CZ 21.640. Westlich der Mitte steigt der echte Hang an
  (x 36.650: z 21.600 Y 131, z 21.700 Y 167, z 21.800 Y 188), im Sueden liegt der Grat (z 21.850, Y 140 bis 190),
  nach Osten ist das Vorland flach (x 36.950: Y 90 bis 100, weiter oestlich 86 bis 92). Die Stadt blickt nach Osten.
- Rueckseite: Die Ringe sind D-foermig. Vorne (Osten) rund, hinten enden sie an der Fusslinie der Bergwand
  (BERGWAND, u = -40 + w^2 / 2400, leicht konkav). Die Bergwand baut gelaende im Fenster aus Fels auf: senkrechte
  Wand 30 Bloecke ueber dem Ring davor, dann 2,5 je Block steil bis Krone Y 300, danach 0,8 je Block abfallend und
  seitlich (|w| 150 bis 330) weich ins echte Gelaende. So steht der Mindolluin fast doppelt so hoch wie die Stadt
  hinter ihr (Film), auch wenn das Hoehenmodell dort flacher ist.
- Felsnase: weisser, senkrechter Sporn genau nach Osten, teilt die Ringe 2 bis 6 (Tunnel), Krone auf Hoehe Ring 7,
  traegt den Hof der Brunnen mit dem Weissen Baum. Turm Ecthelions an der Vorderkante der Zitadelle, wo der Sporn
  beginnt; dahinter (westlich) die Halle der Koenige.
- Hoehen: waagerecht ist alles 1,2-fach. Die Ringstufen sind ebenfalls 1,2-fach (19, 18, 17, 17, 16, 14 statt
  16, 15, 14, 14, 13, 12). Der Turm kann nicht mitwachsen: BASE 86 (Gelaende am Haupttor natuerlich 90; tiefer
  ginge nur mit einer Grube vor dem Tor), Ring 7 auf 187, Turmspitze auf Y 300 (Hoechstwert) statt 1,2 x 113 = 136
  Bloecke ueber Ring 7 nur 113. Ringe 1 bis 6 samt Mauern bleiben unter den Wolken (192), Ring 7 mit Mauerkrone 191.
- Rath Dinen: Spalte im Fels hinter dem Nordteil von Ring 6 (Zugang Fen Hollen am Fuss der Bergwand), Boden
  4 bis 12 Bloecke unter Ring 6, Fels ringsum.
- Fenster WIN 360: Stadt plus Bergwand und ihr Auslauf. Regionen r.71.41, r.72.41, r.71.42, r.72.42. Der Bach bei
  z 22.001 liegt knapp ausserhalb.

Koordinaten: Polygone und Polylinien sind (u, w) relativ zur Mitte: Welt x = CX + u, z = CZ + w (u Osten, w Sueden).
Winkel im Bogenmass, atan2(w, u): 0 = Ost, +pi/2 = Sued. Zelle (x, z) liegt in einem Polygon, wenn (x + 0,5, z + 0,5)
darin liegt (zellen()). Ringradius rho = Abstand / warp(Winkel); kontur(a) ist der Weltradius der Aussenkante der
Ringmauer k. Ring k ist das Gebiet rho <= radius und vor der Bergwand (nicht im_berg).

Ring k (1 aussen bis 7 innen): Plattform eben auf plattform_y. Mauer k nur am runden Vorderteil, Band
rho in [radius - mauer_d, radius]. Ringgasse von Ring k entlang Mauer k+1 (Mitte rho = R(k+1) + 3,5, 6 breit),
Haeuser aussen davon mit Tuer zur Gasse. Rampe zum Tor k+1 in der Gasse von Ring k (1 Block je 2,2), dort weicht die
Gasse 8 Bloecke nach aussen aus. Hauptstrasse (WEGE[0]) als Serpentine von Tor zu Tor, Tunnel durch die Felsnase.

Zustaendigkeit (owner, 3D): gelaende besitzt alles unter und auf dem Boden (ziel_hoehe), dazu ganze Spalten in
grenzstreifen() (Mauerbaender mit 2 Bloecken Abstand, Tore, Rampen, Felsnase mit Rand, Bergwand mit Rand in der Stadt,
also auch alle Felswaende der Rueckseite). Ueber dem Boden: Ring 1 bis 3 ringe_1_3, Ring 4 bis 6 ringe_4_6, Ring 7,
Krone der Felsnase und Rath Dinen zitadelle, ausserhalb der Stadt umland (dort auch die oberste Bodenschicht).

Licht: LATERNEN_RASTER (Abstand hoechstens 9 Bloecke an allen Wegen, Rampen, Tunneln und Plaetzen). Jeder Eintrag
nennt das Modul, das die Laterne setzt (owner ueber dem Boden). Genau eine Laternenvariante (mt_stil).

Erster Import auf einem neuen PC: natur() liest erzeuge.py (etwa 25 Sekunden) und legt out/mt_natur_*.npy an.
Aufruf: py mt_geom.py   rendert out/mt_geom_draufsicht.png.
"""
import math, os, random
import numpy as np
from scipy import ndimage as ndi

HIER = os.path.dirname(os.path.abspath(__file__))

CX, CZ = 38910, 22110       # neue Lage nach der Baynes-Anpassung (16.12.2026); vorher 36720, 21640
WIN = 360
BASE = 86
REGIONEN = [(75, 42), (76, 42), (75, 43), (76, 43)]
OWNERS = ['gelaende', 'ringe_1_3', 'ringe_4_6', 'zitadelle', 'umland']
MASSSTAB = 1.2
TURM_SPITZE_Y = 300
GESAMTHOEHE = TURM_SPITZE_Y - BASE          # Ebene am Haupttor bis Turmspitze
RAND = 60                                   # weicher Rand vor der Stadt (Bloecke)
AUSBLEND = 25                               # Ausblendung zum unveraenderten Gelaende am Fensterrand
GASSE_B = 6                                 # Breite von Hauptstrasse und Ringgassen
LATERNE_ABSTAND = 9

_R = [216, 185, 158, 132, 106, 79, 53]                      # Aussenkante Mauer k (rho)
_Y = [86, 105, 123, 140, 157, 173, 187]
_MH = [20, 5, 5, 5, 5, 5, 4]                                # Mauerkrone ueber der eigenen Plattform
_MD = [10, 5, 5, 5, 5, 5, 6]
_TOR = [math.radians(d) for d in (0, -90, 60, -55, 55, -50, 65)]
_TORR = [12, 10, 10, 10, 10, 10, 10]                        # Torvorplatz (Radius, gelaende)
_GM = 3.5                                                   # Gassenmitte vor der inneren Mauer

_rng = random.Random(1661)
_PH = [_rng.uniform(0, 2 * math.pi) for _ in range(4)]


def warp(a):
    """Verzerrung der Ringkonturen (wie kontur in ort_edoras.py, aber runder). Gilt fuer alle Ringe gleich."""
    return (1 + 0.035 * np.sin(2 * a + _PH[0]) + 0.025 * np.sin(3 * a + _PH[1]) + 0.015 * np.sin(5 * a + _PH[2])
            + 0.008 * np.sin(7 * a + _PH[3]))


def polar(xf, zf):
    """(rho, Winkel) fuer Weltkoordinaten (Gleitkomma; fuer eine Zelle x + 0,5 und z + 0,5 einsetzen)."""
    u, w = xf - CX, zf - CZ
    a = math.atan2(w, u)
    return math.hypot(u, w) / float(warp(a)), a


def _uw(rho, a):
    r = rho * float(warp(a))
    return (round(r * math.cos(a), 2), round(r * math.sin(a), 2))


# ------------------------------------------------------------------ Bergwand
_C0, _KR = 40.0, 2400.0


def fuss_u(w):
    """u der Fusslinie der Bergwand bei w (leicht konkav: an den Seiten weiter vorn)."""
    return -_C0 + np.asarray(w, float) ** 2 / _KR


_XR = [math.sqrt(max(r * r - _C0 * _C0, 0)) for r in _R]           # seitliche Ausdehnung von Ring k am Fuss
BERGWAND = dict(fuss=[(round(float(fuss_u(w)), 2), float(w)) for w in range(-WIN, WIN + 1, 10)], c0=_C0, kruemmung=_KR,
                wand_ueber_ring=30, steigung=2.5, krone_y=300, abfall=0.8, seitlich=(150, 330),
                material=['andesite', 'stone', 'tuff', 'deepslate', 'cobbled_deepslate', 'gravel'], modul='gelaende',
                hinweis='senkrechte Felswand am Fuss, dann steil bis zur Krone, seitlich und nach Westen weich ins Gelaende')

# ------------------------------------------------------------------ Felsnase
_SP_ACHSE = 0.0
_SP_W0, _SP_W1 = 18.0, 12.0                     # halbe Breite an der Wurzel (Ring 7) und am Bug (Mauer 2)
_SP_R0, _SP_R1 = _R[6] - _MD[6] - 2, _R[1]


def _sp_hw(along):
    t = np.clip((along - _R[6]) / float(_R[1] - _R[6]), 0, 1)
    return _SP_W0 + (_SP_W1 - _SP_W0) * t


FELSNASE = dict(achse_winkel=_SP_ACHSE, hoehe=_Y[6], breite=int(2 * _SP_W0), breite_bug=int(2 * _SP_W1),
                rho_wurzel=_SP_R0, rho_bug=_SP_R1, tunnel_ring=[2, 3, 4, 5, 6],
                tunnel=[dict(ring=k, rho=_R[k] + _GM, y=_Y[k - 1], breite=GASSE_B, hoehe=7) for k in range(2, 7)],
                material=['calcite', 'diorite', 'polished_diorite', 'smooth_quartz', 'quartz_bricks'],
                hinweis='senkrechte, glatte weisse Flanken; Krone ist der Hof der Brunnen (zitadelle)')

# ------------------------------------------------------------------ Ringe und Rampen
_LAND = 5.0


def _rampe(k):
    """Rampe zum Tor von Ring k (k >= 2); sie liegt in der Gasse von Ring k-1."""
    a0, a1 = _TOR[k - 2], _TOR[k - 1]
    s = 1.0 if a1 > a0 else -1.0
    rw = (_R[k - 1] + _GM) * float(warp(a1))
    L = 2.2 * (_Y[k - 1] - _Y[k - 2])
    return dict(liegt_in_ring=k - 1, richtung=s, winkel_von=a1 - s * (L + _LAND) / rw, winkel_bis=a1 - s * _LAND / rw,
                winkel_ende=a1 + s * _LAND / rw, y_von=_Y[k - 2], y_bis=_Y[k - 1], rho_innen=float(_R[k - 1]),
                rho_aussen=_R[k - 1] + GASSE_B + 0.5, laenge=L)


RINGE = []
for _i in range(7):
    RINGE.append(dict(idx=_i + 1, radius=_R[_i], kontur=(lambda a, R=_R[_i]: R * float(warp(a))), plattform_y=_Y[_i],
                      mauer_h=_MH[_i], mauer_d=_MD[_i], tor_winkel=_TOR[_i], tor_radius=_TORR[_i],
                      breite_am_fuss=round(2 * _XR[_i], 1),
                      modul='ringe_1_3' if _i < 3 else ('ringe_4_6' if _i < 6 else 'zitadelle'),
                      rampe=(_rampe(_i + 1) if _i else dict(liegt_in_ring=0, richtung=0.0, winkel_von=0.0, winkel_bis=0.0,
                                                           winkel_ende=0.0, y_von=BASE, y_bis=BASE, rho_innen=_R[0],
                                                           rho_aussen=_R[0], laenge=0.0))))


def band_poly(k, a0, a1, rho0=None, rho1=None):
    """Polygon (u, w) im Hausband von Ring k zwischen den Winkeln a0 und a1."""
    if rho0 is None:
        rho0 = _R[k] + 8.0
    if rho1 is None:
        rho1 = _R[k - 1] - _MD[k - 1] - 3
    n = max(2, int(abs(a1 - a0) * rho1 / 3.0) + 1)
    aa = np.linspace(a0, a1, n)
    return [_uw(rho1, float(a)) for a in aa] + [_uw(rho0, float(a)) for a in aa[::-1]]


def _rect(u0, w0, u1, w1):
    return [(u0, w0), (u1, w0), (u1, w1), (u0, w1)]


def _kreis(u, w, r, n=16):
    return [(round(u + r * math.cos(2 * math.pi * i / n), 2), round(w + r * math.sin(2 * math.pi * i / n), 2)) for i in range(n)]


# ------------------------------------------------------------------ Raster des Fensters
_N = 2 * WIN + 1
_xs = np.arange(-WIN, WIN + 1) + 0.5
_U = np.broadcast_to(_xs[None, :], (_N, _N))
_W = np.broadcast_to(_xs[:, None], (_N, _N))
_ANG = np.arctan2(_W, _U)
_RHO = np.hypot(_U, _W) / warp(_ANG)
_S = fuss_u(_W) - _U                                   # Abstand hinter dem Fuss der Bergwand (> 0: im Berg)
_BERG = _S > 0
_DB = ndi.distance_transform_edt(~_BERG)               # Abstand zur Bergwand
_RING = np.zeros((_N, _N), np.int8)
for _i in range(7):
    _RING[(_RHO <= _R[_i]) & ~_BERG] = _i + 1
_STADT = _RHO <= _R[0] + 3
_SPUR = (_RHO >= _SP_R0) & (_RHO <= _SP_R1) & (_U > 0) & (np.abs(_W) <= _sp_hw(_U))
_SPUR_RAND = (_RHO > _R[6]) & (_RHO <= _SP_R1 + 2) & (_U > 0) & (np.abs(_W) <= _sp_hw(_U) + 2) & ~_SPUR


def _arc_mask(lo, hi):
    lo, hi = min(lo, hi), max(lo, hi)
    return (_ANG >= lo) & (_ANG <= hi)


_GRENZ = np.zeros((_N, _N), bool)
for _i in range(7):
    _GRENZ |= (_RHO >= _R[_i] - _MD[_i] - 2) & (_RHO <= _R[_i] + (3 if _i == 0 else 2))
    _gu, _gw = _uw(_R[_i] - _MD[_i] / 2.0, _TOR[_i])
    _GRENZ |= np.hypot(_U - _gu, _W - _gw) <= _TORR[_i]
for _r in RINGE[1:]:
    _rp = _r['rampe']; _s = _rp['richtung']; _rw = (_rp['rho_innen'] + _GM) * float(warp(_TOR[_r['idx'] - 1]))
    _GRENZ |= ((_RHO >= _rp['rho_innen'] - 0.5) & (_RHO <= _rp['rho_aussen'] + 2)
               & _arc_mask(_rp['winkel_von'] - _s * 2 / _rw, _rp['winkel_ende'] + _s * 2 / _rw))
_GRENZ |= _SPUR | _SPUR_RAND | (_STADT & (_DB <= 2.5))
_GRENZ &= _STADT | _BERG

# ------------------------------------------------------------------ Wahrzeichen und Plaetze
_d = math.radians
_RD_W = (-66.0, -40.0)               # Rath Dinen: Spalte hinter dem Nordteil von Ring 6
_RD_S = (2.0, 50.0)
_rd_poly = [(round(float(fuss_u(w)) - s, 2), w) for (s, w) in ((_RD_S[0], _RD_W[0]), (_RD_S[1], _RD_W[0]),
                                                               (_RD_S[1], _RD_W[1]), (_RD_S[0], _RD_W[1]))]
_fh_w = sum(_RD_W) / 2
WAHRZEICHEN = {
    'zitadelle': dict(footprint=[(u, w) for (u, w) in (_uw(_R[6] - _MD[6] - 2, a) for a in np.linspace(-math.pi, math.pi, 97)[:-1])
                                 if u > float(fuss_u(w)) + 3] , y0=_Y[6], modul='zitadelle',
                      hinweis='Plattform von Ring 7 vor der Bergwand, dazu die Krone der Felsnase'),
    'turm': dict(footprint=_rect(28, -9, 46, 9), y0=_Y[6], modul='zitadelle', spitze_y=TURM_SPITZE_Y,
                 hinweis='Turm Ecthelions an der Vorderkante der Zitadelle, wo die Felsnase beginnt'),
    'thronsaal': dict(footprint=_rect(-4, -13, 28, 13), y0=_Y[6], modul='zitadelle',
                      hinweis='Halle der Koenige am Fuss des Turms, Tor nach Osten in den Turm und den Hof'),
    'weisser_baum': dict(footprint=_kreis(92, 0, 7.5), y0=_Y[6], modul='zitadelle',
                         hinweis='Fels- und Erdinsel im Hof der Brunnen, Brunnen davor, Baum nur auf Erde'),
    'heilung': dict(footprint=band_poly(6, _d(79), _d(113)), y0=_Y[5], modul='ringe_4_6',
                    hinweis='Haeuser der Heilung im 6. Ring an der Suedseite, mit Garten'),
    'markt': dict(footprint=band_poly(1, _d(-52), _d(-30)), y0=_Y[0], modul='ringe_1_3', hinweis='Markt an der Hauptstrasse'),
    'wirtshaus': dict(footprint=band_poly(1, _d(-64), _d(-57)), y0=_Y[0], modul='ringe_1_3', hinweis='an der Hauptstrasse'),
    'torhaus': dict(footprint=band_poly(1, _d(10), _d(17)), y0=_Y[0], modul='ringe_1_3', hinweis='Wache am Haupttor'),
    'kaserne': dict(footprint=band_poly(1, _d(19), _d(36)), y0=_Y[0], modul='ringe_1_3', hinweis='Kaserne der Torwache'),
    'rath_dinen': dict(footprint=_rd_poly, y0=_Y[5] - 4, y_ende=_Y[5] - 12, modul='zitadelle',
                       fen_hollen=(round(float(fuss_u(_fh_w)), 2), _fh_w),
                       hinweis='Stille Strasse und Graeber der Koenige in einer Felsspalte; Fen Hollen am Fuss der '
                               'Bergwand hinter Ring 6 (Tuer und Stufen: gelaende)'),
}

PLAETZE = [
    dict(name='torplatz', ring=1, poly=band_poly(1, _d(-9), _d(9), rho0=_R[1] + _GM, rho1=198), y=_Y[0], modul='ringe_1_3'),
    dict(name='hof_der_brunnen', ring=7, poly=_rect(46, -14, 118, 14), y=_Y[6], modul='zitadelle',
         hinweis='auf der Krone der Felsnase, Bruestung an den Flanken gehoert zitadelle'),
]


# ------------------------------------------------------------------ Zellen
def zellen(poly):
    """Weltzellen (x, z), deren Mittelpunkt im Polygon (u, w) liegt."""
    p = np.asarray(poly, float)
    u0, w0 = np.floor(p.min(0)).astype(int); u1, w1 = np.ceil(p.max(0)).astype(int)
    uu, ww = np.meshgrid(np.arange(u0, u1 + 1) + 0.5, np.arange(w0, w1 + 1) + 0.5)
    ins = np.zeros(uu.shape, bool)
    q = np.roll(p, -1, 0)
    for (au, aw), (bu, bw) in zip(p, q):
        c = (aw > ww) != (bw > ww)
        xin = au + (ww - aw) * (bu - au) / np.where(bw == aw, 1e-9, bw - aw)
        ins ^= c & (uu < xin)
    iu, iw = np.nonzero(ins.T)
    return {(CX + u0 + int(a), CZ + w0 + int(b)) for a, b in zip(iu, iw)}


def _maske(polys, dil=0):
    m = np.zeros((_N, _N), bool)
    for poly in polys:
        for (x, z) in zellen(poly):
            xi, zi = x - CX + WIN, z - CZ + WIN
            if 0 <= xi < _N and 0 <= zi < _N:
                m[zi, xi] = True
    return ndi.binary_dilation(m, iterations=dil, structure=np.ones((3, 3), bool)) if dil else m


def _idx(u, w):
    return int(math.floor(w)) + WIN, int(math.floor(u)) + WIN


# ------------------------------------------------------------------ Wege
def _gasse_rho(k, a):
    """Mitte der Ringgasse von Ring k; an der Rampe zum Tor k+1 weicht sie 8 Bloecke nach aussen aus."""
    rp = RINGE[k]['rampe']
    rho = _R[k] + _GM
    lo, hi = sorted((rp['winkel_von'], rp['winkel_ende']))
    d = max(lo - a, a - hi, 0.0) * rho * float(warp(a))
    return rho + 8.0 * float(np.clip(1 - d / 7.0, 0, 1))


def _gasse(k):
    """Ringgasse von Ring k vom Nord- zum Suedende an der Bergwand (endet 5 Bloecke vor dem Fels)."""
    aa = np.arange(-math.pi, math.pi, 2.0 / (_R[k] + _GM))
    pts = [_uw(_gasse_rho(k, float(a)), float(a)) for a in aa]
    ok = [_DB[_idx(u, w)] > 5 + GASSE_B / 2 for (u, w) in pts]
    best, cur = (0, 0), None
    for i, o in enumerate(ok + [False]):
        if o and cur is None:
            cur = i
        if not o and cur is not None:
            if i - cur > best[1] - best[0]:
                best = (cur, i)
            cur = None
    return pts[best[0]:best[1]]


def _bogen(rho, a0, a1):
    n = max(2, int(abs(a1 - a0) * rho / 2.0) + 1)
    return [_uw(rho, float(a)) for a in np.linspace(a0, a1, n)]


def _radial(a, r0, r1):
    n = max(2, int(abs(r1 - r0) / 2.0) + 1)
    return [_uw(float(r), a) for r in np.linspace(r0, r1, n)]


def _hauptstrasse():
    pts = _radial(0.0, _R[0] + 4, _R[1] + _GM)
    for k in range(1, 7):
        pts += _bogen(_R[k] + _GM, _TOR[k - 1], _TOR[k])[1:]
        r_in = _R[k + 1] + _GM if k < 6 else _R[6] - _MD[6] - 6
        pts += _radial(_TOR[k], _R[k] + _GM, r_in)[1:]
    return pts + [(30.0, 24.0), (36.0, 14.0)]


def _zufahrt():
    u0 = _R[0] * float(warp(0.0)) + 4
    uu = np.linspace(u0, WIN - 14, 40)
    return [(round(float(u), 2), round(-22.0 * ((u - u0) / (WIN - 14 - u0)) ** 2, 2)) for u in uu]


def _stille_strasse():
    w = sum(_RD_W) / 2
    return [(round(float(fuss_u(w)) - s, 2), w) for s in np.linspace(-6.0, _RD_S[1] - 3, 22)]


WEGE = [_hauptstrasse()] + [_gasse(k) for k in range(1, 7)] + [_zufahrt(), _stille_strasse()]
WEGE_INFO = [dict(name='hauptstrasse', ring=None, breite=GASSE_B, laternen_abstand=LATERNE_ABSTAND)] + \
            [dict(name='ringgasse_%d' % k, ring=k, breite=GASSE_B, laternen_abstand=LATERNE_ABSTAND) for k in range(1, 7)] + \
            [dict(name='zufahrt', ring=0, breite=GASSE_B, laternen_abstand=LATERNE_ABSTAND, modul='umland'),
             dict(name='stille_strasse', ring=None, breite=4, laternen_abstand=LATERNE_ABSTAND, modul='zitadelle',
                  hinweis='Rath Dinen, von Fen Hollen in die Felsspalte')]


def _wegdist():
    m = np.zeros((_N, _N), bool)
    for pl in WEGE[:7]:
        for (a, b) in zip(pl[:-1], pl[1:]):
            n = int(math.hypot(b[0] - a[0], b[1] - a[1]) * 2) + 2
            for t in np.linspace(0, 1, n):
                m[_idx(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)] = True
    return ndi.distance_transform_edt(~m)


# ------------------------------------------------------------------ Parzellen
def _parzellen():
    verbot = _GRENZ | (_wegdist() <= 3.5) | ~_STADT | (_RING == 7) | (_DB <= 3.5)
    verbot |= _maske([w['footprint'] for w in WAHRZEICHEN.values()], 1)
    verbot |= _maske([p['poly'] for p in PLAETZE], 1)
    out, pid = [], 0
    rng = random.Random(4955)
    for k in range(1, 7):
        rho0, rho1 = _R[k] + 8.0, _R[k - 1] - _MD[k - 1] - 3
        rm = (rho0 + rho1) / 2
        a = -math.pi
        while a < math.pi:
            breite = rng.uniform(10.0, 15.6)
            rw = rm * float(warp(a))
            da = breite / rw
            poly = band_poly(k, a, a + da)
            c = zellen(poly)
            ok = len(c) >= 40
            for (x, z) in c:
                xi, zi = x - CX + WIN, z - CZ + WIN
                if verbot[zi, xi] or _RING[zi, xi] != k:
                    ok = False
                    break
            if ok:
                out.append(dict(id=pid, ring=k, poly=poly, front_weg=k, modul='ringe_1_3' if k <= 3 else 'ringe_4_6',
                                breite=round(breite, 1)))
                pid += 1
                for (x, z) in c:
                    verbot[z - CZ + WIN - 1:z - CZ + WIN + 2, x - CX + WIN - 1:x - CX + WIN + 2] = True
                a += da + rng.uniform(1.2, 3.0) / rw
            else:
                a += 1.5 / rw
    return out


PARZELLEN = _parzellen()


# ------------------------------------------------------------------ Gelaende: natuerlich und Ziel
_CACHE = {}


def natur():
    """Natuerliche Oberflaeche S aus erzeuge.region_arrays im Fenster, Index [z - (CZ - WIN), x - (CX - WIN)]."""
    if 'natur' in _CACHE:
        return _CACHE['natur']
    pfad = os.path.join(HIER, 'out', 'mt_natur_%s_%d_%d_%d.npy' % (os.environ.get('MITTELERDE_VER', 'v6'), CX, CZ, WIN))
    if os.path.exists(pfad):
        S = np.load(pfad)
    else:
        import erzeuge as E
        S = np.zeros((_N, _N), np.int32)
        x0, z0 = CX - WIN, CZ - WIN
        xs = np.arange(x0, x0 + _N); zs = np.arange(z0, z0 + _N)
        for (rx, rz) in REGIONEN:
            A = E.region_arrays(rx, rz)
            mx = (xs >> 9) == rx; mz = (zs >> 9) == rz
            S[np.ix_(mz, mx)] = A['S'][np.ix_(zs[mz] - (rz * 512 - E.MARG), xs[mx] - (rx * 512 - E.MARG))]
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        np.save(pfad, S)
    _CACHE['natur'] = S
    return S


def _bergflaeche(nat):
    """Hoehe der Bergwand (ohne Rath Dinen) fuer jede Spalte, mit s auf >= 0 begrenzt."""
    s = np.maximum(_S, 0)
    aw = np.abs(_W)
    xp = [_XR[6], _XR[5], _XR[4], _XR[3], _XR[2], _XR[1], _XR[0]]
    f0 = np.interp(aw, xp, [y + BERGWAND['wand_ueber_ring'] for y in _Y[::-1]])
    krone = BERGWAND['krone_y']
    sc = (krone - f0) / BERGWAND['steigung']
    wand = np.minimum(f0 + BERGWAND['steigung'] * s, krone - BERGWAND['abfall'] * np.maximum(s - sc - 20, 0))
    a0, a1 = BERGWAND['seitlich']
    L = 0.5 + 0.5 * np.cos(np.pi * np.clip((aw - a0) / (a1 - a0), 0, 1))
    return nat + np.maximum(wand - nat, 0) * L


def ZIEL():
    """Zielhoehe (oberster fester Block) fuer jede Spalte des Fensters, Index wie natur().
    Stadt: Plattformen exakt eben, Rampen mit ganzen Stufen. Hinter der Fusslinie: Bergwand (Fels, gelaende).
    Vor der Stadt: vom Mauerfuss (BASE) ueber RAND Bloecke mit Kosinus ins Naturgelaende; neben der Stadt geht die
    Bergwand ueber 40 Bloecke in dieses Vorland ueber. Am Fensterrand ueber AUSBLEND Bloecke ganz auf das
    unveraenderte Gelaende. Steilstufen gibt es nur an Felswaenden (im_berg mit flanke=True)."""
    if 'ziel' in _CACHE:
        return _CACHE['ziel']
    nat = natur().astype(float)
    Z = np.array(_Y, float)[np.clip(_RING - 1, 0, 6)]
    Z[_RING == 0] = BASE
    for r in RINGE[1:]:
        rp = r['rampe']
        band = (_RHO > rp['rho_innen']) & (_RHO <= rp['rho_aussen'])
        t = np.clip((_ANG - rp['winkel_von']) / (rp['winkel_bis'] - rp['winkel_von']), 0, None)
        m = band & _arc_mask(rp['winkel_von'], rp['winkel_ende']) & ~_BERG
        Z = np.where(m, np.where(t < 1, rp['y_von'] + np.rint((rp['y_bis'] - rp['y_von']) * np.minimum(t, 1)), rp['y_bis']), Z)
    berg = _bergflaeche(nat)
    Z = np.where(_BERG, berg, Z)
    # vor und neben der Stadt
    d = np.maximum((_RHO - _R[0] - 3) * warp(_ANG), 0)
    f = 0.5 + 0.5 * np.cos(np.pi * np.clip(d / RAND, 0, 1))
    vor = nat + (BASE - nat) * f
    wb = np.clip((_S + 20) / 40.0, 0, 1)
    wb = wb * wb * (3 - 2 * wb)
    aussen = vor + (berg - vor) * wb
    _CACHE['hang'] = ~_STADT & (wb > 0) & (wb < 1)
    Z = np.where(_STADT, Z, aussen)
    # Rath Dinen: Felsspalte, Boden faellt von Fen Hollen nach Westen
    rd = _maske([WAHRZEICHEN['rath_dinen']['footprint']])
    t = np.clip((_S - _RD_S[0]) / (_RD_S[1] - _RD_S[0]), 0, 1)
    Z = np.where(rd, WAHRZEICHEN['rath_dinen']['y0'] + (WAHRZEICHEN['rath_dinen']['y_ende'] - WAHRZEICHEN['rath_dinen']['y0']) * t, Z)
    kante = np.clip((WIN - np.maximum(np.abs(_U), np.abs(_W)) - 1.5) / AUSBLEND, 0, 1)
    Z = nat + (Z - nat) * np.where(_STADT & ~_BERG, 1.0, kante)
    Z = np.rint(Z).astype(np.int32)
    _CACHE['ziel'] = Z
    return Z


def ziel_hoehe(x, z):
    """Oberster fester Block (Y) der Spalte (x, z) nach der Gelaendeanpassung."""
    xi, zi = x - CX + WIN, z - CZ + WIN
    if not (0 <= xi < _N and 0 <= zi < _N):
        raise ValueError('ausserhalb des Fensters: %d %d' % (x, z))
    return int(ZIEL()[zi, xi])


# ------------------------------------------------------------------ Zustaendigkeit
_GROSS = 10 ** 6


def _owner_tab():
    if 'own' in _CACHE:
        return _CACHE['own']
    Z = ZIEL()
    thr = (Z - 1).astype(np.int64)                         # ausserhalb: oberste Bodenschicht gehoert umland
    hi = np.full((_N, _N), 4, np.int8)
    innen = _STADT & ~_GRENZ & ~_BERG
    thr[innen] = Z[innen]
    hi[innen] = np.where(_RING[innen] <= 3, 1, np.where(_RING[innen] <= 6, 2, 3))
    g = _GRENZ | (_STADT & _BERG)
    thr[g] = _GROSS; hi[g] = 0
    thr[_SPUR] = FELSNASE['hoehe']; hi[_SPUR] = 3
    rd = _maske([WAHRZEICHEN['rath_dinen']['footprint']])
    thr[rd] = Z[rd]; hi[rd] = 3
    _CACHE['own'] = (thr, hi)
    return _CACHE['own']


def owner(x, y, z):
    """Zustaendiges Modul fuer den Block (x, y, z): ein Name aus OWNERS, ausserhalb von Fenster und Bauhoehe 'frei'."""
    xi, zi = x - CX + WIN, z - CZ + WIN
    if not (0 <= xi < _N and 0 <= zi < _N and -64 <= y <= 319):
        return 'frei'
    thr, hi = _owner_tab()
    return 'gelaende' if y <= thr[zi, xi] else OWNERS[hi[zi, xi]]


def grenzstreifen():
    """Spalten (x, z), auf denen kein Ringmodul baut: Mauerbaender samt 2 Bloecken Abstand, Torvorplaetze, Rampen,
    Felsnase mit Rand, Bergwand in der Stadt mit 2,5 Bloecken Rand. Gehoeren dem Gelaende (Felsnasenkrone und
    Rath Dinen darueber: zitadelle)."""
    zi, xi = np.nonzero(_GRENZ)
    return {(int(CX - WIN + a), int(CZ - WIN + b)) for a, b in zip(xi, zi)}


def ring_von(x, z):
    """Ring 1 bis 7 (Mauerband zaehlt zum inneren Ring), 0 ausserhalb der Ringmauer 1, im Berg oder ausserhalb des Fensters."""
    xi, zi = x - CX + WIN, z - CZ + WIN
    if not (0 <= xi < _N and 0 <= zi < _N):
        return 0
    return int(_RING[zi, xi])


def in_felsnase(x, z):
    xi, zi = x - CX + WIN, z - CZ + WIN
    return bool(0 <= xi < _N and 0 <= zi < _N and _SPUR[zi, xi])


def im_berg(x, z, flanke=False):
    """Hinter der Fusslinie der Bergwand (Fels, gelaende). Mit flanke=True auch der Uebergang der Bergwand ins
    Vorland neben der Stadt. Nur dort gibt es im Fenster Stufen ueber 3 Bloecke; gelaende setzt sie als Fels."""
    xi, zi = x - CX + WIN, z - CZ + WIN
    if not (0 <= xi < _N and 0 <= zi < _N):
        return False
    if flanke:
        ZIEL()
        if _CACHE['hang'][zi, xi]:
            return True
    return bool(_BERG[zi, xi])


im_sattel = im_berg          # alter Name aus Fassung 1 (Sattel ist jetzt Teil der Bergwand)


def ist_felswand(x, z):
    """Spalte gehoert zur Bergwand und grenzt an eine tiefere Spalte (sichtbare Felsflaeche, nicht Gras)."""
    if not im_berg(x, z, flanke=True):
        return False
    h = ziel_hoehe(x, z)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        try:
            if h - ziel_hoehe(x + dx, z + dz) >= 2:
                return True
        except ValueError:
            pass
    return False


# ------------------------------------------------------------------ Laternenraster
def _laternen():
    Z = ZIEL()
    parz = _maske([p['poly'] for p in PARZELLEN], 1)
    wz = _maske([w['footprint'] for k, w in WAHRZEICHEN.items() if k not in ('zitadelle', 'rath_dinen')], 1)
    sperr = parz | wz
    rampen = np.zeros((_N, _N), bool)
    for r in RINGE[1:]:
        rp = r['rampe']
        rampen |= (_RHO >= rp['rho_innen'] - 0.5) & (_RHO <= rp['rho_aussen'] + 2) & _arc_mask(rp['winkel_von'], rp['winkel_ende'])
    out = []
    belegt = []

    def frei(u, w, rmin=4.0):
        return all((u - a) ** 2 + (w - b) ** 2 > rmin * rmin for (a, b) in belegt)

    def setze(u, w, art, weg=None, platz=None):
        zi, xi = _idx(u, w)
        if not (0 <= xi < _N and 0 <= zi < _N):
            return False
        x, z = CX - WIN + xi, CZ - WIN + zi
        y = int(Z[zi, xi])
        belegt.append((u, w))
        out.append(dict(x=x, z=z, y=y, art=art, weg=weg, platz=platz, modul=owner(x, y + 1, z)))
        return True

    for wi, pl in enumerate(WEGE):
        # Punkte im Abstand LATERNE_ABSTAND entlang der Linie, am Rand der Gasse (Seite weg von der Mitte)
        seg = [(a, b) for (a, b) in zip(pl[:-1], pl[1:]) if a != b]
        lang = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in seg)
        n = max(2, int(math.ceil(lang / LATERNE_ABSTAND)) + 1)
        ziele = np.linspace(0, lang, n)
        acc, si = 0.0, 0
        for t in ziele:
            while si < len(seg) - 1 and acc + math.hypot(seg[si][1][0] - seg[si][0][0], seg[si][1][1] - seg[si][0][1]) < t:
                acc += math.hypot(seg[si][1][0] - seg[si][0][0], seg[si][1][1] - seg[si][0][1]); si += 1
            (au, aw), (bu, bw) = seg[si]
            L = math.hypot(bu - au, bw - aw)
            q = min(max((t - acc) / L, 0), 1)
            pu, pw = au + (bu - au) * q, aw + (bw - aw) * q
            if not frei(pu, pw):
                continue
            zi, xi = _idx(pu, pw)
            if _SPUR[zi, xi] and wi < 7:
                setze(pu, pw, 'tunnel', weg=wi)                    # haengend unter der Tunneldecke, Mitte
                continue
            nu, nw = -(bw - aw) / L, (bu - au) / L
            if nu * pu + nw * pw < 0:
                nu, nw = -nu, -nw
            art = 'rampe' if rampen[zi, xi] else ('zufahrt' if wi == 7 else ('fels' if wi == 8 else 'strasse'))
            for off in ((2.0, -2.0, 0.0) if wi != 8 else (0.0,)):
                cu, cw = pu + nu * off, pw + nw * off
                ci, cx_ = _idx(cu, cw)
                if not sperr[ci, cx_]:
                    setze(cu, cw, art, weg=wi)
                    break
    for p in PLAETZE:
        c = sorted(zellen(p['poly']))
        for (x, z) in c:
            u, w = x - CX + 0.5, z - CZ + 0.5
            if (x - CX) % LATERNE_ABSTAND == 4 and (z - CZ) % LATERNE_ABSTAND == 4 and frei(u, w) and not sperr[_idx(u, w)]:
                setze(u, w, 'platz', platz=p['name'])
        # Luecken schliessen: jede Platzzelle hoechstens 6,5 Bloecke von einer Laterne
        for (x, z) in c:
            u, w = x - CX + 0.5, z - CZ + 0.5
            if frei(u, w, 6.5) and not sperr[_idx(u, w)]:
                setze(u, w, 'platz', platz=p['name'])
    return out


class _Lazy(list):
    """Liste, die beim ersten Zugriff gefuellt wird (braucht natur(), also erzeuge.py beim allerersten Lauf)."""
    def _f(self):
        if not self._voll:
            self._voll = True
            self.extend(_laternen())

    def __init__(self):
        super().__init__(); self._voll = False

    def __iter__(self):
        self._f(); return super().__iter__()

    def __len__(self):
        self._f(); return super().__len__()

    def __getitem__(self, i):
        self._f(); return super().__getitem__(i)


LATERNEN_RASTER = _Lazy()


# ------------------------------------------------------------------ Draufsicht
def draufsicht(pfad=None, s=2):
    from PIL import Image, ImageDraw
    pfad = pfad or os.path.join(HIER, 'out', 'mt_geom_draufsicht.png')
    Z = ZIEL()
    thr, hi = _owner_tab()
    farbe = {0: (150, 140, 128), 1: (214, 190, 120), 2: (196, 150, 196), 3: (235, 235, 240), 4: (120, 160, 90)}
    rgb = np.zeros((_N, _N, 3), float)
    for k, c in farbe.items():
        rgb[hi == k] = c
    rgb[_GRENZ & ~_SPUR] = (125, 118, 110)
    rgb[_BERG & ~_maske([WAHRZEICHEN['rath_dinen']['footprint']])] = (95, 92, 90)
    rgb[_SPUR] = (225, 222, 215)
    gy, gx = np.gradient(Z.astype(float))
    sh = np.clip(1.0 - 0.10 * (gx + gy), 0.45, 1.3)[..., None]
    hz = (0.65 + 0.45 * (Z - Z.min()) / max(1, Z.max() - Z.min()))[..., None]
    rgb = np.clip(rgb * sh * hz, 0, 255).astype(np.uint8)
    im = Image.fromarray(rgb).resize((_N * s, _N * s), Image.NEAREST)
    dr = ImageDraw.Draw(im)

    def P(u, w):
        return ((u + WIN) * s, (w + WIN) * s)
    for p in PARZELLEN:
        dr.polygon([P(*q) for q in p['poly']], outline=(60, 40, 20))
    for pl in PLAETZE:
        dr.polygon([P(*q) for q in pl['poly']], outline=(255, 200, 0))
    for i, pl in enumerate(WEGE):
        dr.line([P(*q) for q in pl], fill=(200, 30, 30) if i == 0 else ((240, 140, 40) if i < 7 else (160, 90, 40)),
                width=3 if i == 0 else 2)
    dr.line([P(*q) for q in BERGWAND['fuss']], fill=(40, 40, 40), width=1)
    for name, wz in WAHRZEICHEN.items():
        dr.polygon([P(*q) for q in wz['footprint']], outline=(0, 60, 200))
        c = np.mean(np.asarray(wz['footprint'], float), 0)
        dr.text(P(c[0] - 8, c[1] - 2), name, fill=(0, 0, 120))
    for r in RINGE:
        u, w = _uw(r['radius'] - r['mauer_d'] / 2.0, r['tor_winkel'])
        dr.ellipse([P(u - 3, w - 3), P(u + 3, w + 3)], outline=(255, 0, 0), width=2)
        dr.text(P(u + 4, w - 4), 'Tor %d' % r['idx'], fill=(150, 0, 0))
    for L in LATERNEN_RASTER:
        u, w = L['x'] - CX + 0.5, L['z'] - CZ + 0.5
        dr.rectangle([P(u - 0.8, w - 0.8), P(u + 0.8, w + 0.8)], fill=(255, 240, 0))
    fu, fw = WAHRZEICHEN['rath_dinen']['fen_hollen']
    dr.text(P(fu + 3, fw - 3), 'Fen Hollen', fill=(255, 255, 255))
    dr.text((8, 8), 'Minas Tirith Fassung 2  Mitte %d / %d  BASE %d  Norden oben  Bergwand bis Y %d' %
            (CX, CZ, BASE, int(Z.max())), fill=(0, 0, 0))
    leg = [('gelaende', (125, 118, 110)), ('Bergwand', (95, 92, 90)), ('ringe_1_3', farbe[1]), ('ringe_4_6', farbe[2]),
           ('zitadelle', farbe[3]), ('umland', farbe[4]), ('Felsnase', (225, 222, 215)), ('Laterne', (255, 240, 0))]
    for i, (t, c) in enumerate(leg):
        dr.rectangle([8, 24 + 16 * i, 20, 36 + 16 * i], fill=c, outline=(0, 0, 0))
        dr.text((26, 24 + 16 * i), t, fill=(0, 0, 0))
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    im.save(pfad)
    return pfad


if __name__ == '__main__':
    print('Parzellen:', len(PARZELLEN), ' je Ring:', [sum(p['ring'] == k for p in PARZELLEN) for k in range(1, 7)])
    for r in RINGE:
        print('Ring %d: R %d  Y %d  Mauer %d/%d  Tor %+.0f Grad  Breite am Fuss %.0f' % (
            r['idx'], r['radius'], r['plattform_y'], r['mauer_h'], r['mauer_d'], math.degrees(r['tor_winkel']), r['breite_am_fuss']))
    print('Laternen:', len(LATERNEN_RASTER), ' Zielhoehe max', int(ZIEL().max()))
    print(draufsicht())
