# SPDX-License-Identifier: MIT
"""Ramię: pokrętła i wkładki przegubów, wysięgnik i podstawa obrotowa. Jednostki: mm.

Układ elementu: oś złącza wejściowego to oś Y przez początek układu, element rozciąga się w stronę +X.
"""
import math

import Part

from stw_bryly import V, OS_X, OS_Y, bryla, graniastoslup, na_scianie, obrocony, obrotowa, pudlo, walec, warstwy
from stw_gwinty import DNO_POD_NAKRETKA, wytnij_gwint
from stw_pokretla import motylek
from stw_produkcja import Czesc
from stw_przegub import DNO_POKRETLA, OTWOR_M5, STALOWE, otwor, wejscie, wkladka, wyjscie, zlacze
from stw_system_wymiary import AKCENT, BUDOWY_SYS, KORPUS, MOCOWANIA_SYS, PROFILE_WYS, RUCHOME, WSTAWKI, ze_wstawkami
from statywy_wymiary import GWINT_DZ, luz_gwintu
from stw_jezyk import T

KLUCZ_M5, NAKRETKA_M5, LEB_M5 = 8., 4.7, 3.6
R_CZOPA, H_CZOPA, R_STOPY, H_STOPY = 10., 14., 17., 16.   # obrotowa podstawa
STOZEK = 6.6                                 # stożkowy strop gniazda: stromszy niż 45°, więc bez podpór
WSTAWKA, LUZ_WSTAWKI = 1.6, .12              # głębokość gniazda wstawki i luz na stronę
PIERSCIEN_SZER, PIERSCIEN_WYS = 2.6, 4.      # pierścień z podziałką wokół stopy podstawy


# ---------------------------------------------------------------- pokrętła i wkładki przegubów

def pokretlo_m5(p):
    """Pokrętło z gniazdem na nakrętkę albo łeb śruby M5; to samo co trójramienne pokrętło statywu."""
    z = dict(klucz=KLUCZ_M5, nak=NAKRETKA_M5, wys=NAKRETKA_M5+2, otwor=2*OTWOR_M5, rodzaj=rodzaj_pokretla(p, 'Trójramienny'), zeby=24, relief=.65)
    return motylek({'MotylekSzer': 24., 'LuzNakretki': p['LuzSys']}, z)


def rodzaj_pokretla(p, z_ramionami):
    return 'Moletowany' if p.get('ChwytSys') == 'Molet rombowy' else z_ramionami


def pokretlo_przegubu(p):
    """Pokrętło ciężkiego przegubu; to samo pasuje na łeb i na nakrętkę."""
    z = zlacze(p)
    g = STALOWE[z.sruba]
    wymiary = dict(klucz=g['klucz'], nak=g['nakretka'], wys=g['nakretka']+DNO_POKRETLA, otwor=g['d']+.6,
                   rodzaj=rodzaj_pokretla(p, 'Pięcioramienny'), zeby=30, relief=.9)
    return motylek({'MotylekSzer': z.pokretlo, 'LuzNakretki': p['LuzSys']}, wymiary)


def czesci_pokretel(p, ile, nazwa='Pokretlo'):
    wzor = pokretlo_m5(p)
    return [Czesc(f'{nazwa}_{i}', p['MaterialPokretelSys'], wzor.copy(), AKCENT) for i in range(1, ile+1)]


def czesci_przegubow(p, zlacza, inne=0):
    """Drukowane okucia: po dwa pokrętła na przegub (ciężki ma też dwie wkładki) i `inne` pokrętła M5 spoza przegubów."""
    if not zlacze(p).ciezki:
        return czesci_pokretel(p, 2*zlacza+inne)
    numery = range(1, 2*zlacza+1)
    klin, pokretlo = wkladka(p), pokretlo_przegubu(p)
    return ([Czesc(f'Wkladka_{i}', p['MaterialSys'], klin.copy(), RUCHOME) for i in numery]
            + [Czesc(f'PokretloPrzegubu_{i}', p['MaterialPokretelSys'], pokretlo.copy(), AKCENT) for i in numery]
            + czesci_pokretel(p, inne))


