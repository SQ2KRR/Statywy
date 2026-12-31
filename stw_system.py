# SPDX-License-Identifier: MIT
"""Elementy systemowe: podstawa obrotowa, wysięgniki, uchwyt telefonu i kosz mikrofonu. Jednostki: mm.

Wszystkie łączy to samo złącze grzebieniowe na śrubę M5: po jednej stronie dwa palce, po drugiej trzy.
Każdy element ma wejście (dwa palce, w stronę statywu) i wyjście (trzy palce), więc wysięgniki
można łączyć jeden za drugim, a na końcu założyć uchwyt telefonu albo kosz mikrofonu.

Układ elementu: oś złącza wejściowego to oś Y przez początek układu, element rozciąga się w stronę +X.
Palce mają 3 mm grubości w rozstawie 3 mm, promień 7,5 mm i otwór 5 mm, czyli wymiary
spotykane w popularnych uchwytach kamer sportowych.
"""
import math
from dataclasses import replace
from functools import lru_cache

import FreeCAD as App
import Part

from stw_geometria_stara import bryla
from stw_produkcja import Czesc, stoly_czesci
from statywy import wytnij_gwint, helisa, obrocony, motylek, szesciokat, GWINT_DZ
from statywy_wymiary import MATERIALY, OPCJE, KOLORY, LUZY_GWINTU, OPIS_LUZU_GWINTU, luz_gwintu
from stw_jezyk import T

V = App.Vector
OS_X, OS_Y, OS_Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

R_PALCA, SZER, PODZIALKA = 7.5, 15., 3.     # promień palca, szerokość złącza, rozstaw palców
BAZA = 9.                                    # odległość osi złącza od nasady palców; 1,5 mm zapasu na obrót
OTWOR_M5 = 2.7                               # promień otworu przelotowego M5
KLUCZ_M5, NAKRETKA_M5, LEB_M5 = 8., 4.7, 3.6
R_CZOPA, H_CZOPA, R_STOPY, H_STOPY = 10., 14., 17., 16.   # obrotowa podstawa
STOZEK = 6.6                                 # stożkowy strop gniazda: stromszy niż 45°, więc bez podpór
SZER_PLECOW, GR_PLECOW = 40., 6.                           # uchwyt telefonu
SZYJKA_LAPY, R_LAPY, GR_LAPY = 6., 12., 9.

RODZAJE = ['Zestaw z uchwytem telefonu', 'Zestaw z koszem mikrofonu', 'Podstawa obrotowa', 'Wysięgnik',
           'Uchwyt telefonu', 'Kosz mikrofonu', 'Zacisk stołowy']
MOCOWANIA_SYS = ['G 1/2 – łącznik metalowy', '1/4-20 – nakrętka metalowa', 'Zacisk stołowy – śruba M6']
# Śruba dociskowa zacisku: (średnica, skok, głębokość zarysu, płaski wierzchołek, kąt zbocza od promienia) albo śruba stalowa.
# Gwint „trapezowy do druku” ma zbocza 45° zamiast 15° z normy, bo śruba drukuje się na stojąco i strome zbocze by wisiało.
SRUBY_ZACISKU = {'Drukowana trapezowa 16×4': dict(d=16., skok=4., h=1.4, wierzch=.7, zbocze=45.),
                 'Drukowana M12×1,75': dict(d=12., skok=1.75, h=1.07, wierzch=.22, zbocze=30.),
                 'Stalowa M8': dict(d=8., klucz=13., leb=5.3, nakretka=6.8),
                 'Stalowa M6': dict(d=6., klucz=10., leb=4., nakretka=5.2)}
GR_GORNEGO, GR_DOLNEGO, GR_GRZBIETU, SZER_ZACISKU = 16., 28., 14., 40.   # rama zacisku
ZAPAS_ZACISKU = 13.                            # miejsce pod najgrubszym blatem: stopka 7 mm, zwój 4 mm i 2 mm luzu
KOSTKA, WYS_KOSTKI = 26., 14.                  # wymienna kostka z gwintem albo gniazdem nakrętki
R_STOPKI, WYS_STOPKI, CZOP_STOPKI = 14., 7., 4.5
LEB_SRUBY, KOLNIERZ_SRUBY = 12., 2.
USTAWIENIA_TEL = ['Poziomo', 'Pionowo']
MECHANIZMY_TEL = ['Śruba w szczelinie', 'Przekładnia zębata i gumka']
BUDOWY_SYS = ['Zwykła', 'Wzmocniona – terenowa', 'Filigranowa']
PROFILE_WYS = ['Automatyczny', 'Pełny', 'Rombowy', 'Okrągłe otwory', 'Żebrowany Mech', 'Dwa żebra – Mech']
PROFILE_ZAC = ['Automatyczny', 'Filigranowy', 'Warsztatowy', 'Terenowy Mech']
# Przekładnia uchwytu: koło 12 zębów o module 1,25 mm (średnica podziałowa 15 mm) i dwie listwy zębate.
MODUL, ZEBY_KOLA, KAT_ZARYSU, LUZ_ZEBOW = 1.25, 12, math.radians(20), .12
R_KOLA = MODUL*ZEBY_KOLA/2
WYS_KANALU, GR_POKRYWY, SCIANA_KANALU = 6., 5.5, 16.3     # kanał listew, pokrywa pod telefonem, wewnętrzna ściana kanału
# Klucz: (wartość, najmniej, najwięcej, opis, podpowiedź)
PARAMETRY_SYS = {
    'ZebroBelki': (5., 2., 10., T('Wysokość żeber ramienia'), T('Żebra zwężają się przy nasadach przegubów.')),
    'ZebroRamy': (9., 3., 18., T('Wysokość żeber zacisku'), T('Dwa żebra po bokach podstawy obrotowej.')),
    'GumaBlatu': (0., 0., 4., T('Okładziny TPU na blat'), T('Grubość każdej z dwóch naklejanych okładzin. 0 wyłącza druk TPU.')),
    'SzerRamienia': (0., 0., 30., T('Szerokość ramienia'), T('0 = automatycznie; minimum 15 mm ze względu na złącze.')),
    'WysRamienia': (0., 0., 35., T('Wysokość ramienia'), T('0 = automatycznie; minimum 15 mm.')),
    'SzerZacisku': (0., 0., 80., T('Szerokość zacisku'), T('0 = z profilu; minimum 34 mm.')),
    'GrGoryZacisku': (0., 0., 35., T('Grubość górnej szczęki'), T('0 = z profilu; minimum 12 mm.')),
    'GrGrzbietuZacisku': (0., 0., 35., T('Grubość grzbietu zacisku'), T('0 = z profilu; minimum 12 mm.')),
    'DlugoscWys': (120., 30., 220., T('Długość wysięgnika'), T('Odległość między osiami złączy na końcach. Dłuższe ramię mocniej ugina się pod ciężarem.')),
    'LiczbaWys': (2., 0., 4., T('Liczba wysięgników'), T('Ile jednakowych wysięgników ma zestaw. Zero łączy uchwyt wprost z podstawą.')),
    'SzerokoscTelSys': (76., 55., 110., T('Szerokość telefonu z etui'), T('Zmierz telefon razem z etui. Szczęka przesuwa się 12 mm w dół i 6 mm w górę od tej wartości.')),
    'GruboscTelSys': (11., 6., 18., T('Grubość telefonu z etui'), T('Od grubości zależy rozwarcie klinowych szczęk.')),
    'SrednicaMikSys': (46., 20., 80., T('Średnica mikrofonu'), T('Średnica korpusu mikrofonu, który ma stać w koszu. Tuleja jest o 1,2 mm luźniejsza na piankę.')),
    'WysokoscKosza': (40., 25., 80., T('Wysokość kosza'), T('Wysokość zewnętrznej obręczy. Tuleja na mikrofon jest o 10 mm dłuższa.')),
    'GwintSys': (.2, 0., .6, T('Luz promieniowy gwintu'), T('Działa przy wyborze „Własny” w polu „Luz gwintu”. Dotyczy gwintu G 1/2 w stopie podstawy.')),
    'GruboscBlatu': (40., 10., 80., T('Największa grubość blatu'), T('Zacisk obejmie blat do tej grubości. Większy zakres to dłuższa śruba i wyższa rama.')),
    'GlebokoscZacisku': (55., 45., 100., T('Głębokość zacisku'), T('Jak daleko ramiona sięgają od krawędzi blatu. Głębszy trzyma pewniej, ale mocniej się odgina.')),
    'LuzSys': (.15, .05, .4, T('Luz złączy'), T('Luz na stronę między palcami złącza i w gnieździe podstawy. Zwiększ, jeśli części wchodzą za ciasno.')),
    'StolSys': (220., 100., 500., T('Szerokość stołu'), T('Szerokość pola druku do rozmieszczenia części.')),
    'StolDlSys': (220., 100., 500., T('Długość stołu'), T('Długość pola druku do rozmieszczenia części.')),
}
OPCJE_SYS = {'RodzajSys': RODZAJE, 'BudowaSys': BUDOWY_SYS, 'ChwytSys': ['Ramiona', 'Molet rombowy'], 'ProfilWys': PROFILE_WYS, 'ProfilZac': PROFILE_ZAC, 'MechanizmTelSys': MECHANIZMY_TEL, 'MocowanieSys': MOCOWANIA_SYS, 'SrubaZacisku': list(SRUBY_ZACISKU), 'LuzGwintuSys': list(LUZY_GWINTU), 'UstawienieTelSys': USTAWIENIA_TEL,
             'MaterialSys': MATERIALY, 'MaterialPokretelSys': MATERIALY, 'GrupowanieSys': OPCJE['Grupowanie'],
             'KolorSys': list(KOLORY), 'KolorRuchomychSys': list(KOLORY), 'KolorPokretelSys': list(KOLORY)}
