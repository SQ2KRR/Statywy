# SPDX-License-Identifier: MIT
"""Zacisk stołowy: rama, wymienna kostka, śruba drukowana albo stalowa, stopka i okładziny. Jednostki: mm.

Układ użytkowy: wierzch górnego ramienia na z = 0, oś śruby M6 pod stopę podstawy w osi Z, blat po stronie +X.
"""
import math
from functools import lru_cache

import Part

from stw_bryly import V, OS_X, OS_Y, bryla, graniastoslup, na_scianie, obrocony, obrotowa, prostokat, pudlo, szesciokat, walec, warstwy
from stw_gwinty import bruzda, gwint_zewnetrzny, objetosc_bruzdy, zwoj
from stw_kolory import STAL
from stw_napisy import tabliczka
from stw_pokretla import motylek
from stw_produkcja import Czesc
from stw_ramie import wstawka
from stw_system_wymiary import AKCENT, BUDOWY_SYS, GUMA, KORPUS, PROFILE_ZAC, RUCHOME, SRUBY_ZACISKU, TLO, WSTAWKI, ze_wstawkami
from statywy_wymiary import luz_gwintu
from stw_jezyk import T

GR_DOLNEGO, GR_GRZBIETU = 28., 14.           # rama zacisku; pozostałe grubości zależą od profilu
ZAPAS_ZACISKU = 13.                          # miejsce pod najgrubszym blatem: stopka 7 mm, zwój 4 mm i 2 mm luzu
KOSTKA, WYS_KOSTKI = 26., 14.                # wymienna kostka z gwintem albo gniazdem nakrętki
R_STOPKI, WYS_STOPKI, CZOP_STOPKI = 14., 7., 4.5
LEB_SRUBY, KOLNIERZ_SRUBY = 12., 2.
FAZA_RAMY = 1.2
KOLOR_BLATU = (.72, .58, .42)


def wymiary_zacisku(p):
    blat, G = p['GruboscBlatu'], p['GlebokoscZacisku']
    profil = p.get('ProfilZac', PROFILE_ZAC[0])
    if profil == PROFILE_ZAC[0]:
        profil = (PROFILE_ZAC[2], PROFILE_ZAC[3], PROFILE_ZAC[1])[BUDOWY_SYS.index(p.get('BudowaSys', BUDOWY_SYS[0]))]
    i = PROFILE_ZAC.index(profil)-1
    szer = max(34., p.get('SzerZacisku',0.) or (34.,40.,56.)[i])
    gora = max(12., p.get('GrGoryZacisku',0.) or (12.,16.,22.)[i])
    grzbiet = max(12., p.get('GrGrzbietuZacisku',0.) or (12.,16.,24.)[i])
    z1 = -gora                    # spód górnego ramienia leży na blacie
    # Obie okładziny zwiększają rozstaw szczęk. Skok roboczy śruby pozostaje ten sam.
    z2 = z1-blat-ZAPAS_ZACISKU-2*p.get("GumaBlatu",0.)             # wierzch dolnego ramienia
    z3 = z2-GR_DOLNEGO
    xs = G-20                           # oś śruby dociskowej
    xm = (G-GR_GRZBIETU)/2              # oś śruby M6 pod stopę podstawy
    okno = z3+8                         # spód okna na kostkę; 8 mm pod nią przenosi docisk
    dlugosc = GR_DOLNEGO+blat+ZAPAS_ZACISKU    # gwint: od główki pod ramieniem do blatu przy najcieńszym blacie
    # Drobny gwint M12 dłuższy niż 100 mm (ponad 57 zwojów) nie buduje się pewnie, więc reszta trzonu przy główce
    # zostaje gładka. Najcieńszy blat, który da się ścisnąć, rośnie wtedy o długość gładkiego odcinka.
    g = SRUBY_ZACISKU[p['SrubaZacisku']]
    gwint = min(dlugosc, 100.) if g.get('skok', 9) < 2 else dlugosc
    return dict(profil=profil, szer=szer, gora=gora, grzbiet=grzbiet, T=blat, G=G, z1=z1, z2=z2, z3=z3, xs=xs, xm=xm, okno=okno, L=dlugosc, Lg=gwint, zp=z2+ZAPAS_ZACISKU)