# ---------------------------------------------------------------- kolorowe wstawki

OPIS_WSTAWEK = T('Wstawki, tabliczka i pierścień to osobne części w jednym kolorze. Drukuj je licem do stołu, a potem wklej kroplą kleju; dopóki są na wcisk, można je wymienić.')


def wstawka(punkty, luz=LUZ_WSTAWKI, glebokosc=WSTAWKA):
    """(narzędzie do gniazda, wstawka) w układzie ściany: Z na zewnątrz, powierzchnia ściany na z = 0.

    Boki pod 45° pozwalają drukować gniazdo w pionowej ścianie bez podpór, a wstawkę samą prowadzą na środek.
    """
    gniazdo = warstwy(punkty, [(-glebokosc, -glebokosc), (1, 1)])
    return gniazdo, warstwy(punkty, [(-glebokosc+.1, -glebokosc+.1-luz), (-.3, -.3-luz), (0, -.3-luz)])


# ---------------------------------------------------------------- wysięgnik

def przekroj_ramienia(p):
    budowa = BUDOWY_SYS.index(p.get('BudowaSys', BUDOWY_SYS[0]))
    profil = p.get('ProfilWys', PROFILE_WYS[0])
    if profil == PROFILE_WYS[0]:
        profil = (PROFILE_WYS[1], PROFILE_WYS[4], PROFILE_WYS[3])[budowa]
    szer_przegubu, wys_przegubu = zlacze(p).ramie
    szer = max(15., p.get('SzerRamienia', 0.) or max(szer_przegubu, (18., 24., 15.)[budowa]))
    wys = max(15., p.get('WysRamienia', 0.) or max(wys_przegubu, (18., 26., 15.)[budowa]))
    return profil, szer, wys


def osmiokat(x, b, h, z):
    """Obrys przekroju ramienia ze ściętymi krawędziami: połowa szerokości `b`, połowa wysokości `h`, środek na `z`."""
    c = min(2., b/4, h/4)
    pts = [(-b+c, -h), (b-c, -h), (b, -h+c), (b, h-c), (b-c, h), (-b+c, h), (-b, h-c), (-b, -h+c)]
    return Part.makePolygon([V(x, y, z+w) for y, w in pts+pts[:1]])


def okna_ramienia(profil, x0, x1, b, h, z):
    """Okna rombowe albo okrągłe co 15 mm; ich ściany nie potrzebują podpór."""
    ile = int((x1-x0)/15)+1 if x1 >= x0 else 0
    a, d = 4., min(h-4, 5.)
    okna = []
    for i in range(ile):
        x = (x0+x1)/2+(i-(ile-1)/2)*15
        if profil == PROFILE_WYS[2]:
            okna.append(graniastoslup([V(x-a, -b-1, z), V(x, -b-1, z-d), V(x+a, -b-1, z), V(x, -b-1, z+d)], V(0, 2*b+2, 0)))
        else:
            okna.append(walec(min(a, d), 2*b+2, x, -b-1, z, OS_Y))
    return okna


def zebra_ramienia(profil, x0, x1, b, szczyt, wysokosc):
    """Jedno szerokie żebro środkiem albo dwa przy krawędziach, ze skosami na końcach."""
    if x1 <= x0:
        return []
    g = min(wysokosc, (x1-x0)/4)
    pasy = [(-4., 8.)] if profil == PROFILE_WYS[4] else [(-b+2, 3.5), (b-5.5, 3.5)]
    return [graniastoslup([V(x0, y, szczyt-.1), V(x1, y, szczyt-.1), V(x1-g, y, szczyt+g), V(x0+g, y, szczyt+g)], V(0, szer, 0))
            for y, szer in pasy]