ETYKIETY_SYS = {'ChwytSys': T('Pokrętła M5'), 'ProfilWys': T('Konstrukcja wysięgnika'), 'ProfilZac': T('Konstrukcja zacisku'), 'RodzajSys': T('Co zbudować'), 'BudowaSys': T('Budowa'), 'MechanizmTelSys': T('Mechanizm uchwytu'),
                'KolorSys': T('Kolor elementów'), 'KolorRuchomychSys': T('Kolor części ruchomych'), 'KolorPokretelSys': T('Kolor pokręteł'), 'MocowanieSys': T('Mocowanie podstawy'), 'SrubaZacisku': T('Śruba zacisku'), 'LuzGwintuSys': T('Luz gwintu'), 'UstawienieTelSys': T('Ustawienie telefonu'),
                'MaterialSys': T('Materiał elementów'), 'MaterialPokretelSys': T('Materiał pokręteł'), 'GrupowanieSys': T('Grupowanie druku')}
PODPOWIEDZI_SYS = {
    'ChwytSys': T('Wypukły molet krzyżowy na pokrętłach przegubów i głowicy.'),
    'ProfilWys': T('Pełny, rombowy, okrągłe otwory lub żebrowany Mech; wspólne złącza M5.'),
    'ProfilZac': T('Filigranowy, warsztatowy albo terenowy: zmienia przekroje nośne, nie tylko wygląd.'),
    **{k: v[4] for k, v in PARAMETRY_SYS.items()},
    'RodzajSys': T('Zestaw daje wszystkie części od podstawy do uchwytu i pokazuje je złożone. Pojedynczy element przydaje się do rozbudowy.'),
    'MocowanieSys': T('Zacisk stołowy trzyma się krawędzi blatu jak imadło. G 1/2 wkręca się w statyw przez metalowy nypel, 1/4-20 pasuje do statywów foto.'),
    'SrubaZacisku': T('Drukowana w całości (trapezowa albo M12) razem z gwintowaną kostką, albo zwykła stalowa M6 lub M8, do której drukujesz pokrętło, kostkę na nakrętkę i stopkę. Kostki są wymienne, rama zostaje ta sama.'),
    'LuzGwintuSys': OPIS_LUZU_GWINTU+T(' W drukowanym gwincie zacisku dochodzi do tego 0,1 mm, bo obie części są z druku.'),
    'UstawienieTelSys': T('Poziomo albo pionowo. Zmienia się je po poluzowaniu śruby pod telefonem.'),
    'MaterialSys': T('Materiał podstawy, wysięgników, uchwytu i kosza.'),
    'MaterialPokretelSys': T('Materiał drukowanych pokręteł.'),
    'GrupowanieSys': T('Jak rozdzielić części na stoły i pliki 3MF. „Według koloru” daje osobną planszę na każdy kolor filamentu.'),
    'BudowaSys': T('Wzmocniona ma grubsze płyty, żebra i pełne wysięgniki z grzbietem; filigranowa jest cieńsza i ażurowa. Złącza są w każdej takie same, więc elementy różnej budowy pasują do siebie.'),
    'MechanizmTelSys': T('Śruba w szczelinie: jedną szczękę przesuwa się i dokręca pokrętłem. Przekładnia: obie szczęki rozsuwają się równo dzięki kołu zębatemu i dwóm listwom, a ściska je gumka recepturka.'),
    'KolorSys': T('Kolor podstawy, zacisku, pleców i korpusu uchwytu. Od koloru zależy podział na plansze przy grupowaniu według koloru.'),
    'KolorRuchomychSys': T('Kolor wysięgników, szczęk, pokrywy, koła zębatego i stopki zacisku.'),
    'KolorPokretelSys': T('Kolor drukowanych pokręteł.'),
}
DOMYSLNE_SYS = {**{k: v[0] for k, v in PARAMETRY_SYS.items()}, **{k: v[0] for k, v in OPCJE_SYS.items()},
                'MaterialPokretelSys': 'PLA', 'MocowanieSys': MOCOWANIA_SYS[2],
                'KolorSys': 'Czarny', 'KolorRuchomychSys': 'Jasnoszary', 'KolorPokretelSys': 'Pomarańczowy'}
# Pola widoczne przy każdym wyborze.
POLA_WSPOLNE = {'KolorSys', 'KolorRuchomychSys', 'KolorPokretelSys', 'GrupowanieSys'}
POLA_ZACISKU = {'GumaBlatu', 'ZebroRamy', 'SrubaZacisku', 'GruboscBlatu', 'GlebokoscZacisku', 'ProfilZac', 'SzerZacisku', 'GrGoryZacisku', 'GrGrzbietuZacisku'}
POLA_WYS = {'ZebroBelki', 'ProfilWys', 'SzerRamienia', 'WysRamienia'}
# Które pola dotyczą którego wyboru; okno pokazuje tylko potrzebne.
POLA_RODZAJU = {
    RODZAJE[0]: {'DlugoscWys', 'LiczbaWys', 'SzerokoscTelSys', 'GruboscTelSys', 'MocowanieSys', 'UstawienieTelSys', 'MechanizmTelSys', 'BudowaSys'} | POLA_ZACISKU | POLA_WYS,
    RODZAJE[1]: {'DlugoscWys', 'LiczbaWys', 'SrednicaMikSys', 'WysokoscKosza', 'MocowanieSys', 'BudowaSys'} | POLA_ZACISKU | POLA_WYS,
    RODZAJE[2]: {'MocowanieSys'},
    RODZAJE[6]: POLA_ZACISKU,
    RODZAJE[3]: {'DlugoscWys', 'BudowaSys'} | POLA_WYS,
    RODZAJE[4]: {'SzerokoscTelSys', 'GruboscTelSys', 'UstawienieTelSys', 'MechanizmTelSys', 'BudowaSys'},
    RODZAJE[5]: {'SrednicaMikSys', 'WysokoscKosza'},
}
CIEMNY, JASNY, AKCENT, STAL = (.22, .24, .27), (.75, .79, .82), (.9, .35, .08), (.65, .67, .69)


def sprawdz_system(p):
    """Poprawione wymiary i lista zmian, bez przerywania pracy."""
    p = {**DOMYSLNE_SYS, **p}
    uwagi = []
    for k, (_, dol, gora, opis, _) in PARAMETRY_SYS.items():
        if not math.isfinite(p[k]):
            raise ValueError(T("{0}: wpisz liczbę.").format(opis))
        nowa = min(gora, max(dol, round(p[k]) if k == 'LiczbaWys' else p[k]))
        minima = {'SzerRamienia': 15., 'WysRamienia': 15., 'SzerZacisku': 34., 'GrGoryZacisku': 12., 'GrGrzbietuZacisku': 12.}
        if nowa > 0 and k in minima:
            nowa = max(nowa, minima[k])
        if nowa != p[k]:
            uwagi.append(f'{opis}: {p[k]:g} → {nowa:g}')
            p[k] = nowa
    for k, v in OPCJE_SYS.items():
        if p[k] not in v:
            raise ValueError(T('Nieznana opcja: ')+k)
    if 0 < p['GumaBlatu'] < .6:
        p['GumaBlatu'] = .6
        uwagi.append('TPU ≥ 0,6 mm')
    if p['ProfilZac']==PROFILE_ZAC[3] or (p['ProfilZac']==PROFILE_ZAC[0] and p['BudowaSys']==BUDOWY_SYS[1]):
        if 0 < p['SzerZacisku'] < 46:
            p['SzerZacisku'] = 46.
            uwagi.append('Mech ≥ 46 mm')
    return p, uwagi


def pudlo(x, y, z, a, b, c):
    return Part.makeBox(a, b, c, V(x, y, z))


def walec(r, h, x=0., y=0., z=0., os=OS_Z):
    return Part.makeCylinder(r, h, V(x, y, z), os)


def graniastoslup(punkty, wektor):
    return Part.Face(Part.makePolygon(punkty+[punkty[0]])).extrude(wektor)


def obrotowa(punkty):
    pts = [V(r, 0, z) for r, z in punkty]
    return Part.Face(Part.makePolygon(pts+[pts[0]])).revolve(V(), OS_Z, 360)


# ---------------------------------------------------------------- złącze

def palce(n, kier, luz, stopka=True):
    """Dwa albo trzy palce złącza wokół osi Y w początku układu, zwrócone końcem w stronę `kier` osi X.

    Nasada leży w odległości BAZA po przeciwnej stronie. Ze stopką dolny narożnik palca jest wypełniony
    do 45°, żeby element drukowany na płasko nie zaczynał palców od wiszącego łuku.
    """
    t = PODZIALKA-2*luz
    p = walec(R_PALCA, t, os=OS_Y).fuse(pudlo(min(0, -kier*BAZA), 0, -R_PALCA, BAZA, t, 2*R_PALCA))
    if stopka:
        s, c = R_PALCA*math.sin(math.pi/4), R_PALCA*math.cos(math.pi/4)
        p = p.fuse(graniastoslup([V(0, 0, -R_PALCA), V(kier*R_PALCA*math.tan(math.pi/8), 0, -R_PALCA), V(kier*s, 0, -c)], V(0, t, 0)))
    pozycje = (0, 2, 4) if n == 3 else (1, 3)
    wynik = [p.translated(V(0, -SZER/2+k*PODZIALKA+luz, 0)) for k in pozycje]
    return wynik[0].fuse(wynik[1:]).removeSplitter()


