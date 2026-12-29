# SPDX-License-Identifier: MIT
"""Generator bryłowy statywu. Jednostki: mm i stopnie."""
import math
import os
from functools import lru_cache

import FreeCAD as App
import Part

from geometria_stara import bryla, pudlo, walec
from statywy_wymiary import (DOMYSLNE, GWINT_DZ, GWINT_SKOK, OPCJE, OPIS_OPCJI, PARAMETRY, PIERW3, WERSJA,
                             dopasuj, opis_statywu, wylicz, tryb_czesci, kolor_czesci, TRYBY, wzor_nogi, PROFILE, KONSTRUKCJE, PRZEBIEGI)
from profile_nog import trzon_profilowy, kieszenie

V = App.Vector
OS_X, OS_Y, OS_Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
POMARANCZOWY, SZARY, CZARNY, STAL = (.9, .35, .08), (.75, .79, .82), (.2, .2, .2), (.55, .57, .6)
KAT_PODSTAWY = 90.   # przy tym kącie układ nogi pokrywa się z układem podstawy


# ---------------------------------------------------------------- narzędzia

def zaokragl(s, r):
    """Zaokrągla pionowe krawędzie; gdy się nie da, zostawia ostre."""
    try:
        t = s.makeFillet(r, [e for e in s.Edges if abs(e.Vertexes[-1].Point.z-e.Vertexes[0].Point.z) > 1e-5])
        return t if t.isValid() else s
    except Exception:
        return s


def wyciagnij(punkty, wektor):
    return Part.Face(Part.makePolygon(punkty+[punkty[0]])).extrude(wektor)


def os_sruby(r, y0, y1, x=0., z=0.):
    """Walec wzdłuż osi zawiasu."""
    return walec(r, y1-y0, x, y0, z, OS_Y)


def otwor_kropla(r, y0, y1, gora, x=0., p=None, limit=None):
    """Otwór zachowuje pełny przekrój śruby. Dach powstaje wyłącznie w wolnym zapasie ścianki."""
    k = r/math.sqrt(2)
    szczyt = 1.2*r
    pol = 2*k-szczyt
    if p and p.get('_tryb', TRYBY[0]) != TRYBY[0]:
        kat = math.radians(p['KatNawisu'])
        k = r*math.cos(kat)
        z_styku = r*math.sin(kat)
        pelny = r/math.sin(kat)
        cel = pelny if p['_tryb'] == TRYBY[2] else min(pelny, 1.27*r)
        # Nie usuwaj istniejącego zapasu ścianki ani nie zmniejszaj światła otworu.
        szczyt = min(cel, limit if limit is not None else cel)
        if szczyt <= r+1e-5:
            return os_sruby(r,y0,y1,x)
        pol = max(0., k-(szczyt-z_styku)*math.tan(kat))
        if pol < 1e-6:
            punkty = [V(-k,y0,gora*z_styku), V(0,y0,gora*szczyt), V(k,y0,gora*z_styku)]
        else:
            punkty = [V(-k,y0,gora*z_styku), V(-pol,y0,gora*szczyt), V(pol,y0,gora*szczyt), V(k,y0,gora*z_styku)]
    else:
        punkty = [V(-k,y0,gora*k), V(-pol,y0,gora*szczyt), V(pol,y0,gora*szczyt), V(k,y0,gora*k)]
    daszek = wyciagnij(punkty,V(0,y1-y0,0))
    s = os_sruby(r,y0,y1).fuse(daszek)
    s.translate(V(x,0,0))
    return s


def szesciokat(szer, wys, z=0.):
    r = szer/PIERW3
    return wyciagnij([V(r*math.cos(i*math.pi/3), r*math.sin(i*math.pi/3), z) for i in range(6)], V(0, 0, wys))


def obrocony(s, kat, os_=OS_Z, srodek=V()):
    t = s.copy()
    t.rotate(srodek, os_, kat)
    return t


def gniazdo_lba(p, z, y, gora=1):
    """Wybranie na łeb śruby w zewnętrznej ścianie ucha; y to położenie tej ściany."""
    luz = 2*p['LuzNakretki']
    if z['leb'] == 'Sześciokątny':
        s = obrocony(szesciokat(z['leb_szer']+luz, z['zaglebienie']+1), 30)   # wierzchołkiem do góry: strop bez mostka
    else:
        r = (z['leb_szer']+luz)/2
        if p.get('_tryb', TRYBY[0]) != TRYBY[0]:
            return otwor_kropla(r, y-1, y+z['zaglebienie'], gora, p=p, limit=p['Grubosc']/2-1.2)
        s = walec(r, z['zaglebienie']+1)
    s.rotate(V(), OS_X, -90)
    s.translate(V(0, y-1, 0))
    return s