def obrys_ramy(w):
    """Profil C z trójkątnymi wzmocnieniami w wewnętrznych narożach, gdzie rama odgina się pod dociskiem; w układzie (x, z)."""
    G, z1, z2, z3, g, f, c = w['G'], w['z1'], w['z2'], w['z3'], w['grzbiet'], 8., 4.
    return [(-g+c, z3), (G-c, z3), (G, z3+c), (G, z2), (f, z2), (0, z2+f), (0, z1-f), (f, z1), (G, z1),
            (G, -c), (G-c, 0), (-g+c, 0), (-g, -c), (-g, z3+c)]


def na_boku_ramy(s, w, znak):
    """Z płaszczyzny (x, z) na bok ramy −Y albo +Y; dla +Y obrys trzeba podać odbity, bo oś X ściany biegnie wstecz."""
    if znak < 0:
        return na_scianie(s, V(0, -w['szer']/2, 0), OS_X, V(0, -1, 0))
    return na_scianie(s, V(0, w['szer']/2, 0), V(-1, 0, 0), OS_Y)


def ksztalt_wstawki_ramy(w):
    """Pas w kształcie „7” wzdłuż górnego ramienia i grzbietu, omija okno kostki; w układzie (x, z)."""
    a = min(7., .42*w['gora'], .42*w['grzbiet'])          # szerokość pasa
    x0, x1, z0 = -w['grzbiet']/2-a/2, w['G']-7, -w['gora']/2+a/2
    dol = w['z2']+2
    return [(x0, dol+a/2), (x0+a/2, dol), (x0+a, dol+a/2), (x0+a, z0-a-1.5), (x0+a+1.5, z0-a), (x1-a/2, z0-a), (x1, z0-a/2), (x1-a/2, z0),
            (x0+3, z0), (x0, z0-3)]


def odbity(punkty):
    return [(-x, y) for x, y in punkty[::-1]]


def wstawki_ramy(p):
    """Dwie wstawki na swoich miejscach w układzie użytkowym."""
    w = wymiary_zacisku(p)
    ksztalt = ksztalt_wstawki_ramy(w)
    lewa, prawa = na_boku_ramy(wstawka(ksztalt)[1], w, -1), na_boku_ramy(wstawka(odbity(ksztalt))[1], w, 1)
    return [s.translated(V(-w['xm'], 0, 0)) for s in (lewa, prawa)]


GNIAZDO_TABLICZKI = 1.4


def rozmiar_tabliczki(w):
    """(szerokość, wysokość) na zewnętrznej ścianie grzbietu."""
    return w['szer']-2*FAZA_RAMY-5, min(15., .3*(-w['z3']))


def na_grzbiecie(s, w):
    return na_scianie(s, V(-w['grzbiet'], 0, (w['z3']+w['z1'])/2+6), V(0, -1, 0), V(-1, 0, 0))


def tabliczka_ramy(p):
    w = wymiary_zacisku(p)
    return [na_grzbiecie(s.translated(V(0, 0, -GNIAZDO_TABLICZKI)), w).translated(V(-w['xm'], 0, 0)) for s in tabliczka(p['NapisSys'], *rozmiar_tabliczki(w))]


def gniazda_ozdob(p, w):
    """Narzędzia do gniazd wstawek i tabliczki, w układzie ramy."""
    ksztalt, (szer, wys) = ksztalt_wstawki_ramy(w), rozmiar_tabliczki(w)
    pole = warstwy(prostokat(szer+.3, wys+.3, min(szer, wys)*.22), [(-GNIAZDO_TABLICZKI, 0), (1, 0)])
    return [na_boku_ramy(wstawka(ksztalt)[0], w, -1), na_boku_ramy(wstawka(odbity(ksztalt))[0], w, 1), na_grzbiecie(pole, w)]