def prosty_odcinek(p):
    """Początek i koniec części ramienia o stałym przekroju; przy bardzo krótkim starcza miejsca tylko na nasady przegubów."""
    L, baza = p['DlugoscWys'], zlacze(p).baza
    przejscie = min(10., (L-2*baza)/3)
    return baza+przejscie, L-baza-przejscie


def ksztalt_wstawki(p):
    """Wydłużony sześciokąt na boku ramienia, w układzie (x, z), albo None, gdy ramię jest za krótkie."""
    profil, _, wys = przekroj_ramienia(p)
    x0, x1 = (x+znak*2 for x, znak in zip(prosty_odcinek(p), (1, -1)))
    plaski = wys-2*min(2., wys/8)                       # bok bez ściętych krawędzi
    h = (plaski-1.6 if profil in PROFILE_WYS[2:4] else min(10., plaski-4))/2
    z = wys/2-zlacze(p).r
    if x1-x0 < 24:
        return None
    return [(x0, z), (x0+h, z-h), (x1-h, z-h), (x1, z), (x1-h, z+h), (x0+h, z+h)]


def na_boku_ramienia(ktora, p, znak):
    """Gniazdo (0) albo wstawka (1) na boku −Y lub +Y ramienia. Na boku +Y oś X ściany biegnie w przeciwną stronę, stąd odbity obrys."""
    b, ksztalt = przekroj_ramienia(p)[1]/2, ksztalt_wstawki(p)
    if znak < 0:
        return na_scianie(wstawka(ksztalt)[ktora], V(0, -b, 0), OS_X, V(0, -1, 0))
    return na_scianie(wstawka([(-x, y) for x, y in ksztalt[::-1]])[ktora], V(0, b, 0), V(-1, 0, 0), OS_Y)


def wstawki_ramienia(p):
    """Dwie listwy na swoich miejscach: bok −Y i bok +Y. Przy ramieniu z oknami mają te same okna."""
    if not ze_wstawkami(p) or ksztalt_wstawki(p) is None:
        return []
    okna = okna_w_ramieniu(p)
    listwy = [na_boku_ramienia(1, p, znak) for znak in (-1, 1)]
    return [bryla(s.cut(okna) if okna else s, T('wstawka ramienia')) for s in listwy]


def okna_w_ramieniu(p):
    profil, szer, wys = przekroj_ramienia(p)
    if profil not in PROFILE_WYS[2:4]:
        return []
    x0, x1 = prosty_odcinek(p)
    return okna_ramienia(profil, x0+6, x1-6, szer/2, wys/2, wys/2-zlacze(p).r)


def wysiegnik(p):
    """Belka z łagodnymi przejściami do przegubów. Spód leży w jednej płaszczyźnie z przegubami, więc drukuje się płasko."""
    L, zl = p['DlugoscWys'], zlacze(p)
    profil, szer, wys = przekroj_ramienia(p)
    b, h, z = szer/2, wys/2, wys/2-zl.r
    xa, xb = prosty_odcinek(p)
    s = Part.makeLoft([osmiokat(zl.baza, zl.szer/2, zl.r, 0), osmiokat(xa, b, h, z),
                       osmiokat(xb, b, h, z), osmiokat(L-zl.baza, zl.szer/2, zl.r, 0)], True, True)
    s = s.fuse([wejscie(p), wyjscie(p).translated(V(L, 0, 0))])
    for okno in okna_w_ramieniu(p):
        s = s.cut(okno)
    if profil in PROFILE_WYS[4:]:
        for zebro in zebra_ramienia(profil, xa+6, xb-6, b, h+z, p.get('ZebroBelki', 5.)):
            s = s.fuse(zebro)
    if ze_wstawkami(p) and ksztalt_wstawki(p):
        s = s.cut([na_boku_ramienia(0, p, znak) for znak in (-1, 1)])
    return bryla(s.cut(otwor(p)).cut(otwor(p, L)), T('wysięgnik'))


