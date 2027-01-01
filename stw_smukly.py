# SPDX-License-Identifier: MIT
"""Smukły statyw na śrubach M6 albo M8: głowica z trzema zawiasami, długie nogi i stopki. Jednostki: mm.

Układ statywu: oś pionowa Z, wierzch głowicy na z = 0. Układ nogi: oś zawiasu to Y przez początek układu, noga biegnie w stronę +X,
a jej zewnętrzna strona patrzy w +Z. Tak samo opisany jest przegub wysięgników, dzięki czemu zęby i wkładki są wspólne.
Noga ma stałą szerokość i drukuje się na boku: warstwy biegną wzdłuż niej, otwory zawiasów są okrągłe, a okna kratownicy pionowe.
"""
import math
from dataclasses import replace
from functools import lru_cache

import FreeCAD as App
import Part

from stw_bryly import (V, OS_X, OS_Y, bryla, foremny, graniastoslup, na_scianie, obrocony, obrotowa, odsun, prostokat, pudlo, szesciokat, walec, warstwy)
from stw_gwinty import wytnij_gwint
from stw_kolory import KOLORY, STAL
from stw_kratownica import kregi, szprychy, trojkaty
from stw_pokretla import karby, motylek
from stw_produkcja import Czesc, stoly_czesci
from stw_przegub import STEPIENIE, ZLACZA, wieniec, na_osi, obrot_wkladki, okno_wkladki, wkladka
from stw_ramie import wstawka
from stw_smukly_wymiary import (DOMYSLNE_SMU, ETYKIETY_SMU, G12, KARBOWANA, KOLCE, KRATOWNICA, NAD_OSIA, OPCJE_SMU, PARAMETRY_SMU, PIETA, PLYTA,
                                PLYTA_GLOWICY, PODPOWIEDZI_SMU, RAMIENNE, SAMOHAMOWNA, SRUBY, SRUBY_GORY, ZEBY, promien_osi, promien_rdzenia, sprawdz_smukly)
from stw_wlasciwosci import uzupelnij_wlasciwosci
from statywy_wymiary import luz_gwintu
from stw_jezyk import T

AZYMUTY = (0, 120, 240)
R_KONCA, PLYTA_STOPKI, UCHO_STOPKI = 8., 5., 5.           # ucho nogi przy stopce, grubość płyty i jej uszu
M5 = dict(d=5., klucz=8., leb=3.5, nakretka=5.)
DLUGOSC_KONCOWKI = 24.                                     # jak daleko gumowa końcówka nachodzi na nogę
PIERSCIEN_SZER, PIERSCIEN_WYS = 2.4, 3.4
SPOD_LBA, PODKLADKA = -4., 1.6                            # na czym opiera się łeb śruby w głowicy; grubość podkładki zawiasu


# ---------------------------------------------------------------- wymiary pochodne

def wymiary(p):
    g = SRUBY[p['SrubaSmu']]
    alfa = math.radians(p['KatSmu'])
    Ro = promien_osi(p)
    pieta = g['a']*math.sin(alfa)+PIETA*math.cos(alfa)     # jak wysoko nad oś sięga pięta złożonej nogi
    z_osi = -(PLYTA_GLOWICY+NAD_OSIA+max(g['r'], pieta))
    return dict(g=g, alfa=alfa, Ro=Ro, Rw=Ro-g['a'], R=p['SrednicaSmu']/2, z_osi=z_osi, B=g['B'], h=p['WysokoscSmu']/2, L=p['DlugoscSmu'],
                pol=g['B']/2+p['LuzSmu'], ucho=g['ucho'])


def pokretlo_szer(p):
    """Największe pokrętło, które obróci się pod płytą i obok rdzenia głowicy."""
    w = wymiary(p)
    return 2*math.floor(min(-w['z_osi']-PLYTA_GLOWICY, w['g']['a'])-.6)


def wysokosc_konca(w):
    """Połowa wysokości nogi przy stopce: noga zwęża się ku dołowi, bo tam zgina ją najmniejszy moment."""
    return max(R_KONCA, .7*w['h'])


# ---------------------------------------------------------------- noga

def zarys_nogi(p):
    """[(x, y)] zarysu nogi widzianej z boku, przeciwnie do ruchu wskazówek zegara; y > 0 to strona zewnętrzna."""
    w = wymiary(p)
    r, a, h, alfa = w['g']['r'], w['g']['a'], w['h'], w['alfa']
    n, u = (-math.sin(alfa), -math.cos(alfa)), (-math.cos(alfa), math.sin(alfa))
    # Pięta: kawałek płaskiej ściany, który po rozłożeniu leży na głowicy. Zaczyna się dokładnie naprzeciw osi, więc nie zahacza w ruchu.
    p0 = (a*n[0], a*n[1])
    p1 = (p0[0]+PIETA*u[0], p0[1]+PIETA*u[1])
    przy_osi = min(h, a-.6)
    luk = [(r*math.cos(math.radians(k)), r*math.sin(math.radians(k))) for k in range(100, 171, 14)]
    dol = [p0, (0., -przy_osi), (r*.8, -przy_osi), (r*.8+6+1.6*(h-przy_osi), -h)]
    gora = [(r+4+1.6*max(0., h-r), h), (0., r)]
    return dol+zakonczenie(p, w)+gora+luk+[p1]


