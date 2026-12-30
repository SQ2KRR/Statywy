# SPDX-License-Identifier: MIT
"""Generator bryłowy statywu. Jednostki: mm i stopnie."""
import math
import os
from functools import lru_cache

import FreeCAD as App
import Part

from stw_geometria_stara import bryla, pudlo, walec
from statywy_wymiary import (DOMYSLNE, GWINT_DZ, GWINT_SKOK, OPCJE, OPIS_OPCJI, PARAMETRY, PIERW3, WERSJA,
                             dopasuj, opis_statywu, wylicz, tryb_czesci, kolor_czesci, TRYBY, wzor_nogi, PROFILE, KONSTRUKCJE, PRZEBIEGI,
                             KSZTALTY_STOPKI, LUZ_RUCHU, LUZ_WLASNY, MOLETY, WZOR_MECH, ma_molet, pol_szerokosci_stopki, stopka_wycinek, typ_podeszwy, zasieg_taktycznej)
from stw_profile_nog import trzon_profilowy, kieszenie
from stw_jezyk import T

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
    czesci = [prawe, zderzak(p, w)]
    if p.get('_wzmocnienie'):
        # Ucho drukuje się warstwami w poprzek, więc pęka u nasady. Wspornik po stronie środka płyty
        # podwaja tam przekrój; noga i pokrętło nigdy w to miejsce nie wchodzą.
        a, pol = w.a, w.g['jezyk']/2+p['Luz']
        wys = min(.9*w.zg, 1.2*a)
        for y in (-pol-w.g['ucho'], pol):
            czesci.append(wyciagnij([V(-a+.05, y, w.zg+.5), V(-a-wys, y, w.zg+.5), V(-a-wys, y, w.zg), V(-a+.05, y, w.zg-wys)],
                                    V(0, w.g['ucho'], 0)))
    s = otwory_zawiasu(p, w.g, lewe.fuse(czesci), -1)   # podstawa drukuje się do góry nogami
    s.translate(V(w.os, 0, -w.zg))
    # Naroża uszu wychodziły poza płytę; łuk współosiowy zostawia 2,4 mm ścianki przy otworze.
    return s.common(walec(w.r_obrysu, w.zg+w.a+p['Plyta']+2, z=-w.zg-w.a-1))


def helisa(skok, wysokosc, promien):
    """Linia śrubowa z osobną krawędzią na każdy zwój.

    `Part.makeHelix` daje jedną krawędź na całą długość. Bryła z niej wygląda poprawnie, ale przy części
    długości cięcie w FreeCAD 26.3 po cichu niczego nie wycina. Zero na końcu to kąt stożka: bez niego
    `makeLongHelix` zwęża się o 1°.
    """
    return Part.Wire(Part.makeLongHelix(skok, wysokosc, promien, 0.).Edges)


def narzedzia_gwintu(p, dol, gora):
    """Bryły do wycięcia gniazda G 1/2: otwór, bruzda gwintu i fazy wejściowe."""
    wys = .640327*GWINT_SKOK
    rmax = GWINT_DZ/2+p['Kompensacja']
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
        wynik = _wytnij_narzedzia(s, narzedzia_gwintu({'Kompensacja': luz+poprawka}, dol, gora), ogranicznik)
        if wynik is not None:
            return wynik
    raise ValueError(T('Nie udało się wyciąć gwintu G 1/2. Zmień luz gwintu o 0,05 mm.'))


def rowki_obrzeza(p, promien, z0, wys, srodek=None, pomin=()):
    """Pionowe rowki V na walcowej krawędzi o danym promieniu: prosty molet, który drukuje się bez podpór.

    `pomin` to lista (kąt, półkąt) w stopniach: tam rowków nie ma, bo z krawędzi wychodzą uszy zawiasów.
    """
    srodek = srodek or V()
    g = min(max(p['Relief'], .3), .9)
    n = max(12, int(round(2*math.pi*promien/p['Podzialka'])))
    pol = .55*g
    wzor = wyciagnij([V(promien-g, 0, z0-.1), V(promien+.3, -pol-.3, z0-.1), V(promien+.3, pol+.3, z0-.1)], V(0, 0, wys+.2))
    rowki = []
    for i in range(n):
        kat = i*360/n
        if any(abs((kat-k+180) % 360-180) < polkat for k, polkat in pomin):
            continue
        r = obrocony(wzor, kat)
        r.translate(srodek)
        rowki.append(r)
    return Part.Compound(rowki)