def otwor_zlacza(x=0., z=0.):
    return walec(OTWOR_M5, SZER+2, x, -SZER/2-1, z, OS_Y)


def pokretlo_m5(p):
    """Pokrętło z gniazdem na nakrętkę albo łeb śruby M5; to samo co trójramienne pokrętło statywu."""
    z = dict(klucz=KLUCZ_M5, nak=NAKRETKA_M5, wys=NAKRETKA_M5+2, otwor=2*OTWOR_M5, rodzaj='Moletowany' if p.get('ChwytSys')=='Molet rombowy' else 'Trójramienny', zeby=24, relief=.65)
    return motylek({'MotylekSzer': 24., 'LuzNakretki': p['LuzSys']}, z)


def czesci_pokretel(p, ile, nazwa='Pokretlo'):
    wzor = pokretlo_m5(p)
    return [Czesc(f'{nazwa}_{i}', p['MaterialPokretelSys'], wzor.copy(), AKCENT) for i in range(1, ile+1)]


# ---------------------------------------------------------------- wysięgnik

def przekroj_ramienia(p):
    budowa = BUDOWY_SYS.index(p.get('BudowaSys', BUDOWY_SYS[0]))
    profil = p.get('ProfilWys', PROFILE_WYS[0])
    if profil == PROFILE_WYS[0]:
        profil = (PROFILE_WYS[1], PROFILE_WYS[4], PROFILE_WYS[3])[budowa]
    szer = max(15., p.get('SzerRamienia', 0.) or (18., 24., 15.)[budowa])
    wys = max(15., p.get('WysRamienia', 0.) or (18., 26., 15.)[budowa])
    return profil, szer, wys


def wysiegnik(p):
    """Przekrój nośny z łagodnymi przejściami do stałego złącza M5."""
    L, luz = p['DlugoscWys'], p['LuzSys']
    profil, szer, wys = przekroj_ramienia(p)
    h, b = wys/2, szer/2
    z_srodek = h-7.5
    # Przy bardzo krótkim ramieniu miejsca starcza tylko na nasady złączy.
    odcinek = L-2*BAZA
    przejscie = min(10., odcinek/3)
    def obrys(x, b, h, przesun=0):
        c = min(2., b/4, h/4)
        pts = [(-b+c,-h),(b-c,-h),(b,-h+c),(b,h-c),(b-c,h),(-b+c,h),(-b,h-c),(-b,-h+c)]
        v = [V(x,y,z+przesun) for y,z in pts]
        return Part.makePolygon(v+[v[0]])
    s = Part.makeLoft([obrys(BAZA,7.5,7.5), obrys(BAZA+przejscie,b,h,z_srodek),
                       obrys(L-BAZA-przejscie,b,h,z_srodek), obrys(L-BAZA,7.5,7.5)], True, True)
    s = s.fuse([palce(2,-1,luz),palce(3,1,luz).translated(V(L,0,0))])
    xa, xb = BAZA+przejscie+6, L-BAZA-przejscie-6
    if profil in PROFILE_WYS[2:4] and xb >= xa:
        krok = 15.
        ile = int((xb-xa)/krok)+1
        start = (xa+xb)/2-(ile-1)*krok/2
        a, d = 4., min(h-4.,5.)
        for i in range(ile):
            x = start+i*krok
            if profil == PROFILE_WYS[2]:
                okno = graniastoslup([V(x-a,-b-1,z_srodek),V(x,-b-1,z_srodek-d),V(x+a,-b-1,z_srodek),V(x,-b-1,z_srodek+d)],V(0,szer+2,0))
            else:
                okno = walec(min(a,d),szer+2,x,-b-1,z_srodek,OS_Y)
            s = s.cut(okno)
    if profil in PROFILE_WYS[4:] and xb > xa:
        # Pełny rdzeń i grzbiet, bez osłabiania przekroju oknami.
        g = min(p.get("ZebroBelki",5.),(xb-xa)/4)
        pasy = [(-4.,8.)] if profil==PROFILE_WYS[4] else [(-b+2,3.5),(b-5.5,3.5)]
        for y, szerokosc in pasy:
            szczyt = h+z_srodek
            s = s.fuse(graniastoslup([V(xa,y,szczyt-.1),V(xb,y,szczyt-.1),
                                      V(xb-g,y,szczyt+g),V(xa+g,y,szczyt+g)], V(0,szerokosc,0)))
    return bryla(s.cut(otwor_zlacza()).cut(otwor_zlacza(L)), T('wysięgnik'))


# ---------------------------------------------------------------- podstawa obrotowa

def wysokosc_osi_podstawy():
    """Wysokość osi złącza nad spodem podstawy."""
    return H_STOPY+H_CZOPA+.5+STOZEK+3+BAZA


def stopa_podstawy(p, dokladny):
    """Dolna część: gwint albo nakrętka do statywu i czop z rowkiem, na którym obraca się głowica."""
    rb, rs, hb, hs = R_STOPY, R_CZOPA, H_STOPY, H_CZOPA
    zr = hb+hs/2
    s = obrotowa([(0, 0), (rb-1, 0), (rb, 1), (rb, hb-1.5), (rb-1.5, hb), (rs, hb), (rs, zr-1.5), (rs-1.5, zr),
                  (rs, zr+1.5), (rs, hb+hs-1), (rs-1, hb+hs), (0, hb+hs)])
    if p['MocowanieSys'] == MOCOWANIA_SYS[0]:
        luz = luz_gwintu(p['LuzGwintuSys'], p['GwintSys'])
        if dokladny:
            s = wytnij_gwint(s, luz, 0, 14, walec(GWINT_DZ/2+2, 14.01))
        else:
            s = s.cut(walec(GWINT_DZ/2+luz, 14.5, z=-.5))
    elif p['MocowanieSys'] == MOCOWANIA_SYS[1]:
        # Nakrętkę 1/4-20 wsuwa się z boku; śruba statywu ciągnie ją w dół, więc kieszeń od spodu by jej nie utrzymała.
        s = s.cut(walec(3.4, 12, z=-.5)).cut(pudlo(-5.75, -5.75, 4, rb+6, 11.5, 5.9))
    else:
        # Na zacisk: nakrętka M6 wsuwana z boku, śruba M6×20 przychodzi od spodu górnego ramienia.
        s = s.cut(walec(3.3, 14.5, z=-.5)).cut(pudlo(-6.1, -5.15, 4, rb+7, 10.3, 5.5))
    return bryla(s, T('stopa podstawy'))


def glowica_podstawy(p):
    """Górna część: gniazdo na czop, śruba dociskowa M5 w występie i trzy palce złącza u góry."""
    luz, rs, hb, hs = p['LuzSys'], R_CZOPA+.2, H_STOPY, H_CZOPA
    zd = hb+hs+.5                 # dno gniazda
    zt = zd+STOZEK+3              # wierzch głowicy, nasada palców
    zr = hb+hs/2                  # wysokość rowka i śruby dociskowej
    s = obrotowa([(rs, hb), (R_STOPY, hb), (R_STOPY, zt-2), (R_STOPY-2, zt), (0, zt), (0, zd+STOZEK), (4, zd+STOZEK), (rs, zd)])
    # Występ mieści nakrętkę M5 wsuwaną od spodu; 4 mm ścianki za nakrętką przenosi docisk śruby.
    wystep = pudlo(0, -7, hb, rs+11, 14, zr+8-hb).cut(walec(rs, hs+1, z=hb-.5))
    kieszen = pudlo(rs+2, -(KLUCZ_M5+.3)/2, hb-.1, NAKRETKA_M5+.4, KLUCZ_M5+.3, zr+KLUCZ_M5/2+.8-hb)
    s = s.fuse(wystep).cut(kieszen).cut(walec(OTWOR_M5, 14, rs-1, 0, zr, OS_X))
    grzebien = obrocony(palce(3, 1, luz, False), -90, OS_Y).translated(V(0, 0, zt+BAZA))
    s = s.fuse(grzebien).cut(otwor_zlacza(0, zt+BAZA))
    return bryla(s, T('głowica podstawy'))


# ---------------------------------------------------------------- uchwyt telefonu

def gr_plecow(p):
    return (GR_PLECOW, 8., 5.)[BUDOWY_SYS.index(p.get('BudowaSys', BUDOWY_SYS[0]))]


def przekladnia(p):
    return p.get('MechanizmTelSys') == MECHANIZMY_TEL[1]


def wymiary_uchwytu(p):
    W, t = p['SzerokoscTelSys'], p['GruboscTelSys']
    m = t+3                         # rozwarcie klina u wylotu
    lj = m/2+4                      # długość szczęki w kierunku zacisku
    xa = lj-m/2                     # wierzchołek klina stałej szczęki
    # Krawędź telefonu opiera się o ściany klina pół grubości przed jego wierzchołkiem,
    # więc wierzchołki obu szczęk dzieli szerokość telefonu plus jego grubość.
    wa = W+t
    xs0, xs1 = xa+wa-12+11-OTWOR_M5, xa+wa+6+11+OTWOR_M5    # szczelina na śrubę szczęki
    return dict(W=W, t=t, m=m, lj=lj, xa=xa, wa=wa, hj=m+3, xs0=xs0, xs1=xs1, lp=xs1+6, xl=xa+wa/2)