def zakonczenie(p, w):
    """Koniec nogi: ucho na śrubę obrotowej stopki albo ścięcie równoległe do podłoża, które wchodzi w gumową końcówkę."""
    L, k = w['L'], wysokosc_konca(w)
    if p['StopkaSmu'] == PLYTA:
        luk = [(L+R_KONCA*math.cos(math.radians(a)), R_KONCA*math.sin(math.radians(a))) for a in range(-80, 81, 16)]
        return [(L-1.5*R_KONCA, -k), (L, -R_KONCA), *luk, (L, R_KONCA), (L-1.5*R_KONCA, k)]
    c = L*math.cos(w['alfa'])-p['GumaSmu']                 # odległość osi zawiasu od spodu nogi, prostopadle do podłoża
    x = lambda y: (c+y*math.sin(w['alfa']))/math.cos(w['alfa'])
    szyjka = L-DLUGOSC_KONCOWKI-1                          # odtąd noga ma stałą wysokość, żeby końcówka nasunęła się bez klinowania
    return [(szyjka, -k), (x(-k), -k), (x(.45*k), .45*k), (x(.45*k), k), (szyjka, k)]


def pas_nogi(p, odstep):
    """(x0, x1, górna i dolna granica jako funkcje x) płaskiego pola na boku nogi, `odstep` od krawędzi."""
    w = wymiary(p)
    r, h, k = w['g']['r'], w['h'], wysokosc_konca(w)
    x0 = r+5+1.6*max(0., h-r)
    x1 = w['L']-1.5*R_KONCA-(2 if p['StopkaSmu'] == PLYTA else DLUGOSC_KONCOWKI-1.5*R_KONCA+4)
    koniec = w['L']-(1.5*R_KONCA if p['StopkaSmu'] == PLYTA else DLUGOSC_KONCOWKI+1)
    y = lambda x: h+(k-h)*max(0., (x-x0+4))/(koniec-x0+4)-odstep
    return x0, x1, y


def pole_wkladki(p):
    """Zarys moletowanej wkładki: wydłużony sześciokąt zwężający się razem z nogą."""
    x0, x1, y = pas_nogi(p, 4.2)
    a, b = y(x0), y(x1)
    return [(x0+a*.8, -a), (x1-b*.8, -b), (x1, 0.), (x1-b*.8, b), (x0+a*.8, a), (x0, 0.)]


def okna_kratownicy(p):
    x0, x1, y = pas_nogi(p, max(3.4, 1.15*p['ZebroSmu']))
    return trojkaty(x0, x1, lambda x: -y(x), y, p['ZebroSmu'])


def noga(p):
    """Noga w układzie zawiasu. Druk: na boku."""
    w = wymiary(p)
    B, luz_otworu = w['B'], .3
    s = warstwy(zarys_nogi(p), [(0, -.8), (.8, 0), (B-.8, 0), (B, -.8)])
    wyciecia = [walec(w['g']['d']/2+luz_otworu, B+2, z=-1)]
    if p['StopkaSmu'] == PLYTA:
        wyciecia.append(walec(M5['d']/2+luz_otworu, B+2, w['L'], 0, -1))
    else:
        wyciecia += [Part.makeCone(3.6, 2.6, 1., V(w['L']-13, 0, 0)), Part.makeCone(2.6, 3.6, 1., V(w['L']-13, 0, B-1))]
    if p['BudowaSmu'] == KRATOWNICA:
        wyciecia += [warstwy(okno, [(-1, 1.8), (.8, 0), (B-.8, 0), (B+1, 1.8)]) for okno in okna_kratownicy(p)]
    else:
        gniazdo = wstawka(pole_wkladki(p))[0]
        wyciecia += [gniazdo.translated(V(0, 0, B)), obrocony(gniazdo, 180, OS_X)]
    s = na_os_zawiasu(s.cut(wyciecia), B)
    if p['ZawiasSmu'] == ZEBY:
        zl = ZLACZA[w['g']['przegub']]
        r = zl.klucz/math.sqrt(3)
        zeby = wieniec(r+1, 2., (0, 1-STEPIENIE, 1+STEPIENIE)).common(walec(r+.3, 10, z=-1))
        s = s.cut([na_osi(zeby, B/2, 0, znak) for znak in (1, -1)])
    return bryla(s, T('noga statywu'))


def na_os_zawiasu(s, B):
    """Z układu druku (leży na boku, z = 0…B) do układu zawiasu."""
    return obrocony(s.translated(V(0, 0, -B/2)), 90, OS_X)


def do_druku_na_boku(s, B):
    return obrocony(s, -90, OS_X).translated(V(0, 0, B/2))


def wkladka_nogi(p):
    """Moletowana wkładka w układzie druku: licem do góry. Rowki krzyżują się pod kątem 45° i zostawiają ostrosłupy w gładkiej ramce."""
    pole = pole_wkladki(p)
    srodek = odsun(pole, -2.6)
    s = warstwy(pole, [(-1.5, -1.62), (-.3, -.42), (.5, -.42), (.9, -.82)]).cut(warstwy(srodek, [(0, 0), (2, 0)]))
    molet = warstwy(srodek, [(-.1, 0), (.9, 0)]).cut(rowki_krzyzowe(srodek, 3.6, .85, .9))
    return bryla(s.fuse(molet), T('wkładka nogi'))