def podstawa(p, w, gwint):
    """Płyta z mufą i uszami po jednej stronie. Druk: płaską płytą na stole, bez podpór."""
    t, faza = p['Plyta'], .5
    dol = t-max(p['Gwint'], t)
    s = walec(w.R, t-faza).fuse(Part.makeCone(w.R, w.R-faza, faza, V(0, 0, t-faza)))
    if dol < 0:
        s = s.fuse(walec(p['Mufa']/2, -dol+1, z=dol))
    zawias = zawias_podstawy(p, w)
    s = s.fuse([obrocony(zawias, kat) for kat in (0, 120, 240)])
    if p.get('_molet_podstawy'):
        # Rowki tylko między uszami: przy uszach krawędź płyty przechodzi w zawias.
        polkat = math.degrees(math.asin(min(1., (w.g['pakiet']/2+1.5)/w.R)))
        s = s.cut(rowki_obrzeza(p, w.R, 0, t, pomin=[(k, polkat) for k in (0, 120, 240)]))
    if gwint:
        s = wytnij_gwint(s, p['Kompensacja'], dol, t)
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
    if wzor == 'Prążkowany':
        # Krótkie listwy wzdłuż nogi, ułożone jak cegły: dobrze trzymają przy obracaniu statywu w dłoni.
        return [[(-dl, -sz), (dl, -sz), (dl, sz), (-dl, sz)]
                for dl, sz in ((.8*krok, .24*krok), (.8*krok-.6*relief, .24*krok-.35*relief))]
    k = 1/math.sqrt(2)
    def listwa(dl, sz):
        return [(k*(u-v), k*(u+v)) for u, v in ((-dl, -sz), (dl, -sz), (dl, sz), (-dl, sz))]
    return [listwa(.92*krok, .27*krok), listwa(.92*krok-.6*relief, .27*krok-.35*relief)]


def molet(p, w, wzor):
    """Zęby w siatce naprzemiennej, tylko te, które mieszczą się w całości wewnątrz gładkiej ramki."""
    if wzor not in MOLETY:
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


def pancerz(trzon, w):
    """Wygląd nogi mecha: trzy płaskie płyty zamiast łuku, linie podziału w jodełkę, grzbiet i nity.

    Wszystko mieści się w dawnej obwiedni walca, więc składanie i zawiasy zostają bez zmian,
    a ozdoby leżą na wierzchu nogi i drukują się bez podpór.
    """
    def z(y):
        return math.sqrt(w.R**2-y*y)-w.os
    y1, dol = .38*w.y, w.z_plecow-1
    przekroj = [V(-2*w.a, y, zz) for y, zz in ((-w.y-1, dol), (-w.y-1, z(w.y)), (-w.y, z(w.y)), (-y1, z(y1)),
                                              (y1, z(y1)), (w.y, z(w.y)), (w.y+1, z(w.y)), (w.y+1, dol))]
    s = trzon.common(wyciagnij(przekroj, V(w.l+4*w.a, 0, 0)))
    xa, xb = max(w.xg, w.x0)+2, min(w.xd, w.x1)-2
    if xb-xa < 14 or y1 < 5:
        return s   # na krótkiej albo wąskiej nodze zostają same płyty
    # Linie podziału: rowki 0,8 mm tylko w wierzchniej warstwie, żeby nie osłabiać przekroju.
    skora = s.cut(s.translated(V(0, 0, -.8)))
    k, b, wys = min(7., (xb-xa)/5), 1.4, 4*w.a
    rowki = []
    for xc in (xa+(xb-xa)/3, xa+2*(xb-xa)/3):
        for znak in (-1, 1):
            rowki.append(wyciagnij([V(xc-k, znak*(w.y+1), dol), V(xc-k+b, znak*(w.y+1), dol),
                                    V(xc+b, 0, dol), V(xc, 0, dol)], V(0, 0, wys)))
    s = s.cut(Part.Compound(rowki).common(skora))
    # Grzbiet i nity wystają ponad środkową płytę, ale nie ponad walec złożonego statywu.
    obwiednia_walca = walec(w.R, w.l+4*w.a, -2*w.a, 0, -w.os, OS_X)
    z0 = z(y1)-.3
    ozdoby = [pudlo(xa+k+4, -.16*w.y, z0, xb-xa-2*k-6, .32*w.y, 1.5)]
    ozdoby += [walec(1.4, .9, x, y, z0) for x in (xa+2.5, xb-2.5) for y in (-y1+2.8, y1-2.8)]
    return s.fuse([o.common(obwiednia_walca) for o in ozdoby]).removeSplitter()


def noga(p, w, wzor, o):
    trzon = trzon_profilowy(surowy_trzon(w, w.R-w.relief), w, p, o)
    trzon, liczba, ubytek = kieszenie(trzon, w, p, o)
    if wzor == WZOR_MECH:
        trzon = pancerz(trzon, w)
    s = polacz_noge(trzon, w, p)
    zeby = molet(p, w, wzor)
    if not zeby:
        return s, 0, liczba, ubytek
    # Jedno wspólne scalenie zamiast setek kolejnych: kilkanaście razy szybciej.
    s = s.fuse(zeby)
    if len(s.Solids) != 1 or not s.isValid():
        raise ValueError(T('Molet nie połączył się z nogą; zmień podziałkę lub wysokość.'))
    return s.Solids[0], len(zeby), liczba, ubytek


# ---------------------------------------------------------------- stopka i motylek