def klin(x_wierzcholka, kier, m, z0):
    """Wycięcie w kształcie V: obie ściany pod 45°, więc trzyma telefony o różnej grubości i drukuje się bez podpór."""
    return graniastoslup([V(x_wierzcholka, -SZER_PLECOW, z0+m/2), V(x_wierzcholka+kier*(m/2+.01), -SZER_PLECOW, z0-.01),
                          V(x_wierzcholka+kier*(m/2+.01), -SZER_PLECOW, z0+m+.01)], V(0, 2*SZER_PLECOW, 0))


def plecy_uchwytu(p):
    """Płyta ze stałą szczęką, szyną i szczeliną dla szczęki ruchomej. Układ własny: X kierunek zacisku, Z grubość."""
    w, g, b = wymiary_uchwytu(p), gr_plecow(p), SZER_PLECOW/2
    budowa = BUDOWY_SYS.index(p.get('BudowaSys', BUDOWY_SYS[0]))
    s = pudlo(0, -b, 0, w['lp'], 2*b, g).fuse(pudlo(0, -b, g-.01, w['lj'], 2*b, w['hj']+.01))
    s = s.cut(klin(w['xa'], 1, w['m'], g+1.5))
    # Dwie szyny prowadzą szczękę prosto i nie pozwalają jej się obrócić przy dokręcaniu.
    for y in (-12, 12):
        s = s.fuse(pudlo(w['xs0']-12, y-2, g-.01, w['lp']-w['xs0']+12, 4, 2.01))
    if budowa == 1:
        # Żebra na krawędziach usztywniają płytę na zginanie; są od strony telefonu, więc spód zostaje płaski do druku.
        for y in (-b, b-3):
            s = s.fuse(pudlo(w['lj']-.01, y, g-.01, w['lp']-w['lj']+.01, 3, 2.51))
    szczelina = pudlo(w['xs0']+OTWOR_M5, -OTWOR_M5, -1, w['xs1']-w['xs0']-2*OTWOR_M5, 2*OTWOR_M5, g+2)
    s = s.cut(szczelina.fuse([walec(OTWOR_M5, g+2, x, 0, -1) for x in (w['xs0']+OTWOR_M5, w['xs1']-OTWOR_M5)]))
    # Śruba łapy: łeb chowa się pod telefonem.
    s = s.cut(walec(OTWOR_M5, g+2, w['xl'], 0, -1)).cut(szesciokat(KLUCZ_M5+.3, LEB_M5+1, g-LEB_M5).translated(V(w['xl'], 0, 0)))
    if budowa == 2:
        # Okrągłe okna między szczeliną a szynami; omijają gniazdo łba śruby łapy.
        okna = [walec(2.6, g+2, x, y, -1) for y in (-6.4, 6.4)
                for x in [w['lj']+6+i*9. for i in range(int((w['xs0']-18-w['lj'])/9)+1)] if abs(x-w['xl']) > 8.5]
        if okna:
            s = s.cut(Part.Compound(okna))
    return bryla(s, T('plecy uchwytu'))


def szczeka_uchwytu(p, przesuw=0.):
    """Ruchoma szczęka w układzie pleców, w położeniu dla zadanej szerokości telefonu plus `przesuw`."""
    w, g, b = wymiary_uchwytu(p), gr_plecow(p), SZER_PLECOW/2
    x0 = w['xa']+w['wa']+przesuw           # wierzchołek klina
    s = pudlo(x0-w['m']/2, -b, g, w['lj'], 2*b, w['hj']).fuse(pudlo(x0+4-.01, -b, g, 14.01, 2*b, 6))
    s = s.cut(klin(x0, -1, w['m'], g+1.5))
    for y in (-12, 12):
        s = s.cut(pudlo(x0-w['m']/2-1, y-2.2, g-.01, w['lj']+16, 4.4, 2.3))
    if p.get('BudowaSys') == BUDOWY_SYS[1]:
        for y in (-b-1, b-3.25):
            s = s.cut(pudlo(x0-w['m']/2-1, y, g-.01, w['lj']+16, 4.25, 2.8))
    xb = x0+11
    s = s.cut(walec(OTWOR_M5, 8, xb, 0, g-1)).cut(szesciokat(KLUCZ_M5+.3, LEB_M5+1, g+6-LEB_M5).translated(V(xb, 0, 0)))
    return bryla(s, T('szczęka uchwytu'))


# ---------------------------------------------------------------- uchwyt telefonu z przekładnią
# Układ własny jak w plecach: X kierunek zacisku, Z grubość, ale początek leży w osi koła zębatego.

def wymiary_przekladni(p):
    W, t = p['SzerokoscTelSys'], p['GruboscTelSys']
    budowa = BUDOWY_SYS.index(p.get('BudowaSys', BUDOWY_SYS[0]))
    m = t+3
    wa = W+t                                  # odstęp wierzchołków klinów, jak w uchwycie ze śrubą
    g = (3., 4.5, 2.4)[budowa]                # płyta korpusu
    zk = g+WYS_KANALU                         # wierzch kanału
    # Korpus kończy się 1 mm przed szczęką dosuniętą do najwęższego telefonu (6 mm do środka).
    hl = wa/2-m/2-7
    return dict(W=W, t=t, m=m, wa=wa, g=g, zk=zk, zt=zk+GR_POKRYWY, hl=hl, hj=m+3, dod=(0., 3., 0.)[budowa], budowa=budowa,
                zr=g+.2, hr=WYS_KANALU-.4, koniec=min(12., hl-7.5))


def zarys_kola():
    """Zarys ewolwentowy koła, ząb w osi +Y. Poniżej koła zasadniczego bok zęba jest promieniowy."""
    r, rb = R_KOLA, R_KOLA*math.cos(KAT_ZARYSU)
    ra, rf = r+MODUL, r-1.25*MODUL
    inw = lambda a: math.tan(a)-a
    pol = math.pi/(2*ZEBY_KOLA)-LUZ_ZEBOW/r
    def bok(ro):
        return pol+inw(KAT_ZARYSU)-inw(math.acos(min(1., rb/ro)))
    promienie = [rf]+[rb+(ra-rb)*i/6 for i in range(7)]
    punkty = []
    for k in range(ZEBY_KOLA):
        srodek = math.pi/2+k*2*math.pi/ZEBY_KOLA
        for znak, ciag in ((-1, promienie), (1, promienie[::-1])):
            punkty += [V(ro*math.cos(srodek+znak*bok(max(ro, rb))), ro*math.sin(srodek+znak*bok(max(ro, rb))), 0) for ro in ciag]
    return punkty


def kolo_zebate(p, obrot=0.):
    w = wymiary_przekladni(p)
    s = graniastoslup(zarys_kola(), V(0, 0, w['hr'])).cut(walec(OTWOR_M5+.1, w['hr']+2, z=-1))
    s.translate(V(0, 0, w['zr']))
    return bryla(obrocony(s, obrot) if obrot else s, T('koło zębate'))


def zeby_listwy(x0, x1, z0, wys):
    """Zęby listwy po stronie +Y koła, skierowane w dół osi Y. Wrąb wypada w x = 0, naprzeciw zęba koła."""
    skok = math.pi*MODUL
    pol = skok/4-LUZ_ZEBOW
    # Wierzchołek zęba skrócony do 0,8 modułu: koło o 12 zębach ma podcięte stopy i pełny ząb listwy by o nie zawadzał.
    gl, st = .8*MODUL, 1.25*MODUL
    t = math.tan(KAT_ZARYSU)
    zab = graniastoslup([V(-pol-st*t, R_KOLA+st+.01, z0), V(-pol+gl*t, R_KOLA-gl, z0), V(pol-gl*t, R_KOLA-gl, z0), V(pol+st*t, R_KOLA+st+.01, z0)], V(0, 0, wys))
    k0, k1 = math.ceil(x0/skok-.5+.3), math.floor(x1/skok-.5-.3)
    return [zab.translated(V((k+.5)*skok, 0, 0)) for k in range(k0, k1+1)]


def pin_przekladni(p):
    # Punkt stałego ogranicznika na grzbiecie listwy, poza torem zazębienia.
    return -wymiary_przekladni(p)['hl']/2, 13.


