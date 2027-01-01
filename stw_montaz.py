# SPDX-License-Identifier: MIT
"""Model montażowy elementów systemowych z kupnymi okuciami. Okucia nie trafiają do STL ani 3MF."""
import math
from dataclasses import dataclass, replace

import FreeCAD as App
import Part

import stw_system as s
import stw_telefon as t
from stw_bryly import OS_X, OS_Y, OS_Z, V, graniastoslup, obrocony, szesciokat, walec
from stw_gwinty import DNO_POD_NAKRETKA
from stw_jezyk import T
from stw_kolory import STAL
from stw_kosz import gumki_kosza
from stw_produkcja import Czesc
from stw_przegub import DNO_POKRETLA, STALOWE, na_osi, obrot_wkladki, zlacze
from stw_przejsciowka import SRUBY as SRUBY_PRZEJSCIOWKI
from stw_ramie import H_CZOPA, H_STOPY, R_CZOPA, wysokosc_osi_podstawy
from stw_system_wymiary import (BUDOWY_SYS, KOSZ, MOCOWANIA_SYS, OD_PRZEGUBU, PODSTAWA, PRZEJSCIOWKA, SRUBY_ZACISKU, TELEFON as RODZAJ_TELEFON, USTAWIENIA_TEL,
                                ZACISK as RODZAJ_ZACISK, ZESTAW_GWINT, ZESTAW_KOSZ, ZESTAW_TELEFON, ZESTAWY, sprawdz_system, ze_wstawkami)
from stw_zacisk import CZOP_STOPKI, WYS_KOSTKI, WYS_STOPKI, dlugosc_sruby_stalowej, wymiary_zacisku

TELEFON, ZACISK, PRZEGUB = 'telefon', 'zacisk', 'przegub'
GRUPY = {**dict.fromkeys(('Lapa', 'Korpus', 'Pokrywa', 'Kolo', 'SzczekaZebata', 'Plecy', 'Szczeka', 'NakladkaSzczeki'), TELEFON),
         **dict.fromkeys(('Zacisk', 'Kostka', 'Sruba', 'Stopka', 'PokretloZacisku', 'OkladzinaGorna', 'OkladzinaStopki', 'WstawkaZacisku', 'Tabliczka'), ZACISK)}
NAZWY = {'OkladzinaGorna': 'Okładzina górna TPU', 'OkladzinaStopki': 'Okładzina stopki TPU', 'Zacisk': 'Rama zacisku', 'Kostka': 'Kostka zacisku',
         'Sruba': 'Śruba zacisku', 'Stopka': 'Stopka dociskowa', 'PokretloZacisku': 'Pokrętło zacisku', 'Stopa': 'Stopa podstawy',
         'Glowica': 'Głowica podstawy', 'Wysiegnik': 'Wysięgnik', 'Lapa': 'Łapa uchwytu', 'Korpus': 'Korpus uchwytu', 'Pokrywa': 'Pokrywa uchwytu',
         'Kolo': 'Koło zębate', 'SzczekaZebata': 'Szczęka z listwą', 'Plecy': 'Plecy uchwytu', 'Szczeka': 'Szczęka ruchoma',
         'Obrecz': 'Obręcz kosza', 'Tuleja': 'Tuleja kosza', 'Pokretlo': 'Pokrętło M5', 'PokretloPrzegubu': 'Pokrętło przegubu',
         'Wkladka': 'Wkładka z zębami', 'WstawkaRamienia': 'Wstawka ramienia', 'WstawkaZacisku': 'Wstawka zacisku', 'WstawkaKosza': 'Wstawka kosza',
         'Tabliczka_tlo': 'Tło tabliczki', 'Tabliczka_napis': 'Napis tabliczki', 'Pierscien': 'Pierścień z podziałką', 'NakladkaSzczeki': 'Nakładka szczęki',
         'Przejsciowka': 'Przejściówka', 'PierscienOporowy': 'Pierścień oporowy'}


@dataclass(frozen=True)
class Element(Czesc):
    """Część albo okucie razem z podzespołem, do którego należy na rysunkach."""
    grupa: str = ''


