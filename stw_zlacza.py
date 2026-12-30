# SPDX-License-Identifier: MIT
"""Obliczenia połączeń, niezależne od FreeCAD. Wymiary w mm."""
import math
from stw_jezyk import T

# Średnica śruby: skok, klucz, wysokość nakrętki zwykłej (ISO 4032), wysokość samohamownej (DIN 985).
NAKRETKI = {3: (.5, 5.5, 2.4, 4.), 4: (.7, 7., 3.2, 5.)}
# Łeb: średnica śruby -> (szerokość, wysokość); ISO 4017, ISO 4762, ISO 7380.
LBY = {'Sześciokątny': {3: (5.5, 2.), 4: (7., 2.8)},
       'Imbusowy': {3: (5.5, 3.), 4: (7., 4.)},
       'Kulisty': {3: (5.7, 1.65), 4: (7.6, 2.2)}}
DLUGOSCI = (10, 12, 16, 20, 25, 30, 35, 40, 45, 50, 55, 60, 70, 80, 90, 100)
DNO_GNIAZDA = 2.


def najmniejsze_ucho(m):
    return max(2.5, m*.85)


def dobierz(m, dl, jezyk, ucho, luz, podkladka, samohamowna=False, leb=0., podkladki=2):
    """Dobiera grubość ucha do długości śruby.

    Domyślne `leb` i `podkladki` odtwarzają obliczenia wersji 0.2 dla starych dokumentów.
    """
    if m not in NAKRETKI or not all(math.isfinite(x) and x >= 0 for x in (dl, jezyk, ucho, luz, podkladka)):
        raise ValueError(T('Nieprawidłowe dane śruby.'))
    skok, klucz, zwykla, hamowna = NAKRETKI[m]
    nak = hamowna if samohamowna else zwykla
    minimum = najmniejsze_ucho(m)
    zapas = dl-nak-podkladki*podkladka-2*skok
    zaglebienie = max(0., min(leb, ucho-DNO_GNIAZDA))
    u = min(ucho, (zapas+zaglebienie-jezyk-2*luz)/2)
    if u < minimum:
        potrzeba = jezyk+2*luz+2*minimum+nak+podkladki*podkladka+2*skok
        raise ValueError(T("M{0} × {1:g}: za krótka śruba; potrzeba co najmniej {2:.1f} mm.").format(m, dl, potrzeba))
    # Pod łbem musi zostać dno, inaczej śruba wyrwie ucho.
    zaglebienie = max(0., min(zaglebienie, u-DNO_GNIAZDA))
    pakiet = jezyk+2*luz+2*u
    return dict(m=m, otwor=m+.25, ucho=u, jezyk=jezyk, klucz=klucz, nak=nak, skok=skok, pakiet=pakiet,
                zaglebienie=zaglebienie,
                wystawanie=dl-(pakiet-zaglebienie+nak+podkladki*podkladka))


def najkrotsza(m, **dane):
    """Najkrótsza handlowa śruba, przy której połączenie da się złożyć."""
    for dl in DLUGOSCI:
        try:
            dobierz(m, dl-dane.get('dno', 0.), **{k: v for k, v in dane.items() if k != 'dno'})
        except ValueError:
            continue
        return float(dl)
    raise ValueError(T("M{0}: połączenie za szerokie dla śrub do {1} mm.").format(m, DLUGOSCI[-1]))
