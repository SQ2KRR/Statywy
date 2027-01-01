# SPDX-License-Identifier: MIT
"""Uchwyt telefonu na statyw: niezależne części i standardowe okucia. Jednostki: mm.

Oś X to szerokość telefonu, Y jego długość, Z grubość; telefon leży na z = 6. Telefon i metalowe okucia są tylko do podglądu.
"""
import math
from dataclasses import replace
from functools import lru_cache

import FreeCAD as App
import Part

from stw_bryly import V, OS_X, OS_Y, bryla, graniastoslup, na_scianie, obrocony, pudlo, szesciokat, walec, warstwy
from stw_gwinty import gniazdo_nakretki_foto, wytnij_gwint
from stw_kolory import KOLORY, STAL
from stw_pokretla import motylek
from stw_produkcja import Czesc, stoly_czesci
from stw_ramie import wstawka
from stw_wlasciwosci import uzupelnij_wlasciwosci
from statywy_wymiary import GWINT_DZ, LUZY_GWINTU, MATERIALY, OPCJE, OPIS_LUZU_GWINTU, luz_gwintu
from stw_jezyk import T

SRUBA, ROZCIAGANE, SCISKANA, DRUKOWANE = ZACISKI = ['Śruba M5', 'Sprężyny rozciągane', 'Sprężyna ściskana', 'Sprężyny drukowane']
NA_G12, NA_FOTO, NA_PLYTKE, BEZ_ADAPTERA = MOCOWANIA = ['G 1/2 – łącznik metalowy', '1/4-20 – nakrętka metalowa', 'Płytka 2 × M5', 'Bez adaptera']
# Klucz: (wartość, najmniej, najwięcej, opis, podpowiedź)
PARAMETRY_TELEFONU = {
    'SzerokoscTel': (76., 55., 105., T('Szerokość telefonu z etui'), T('Zmierz telefon razem z etui w najszerszym miejscu.')),
    'DlugoscTel': (155., 100., 190., T('Długość telefonu z etui'), T('Od długości zależą dolne podpory, na których telefon stoi.')),
    'GruboscTel': (11., 6., 22., T('Grubość telefonu z etui'), T('Grubość razem z etui. Szczęki są o 4 mm wyższe.')),
    'SkokTel': (12., 6., 18., T('Zapas otwarcia suwaka'), T('O ile suwak otwiera się ponad szerokość telefonu, żeby dało się go włożyć.')),
    'LuzTel': (.35, .15, .65, T('Luz prowadnicy na stronę'), T('Szczelina między suwakiem a kanałem. Zwiększ, jeśli po wydruku suwak chodzi ciężko.')),
    'GumaTel': (1.5, 1., 3., T('Grubość nakładek TPU'), T('Grubość miękkich nakładek na obu szczękach.')),
    'SprezynaTel': (2., 1.4, 3., T('Grubość ramion sprężyny drukowanej'), T('Grubsze ramiona trzymają mocniej, ale łatwiej pękają. Dotyczy tylko sprężyn drukowanych.')),
    'GwintTel': (.2, 0., .6, T('Luz promieniowy gwintu'), T('Działa przy wyborze „Własny” w polu „Luz gwintu”. Dotyczy gwintu G 1/2 w adapterze.')),
    'StolTel': (220., 100., 500., T('Szerokość stołu'), T('Szerokość pola druku do rozmieszczenia części.')),
    'StolDlTel': (220., 100., 500., T('Długość stołu'), T('Długość pola druku do rozmieszczenia części.')),
}
OPCJE_TELEFONU = {'ZaciskTel': ZACISKI, 'MocowanieTel': MOCOWANIA, 'LuzGwintuTel': list(LUZY_GWINTU), 'WstawkiTel': ['Nie', 'Tak'],
                  'KolorTel': list(KOLORY), 'KolorSuwakaTel': list(KOLORY), 'KolorDetaliTel': list(KOLORY), 'KolorWstawekTel': list(KOLORY), 'KolorGumyTel': list(KOLORY),
                  'MaterialTel': MATERIALY, 'MaterialGumyTel': MATERIALY, 'MaterialSprezynyTel': MATERIALY, 'GrupowanieTel': OPCJE['Grupowanie']}