# ---------------------------------------------------------------- uproszczone okucia

def sruba(d, dl, klucz, wysokosc):
    """Kupna śruba bez gwintu: podstawa łba na z = 0, trzon w stronę +Z."""
    return walec(d/2, dl).fuse(szesciokat(klucz, wysokosc, -wysokosc))


def nakretka(d, klucz, wysokosc):
    return szesciokat(klucz, wysokosc).cut(walec(d/2, wysokosc+2, z=-1))


def tulejka(dlugosc):
    return walec(5., dlugosc).cut(walec(2.65, dlugosc+2, z=-1))


def osadz(b, punkt, os):
    wynik = b.copy()
    wynik.Placement = App.Placement(V(), App.Rotation(V(0, 0, 1), os)).multiply(wynik.Placement)
    wynik.translate(punkt)
    return wynik


def dlugosc_m6(p):
    return max(20, 5*math.ceil((wymiary_zacisku(p)['gora']+4)/5))


# ---------------------------------------------------------------- składanie

class Zestawienie:
    """Zbiera części na swoich miejscach i okucia, które trzeba do nich dokupić."""

    def __init__(self, p, czesci):
        self.p = p
        # Pokrętła i wkładki generator zostawia luzem w początku układu; tu trafiają na śruby.
        self.luzem = {rdzen: [c for c in czesci if c.nazwa.split('_')[0] == rdzen] for rdzen in ('Pokretlo', 'PokretloPrzegubu', 'Wkladka')}
        self.czesci = [Element(c.nazwa, c.material, c.bryla, c.kolor, grupa=GRUPY.get(c.nazwa.split('_')[0], ''))
                       for c in czesci if c.nazwa.split('_')[0] not in self.luzem]
        self.okucia = []

    def kup(self, nazwa, b=None, grupa='', material='Kupne', kolor=STAL):
        self.okucia.append(Element(nazwa, material, b, kolor, grupa=grupa))

    def zaloz(self, rdzen, ustaw_bryle, grupa=PRZEGUB):
        c = self.luzem[rdzen].pop(0)
        self.czesci.append(Element(c.nazwa, c.material, ustaw_bryle(c.bryla), c.kolor, grupa=grupa))

    @property
    def zapas(self):
        return [c for lista in self.luzem.values() for c in lista]


def przeguby(p):
    """(punkt osi, obrót widełek, kierunek ich druku, obrót pióra) dla każdego przegubu; kierunek jak w `stw_przegub.wyjscie`."""
    rodzaj = p['RodzajSys']
    if rodzaj == RODZAJ_ZACISK or rodzaj == PRZEJSCIOWKA and p['DolPrzejsciowki'] != OD_PRZEGUBU:
        return []
    if rodzaj == PODSTAWA:
        return [(V(0, 0, wysokosc_osi_podstawy(p)), -90., 0., -90.)]
    if rodzaj not in ZESTAWY:
        return [(V(), 0., 90., 0.)]
    *poczatki, koniec = s.osie_ramion(p)
    wynik, obrot, gora = [], -90., 0.
    for i, punkt in enumerate(poczatki):
        kat = s.kat_ramienia(p, i)
        wynik.append((punkt, obrot, gora, kat-90))
        obrot, gora = kat-90, 90.
    return wynik+[(koniec, obrot, gora, s.kat_koncowki(p)-90)]


def skrec_lekki(z, punkt):
    for znak in (-1, 1):
        os = V(0, znak, 0)
        z.kup('Tulejka M5 Ø10×10 mm', osadz(tulejka(10.), punkt+os*7.5, os), PRZEGUB)
        z.zaloz('Pokretlo', lambda b: osadz(b, punkt+os*17.5, os))
    z.kup('Śruba M5×45', osadz(sruba(5, 45, 8, 3.5), punkt+V(0, -19.5, 0), OS_Y), PRZEGUB)
    z.kup('Nakrętka M5', osadz(nakretka(5, 8, 4), punkt+V(0, 19.5, 0), OS_Y), PRZEGUB)