def uszy(p, z, a, gora):
    """Para uszu wokół osi: od okrągłego końca do wysokości `gora`."""
    pol = z['jezyk']/2+p['Luz']
    czesci = []
    for y in (-pol-z['ucho'], pol):
        czesci.append(os_sruby(a, y, y+z['ucho']).fuse(pudlo(-a, y, min(0, gora), 2*a, z['ucho'], abs(gora))))
    return czesci


def otwory_zawiasu(p, z, s, gora):
    s = s.cut(otwor_kropla(z['otwor']/2, -z['pakiet']/2-2, z['pakiet']/2+2, gora, p=p, limit=p['Grubosc']/2-1.2))
    if z['zaglebienie'] > .05:
        s = s.cut(gniazdo_lba(p, z, -z['pakiet']/2, gora))
    return s


# ---------------------------------------------------------------- podstawa

def zderzak(p, w):
    """Klin między uszami podstawy: noga opiera się o niego przy kącie rozstawu, a nie wisi na tarciu śruby."""
    a, kat = w.a, math.radians(p['Kat'])
    c, s = math.cos(kat), math.sin(kat)
    def z(x, odsuniecie=0.):
        return (a+odsuniecie-c*x)/s
    # Przy samym języku klin cofa się o 0,4 mm, żeby obracający się okrągły koniec nie tarł.
    styk = a*c+min(.8, a*(1-c)/s/3)*s
    gora = w.zg+p['Plyta']
    lewy = max(-a, (a+.4-gora*s)/c) if c > 1e-6 else -a
    punkty = [V(a, 0, z(a)), V(a, 0, gora), V(lewy, 0, gora)]
    if z(lewy, .4) < gora-1e-3:
        punkty.append(V(lewy, 0, z(lewy, .4)))
    punkty += [V(styk, 0, z(styk, .4)), V(styk, 0, z(styk))]
    pol = w.g['jezyk']/2+p['Luz']
    s = wyciagnij(punkty, V(0, 2*pol, 0))
    s.translate(V(0, -pol, 0))
    return s


def zawias_podstawy(p, w):
    """Uszy, zderzak i gniazdo łba dla jednej nogi, już na swoim miejscu pod płytą."""
    lewe, prawe = uszy(p, w.g, w.a, w.zg+p['Plyta'])
    s = otwory_zawiasu(p, w.g, lewe.fuse([prawe, zderzak(p, w)]), -1)   # podstawa drukuje się do góry nogami
    s.translate(V(w.os, 0, -w.zg))
    # Naroża uszu wychodziły poza płytę; łuk współosiowy zostawia 2,4 mm ścianki przy otworze.
    return s.common(walec(w.r_obrysu, w.zg+w.a+p['Plyta']+2, z=-w.zg-w.a-1))


def narzedzia_gwintu(p, dol, gora):
    """Bryły do wycięcia gniazda G 1/2: otwór, bruzda gwintu i fazy wejściowe."""
    wys = .640327*GWINT_SKOK
    rmax = GWINT_DZ/2+p['Kompensacja']
    rmin = rmax-wys
    tg = math.tan(math.radians(27.5))   # Whitworth: 55°, wierzchołek i dno ścięte do P/6
    zapas = .15
    hel = Part.makeHelix(GWINT_SKOK, gora-dol+2*GWINT_SKOK, rmin)
    pol_dna, pol_otwarcia = GWINT_SKOK/12, GWINT_SKOK*5/12+zapas*tg
    profil = [V(rmin-zapas, 0, -pol_otwarcia), V(rmax, 0, -pol_dna), V(rmax, 0, pol_dna), V(rmin-zapas, 0, pol_otwarcia)]
    bruzda = Part.Wire(hel.Edges).makePipeShell([Part.makePolygon(profil+[profil[0]])], True, True)
    bruzda.translate(V(0, 0, dol-GWINT_SKOK))
    f = wys+.4
    fazy = [Part.makeCone(rmin+f, rmin, f, V(0, 0, gora), V(0, 0, -1)), Part.makeCone(rmin+f, rmin, f, V(0, 0, dol))]
    return [walec(rmin, 400, z=-200), bruzda]+fazy


def podstawa(p, w, gwint):
    """Płyta z mufą i uszami po jednej stronie. Druk: płaską płytą na stole, bez podpór."""
    t, faza = p['Plyta'], .5
    dol = t-max(p['Gwint'], t)
    s = walec(w.R, t-faza).fuse(Part.makeCone(w.R, w.R-faza, faza, V(0, 0, t-faza)))
    if dol < 0:
        s = s.fuse(walec(p['Mufa']/2, -dol+1, z=dol))
    zawias = zawias_podstawy(p, w)
    s = s.fuse([obrocony(zawias, kat) for kat in (0, 120, 240)])
    if gwint:
        for narzedzie in narzedzia_gwintu(p, dol, t):
            s = s.cut(narzedzie)
    else:
        s = s.cut(walec(GWINT_DZ/2+p['Kompensacja'], 400, z=-200))
    return bryla(s, 'podstawa')