ETYKIETY_TEL = {'ZaciskTel': T('Mechanizm zacisku'), 'MocowanieTel': T('Mocowanie uchwytu'), 'LuzGwintuTel': T('Luz gwintu'), 'WstawkiTel': T('Kolorowe wstawki'),
                'KolorTel': T('Kolor korpusu'), 'KolorSuwakaTel': T('Kolor suwaka'), 'KolorDetaliTel': T('Kolor pokrętła i sprężyn'),
                'KolorWstawekTel': T('Kolor wstawek'), 'KolorGumyTel': T('Kolor gumy'), 'MaterialTel': T('Materiał korpusu'),
                'MaterialGumyTel': T('Materiał nakładek'), 'MaterialSprezynyTel': T('Materiał sprężyny drukowanej'), 'GrupowanieTel': T('Grupowanie druku')}
PODPOWIEDZI_TEL = {
    **{k: v[4] for k, v in PARAMETRY_TELEFONU.items()},
    'LuzGwintuTel': OPIS_LUZU_GWINTU,
    'ZaciskTel': T('Śruba M5 trzyma najpewniej. Sprężyny pozwalają wkładać telefon jedną ręką, ale ich siłę trzeba dobrać w próbie.'),
    'MocowanieTel': T('G 1/2 łączy się ze statywem drukowaną przejściówką albo metalowym nyplem, 1/4-20 pasuje do statywów foto, płytka ma dwa otwory M5.'),
    'WstawkiTel': T('Wstawki na zewnętrznych ścianach szczęk i drukowane pokrętło na śrubę M5. Każda to osobna część w jednym kolorze.'),
    'KolorTel': T('Kolor korpusu i adaptera.'), 'KolorSuwakaTel': T('Kolor ruchomej szczęki.'), 'KolorDetaliTel': T('Kolor pokrętła i drukowanych sprężyn.'),
    'KolorWstawekTel': T('Kolor wstawek w szczękach.'), 'KolorGumyTel': T('Kolor miękkich nakładek.'),
    'MaterialTel': T('Materiał korpusu, suwaka i adaptera.'), 'MaterialGumyTel': T('Materiał nakładek na szczęki; domyślnie miękki TPU.'),
    'MaterialSprezynyTel': T('Materiał sprężyn drukowanych; PA znosi zginanie lepiej niż PLA.'),
    'GrupowanieTel': T('Jak rozdzielić części na stoły i pliki 3MF. „Według materiału i koloru” daje osobny plik na każdy filament.'),
}
DOMYSLNE_TEL = {**{k: v[0] for k, v in PARAMETRY_TELEFONU.items()}, **{k: v[0] for k, v in OPCJE_TELEFONU.items()},
                'MaterialGumyTel': 'TPU', 'MaterialSprezynyTel': 'PA', 'KolorTel': 'Niebieski', 'KolorSuwakaTel': 'Pomarańczowy',
                'KolorDetaliTel': 'Zielony', 'KolorWstawekTel': 'Jasnoszary', 'KolorGumyTel': 'Czarny'}