def skrec_ciezki(z, punkt, obrot_widelek, gora, obrot_piora):
    zl = zlacze(z.p)
    g = STALOWE[zl.sruba]
    obrot = obrot_wkladki(obrot_widelek, gora, obrot_piora)
    for znak in (-1, 1):
        os = V(0, znak, 0)
        z.zaloz('Wkladka', lambda b: na_osi(b, zl.pioro/2+zl.grubosc_wkladki, obrot, znak).translated(punkt))
        z.zaloz('PokretloPrzegubu', lambda b: osadz(b, punkt+os*zl.y_pokretla, os))
    y = zl.y_pokretla+DNO_POKRETLA
    z.kup(f'Śruba {zl.sruba}×{zl.dlugosc_sruby} – przegub', osadz(sruba(g['d'], zl.dlugosc_sruby, g['klucz'], g['leb']), punkt+V(0, -y, 0), OS_Y), PRZEGUB)
    z.kup(f'Nakrętka {zl.sruba} – przegub', osadz(nakretka(g['d'], g['klucz'], g['nakretka']), punkt+V(0, y, 0), OS_Y), PRZEGUB)


def skrec_podstawe(z):
    zr = H_STOPY+H_CZOPA/2
    z.kup('Tulejka M5 Ø10×7 mm', osadz(tulejka(7.), V(R_CZOPA+11.2, 0, zr), OS_X))
    z.zaloz('Pokretlo', lambda b: osadz(b, V(R_CZOPA+18.2, 0, zr), OS_X), '')
    z.kup('Śruba M5×20 – blokada obrotu', osadz(sruba(5, 20, 8, 3.5), V(R_CZOPA+20.2, 0, zr), -OS_X))
    z.kup('Nakrętka M5 – blokada obrotu', osadz(nakretka(5, 8, 4), V(R_CZOPA+2.2, 0, zr), OS_X))
    mocowanie = z.p['MocowanieSys']
    if mocowanie == MOCOWANIA_SYS[0]:
        z.kup('Metalowy nypel G 1/2')
    elif mocowanie == MOCOWANIA_SYS[1]:
        z.kup('Nakrętka 1/4-20', nakretka(6.35, 11.11, 5.6).translated(V(0, 0, DNO_POD_NAKRETKA)))
    else:
        dl, gora = dlugosc_m6(z.p), wymiary_zacisku(z.p)['gora']
        z.kup(f'Śruba M6×{dl} – podstawa', sruba(6, dl, 10, 4).translated(V(0, 0, 5-gora)))
        z.kup('Nakrętka M6 – podstawa', nakretka(6, 10, 5).translated(V(0, 0, 4)))


def skrec_telefon(z, na_miejsce):
    p = z.p
    # Kieszeń na nakrętkę należy do łapy, a ta nie obraca się razem z telefonem ustawionym pionowo.
    nakretka_lapy = obrocony(nakretka(5, 8, 4), 90 if p['UstawienieTelSys'] == USTAWIENIA_TEL[1] else 0).translated(V(0, 0, -5))
    if t.przekladnia(p):
        w = t.wymiary_przekladni(p)
        dl = 20 if p['BudowaSys'] == BUDOWY_SYS[1] else 16
        z.kup(f'Śruba M5×{dl} – oś przekładni', na_miejsce(osadz(sruba(5, dl, 8, 3.5), V(0, 0, w['zt']-3.9), -OS_Z)), TELEFON)
        z.kup('Nakrętka M5 – łapa', na_miejsce(nakretka_lapy), TELEFON)
        x, y = t.pin_przekladni(p)
        wkret = walec(1.5, 8.).fuse(walec(3., 2., z=-2))
        for znak in (-1, 1):
            z.kup('Śruba M3×8 niska – ogranicznik szczęki', na_miejsce(osadz(wkret, V(znak*x, znak*y, w['zt']-2.2), -OS_Z)), TELEFON)
        z.kup('Gumka elastomerowa – docisk szczęk', na_miejsce(gumka(w)), TELEFON, 'Elastomer', (.1, .45, .65))
    else:
        w, g = t.wymiary_uchwytu(p), t.gr_plecow(p)
        x, nazwa_sruby = w['xa']+w['wa']+11, t.sruba_szczeki(p)
        z.kup(f'Śruba {nazwa_sruby} – szczęka', na_miejsce(osadz(sruba(5, int(nazwa_sruby[3:]), 8, 3.5), V(x, 0, g+6-3.6), -OS_Z)), TELEFON)
        z.zaloz('Pokretlo', lambda b: na_miejsce(osadz(b, V(x, 0, 0), -OS_Z)), TELEFON)
        z.kup('Nakrętka M5 – szczęka', na_miejsce(osadz(nakretka(5, 8, 4), V(x, 0, -2), -OS_Z)), TELEFON)
        z.kup('Śruba M5×10 – łapa', na_miejsce(osadz(sruba(5, 10, 8, 3.5), V(w['xl'], 0, g-3.6), -OS_Z)), TELEFON)
        z.kup('Nakrętka M5 – łapa', na_miejsce(nakretka_lapy.translated(V(w['xl'], 0, 0))), TELEFON)
    if not ze_wstawkami(p):
        for _ in range(2):
            z.kup('Podkładka cierna TPU/filc do szczęki', material='Elastomer')