def szczeka_zebata(p, przesuw=0.):
    """Szczęka z listwą zębatą po stronie −X; druga to ta sama część obrócona o 180°. `przesuw` > 0 rozsuwa szczęki."""
    w = wymiary_przekladni(p)
    b, zr, hr = SZER_PLECOW/2, w['zr'], w['hr']
    xw = -w['wa']/2                           # wierzchołek klina
    blok = pudlo(xw-4-w['dod'], -b, zr, w['m']/2+4+w['dod'], 2*b, w['zt']+w['hj']-zr).cut(klin(xw, 1, w['m'], w['zt']+1.5))
    # Rowek na gumkę obiega szczękę z trzech stron w połowie wysokości korpusu; ściany pod 45° drukują się bez podpór.
    zg, c = (zr+w['zt'])/2, 1.7
    x_zew, x_wew = xw-4-w['dod'], xw+w['m']/2
    rowki = [graniastoslup([V(x_zew-.01, -b-1, zg-c), V(x_zew+c, -b-1, zg), V(x_zew-.01, -b-1, zg+c)], V(0, 2*b+2, 0))]
    for znak in (-1, 1):
        rowki.append(graniastoslup([V(x_zew-1, znak*(b+.01), zg-c), V(x_zew-1, znak*(b-c), zg), V(x_zew-1, znak*(b+.01), zg+c)], V(x_wew-x_zew+2, 0, 0)))
    blok = blok.cut(Part.Compound(rowki))
    # Listwa: przy szczęce pełna na całą szerokość kanału, w strefie koła z zębami.
    y_grzbiet, y_wierzch, y_stopa = SCIANA_KANALU-.25, R_KOLA-.8*MODUL, R_KOLA+1.25*MODUL
    x_zebow = -14.
    listwa = pudlo(x_wew-.01, y_stopa, zr, w['koniec']-x_wew+.01, y_grzbiet-y_stopa, hr)
    if x_zebow > x_wew:
        listwa = listwa.fuse(pudlo(x_wew-.01, y_wierzch, zr, x_zebow-x_wew+.01, y_stopa-y_wierzch+.01, hr))
    s = blok.fuse(listwa).fuse(zeby_listwy(max(x_zebow, x_wew), w['koniec'], zr, hr)).removeSplitter()
    # Otwór podłużny: zakres jednej szczęki −6…+3 mm względem nominalnego wymiaru.
    xp, yp = pin_przekladni(p)
    r = 1.8
    szczelina = pudlo(xp-6, yp-r, zr-1, 9., 2*r, hr+2).fuse(
        [walec(r, hr+2, x, yp, zr-1) for x in (xp-6, xp+3)])
    s = s.cut(szczelina)
    if przesuw:
        s.translate(V(-przesuw, 0, 0))
    return bryla(s, T('szczęka z listwą'))


def korpus_przekladni(p):
    """Płyta z kanałem na dwie listwy, środkowymi prowadnicami i obrzeżem, w które wpada pokrywa. Druk płytą na stole."""
    w = wymiary_przekladni(p)
    b, hl, g = SZER_PLECOW/2, w['hl'], w['g']
    s = pudlo(-hl, -b, 0, 2*hl, 2*b, g)
    for znak in (-1, 1):
        y = SCIANA_KANALU if znak > 0 else -b
        s = s.fuse(pudlo(-hl, y, g-.01, 2*hl, b-SCIANA_KANALU, WYS_KANALU+.01))
        s = s.fuse(pudlo(-hl, 18. if znak > 0 else -b, w['zk']-.01, 2*hl, 2, GR_POKRYWY+.01))
        # Prowadnice trzymają wierzchołki zębów listew przy ścianach i podpierają pokrywę.
        x0 = R_KOLA+MODUL+1
        if hl-x0 > 1:
            s = s.fuse(pudlo(x0 if znak > 0 else -hl, -(R_KOLA-.8*MODUL-.3), g-.01, hl-x0, 2*(R_KOLA-.8*MODUL-.3), WYS_KANALU+.01))
    s = s.cut(walec(OTWOR_M5, g+2, z=-1))
    if w['budowa'] == 2:
        okna = [walec(2.6, g+2, x, y, -1) for y in (-11.5, 11.5) for x in [(-hl+7)+i*9. for i in range(int((2*hl-14)/9)+1)]]
        if okna:
            s = s.cut(Part.Compound(okna))
    return bryla(s, T('korpus uchwytu'))


def pokrywa_przekladni(p):
    """Leży na ścianach kanału, nie na kole, więc dokręcona śruba nie hamuje przekładni. Łeb śruby chowa się pod telefonem."""
    w = wymiary_przekladni(p)
    s = pudlo(-w['hl'], -17.8, w['zk'], 2*w['hl'], 35.6, GR_POKRYWY)
    s = s.cut(walec(OTWOR_M5, GR_POKRYWY+2, z=w['zk']-1)).cut(szesciokat(KLUCZ_M5+.3, LEB_M5+1, w['zt']-LEB_M5-.3))
    # Dwa zagłębione wkręty M3×8 (łeb do Ø6 mm, wysokość do 2 mm).
    xp, yp = pin_przekladni(p)
    for znak in (-1, 1):
        x,y = znak*xp,znak*yp
        s = s.cut(walec(1.3, GR_POKRYWY+2, x, y, w['zk']-1))
        s = s.cut(walec(3.2, 2.3, x, y, w['zt']-2.2))
    if w['budowa'] == 2:
        okna = [walec(3.2, GR_POKRYWY+2, x, y, w['zk']-1) for y in (-10.5, 10.5) for x in [(-w['hl']+7)+i*10. for i in range(int((2*w['hl']-14)/10)+1)] if min(math.hypot(x-xp,y-yp),math.hypot(x+xp,y+yp)) > 7.5]
        if okna:
            s = s.cut(Part.Compound(okna))
    return bryla(s, T('pokrywa uchwytu'))


def uchwyt_z_przekladnia(p):
    """Części w układzie własnym uchwytu: (nazwa, bryła, czy ruchoma)."""
    szczeka = szczeka_zebata(p)
    return [('Korpus', korpus_przekladni(p), False), ('Pokrywa', pokrywa_przekladni(p), True), ('Kolo', kolo_zebate(p), True),
            ('SzczekaZebata_1', szczeka, True), ('SzczekaZebata_2', obrocony(szczeka, 180), True)]


def lapa_uchwytu(p):
    """Tarcza przykręcana pod plecami i dwa palce złącza. Układ elementu: palce w początku układu, tarcza w stronę +X."""
    luz = p['LuzSys']
    # Szyjka odsuwa tarczę od złącza, żeby uchwyt dał się odchylić, zanim tarcza oprze się o sąsiedni element.
    s = palce(2, -1, luz, False).fuse([pudlo(BAZA-.01, -SZER/2, -R_PALCA, SZYJKA_LAPY+.01, SZER, SZER),
                                       walec(R_LAPY, GR_LAPY, BAZA+SZYJKA_LAPY, 0, 0, OS_X)])
    # Nakrętka siedzi w kieszeni od strony pleców; śruba M5×10 wchodzi przez płytę spod telefonu.
    koniec = BAZA+SZYJKA_LAPY+GR_LAPY
    kieszen = obrocony(szesciokat(KLUCZ_M5+.3, 5.1), 90, OS_Y).translated(V(koniec-5, 0, 0))
    s = s.cut(kieszen).cut(walec(OTWOR_M5, 11, koniec-10.5, 0, 0, OS_X)).cut(otwor_zlacza())
    return bryla(s, T('łapa uchwytu'))


def ustaw_plecy(s, p):
    """Z układu pleców na element: płyta prostopadle do osi X, środek telefonu na osi, kierunek zacisku pionowo lub poziomo."""
    t = s.translated(V(0 if przekladnia(p) else -wymiary_uchwytu(p)['xl'], 0, 0))
    t.rotate(V(), OS_Y, 90)                  # grubość płyty wzdłuż +X
    t.rotate(V(), OS_X, 180)                 # stała szczęka na dole: telefon na niej stoi
    if p['UstawienieTelSys'] == USTAWIENIA_TEL[1]:
        t.rotate(V(), OS_X, 90)
    t.translate(V(BAZA+SZYJKA_LAPY+GR_LAPY, 0, 0))
    return t


def uchwyt_telefonu(p):
    lapa = lapa_uchwytu(p)
    if przekladnia(p):
        return [Czesc('Lapa', p['MaterialSys'], lapa, CIEMNY)]+[
            Czesc(nazwa, p['MaterialSys'], ustaw_plecy(s, p), JASNY if ruchoma else CIEMNY) for nazwa, s, ruchoma in uchwyt_z_przekladnia(p)]
    return [Czesc('Lapa', p['MaterialSys'], lapa, CIEMNY),
            Czesc('Plecy', p['MaterialSys'], ustaw_plecy(plecy_uchwytu(p), p), CIEMNY),
            Czesc('Szczeka', p['MaterialSys'], ustaw_plecy(szczeka_uchwytu(p), p), JASNY)]


def telefon(p):
    """Bryła telefonu do podglądu: leży w klinach obu szczęk."""
    if przekladnia(p):
        w = wymiary_przekladni(p)
        return ustaw_plecy(pudlo(-w['W']/2+.2, -75, w['zt']+1.5+(w['m']-w['t'])/2, w['W']-.4, 150, w['t']), p)
    w = wymiary_uchwytu(p)
    s = pudlo(w['xa']+w['t']/2+.2, -75, gr_plecow(p)+1.5+(w['m']-w['t'])/2, w['W']-.4, 150, w['t'])
    return ustaw_plecy(s, p)


# ---------------------------------------------------------------- kosz mikrofonu

def wymiary_kosza(p):
    D, H = p['SrednicaMikSys'], p['WysokoscKosza']
    rt = D/2+.6                # wnętrze tulei: mikrofon plus pianka
    rtz = rt+2.4               # tuleja z zewnątrz
    rk = rtz+5                 # kołnierze tulei z nacięciami na gumkę
    rw = rk+6                  # wnętrze obręczy
    rz = rw+3
    # Oś kosza leży po stronie −Z złącza: wysięgnik dochodzi od strony +Z, więc mikrofon wisi za jego końcem.
    return dict(D=D, H=H, rt=rt, rtz=rtz, rk=rk, rw=rw, rz=rz, zo=-(R_PALCA-1+rz), x0=BAZA)


def naciecia(r0, r1, x, dl, przesuniecie, zo, ile=8):
    """Promieniowe nacięcia 3 mm na gumkę, wokół osi kosza równoległej do X."""
    wzor = pudlo(x, -1.5, r0, dl, 3, r1-r0)
    return Part.Compound([obrocony(wzor, przesuniecie+i*360/ile, OS_X).translated(V(0, 0, zo)) for i in range(ile)])


