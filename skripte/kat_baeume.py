"""Elemente: Baumarten aus elemente.py als Katalogeintraege (je Art 16 Varianten)."""
import elemente
from katalog import elem, KAT

NAMEN = {'oak': 'Eiche', 'beech': 'Buche', 'birch': 'Birke', 'willow': 'Weide', 'spruce': 'Fichte', 'pine': 'Kiefer', 'ancient': 'Uralter Baum',
         'cypress': 'Zypresse', 'olive': 'Olivenbaum', 'stonepine': 'Pinie', 'palm': 'Palme', 'dead': 'Toter Baum', 'jungle': 'Urwaldriese', 'baobab': 'Affenbrotbaum', 'acacia': 'Schirmakazie', 'bamboo': 'Bambushain', 'banyan': 'Banyan (Wuergefeige)', 'cherry': 'Kirschbaum', 'blossom': 'Bluetenbaum'}


def _reg(art):
    @elem('Baeume', 'Baum: %s' % NAMEN.get(art, art), elemente.ANZAHL, 'Baumart %s, Varianten mit Schiefwuchs, asymmetrischer Krone und Wurzelanlaeufen.' % art)
    def baum(v, i, art=art):
        t = elemente.baum_varianten(art)[i % elemente.ANZAHL]
        for p, b in t.items(): v.b[p] = b


for _a in elemente.ARTEN: _reg(_a)