def gumka(w):
    """Symbol rzeczywistego przebiegu gumki w rowkach szczęk; po bokach idzie na zewnątrz ścian korpusu."""
    x, y = w['wa']/2+4+w['dod']+.4, t.SZER_PLECOW/2+.4
    z = (w['zr']+w['zt'])/2
    a, b = w['hl']+.7, w['wa']/2-w['m']/2+.5

    def obrys(odstep, dol, wys):
        X, Y = x-odstep, y-odstep
        polowa = [(-X, -Y), (-b, -Y), (-a, -Y-1.2), (a, -Y-1.2), (b, -Y), (X, -Y)]
        return graniastoslup([V(u, v, dol) for u, v in polowa+[(-u, -v) for u, v in polowa]], V(0, 0, wys))
    return obrys(0, z-.5, 1.).cut(obrys(1., z-1, 2.))


def skrec_zacisk(z):
    p = z.p
    g = SRUBY_ZACISKU[p['SrubaZacisku']]
    if 'skok' not in g:
        w, dl = wymiary_zacisku(p), dlugosc_sruby_stalowej(p)
        x, koniec = w['xs']-w['xm'], w['zp']-WYS_STOPKI+CZOP_STOPKI-.2
        z.kup(f'Śruba stalowa M{g["d"]:g}×{dl}', sruba(g['d'], dl, g['klucz'], g['leb']).translated(V(x, 0, koniec-dl)), ZACISK)
        z.kup(f'Nakrętka M{g["d"]:g}', nakretka(g['d'], g['klucz'], g['nakretka']).translated(V(x, 0, w['okno']+.2+WYS_KOSTKI-g['nakretka'])), ZACISK)
    if not p['GumaBlatu']:
        for _ in range(2):
            z.kup('Podkładka ochronna blatu', material='Filc/TPU')


def model(p, dokladny=False):
    """Części na miejscach, kupne okucia, niewykorzystane drobiazgi i bryły pomocnicze (blat, telefon).

    Okucia bez bryły to materiały pomocnicze, np. pianka.
    """
    p, _ = sprawdz_system(p)
    czesci, dodatki, _ = s.generuj_system(p, dokladny)
    z = Zestawienie(p, czesci)
    rodzaj = p['RodzajSys']
    zestaw = rodzaj in ZESTAWY
    osie = przeguby(p)
    for punkt, *obroty in osie:
        if zlacze(p).ciezki:
            skrec_ciezki(z, punkt, *obroty)
        else:
            skrec_lekki(z, punkt)
    if zestaw or rodzaj == PODSTAWA:
        skrec_podstawe(z)

    def na_koniec(b):
        """Z układu elementu na koniec ostatniego ramienia zestawu."""
        return s.ustaw(b, osie[-1][0], s.kat_koncowki(p)) if zestaw else b
    if rodzaj in (ZESTAW_TELEFON, RODZAJ_TELEFON):
        skrec_telefon(z, lambda b: na_koniec(t.ustaw_plecy(b, p)))
    if rodzaj == RODZAJ_ZACISK or (zestaw and p['MocowanieSys'] == MOCOWANIA_SYS[2]):
        skrec_zacisk(z)
    if rodzaj in (ZESTAW_KOSZ, KOSZ):
        z.kup('Guma okrągła Ø2–2,5 mm, 2 pętle, oraz pianka', na_koniec(gumki_kosza(p)), material='Elastomer', kolor=(.13, .13, .14))
    if rodzaj in (ZESTAW_GWINT, PRZEJSCIOWKA) and p['GoraPrzejsciowki'] in SRUBY_PRZEJSCIOWKI:
        z.kup(f"Śruba {SRUBY_PRZEJSCIOWKI[p['GoraPrzejsciowki']][3]} z łbem sześciokątnym")
    return z.czesci, z.okucia, z.zapas, dodatki