# ---------------------------------------------------------------- noga

def bok_nogi(w, xg, xd):
    """Jeden bok obrysu: szyjka przy zawiasie, dalej pełna szerokość z fazowanymi narożami."""
    def koniec(x0, x1, y, znak):
        faza = max(0, min(3., (w.y-y)/2 if y < w.y else 1.5, (xd-xg)/4))
        szyjka = [(x0, y), (x1, y)] if y < w.y-1e-6 and abs(x1-x0) > 1e-6 else []
        return szyjka+[(x1, w.y-faza), (x1+znak*faza, w.y)]
    # Noga węższa od zawiasu mieści się między uszami i motylkiem, więc nie potrzebuje szyjki.
    xg, xd = xg if w.yg < w.y-1e-6 else w.x0, xd if w.yd < w.y-1e-6 else w.x1
    return koniec(w.x0, xg, w.yg, 1)+koniec(w.x1, xd, w.yd, -1)[::-1]


def obrys_nogi(w):
    """Obrys nogi z góry. Wycięcie na motylek jest tylko po stronie nakrętki, żeby moletu było jak najwięcej."""
    return bok_nogi(w, w.xg, w.xd)+[(x, -y) for x, y in reversed(bok_nogi(w, w.x0, w.x1))]


def jezyk(w, z, x, znak, p=None):
    """Koniec nogi: łuk wokół osi, a od strony stołu skos 45°, żeby nie potrzebował podpory."""
    a, k = w.a, w.a/math.sqrt(2)
    # Skos kończy się na stole albo, przy grubej nodze, na jej czole.
    x_skosu = min(-2*k-w.z_plecow, w.x0)
    dol = [V(x_skosu, 0, -2*k-x_skosu)]+([V(w.x0, 0, w.z_plecow)] if x_skosu < w.x0-1e-6 else [])
    luk = Part.Arc(V(0, 0, a), V(-a, 0, 0), V(-k, 0, -k)).toShape()
    reszta = Part.makePolygon([V(-k, 0, -k)]+dol+[V(w.x0, 0, a), V(0, 0, a)])
    s = Part.Face(Part.Wire([luk]+reszta.Edges)).extrude(V(0, z['jezyk'], 0))
    s.translate(V(0, -z['jezyk']/2, 0))
    if znak < 0:
        s.rotate(V(), OS_Z, 180)
    s.translate(V(x, 0, 0))
    return s.cut(otwor_kropla(z['otwor']/2, -z['jezyk'], z['jezyk'], 1, x, p=p, limit=w.a-1.2))


def surowy_trzon(w, promien):
    """Wycinek walca z płaskimi plecami, na których noga leży w druku."""
    obrys = [V(x, y, w.z_plecow) for x, y in obrys_nogi(w)]
    trzon = wyciagnij(obrys, V(0, 0, w.a-w.z_plecow+1))
    trzon = trzon.common(walec(promien, w.l+2, -1, 0, -w.os, OS_X))
    return trzon

def polacz_noge(trzon, w, p):
    return bryla(trzon.fuse([jezyk(w, w.g, 0, 1, p), jezyk(w, w.d, w.l, -1, p)]), 'noga')

def noga_gladka(w, promien, p=None):
    return polacz_noge(surowy_trzon(w, promien), w, p)


def zab_moletu(w, dol, gora):
    """Ścięty ostrosłup na powierzchni nogi; pochyłe boki drukują się bez zwisów."""
    y_max = max(abs(y) for _, y in dol)
    z0 = w.a-w.relief-.2-y_max**2/(2*w.R)
    z1 = math.sqrt(w.R**2-max(abs(y) for _, y in gora)**2)-w.os
    A, B = [V(x, y, z0) for x, y in dol], [V(x, y, z1) for x, y in gora]
    n = len(A)
    sciany = [Part.Face(Part.makePolygon(k+[k[0]])) for k in (A, B)]
    sciany += [Part.Face(Part.makePolygon([A[i], A[i-n+1], B[i-n+1], B[i], A[i]])) for i in range(n)]
    s = Part.Solid(Part.Shell(sciany))
    if s.Volume < 0:
        s.reverse()
    return s


def ksztalt_zeba(krok, relief, wzor):
    """Obrys zęba przy nodze i na wierzchołku."""
    if wzor == 'Rombowy':
        r0, r1 = .46*krok, .46*krok-.85*relief
        return [[(-r, 0), (0, -r), (r, 0), (0, r)] for r in (r0, r1)]
    k = 1/math.sqrt(2)
    def listwa(dl, sz):
        return [(k*(u-v), k*(u+v)) for u, v in ((-dl, -sz), (dl, -sz), (dl, sz), (-dl, sz))]
    return [listwa(.92*krok, .27*krok), listwa(.92*krok-.6*relief, .27*krok-.35*relief)]


