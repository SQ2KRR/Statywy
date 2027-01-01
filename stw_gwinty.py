# SPDX-License-Identifier: MIT
"""Gwinty wycinane z brył: gniazdo G 1/2, śruby drukowane i gwinty przejściówek. Jednostki: mm.

Działania na powierzchniach śrubowych bywają w OpenCASCADE kapryśne: przy niektórych wymiarach zwracają pustą bryłę
albo po cichu niczego nie wycinają. Dlatego każdy wynik jest sprawdzany i w razie potrzeby liczony ponownie z wymiarem
przesuniętym o setne części milimetra.
"""
import math

import Part

from stw_bryly import V, szesciokat, walec
from statywy_wymiary import GWINT_DZ, GWINT_SKOK
from stw_jezyk import T


def helisa(skok, wysokosc, promien):
    """Linia śrubowa z osobną krawędzią na każdy zwój.

    `Part.makeHelix` daje jedną krawędź na całą długość. Bryła z niej wygląda poprawnie, ale przy części
    długości cięcie w FreeCAD 26.3 po cichu niczego nie wycina. Zero na końcu to kąt stożka: bez niego
    `makeLongHelix` zwęża się o 1°.
    """
    return Part.Wire(Part.makeLongHelix(skok, wysokosc, promien, 0.).Edges)


# Śruba statywu foto wystaje około 5 mm, więc przy grubszym dnie nie dosięgłaby nakrętki.
DNO_POD_NAKRETKA = 2.


def gniazdo_nakretki_foto(wysokosc):
    """Narzędzie na kupną nakrętkę 1/4"-20 i śrubę statywu: spód części na z = 0, statyw poniżej.

    Nakrętkę wkłada się od góry, bo śruba ciągnie ją w dół i z kieszeni otwartej od spodu by ją wyrwała.
    """
    return szesciokat(11.45, wysokosc, DNO_POD_NAKRETKA).fuse(walec(3.4, wysokosc, z=-.5))


def narzedzia_gwintu(luz, dol, gora):
    """Bryły do wycięcia gniazda G 1/2: otwór, bruzda gwintu i fazy wejściowe."""
    wys = .640327*GWINT_SKOK
    rmax = GWINT_DZ/2+luz
    rmin = rmax-wys
    tg = math.tan(math.radians(27.5))   # Whitworth: 55°, wierzchołek i dno ścięte do P/6
    zapas = .15
    linia = helisa(GWINT_SKOK, gora-dol+2*GWINT_SKOK, rmin)
    pol_dna, pol_otwarcia = GWINT_SKOK/12, GWINT_SKOK*5/12+zapas*tg
    profil = [V(rmin-zapas, 0, -pol_otwarcia), V(rmax, 0, -pol_dna), V(rmax, 0, pol_dna), V(rmin-zapas, 0, pol_otwarcia)]
    bruzda = linia.makePipeShell([Part.makePolygon(profil+[profil[0]])], True, True)
    bruzda.translate(V(0, 0, dol-GWINT_SKOK))
    f = wys+.4
    fazy = [Part.makeCone(rmin+f, rmin, f, V(0, 0, gora), V(0, 0, -1)), Part.makeCone(rmin+f, rmin, f, V(0, 0, dol))]
    return [walec(rmin, 400, z=-200), bruzda]+fazy


def _wytnij_narzedzia(s, narzedzia, ogranicznik):
    """Wynik cięcia albo None. Część wydań FreeCAD zgłasza wyjątek tam, gdzie inne oddają wadliwą bryłę."""
    otwor, bruzda, *fazy = [n if ogranicznik is None else n.common(ogranicznik) for n in narzedzia]
    try:
        gladki = s.cut(otwor)
        wynik = gladki.cut(bruzda)
        # Cięcie bez błędu to za mało: zwoje muszą naprawdę zniknąć z materiału.
        if gladki.Volume-wynik.Volume < .5*gladki.common(bruzda).Volume or wynik.Volume >= gladki.Volume-1:
            return None
        for faza in fazy:
            wynik = wynik.cut(faza)
        return wynik if wynik.isValid() else None
    except Exception:   # OCCError albo CADKernelError; klasa zależy od wydania FreeCAD
        return None