# ---------------------------------------------------------------- widoki

def przesun(elementy, przesuniecie):
    return [replace(c, bryla=c.bryla.translated(przesuniecie(c))) for c in elementy]


def rozsun_telefon(elementy, p):
    """Rozsuwa pokrywę i okucia wzdłuż osi śruby, szczęki wzdłuż prowadnic."""
    rot = App.Rotation(OS_Y, s.kat_koncowki(p)-90) if p['RodzajSys'] == ZESTAW_TELEFON else App.Rotation()
    os = rot.multVec(V(1, 0, 0))
    szyna = rot.multVec(V(0, -1, 0) if p['UstawienieTelSys'] == USTAWIENIA_TEL[1] else V(0, 0, 1))
    czesci = {'NakladkaSzczeki_1': szyna*(-14 if t.przekladnia(p) else 14), 'NakladkaSzczeki_2': szyna*14+os*(0 if t.przekladnia(p) else 12), 'Lapa': os*-22, 'Pokrywa': os*38, 'Kolo': os*16, 'SzczekaZebata_1': szyna*-33, 'SzczekaZebata_2': szyna*33, 'Szczeka': szyna*30+os*12}
    okucia = (('ogranicznik', os*56), ('Śruba', os*65), ('Nakrętka', os*-12), ('Pokretlo', os*-12), ('Gumka', os*25))
    return przesun(elementy, lambda c: czesci.get(c.nazwa) or next((d for slowo, d in okucia if slowo in c.nazwa), V()))


def rozsun_zacisk(elementy):
    # Kostkę i jej nakrętkę wsuwa się z boku, śrubę wkręca od spodu.
    droga = (('Kostka', V(0, 65, 0)), ('Nakrętka', V(0, 65, 25)), ('Stopka', V(0, 0, 10)), ('OkladzinaStopki', V(0, 0, 18)),
             ('OkladzinaGorna', V(0, -45, -5)), ('WstawkaZacisku_1', V(0, -35, 0)), ('WstawkaZacisku_2', V(0, 35, 0)),
             ('Tabliczka_tlo', V(-40, 0, 0)), ('Tabliczka_napis', V(-28, 0, 0)), ('Sruba', V(0, 0, -36)), ('PokretloZacisku', V(0, 0, -36)), ('Śruba', V(0, 0, -36)))
    return przesun(elementy, lambda c: next((d for slowo, d in droga if c.nazwa.startswith(slowo)), V()))


def rozsun_przegub(elementy):
    """Okucia jednego przegubu rozłożone wzdłuż jego osi w kolejności zakładania."""
    y0 = sum(c.bryla.BoundBox.Center.y for c in elementy)/len(elementy)

    def droga(c):
        # Łeb i nakrętka siedzą w pokrętłach, więc muszą wyjść dalej niż one.
        if c.nazwa.startswith('Śruba'):
            return V(0, -75, 0)
        return V(0, 1.6*(c.bryla.BoundBox.Center.y-y0)+(25 if c.nazwa.startswith('Nakrętka') else 0), 0)
    return przesun(elementy, droga)