def rama_zacisku(p):
    """Rama w kształcie C."""
    w = wymiary_zacisku(p)
    G, z1, z3, szer = w['G'], w['z1'], w['z3'], w['szer']
    s = warstwy(obrys_ramy(w), [(0, -FAZA_RAMY), (FAZA_RAMY, 0), (szer-FAZA_RAMY, 0), (szer, -FAZA_RAMY)])
    s = na_scianie(s, V(0, szer/2, 0), OS_X, V(0, -1, 0))
    if w['profil'] == PROFILE_ZAC[3] and szer >= 46.:
        for y in (-szer/2, szer/2-5):
            s = s.fuse(graniastoslup([V(-w['grzbiet']+2,y,-1),V(G-4,y,-1),V(-w['grzbiet']+2,y,p.get('ZebroRamy',9.))], V(0,5,0)))
    # Okno na wymienną kostkę: przelotowe w poprzek ramy, więc w druku ma pionowe ściany.
    s = s.cut(pudlo(w['xs']-KOSTKA/2-.2, -szer/2-1, w['okno'], KOSTKA+.4, szer+2, WYS_KOSTKI+.4))
    # Przejście śruby dociskowej z daszkiem 45° w stronę, która w druku jest górą.
    r = 8.8
    k = r/math.sqrt(2)
    przejscie = walec(r, GR_DOLNEGO+2, w['xs'], 0, z3-1).fuse(
        graniastoslup([V(w['xs']-k, k, z3-1), V(w['xs'], 2*k, z3-1), V(w['xs']+k, k, z3-1)], V(0, 0, GR_DOLNEGO+2)))
    s = s.cut(przejscie)
    # Śruba M6×20 pod stopę podstawy: łeb chowa się 5 mm w spodzie ramienia i nie dotyka blatu.
    s = s.cut(walec(3.3, w['gora']+2, w['xm'], 0, z1-1)).cut(szesciokat(10.3, 5.1, z1-.1).translated(V(w['xm'], 0, 0)))
    if ze_wstawkami(p):
        s = s.cut(gniazda_ozdob(p, w))
    return bryla(s.translated(V(-w['xm'], 0, 0)), T('rama zacisku'))


def kostka_zacisku(p, dokladny=True):
    """Kostka w układzie druku (oś otworu pionowo): z gwintem dla śruby drukowanej albo z gniazdem nakrętki dla stalowej."""
    g = SRUBY_ZACISKU[p['SrubaZacisku']]
    s = pudlo(-KOSTKA/2, -KOSTKA/2, 0, KOSTKA, KOSTKA, WYS_KOSTKI)
    if 'skok' in g:
        luz = luz_gwintu(p['LuzGwintuSys'], p['GwintSys'])+.1
        r = g['d']/2+luz
        s = s.cut(walec(r-g['h'] if dokladny else r, WYS_KOSTKI+2, z=-1))
        if not dokladny:
            return bryla(s, T('kostka zacisku'))
        s = s.cut(zwoj(r-g['h'], g['skok'], g['h'], g['wierzch'], g['zbocze'], WYS_KOSTKI))
        # Fazy ułatwiają trafienie śrubą.
        for stozek in (Part.makeCone(r+.6, r-g['h'], g['h']+.6, V(0, 0, 0)), Part.makeCone(r-g['h'], r+.6, g['h']+.6, V(0, 0, WYS_KOSTKI-g['h']-.6))):
            s = s.cut(stozek)
    else:
        # Nakrętka leży w gnieździe od góry; śruba, dociskając blat, wciska ją w dno gniazda.
        s = s.cut(walec(g['d']/2+.25, WYS_KOSTKI+2, z=-1)).cut(szesciokat(g['klucz']+.3, g['nakretka']+1, WYS_KOSTKI-g['nakretka']))
    return bryla(s, T('kostka zacisku'))


def _zarys_glowki(r, z0):
    """Główka z kołnierzem: od osi na stole do początku trzonu na wysokości `z0`."""
    return [(0, 0), (15, 0), (16, 1), (16, LEB_SRUBY-1), (15, LEB_SRUBY), (r+1, LEB_SRUBY), (r+1, z0)]


