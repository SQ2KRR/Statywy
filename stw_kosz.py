# SPDX-License-Identifier: MIT
"""Kosz antywibracyjny: tuleja z mikrofonem wisi na gumkach w obręczy przykręconej do przegubu. Jednostki: mm.

Układ elementu: oś przegubu to oś Y przez początek układu, oś kosza biegnie równolegle do X.
"""
import math

import Part

from stw_bryly import V, OS_X, OS_Y, OS_Z, bryla, graniastoslup, na_scianie, obrocony, obrotowa, pudlo, walec
from stw_kolory import KOLORY
from stw_produkcja import Czesc
from stw_przegub import otwor, wejscie, zlacze
from stw_ramie import wstawka
from stw_system_wymiary import KORPUS, RUCHOME, STYLE_KOSZA, WSTAWKI, ze_wstawkami
from stw_jezyk import T

NACIECIA, SZER_NACIECIA = 8, 3.              # ile miejsc na gumkę i jak szerokich
PAS = 8.5                                    # pełny pas przy krawędzi ażurowej klatki; mieści nacięcie i 3,5 mm materiału
GUMKA = 1.1                                  # promień gumki na podglądzie


def wymiary_kosza(p):
    D, H = p['SrednicaMikSys'], p['WysokoscKosza']
    rt = D/2+.6                # wnętrze tulei: mikrofon plus pianka
    rtz = rt+2.4               # tuleja z zewnątrz
    rk = rtz+5                 # kołnierze tulei z nacięciami na gumkę
    rw = rk+6                  # wnętrze obręczy
    rz = rw+3
    z = zlacze(p)
    # Oś kosza leży po stronie −Z złącza: wysięgnik dochodzi od strony +Z, więc mikrofon wisi za jego końcem.
    return dict(D=D, H=H, rt=rt, rtz=rtz, rk=rk, rw=rw, rz=rz, zo=-(z.r-1+rz), x0=z.baza)


def dookola(wzor, przesuniecie, zo, ile=NACIECIA):
    """Ten sam kształt powtórzony wokół osi kosza."""
    return Part.Compound([obrocony(wzor, przesuniecie+i*360/ile, OS_X).translated(V(0, 0, zo)) for i in range(ile)])


def naciecia(r0, r1, x, dl, przesuniecie, zo):
    """Promieniowe nacięcia na gumkę."""
    return dookola(pudlo(x, -SZER_NACIECIA/2, r0, dl, SZER_NACIECIA, r1-r0), przesuniecie, zo)


def okna_rury(x0, x1, szer, r, w_gore):
    """Okno o ściętych narożach od x0 do x1; ścięcia są po stronie, która w druku jest górą, więc nad oknem zostaje krótki mostek."""
    a, c = szer/2, min(.36*szer, .5*(x1-x0))
    dol, gora = (x0, x1) if w_gore else (x1, x0)
    znak = 1 if w_gore else -1
    return graniastoslup([V(dol, -a, 0), V(dol, a, 0), V(gora-znak*c, a, 0), V(gora, a-c, 0), V(gora, -a+c, 0), V(gora-znak*c, -a, 0)], V(0, 0, r+2))


def okna_obreczy(p, w):
    x0, H = w['x0'], w['H']
    if p['StylKosza'] == STYLE_KOSZA[1] and H >= 2*PAS+10:
        szer = 2*math.pi*w['rw']/NACIECIA-6.5
        return dookola(okna_rury(x0+PAS, x0+H-PAS, szer, w['rz'], False), 22.5, w['zo'])
    if H < 32:
        return None
    # Romby odciążają obręcz; ściany stromsze niż 45° względem kierunku druku (oś X). Bez okna w żebrze.
    romb = graniastoslup([V(x0+H/2-7, 0, 0), V(x0+H/2, -6, 0), V(x0+H/2+7, 0, 0), V(x0+H/2, 6, 0)], V(0, 0, w['rz']+2))
    return Part.Compound([obrocony(romb, k*45, OS_X).translated(V(0, 0, w['zo'])) for k in range(1, 8)])


def ksztalt_wstawki_kosza(p, w):
    """Sześciokąt na grzbiecie żebra, w układzie (x, y)."""
    x0, x1, h = w['x0']+4, w['x0']+w['H']-4, min(4.5, zlacze(p).pioro/2-2.5)
    return [(x0, 0), (x0+h, -h), (x1-h, -h), (x1, 0), (x1-h, h), (x0+h, h)]


def na_zebrze(s, p):
    return na_scianie(s, V(0, 0, zlacze(p).r), OS_X, OS_Z)


