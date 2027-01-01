# SPDX-License-Identifier: MIT
"""Przeguby elementów systemowych: lekki na palcach M5 i dwa ciężkie z zębami, M6 i M8. Jednostki: mm.

Oś przegubu to oś Y przez początek układu elementu. Wejście (w stronę podstawy) patrzy w stronę −X, wyjście w +X.

Lekki: dwa palce między trzema, wymiary popularnych uchwytów kamer sportowych. Kąt trzyma samo tarcie.
Ciężki: pióro między nogami widełek. Przez sześciokątne okna nóg wchodzą z obu stron wkładki, których zęby
trafiają w zęby pióra. Śruba ściska wkładki z piórem, a nie nogi widełek, więc nogi się nie wyginają,
a moment przenoszą zęby i sześciokąt zamiast tarcia.
"""
import math
from dataclasses import dataclass

import Part

from stw_bryly import V, OS_X, OS_Y, OS_Z, graniastoslup, obrocony, pudlo, walec, wieloscian

R_PALCA, SZER, PODZIALKA = 7.5, 15., 3.     # promień palca, szerokość lekkiego złącza, rozstaw palców
BAZA = 9.                                    # odległość osi złącza od nasady palców; 1,5 mm zapasu na obrót
OTWOR_M5 = 2.7                               # promień otworu przelotowego M5

# Śruby stalowe z łbem sześciokątnym: klucz, wysokość łba i nakrętki.
STALOWE = {'M6': dict(d=6., klucz=10., leb=4., nakretka=5.2), 'M8': dict(d=8., klucz=13., leb=5.3, nakretka=6.8)}

ZEBY = 20                                    # podziałka 18°; przełożenie wkładek w oknach daje kąty co 6°
KAT_PRZEGUBU = 6                             # wspólny dzielnik 18° zębów i 60° sześciokąta
LUZ_OSIOWY = .25                             # między piórem a nogą widełek, na stronę
WYSTAJE = 1.2                                # wkładka wystaje z nogi, żeby pokrętło dociskało ją, a nie widełki
DNO_POKRETLA = 3.                            # materiał pokrętła pod łbem albo nakrętką
UGIECIE_MOSTKA = .3                          # zapas nad wkładką na zwisającą warstwę
STEPIENIE = .12                              # ścięte wierzchołki zębów: dysza i tak zaokrągla ostre krawędzie


@dataclass(frozen=True)
class Przegub:
    """Wymiary przegubu. `ramie` to najmniejszy samoczynny przekrój wysięgnika, który nie jest słabszy od przegubu."""
    sruba: str
    r: float
    baza: float
    pioro: float
    ramie: tuple
    najkrotsze: float
    noga: float = 0.
    klucz: float = 0.                        # sześciokąt wkładki
    pokretlo: float = 24.

    @property
    def ciezki(self):
        return self.noga > 0

    @property
    def szer(self):
        return self.pioro+2*(LUZ_OSIOWY+self.noga) if self.ciezki else self.pioro

    @property
    def y_pokretla(self):
        return self.szer/2+WYSTAJE

    @property
    def grubosc_wkladki(self):
        return self.noga+LUZ_OSIOWY+WYSTAJE

    @property
    def dlugosc_sruby(self):
        potrzeba = 2*(self.y_pokretla+DNO_POKRETLA)+STALOWE[self.sruba]['nakretka']
        return 5*math.ceil(potrzeba/5)


# Baza ciężkich: narożnik stopki pióra sięga 1,083 promienia, plus co najmniej 0,7 mm zapasu na obrót.
ZLACZA = {
    'Lekkie – palce, śruba M5': Przegub('M5', R_PALCA, BAZA, SZER, (0., 0.), 30.),
    'Mocne – zęby, śruba M6': Przegub('M6', 13., 15., 12., (22., 24.), 45., noga=7., klucz=16., pokretlo=28.),
    'Bardzo mocne – zęby, śruba M8': Przegub('M8', 16., 18., 15., (28., 30.), 55., noga=8.5, klucz=20., pokretlo=40.),
}
LEKKIE, MOCNE, BARDZO_MOCNE = ZLACZA