def rowki_krzyzowe(pole, skok, glebokosc, wierzch):
    """Rowki w kształcie V pod kątem ±45° przez cały wielokąt; `wierzch` to poziom powierzchni, którą nacinają."""
    x0, x1 = min(x for x, _ in pole), max(x for x, _ in pole)
    h = max(abs(y) for _, y in pole)+1
    g = glebokosc+.3
    # Po skosie rowek ma długość 2h·√2, a w poziomie rowki leżą co skok·√2.
    rowek = graniastoslup([V(-g, 0, wierzch+.3), V(g, 0, wierzch+.3), V(0, 0, wierzch-glebokosc)], V(0, 2*h*math.sqrt(2), 0)).translated(V(0, -h*math.sqrt(2), 0))
    co = skok*math.sqrt(2)
    ile = math.ceil((x1-x0+2*h)/co)
    return [obrocony(rowek, znak*45).translated(V((x0+x1)/2+(i-ile/2)*co, 0, 0)) for znak in (1, -1) for i in range(ile+1)]


# ---------------------------------------------------------------- głowica

def glowica(p, dokladny=True):
    """Płyta, trójkątny rdzeń i trzy pary uszu. Druk: płytą na stole."""
    w = wymiary(p)
    R, z0 = w['R'], -PLYTA_GLOWICY
    s = obrotowa([(0, 0), (R, 0), (R, z0+2.4), (R-2.4, z0), (0, z0)])
    rdzen = warstwy(foremny(3, 2*w['Rw']), [(w['z_osi']-.62*w['g']['r'], -2.), (w['z_osi']-.62*w['g']['r']+2., 0), (z0+1, 0)])
    s = s.fuse(rdzen.common(walec(R-1.2, 80, z=-70)))
    for azymut in AZYMUTY:
        s = s.fuse([obrocony(u, azymut) for u in uszy(p, w)])
    s = s.cut([obrocony(x, azymut) for azymut in AZYMUTY for x in otwory_uszu(p, w)])
    s = s.cut([x for x in (stopien_na_pierscien(R), ozdoba_plyty(p, w)) if x])
    return bryla(mocowanie_sprzetu(s, p, w, dokladny), T('głowica statywu'))


def uszy(p, w):
    """Dwa ucha zawiasu na azymucie 0; górą wchodzą w płytę, a krawędzie mają sfazowane."""
    r, Ro, z, gora = w['g']['r'], w['Ro'], w['z_osi'], -PLYTA_GLOWICY+1
    luk = [(Ro+r*math.cos(math.radians(k)), z+r*math.sin(math.radians(k))) for k in range(-150, 46, 15)]
    zarys = [(w['Rw']-2, z-.5*r), *luk, (w['R']-1.2, gora), (w['Rw']-2, gora)]
    # Ściana przy rdzeniu i wierzch w płycie zostają bez fazy.
    ucho = warstwy(zarys, [(0, 0), (w['ucho']-1.2, 0), (w['ucho'], -1.2)], set(range(1, len(zarys)-1)))
    prawe = obrocony(ucho, 90, OS_X).translated(V(0, -w['pol'], 0))   # zarys (promień, wysokość) staje w płaszczyźnie XZ, a grubość idzie w −Y
    return [prawe, prawe.mirror(V(), OS_Y)]


def otwory_uszu(p, w):
    """Otwór na śrubę i gniazdo na jej łeb albo, przy zawiasie z zębami, sześciokątne okna na wkładki."""
    g, y1 = w['g'], w['pol']+w['ucho']
    os = V(w['Ro'], 0, w['z_osi'])
    if p['ZawiasSmu'] == ZEBY:
        zl = ZLACZA[g['przegub']]
        okno = okno_wkladki(zl.klucz+2*.15, w['ucho']+2, -90.)
        return [okno.translated(os+V(0, y, 0)) for y in (w['pol']-1, -y1-1)]
    # Płaska ściana gniazda u góry wydruku to krótki mostek; narożnik dałby dwa opadające skosy.
    leb = na_scianie(szesciokat(g['klucz']+.4, g['leb']+2.3), os+V(0, -y1+g['leb']+.3, 0), OS_X, V(0, -1, 0))
    return [walec(g['d']/2+.3, 2*y1+2, *(os+V(0, -y1-1, 0)), OS_Y), leb]


def stopien_na_pierscien(R):
    """Krawędź płyty pod kolorowy pierścień; dno pod 45° drukuje się bez podpór."""
    r, dno, daleko = R-PIERSCIEN_SZER, -PIERSCIEN_WYS+PIERSCIEN_SZER, R+4
    return obrotowa([(r, 1), (r, dno), (daleko, dno-(daleko-r)), (daleko, 1)])