def molet(p, w, wzor):
    """Zęby w siatce naprzemiennej, tylko te, które mieszczą się w całości wewnątrz gładkiej ramki."""
    if wzor == 'Gładki':
        return []
    rozwiniecie = [V(x, w.R*math.asin(y/w.R), 0) for x, y in obrys_nogi(w)]
    pole = Part.Face(Part.makePolygon(rozwiniecie+[rozwiniecie[0]]))
    try:
        pole = pole.makeOffset2D(-p['Ramka'], 2) if p['Ramka'] > 0 else pole
    except Exception:
        return []   # ramka zajęła całą nogę
    krok = p['Podzialka']
    dol, gora = ksztalt_zeba(krok, w.relief, wzor)
    wzorzec, srodek = zab_moletu(w, dol, gora), (w.x0+w.x1)/2
    zeby, n, m = [], int(w.l/krok)+1, int(2*w.y/krok)+2
    for i in range(-n, n+1):
        for j in range(-m, m+1):
            # W skośnym listwy układają się jak cegły: co trzecia pozycja w rzędzie.
            if (i+j) % 2 or (wzor == 'Skośny' and i % 3):
                continue
            x, luk = srodek+i*krok/2, j*krok/2
            if not all(pole.isInside(V(x+dx, luk+dy, 0), 1e-4, True) for dx, dy in dol):
                continue
            z = obrocony(wzorzec, math.degrees(luk/w.R)*-1, OS_X, V(0, 0, -w.os))
            z.translate(V(x, 0, 0))
            zeby.append(z)
    return zeby


def noga(p, w, wzor, o):
    trzon = trzon_profilowy(surowy_trzon(w, w.R-w.relief), w, p, o)
    trzon, liczba, ubytek = kieszenie(trzon, w, p, o)
    s = polacz_noge(trzon, w, p)
    zeby = molet(p, w, wzor)
    if not zeby:
        return s, 0, liczba, ubytek
    # Jedno wspólne scalenie zamiast setek kolejnych: kilkanaście razy szybciej.
    s = s.fuse(zeby)
    if len(s.Solids) != 1 or not s.isValid():
        raise ValueError('Molet nie połączył się z nogą; zmień podziałkę lub wysokość.')
    return s.Solids[0], len(zeby), liczba, ubytek


# ---------------------------------------------------------------- stopka i motylek

def jaskolczy_ogon(p, luz):
    """Wpust stopki (luz = 0) albo pasujący wypust podeszwy. Przekrój stały, więc oba drukują się bez podpór."""
    szyjka, glab = .16*p['StopkaDl'], min(.5*p['StopkaGr'], 2.)
    b0, b1, h = szyjka-luz, szyjka+.6*glab-luz, glab-1.5*luz
    dl = p['StopkaSzer']-2-2*luz
    s = wyciagnij([V(-b0, 0, 0), V(b0, 0, 0), V(b1, 0, h), V(-b1, 0, h)], V(0, dl, 0))
    s.translate(V(0, -p['StopkaSzer']/2, 0))
    return s


def stopka(p, w, typ, p_podeszwy=None):
    """Uchwyt z uszami i podeszwa z TPU wsuwana z boku do oporu."""
    szer, dl, gr = p['StopkaSzer'], p['StopkaDl'], p['StopkaGr']
    spod = -w.zs-gr
    plyta = zaokragl(pudlo(-dl/2, -szer/2, spod, dl, szer, gr), 1.2)
    s = plyta.fuse(uszy(p, w.d, w.a, -w.zs-.5))
    wpust = jaskolczy_ogon(p, 0)
    wpust.translate(V(0, 0, spod))
    s = otwory_zawiasu(p, w.d, s, 1).cut(wpust)
    return bryla(s, 'uchwyt stopki'), podeszwa(p_podeszwy or p, typ, spod)


def podeszwa(p, typ, spod):
    szer, dl, guma = p['StopkaSzer'], p['StopkaDl'], p['TPU']
    klocek = pudlo(-dl/2, -szer/2, spod-guma, dl, szer, guma)
    if typ == 'Płaska':
        s = zaokragl(klocek, 1.2)
    else:
        r = (dl*dl/4+guma*guma)/(2*guma)
        s = os_sruby(r, -szer/2, szer/2, 0, spod+r-guma).common(klocek)
    wypust = jaskolczy_ogon(p, .1)
    wypust.translate(V(0, 0, spod))
    s = s.fuse(wypust)
    # Bieżnik płytszy niż 1/4 podeszwy, żeby cienka guma się nie rozdarła.
    for i in range(-int(dl/4), int(dl/4)+1):
        glebokosc = min(.55, guma/4)
        if p.get('_tryb') == TRYBY[2] and typ == 'Płaska':
            # V-kształtne rowki zamiast poziomego stropu. Nie zmieniamy wypustu i powierzchni styku.
            z0 = spod-guma
            b = .3
            h = min(glebokosc, b/math.tan(math.radians(p['KatNawisu'])))
            y = -szer/2-1
            narzedzie = wyciagnij([V(i*2-b,y,z0-.1), V(i*2+b,y,z0-.1),
                                   V(i*2+b,y,z0), V(i*2,y,z0+h), V(i*2-b,y,z0)], V(0,szer+2,0))
            s = s.cut(narzedzie)
        else:
            s = s.cut(pudlo(i*2-.3, -szer/2-1, spod-guma-.1, .6, szer+2, .1+glebokosc))
    return bryla(s, 'podeszwa TPU')