def obrecz_kosza(p):
    """Zewnętrzna obręcz z żebrem i dwoma palcami złącza. Druk palcami do góry, bez podpór."""
    w, luz = wymiary_kosza(p), p['LuzSys']
    x0, H, zo = w['x0'], w['H'], w['zo']
    rura = walec(w['rz'], H, x0, 0, zo, OS_X).cut(walec(w['rw'], H+2, x0-1, 0, zo, OS_X))
    zebro = pudlo(x0, -SZER/2, -R_PALCA, H, SZER, SZER).cut(walec(w['rw'], H+2, x0-1, 0, zo, OS_X))
    s = rura.fuse([zebro, palce(2, -1, luz, False)])
    # Nacięcia na obu krawędziach; pomijamy te, które wypadłyby w żebrze.
    for x in (x0-.1, x0+H-5):
        s = s.cut(naciecia(w['rw']-1, w['rz']+1, x, 5.1, 22.5, zo))
    # Romby odciążają obręcz; ściany stromsze niż 45° względem kierunku druku (oś X).
    okno = graniastoslup([V(x0+H/2-7, 0, 0), V(x0+H/2, -6, 0), V(x0+H/2+7, 0, 0), V(x0+H/2, 6, 0)], V(0, 0, w['rz']+2))
    okna = [obrocony(okno, k*45, OS_X).translated(V(0, 0, zo)) for k in range(8) if k != 0]   # bez okna w żebrze
    if H >= 32:
        s = s.cut(Part.Compound(okna))
    return bryla(s.cut(otwor_zlacza()), T('obręcz kosza'))


def tuleja_kosza(p):
    """Tuleja na mikrofon: próg u dołu, na którym mikrofon stoi, i dwa kołnierze z nacięciami na gumkę."""
    w = wymiary_kosza(p)
    x0, dl = w['x0']-5, w['H']+10
    rt, rtz, rk = w['rt'], w['rtz'], w['rk']
    # Profil wzdłuż osi tulei (tu chwilowo oś Z): górny kołnierz ma spód pod 45°, więc drukuje się bez podpór.
    s = obrotowa([(rt-3, 0), (rk, 0), (rk, 3), (rtz, 3), (rtz, dl-3-(rk-rtz)), (rk, dl-3), (rk, dl), (rt, dl), (rt, 2.5), (rt-3, 2.5)])
    s.rotate(V(), OS_Y, 90)                  # oś tulei wzdłuż X
    s.translate(V(x0, 0, w['zo']))
    for x in (x0-.1, x0+dl-3-.1):
        s = s.cut(naciecia(rk-4, rk+1, x, 3.2, 0, w['zo']))
    return bryla(s, T('tuleja kosza'))


def kosz_mikrofonu(p):
    return [Czesc('Obrecz', p['MaterialSys'], obrecz_kosza(p), CIEMNY),
            Czesc('Tuleja', p['MaterialSys'], tuleja_kosza(p), JASNY)]


# ---------------------------------------------------------------- zacisk stołowy

def wymiary_zacisku(p):
    T, G = p['GruboscBlatu'], p['GlebokoscZacisku']
    profil = p.get('ProfilZac', PROFILE_ZAC[0])
    if profil == PROFILE_ZAC[0]:
        profil = (PROFILE_ZAC[2], PROFILE_ZAC[3], PROFILE_ZAC[1])[BUDOWY_SYS.index(p.get('BudowaSys', BUDOWY_SYS[0]))]
    i = PROFILE_ZAC.index(profil)-1
    szer = max(34., p.get('SzerZacisku',0.) or (34.,40.,56.)[i])
    gora = max(12., p.get('GrGoryZacisku',0.) or (12.,16.,22.)[i])
    grzbiet = max(12., p.get('GrGrzbietuZacisku',0.) or (12.,16.,24.)[i])
    z1 = -gora                    # spód górnego ramienia leży na blacie
    # Obie okładziny zwiększają rozstaw szczęk. Skok roboczy śruby pozostaje ten sam.
    z2 = z1-T-ZAPAS_ZACISKU-2*p.get("GumaBlatu",0.)             # wierzch dolnego ramienia
    z3 = z2-GR_DOLNEGO
    xs = G-20                           # oś śruby dociskowej
    xm = (G-GR_GRZBIETU)/2              # oś śruby M6 pod stopę podstawy
    okno = z3+8                         # spód okna na kostkę; 8 mm pod nią przenosi docisk
    dlugosc = GR_DOLNEGO+T+ZAPAS_ZACISKU    # gwint: od główki pod ramieniem do blatu przy najcieńszym blacie
    # Drobny gwint M12 dłuższy niż 100 mm (ponad 57 zwojów) nie buduje się pewnie, więc reszta trzonu przy główce
    # zostaje gładka. Najcieńszy blat, który da się ścisnąć, rośnie wtedy o długość gładkiego odcinka.
    g = SRUBY_ZACISKU[p['SrubaZacisku']]
    gwint = min(dlugosc, 100.) if g.get('skok', 9) < 2 else dlugosc
    return dict(profil=profil, szer=szer, gora=gora, grzbiet=grzbiet, T=T, G=G, z1=z1, z2=z2, z3=z3, xs=xs, xm=xm, okno=okno, L=dlugosc, Lg=gwint, zp=z2+ZAPAS_ZACISKU)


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


def rama_zacisku(p):
    """Rama w kształcie C. Układ użytkowy: wierzch górnego ramienia na z = 0, oś śruby M6 pod stopę w osi Z."""
    w = wymiary_zacisku(p)
    G, z1, z2, z3, f, c = w['G'], w['z1'], w['z2'], w['z3'], 8., 4.
    szer = w['szer']
    # Profil z trójkątnymi wzmocnieniami w wewnętrznych narożach, gdzie rama odgina się pod dociskiem.
    profil = [(-w['grzbiet']+c, z3), (G-c, z3), (G, z3+c), (G, z2), (f, z2), (0, z2+f), (0, z1-f), (f, z1), (G, z1),
              (G, -c), (G-c, 0), (-w['grzbiet']+c, 0), (-w['grzbiet'], -c), (-w['grzbiet'], z3+c)]
    s = graniastoslup([V(x, -szer/2, z) for x, z in profil], V(0, szer, 0))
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


def _nacieta_sruba(g, z0, zg, koniec, wybrania):
    """Cała śruba z bruzdą naciętą od wysokości zg do końca albo None, gdy cięcie się nie udało."""
    r, rd, skok = g['d']/2, g['d']/2-g['h'], g['skok']
    # Trzon przechodzi w gwint stożkiem 45°: drukuje się bez podpór, a płaski próg zostawiał po cięciu
    # błonę o zerowej grubości i siatka do druku nie była zamknięta. Gdy na stożek brak miejsca,
    # gwint wychodzi wprost z kołnierza.
    stozek = r-rd+.1
    trzon = [(rd-.1, z0), (rd-.1, zg-stozek), (r, zg)] if zg-z0 > stozek+.2 else [(r, z0)]
    pelna = obrotowa([(0, 0), (15, 0), (16, 1), (16, LEB_SRUBY-1), (15, LEB_SRUBY), (r+1, LEB_SRUBY), (r+1, z0),
                      *trzon, (r, koniec), (4., koniec), (4., koniec+CZOP_STOPKI-.6), (3.4, koniec+CZOP_STOPKI),
                      (0, koniec+CZOP_STOPKI)])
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


@lru_cache(maxsize=16)
def _sruba(nazwa, grubosc_blatu):
    """Buduje drukowaną śrubę i zwraca ją razem z wysokością, od której liczą się zwoje.

    Najpierw nacinamy bruzdę w gotowej śrubie obrotowej: to jedno działanie, szybkie i pewne.
    Gdy OpenCASCADE sobie z nim nie radzi, sklejamy gwint z główką i czopem, próbując kilku zakładek
    i gwintu krótszego o ułamek milimetra (gładki trzon przy główce jest o tyle dłuższy).
    """
    p = {'SrubaZacisku': nazwa, 'GruboscBlatu': grubosc_blatu, 'GlebokoscZacisku': 55.}
    g, w = SRUBY_ZACISKU[nazwa], wymiary_zacisku(p)
    r, L, rd = g['d']/2, w['L'], g['d']/2-g['h']
    z0 = LEB_SRUBY+KOLNIERZ_SRUBY
    koniec = z0+L
    # Osiem wybrań w główce daje chwyt palcom; pionowe, więc bez podpór. Wycinane przed sklejeniem z gwintem,
    # bo każde dodatkowe cięcie bryły z gwintem to kolejna okazja do błędu jądra geometrii.
    wybrania = Part.Compound([walec(3.2, LEB_SRUBY+2, 17.5*math.cos(i*math.pi/4), 17.5*math.sin(i*math.pi/4), -1) for i in range(8)])
    for skrocenie in (0., .05, .1, .2, .4):
        s = _nacieta_sruba(g, z0, koniec-w['Lg']+skrocenie, koniec, wybrania)
        if s is not None:
            return s, koniec-w['Lg']+skrocenie
    for skrocenie in (0., .4, .9, 1.6, 2.5):
        zg = koniec-w['Lg']+skrocenie
        try:
            gwint = gwint_zewnetrzny(g, w['Lg']-skrocenie).translated(V(0, 0, zg))
        except Exception:
            continue
        for zakladka in (1.2, .7, 1.9, .3):
            reszta = obrotowa([(0, 0), (15, 0), (16, 1), (16, LEB_SRUBY-1), (15, LEB_SRUBY), (r+1, LEB_SRUBY), (r+1, z0),
                               (rd-.1, z0), (rd-.1, zg+zakladka), (0, zg+zakladka)]).cut(wybrania)
            czop = obrotowa([(0, koniec-zakladka), (4., koniec-zakladka), (4., koniec+CZOP_STOPKI-.6), (3.4, koniec+CZOP_STOPKI),
                             (0, koniec+CZOP_STOPKI)])
            try:
                s = gwint.fuse([reszta, czop])
                dobra = s.isValid() and len(s.Solids) == 1 and s.Volume > gwint.Volume+reszta.Volume*.8
            except Exception:
                dobra = False
            if dobra:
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
    return obrotowa([(0, 0), (15, 0), (16, 1), (16, LEB_SRUBY-1), (15, LEB_SRUBY), (r+1, LEB_SRUBY), (r+1, z0), (r-g['h'], z0),
                     (r-g['h'], z0+L), (4., z0+L), (4., z0+L+CZOP_STOPKI-.6), (3.4, z0+L+CZOP_STOPKI), (0, z0+L+CZOP_STOPKI)])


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


