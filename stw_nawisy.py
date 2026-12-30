# SPDX-License-Identifier: MIT
"""Ocena geometryczna nawisów. Nie zastępuje planowania warstw i mostków w slicerze."""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class Ocena:
    pole_nawisow: float
    pole_styku: float
    sciany: tuple

def ocen(bryla, kat, tolerancja=.03):
    """Kąt od pionu: pionowa ściana 0°, poziomy sufit 90°.
    Trójkąty stykające się ze stołem nie wymagają podpór.
    Nie rozpoznajemy mostków ani wpływu sąsiednich części.
    """
    z0 = bryla.optimalBoundingBox(False,False).ZMin
    prog = -math.sin(math.radians(kat)) - 1e-6
    pole, styk, sciany = 0., 0., []
    for i, sciana in enumerate(bryla.Faces):
        punkty, trojkaty = sciana.tessellate(.10)
        ryzyko = 0.
        for j,k,l in trojkaty:
            a,b,c = punkty[j],punkty[k],punkty[l]
            n = (b-a).cross(c-a)
            dl = n.Length
            if dl < 1e-10 or n.z/dl >= prog:
                continue
            if max(a.z,b.z,c.z) <= z0+tolerancja:
                styk += dl/2
            else:
                ryzyko += dl/2
        if ryzyko > .05:
            sciany.append(i)
        pole += ryzyko
    return Ocena(pole,styk,tuple(sciany))

def orientuj(c, opcja, kat):
    """Rozpatrzenie położeń ortogonalnych; mała powierzchnia kontaktu dyskwalifikuje kandydata."""
    from statywy import obrocony, OS_X, OS_Y, obwiednia
    podstawowa = ocen(c,kat)
    if opcja != 'Szukaj mniejszych nawisów':
        return c,podstawowa
    wynik, najlepsza = c,podstawowa
    minimum = max(5., podstawowa.pole_styku*.5)
    for os, obrot in ((OS_X,90),(OS_X,-90),(OS_X,180),(OS_Y,90),(OS_Y,-90)):
        kandydat = obrocony(c,obrot,os)
        ocena = ocen(kandydat,kat)
        if ocena.pole_styku >= minimum and ocena.pole_nawisow + max(1., podstawowa.pole_nawisow*.05) < najlepsza.pole_nawisow:
            wynik,najlepsza = kandydat,ocena
    return wynik,najlepsza