# Rola w zestawie kolorów → pola; ta sama mapa jest w każdym rodzaju projektu.
KOLORY_ROL_TEL = {'korpus': ('KolorTel',), 'ruchome': ('KolorSuwakaTel',), 'akcent': ('KolorDetaliTel',), 'wstawki': ('KolorWstawekTel',), 'guma': ('KolorGumyTel',)}
KORPUS, SUWAK, DETAL, WSTAWKI, GUMA = 'KolorTel', 'KolorSuwakaTel', 'KolorDetaliTel', 'KolorWstawekTel', 'KolorGumyTel'
# Nazwy części w plikach nie mają ogonków; na ekranie i na rysunkach są po polsku.
NAZWY = {'Korpus': 'Korpus', 'Suwak': 'Suwak', 'Nakladka_lewa': 'Nakładka lewa', 'Nakladka_prawa': 'Nakładka prawa', 'Sprezyna_1': 'Sprężyna 1', 'Sprezyna_3': 'Sprężyna 2',
         'Adapter': 'Adapter', 'Wstawka_lewa': 'Wstawka lewa', 'Wstawka_prawa': 'Wstawka prawa', 'Pokretlo': 'Pokrętło M5'}

SZCZEKA, POL, Z_TELEFONU = 7., 22., 6.       # grubość szczęki, połowa jej długości, poziom telefonu
Z_SRUBY = -6.5                               # wysokość osi śruby M5 w kanale suwaka


def sprawdz(p):
    p = {**DOMYSLNE_TEL, **p}
    for k, (_, dol, gora, _, _) in PARAMETRY_TELEFONU.items():
        if not math.isfinite(p[k]) or not dol <= p[k] <= gora:
            raise ValueError(f'{k}: zakres {dol:g}–{gora:g} mm.')
    for k, v in OPCJE_TELEFONU.items():
        if p[k] not in v:
            raise ValueError(T('Nieznana opcja: ')+k)
    return p


def wymiary(p):
    """Położenia wzdłuż osi X: wnętrze szczęk, zewnętrzna ściana korpusu, koniec prowadnicy i początek suwaka."""
    w, g = p['SzerokoscTel'], p['GumaTel']
    lewy, prawy = -w/2-g, w/2+g
    x0 = lewy-SZCZEKA
    return dict(lewy=lewy, prawy=prawy, x0=x0, x1=prawy+SZCZEKA, koniec=prawy-8, poczatek=max(x0+10, prawy-43))


# ---------------------------------------------------------------- korpus i suwak

def plyta_xy(x0, x1, y0, y1, poziomy, sciecie=4., strony='lp'):
    """Klocek ze ściętymi narożami pionowymi po lewej (l), po prawej (p) albo z obu stron."""
    lewa = [(x0, y1-sciecie), (x0, y0+sciecie), (x0+sciecie, y0)] if 'l' in strony else [(x0, y1), (x0, y0)]
    prawa = [(x1-sciecie, y0), (x1, y0+sciecie), (x1, y1-sciecie), (x1-sciecie, y1)] if 'p' in strony else [(x1, y0), (x1, y1)]
    return warstwy(lewa+prawa+([(x0+sciecie, y1)] if 'l' in strony else []), poziomy)


def szczeka(p, x0, x1, z0, znak):
    """Szczęka z daszkiem, który nie pozwala telefonowi wypaść do przodu; `znak` wskazuje stronę telefonu."""
    g, z_telefonu = p['GumaTel'], Z_TELEFONU+p['GruboscTel']+.2
    z1 = Z_TELEFONU+p['GruboscTel']+3
    s = plyta_xy(x0, x1, -POL, POL, [(z0, 0), (z1-1.2, 0), (z1, -1.2)], strony='l' if znak > 0 else 'p')
    # Spód daszka schodzi skosem do ściany szczęki, więc nie wisi w druku; za krawędzią telefonu zostają 2 mm oparcia.
    profil = [(-2, z_telefonu-g-2), (g, z_telefonu), (g+2, z_telefonu+1), (g+2, z1-.6), (g+1.4, z1), (-2, z1)]
    sciana = x1 if znak > 0 else x0
    return s.fuse(graniastoslup([V(sciana+znak*d, 4-POL, z) for d, z in profil], V(0, 2*POL-8, 0)))