def rozsun_calosc(elementy):
    """Zestaw poglądowy; dokładne rozstrzelenia podzespołów są osobnymi rysunkami."""
    srodek = Part.Compound([c.bryla for c in elementy]).BoundBox.Center

    def droga(c):
        d = (c.bryla.BoundBox.Center-srodek)*.6
        if c.grupa == PRZEGUB:
            d.y *= 3
        return d
    return przesun(elementy, droga)


def widok(p, rozstrzelony=False, bez_pokrywy=False, dokladny=False, podzespol=None):
    p, _ = sprawdz_system(p)
    czesci, okucia, _, dodatki = model(p, dokladny)
    elementy = [c for c in czesci+okucia if c.bryla is not None]
    if bez_pokrywy:
        return [c for c in elementy if c.grupa == TELEFON and c.nazwa != 'Pokrywa' and not c.nazwa.startswith('Śruba')], dodatki
    if podzespol:
        elementy = [c for c in elementy if c.grupa == podzespol]
    if not rozstrzelony:
        return elementy, dodatki
    rozsun = {TELEFON: lambda e: rozsun_telefon(e, p), ZACISK: rozsun_zacisk}.get(podzespol, rozsun_calosc)
    return rozsun(elementy), dodatki


def okucia_przegubu(elementy, p):
    """Komplet okuć pierwszego przegubu; w pozostałych jest taki sam."""
    osie = przeguby(p)
    if not osie:
        return []
    r = zlacze(p).pokretlo
    return [c for c in elementy if c.grupa == PRZEGUB and (c.bryla.BoundBox.Center-osie[0][0]).cross(OS_Y).Length < r/2]


# ---------------------------------------------------------------- nazwy i kolejność montażu

def nazwa(c):
    """Nazwa pozycji po polsku; na ekran idzie przez `Tn`."""
    return NAZWY.get(c.nazwa) or NAZWY.get(c.nazwa.split('_')[0], c.nazwa)


def kroki_montazu(p):
    """Kolejność składania: od stołu do telefonu, na końcu opis okuć i ograniczeń."""
    rodzaj, zestaw = p['RodzajSys'], p['RodzajSys'] in ZESTAWY
    kroki = []
    if rodzaj == RODZAJ_ZACISK or (zestaw and p['MocowanieSys'] == MOCOWANIA_SYS[2]):
        kroki.append(T('Wsuń kostkę w boczne okno ramy, wkręć śrubę od dołu i załóż stopkę. Podłóż ochronę blatu. Śrubę M6 podstawy włóż od spodu górnej szczęki, a jej nakrętkę w kieszeń stopy. Przy odkręcaniu przytrzymaj kostkę i stopkę ręką: nic ich nie blokuje.'))
    if przeguby(p):
        if zlacze(p).ciezki:
            kroki.append(T('Wsuń pióro jednego członu między nogi widełek drugiego i ustaw kąt. Z obu stron włóż w okna wkładki zębami do środka, aż trafią w zęby pióra. Przełóż śrubę, załóż pokrętła i dokręć. Zanim założysz telefon albo mikrofon, obciąż zestaw czymś, czego nie szkoda.'))
        else:
            kroki.append(T('Wsuń dwa palce między trzy palce sąsiedniego członu, załóż po jednej tulejce Ø10×10 z obu stron, przełóż śrubę M5×45 i dokręć nakrętkę w pokrętle. Zanim założysz telefon albo mikrofon, obciąż zestaw czymś, czego nie szkoda.'))
    if rodzaj in (ZESTAW_TELEFON, RODZAJ_TELEFON) and t.przekladnia(p):
        kroki.append(T('Włóż obie listwy do kanału, ustaw je symetrycznie i umieść między nimi koło zębate. Nałóż pokrywę i przykręć ją do łapy. Wkręć dwie śruby M3×8 z niskim łbem, tak żeby ich końce weszły w podłużne otwory listew. Załóż gumkę w rowki szczęk: to ona zaciska, koło tylko wyrównuje ruch. Sprawdź pełny ruch bez telefonu.'))
    return kroki+s.opis_systemu(p)