def czesci_ramienia(p, numer=1):
    """Wysięgnik i jego wstawki w układzie elementu."""
    return [Czesc(f'Wysiegnik_{numer}', p['MaterialSys'], wysiegnik(p), RUCHOME)]+[
        Czesc(f'WstawkaRamienia_{2*numer-1+i}', p['MaterialSys'], s, WSTAWKI, druk=obrocony(s, (90, -90)[i], OS_X)) for i, s in enumerate(wstawki_ramienia(p))]


# ---------------------------------------------------------------- podstawa obrotowa

def wysokosc_osi_podstawy(p=None):
    """Wysokość osi złącza nad spodem podstawy."""
    return H_STOPY+H_CZOPA+.5+STOZEK+3+zlacze(p).baza


def bryla_stopy(p):
    """Walec z czopem i rowkiem, na którym obraca się głowica; ze wstawkami także stopień na pierścień z podziałką."""
    rb, rs, hb, hs = R_STOPY, R_CZOPA, H_STOPY, H_CZOPA
    zr = hb+hs/2
    krawedz = [(rb, hb-PIERSCIEN_WYS), (rb-PIERSCIEN_SZER, hb-PIERSCIEN_WYS), (rb-PIERSCIEN_SZER, hb)] if ze_wstawkami(p) else [(rb, hb-1.5), (rb-1.5, hb)]
    return obrotowa([(0, 0), (rb-1, 0), (rb, 1), *krawedz, (rs, hb), (rs, zr-1.5), (rs-1.5, zr),
                     (rs, zr+1.5), (rs, hb+hs-1), (rs-1, hb+hs), (0, hb+hs)])


def stopa_podstawy(p, dokladny):
    """Dolna część: gwint albo nakrętka do statywu i czop z rowkiem, na którym obraca się głowica."""
    s = bryla_stopy(p)
    if p['MocowanieSys'] == MOCOWANIA_SYS[0]:
        luz = luz_gwintu(p['LuzGwintuSys'], p['GwintSys'])
        if dokladny:
            s = wytnij_gwint(s, luz, 0, 14, walec(GWINT_DZ/2+2, 14.01))
        else:
            s = s.cut(walec(GWINT_DZ/2+luz, 14.5, z=-.5))
    elif p['MocowanieSys'] == MOCOWANIA_SYS[1]:
        # Nakrętkę 1/4-20 wsuwa się z boku; śruba statywu ciągnie ją w dół, więc kieszeń od spodu by jej nie utrzymała.
        s = s.cut(walec(3.4, 12, z=-.5)).cut(pudlo(-5.75, -5.75, DNO_POD_NAKRETKA, R_STOPY+6, 11.5, 5.9))
    else:
        # Na zacisk: nakrętka M6 wsuwana z boku, śruba M6×20 przychodzi od spodu górnego ramienia.
        s = s.cut(walec(3.3, 14.5, z=-.5)).cut(pudlo(-6.1, -5.15, 4, R_STOPY+7, 10.3, 5.5))
    return bryla(s, T('stopa podstawy'))


def pierscien_podstawy(p):
    """Pierścień z podziałką co 15°, dłuższe kreski co 45°. Wskaźnik na głowicy pokazuje kąt obrotu, więc da się do niego wrócić."""
    r0, r1 = R_STOPY-PIERSCIEN_SZER+p['LuzSys'], R_STOPY+.8
    z0, h = H_STOPY-PIERSCIEN_WYS+.05, PIERSCIEN_WYS-.25
    s = obrotowa([(r0, 0), (r1-.6, 0), (r1, .6), (r1, h-.6), (r1-.6, h), (r0, h)])
    def kreska(i):
        g, dol = (1.2, -1) if i % 3 == 0 else (.7, h*.45)
        rowek = graniastoslup([V(r1-g, 0, dol), V(r1+.5, -g*.6-.3, dol), V(r1+.5, g*.6+.3, dol)], V(0, 0, h+2))
        return obrocony(rowek, i*15)
    return bryla(s.cut([kreska(i) for i in range(24)]).translated(V(0, 0, z0)), T('pierścień podstawy'))