def pierscien(p):
    """Karbowany pierścień na krawędzi płyty, w położeniu złożonym. Druk: wierzchem na stole."""
    R = p['SrednicaSmu']/2
    r0, r1, dno = R-PIERSCIEN_SZER+.12, R+.6, -PIERSCIEN_WYS+PIERSCIEN_SZER
    s = obrotowa([(r0, 0), (r0, dno), (r1, dno-(r1-r0)+.1), (r1, -.6), (r1-.6, 0)])
    return bryla(s.cut(karby(r1, 20, int(round(math.pi*r1/2.6)), .55).translated(V(0, 0, -12))), T('pierścień głowicy'))


def promien_srodka(p):
    """Do jakiego promienia środek płyty zajmuje tarcza albo gniazdo gwintu."""
    return 14.5 if p['GoraSmu'] == G12 else p['TarczaSmu']/2+1


def ozdoba_plyty(p, w):
    """Kieszenie między szprychami, a na wąskiej płycie pojedynczy rowek; None, gdy tarcza zajmuje całą płytę."""
    r0, r1 = promien_srodka(p)+1.2, w['R']-PIERSCIEN_SZER-1.8
    return szprychy(r0, r1) or (kregi([r1-1]) if r1-r0 > 1.5 else None)


def mocowanie_sprzetu(s, p, w, dokladny):
    """Gniazdo G 1/2 z przelotem na przewód albo otwór śruby z sześciokątnym kanałem na łeb, wkładany od spodu."""
    if p['GoraSmu'] == G12:
        luz = luz_gwintu(p['LuzGwintuSmu'], p['GwintSmu'])
        s = s.cut(walec(promien_rdzenia(p)-2.4, 60, z=-75))
        return wytnij_gwint(s, luz, -15.5, 0, walec(16, 15.6, z=-15.55)) if dokladny else s.cut(walec(10.48+luz, 80, z=-70))
    g = SRUBY_GORY[p['GoraSmu']]
    return s.cut([walec(g['d']/2+.25, 40, z=-20), szesciokat(g['klucz']+.4, 80, SPOD_LBA-80)])


def tarcza(p):
    """Tarcza zaciskowa z gniazdem na nakrętkę od spodu, w położeniu złożonym. Druk: wierzchem na stole."""
    g, D = SRUBY_GORY[p['GoraSmu']], p['TarczaSmu']
    h = grubosc_tarczy(p)
    if p['TarczaKsztaltSmu'] == KARBOWANA:
        s = obrotowa([(0, 0), (D/2-1.4, 0), (D/2, 1.4), (D/2, h-1.4), (D/2-1.4, h), (0, h)]).cut(karby(D/2, h, max(18, round(D*.7)), 1.1))
    else:
        s = warstwy(foremny(8, D, 22.5), [(0, -1.4), (1.4, 0), (h-1.4, 0), (h, -1.4)])
        s = s.cut([obrocony(pudlo(D/2-.9, -3, h/2-1.1, 3, 6, 2.2), 45*i) for i in range(8)])
    s = s.cut([obrotowa([(D/2-4.4, h+1), (D/2-4.4, h-.6), (D/2-3.4, h-.6), (D/2-3.4, h+1)]), walec(g['d']/2+.25, h+2, z=-1), szesciokat(g['klucz']+.3, g['nakretka']+1.3, -1)])
    return bryla(s, T('tarcza zaciskowa'))


def grubosc_tarczy(p):
    """Tarcza leży na głowicy, więc to zarazem wysokość, na której opiera się nakręcony sprzęt."""
    return max(10., SRUBY_GORY[p['GoraSmu']]['nakretka']+4)


# ---------------------------------------------------------------- stopki

def pole_stopki(p):
    L = p['PlytaSmu']
    B = max(.78*L, SRUBY[p['SrubaSmu']]['B']+2*(UCHO_STOPKI+p['LuzSmu'])+7)
    return prostokat(L, B, .26*B)


def miejsca_kolkow(p):
    return [(znak*(p['PlytaSmu']/2-5.2), 0) for znak in (1, -1)]


def os_nad_plyta(p):
    """Wysokość osi śruby nad płytą: tyle, żeby po złożeniu statywu płyta położyła się wzdłuż nogi."""
    return wysokosc_konca(wymiary(p))+1.


def plyta_stopki(p):
    """Ośmiokątna płyta z dwoma uszami; początek układu na osi śruby. Druk: spodem na stole."""
    B, z0 = SRUBY[p['SrubaSmu']]['B']/2+p['LuzSmu'], -os_nad_plyta(p)-PLYTA_STOPKI
    s = warstwy(pole_stopki(p), [(z0, -.6), (z0+.6, 0), (z0+PLYTA_STOPKI-1.2, 0), (z0+PLYTA_STOPKI, -1.2)])
    luk = [(R_KONCA*math.cos(math.radians(k)), R_KONCA*math.sin(math.radians(k))) for k in range(0, 181, 15)]
    zarys = [(-R_KONCA-1.5, z0+1), (R_KONCA+1.5, z0+1), *luk]
    ucho = obrocony(warstwy(zarys, [(0, 0), (UCHO_STOPKI-1, 0), (UCHO_STOPKI, -1)], set(range(len(zarys)))-{1}), 90, OS_X).translated(V(0, -B, 0))
    s = s.fuse([ucho, ucho.mirror(V(), OS_Y)]).cut(walec(M5['d']/2+.3, 60, 0, -30, 0, OS_Y))
    return bryla(s.cut([Part.makeCone(3.1, 4.4, PLYTA_STOPKI+2, V(x, y, z0-1)) for x, y in miejsca_kolkow(p)]), T('płyta stopki'))