def _zarys_czopa(z):
    """Czop pod stopkę na końcu trzonu, który sięga wysokości `z`."""
    return [(4., z), (4., z+CZOP_STOPKI-.6), (3.4, z+CZOP_STOPKI), (0, z+CZOP_STOPKI)]


def _wybrania_glowki():
    """Osiem wybrań daje chwyt palcom; są pionowe, więc drukują się bez podpór."""
    katy = [i*math.pi/4 for i in range(8)]
    return Part.Compound([walec(3.2, LEB_SRUBY+2, 17.5*math.cos(kat), 17.5*math.sin(kat), -1) for kat in katy])


def _nacieta_sruba(g, z0, zg, koniec, wybrania):
    """Cała śruba z bruzdą naciętą od wysokości zg do końca albo None, gdy cięcie się nie udało."""
    r, rd, skok = g['d']/2, g['d']/2-g['h'], g['skok']
    # Trzon przechodzi w gwint stożkiem 45°: drukuje się bez podpór, a płaski próg zostawiał po cięciu
    # błonę o zerowej grubości i siatka do druku nie była zamknięta. Gdy na stożek brak miejsca,
    # gwint wychodzi wprost z kołnierza.
    stozek = r-rd+.1
    trzon = [(rd-.1, z0), (rd-.1, zg-stozek), (r, zg)] if zg-z0 > stozek+.2 else [(r, z0)]
    pelna = obrotowa([*_zarys_glowki(r, z0), *trzon, (r, koniec), *_zarys_czopa(koniec)])
    # Bruzda zaczyna się o zwój wcześniej, w cienkim trzonie; bliżej kołnierza nie może, bo by go nacięła.
    start = zg-skok if zg-2*skok > z0 else zg
    zwoje = objetosc_bruzdy(g, koniec-zg)
    for poprawka in (0., .02, -.02):
        try:
            s = pelna.cut(bruzda(g, r+poprawka, start, koniec+skok))
            ubytek = pelna.Volume-s.Volume
            if s.isValid() and len(s.Solids) == 1 and zwoje*.9 < ubytek < zwoje*1.1:
                return s.cut(wybrania)
        except Exception:   # OCCError albo CADKernelError, zależnie od wydania FreeCAD
            continue
    return None


def _sklejona_sruba(g, z0, zg, koniec, wybrania):
    """Śruba sklejona z główki, gotowego gwintu i czopa albo None, gdy nie udało się z żadną zakładką."""
    r, rdzen = g['d']/2, g['d']/2-g['h']-.1
    try:
        gwint = gwint_zewnetrzny(g, koniec-zg).translated(V(0, 0, zg))
    except Exception:
        return None
    for zakladka in (1.2, .7, 1.9, .3):
        # Wybrania wycinamy przed sklejeniem, bo każde cięcie bryły z gwintem to kolejna okazja do błędu jądra geometrii.
        glowka = obrotowa([*_zarys_glowki(r, z0), (rdzen, z0), (rdzen, zg+zakladka), (0, zg+zakladka)]).cut(wybrania)
        czop = obrotowa([(0, koniec-zakladka), (4., koniec-zakladka), *_zarys_czopa(koniec)[1:]])
        try:
            s = gwint.fuse([glowka, czop])
            if s.isValid() and len(s.Solids) == 1 and s.Volume > gwint.Volume+glowka.Volume*.8:
                return s
        except Exception:
            continue
    return None


