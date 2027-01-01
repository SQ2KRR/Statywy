# SPDX-License-Identifier: MIT
"""Drukowane pokrętła na nakrętkę albo łeb śruby; wspólne dla statywów i elementów systemowych. Jednostki: mm.

`z` opisuje pokrętło: `klucz` i `nak` (szerokość i wysokość nakrętki), `wys`, `szer` (średnica), `otwor`, `rodzaj`, `zeby`, `relief`.
Druk: dnem na stole, gniazdo nakrętki od góry.
"""
import math

import Part

from stw_bryly import V, bryla, graniastoslup, obrocony, pudlo, szesciokat, walec, wieloscian
from statywy_wymiary import PIERW3, TRYBY

RAMIONA = {'Dwuramienny': 2, 'Trójramienny': 3, 'Pięcioramienny': 5}
FAZA = .8


def fazuj(s, r=FAZA):
    """Fazy na krawędziach obu płaskich ścian; gdy się nie da, zostawia ostre."""
    dol, gora = s.BoundBox.ZMin, s.BoundBox.ZMax
    krawedzie = [e for e in s.Edges if all(min(abs(v.Point.z-dol), abs(v.Point.z-gora)) < 1e-5 for v in e.Vertexes)]
    try:
        t = s.makeChamfer(r, krawedzie)
        return t if t.isValid() and t.Volume < s.Volume else s
    except Exception:   # OCCError albo CADKernelError, zależnie od wydania FreeCAD
        return s


def karby(r, h, ile=24, glebokosc=.9):
    """Pionowe rowki chwytne na obwodzie walca."""
    rowek = graniastoslup([V(r-glebokosc, 0, -1), V(r+.5, -glebokosc-.5, -1), V(r+.5, glebokosc+.5, -1)], V(0, 0, h+2))
    return Part.Compound([obrocony(rowek, i*360/ile) for i in range(ile)])


def gwiazda(ile, R, r, koniec, h):
    """Pokrętło o `ile` zaokrąglonych ramionach połączonych wklęsłymi łukami, które leżą w palcach. None, gdy łuki się nie mieszczą.

    `r` to najmniejszy promień w zagłębieniu, potrzebny na nakrętkę, a `koniec` promień czubka ramienia.
    """
    d, pol = R-koniec, math.pi/ile
    mianownik = 2*(koniec-r+d*math.cos(pol))
    if mianownik < .5:
        return None
    # Promień łuku styczny do dwóch sąsiednich czubków i do okręgu o promieniu r.
    rv = (d*d+r*r-2*d*r*math.cos(pol)-koniec*koniec)/mianownik
    if rv <= .5:
        return None
    def punkt(promien, kat):
        return V(promien*math.cos(kat), promien*math.sin(kat), 0)
    krawedzie = []
    for i in range(ile):
        a = 2*pol*i
        czubek, nastepny, wglebienie = punkt(d, a), punkt(d, a+2*pol), punkt(r+rv, a+pol)
        styki = [c+(wglebienie-c)*(koniec/(koniec+rv)) for c in (czubek, nastepny)]
        # Punkt, w którym łuk czubka styka się z zagłębieniem po drugiej stronie ramienia, leży symetrycznie względem jego osi.
        drugi = obrocony(Part.Vertex(styki[1]), -360/ile).Point
        krawedzie.append(Part.Arc(drugi, punkt(R, a), styki[0]).toShape())
        krawedzie.append(Part.Arc(styki[0], punkt(r, a+pol), styki[1]).toShape())
    return Part.Face(Part.Wire(krawedzie)).extrude(V(0, 0, h))


def ramiona_proste(ile, R, r, h):
    koniec = max(1.5, min(2.5, (R-r)/2))
    ramie = walec(koniec, h, x=R-koniec).fuse(pudlo(0, -koniec, 0, R-koniec, 2*koniec, h))
    return walec(r, h).fuse([obrocony(ramie, i*360/ile) for i in range(ile)])


def ramienne(ile, R, r, h):
    s = gwiazda(ile, R, r, max(2., min(4., .24*R)), h)
    return fazuj((s or ramiona_proste(ile, R, r, h)).removeSplitter())


def skrzydelkowe(R, r, h):
    """Motylek: dwa skrzydełka przy okrągłej piaście."""
    s = walec(r, h).fuse([walec(2.5, h, x=znak*(R-2.5)) for znak in (-1, 1)]+[pudlo(-R+2.5, -2.5, 0, 2*R-5, 5, h)])
    return fazuj(s.removeSplitter(), .6)


def moletowane(p, R, r, h, zeby, relief):
    """Trójkątne ścianki tworzą krzyżujące się ukośne grzbiety."""
    liczba = max(12, 2*round(zeby/2)) if zeby else 36      # parzysta, bo zęby układają się w szachownicę
    glebokosc = min(relief or .55, (R-r)/2)
    poziomy = max(2, round(h/1.5))
    if p.get('_tryb', TRYBY[0]) != TRYBY[0]:
        glebokosc = min(glebokosc, h/poziomy*math.tan(math.radians(p['KatNawisu']))*.85)
    def punkt(i, j):
        promien, kat = R-glebokosc*((i+j) % 2), i*2*math.pi/liczba
        return V(promien*math.cos(kat), promien*math.sin(kat), h*j/poziomy)
    pietra = [[punkt(i, j) for i in range(liczba)] for j in range(poziomy+1)]
    sciany = [pietra[0][::-1], pietra[-1]]
    for A, B in zip(pietra, pietra[1:]):
        for i in range(liczba):
            j = (i+1) % liczba
            sciany += [[A[i], A[j], B[i]], [A[j], B[j], B[i]]] if A[i].Length > A[j].Length else [[A[i], A[j], B[j]], [A[i], B[j], B[i]]]
    return wieloscian(sciany)


def zebrowane(R, r, h, zeby, relief):
    """Pionowe żebra chwytowe nie wymagają podpór."""
    liczba = max(6, zeby) if zeby else 12
    glebokosc = min(relief or 1.2, (R-r)/2)
    promienie = [R if i % 2 == 0 else R-glebokosc for i in range(2*liczba)]
    return graniastoslup([V(q*math.cos(i*math.pi/liczba), q*math.sin(i*math.pi/liczba), 0) for i, q in enumerate(promienie)], V(0, 0, h))


def motylek(p, z):
    """Pokrętło wybranego rodzaju z gniazdem na nakrętkę i otworem na śrubę."""
    r, h, rodzaj = z['klucz']/PIERW3+1.5, z['wys'], z.get('rodzaj', 'Motylek')
    R = z.get('szer', p.get('MotylekSzer', 20.))/2
    zeby, relief = int(round(z.get('zeby') or 0)), z.get('relief') or 0
    if rodzaj == 'Motylek':
        s = skrzydelkowe(R, r, h)
    elif rodzaj in RAMIONA:
        s = ramienne(RAMIONA[rodzaj], R, r, h)
    elif rodzaj == 'Moletowany':
        s = moletowane(p, R, r, h, zeby, relief)
    else:
        s = zebrowane(R, r, h, zeby, relief)
    s = s.cut(szesciokat(z['klucz']+2*p['LuzNakretki'], z['nak']+1, h-z['nak']))
    return bryla(s.cut(walec(z['otwor']/2, h+2, z=-1)), 'motylek')