def podkladka_stopki(p):
    """Gumowy spód z dwoma grzybkami, które przeciska się od dołu przez stożkowe otwory płyty. Druk: spodem na stole."""
    t, z0 = p['GumaSmu'], -os_nad_plyta(p)-PLYTA_STOPKI
    pole = pole_stopki(p)
    s = warstwy(pole, [(z0-t, -.8), (z0-t+.8, 0), (z0, 0)])
    s = s.fuse([Part.makeCone(3.0, 4.1, PLYTA_STOPKI, V(x, y, z0-.01)) for x, y in miejsca_kolkow(p)])
    rowek = graniastoslup([V(-1.2, -60, z0-t-1), V(1.2, -60, z0-t-1), V(0, -60, z0-t+min(1.4, .45*t))], V(0, 120, 0))
    return bryla(s.cut([rowek.translated(V(x, 0, 0)) for x in range(-40, 41, 5) if abs(x) < p['PlytaSmu']/2-3]), T('podkładka stopki'))


def koncowka(p):
    """Gumowa końcówka w układzie nogi: nasuwa się na jej koniec, a dwa guziki trafiają w zagłębienia. Druk: spodem na stole."""
    w, t = wymiary(p), p['GumaSmu']
    k, B, sa, ca = wysokosc_konca(w), w['B'], math.sin(w['alfa']), math.cos(w['alfa'])
    x = lambda y: (w['L']*ca+y*sa)/ca                      # punkt na podłożu na wysokości y
    gora = w['L']-DLUGOSC_KONCOWKI
    faza = .55*t                                           # ścięty wierzch, żeby krawędź gumy nie odstawała
    zewn = [(gora, faza-k-t), (gora+faza, -k-t), *spod_koncowki(p, x, k+t), (x(.45*k), k+t), (gora+faza, k+t), (gora, k+t-faza)]
    s = warstwy(zewn, [(-t, -1.2), (-t+1.2, 0), (B+t-1.2, 0), (B+t, -1.2)])
    wnetrze = warstwy(zakonczenie(p, w), [(-.1, .1), (B+.1, .1)])
    guziki = [Part.makeCone(3.3, 2.3, .8, V(w['L']-13, 0, -.1)), Part.makeCone(2.3, 3.3, .8, V(w['L']-13, 0, B-.7))]
    return bryla(na_os_zawiasu(s.cut(wnetrze).fuse(guziki), B), T('końcówka nogi'))


def spod_koncowki(p, x, k):
    """Krawędź podeszwy od wewnętrznej do zewnętrznej strony nogi: gładka albo z zębami."""
    y0, y1 = -k, .5*k
    if p['StopkaSmu'] != KOLCE:
        return [(x(y0), y0), (x(y1), y1)]
    ile, alfa = 5, math.radians(p['KatSmu'])
    glebokosc = min(.62*p['GumaSmu'], 2.6)
    punkty = []
    for i in range(ile):
        for ulamek, gl in ((0., 0.), (.42, 0.), (.71, glebokosc)):
            y = y0+(y1-y0)*(i+ulamek)/(ile-.58)
            if y <= y1+1e-6:
                punkty.append((x(y)-gl*math.cos(alfa), y+gl*math.sin(alfa)))
    return punkty


# ---------------------------------------------------------------- pokrętła i okucia

def pokretlo(p):
    g = SRUBY[p['SrubaSmu']]
    rodzaj = 'Pięcioramienny' if p['NakretkaSmu'] == RAMIENNE else 'Moletowany'
    return motylek({'MotylekSzer': float(pokretlo_szer(p)), 'LuzNakretki': .15},
                   dict(klucz=g['klucz'], nak=g['nakretka'], wys=g['nakretka']+3., otwor=g['d']+.6, rodzaj=rodzaj, zeby=28, relief=.9))


def y_docisku(p):
    """Odległość od środka zawiasu, w której zaczyna się pokrętło albo nakrętka."""
    w = wymiary(p)
    return ZLACZA[w['g']['przegub']].y_pokretla if p['ZawiasSmu'] == ZEBY else w['pol']+w['ucho']


def sruby_zawiasu(p):
    """(położenie spodu łba, długość handlowa) śruby zawiasu; łeb jest po stronie −Y."""
    w, y = wymiary(p), y_docisku(p)
    g = w['g']
    y_lba = y if p['ZawiasSmu'] == ZEBY else y-g['leb']-.3
    # Nakrętka samohamowna trzyma dopiero wtedy, gdy śruba wystaje z niej o zwój; pod zwykłą jest 3 mm dna pokrętła.
    za_uchem = PODKLADKA+g['hamowna']+1 if p['NakretkaSmu'] == SAMOHAMOWNA else g['nakretka']+3.5
    return -y_lba, 5*math.ceil((y+y_lba+za_uchem)/5)