def motylek(p, z):
    r, h = z['klucz']/PIERW3+1.5, z['wys']
    rodzaj = z.get('rodzaj', 'Motylek')
    R = p['MotylekSzer']/2
    if rodzaj == 'Motylek':
        s = walec(r, h).fuse(zaokragl(pudlo(-R, -2.5, 0, 2*R, 5, h), 1.2))
    elif rodzaj in ('Dwuramienny', 'Trójramienny', 'Pięcioramienny'):
        ramiona = {'Dwuramienny': 2, 'Trójramienny': 3, 'Pięcioramienny': 5}[rodzaj]
        koniec = max(1.5, min(2.5, (R-r)/2))
        ramie = walec(koniec, h, x=R-koniec).fuse(pudlo(0, -koniec, 0, R-koniec, 2*koniec, h))
        s = walec(r, h).fuse([obrocony(ramie, i*360/ramiona) for i in range(ramiona)])
    elif rodzaj == 'Moletowany':
        # Trójkątne ścianki tworzą krzyżujące się ukośne grzbiety.
        liczba = 36
        glebokosc = min(.55, (R-r)/2)
        poziomy = max(2, round(h/1.5))
        if p.get('_tryb', TRYBY[0]) != TRYBY[0]:
            glebokosc = min(glebokosc, h/poziomy*math.tan(math.radians(p['KatNawisu']))*.85)
        pierscienie = []
        for j in range(poziomy+1):
            pierscienie.append([V((R-glebokosc*((i+j)%2))*math.cos(i*2*math.pi/liczba),
                                  (R-glebokosc*((i+j)%2))*math.sin(i*2*math.pi/liczba),
                                  h*j/poziomy) for i in range(liczba)])
        sciany = [Part.Face(Part.makePolygon(k+[k[0]])) for k in (pierscienie[0][::-1], pierscienie[-1])]
        for A,B in zip(pierscienie, pierscienie[1:]):
            for i in range(liczba):
                j = (i+1)%liczba
                trojkaty = ((A[i], A[j], B[i]), (A[j], B[j], B[i])) if A[i].Length > A[j].Length else ((A[i], A[j], B[j]), (A[i], B[j], B[i]))
                for t in trojkaty:
                    sciany.append(Part.Face(Part.makePolygon(list(t)+[t[0]])))
        s = Part.Solid(Part.Shell(sciany))
        if s.Volume < 0:
            s.reverse()
    else:
        # Pionowe żebra chwytowe nie wymagają podpór.
        liczba = 12
        glebokosc = min(1.2, (R-r)/2)
        punkty = []
        for i in range(2*liczba):
            kat = i*math.pi/liczba
            promien = R if i % 2 == 0 else R-glebokosc
            punkty.append(V(promien*math.cos(kat), promien*math.sin(kat), 0))
        s = wyciagnij(punkty, V(0, 0, h))
    s = s.cut(szesciokat(z['klucz']+2*p['LuzNakretki'], z['nak']+1, h-z['nak']))
    return bryla(s.cut(walec(z['otwor']/2, h+2, z=-1)), 'motylek')


def okucia(p, z, gotowe_pokretlo=None):
    """Śruba i nakrętka do podglądu złożenia, w układzie zawiasu."""
    y0 = -z['pakiet']/2+z['zaglebienie']
    if z['leb'] == 'Sześciokątny':
        leb = obrocony(szesciokat(z['leb_szer'], z['leb_wys']), 30)
    else:
        leb = walec(z['leb_szer']/2, z['leb_wys'])
    leb.translate(V(0, 0, -z['leb_wys']))
    sruba = leb.fuse(walec(z['m']/2, z['dlugosc']))
    sruba.rotate(V(), OS_X, -90)
    sruba.translate(V(0, y0, 0))
    nakretka = (gotowe_pokretlo.copy() if gotowe_pokretlo is not None else motylek(p,z)) if z['motylek'] else szesciokat(z['klucz'], z['nak']).cut(walec(z['otwor']/2, z['nak']))
    nakretka.rotate(V(), OS_X, -90)
    nakretka.translate(V(0, z['koniec']-z['wys'], 0))
    return [(sruba, STAL), (nakretka, POMARANCZOWY if z['motylek'] else STAL)]