def zacisk_stolowy(p, dokladny=True):
    """Części zacisku w położeniu złożonym, otwartego na największą grubość blatu, i bryły pomocnicze do podglądu."""
    g, w = SRUBY_ZACISKU[p['SrubaZacisku']], wymiary_zacisku(p)
    os = V(w['xs']-w['xm'], 0, 0)
    czesci = [Czesc('Zacisk', p['MaterialSys'], rama_zacisku(p), CIEMNY),
              Czesc('Kostka', p['MaterialSys'], kostka_zacisku(p, dokladny).translated(os+V(0, 0, w['okno']+.2)), JASNY)]
    # Śruba otwarta prawie na najgrubszy blat. Jej koniec wypada do jednego zwoju niżej,
    # tak żeby zarys trafił w gwint kostki: w podglądzie części nie mogą się przenikać.
    koniec = w['zp']-WYS_STOPKI+CZOP_STOPKI-.2
    wys = LEB_SRUBY+KOLNIERZ_SRUBY+w['L']+CZOP_STOPKI
    if 'skok' in g and dokladny:
        # Zwój śruby leży pół skoku nad środkiem jej bruzdy, a bruzda kostki na całkowitych wielokrotnościach skoku od jej spodu.
        zwoj_sruby = koniec-wys+faza_gwintu(p)+g['skok']/2
        koniec -= (zwoj_sruby-(w['okno']+.2)) % g['skok']
    stopka = obrocony(stopka_dociskowa(p), 180, OS_X).translated(os+V(0, 0, koniec+.2+WYS_STOPKI-CZOP_STOPKI))
    # Blat do podglądu; jego krawędź opiera się o wzmocnienie w narożu ramy, 8 mm przed grzbietem.
    dodatki = [(pudlo(8-w['xm'], -60, w['z1']-w['T']-p.get('GumaBlatu',0.), w['G']+60, 120, w['T']), (.72, .58, .42))]
    if 'skok' in g:
        sruba = sruba_zacisku(p, dokladny)
        czesci.append(Czesc('Sruba', p['MaterialSys'], sruba.translated(os+V(0, 0, koniec-wys)), AKCENT))
    else:
        dlugosc = dlugosc_sruby_stalowej(p)
        dodatki.append((walec(g['d']/2, dlugosc, z=koniec-dlugosc).translated(os), STAL))
        pokretlo = pokretlo_zacisku(p).translated(os+V(0, 0, koniec-dlugosc-(g['leb']+3)))
        czesci.append(Czesc('PokretloZacisku', p['MaterialPokretelSys'], pokretlo, AKCENT))
    czesci.append(Czesc('Stopka', p['MaterialSys'], stopka, JASNY))
    t = p.get('GumaBlatu',0.)
    if t:
        kolor = (.12,.42,.42)
        gora = pudlo(9-w['xm'],1-w['szer']/2,w['z1']-t,w['G']-10,w['szer']-2,t)
        dol = walec(R_STOPKI-1,t,os.x,0,stopka.BoundBox.ZMax)
        czesci += [Czesc('OkladzinaGorna','TPU',gora,kolor), Czesc('OkladzinaStopki','TPU',dol,kolor)]
    return czesci, dodatki


def dlugosc_sruby_stalowej(p):
    """Najkrótsza typowa długość śruby stalowej, która przejdzie przez ramię i sięgnie najcieńszego blatu."""
    return math.ceil((wymiary_zacisku(p)['L']+2)/10)*10


# ---------------------------------------------------------------- zestawy

def ustaw(s, punkt, kat):
    """Ustawia element wejściem w punkcie, kierunkiem odchylonym o `kat` stopni od pionu w stronę +X."""
    t = obrocony(s, kat-90, OS_Y)
    t.translate(punkt)
    return t


# Kąty ramion w podglądzie zestawu: pierwsze prawie pionowo, kolejne coraz bardziej w bok.
KATY_PODGLADU = (15., 70., 30., 80.)


@lru_cache(maxsize=8)
def _generuj(dane, dokladny):
    p = dict(dane)
    rodzaj = p['RodzajSys']
    czesci, dodatki = [], []
    if rodzaj == RODZAJE[2]:
        czesci = [Czesc('Stopa', p['MaterialSys'], stopa_podstawy(p, dokladny), CIEMNY),
                  Czesc('Glowica', p['MaterialSys'], glowica_podstawy(p), CIEMNY)]+czesci_pokretel(p, 3)
    elif rodzaj == RODZAJE[3]:
        czesci = [Czesc('Wysiegnik', p['MaterialSys'], wysiegnik(p), JASNY)]+czesci_pokretel(p, 2)
    elif rodzaj == RODZAJE[4]:
        czesci = uchwyt_telefonu(p)+czesci_pokretel(p, 2 if przekladnia(p) else 3)
        dodatki = [(telefon(p), (.16, .19, .23))]
    elif rodzaj == RODZAJE[5]:
        czesci = kosz_mikrofonu(p)+czesci_pokretel(p, 2)
    elif rodzaj == RODZAJE[6]:
        czesci, dodatki = zacisk_stolowy(p, dokladny)
    else:
        punkt, n = V(0, 0, wysokosc_osi_podstawy()), int(p['LiczbaWys'])
        czesci = [Czesc('Stopa', p['MaterialSys'], stopa_podstawy(p, dokladny), CIEMNY),
                  Czesc('Glowica', p['MaterialSys'], glowica_podstawy(p), CIEMNY)]
        belka = wysiegnik(p) if n else None
        for i in range(n):
            kat = KATY_PODGLADU[i]
            czesci.append(Czesc(f'Wysiegnik_{i+1}', p['MaterialSys'], ustaw(belka, punkt, kat), JASNY))
            a = math.radians(kat)
            punkt = punkt+V(math.sin(a), 0, math.cos(a))*p['DlugoscWys']
        if rodzaj == RODZAJE[0]:
            # Wprost na podstawie uchwyt da się odchylić tylko częściowo, bo tarcza łapy oprze się o głowicę.
            koncowka, kat = uchwyt_telefonu(p), 90. if n else 45.
            dodatki = [(ustaw(telefon(p), punkt, kat), (.16, .19, .23))]
        else:
            koncowka, kat = kosz_mikrofonu(p), 0.
        czesci += [replace(c, bryla=ustaw(c.bryla, punkt, kat)) for c in koncowka]
        # Po dwa pokrętła na każde złącze, jedno na śrubę podstawy i jedno na szczękę telefonu.
        czesci += czesci_pokretel(p, 2*(n+1)+1+(1 if rodzaj == RODZAJE[0] and not przekladnia(p) else 0))
        if p['MocowanieSys'] == MOCOWANIA_SYS[2]:
            zacisk, blat = zacisk_stolowy(p, dokladny)
            czesci, dodatki = zacisk+czesci, dodatki+blat
    return czesci, dodatki


def generuj_system(p, dokladny=True):
    """Części w położeniu złożonym (pokrętła leżą luzem w początku układu) i bryły pomocnicze do podglądu."""
    p, uwagi = sprawdz_system(p)
    # Kolory nie zmieniają brył, więc nie wchodzą do klucza pamięci podręcznej.
    klucz = tuple((k, v) for k, v in p.items() if not k.startswith('Kolor'))
    czesci, dodatki = _generuj(klucz, bool(dokladny))
    kolory = {CIEMNY: KOLORY[p['KolorSys']], JASNY: KOLORY[p['KolorRuchomychSys']], AKCENT: KOLORY[p['KolorPokretelSys']]}
    return [replace(c, kolor=kolory.get(c.kolor, c.kolor)) for c in czesci], dodatki, uwagi