@lru_cache(maxsize=16)
def _sruba(nazwa, grubosc_blatu):
    """Buduje drukowaną śrubę i zwraca ją razem z wysokością, od której liczą się zwoje.

    Najpierw nacinamy bruzdę w gotowej śrubie obrotowej: to jedno działanie, szybkie i pewne.
    Gdy OpenCASCADE sobie z nim nie radzi, sklejamy gwint z główką i czopem. Kolejne próby mają gwint krótszy
    o ułamek milimetra, a gładki trzon przy główce o tyle dłuższy.
    """
    g, w = SRUBY_ZACISKU[nazwa], wymiary_zacisku({'SrubaZacisku': nazwa, 'GruboscBlatu': grubosc_blatu, 'GlebokoscZacisku': 55.})
    z0, wybrania = LEB_SRUBY+KOLNIERZ_SRUBY, _wybrania_glowki()
    koniec = z0+w['L']
    for buduj, skrocenia in ((_nacieta_sruba, (0., .05, .1, .2, .4)), (_sklejona_sruba, (0., .4, .9, 1.6, 2.5))):
        for skrocenie in skrocenia:
            zg = koniec-w['Lg']+skrocenie
            s = buduj(g, z0, zg, koniec, wybrania)
            if s is not None:
                return s, zg
    raise ValueError(T('Nie udało się zbudować śruby zacisku; zmień grubość blatu o 1 mm.'))


def sruba_zacisku(p, dokladny=True):
    """Drukowana śruba w układzie druku: główka na stole, gwint do góry, na końcu czop pod stopkę.

    W szybkim podglądzie gwint zastępuje gładki pręt o średnicy rdzenia, bo zbudowanie drobnego gwintu trwa kilka sekund.
    """
    if dokladny:
        return _sruba(p['SrubaZacisku'], p['GruboscBlatu'])[0]
    g, L = SRUBY_ZACISKU[p['SrubaZacisku']], wymiary_zacisku(p)['L']
    r, z0 = g['d']/2, LEB_SRUBY+KOLNIERZ_SRUBY
    return obrotowa([*_zarys_glowki(r, z0), (r-g['h'], z0), (r-g['h'], z0+L), *_zarys_czopa(z0+L)])


def faza_gwintu(p):
    """Wysokość w układzie śruby, od której liczą się zwoje: tu i co skok wyżej leży środek bruzdy."""
    return _sruba(p['SrubaZacisku'], p['GruboscBlatu'])[1]


def pokretlo_zacisku(p):
    """Pokrętło nakładane na łeb stalowej śruby M6 albo M8."""
    g = SRUBY_ZACISKU[p['SrubaZacisku']]
    z = dict(klucz=g['klucz'], nak=g['leb'], wys=g['leb']+3, otwor=g['d']+.5, rodzaj='Pięcioramienny')
    return motylek({'MotylekSzer': 40., 'LuzNakretki': p['LuzSys']}, z)


def stopka_dociskowa(p):
    """Krążek między śrubą a blatem, w układzie druku: płaską stroną na stole, gniazdem do góry."""
    g = SRUBY_ZACISKU[p['SrubaZacisku']]
    r = (4. if 'skok' in g else g['d']/2)+p['LuzSys']
    s = obrotowa([(0, 0), (R_STOPKI-1, 0), (R_STOPKI, 1), (R_STOPKI, WYS_STOPKI-1), (R_STOPKI-1, WYS_STOPKI), (0, WYS_STOPKI)])
    return bryla(s.cut(walec(r, CZOP_STOPKI+.2, z=WYS_STOPKI-CZOP_STOPKI-.2)), T('stopka dociskowa'))


def dlugosc_sruby_stalowej(p):
    """Najkrótsza typowa długość śruby stalowej, która przejdzie przez ramię i sięgnie najcieńszego blatu."""
    return math.ceil((wymiary_zacisku(p)['L']+2)/10)*10


def okladziny(p, w, x_sruby, z_stopki):
    """Miękkie krążki i pasy, które chronią blat; naklejane na górną szczękę i stopkę."""
    t = p['GumaBlatu']
    if not t:
        return []
    gora = pudlo(9-w['xm'], 1-w['szer']/2, w['z1']-t, w['G']-10, w['szer']-2, t)
    return [Czesc('OkladzinaGorna', 'TPU', gora, GUMA), Czesc('OkladzinaStopki', 'TPU', walec(R_STOPKI-1, t, x_sruby, 0, z_stopki), GUMA)]