def wytnij_gwint(s, luz, dol, gora, ogranicznik=None):
    """Wycina gniazdo G 1/2 o zadanym luzie promieniowym.

    Przy niektórych wartościach luzu (np. dokładnie 0,30 mm w podstawie statywu) krawędzie fazy i bruzdy
    wypadają w OpenCASCADE na sobie i cięcie się nie udaje. Wtedy luz przesuwa się o kilka tysięcznych
    milimetra, czyli wielokrotnie mniej niż dokładność druku.
    """
    for poprawka in (0., .004, -.004, .008, -.008):
        wynik = _wytnij_narzedzia(s, narzedzia_gwintu(luz+poprawka, dol, gora), ogranicznik)
        if wynik is not None:
            return wynik
    raise ValueError(T('Nie udało się wyciąć gwintu G 1/2. Zmień luz gwintu o 0,05 mm.'))


def zwoj(r_dna, skok, h, wierzch, zbocze, dlugosc):
    """Zwój gwintu jako bryła śrubowa od z = −skok do z = dlugosc+skok, do połączenia z rdzeniem albo wycięcia."""
    pol = wierzch/2+(h+.15)*math.tan(math.radians(zbocze))
    profil = [V(r_dna-.15, 0, -pol), V(r_dna+h, 0, -wierzch/2), V(r_dna+h, 0, wierzch/2), V(r_dna-.15, 0, pol)]
    linia = helisa(skok, dlugosc+2*skok, r_dna)
    bryla_zwoju = linia.makePipeShell([Part.makePolygon(profil+[profil[0]])], True, True)
    bryla_zwoju.translate(V(0, 0, -skok))
    return bryla_zwoju


def objetosc_bruzdy(g, dlugosc):
    """Ile materiału musi zniknąć z pręta na tej długości (twierdzenie Pappusa)."""
    h, tg = g['h'], math.tan(math.radians(g['zbocze']))
    dno, gora = max(.1, g['skok']-g['wierzch']-2*h*tg), g['skok']-g['wierzch']
    srodek = g['d']/2-h+h*(dno+2*gora)/(3*(dno+gora))
    return h*(dno+gora)/2*2*math.pi*srodek*dlugosc/g['skok']


def bruzda(g, r, z0, z1):
    """Bruzda między zwojami jako bryła śrubowa od z0 do z1; jej środek zaczyna się na kącie 0 na wysokości z0."""
    h, skok = g['h'], g['skok']
    tg = math.tan(math.radians(g['zbocze']))
    dno = max(.05, skok-g['wierzch']-2*h*tg)/2            # połowa płaskiego dna bruzdy
    # Bruzda wystaje ponad wierzchołek, ale węziej niż skok: gdy sąsiednie zwoje bryły zachodzą na siebie,
    # OpenCASCADE gubi się przy cięciu. Tak psuła się śruba M12 przy blacie grubszym niż 45 mm.
    ponad = min(.2, (g['wierzch']-.06)/(2*tg))
    wylot = (skok-g['wierzch'])/2+ponad*tg
    profil = [V(r-h, 0, -dno), V(r+ponad, 0, -wylot), V(r+ponad, 0, wylot), V(r-h, 0, dno)]
    linia = helisa(skok, z1-z0, r-h)
    wynik = linia.makePipeShell([Part.makePolygon(profil+[profil[0]])], True, True)
    wynik.translate(V(0, 0, z0))
    return wynik


def gwint_zewnetrzny(g, dlugosc):
    """Pręt z gwintem od z = 0 do z = dlugosc; środek bruzdy na kącie 0 wypada na wysokościach k·skok.

    Cięcie bryłą śrubową bywa w OpenCASCADE kapryśne: przy niektórych długościach zwraca pustą bryłę.
    Dlatego wynik jest sprawdzany (jedna poprawna bryła i ubytek zgodny z obliczoną objętością bruzdy),
    a w razie niepowodzenia cięcie powtarza się na dłuższym pręcie albo z promieniem przesuniętym o setne części mm.
    """
    r, skok = g['d']/2, g['skok']
    zwoje = objetosc_bruzdy(g, dlugosc)
    for poprawka in (0., .02, -.02, .05):
        rowek = bruzda(g, r+poprawka, -skok, dlugosc+skok)
        for pret in (walec(r, dlugosc+2*skok, z=-skok), walec(r, dlugosc)):
            s = pret.cut(rowek).common(walec(r+1, dlugosc))
            if s.isValid() and len(s.Solids) == 1 and zwoje*.9 < math.pi*r*r*dlugosc-s.Volume < zwoje*1.1:
                return s
    raise ValueError(T('Nie udało się zbudować gwintu śruby.'))