def obrys_stopki(p, w, z, wys):
    """Graniastosłup o obrysie płytki stopki; wspólny dla uchwytu i podeszwy, żeby zawsze się pokrywały."""
    szer, dl = p['StopkaSzer'], p['StopkaDl']
    if w.taktyczna:
        # Kanciasty obrys ze ściętymi narożami i wcięciem z przodu, które dzieli czoło na dwa pazury.
        xi, xo = zasieg_taktycznej(p)
        h, c, n, m = szer/2, .22*min(szer, dl), .18*dl, .16*szer
        punkty = [(-xi+c, -h), (xo-c, -h), (xo, -h+c), (xo, -m), (xo-n, 0), (xo, m), (xo, h-c), (xo-c, h),
                  (-xi+c, h), (-xi, h-c), (-xi, -h+c)]
        return wyciagnij([V(x, y, z) for x, y in punkty], V(0, 0, wys))
    if not w.wycinek:
        return zaokragl(pudlo(-dl/2, -szer/2, z, dl, szer, wys), 1.2)
    # Wycinek 120° wokół osi statywu: trzy stopki zamykają koniec złożonego walca tak, jak nogi jego bok.
    ro0, daleko = p['Szczelina']/PIERW3, 4*w.R
    klin = wyciagnij([V(ro0-w.os, 0, z), V(ro0-w.os+daleko/2, -daleko*PIERW3/2, z),
                      V(ro0-w.os+daleko/2, daleko*PIERW3/2, z)], V(0, 0, wys))
    s = klin.common(walec(w.R, wys, -w.os, 0, z)).common(pudlo(w.a-dl, -szer/2, z, dl, szer, wys))
    return zaokragl(s, 1.5)


def os_piora(p, w):
    """Położenie pióra w poprzek stopki: środek płytki."""
    if w.taktyczna:
        xi, xo = zasieg_taktycznej(p)
        return (xo-xi)/2
    return w.a-p['StopkaDl']/2 if w.wycinek else 0.


def jaskolczy_ogon(p, w, luz):
    """Wpust stopki (luz = 0) albo pasujące pióro podeszwy. Przekrój stały, więc oba drukują się bez podpór."""
    szyjka, glab = p['PioroSzer']/2, p['PioroWys']
    b0, b1, h = szyjka-luz, szyjka+.6*glab-luz, glab-1.5*luz
    x = os_piora(p, w)
    if w.wycinek:
        # Wpust otwarty z jednego boku, z drugiej strony 2,5 mm oporu mierzone w najwęższym miejscu pasa pióra.
        pol = min(pol_szerokosci_stopki(p, w, x-b1-luz), pol_szerokosci_stopki(p, w, x+b1+luz))
        y0, dl = -2*w.R, 2*w.R+pol-2.5-2*luz
    else:
        y0, dl = -p['StopkaSzer']/2, p['StopkaSzer']-2-2*luz
    s = wyciagnij([V(-b0, 0, 0), V(b0, 0, 0), V(b1, 0, h), V(-b1, 0, h)], V(0, dl, 0))
    s.translate(V(x, y0, 0))
    return s


def pancerz_stopki(p, w):
    """Dodatki stopki taktycznej na wierzchu płytki: ściana między uszami, żebra do pazurów i łby śrub.

    Po złożeniu noga leży nad zewnętrzną połową płytki, wierzchem 1 mm nad tymi dodatkami,
    dlatego nic tu nie sięga wyżej niż pół grubości zawiasu plus luz poniżej osi.
    """
    xi, xo = zasieg_taktycznej(p)
    szer, dl = p['StopkaSzer'], p['StopkaDl']
    gora, plyta = -w.a-LUZ_RUCHU-.5, -w.zs
    pol, ucho = w.d['pakiet']/2, w.d['ucho']
    czesci = []
    if gora-plyta > 1:
        # Ściana zaczyna się za torem skosu języka, jak w stopce-wycinku.
        r = w.a+LUZ_RUCHU
        x0 = max(w.a-3, (math.sqrt(2)*w.a-math.sqrt(2*r*r-2*w.a**2))/2+1.3)
        czesci.append(pudlo(x0, -pol, plyta-.5, w.a-x0, 2*pol, gora-plyta+.5))
        # Żebra biegną od uszu do nasady pazurów i podpierają płytkę tam, gdzie stopka dźwiga ciężar.
        koniec = xo-.22*min(szer, dl)
        for y in (-pol, pol-ucho):
            czesci.append(wyciagnij([V(w.a-.5, y, plyta-.5), V(koniec, y, plyta-.5), V(koniec, y, plyta+1.2),
                                     V(w.a-.5, y, gora)], V(0, ucho, 0)))
    # Ozdobne łby śrub w narożach, niskie, żeby nie zawadzały o nogę.
    r, c = min(3., .05*szer), .22*min(szer, dl)
    for x in (-xi+c*.55+r, xo-c-r-1):
        for y in (-szer/2+c*.55+r, szer/2-c*.55-r):
            czesci.append(szesciokat(2*r, 1.2, plyta-.2).translated(V(x, y, 0)))
    return Part.Compound(czesci) if len(czesci) == 1 else czesci[0].fuse(czesci[1:])