def obrecz_kosza(p):
    """Zewnętrzna obręcz z żebrem i dwoma palcami złącza. Druk palcami do góry, bez podpór."""
    w, z = wymiary_kosza(p), zlacze(p)
    x0, H, zo, f = w['x0'], w['H'], w['zo'], .8
    profil = [(w['rw'], 0), (w['rz']-f, 0), (w['rz'], f), (w['rz'], H-f), (w['rz']-f, H), (w['rw'], H)]
    rura = obrocony(obrotowa(profil), 90, OS_Y).translated(V(x0, 0, zo))
    zebro = pudlo(x0, -z.pioro/2, -z.r, H, z.pioro, 2*z.r).cut(walec(w['rw'], H+2, x0-1, 0, zo, OS_X))
    s = rura.fuse([zebro, wejscie(p, False)])
    # Nacięcia na obu krawędziach; żadne nie wypada w żebrze.
    s = s.cut([naciecia(w['rw']-1, w['rz']+1, x, 5.1, 22.5, zo) for x in (x0-.1, x0+H-5)])
    okna = okna_obreczy(p, w)
    s = s.cut(okna) if okna else s
    if ze_wstawkami(p):
        s = s.cut(na_zebrze(wstawka(ksztalt_wstawki_kosza(p, w))[0], p))
    return bryla(s.cut(otwor(p)), T('obręcz kosza'))


def tuleja_kosza(p):
    """Tuleja na mikrofon: próg u dołu, na którym mikrofon stoi, i dwa kołnierze z nacięciami na gumkę."""
    w = wymiary_kosza(p)
    x0, dl = w['x0']-5, w['H']+10
    rt, rtz, rk = w['rt'], w['rtz'], w['rk']
    # Profil wzdłuż osi tulei (tu chwilowo oś Z): górny kołnierz ma spód pod 45°, więc drukuje się bez podpór.
    s = obrotowa([(rt-3, 0), (rk-.6, 0), (rk, .6), (rk, 3), (rtz, 3), (rtz, dl-3-(rk-rtz)), (rk, dl-3), (rk, dl-.6), (rk-.6, dl), (rt, dl), (rt, 2.5), (rt-3, 2.5)])
    s = obrocony(s, 90, OS_Y).translated(V(x0, 0, w['zo']))
    s = s.cut([naciecia(rk-4, rk+1, x, 3.2, 0, w['zo']) for x in (x0-.1, x0+dl-3-.1)])
    if p['StylKosza'] == STYLE_KOSZA[1] and w['H'] >= 30:
        okno = okna_rury(x0+8, x0+dl-3-(rk-rtz)-3, 2*math.pi*rt/NACIECIA-6, rtz, True)
        s = s.cut(dookola(okno, 0, w['zo']))
    return bryla(s, T('tuleja kosza'))


def kosz_mikrofonu(p):
    obrecz, tuleja = obrecz_kosza(p), tuleja_kosza(p)
    czesci = [Czesc('Obrecz', p['MaterialSys'], obrecz, KORPUS, druk=obrocony(obrecz, 90, OS_Y)),        # palce do góry
              Czesc('Tuleja', p['MaterialSys'], tuleja, RUCHOME, druk=obrocony(tuleja, -90, OS_Y))]      # próg na stole
    if ze_wstawkami(p):
        s = na_zebrze(wstawka(ksztalt_wstawki_kosza(p, wymiary_kosza(p)))[1], p)
        czesci.append(Czesc('WstawkaKosza', p['MaterialSys'], s, WSTAWKI, druk=obrocony(s, 180, OS_X)))
    return czesci


def gumki_kosza(p):
    """Dwie pętle gumki przeplecione między obręczą a tuleją; tylko do podglądu i rysunków."""
    w, pol, odstep = wymiary_kosza(p), math.pi/NACIECIA, GUMKA+.2
    odcinki = []

    def punkt(i, r, x):
        return V(x, r*math.sin(i*pol), w['zo']+r*math.cos(i*pol))
    for x_obreczy, x_tulei in ((w['x0']+2.5, w['x0']-3.5), (w['x0']+w['H']-2.5, w['x0']+w['H']+3.5)):
        # W nacięcie gumka wchodzi prosto i tą samą drogą z niego wraca; na skos zahaczałaby o jego boki.
        zaczepy = [(punkt(i, w['rw']-odstep, x_obreczy), punkt(i, w['rz']-1, x_obreczy)) if i % 2 else
                   (punkt(i, w['rk']+odstep, x_tulei), punkt(i, w['rk']-1.5, x_tulei)) for i in range(2*NACIECIA)]
        progi = [prog for prog, _ in zaczepy]
        odcinki += [Part.makeCylinder(GUMKA, (b-a).Length, a, b-a) for a, b in [*zaczepy, *zip(progi, progi[1:]+progi[:1])]]
    return Part.Compound(odcinki)


def sylwetka_mikrofonu(srednica, gniazdo=None):
    """[(bryła, kolor)] zwykłego mikrofonu o tej średnicy, z dnem na z = 0; tylko do podglądu, żeby było widać, co i jak głęboko stoi.

    `gniazdo` to (promień, głębokość) otworu w dnie na trzpień przejściówki.
    """
    r, z = srednica/2, 92.
    kopula = [(r*math.cos(math.radians(k)), z+18+.8*r*math.sin(math.radians(k))) for k in range(0, 91, 10)]
    korpus = obrotowa([(0, 0), (r-1.5, 0), (r, 1.5), (r, z-1.5), (r-1.5, z), (0, z)])
    if gniazdo:
        korpus = korpus.cut(walec(gniazdo[0], gniazdo[1]+1, z=-1))
    return [(korpus, KOLORY['Grafitowy']), (obrotowa([(0, z), (r-.8, z), (r, z+1), *kopula]), KOLORY['Srebrny'])]