def zlacze(p=None):
    return ZLACZA[(p or {}).get('ZlaczeSys', LEKKIE)]


# ---------------------------------------------------------------- wspólne

def palec(r, baza, grubosc, kier, stopka):
    """Tarcza wokół osi Y z nasadą po stronie przeciwnej do `kier`; leży na y od 0 do `grubosc`.

    Stopka wypełnia dolny narożnik do 45°, żeby element drukowany na płasko nie zaczynał się od wiszącego łuku.
    """
    s = walec(r, grubosc, os=OS_Y).fuse(pudlo(min(0, -kier*baza), 0, -r, baza, grubosc, 2*r))
    if not stopka:
        return s
    a = r*math.sin(math.pi/4)
    naroznik = [V(0, 0, -r), V(kier*r*math.tan(math.pi/8), 0, -r), V(kier*a, 0, -a)]
    return s.fuse(graniastoslup(naroznik, V(0, grubosc, 0)))


def wejscie(p, stopka=True):
    z = zlacze(p)
    return pioro(z, stopka) if z.ciezki else palce(2, -1, p['LuzSys'], stopka)


def wyjscie(p, stopka=True, gora=90.):
    """`gora`: kierunek w górę wydruku, jako kąt od osi X. Od niego zależy, którą ścianą do góry stoi okno wkładki."""
    z = zlacze(p)
    return widelki(z, p['LuzSys'], stopka, gora) if z.ciezki else palce(3, 1, p['LuzSys'], stopka)


def otwor(p, x=0., z_osi=0.):
    z = zlacze(p)
    r = STALOWE[z.sruba]['d']/2+.3 if z.ciezki else OTWOR_M5
    return walec(r, z.szer+2, x, -z.szer/2-1, z_osi, OS_Y)


# ---------------------------------------------------------------- lekki, M5

def palce(n, kier, luz, stopka=True):
    """Dwa albo trzy palce złącza wokół osi Y w początku układu, zwrócone końcem w stronę `kier` osi X."""
    wzor = palec(R_PALCA, BAZA, PODZIALKA-2*luz, kier, stopka)
    pozycje = (0, 2, 4) if n == 3 else (1, 3)
    wynik = [wzor.translated(V(0, -SZER/2+k*PODZIALKA+luz, 0)) for k in pozycje]
    return wynik[0].fuse(wynik[1:]).removeSplitter()


# ---------------------------------------------------------------- ciężkie, M6 i M8

def wieniec(r, spod, katy):
    """Bryła o wierzchu z zębów promieniowych, grubości `spod` pod płaszczyzną wrębów.

    `katy`: położenia krawędzi w obrębie zęba w połowach podziałki (0 to wierzchołek, 1 to wrąb). Wszystkie
    płaszczyzny boków przechodzą przez środek, więc zęby pióra i wkładki przylegają całą powierzchnią.
    """
    pol = math.pi/ZEBY
    h = r*pol                                # bok pod 45°: tyle drukarka zrobi na pionowej ścianie bez podpór
    def punkt(u):
        do_wierzcholka = abs((u+1) % 2-1)
        return V(r*math.cos(u*pol), r*math.sin(u*pol), h*math.sin(pol*(1-do_wierzcholka))/math.sin(pol))
    gora = [punkt(2*k+u) for k in range(ZEBY) for u in katy]
    dol = [V(q.x, q.y, -spod) for q in gora]
    pary = list(zip(range(len(gora)), [*range(1, len(gora)), 0]))
    return wieloscian([[V(), gora[i], gora[j]] for i, j in pary]+[[gora[i], dol[i], dol[j], gora[j]] for i, j in pary]+[dol[::-1]])