# ---------------------------------------------------------------- całość

@lru_cache(maxsize=4)
def _czesci(wymiary, opcje, gwint):
    p, o = dict(wymiary), dict(opcje)
    w = wylicz(p, o)
    def ustaw(k):
        return dict(p, _tryb=tryb_czesci(o,k))
    pn = ustaw('Nogi')
    n, zeby, liczba, ubytek = noga(pn, w, wzor_nogi(o), o)
    uchwyt, guma = stopka(ustaw('Stopki'), w, o['TypStopki'], ustaw('Podeszwy'))
    pokretla = {strona: motylek(ustaw('Pokretla'+strona),z)
                for strona,z in (('Gora',w.g),('Dol',w.d)) if z['motylek']}
    return dict(w=w, podstawa=podstawa(ustaw('Podstawa'), w, gwint), noga=n, zeby=zeby, stopka=uchwyt, tpu=guma,
                gladka=polacz_noge(trzon_profilowy(surowy_trzon(w,w.R), w, pn, o), w, pn),
                kieszenie=liczba, ubytek=ubytek, motylki=list(pokretla.values()), pokretla=pokretla)


def generuj(p, o, gwint=True):
    """Zmiana widoku, materiałów lub kolorów nie przelicza brył."""
    bez_wplywu = {'Stol', 'StolDl', 'OdstepDruku', 'KatStopki'}
    p = {**{k:v for k,v,*_ in PARAMETRY}, **p}
    o = {**DOMYSLNE, **o}
    return _czesci(tuple((k,v) for k,v in p.items() if k not in bez_wplywu),
                   tuple((k,v) for k,v in o.items() if k not in ('Widok','Grupowanie','OrientacjaDruku','PodgladNawisow') and not k.startswith(('Material','Kolor'))), bool(gwint))


def ustaw_przy_nodze(s, w, kat, azymut):
    """Przenosi bryłę z układu nogi na jej miejsce w statywie."""
    t = obrocony(s, 90-kat, OS_Y)
    t.translate(V(w.os, 0, -w.zg))
    t.rotate(V(), OS_Z, azymut)
    return t


def ustaw_przy_stopce(s, w, kat, pochylenie, azymut):
    rot = math.radians(90-kat)
    t = obrocony(s, pochylenie, OS_Y)
    t.translate(V(w.os+w.l*math.cos(rot), 0, -w.zg-w.l*math.sin(rot)))
    t.rotate(V(), OS_Z, azymut)
    return t


def polozenie(p, widok):
    """Kąt nóg i pochylenie stopek. Złożona stopka chowa podeszwę do środka walca."""
    return (0., 90.) if widok == 'Złożony' else (p['Kat'], p['KatStopki'])


def zlozenie(p, cz, widok, o=None):
    w = cz['w']
    kat, pochylenie = polozenie(p, widok)
    o = o or DOMYSLNE
    wynik = [(cz['podstawa'].copy(), kolor_czesci(o,'Podstawa'))]
    (sruba, stal), nakretka = okucia(p, w.g, cz['pokretla'].get('Gora'))
    dolne = okucia(p, w.d, cz['pokretla'].get('Dol'))
    if w.g['motylek']:
        nakretka = (nakretka[0], kolor_czesci(o,'PokretlaGora'))
    if w.d['motylek']:
        dolne[1] = (dolne[1][0], kolor_czesci(o,'PokretlaDol'))
    for azymut in (0, 120, 240):
        # Łeb siedzi w uchu podstawy, więc śruba nie obraca się razem z nogą.
        wynik.append((ustaw_przy_nodze(sruba, w, KAT_PODSTAWY, azymut), stal))
        for s, kolor in ((cz['noga'], kolor_czesci(o,'Nogi')), nakretka):
            wynik.append((ustaw_przy_nodze(s, w, kat, azymut), kolor))
        for s, kolor in [(cz['stopka'], kolor_czesci(o,'Stopki')), (cz['tpu'], kolor_czesci(o,'Podeszwy'))]+dolne:
            wynik.append((ustaw_przy_stopce(s, w, kat, pochylenie, azymut), kolor))
    return wynik


def bryly_ruchome(p, cz, kat, pochylenie, azymut):
    """Uproszczone bryły jednej nogi do kontroli kolizji; nakrętki jako koła, które zataczają."""
    w = cz['w']
    def os_okuc(z):
        return okucia(p, z)[0][0].fuse(os_sruby(z['promien'], z['koniec']-z['wys'], z['koniec']))
    przy_stopce = {'stopka': cz['stopka'], 'podeszwa': cz['tpu'], 'śruba dolna': os_okuc(w.d)}
    wynik = {'noga': ustaw_przy_nodze(cz['gladka'], w, kat, azymut),
             'śruba górna': ustaw_przy_nodze(os_okuc(w.g), w, KAT_PODSTAWY, azymut)}
    wynik.update({k: ustaw_przy_stopce(s, w, kat, pochylenie, azymut) for k, s in przy_stopce.items()})
    return wynik


