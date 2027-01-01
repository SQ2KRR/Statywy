# SPDX-License-Identifier: MIT
"""Płaskie wzory odciążające, wspólne dla obu statywów: trójkąty kratownicy i kieszenie między szprychami. Jednostki: mm."""
import math

import Part

from stw_bryly import obrocony, obrotowa, odsun, warstwy

SCIECIE = 1.8                                  # ostry karb w żebrze to miejsce, od którego zaczyna się pęknięcie
NAJDLUZSZY_MOSTEK = 12.


def scietny(punkty, c=SCIECIE):
    """Wielokąt z narożami ściętymi na długości `c`."""
    wynik = []
    for i, (x, y) in enumerate(punkty):
        for u, v in (punkty[i-1], punkty[(i+1) % len(punkty)]):
            t = min(.45, c/max(1e-6, math.hypot(u-x, v-y)))
            wynik.append((x+(u-x)*t, y+(v-y)*t))
    return wynik


def trojkaty(x0, x1, dol, gora, zebro, sciecie=SCIECIE):
    """Okna kratownicy w pasie między krzywymi `dol(x)` i `gora(x)`, na przemian wierzchołkiem w górę i w dół.

    Między sąsiednimi oknami zostaje żebro grubości `zebro`, a obok pasa nic: jego brzegi są już krawędziami okien.
    """
    wysokosc = gora((x0+x1)/2)-dol((x0+x1)/2)
    # Nieparzysta liczba pól: na obu końcach trójkąt stoi podstawą na tym samym brzegu.
    ile = max(3, round((x1-x0)/(.75*wysokosc))) | 1
    skok, z = (x1-x0)/(ile+1), zebro/2
    okna = []
    for i in range(ile):
        a, b, c = (x0+(i+k)*skok for k in (0, 1, 2))
        trojkat = [(a, dol(a)-z), (c, dol(c)-z), (b, gora(b)+z)] if i % 2 == 0 else [(c, gora(c)+z), (a, gora(a)+z), (b, dol(b)-z)]
        okna.append(scietny(odsun(trojkat, -z), sciecie))
    return okna


def szprychy(r0, r1, ile=8, szprycha=3.2, glebokosc=1.4):
    """Płytkie kieszenie między pierścieniami o promieniach r0 i r1, wcięte w płaszczyznę z = 0; None, gdy jest za wąsko.

    Płyta leży w druku tą stroną na stole, więc strop kieszeni to mostek. Szeroki pas dzielimy pierścieniem, żeby mostki były krótkie.
    """
    rzedy = max(1, math.ceil((r1-r0)/NAJDLUZSZY_MOSTEK))
    szer = (r1-r0-(rzedy-1)*szprycha)/rzedy
    if szer < 4:
        return None
    granice = [(r0+i*(szer+szprycha), r0+i*(szer+szprycha)+szer) for i in range(rzedy)]
    # Szprycha ma stałą szerokość, więc przy środku zajmuje większy kąt.
    if math.pi/ile-szprycha/2/r0 <= .05:
        return None
    kieszenie = [warstwy(_wycinek(a, b, ile, szprycha), [(-glebokosc, -.6), (.6-glebokosc, 0), (1, 0)]) for a, b in granice]
    return Part.Compound([obrocony(k, 360/ile*(i+.5)) for k in kieszenie for i in range(ile)])


def _wycinek(r0, r1, ile, szprycha):
    """Wycinek pierścienia między dwiema szprychami."""
    k0, k1 = (math.pi/ile-szprycha/2/r for r in (r0, r1))
    return _luk(r1, -k1, k1)+_luk(r0, k0, -k0)


def _luk(r, k0, k1):
    return [(r*math.cos(k0+(k1-k0)*i/4), r*math.sin(k0+(k1-k0)*i/4)) for i in range(5)]


def kregi(promienie, szer=1., glebokosc=.8):
    """Współśrodkowe rowki w płaszczyźnie z = 0."""
    return Part.Compound([obrotowa([(r, 1), (r, -glebokosc), (r+szer, -glebokosc), (r+szer, 1)]) for r in promienie])