def okno_wkladki(klucz, grubosc, gora):
    """Sześciokątne okno wzdłuż osi Y, płaską ścianą w stronę `gora`.

    Płaska ściana to jeden mostek długości boku. Narożnik u góry dałby dwa skosy ledwie 30° od poziomu, które w druku opadają.
    """
    r = klucz/math.sqrt(3)
    katy = [math.radians(gora+30+60*i) for i in range(6)]
    okno = graniastoslup([V(r*math.cos(a), 0, r*math.sin(a)) for a in katy], V(0, grubosc, 0))
    # Mostek zawsze trochę zwisa; bez tego zapasu wkładka nie weszłaby bez pilnika.
    zapas = pudlo(klucz/2-.1, 0, -r/2, UGIECIE_MOSTKA+.1, grubosc, r)
    return okno.fuse(obrocony(zapas, -gora, OS_Y))


def wkladka(p):
    """Sześciokątna wkładka z zębami, w układzie druku: płaską stroną na stole, zębami do góry."""
    z = zlacze(p)
    r = z.klucz/math.sqrt(3)
    s = wieniec(r+1, z.grubosc_wkladki, (-STEPIENIE, STEPIENIE, 1))
    pret = graniastoslup([V(r*math.cos(i*math.pi/3), r*math.sin(i*math.pi/3), -z.grubosc_wkladki) for i in range(6)], V(0, 0, 40))
    s = s.common(pret).cut(walec(STALOWE[z.sruba]['d']/2+.3, 60, z=-30))
    return s.translated(V(0, 0, z.grubosc_wkladki))


def na_osi(s, y, obrot=0., znak=1):
    """Przenosi część z układu druku na oś przegubu: spód na odległości `y` od środka, wierzch do środka."""
    t = obrocony(s, 90, OS_X).translated(V(0, y, 0))
    if znak < 0:
        t = obrocony(t, 180, OS_Z)
    return obrocony(t, obrot, OS_Y)


def pioro(z, stopka=True):
    """Pióro z zębami wciętymi po obu stronach; wchodzi między nogi widełek."""
    s = palec(z.r, z.baza, z.pioro, -1, stopka).translated(V(0, -z.pioro/2, 0))
    r = z.klucz/math.sqrt(3)
    # Sięga do narożników wkładki; spód narzędzia wychodzi poza ścianę pióra, żeby cięcie nie miało wspólnych płaszczyzn.
    narzedzie = wieniec(r+1, 2., (0, 1-STEPIENIE, 1+STEPIENIE)).common(walec(r+.3, 10, z=-1))
    return s.cut([na_osi(narzedzie, z.pioro/2, 0, znak) for znak in (1, -1)])


def widelki(z, luz, stopka=True, gora=90.):
    """Dwie nogi z sześciokątnymi oknami na wkładki."""
    noga = palec(z.r, z.baza, z.noga, 1, stopka).cut(okno_wkladki(z.klucz+2*luz, z.noga+2, gora).translated(V(0, -1, 0)))
    y = z.pioro/2+LUZ_OSIOWY
    return Part.Compound([noga.translated(V(0, y, 0)), noga.translated(V(0, -y-z.noga, 0))])


def kat_zebow(kat):
    """Najbliższy kąt, w którym zęby i okna wkładek trafiają w siebie."""
    return float(KAT_PRZEGUBU*round(kat/KAT_PRZEGUBU))


def obrot_wkladki(obrot_widelek, gora, obrot_piora):
    """Obrót wkładki wokół osi przegubu, przy którym pasuje i do okna (co 60°), i do zębów pióra (co 18°)."""
    podzialka = 360/ZEBY
    for i in range(6):
        obrot = obrot_widelek-gora-30+60*i
        reszta = (obrot-obrot_piora) % podzialka
        if min(reszta, podzialka-reszta) < .01:
            return obrot
    raise ValueError(f'Kąt przegubu musi być wielokrotnością {KAT_PRZEGUBU}°.')