def stopka(p, w, typ, p_podeszwy=None):
    """Uchwyt z uszami i podeszwa z TPU wsuwana z boku do oporu."""
    gr = p['StopkaGr']
    spod = -w.zs-gr
    s = obrys_stopki(p, w, spod, gr).fuse(uszy(p, w.d, w.a, -w.zs-.5))
    if w.wycinek:
        # Ściana od zewnątrz wiąże oba uszy w jedno jarzmo. Koniec nogi obraca się nad nią.
        # Zaczyna się 1,3 mm za miejscem, do którego sięga skos języka przy stopce
        # dociśniętej do nogi (kąt 90° między nimi), więc nie ogranicza pochylenia stopki.
        pol, r = w.d['pakiet']/2, w.a+LUZ_RUCHU
        x_sciany = (math.sqrt(2)*w.a-math.sqrt(2*r*r-2*w.a**2))/2+1.3
        sciana = pudlo(x_sciany, -pol, -w.zs-.5, w.a-x_sciany, 2*pol, w.zs+.5)
        s = s.fuse(sciana.cut(os_sruby(r, -pol-1, pol+1)))
        # Naroża uszu przycięte łukiem złożonego statywu, tak samo jak w podstawie.
        s = s.common(walec(w.r_obrysu, w.zs+gr+w.a+2, -w.os, 0, spod-1))
    if w.taktyczna:
        s = s.fuse(pancerz_stopki(p, w))
    if w.wycinek and p.get('_molet_stopek'):
        # Ta sama podziałka co na podstawie; oś walca stopki to oś złożonego statywu.
        s = s.cut(rowki_obrzeza(p, w.R, spod, gr, V(-w.os, 0, 0)))
    wpust = jaskolczy_ogon(p, w, 0)
    wpust.translate(V(0, 0, spod))
    s = otwory_zawiasu(p, w.d, s, 1).cut(wpust)
    return bryla(s, T('uchwyt stopki')), podeszwa(p_podeszwy or p, w, typ, spod)


def podeszwa(p, w, typ, spod):
    szer, dl, guma = p['StopkaSzer'], p['StopkaDl'], p['TPU']
    x0 = os_piora(p, w)
    klocek = obrys_stopki(p, w, spod-guma, guma)
    if typ == 'Płaska':
        s = klocek
    else:
        r = (dl*dl/4+guma*guma)/(2*guma)
        s = os_sruby(r, -szer/2, szer/2, 0, spod+r-guma).common(pudlo(-dl/2, -szer/2, spod-guma, dl, szer, guma))
    pioro = jaskolczy_ogon(p, w, .1)
    pioro.translate(V(0, 0, spod))
    if w.wycinek:
        # Otwarty koniec pióra kończy się równo z krawędzią podeszwy.
        pioro = pioro.common(obrys_stopki(p, w, spod-1, guma+p['StopkaGr']))
    s = s.fuse(pioro)
    return bryla(bieznik(s, p, w, typ, spod, x0), 'podeszwa TPU')


def poprzeczne_szerokie(x0, z0, krok, b, pol, glebokosc, n):
    return [pudlo(x0+i*krok-b, -pol, z0-.1, 2*b, 2*pol, .1+glebokosc) for i in range(-n, n+1)]


def romby_chwytu(x0, z0, krok, glebokosc, zasieg):
    """Krzyżujące się rowki V pod ±45°: zostają ostre romby jak w molecie, które wciskają się w nierówności podłoża."""
    pol = min(.5*krok-.2, glebokosc)          # rowek V pod 45°: tyle samo w bok, co w głąb
    dl = 2.1*zasieg
    rowek = wyciagnij([V(-pol, -dl/2, z0-.1), V(pol, -dl/2, z0-.1), V(pol, -dl/2, z0), V(0, -dl/2, z0+pol), V(-pol, -dl/2, z0)], V(0, dl, 0))
    ile = int(1.05*zasieg/krok)+1
    kierunki = []
    for kat in (45, -45):
        wiazka = Part.Compound([rowek.translated(V(i*krok, 0, 0)) for i in range(-ile, ile+1)])
        wiazka.rotate(V(), V(0, 0, 1), kat)
        wiazka.translate(V(x0, 0, 0))
        kierunki.append(wiazka)
    return kierunki


def szczotka(podeszwa, z0, krok, glebokosc, guma):
    """Kołki na współśrodkowych okręgach, jak w silikonowej myjce. Zwraca warstwę do wycięcia z otworami na kołki.

    Kołek ma co najmniej 1,2 mm średnicy, czyli trzy ścieżki dyszy 0,4 mm; cieńszy drukarka FDM zrobi jako
    nitkę albo pominie. Wysokość do dwóch średnic, bo wyższy kołek z TPU kładzie się przy druku i przy użyciu.
    Podeszwa drukuje się spodem na stole, więc kołki rosną od stołu, a płyta nad nimi przerzuca mostki
    o długości odstępu między kołkami.
    """
    obrys = podeszwa.BoundBox
    krok = max(krok, 2.4)
    d = max(1.2, .5*krok)
    wys = min(glebokosc or 2*d, 2*d, .4*guma)
    sx, sy = (obrys.XMin+obrys.XMax)/2, (obrys.YMin+obrys.YMax)/2
    zasieg = math.hypot(obrys.XLength, obrys.YLength)/2+krok
    srodki = [(sx, sy)]
    for k in range(1, int(zasieg/krok)+1):
        r = k*krok
        ile = max(6, round(2*math.pi*r/krok))
        # Co drugi okrąg obrócony o pół kroku, żeby kołki nie układały się w promieniste rzędy.
        przesuniecie = (math.pi/ile) if k % 2 else 0.
        srodki += [(sx+r*math.cos(przesuniecie+2*math.pi*i/ile), sy+r*math.sin(przesuniecie+2*math.pi*i/ile)) for i in range(ile)]
    # Kołek przecięty brzegiem podeszwy zostawiłby skrawek węższy niż ścieżka dyszy, więc zostają tylko całe.
    zapas = d/2+.4
    def caly(x, y):
        return all(podeszwa.isInside(V(x+zapas*math.cos(a), y+zapas*math.sin(a), z0+.05), 1e-4, True)
                   for a in [i*math.pi/4 for i in range(8)])
    kolki = [walec(d/2, wys+.2, x, y, z0-.15) for x, y in srodki if caly(x, y)]
    warstwa = pudlo(obrys.XMin-1, obrys.YMin-1, z0-.1, obrys.XLength+2, obrys.YLength+2, .1+wys)
    return warstwa.cut(Part.Compound(kolki))