def sruba_stopki(p):
    """(położenie spodu łba, długość handlowa) śruby M5 obrotowej stopki."""
    y = wymiary(p)['pol']+UCHO_STOPKI
    return -y, 5*math.ceil((2*y+M5['nakretka']+1)/5)


def sruba(d, dl, klucz, leb):
    """Kupna śruba bez gwintu: spód łba na z = 0, trzon w stronę +Z."""
    return walec(d/2, dl).fuse(szesciokat(klucz, leb, -leb))


def nakretka(d, klucz, h):
    return szesciokat(klucz, h).cut(walec(d/2, h+2, z=-1))


def wzdluz_y(s, y):
    """Z osi Z na oś Y, początkiem w odległości `y`."""
    return obrocony(s, -90, OS_X).translated(V(0, y, 0))


# ---------------------------------------------------------------- składanie

# Nazwy części w plikach nie mają ogonków; na ekranie i na rysunkach są po polsku.
NAZWY = {'Glowica': 'Głowica', 'Pierscien': 'Pierścień głowicy', 'Tarcza': 'Tarcza zaciskowa', 'Noga': 'Noga', 'Wkladka': 'Wkładka nogi', 'Wkladka_zebata': 'Wkładka z zębami',
         'Pokretlo': 'Pokrętło zawiasu', 'Stopka': 'Płyta stopki', 'Podkladka': 'Gumowy spód stopki', 'Koncowka': 'Gumowa końcówka'}
KORPUS, NOGI, DETAL, WSTAWKI, GUMA = 'KolorGlowicySmu', 'KolorNogSmu', 'KolorDetaliSmu', 'KolorWstawekSmu', 'KolorGumySmu'
KONSTRUKCJA, POKRETLA, MIEKKI = 'MaterialSmu', 'MaterialPokretelSmu', 'MaterialGumySmu'


@lru_cache(maxsize=8)
def _wzory(dane, dokladny):
    """{nazwa: (bryła w swoim układzie, pole koloru, pole materiału, ułożenie na stole)}; każdy kształt liczymy raz."""
    p = dict(dane)
    B = SRUBY[p['SrubaSmu']]['B']
    n, gl, pie = noga(p), glowica(p, dokladny), pierscien(p)
    wynik = {'Glowica': (gl, KORPUS, KONSTRUKCJA, obrocony(gl, 180, OS_X)), 'Pierscien': (pie, DETAL, POKRETLA, obrocony(pie, 180, OS_X)),
             'Noga': (n, NOGI, KONSTRUKCJA, do_druku_na_boku(n, B))}
    if p['GoraSmu'] in SRUBY_GORY:
        t = tarcza(p)
        wynik['Tarcza'] = (t, WSTAWKI, POKRETLA, obrocony(t, 180, OS_X))
    if p['BudowaSmu'] != KRATOWNICA:
        wk = wkladka_nogi(p)
        wynik['Wkladka'] = (wk, WSTAWKI, KONSTRUKCJA, wk)
    if p['ZawiasSmu'] == ZEBY:
        wz = wkladka({'ZlaczeSys': SRUBY[p['SrubaSmu']]['przegub'], 'LuzSys': .15})
        wynik['Wkladka_zebata'] = (wz, DETAL, KONSTRUKCJA, wz)
    if p['NakretkaSmu'] != SAMOHAMOWNA:
        po = pokretlo(p)
        wynik['Pokretlo'] = (po, DETAL, POKRETLA, po)
    if p['StopkaSmu'] == PLYTA:
        st, gu = plyta_stopki(p), podkladka_stopki(p)
        wynik.update(Stopka=(st, KORPUS, KONSTRUKCJA, st), Podkladka=(gu, GUMA, MIEKKI, gu))
    else:
        ko = koncowka(p)
        wynik['Koncowka'] = (ko, GUMA, MIEKKI, obrocony(ko, 90-p['KatSmu'], OS_Y))
    return wynik


def wzory(p, dokladny):
    # Kolor, materiał i stół nie zmieniają kształtu, więc nie mogą unieważniać gotowych brył.
    klucz = tuple((k, v) for k, v in p.items() if not k.startswith(('Kolor', 'Material', 'Grupowanie', 'Stol')))
    return _wzory(klucz, bool(dokladny))


