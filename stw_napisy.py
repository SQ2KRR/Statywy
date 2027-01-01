# SPDX-License-Identifier: MIT
"""Litery i dwukolorowe tabliczki do druku. Krój jest w `stw_napisy_znaki`."""
import math

import Part

from stw_bryly import V, odsun, prostokat, warstwy
from stw_napisy_znaki import MOSTEK, MOSTKI, PIORO, bez_nieznanych, lamane, rozklad, wysokosc_liter

def _slad_piora(a, b, pol):
    """Obrys kreski narysowanej ośmiokątnym piórem: wszystkie dozwolone kierunki mają tę samą grubość."""
    t = pol*math.tan(math.pi/8)
    pioro = [(-t, -pol), (t, -pol), (pol, -t), (pol, t), (t, pol), (-t, pol), (-pol, t), (-pol, -t)]
    if a == b:
        return [(a[0]+x, a[1]+y) for x, y in pioro]
    kier = (b[0]-a[0], b[1]-a[1])
    # Bok pióra należy do końca kreski, w którego stronę patrzy.
    przod = [x*kier[0]+y*kier[1] > 1e-9 for x, y in pioro]
    return [(p[0]+x, p[1]+y) for (x, y), z_przodu in zip(pioro, przod) for p in [b if z_przodu else a]]


def sciana(punkty):
    pts = [V(x, y, 0) for x, y in punkty]
    return Part.Face(Part.makePolygon(pts+[pts[0]]))


def litery(tekst, wys, pogrubienie=0.):
    """Ściany liter o łącznej wysokości `wys`, wyśrodkowane w początku układu; `pogrubienie` dodaje się z każdej strony."""
    kratka = wys/(6+PIORO)
    pol = PIORO/2+pogrubienie/kratka
    znaki, szer = rozklad(tekst)
    wynik = []
    for znak, x0 in znaki:
        slady = [sciana(_slad_piora(a, b, pol)) for kreska in lamane(znak) for a, b in zip(kreska, kreska[1:])]
        litera = slady[0].fuse(slady[1:]).removeSplitter() if len(slady) > 1 else slady[0]
        przerwy = [prostokat(MOSTEK-2*pogrubienie/kratka, 2.8, 0., int(p[0]), int(p[1])) for p in MOSTKI.get(znak, '').split()]
        litera = litera.cut([sciana(p) for p in przerwy]) if przerwy else litera
        litera.translate(V(x0+PIORO/2-szer/2, -3, 0))
        wynik += litera.Faces
    m = Part.Compound(wynik)
    m.scale(kratka)
    return m.Faces


# ---------------------------------------------------------------- tabliczka

RAMKA, GRUBOSC_TLA, GRUBOSC_SPODU, PONAD = 1.6, 1.4, 1.0, .4     # szerokość obwódki, tło, spód napisu, o ile litery wystają nad tło


def grubosc_tabliczki():
    return GRUBOSC_SPODU+GRUBOSC_TLA+PONAD


def tabliczka(tekst, szer, wys, luz=.15):
    """Dwukolorowa tabliczka z dwóch części po jednym kolorze: (tło, napis z obwódką). Obie drukują się na płasko.

    Litery i obwódka wyrastają ze spodniej płytki, a tło z oknami na litery nakłada się na nią z góry.
    """
    tekst = bez_nieznanych(tekst)
    obrys = prostokat(szer, wys, min(szer, wys)*.22)
    pole = odsun(obrys, -RAMKA)
    wierzch = grubosc_tabliczki()
    spod = warstwy(obrys, [(0, -.3), (.3, 0), (wierzch-.4, 0), (wierzch, -.4)])
    napis = spod.cut(warstwy(pole, [(GRUBOSC_SPODU, 0), (wierzch+1, 0)]))
    tlo = warstwy(pole, [(GRUBOSC_SPODU, -luz-.3), (GRUBOSC_SPODU+.3, -luz), (GRUBOSC_SPODU+GRUBOSC_TLA, -luz)])
    if not tekst:
        return tlo, napis
    h = wysokosc_liter(tekst, szer-2*RAMKA-3, wys-2*RAMKA-2.4)
    napis = napis.fuse([s.extrude(V(0, 0, wierzch-GRUBOSC_SPODU+.2)).translated(V(0, 0, GRUBOSC_SPODU-.2)) for s in litery(tekst, h)])
    okna = [s.extrude(V(0, 0, GRUBOSC_TLA+2)).translated(V(0, 0, GRUBOSC_SPODU-1)) for s in litery(tekst, h, luz)]
    return tlo.cut(Part.Compound(okna)), napis.removeSplitter()