def czasze_przyssawek(x0, z0, krok, glebokosc, zasieg, pol):
    """Płytkie czasze w gładkim spodzie. Dociśnięta guma wypycha z nich powietrze i trzyma się gładkiego stołu."""
    d = .78*krok                                   # średnica czaszy; między czaszami zostaje gładka krawędź uszczelniająca
    r = (d*d/4+glebokosc**2)/(2*glebokosc)
    n, m = int(zasieg/krok)+2, int(pol/(.87*krok))+2
    return Part.Compound([Part.makeSphere(r, V(x0+i*krok+(krok/2 if j % 2 else 0), j*.87*krok, z0-r+glebokosc))
                          for i in range(-n, n+1) for j in range(-m, m+1)])


def bieznik(s, p, w, typ, spod, x0):
    """Wycina wzór w spodzie podeszwy. Wszystkie wzory są wcięte, więc wysokość statywu się nie zmienia."""
    rodzaj = p.get('_bieznik', 'Rowki poprzeczne')
    if rodzaj == 'Gładki':
        return s
    szer, dl, guma = p['StopkaSzer'], p['StopkaDl'], p['TPU']
    # Zasięg wzoru z obrysu podeszwy: mniej narzędzi tnących to krótsze liczenie.
    obrys = s.BoundBox
    pol = max(abs(obrys.YMin), abs(obrys.YMax))+1
    zasieg = max(abs(obrys.XMin-x0), abs(obrys.XMax-x0))+1
    z0 = spod-guma
    # Taktyczna ma grube klocki jak gąsienica; zwykła drobny bieżnik, żeby cienka guma się nie rozdarła.
    agresywny = rodzaj.startswith('Agresywny')
    gruby = w.taktyczna or rodzaj == 'Kostka terenowa'
    krok = p.get('BieznikPodzialka') or {'Wypustki': 4., 'Jodełka': 4., 'Maksymalny chwyt – romby': 3., 'Przyssawki': 5.,
                                         'Agresywny – głęboka jodełka': 7., 'Agresywny – klocki': 8.}.get(rodzaj, 6. if gruby else 2.)
    krok = max(krok, 1.5)
    # Agresywne tną do granicy 40 % gumy: głęboki rowek wgryza się w miękkie podłoże i sam się czyści.
    domyslna = (.4*guma if agresywny else min(1.6, guma/3) if gruby else min(.55, guma/4) if rodzaj == 'Rowki poprzeczne' else min(1., guma/4))
    glebokosc = min(p.get('BieznikGlebokosc') or domyslna, .4*guma)
    b = min(.8 if gruby else .3 if rodzaj == 'Rowki poprzeczne' else .6, .3*krok)      # połowa szerokości rowka
    n = int(zasieg/krok)+1
    if rodzaj == 'Maksymalny chwyt – romby':
        # Dwa cięcia po kolei: scalanie dwóch wiązek rowków w jedno narzędzie zjadało całą pamięć.
        for wiazka in romby_chwytu(x0, z0, krok, glebokosc, math.hypot(zasieg, pol)):
            s = s.cut(wiazka)
        return s
    if rodzaj.startswith('Szczotka'):
        return s.cut(szczotka(s, z0, p.get('BieznikPodzialka') or 2.4, p.get('BieznikGlebokosc'), guma))
    if rodzaj == 'Przyssawki':
        return s.cut(czasze_przyssawek(x0, z0, krok, glebokosc, zasieg, pol))
    if agresywny:
        b = .24*krok        # rowek prawie tak szeroki jak klocek: błoto i trawa mają którędy wyjść
    if rodzaj == 'Rowki poprzeczne' and p.get('_tryb') == TRYBY[2] and typ == 'Płaska':
        # V-kształtne rowki zamiast poziomego stropu. Nie zmieniamy wypustu i powierzchni styku.
        h = min(glebokosc, b/math.tan(math.radians(p['KatNawisu'])))
        return s.cut(Part.Compound([wyciagnij([V(x0+i*krok-b, -pol, z0-.1), V(x0+i*krok+b, -pol, z0-.1), V(x0+i*krok+b, -pol, z0),
                                               V(x0+i*krok, -pol, z0+h), V(x0+i*krok-b, -pol, z0)], V(0, 2*pol, 0)) for i in range(-n, n+1)]))
    poprzeczne = [pudlo(x0+i*krok-b, -pol, z0-.1, 2*b, 2*pol, .1+glebokosc) for i in range(-n, n+1)]
    if rodzaj == 'Rowki poprzeczne':
        return s.cut(Part.Compound(poprzeczne))
    m = int(pol/krok)+1
    if rodzaj == 'Agresywny – klocki':
        # Klocki w co drugim rzędzie przesunięte o pół podziałki, jak w oponie terenowej: zawsze któryś zaczepia krawędzią.
        s = s.cut(Part.Compound(poprzeczne_szerokie(x0, z0, krok, b, pol, glebokosc, n)))
        # Odcinki wzdłużne kończą się w środku rowków poprzecznych, więc nie stykają się ze sobą.
        return s.cut(Part.Compound([pudlo(x0+i*krok+b/2, (j+(.5 if i % 2 else 0))*krok-b, z0-.1, krok-b, 2*b, .1+glebokosc)
                                    for i in range(-n-1, n+1) for j in range(-m-1, m+2)]))
    if rodzaj == 'Kostka terenowa':
        wzdluzne = [pudlo(x0-zasieg-krok, j*krok-b, z0-.1, 2*zasieg+2*krok, 2*b, .1+glebokosc) for j in range(-m, m+1)]
        return s.cut(Part.Compound(poprzeczne).fuse(Part.Compound(wzdluzne)))
    if rodzaj.endswith('odełka'):
        # Dwa ramiona pod 35° spotykają się na osi stopki, jak w podeszwie buta.
        dlugosc = pol/math.cos(math.radians(35))+2
        para = []
        for znak in (1, -1):
            r = pudlo(-b, 0 if znak > 0 else -dlugosc, z0-.1, 2*b, dlugosc, .1+glebokosc)
            r.rotate(V(), V(0, 0, 1), znak*35)
            para.append(r)
        # Ramiona jednej jodełki stykają się tylko ze sobą, więc scala się parę, a nie wszystkie naraz.
        jodelka = para[0].fuse(para[1])
        return s.cut(Part.Compound([jodelka.translated(V(x0+i*krok, 0, 0)) for i in range(-n, n+int(pol*.7/krok)+2)]))
    # Wypustki: zostają okrągłe słupki ułożone w szachownicę, reszta spodu cofa się o głębokość bieżnika.
    slupki = [walec(.32*krok, glebokosc+.2, x0+i*krok+(krok/2 if j % 2 else 0), j*krok*.87, z0-.15)
              for i in range(-n-1, n+2) for j in range(-m-1, m+2)]
    warstwa = pudlo(x0-zasieg-krok, -pol-krok, z0-.1, 2*zasieg+2*krok, 2*pol+2*krok, .1+glebokosc)
    return s.cut(warstwa.cut(Part.Compound(slupki)))