def miejsca(p, rozlozony=True):
    """[(nazwa wzoru, funkcja ustawiająca go w statywie, numer nogi)] wszystkich drukowanych części."""
    w, kat = wymiary(p), p['KatSmu'] if rozlozony else 0.
    B, os = w['B'], V(w['Ro'], 0, w['z_osi'])
    noga_na_miejsce = lambda s: obrocony(s, 90-kat, OS_Y).translated(os)
    a = math.radians(kat)
    koniec = os+V(math.sin(a), 0, -math.cos(a))*w['L']
    # Złożona noga stawia płytę stopki wzdłuż siebie, żeby statyw był wąski.
    plyta = lambda s: obrocony(s, 0 if rozlozony else -90, OS_Y).translated(koniec)
    y = y_docisku(p)
    wynik = {'Noga': [noga_na_miejsce], 'Koncowka': [noga_na_miejsce], 'Stopka': [plyta], 'Podkladka': [plyta],
             'Wkladka': [lambda s: noga_na_miejsce(na_os_zawiasu(s.translated(V(0, 0, B)), B)), lambda s: noga_na_miejsce(na_os_zawiasu(obrocony(s, 180, OS_X), B))],
             'Pokretlo': [lambda s: wzdluz_y(s, y).translated(os)]}
    if p['ZawiasSmu'] == ZEBY:
        zl = ZLACZA[w['g']['przegub']]
        obrot = obrot_wkladki(0, -90., 90-kat)
        wynik['Wkladka_zebata'] = [lambda s, z=znak: na_osi(s, zl.pioro/2+zl.grubosc_wkladki, obrot, z).translated(os) for znak in (1, -1)]
    return wynik


def zloz(p, dokladny=True, rozlozony=True):
    """Drukowane części na swoich miejscach."""
    p, _ = sprawdz_smukly(p)
    gotowe, gdzie = wzory(p, dokladny), miejsca(p, rozlozony)
    czesci = []

    def dodaj(nazwa, wzor, na_miejscu):
        b, kolor, material, druk = gotowe[wzor]
        czesci.append(Czesc(nazwa, p[material], na_miejscu, KOLORY[p[kolor]], druk=druk))
    for wzor in ('Glowica', 'Pierscien', 'Tarcza'):
        if wzor in gotowe:
            dodaj(wzor, wzor, gotowe[wzor][0])
    for i, azymut in enumerate(AZYMUTY):
        for wzor, ustawienia in gdzie.items():
            if wzor in gotowe:
                for j, ustaw in enumerate(ustawienia):
                    dodaj(f'{wzor}_{i*len(ustawienia)+j+1}', wzor, obrocony(ustaw(gotowe[wzor][0]), azymut))
    return czesci


def okucia(p, rozlozony=True):
    """[(nazwa, bryła)] kupnych śrub i nakrętek na swoich miejscach."""
    p, _ = sprawdz_smukly(p)
    w = wymiary(p)
    g, os, (y_lba, dl) = w['g'], V(w['Ro'], 0, w['z_osi']), sruby_zawiasu(p)
    a = math.radians(p['KatSmu'] if rozlozony else 0.)
    nazwa, y = p['SrubaSmu'], y_docisku(p)
    jeden = [(f'Śruba {nazwa}×{dl}', wzdluz_y(sruba(g['d'], dl, g['klucz'], g['leb']), y_lba).translated(os))]
    if p['NakretkaSmu'] == SAMOHAMOWNA:
        podkladka = walec(g['d'], PODKLADKA).cut(walec(g['d']/2+.2, 4, z=-1))
        jeden += [(f'Nakrętka {nazwa} samohamowna', wzdluz_y(nakretka(g['d'], g['klucz'], g['hamowna']), y+PODKLADKA).translated(os)),
                  (f'Podkładka {nazwa}', wzdluz_y(podkladka, y).translated(os))]
    else:
        jeden.append((f'Nakrętka {nazwa}', wzdluz_y(nakretka(g['d'], g['klucz'], g['nakretka']), y+3).translated(os)))
    if p['StopkaSmu'] == PLYTA:
        koniec, (y5, dl5) = os+V(math.sin(a), 0, -math.cos(a))*w['L'], sruba_stopki(p)
        jeden += [(f'Śruba M5×{dl5} – stopka', wzdluz_y(sruba(M5['d'], dl5, M5['klucz'], M5['leb']), y5).translated(koniec)),
                  ('Nakrętka M5 samohamowna – stopka', wzdluz_y(nakretka(M5['d'], M5['klucz'], M5['nakretka']), -y5).translated(koniec))]
    wynik = [(n, obrocony(b, azymut)) for azymut in AZYMUTY for n, b in jeden]
    if p['GoraSmu'] in SRUBY_GORY:
        s = SRUBY_GORY[p['GoraSmu']]
        wynik += [(f"Śruba {s['nazwa']}", sruba(s['d'], s['dlugosc'], s['klucz'], s['leb']).translated(V(0, 0, SPOD_LBA))),
                  (f"Nakrętka {s['nazwa'].split(' ')[0]}", nakretka(s['d'], s['klucz'], s['nakretka']))]
    return wynik


def elementy_zlozenia(p, dokladny=True, rozlozony=True):
    """[(nazwa, bryła, kolor)] drukowanych części i kupnych okuć."""
    return [(c.nazwa, c.bryla, c.kolor) for c in zloz(p, dokladny, rozlozony)]+[(n, b, STAL) for n, b in okucia(p, rozlozony)]


def plan_smukly(p):
    p, _ = sprawdz_smukly(p)
    elementy = [replace(c, bryla=c.na_stole) for c in zloz(p, True)]
    return stoly_czesci({'Stol': p['StolSmu'], 'StolDl': p['StolDlSmu'], 'OdstepDruku': 5.}, {'Grupowanie': p['GrupowanieSmu']}, elementy)


# ---------------------------------------------------------------- opis