def kolizje(p, cz, kat, pochylenie):
    """Pary części, które przenikają się w danym położeniu. Trzy nogi są jednakowe, więc wystarczy sąsiad."""
    jedna, sasiad = (bryly_ruchome(p, cz, kat, pochylenie, az) for az in (0, 120))
    pary = [('podstawa', cz['podstawa'], k, s) for k, s in jedna.items()]
    nazwy = list(jedna)
    pary += [(a, jedna[a], b, jedna[b]) for i, a in enumerate(nazwy) for b in nazwy[i+1:]]
    pary += [(a, jedna[a], 'sąsiednia '+b, sasiad[b]) for a in nazwy for b in nazwy]
    return [f'{a} – {b}' for a, s, b, t in pary
            if s.BoundBox.intersect(t.BoundBox) and s.common(t).Volume > .05]


def czesci_do_druku(p, cz, typ_stopki):
    """Części obrócone płaską stroną na stół: najpierw sztywne, osobno podeszwy z TPU."""
    plyta = obrocony(cz['podstawa'], 180, OS_X)
    guma = cz['tpu'] if typ_stopki == 'Płaska' else obrocony(cz['tpu'], 90, OS_X)
    sztywne = [(plyta, POMARANCZOWY)]+[(cz['noga'], SZARY)]*3+[(cz['stopka'], POMARANCZOWY)]*3
    sztywne += [(m, POMARANCZOWY) for m in cz['motylki'] for _ in range(3)]
    return sztywne, [(guma, CZARNY)]*3


def obwiednia(s):
    """Dokładna obwiednia. Zwykłe BoundBox zawyża bryły z gwintem o prawie 1 mm i część wisiałaby nad stołem."""
    return s.optimalBoundingBox(False, False)


def rozloz(czesci, szerokosc, y0=0., odstep=6.):
    """Układa części rzędami w zadanej szerokości stołu. Zwraca części i koniec ostatniego rzędu."""
    x, y, rzad, wynik = 0., y0, 0., []
    for s, kolor in czesci:
        bb = obwiednia(s)
        if x > 0 and x+bb.XLength > szerokosc:
            x, y, rzad = 0., y+rzad+odstep, 0.
        t = s.copy()
        t.translate(V(x-bb.XMin, y-bb.YMin, -bb.ZMin))
        wynik.append((t, kolor))
        x, rzad = x+bb.XLength+odstep, max(rzad, bb.YLength)
    return wynik, y+rzad


def uklad_do_druku(p, cz, typ_stopki):
    sztywne, miekkie = czesci_do_druku(p, cz, typ_stopki)
    pierwsze, koniec = rozloz(sztywne, p['Stol'])
    drugie, _ = rozloz(miekkie, p['Stol'], koniec+15)
    return pierwsze+drugie


def odczytaj(obj):
    """Poprawione wymiary, opcje i lista poprawek dla obiektu dokumentu."""
    p = {k: float(getattr(getattr(obj, k), 'Value', getattr(obj,k))) if hasattr(obj, k) else v for k, v, *_ in PARAMETRY}
    o = {k: str(getattr(obj, k)) if hasattr(obj, k) else DOMYSLNE[k] for k in OPCJE}
    q, uwagi = dopasuj(p, o)
    return q, o, uwagi


def zapisz_3mf(obj, folder):
    from produkcja import eksportuj
    p, o, _ = odczytaj(obj)
    return eksportuj(p, o, generuj(p, o, obj.GwintRzeczywisty), folder)