def motylek(p, z):
    r, h = z['klucz']/PIERW3+1.5, z['wys']
    rodzaj = z.get('rodzaj', 'Motylek')
    R = z.get('szer', p.get('MotylekSzer', 20.))/2
    zeby, relief = int(round(z.get('zeby') or 0)), z.get('relief') or 0
    if rodzaj == 'Motylek':
        s = walec(r, h).fuse(zaokragl(pudlo(-R, -2.5, 0, 2*R, 5, h), 1.2))
    elif rodzaj in ('Dwuramienny', 'Trójramienny', 'Pięcioramienny'):
        ramiona = {'Dwuramienny': 2, 'Trójramienny': 3, 'Pięcioramienny': 5}[rodzaj]
        koniec = max(1.5, min(2.5, (R-r)/2))
        ramie = walec(koniec, h, x=R-koniec).fuse(pudlo(0, -koniec, 0, R-koniec, 2*koniec, h))
        s = walec(r, h).fuse([obrocony(ramie, i*360/ramiona) for i in range(ramiona)])
    elif rodzaj == 'Moletowany':
        # Trójkątne ścianki tworzą krzyżujące się ukośne grzbiety.
        liczba = max(12, 2*round(zeby/2)) if zeby else 36      # parzysta, bo zęby układają się w szachownicę
        glebokosc = min(relief or .55, (R-r)/2)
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
        liczba = max(6, zeby) if zeby else 12
        glebokosc = min(relief or 1.2, (R-r)/2)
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

@lru_cache(maxsize=64)
def _czesc(rodzaj, wymiary, opcje, gwint):
    """Jedna część z własną pamięcią podręczną, żeby podgląd pojedynczej części nie czekał na pozostałe."""
    p, o = dict(wymiary), dict(opcje)
    w = wylicz(p, o)
    def ustaw(k):
        return dict(p, _tryb=tryb_czesci(o, k), _molet_podstawy=o.get('MoletPodstawy') == 'Tak',
                    _molet_stopek=o.get('MoletStopek') == 'Tak', _wzmocnienie=o.get('Wzmocnienie') == 'Tak',
                    _bieznik=o.get('Bieznik', 'Rowki poprzeczne'))
    if rodzaj == 'podstawa':
        return podstawa(ustaw('Podstawa'), w, gwint)
    if rodzaj == 'noga':
        pn = ustaw('Nogi')
        return noga(pn, w, wzor_nogi(o), o)+(polacz_noge(trzon_profilowy(surowy_trzon(w, w.R), w, pn, o), w, pn),)
    if rodzaj == 'stopka':
        return stopka(ustaw('Stopki'), w, typ_podeszwy(o), ustaw('Podeszwy'))
    return {strona: motylek(ustaw('Pokretla'+strona), z) for strona, z in (('Gora', w.g), ('Dol', w.d)) if z['motylek']}