def do_druku(c, p):
    """Każda część w układzie, w którym leży na stole bez podpór."""
    nazwa = c.nazwa.split('_')[0]
    if nazwa == 'Stopa':
        return stopa_podstawy(p, True)
    if nazwa == 'Glowica':
        return glowica_podstawy(p)
    if nazwa == 'Wysiegnik':
        return wysiegnik(p)
    if nazwa == 'Plecy':
        return plecy_uchwytu(p)
    if nazwa == 'Szczeka':
        return szczeka_uchwytu(p)
    if nazwa == 'Lapa':
        return obrocony(lapa_uchwytu(p), 90, OS_Y)      # tarcza na stole, palce do góry
    if nazwa == 'Korpus':
        return korpus_przekladni(p)
    if nazwa == 'Pokrywa':
        return pokrywa_przekladni(p)
    if nazwa == 'Kolo':
        return kolo_zebate(p)
    if nazwa == 'SzczekaZebata':
        return szczeka_zebata(p)                        # listwa i spód szczęki leżą w jednej płaszczyźnie
    if nazwa == 'Obrecz':
        return obrocony(obrecz_kosza(p), 90, OS_Y)      # palce do góry
    if nazwa == 'Zacisk':
        return obrocony(rama_zacisku(p), 90, OS_X)      # na boku: profil C drukuje się bez nawisów
    if nazwa == 'Kostka':
        return kostka_zacisku(p)
    if nazwa == 'Sruba':
        return sruba_zacisku(p)
    if nazwa == 'Stopka':
        return stopka_dociskowa(p)
    if nazwa == 'PokretloZacisku':
        return pokretlo_zacisku(p)
    if nazwa == 'Tuleja':
        return obrocony(tuleja_kosza(p), -90, OS_Y)     # próg na stole
    return c.bryla


def plan_systemu(p):
    p, _ = sprawdz_system(p)
    elementy = [replace(c, bryla=do_druku(c, p)) for c in generuj_system(p, True)[0]]
    return stoly_czesci({'Stol': p['StolSys'], 'StolDl': p['StolDlSys'], 'OdstepDruku': 5.},
                        {'Grupowanie': p['GrupowanieSys']}, elementy)


def opis_systemu(p):
    p, uwagi = sprawdz_system(p)
    rodzaj, n = p['RodzajSys'], int(p['LiczbaWys'])
    zestaw = rodzaj in RODZAJE[:2]
    zlacza = n+1 if zestaw else 1
    wiersze = []
    if rodzaj != RODZAJE[6]:
        wiersze.append(T("Złącza: {0} × śruba M5×45 z nakrętką, dwiema tulejkami dystansowymi Ø10×10 mm (otwór Ø5,3) i dwoma pokrętłami. Palce 3 mm, otwór 5 mm, promień 7,5 mm.").format(zlacza))
    if zestaw or rodzaj == RODZAJE[2]:
        mocowanie = {MOCOWANIA_SYS[0]: T('do statywu metalowy nypel G 1/2.'), MOCOWANIA_SYS[1]: T('nakrętka 1/4-20 wsuwana z boku stopy.'),
                     MOCOWANIA_SYS[2]: T('do zacisku śruba M6×{0} od spodu górnego ramienia i nakrętka M6 wsuwana z boku stopy.')}[p['MocowanieSys']]
        if p['MocowanieSys'] == MOCOWANIA_SYS[2]:
            mocowanie = mocowanie.format(max(20,5*math.ceil((wymiary_zacisku(p)['gora']+4)/5)))
        wiersze.append(T('Podstawa: śruba M5×20 z tulejką dystansową Ø10×7 mm i nakrętką wsuwaną od spodu głowicy dociska czop; ')+mocowanie)
    if rodzaj == RODZAJE[6] or (zestaw and p['MocowanieSys'] == MOCOWANIA_SYS[2]):
        g = SRUBY_ZACISKU[p['SrubaZacisku']]
        if 'skok' in g:
            wz = wymiary_zacisku(p)
            sruba = T("śruba drukowana w całości, gwint Ø{0:g} × {1:g} mm, długość gwintu {2:g} mm.").format(g['d'], g['skok'], wz['Lg'])
            if wz['L'] > wz['Lg']:
                sruba += T(" Trzon przy główce jest gładki na {0:g} mm, więc najcieńszy blat to ok. {1:g} mm.").format(wz['L']-wz['Lg'], wz['L']-wz['Lg']+WYS_STOPKI)
        else:
            sruba = (T("śruba stalowa M{0:g}×{1} z łbem sześciokątnym i nakrętka M{2:g}; drukowane są pokrętło na łeb, kostka z gniazdem nakrętki i stopka.").format(g['d'], dlugosc_sruby_stalowej(p), g['d']))
        wiersze.append(T("Zacisk: blat do {0:g} mm, głębokość {1:g} mm; ").format(p['GruboscBlatu'], p['GlebokoscZacisku'])+sruba
                       + (T(' Przyklej wydrukowane okładziny TPU do szczęki i stopki. Dokręcaj z wyczuciem.') if p['GumaBlatu'] else T(' Pod górne ramię i stopkę podłóż filc. Siły docisku nikt nie mierzył: dokręcaj z wyczuciem.')))
    if rodzaj in (RODZAJE[0], RODZAJE[4]):
        w = wymiary_uchwytu(p)
        if przekladnia(p):
            sruba = 'M5×20' if p['BudowaSys'] == BUDOWY_SYS[1] else 'M5×16'
            wiersze.append(T("Uchwyt z przekładnią: telefon {0:g}–{1:g} mm. Jedna śruba {2} z łbem sześciokątnym przechodzi przez pokrywę, koło zębate i korpus do nakrętki w łapie. Obie szczęki to ta sama część; włóż je tak, żeby były jednakowo wysunięte. Wkręć dwa wkręty M3×8 z niskim łbem do pokrywy; końce śrub wchodzą w podłużne otwory listew i ograniczają skrajny ruch. Ściska je gumka recepturka założona w rowki dookoła obu szczęk. Siły chwytu nikt nie mierzył. Szczęki podklej pianką lub filcem.").format(w['W']-12, w['W']+6, sruba))
        else:
            wiersze.append(T("Uchwyt: telefon {0:g}–{1:g} mm; szczęka na śrubie M5×16 z pokrętłem pod płytą, łapa na śrubie M5×10 i nakrętce. Szczęki są gołe: podklej je pianką lub filcem.").format(w['W']-12, w['W']+6))
    if rodzaj in (RODZAJE[1], RODZAJE[5]):
        wiersze.append(T('Kosz: gumka okrągła 2–2,5 mm przeplatana między nacięciami obręczy i tulei, osobno u góry i u dołu. '
                       'Mikrofon stoi na progu tulei; owiń go paskiem pianki.'))
    if rodzaj == RODZAJE[3] or zestaw and n:
        profil,szer,wys = przekroj_ramienia(p)
        wiersze.append(f'Wysięgnik: {profil}, korpus {szer:g} × {wys:g} mm; złącza M5 zachowują standard 15 mm.')
    if rodzaj == RODZAJE[6] or (zestaw and p['MocowanieSys'] == MOCOWANIA_SYS[2]):
        w = wymiary_zacisku(p)
        wiersze.append(f'Rama {w["profil"]}: szerokość {w["szer"]:g}, szczęka górna {w["gora"]:g}, grzbiet {w["grzbiet"]:g} mm.')
    if zestaw and n:
        wiersze.append(T("Wysięg {0} × {1:g} mm. Nośności nikt nie mierzył: zacznij od krótkiego ramienia i lekkiego ładunku. Ładunek wysunięty w bok poza stopki przewróci statyw, więc do długich ramion bierz wariant z dużymi stopkami.").format(n, p['DlugoscWys']))
    return wiersze+([T('Program dopasował: ')+', '.join(uwagi)] if uwagi else [])


class ModelSystemu:
    def __init__(self, obj):
        obj.Proxy = self
        for k, (wartosc, _, _, opis, podpowiedz) in PARAMETRY_SYS.items():
            typ = 'App::PropertyInteger' if k == 'LiczbaWys' else 'App::PropertyLength'
            obj.addProperty(typ, k, T('Elementy systemowe'), f'{opis}. {podpowiedz}')
            setattr(obj, k, int(wartosc) if k == 'LiczbaWys' else wartosc)
        for k, opcje in OPCJE_SYS.items():
            obj.addProperty('App::PropertyEnumeration', k, T('Elementy systemowe'), f'{ETYKIETY_SYS[k]}. {PODPOWIEDZI_SYS[k]}')
            setattr(obj, k, opcje)
            setattr(obj, k, DOMYSLNE_SYS[k])
        obj.addProperty('App::PropertyString', 'Stan', 'Diagnostyka', T('Lista okuć i uwagi montażowe'))
        obj.setEditorMode('Stan', 1)

    def onDocumentRestored(self, obj):
        from stw_mikrofony import uzupelnij_wlasciwosci
        uzupelnij_wlasciwosci(obj, T('Elementy systemowe'), PARAMETRY_SYS, OPCJE_SYS, DOMYSLNE_SYS, ETYKIETY_SYS, PODPOWIEDZI_SYS, ('LiczbaWys',))

    def execute(self, obj):
        p = odczytaj_system(obj)
        from stw_montaz import widok
        czesci, _ = widok(p, dokladny=True)
        obj.Shape = Part.Compound([c.bryla for c in czesci])
        if App.GuiUp:
            obj.ViewObject.DiffuseColor = [c.kolor for c in czesci for _ in c.bryla.Faces]
        obj.Stan = ' '.join(opis_systemu(p))

    def dumps(self):
        return None

    def loads(self, state):
        pass


def odczytaj_system(obj):
    return {**{k: float(getattr(getattr(obj, k), 'Value', getattr(obj, k))) for k in PARAMETRY_SYS},
            **{k: str(getattr(obj, k)) for k in OPCJE_SYS}}


def ustaw_system(obj, p):
    for k, v in sprawdz_system(p)[0].items():
        setattr(obj, k, int(v) if k == 'LiczbaWys' else v)