def rozmiary(p):
    """(wysokość, średnica okręgu stopek, średnica i długość po złożeniu)"""
    w = wymiary(p)
    pod_koncem = os_nad_plyta(p)+PLYTA_STOPKI+p['GumaSmu'] if p['StopkaSmu'] == PLYTA else 0.
    wysokosc = -w['z_osi']+w['L']*math.cos(w['alfa'])+pod_koncem
    zlozone = [c.bryla for c in zloz(p, False, False)]
    promien = max(math.hypot(v.X, v.Y) for s in zlozone for v in s.Vertexes)
    return wysokosc, 2*(w['Ro']+w['L']*math.sin(w['alfa'])), 2*promien, -min(s.BoundBox.ZMin for s in zlozone)


def opis_gory(p):
    if p['GoraSmu'] == G12:
        return T('Góra: gniazdo G 1/2 na antenę, uchwyt albo przejściówkę; przewód może iść środkiem głowicy.')
    g = SRUBY_GORY[p['GoraSmu']]
    return T('Góra: śrubę {0} z łbem sześciokątnym włóż od spodu w kanał głowicy i mocno dokręć na niej tarczę z wciśniętą nakrętką. Potem nakręć sprzęt, aż oprze się o tarczę.').format(g['nazwa'])


def opis_zawiasow(p):
    _, dl = sruby_zawiasu(p)
    sruba_m = f"{p['SrubaSmu']}×{dl}"
    zakup = (T('Zawiasy: 3 × śruba {0} z łbem sześciokątnym, nakrętka samohamowna i podkładka.') if p['NakretkaSmu'] == SAMOHAMOWNA else
             T('Zawiasy: 3 × śruba {0} z łbem sześciokątnym i nakrętka w drukowanym pokrętle.')).format(sruba_m)
    if p['ZawiasSmu'] == ZEBY:
        return zakup+' '+T('Wkładki z zębami wsuń z obu stron w okna uszu. Żeby zmienić kąt, poluzuj zawias o trzy obroty, przestaw nogę i dokręć.')
    return zakup+' '+T('Rozłożona noga opiera się piętą o głowicę; śrubę dokręć tylko tyle, żeby noga nie latała.')


def opis_smukly(p):
    """Wymiary, zakupy i kolejność składania."""
    p, uwagi = sprawdz_smukly(p)
    wysokosc, okrag, sr, dl = rozmiary(p)
    wiersze = [T('Wysokość {0:.0f} mm, rozstaw stopek na okręgu Ø{1:.0f} mm').format(wysokosc, okrag), T('Po złożeniu Ø{0:.0f} × {1:.0f} mm').format(sr, dl), opis_zawiasow(p)]
    if p['StopkaSmu'] == PLYTA:
        wiersze.append(T('Stopki: 3 × śruba M5×{0} z nakrętką samohamowną. Gumowe spody przeciśnij grzybkami przez otwory płyt.').format(sruba_stopki(p)[1]))
    else:
        wiersze.append(T('Końcówki: wciśnij na nogi, aż guziki trafią w zagłębienia.'))
    wiersze.append(opis_gory(p))
    if p['BudowaSmu'] != KRATOWNICA:
        wiersze.append(T('Wkładki nóg wklej kroplą kleju w gniazda po obu stronach.'))
    wiersze.append(T('Druk bez podpór: nogi na boku, głowica i tarcza płaską stroną na stole. Nośności nikt nie mierzył, więc zacznij od lekkiego sprzętu.'))
    return wiersze+([T('Program dopasował: ')+', '.join(uwagi)] if uwagi else [])


# ---------------------------------------------------------------- dokument

NASTAWY_SMU = dict(parametry=PARAMETRY_SMU, opcje=OPCJE_SMU, domyslne=DOMYSLNE_SMU, etykiety=ETYKIETY_SMU, podpowiedzi=PODPOWIEDZI_SMU)


class ModelSmukly:
    def __init__(self, obj):
        obj.Proxy = self
        uzupelnij_wlasciwosci(obj, T('Statyw smukły'), **NASTAWY_SMU)
        obj.addProperty('App::PropertyString', 'Stan', 'Diagnostyka', T('Wymiary, lista okuć i uwagi montażowe'))
        obj.setEditorMode('Stan', 1)

    def onDocumentRestored(self, obj):
        uzupelnij_wlasciwosci(obj, T('Statyw smukły'), **NASTAWY_SMU)

    def execute(self, obj):
        p = odczytaj_smukly(obj)
        elementy = elementy_zlozenia(p)
        obj.Shape = Part.Compound([b for _, b, _ in elementy])
        if App.GuiUp:
            obj.ViewObject.DiffuseColor = [kolor for _, b, kolor in elementy for _ in b.Faces]
        obj.Stan = ' '.join(opis_smukly(p))

    def dumps(self):
        return None

    def loads(self, state):
        pass


def odczytaj_smukly(obj):
    return {**{k: float(getattr(obj, k).Value) for k in PARAMETRY_SMU}, **{k: str(getattr(obj, k)) for k in OPCJE_SMU}}


def ustaw_smukly(obj, p):
    for k, v in sprawdz_smukly(p)[0].items():
        setattr(obj, k, v)