def czesc(rodzaj, wymiary, opcje, gwint):
    """Klucz pamięci bez nastaw, które danej części nie dotyczą: zmiana moletu nóg nie przelicza gwintu podstawy."""
    o = dict(opcje)
    if rodzaj != 'noga':
        o['Wzor'] = 'Gładki' if o.get('Wzor') != WZOR_MECH else o['Wzor']
    if rodzaj != 'podstawa':
        gwint = False
        o['MoletPodstawy'] = 'Nie'
    if rodzaj != 'stopka':
        o['MoletStopek'] = 'Nie'
        o['Bieznik'] = 'Gładki'
    return _czesc(rodzaj, wymiary, tuple(sorted(o.items())), gwint)


@lru_cache(maxsize=24)
def _czesci(wymiary, opcje, gwint):
    w = wylicz(dict(wymiary), dict(opcje))
    n, zeby, liczba, ubytek, gladka = czesc('noga', wymiary, opcje, gwint)
    uchwyt, guma = czesc('stopka', wymiary, opcje, gwint)
    pokretla = czesc('pokretla', wymiary, opcje, gwint)
    return dict(w=w, podstawa=czesc('podstawa', wymiary, opcje, gwint), noga=n, zeby=zeby, stopka=uchwyt, tpu=guma,
                gladka=gladka, kieszenie=liczba, ubytek=ubytek, motylki=list(pokretla.values()), pokretla=pokretla)


def klucze_generatora(p, o):
    """Nastawy, od których zależą bryły; zmiana widoku, materiałów lub kolorów ich nie przelicza."""
    bez_wplywu = {'Stol', 'StolDl', 'OdstepDruku', 'KatStopki'}
    p = {**{k: v for k, v, *_ in PARAMETRY}, **p}
    o = {**DOMYSLNE, **o}
    return (tuple((k, v) for k, v in p.items() if k not in bez_wplywu),
            tuple((k, v) for k, v in o.items() if k not in ('Widok', 'Grupowanie', 'OrientacjaDruku', 'PodgladNawisow')
                  and not k.startswith(('Material', 'Kolor'))))


def generuj(p, o, gwint=True):
    """Wszystkie części statywu."""
    return _czesci(*klucze_generatora(p, o), bool(gwint))


# Nazwy z listy części w oknie → (rodzaj części, sposób wyjęcia bryły z wyniku)
CZESCI_PODGLADU = {'Podstawa': ('podstawa', lambda x: x), 'Nogi': ('noga', lambda x: x[0]), 'Stopki': ('stopka', lambda x: x[0]),
                   'Podeszwy': ('stopka', lambda x: x[1]), 'PokretlaGora': ('pokretla', lambda x: x.get('Gora')),
                   'PokretlaDol': ('pokretla', lambda x: x.get('Dol'))}


def generuj_czesc(nazwa, p, o, gwint=True):
    """Jedna część z listy w oknie, bez budowania pozostałych."""
    rodzaj, wyjmij = CZESCI_PODGLADU[nazwa]
    return wyjmij(czesc(rodzaj, *klucze_generatora(p, o), bool(gwint)))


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


def polozenie(p, widok, w=None):
    """Kąt nóg i pochylenie stopek po złożeniu.

    Stopka prostokątna chowa podeszwę do środka walca, wycinek zostaje w poprzek i zamyka jego koniec,
    taktyczna odchyla się na zewnątrz nóg.
    Bez `w` zakłada stopkę prostokątną, jak w wersjach do 0.8.
    """
    if widok != 'Złożony':
        return p['Kat'], p['KatStopki']
    if w is not None and w.taktyczna:
        return 0., -90.   # duża stopka odchyla się na zewnątrz i kładzie podeszwą od nogi
    return (0., 0.) if w is not None and w.wycinek else (0., 90.)


def zlozenie(p, cz, widok, o=None):
    w = cz['w']
    kat, pochylenie = polozenie(p, widok, w)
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
    pary += [(a, jedna[a], T('sąsiednia ')+b, sasiad[b]) for a in nazwy for b in nazwy]
    return [f'{a} – {b}' for a, s, b, t in pary
            if s.BoundBox.intersect(t.BoundBox) and s.common(t).Volume > .05]