class Model:
    def __init__(self, obj):
        obj.Proxy = self
        for k, wartosc, opis, podpowiedz in PARAMETRY:
            self.dodaj_wymiar(obj, k, wartosc, f'{opis}. {podpowiedz}')
        for k, wartosci in OPCJE.items():
            obj.addProperty('App::PropertyEnumeration', k, 'Ustawienia', ' – '.join(OPIS_OPCJI[k]))
            setattr(obj, k, wartosci)
            setattr(obj, k, DOMYSLNE[k])
        obj.addProperty('App::PropertyBool', 'GwintRzeczywisty', 'Wymiary',
                        'Wycina gwint G 1/2. Bez niego zostaje gładki otwór i podgląd liczy się szybciej.')
        obj.GwintRzeczywisty = True
        obj.addProperty('App::PropertyString', 'Stan', 'Diagnostyka', 'Wymiary statywu, poprawki programu i kolizje')
        obj.setEditorMode('Stan', 1)

    @staticmethod
    def dodaj_wymiar(obj, klucz, wartosc, opis):
        typ = 'App::PropertyFloat' if klucz == 'ZwezenieNogi' else 'App::PropertyAngle' if klucz in ('Kat', 'KatStopki', 'KatNawisu') else 'App::PropertyLength'
        obj.addProperty(typ, klucz, 'Wymiary', opis)
        setattr(obj, klucz, wartosc)

    def onDocumentRestored(self, obj):
        """Uzupełnia właściwości bez zmiany dawnych wyborów."""
        if not hasattr(obj, 'Szczelina'):
            return
        if not hasattr(obj, 'Stol'):
            obj.Szerokosc = obj.Srednica
        for k, v, opis, podpowiedz in PARAMETRY:
            if not hasattr(obj, k):
                self.dodaj_wymiar(obj, k, v, f'{opis}. {podpowiedz}')
        for k, wartosci in OPCJE.items():
            stara = str(getattr(obj, k)) if hasattr(obj, k) else DOMYSLNE[k]
            if not hasattr(obj, k):
                obj.addProperty('App::PropertyEnumeration', k, 'Ustawienia', ' – '.join(OPIS_OPCJI[k]))
            setattr(obj, k, wartosci)
            setattr(obj, k, stara if stara in wartosci else DOMYSLNE[k])

    def execute(self, obj):
        # Dokumenty z wersji 0.1 i 0.2 zachowują swoje dawne generatory.
        if not hasattr(obj, 'SrubaGora'):
            from geometria_stara import Model as StaryModel
            return StaryModel.execute(self, obj)
        if not hasattr(obj, 'Szczelina'):
            from geometria_v020 import Model as Model020
            return Model020.execute(self, obj)
        try:
            self.zbuduj(obj)
        except Exception as e:
            obj.Stan = str(e)
            App.Console.PrintError(f'Statywy: {e}\n')
            raise

    def zbuduj(self, obj):
        p, o, uwagi = odczytaj(obj)
        cz = generuj(p, o, obj.GwintRzeczywisty)
        stan = opis_statywu(p, cz['w'])
        if uwagi:
            stan.append('Dopasowano: '+', '.join(uwagi))
            App.Console.PrintWarning('Statywy dopasowały wymiary:\n  '+'\n  '.join(uwagi)+'\n')
        if o['Wzor'] != wzor_nogi(o):
            stan.append('Molet działa tylko na prostym klasycznym wycinku walca; wybór wzoru zachowano')
        if wzor_nogi(o) != 'Gładki' and not cz['zeby']:
            stan.append('Brak miejsca na molet')
        stan.append(f"Noga: {o['ProfilNogi']}, {o['BudowaNogi']}; objętość {cz['noga'].Volume/1000:.2f} cm³")
        if o['BudowaNogi'] in KONSTRUKCJE[2:]:
            stan.append(f"Kieszenie: {cz['kieszenie']}, usunięto {cz['ubytek']/1000:.2f} cm³" if cz['kieszenie'] else 'Brak miejsca na kieszenie przy wybranej ściance i wymiarach')
        if o['BudowaNogi'] == KONSTRUKCJE[1] and o['ProfilNogi'] == PROFILE[0]:
            stan.append('Klasyczny wycinek walca już wykorzystuje pełną dostępną obwiednię; heavy duty pozostawia go pełnym')
        if o['BudowaNogi'] != KONSTRUKCJE[0]:
            stan.append('Wariant konstrukcyjny bez potwierdzonej nośności; wymaga prób obciążeniowych')
        if o['Widok'] == 'Do druku':
            from produkcja import stoly, podglad
            plan = stoly(p,o,cz)
            czesci = podglad(plan,p)
            stan.append(f'{len(plan)} osobnych stołów. Ten obiekt jest podglądem; do zapisu użyj Eksportuj oddzielne 3MF (wybierz części)')
            oceny = [c.ocena for _,grupa in plan for c in grupa if c.ocena is not None]
            if oceny:
                stan.append(f'FDM: {len(oceny)} ocenionych części, potencjalne nawisy {sum(a.pole_nawisow for a in oceny):.1f} mm²; sprawdź mostki i podpory w slicerze')
            else:
                stan.append('FDM: analiza nawisów wyłączona')
        else:
            czesci = zlozenie(p, cz, o['Widok'], o)
            zle = kolizje(p, cz, *polozenie(p, o['Widok']))
            stan.append('KOLIZJA: '+', '.join(zle) if zle else 'Kolizji brak')
        obj.Shape = Part.Compound([s for s, _ in czesci])
        if App.GuiUp:
            obj.ViewObject.DiffuseColor = [kolor for s, kolor in czesci for _ in s.Faces]
        obj.Stan = '. '.join(stan)+'.'

    def dumps(self):
        return None

    def loads(self, state):
        pass
