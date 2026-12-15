"""Baumgarten: flache Testwelt mit allen Baumarten und allen Varianten in einem Raster (Reihe = Art, Spalte = Variante).
Aufruf: python baumgarten.py Ausgabeordner   (schreibt region/r.0.0.mca und level.dat)"""
import os, sys, numpy as np
import erzeuge as E

Y = 70
def main(out):
    n = E.NREG
    bx, bz = np.meshgrid(np.arange(n) - E.MARG + 0.5, np.arange(n) - E.MARG + 0.5)
    z = np.zeros((n, n))
    A = dict(S=np.full((n, n), Y, np.int32), cls=np.full((n, n), 24, np.int32), bio=np.zeros((n, n), np.int32),
             wl=np.full((n, n), -999, np.int32), wlev=np.zeros((n, n), np.int8), ft=np.full((n, n), -999, np.int32),
             lava=np.zeros((n, n), bool), slope=z.copy(), bx=bx, bz=bz, fr=z.copy(), fb=z.copy(), lk=z.copy(), tb=z.copy() + .2,
             rf=z.copy(), sf=z.copy(), wnear=np.full((n, n), -999, np.int32), soil=np.ones((n, n), bool))
    show = []
    for r, art in enumerate(E.SPECIES):
        for v in range(len(E.TEMPL[art])):
            show.append((40 + 22 * v, 40 + 22 * r, art, v))
    A['show'] = show
    A['bio'][:] = 0
    os.makedirs(os.path.join(out, 'region'), exist_ok=True)
    chunks = {(cx, cz): E.build_chunk(A, cx, cz, 0, 0, 0) for cz in range(32) for cx in range(32)}
    E.write_region(os.path.join(out, 'region', 'r.0.0.mca'), chunks)
    print('Baumgarten geschrieben:', out, ' Raster: Reihe = Art (', ', '.join(E.SPECIES), '), Spalte = Variante 0 bis 15')
    print('Erster Baum bei x=%d z=%d, Abstand 22 Bloecke, Boden Y %d' % (40, 40, Y))

if __name__ == '__main__':
    main(sys.argv[1])