def czesci_ramy(p):
    """Rama i to, co się w nią wkleja: wstawki boków i tabliczka na grzbiecie."""
    rama = rama_zacisku(p)
    # Na boku profil C drukuje się bez nawisów.
    czesci = [Czesc('Zacisk', p['MaterialSys'], rama, KORPUS, druk=obrocony(rama, 90, OS_X))]
    if ze_wstawkami(p):
        plaskie = tabliczka(p['NapisSys'], *rozmiar_tabliczki(wymiary_zacisku(p)))
        czesci += [Czesc(f'WstawkaZacisku_{i}', p['MaterialSys'], s, WSTAWKI, druk=obrocony(s, 270-180*i, OS_X)) for i, s in enumerate(wstawki_ramy(p), 1)]
        czesci += [Czesc(nazwa, p['MaterialSys'], s, rola, druk=plaska)
                   for nazwa, s, rola, plaska in zip(('Tabliczka_tlo', 'Tabliczka_napis'), tabliczka_ramy(p), (TLO, AKCENT), plaskie)]
    return czesci


def koniec_sruby(p, dokladny):
    """Wysokość końca śruby otwartej prawie na najgrubszy blat.

    Wypada do jednego zwoju niżej, tak żeby zarys trafił w gwint kostki: w podglądzie części nie mogą się przenikać.
    """
    g, w = SRUBY_ZACISKU[p['SrubaZacisku']], wymiary_zacisku(p)
    koniec = w['zp']-WYS_STOPKI+CZOP_STOPKI-.2
    if 'skok' not in g or not dokladny:
        return koniec
    # Zwój śruby leży pół skoku nad środkiem jej bruzdy, a bruzda kostki na całkowitych wielokrotnościach skoku od jej spodu.
    zwoj_sruby = koniec-dlugosc_sruby_drukowanej(w)+faza_gwintu(p)+g['skok']/2
    return koniec-(zwoj_sruby-(w['okno']+.2)) % g['skok']


def dlugosc_sruby_drukowanej(w):
    return LEB_SRUBY+KOLNIERZ_SRUBY+w['L']+CZOP_STOPKI


def zacisk_stolowy(p, dokladny=True):
    """Części zacisku w położeniu złożonym, otwartego na największą grubość blatu, i bryły pomocnicze do podglądu."""
    g, w = SRUBY_ZACISKU[p['SrubaZacisku']], wymiary_zacisku(p)
    os, koniec = V(w['xs']-w['xm'], 0, 0), koniec_sruby(p, dokladny)

    def czesc(nazwa, material, plaska, rola, z, odwrocona=False):
        """Część z układu druku na swoje miejsce na osi śruby."""
        stojaca = obrocony(plaska, 180, OS_X) if odwrocona else plaska
        return Czesc(nazwa, material, stojaca.translated(os+V(0, 0, z)), rola, druk=plaska)
    rama, *ozdoby = czesci_ramy(p)
    czesci = [rama, czesc('Kostka', p['MaterialSys'], kostka_zacisku(p, dokladny), RUCHOME, w['okno']+.2)]
    # Blat do podglądu; jego krawędź opiera się o wzmocnienie w narożu ramy, 8 mm przed grzbietem.
    dodatki = [(pudlo(8-w['xm'], -60, w['z1']-w['T']-p['GumaBlatu'], w['G']+60, 120, w['T']), KOLOR_BLATU)]
    if 'skok' in g:
        czesci.append(czesc('Sruba', p['MaterialSys'], sruba_zacisku(p, dokladny), AKCENT, koniec-dlugosc_sruby_drukowanej(w)))
    else:
        dlugosc = dlugosc_sruby_stalowej(p)
        dodatki.append((walec(g['d']/2, dlugosc, z=koniec-dlugosc).translated(os), STAL))
        czesci.append(czesc('PokretloZacisku', p['MaterialPokretelSys'], pokretlo_zacisku(p), AKCENT, koniec-dlugosc-(g['leb']+3)))
    stopka = czesc('Stopka', p['MaterialSys'], stopka_dociskowa(p), RUCHOME, koniec+.2+WYS_STOPKI-CZOP_STOPKI, odwrocona=True)
    return czesci+[stopka]+okladziny(p, w, os.x, stopka.bryla.BoundBox.ZMax)+ozdoby, dodatki