def czesci_do_druku(p, cz, typ_stopki):
    """Części obrócone płaską stroną na stół: najpierw sztywne, osobno podeszwy z TPU."""
    plyta = obrocony(cz['podstawa'], 180, OS_X)
    guma = cz['tpu'] if typ_stopki == 'Płaska' or cz['w'].wycinek or cz['w'].taktyczna else obrocony(cz['tpu'], 90, OS_X)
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
    from stw_produkcja import eksportuj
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
                        T('Wycina gwint G 1/2. Bez niego zostaje gładki otwór i podgląd liczy się szybciej.'))
        obj.GwintRzeczywisty = True
        obj.addProperty('App::PropertyString', 'Stan', 'Diagnostyka', T('Wymiary statywu, poprawki programu i kolizje'))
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
        # Statyw z wersji do 0.8 zachowuje swoją stopkę i pióro; nowy kształt wybiera się świadomie.
        stary = not hasattr(obj, 'KsztaltStopki')
        jedna_srednica = not hasattr(obj, 'MotylekSzerDol')
        # Dokument sprzed 1.3 mógł mieć własny luz gwintu; nowy wybór nie może go po cichu zastąpić.
        wlasny_luz = not hasattr(obj, 'LuzGwintu') and abs(float(obj.Kompensacja)-.2) > 1e-6
        for k, v, opis, podpowiedz in PARAMETRY:
            if not hasattr(obj, k):
                self.dodaj_wymiar(obj, k, v, f'{opis}. {podpowiedz}')
        for k, wartosci in OPCJE.items():
            stara = str(getattr(obj, k)) if hasattr(obj, k) else DOMYSLNE[k]
            if not hasattr(obj, k):
                obj.addProperty('App::PropertyEnumeration', k, 'Ustawienia', ' – '.join(OPIS_OPCJI[k]))
            setattr(obj, k, wartosci)
            setattr(obj, k, stara if stara in wartosci else DOMYSLNE[k])
        if wlasny_luz:
            obj.LuzGwintu = LUZ_WLASNY
        if jedna_srednica:
            # Przed 1.7 górne i dolne pokrętła miały wspólną średnicę.
            obj.MotylekSzerDol = obj.MotylekSzer
        if stary:
            obj.KsztaltStopki = KSZTALTY_STOPKI[1]
            obj.PioroSzer = .32*float(obj.StopkaDl)
            obj.PioroWys = min(.5*float(obj.StopkaGr), 2.)

    def execute(self, obj):
        # Dokumenty z wersji 0.1 i 0.2 zachowują swoje dawne generatory.
        if not hasattr(obj, 'SrubaGora'):
            from stw_geometria_stara import Model as StaryModel
            return StaryModel.execute(self, obj)
        if not hasattr(obj, 'Szczelina'):
            from stw_geometria_v020 import Model as Model020
            return Model020.execute(self, obj)
        try:
            self.zbuduj(obj)
        except Exception as e:
            obj.Stan = str(e)
            App.Console.PrintError(T("Statywy: {0}\n").format(e))
            raise

    def zbuduj(self, obj):
        p, o, uwagi = odczytaj(obj)
        cz = generuj(p, o, obj.GwintRzeczywisty)
        stan = opis_statywu(p, cz['w'])
        if uwagi:
            stan.append(T('Dopasowano: ')+', '.join(uwagi))
            App.Console.PrintWarning(T('Statywy dopasowały wymiary:\n  ')+'\n  '.join(uwagi)+'\n')
        if o['Wzor'] != wzor_nogi(o):
            stan.append(T('Molet i pancerz działają tylko na prostym klasycznym wycinku walca; wybór wzoru zachowano'))
        if o['TypStopki'] != typ_podeszwy(o):
            stan.append(T('Półokrągła podeszwa działa tylko ze stopką prostokątną; pozostałe mają płaską'))
        if ma_molet(o) and not cz['zeby']:
            stan.append(T('Brak miejsca na molet'))
        stan.append(T("Noga: {0}, {1}; objętość {2:.2f} cm³").format(T(o['ProfilNogi']), T(o['BudowaNogi']), cz['noga'].Volume/1000))
        if o['BudowaNogi'] in KONSTRUKCJE[2:]:
            stan.append(T("Kieszenie: {0}, usunięto {1:.2f} cm³").format(cz['kieszenie'], cz['ubytek']/1000) if cz['kieszenie'] else T('Brak miejsca na kieszenie przy wybranej ściance i wymiarach'))
        if o['BudowaNogi'] == KONSTRUKCJE[1] and o['ProfilNogi'] == PROFILE[0]:
            stan.append(T('Klasyczny wycinek walca już wykorzystuje pełną dostępną obwiednię; heavy duty pozostawia go pełnym'))
        if o['BudowaNogi'] != KONSTRUKCJE[0]:
            stan.append(T('Wariant konstrukcyjny bez potwierdzonej nośności; wymaga prób obciążeniowych'))
        if o['Widok'] == 'Do druku':
            from stw_produkcja import stoly, podglad
            plan = stoly(p,o,cz)
            czesci = podglad(plan,p)
            stan.append(T("{0} osobnych stołów. Ten obiekt jest podglądem; do zapisu użyj Eksportuj oddzielne 3MF (wybierz części)").format(len(plan)))
            oceny = [c.ocena for _,grupa in plan for c in grupa if c.ocena is not None]
            if oceny:
                stan.append(T("FDM: {0} ocenionych części, potencjalne nawisy {1:.1f} mm²; sprawdź mostki i podpory w slicerze").format(len(oceny), sum(a.pole_nawisow for a in oceny)))
            else:
                stan.append(T('FDM: analiza nawisów wyłączona'))
        else:
            czesci = zlozenie(p, cz, o['Widok'], o)
            zle = kolizje(p, cz, *polozenie(p, o['Widok'], cz['w']))
            stan.append('KOLIZJA: '+', '.join(zle) if zle else T('Kolizji brak'))
        obj.Shape = Part.Compound([s for s, _ in czesci])
        if App.GuiUp:
            obj.ViewObject.DiffuseColor = [kolor for s, kolor in czesci for _ in s.Faces]
        obj.Stan = '. '.join(stan)+'.'

    def dumps(self):
        return None

    def loads(self, state):
        pass