def wystep_glowicy(zr):
    """Występ na śrubę dociskową; nakrętkę M5 wsuwa się od spodu, a 4 mm ścianki za nią przenosi docisk."""
    x1, rs = R_CZOPA+11.2, R_CZOPA+.2
    obrys = [(0, -7), (x1-2, -7), (x1, -5), (x1, 5), (x1-2, 7), (0, 7)]
    s = warstwy(obrys, [(H_STOPY, 0), (zr+6.5, 0), (zr+8, -1.5)]).cut(walec(rs, H_CZOPA+1, z=H_STOPY-.5))
    kieszen = pudlo(rs+2, -(KLUCZ_M5+.3)/2, H_STOPY-.1, NAKRETKA_M5+.4, KLUCZ_M5+.3, zr+KLUCZ_M5/2+.8-H_STOPY)
    return s, kieszen


def glowica_podstawy(p):
    """Górna część: gniazdo na czop, śruba dociskowa M5 w występie i trzy palce złącza u góry."""
    rs, hb, hs = R_CZOPA+.2, H_STOPY, H_CZOPA
    zd = hb+hs+.5                 # dno gniazda
    zt = zd+STOZEK+3              # wierzch głowicy, nasada palców
    zr = hb+hs/2                  # wysokość rowka i śruby dociskowej
    s = obrotowa([(rs, hb), (R_STOPY-.6, hb), (R_STOPY, hb+.6), (R_STOPY, zt-2), (R_STOPY-2, zt), (0, zt), (0, zd+STOZEK), (4, zd+STOZEK), (rs, zd)])
    wystep, kieszen = wystep_glowicy(zr)
    s = s.fuse(wystep).cut(kieszen).cut(walec(OTWOR_M5, 14, rs-1, 0, zr, OS_X))
    if ze_wstawkami(p):
        # Wskaźnik podziałki: trójkątny rowek od strony przeciwnej do pokrętła.
        s = s.cut(graniastoslup([V(-R_STOPY-1, -2.5, hb-.1), V(-R_STOPY-1, 2.5, hb-.1), V(-R_STOPY-1, 0, hb+5)], V(1.9, 0, 0)))
    os_zlacza = wysokosc_osi_podstawy(p)
    s = s.fuse([*rozszerzenie_glowicy(p, zt), obrocony(wyjscie(p, False, 0), -90, OS_Y).translated(V(0, 0, os_zlacza))])
    return bryla(s.cut(otwor(p, 0, os_zlacza)), T('głowica podstawy'))


def rozszerzenie_glowicy(p, wierzch):
    """Kołnierz pod 45° pod widełki ciężkiego przegubu, które są szersze od głowicy; bez niego wisiałyby w druku."""
    z = zlacze(p)
    naroznik = math.hypot(z.r, z.szer/2)
    if naroznik <= R_STOPY-2:
        return []
    dol = wierzch-max(0., naroznik-R_STOPY)-1
    stozek = obrotowa([(0, dol-1), (R_STOPY, dol-1), (R_STOPY, dol), (R_STOPY+wierzch-dol, wierzch), (0, wierzch)])
    # Wnętrze zostaje puste: tam jest stożkowy strop gniazda na czop.
    gniazdo = walec(R_CZOPA+2, wierzch-3-dol+1, z=dol-1)
    return [stozek.common(pudlo(-z.r, -z.szer/2, dol-1, 2*z.r, z.szer, wierzch-dol+1)).cut(gniazdo)]


def czesci_podstawy(p, dokladny):
    czesci = [Czesc('Stopa', p['MaterialSys'], stopa_podstawy(p, dokladny), KORPUS), Czesc('Glowica', p['MaterialSys'], glowica_podstawy(p), KORPUS)]
    return czesci+([Czesc('Pierscien', p['MaterialSys'], pierscien_podstawy(p), AKCENT)] if ze_wstawkami(p) else [])