def podpory(p):
    """Dwa ramiona, na których telefon stoi; między nimi 16 mm wolnego miejsca na przewód."""
    dol, wys = -p['DlugoscTel']/2-3.4, 1+p['GruboscTel']*.65
    czesci = []
    for x in (-20, 8):
        czesci.append(warstwy([(x, dol+2), (x+2, dol), (x+10, dol), (x+12, dol+2), (x+12, -POL+1), (x, -POL+1)], [(0, -.6), (.6, 0), (6, 0)]))
        czesci.append(warstwy([(x, dol+2), (x+2, dol), (x+10, dol), (x+12, dol+2), (x+12, dol+3), (x, dol+3)], [(5, 0), (4+wys, 0), (5+wys, -1)], {0, 1, 2, 3, 4}))
    return czesci


def korpus(p):
    """Płyta z kanałem suwaka, stałą szczęką i podporami. Druk: plecami na stole."""
    w, luz = wymiary(p), p['LuzTel']
    x0, koniec = w['x0'], w['koniec']
    s = plyta_xy(x0, koniec, -POL, POL, [(-14, -1), (-13, 0), (Z_TELEFONU, 0)])
    s = s.fuse([szczeka(p, x0, w['lewy'], 5, 1), *podpory(p)])
    s = s.cut(pudlo(x0+7, -13.5-luz, -11-luz, koniec-x0-6, 27+2*luz, 9+2*luz))
    # Ogranicznik skoku: śruba M3 od spodu wchodzi w podłużną szczelinę suwaka i nie pozwala go wyrwać.
    s = s.cut(walec(1.35, 4, koniec-4, 8.5, -14))
    for y in (-17, 17):
        s = s.cut([walec(2.2, 22, 0, y, -15), walec(4.2, 3, 0, y, 3)])
    return s


def suwak(p):
    """Ruchoma szczęka z prowadnicą. Druk: spodem prowadnicy na stole."""
    w, sk = wymiary(p), p['SkokTel']
    s = pudlo(w['poczatek'], -13.5, -11, w['prawy']+1-w['poczatek'], 27, 9).fuse(szczeka(p, w['prawy'], w['x1'], -11, -1))
    pin, y = w['koniec']-4, 8.5
    a, b = pin-sk-.2, pin+3
    return s.cut(pudlo(a, y-1.7, -12, b-a, 3.4, 11).fuse([walec(1.7, 11, a, y, -12), walec(1.7, 11, b, y, -12)]))


def ksztalt_wstawki(p):
    """Sześciokąt na zewnętrznej ścianie szczęki, w układzie (wzdłuż Y, Z)."""
    h, z = min(5.5, (p['GruboscTel']+3)/2-.5), Z_TELEFONU+(p['GruboscTel']+2)/2-1
    a = POL-6.5
    return [(-a, z), (-a+h, z-h), (a-h, z-h), (a, z), (a-h, z+h), (-a+h, z+h)]


def na_szczece(s, p, znak):
    """Wstawka albo jej gniazdo na zewnętrznej ścianie szczęki stałej (−1) albo ruchomej (1)."""
    w = wymiary(p)
    return na_scianie(s, V(w['x0'] if znak < 0 else w['x1'], 0, 0), V(0, -znak*-1, 0), V(znak, 0, 0))


# ---------------------------------------------------------------- zacisk

def ramie_sprezyste(xa, xb, y, z, t, znak):
    """Płaska sprężyna meandrowa z oczkami na śruby M3; druk płasko. Siły nikt nie mierzył."""
    d, h = (xb-xa)/4, 4.
    pts = [(xa, y), (xa+d, y), (xa+d, y+znak*10), (xa+2*d, y+znak*10),
           (xa+2*d, y+znak*3), (xa+3*d, y+znak*3), (xa+3*d, y+znak*10), (xb, y+znak*10), (xb, y)]
    elementy = [walec(t/2, h, x, u, z) for x, u in pts]+[walec(4.5, h, x, y, z) for x in (xa, xb)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        odcinek = pudlo(0, -t/2, z, math.hypot(x2-x1, y2-y1), t, h)
        elementy.append(obrocony(odcinek, math.degrees(math.atan2(y2-y1, x2-x1))).translated(V(x1, y1, 0)))
    s = elementy[0].fuse(elementy[1:])
    return bryla(s.cut([walec(1.7, h+2, x, y, z-1) for x in (xa, xb)]), T('sprężyna drukowana'))


def oczka_sprezyn(p):
    """(x na korpusie, x na suwaku): osie śrub M3, na których wiszą sprężyny."""
    w = wymiary(p)
    return w['koniec']-16, w['prawy']+4


def z_oczkami(k, s, p):
    """Dodaje do korpusu i suwaka boczne ucha na sprężyny; nie wchodzą w prowadnicę."""
    for znak in (-1, 1):
        y = znak*28
        ucha = []
        for x in oczka_sprezyn(p):
            u = walec(4.5, 4, x, y, -9).fuse(pudlo(x-4.5, min(y, znak*20), -9, 9, 8, 4))
            ucha.append(u.cut(walec(1.7, 6, x, y, -10)))
        k, s = k.fuse(ucha[0]), s.fuse(ucha[1])
    return k, s


def ze_sruba(k, s, p):
    """Przelot M5 przez obie części i kieszeń na nakrętkę po stronie stałej szczęki."""
    w = wymiary(p)
    k = k.cut(walec(2.7, w['koniec']-w['x0']+1, w['x0'], 0, Z_SRUBY, OS_X))
    k = k.cut(obrocony(szesciokat(8.35, 4.4), 90, OS_Y).translated(V(w['x0'], 0, Z_SRUBY)))
    return k, s.cut(walec(2.7, w['x1']+1-w['poczatek'], w['poczatek'], 0, Z_SRUBY, OS_X))


def pokretlo(p):
    """Pokrętło na nakrętkę M5, przy ścianie suwaka; w układzie druku gniazdem do góry."""
    return motylek({'MotylekSzer': 26., 'LuzNakretki': .15}, dict(klucz=8., nak=4.7, wys=7., otwor=5.4, rodzaj='Pięcioramienny'))


def widoczne_okucia(p):
    """([(nazwa, bryła)] okuć na podglądzie, długość śruby albo pręta M5)."""
    w, sk = wymiary(p), p['SkokTel']
    dlugosc = math.ceil((w['x1']-w['x0']+sk+8)/5)*5
    if p['ZaciskTel'] == SCISKANA:
        dlugosc += 25                        # miejsce na sprężynę za suwakiem
    nazwa_sruby, sruba = f'Śruba albo pręt M5×{dlugosc}', walec(2.5, dlugosc, w['x0'], 0, Z_SRUBY, OS_X)
    if p['ZaciskTel'] == SRUBA:
        return [(nazwa_sruby, sruba)], dlugosc
    if p['ZaciskTel'] == SCISKANA:
        # Obwiednia sprężyny naciskowej na pręcie, nie model zwojów.
        sprezyna = walec(6, sk+10, w['x1'], 0, Z_SRUBY, OS_X).cut(walec(4, sk+10, w['x1'], 0, Z_SRUBY, OS_X))
        return [('Sprężyna ściskana', sprezyna), (nazwa_sruby, sruba)], dlugosc
    if p['ZaciskTel'] == ROZCIAGANE:
        xa, xb = oczka_sprezyn(p)
        return [('Sprężyna rozciągana', walec(3, xb-xa-8, xa+4, y, -3, OS_X)) for y in (-28, 28)], dlugosc
    return [], dlugosc


def drobne_okucia(p):
    """Nazwy śrub, nakrętek i podkładek, których podgląd nie pokazuje, a trzeba je kupić."""
    zacisk = {SRUBA: ['Nakrętka M5', 'Podkładka M5'], SCISKANA: 2*['Nakrętka M5', 'Podkładka M5']}.get(p['ZaciskTel'], 4*['Śruba M3', 'Podkładka M3'])
    return zacisk+['Śruba M3×6 – ogranicznik suwaka']+([] if p['MocowanieTel'] == BEZ_ADAPTERA else 2*['Śruba M4 niska – adapter', 'Nakrętka M4'])


def okucia(p):
    """Wszystko, co trzeba kupić, i długość śruby albo pręta M5. Drobiazgi nie mają bryły."""
    widoczne, dlugosc = widoczne_okucia(p)
    return [Czesc(nazwa, 'Kupne', b, STAL) for nazwa, b in [*widoczne, *((nazwa, None) for nazwa in drobne_okucia(p))]], dlugosc


# ---------------------------------------------------------------- adapter

def adapter(p, dokladny):
    """Kątownik przykręcany z tyłu; jego stopa stoi niżej niż dolna krawędź telefonu, więc nic nie zwisa w obszar nóg statywu."""
    rodzaj = p['MocowanieTel']
    y0 = -p['DlugoscTel']/2-10
    # Stopa i ramię to jeden profil „L” z kołnierzem wokół gniazda; na końcu ramienia ścięte naroża.
    ramie = warstwy([(-19, y0), (19, y0), (19, 18), (15, 22), (-15, 22), (-19, 18)], [(-20, 0), (-15.2, 0), (-14, -1.2)], {1, 2, 3, 4, 5})
    stopa = obrocony(warstwy([(-19, -14), (19, -14), (19, 16), (12, 24), (-12, 24), (-19, 16)], [(0, -.8), (.8, 0), (8, 0)]), -90, OS_X).translated(V(0, y0, -28))
    s = ramie.fuse([stopa, walec(15, 14, 0, y0, -36, OS_Y)])
    for x in (-19, 14):
        s = s.fuse(graniastoslup([V(x, y0+8, -46), V(x, y0+8, -20), V(x, y0+31, -20)], V(5, 0, 0)))
    s = s.cut([walec(2.2, 8, 0, y, -21) for y in (-17, 17)])
    return bryla(z_mocowaniem(s, p, rodzaj, y0, dokladny), T('adapter telefonu'))


def z_mocowaniem(s, p, rodzaj, y0, dokladny):
    if rodzaj == NA_G12:
        luz = luz_gwintu(p['LuzGwintuTel'], p['GwintTel'])
        if not dokladny:
            return s.cut(walec(GWINT_DZ/2+luz, 14, 0, y0, -36, OS_Y))
        # Gwint wycinamy w układzie, w którym oś gniazda jest pionowa, i wracamy na miejsce.
        lezacy = obrocony(s.translated(V(0, -y0, 36)), 90, OS_X)
        return obrocony(wytnij_gwint(lezacy, luz, 0, 14, walec(12, 14)), -90, OS_X).translated(V(0, y0, -36))
    if rodzaj == NA_FOTO:
        return s.cut(obrocony(gniazdo_nakretki_foto(13), -90, OS_X).translated(V(0, y0, -36)))
    return s.cut([walec(2.7, 15, x, y0-.5, -36, OS_Y) for x in (-12, 12)])


# ---------------------------------------------------------------- całość

def _z_mechanizmem(p):
    k, s = korpus(p), suwak(p)
    if p['ZaciskTel'] in (SRUBA, SCISKANA):
        return ze_sruba(k, s, p)
    return z_oczkami(k, s, p)


def _wstawki(p):
    """[(nazwa, wstawka na miejscu, ułożenie na stole)] na obu szczękach."""
    plaska = wstawka(ksztalt_wstawki(p))[1]
    return [(nazwa, na_szczece(plaska, p, znak), obrocony(plaska, 180, OS_X)) for nazwa, znak in (('Wstawka_lewa', -1), ('Wstawka_prawa', 1))]


@lru_cache(maxsize=8)
def _generuj(dane, dokladny):
    p = dict(dane)
    w, g, t, kolorowe = wymiary(p), p['GumaTel'], p['GruboscTel'], p['WstawkiTel'] == 'Tak'
    k, s = _z_mechanizmem(p)
    if kolorowe:
        gniazdo = wstawka(ksztalt_wstawki(p))[0]
        k, s = k.cut(na_szczece(gniazdo, p, -1)), s.cut(na_szczece(gniazdo, p, 1))
    # Kolejno: nazwa, materiał, bryła, pole z kolorem i ułożenie na stole, gdy jest inne niż w złożeniu.
    czesci = [('Korpus', 'MaterialTel', bryla(k, T('korpus telefonu')), KORPUS, None), ('Suwak', 'MaterialTel', bryla(s, T('suwak telefonu')), SUWAK, None)]
    for nazwa, x in (('Nakladka_lewa', w['lewy']), ('Nakladka_prawa', w['prawy']-g)):
        guma = pudlo(x, -POL+4.2, Z_TELEFONU, g, 2*POL-8.4, t-3)
        czesci.append((nazwa, 'MaterialGumyTel', guma, GUMA, obrocony(guma, 90, OS_Y)))
    if p['ZaciskTel'] == DRUKOWANE:
        xa, xb = oczka_sprezyn(p)
        for znak in (-1, 1):
            # Swobodna sprężyna jest o 2 mm krótsza niż rozstaw oczek w złożeniu, więc od razu ciągnie.
            swobodna = ramie_sprezyste(xa, xb-2, znak*28, -5, p['SprezynaTel'], znak)
            czesci.append((f'Sprezyna_{znak+2}', 'MaterialSprezynyTel', ramie_sprezyste(xa, xb, znak*28, -5, p['SprezynaTel'], znak), DETAL, swobodna))
    if p['MocowanieTel'] != BEZ_ADAPTERA:
        a = adapter(p, dokladny)
        czesci.append(('Adapter', 'MaterialTel', a, KORPUS, obrocony(a, 90, OS_X)))
    if kolorowe:
        czesci += [(nazwa, 'MaterialTel', na_miejscu, WSTAWKI, plaska) for nazwa, na_miejscu, plaska in _wstawki(p)]
    if kolorowe and p['ZaciskTel'] == SRUBA:
        galka = pokretlo(p)
        czesci.append(('Pokretlo', 'MaterialTel', obrocony(galka, 90, OS_Y).translated(V(w['x1']+.3, 0, Z_SRUBY)), DETAL, galka))
    metal, dlugosc = okucia(p)
    telefon = pudlo(-p['SzerokoscTel']/2, -p['DlugoscTel']/2, Z_TELEFONU, p['SzerokoscTel'], p['DlugoscTel'], t)
    return czesci, telefon, metal, dlugosc


def generuj_uchwyt(p, dokladny=True):
    """(części, telefon, kupne okucia, długość śruby M5)."""
    p = sprawdz(p)
    # Kolory nie zmieniają brył, więc nie wchodzą do klucza pamięci podręcznej.
    czesci, telefon, metal, dlugosc = _generuj(tuple((k, v) for k, v in p.items() if not k.startswith(('Kolor', 'Material', 'Grupowanie'))), bool(dokladny))
    return [Czesc(nazwa, p[material], b, KOLORY[p[kolor]], druk=druk) for nazwa, material, b, kolor, druk in czesci], telefon, metal, dlugosc


def plan_uchwytu(p, dokladny=True):
    p = sprawdz(p)
    elementy = [replace(c, bryla=c.na_stole) for c in generuj_uchwyt(p, dokladny)[0]]
    return stoly_czesci({'Stol': p['StolTel'], 'StolDl': p['StolDlTel'], 'OdstepDruku': 5.}, {'Grupowanie': p['GrupowanieTel']}, elementy)


def opis(p, dlugosc):
    okucie = {
        SRUBA: T("Śruba / pręt M5 ok. {0} mm, nakrętka M5 i podkładka.").format(dlugosc),
        SCISKANA: T("Pręt M5 ok. {0} mm, sprężyna ściskana na pręcie (dobór siły i długości), podkładki i kontrnakrętki.").format(dlugosc),
        ROZCIAGANE: T('4 × M3 z podkładkami i 2 sprężyny rozciągane (dobór siły i skoku).'),
        DRUKOWANE: T('4 × M3 z podkładkami; drukowane sprężyny eksperymentalne (2 mm wstępnego rozciągnięcia) – próba zmęczeniowa wymagana.')}[p['ZaciskTel']]
    return okucie+T(' Ogranicznik suwaka: M3×6 (naciąć gwint w pilocie, dopasować głębokość). Nakładki TPU mocowane cienką taśmą. Adapter: 2 × M4 z niskim łbem i nakrętkami. G 1/2: drukowana przejściówka albo metalowy nypel dwustronny. Podpory dolne są dostosowane do długości telefonu; pozostawiono szczelinę na przewód. Zabezpiecz telefon dodatkową linką.')


# ---------------------------------------------------------------- dokument

NASTAWY_TEL = dict(parametry=PARAMETRY_TELEFONU, opcje=OPCJE_TELEFONU, domyslne=DOMYSLNE_TEL, etykiety=ETYKIETY_TEL, podpowiedzi=PODPOWIEDZI_TEL)


class ModelUchwytu:
    def __init__(self, obj):
        obj.Proxy = self
        uzupelnij_wlasciwosci(obj, 'Uchwyt telefonu', **NASTAWY_TEL)
        obj.addProperty('App::PropertyLink', 'StatywReferencyjny', T('Mocowanie'), T('Statyw, na którym uchwyt ma być pokazany. Działa z mocowaniem G 1/2.'))
        obj.addProperty('App::PropertyString', 'Stan', 'Diagnostyka', T('Lista okuć i uwagi montażowe'))
        obj.setEditorMode('Stan', 1)

    def onDocumentRestored(self, obj):
        uzupelnij_wlasciwosci(obj, 'Uchwyt telefonu', **NASTAWY_TEL)

    def execute(self, obj):
        p = odczytaj_uchwyt(obj)
        czesci, _, _, dlugosc = generuj_uchwyt(p, True)
        obj.Shape = Part.Compound([c.bryla for c in czesci])
        if App.GuiUp:
            obj.ViewObject.DiffuseColor = [c.kolor for c in czesci for _ in c.bryla.Faces]
        obj.Stan = opis(p, dlugosc)
        statyw = getattr(obj, 'StatywReferencyjny', None)
        if statyw is not None and p['MocowanieTel'] == NA_G12:
            obj.Placement = polozenie_na_statywie(statyw, p)
            if str(statyw.Widok) == 'Do druku':
                obj.Stan += T(' Powróć do widoku złożenia statywu, aby ocenić mocowanie.')

    def dumps(self):
        return None

    def loads(self, state):
        pass


def odczytaj_uchwyt(obj):
    return {**{k: float(getattr(obj, k).Value) for k in PARAMETRY_TELEFONU}, **{k: str(getattr(obj, k)) for k in OPCJE_TELEFONU}}


def ustaw_uchwyt(obj, p):
    for k, v in sprawdz(p).items():
        setattr(obj, k, v)


def polozenie_na_statywie(statyw, p):
    """Uchwyt nad górną płytą statywu, z 8 mm odstępu na nypel."""
    polozenie = App.Placement(V(0, -36, statyw.Plyta.Value+p['DlugoscTel']/2+10+8), App.Rotation(OS_X, 90))
    return statyw.Placement.multiply(polozenie)
