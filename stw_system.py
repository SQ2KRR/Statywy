# SPDX-License-Identifier: MIT
"""Elementy systemowe: zestawy z części, plan druku, opis i obiekt dokumentu. Jednostki: mm.

Każdy element ma wejście (w stronę statywu) i wyjście, więc wysięgniki można łączyć jeden za drugim, a na końcu założyć uchwyt
telefonu, kosz mikrofonu albo przejściówkę z gwintem. Elementy łączą się tylko w obrębie jednego rodzaju przegubu.
Nastawy są w `stw_system_wymiary`, geometria w `stw_ramie`, `stw_zacisk`, `stw_telefon`, `stw_kosz` i `stw_przejsciowka`.
"""
import math
from dataclasses import replace
from functools import lru_cache

import FreeCAD as App
import Part

from stw_bryly import V, OS_Y, obrocony
from stw_kosz import kosz_mikrofonu, sylwetka_mikrofonu, wymiary_kosza
from stw_produkcja import stoly_czesci
from stw_przegub import kat_zebow, zlacze
from stw_przejsciowka import SRUBY as SRUBY_PRZEJSCIOWKI, gniazdo_na_trzpien, przejsciowka, wierzch_przejsciowki, wysokosc_gwintu
from stw_ramie import OPIS_WSTAWEK, czesci_podstawy, czesci_przegubow, czesci_ramienia, przekroj_ramienia, wysokosc_osi_podstawy
from stw_system_wymiary import (BUDOWY_SYS, DOMYSLNE_SYS, ETYKIETY_SYS, KOSZ, MOCOWANIA_SYS, OD_PRZEGUBU, OPCJE_SYS, PARAMETRY_SYS, PODPOWIEDZI_SYS,
                                PODSTAWA, PROFILE_WYS, PROFILE_ZAC, PRZEJSCIOWKA, SRUBY_ZACISKU, TEKSTY_SYS, TELEFON, WYSIEGNIK, ZACISK, ZESTAW_GWINT,
                                ZESTAW_KOSZ, ZESTAW_TELEFON, ZESTAWY, kolory_rol, sprawdz_system, ze_wstawkami)
from stw_telefon import przekladnia, sruba_szczeki, telefon, uchwyt_telefonu, wymiary_uchwytu
from stw_wlasciwosci import uzupelnij_wlasciwosci
from stw_zacisk import WYS_STOPKI, dlugosc_sruby_stalowej, wymiary_zacisku, zacisk_stolowy
from stw_jezyk import T, przecinek

KOLOR_TELEFONU = (.16, .19, .23)


# ---------------------------------------------------------------- zestawy

def ustaw(s, punkt, kat):
    """Ustawia element wejściem w punkcie, kierunkiem odchylonym o `kat` stopni od pionu w stronę +X."""
    t = obrocony(s, kat-90, OS_Y)
    t.translate(punkt)
    return t


# Kąty ramion w podglądzie zestawu: pierwsze prawie pionowo, kolejne coraz bardziej w bok.
KATY_PODGLADU = (15., 70., 30., 80.)


def kat_podgladu(p, kat):
    """Ciężki przegub ma zęby, więc w podglądzie ustawiamy go tylko tam, gdzie zęby na siebie trafiają."""
    return kat_zebow(kat) if zlacze(p).ciezki else kat


def kat_ramienia(p, i):
    return kat_podgladu(p, KATY_PODGLADU[i])


def kat_koncowki(p):
    if p['RodzajSys'] in (ZESTAW_KOSZ, ZESTAW_GWINT):
        return 0.
    # Wprost na podstawie uchwyt da się odchylić tylko częściowo, bo tarcza łapy oprze się o głowicę.
    return kat_podgladu(p, 90. if int(p['LiczbaWys']) else 45.)


def koncowka(p):
    """Części elementu na końcu ramienia i bryły do podglądu, w układzie elementu."""
    rodzaj = p['RodzajSys']
    if rodzaj in (ZESTAW_TELEFON, TELEFON):
        return uchwyt_telefonu(p), [(telefon(p), KOLOR_TELEFONU)]
    if rodzaj in (ZESTAW_KOSZ, KOSZ):
        w = wymiary_kosza(p)
        return kosz_mikrofonu(p), mikrofon_do_podgladu(w['D'], w['x0']-2.5, w['zo']) if rodzaj == ZESTAW_KOSZ else []
    if rodzaj == ZESTAW_GWINT and p['GoraPrzejsciowki'] not in SRUBY_PRZEJSCIOWKI:
        return przejsciowka({**p, 'DolPrzejsciowki': OD_PRZEGUBU}), mikrofon_do_podgladu(46., wysokosc_gwintu(p), 0., gniazdo_na_trzpien(p))
    return przejsciowka({**p, 'DolPrzejsciowki': OD_PRZEGUBU} if rodzaj == ZESTAW_GWINT else p), []


def mikrofon_do_podgladu(srednica, x, z, gniazdo=None):
    """Sylwetka mikrofonu stojącego na elemencie: dno na x, oś na wysokości z."""
    return [(obrocony(s, 90, OS_Y).translated(V(x, 0, z)), kolor) for s, kolor in sylwetka_mikrofonu(srednica, gniazdo)]


def _ramiona(p):
    """Ramiona zestawu, jedno za drugim."""
    czesci = []
    for i, punkt in enumerate(osie_ramion(p)[:-1]):
        czesci += [c.przeniesiona(ustaw(c.bryla, punkt, kat_ramienia(p, i))) for c in czesci_ramienia(p, i+1)]
    return czesci


def osie_ramion(p):
    """Punkty kolejnych przegubów zestawu; w ostatnim zaczyna się końcówka."""
    punkty = [V(0, 0, wysokosc_osi_podstawy(p))]
    for i in range(int(p['LiczbaWys'])):
        a = math.radians(kat_ramienia(p, i))
        punkty.append(punkty[-1]+V(math.sin(a), 0, math.cos(a))*p['DlugoscWys'])
    return punkty


def miejsce_na_gwincie(p):
    """Położenie kołnierza, o który opiera się nakręcony sprzęt, z osią gwintu w Z; None, gdy element nie ma gwintu."""
    p, _ = sprawdz_system(p)
    if p['RodzajSys'] == PRZEJSCIOWKA and p['DolPrzejsciowki'] != OD_PRZEGUBU:
        return App.Placement(V(0, 0, wierzch_przejsciowki(p)), App.Rotation())
    if p['RodzajSys'] == PRZEJSCIOWKA:
        return App.Placement(V(wysokosc_gwintu(p), 0, 0), App.Rotation(OS_Y, 90))
    if p['RodzajSys'] == ZESTAW_GWINT:
        return App.Placement(osie_ramion(p)[-1]+V(0, 0, wysokosc_gwintu(p)), App.Rotation())
    return None


def _zestaw(p, dokladny):
    ramiona, punkt, kat = _ramiona(p), osie_ramion(p)[-1], kat_koncowki(p)
    na_koncu, dodatki = koncowka(p)
    # Oprócz przegubów jedno pokrętło na śrubę podstawy i jedno na szczękę telefonu.
    inne = 1+(p['RodzajSys'] == ZESTAW_TELEFON and not przekladnia(p))
    czesci = czesci_podstawy(p, dokladny)+ramiona+[c.przeniesiona(ustaw(c.bryla, punkt, kat)) for c in na_koncu]
    czesci += czesci_przegubow(p, int(p['LiczbaWys'])+1, inne)
    dodatki = [(ustaw(b, punkt, kat), kolor) for b, kolor in dodatki]
    if p['MocowanieSys'] != MOCOWANIA_SYS[2]:
        return czesci, dodatki
    zacisk, blat = zacisk_stolowy(p, dokladny)
    return zacisk+czesci, dodatki+blat


@lru_cache(maxsize=8)
def _generuj(dane, dokladny):
    p = dict(dane)
    rodzaj = p['RodzajSys']
    if rodzaj in ZESTAWY:
        return _zestaw(p, dokladny)
    if rodzaj == ZACISK:
        return zacisk_stolowy(p, dokladny)
    if rodzaj == PODSTAWA:
        return czesci_podstawy(p, dokladny)+czesci_przegubow(p, 1, 1), []
    if rodzaj == WYSIEGNIK:
        return czesci_ramienia(p)+czesci_przegubow(p, 1), []
    czesci, dodatki = koncowka(p)
    if rodzaj == PRZEJSCIOWKA and p['DolPrzejsciowki'] != OD_PRZEGUBU:
        return czesci, dodatki
    return czesci+czesci_przegubow(p, 1, int(rodzaj == TELEFON and not przekladnia(p))), dodatki


def generuj_system(p, dokladny=True):
    """Części w położeniu złożonym (pokrętła leżą luzem w początku układu) i bryły pomocnicze do podglądu."""
    p, uwagi = sprawdz_system(p)
    # Kolory nie zmieniają brył, więc nie wchodzą do klucza pamięci podręcznej.
    klucz = tuple((k, v) for k, v in p.items() if not k.startswith('Kolor'))
    czesci, dodatki = _generuj(klucz, bool(dokladny))
    kolory = kolory_rol(p)
    return [replace(c, kolor=kolory[c.kolor]) for c in czesci], dodatki, uwagi


def plan_systemu(p):
    p, _ = sprawdz_system(p)
    elementy = [replace(c, bryla=c.na_stole) for c in generuj_system(p, True)[0]]
    return stoly_czesci({'Stol': p['StolSys'], 'StolDl': p['StolDlSys'], 'OdstepDruku': 5.}, {'Grupowanie': p['GrupowanieSys']}, elementy)


# ---------------------------------------------------------------- opis

def opis_przegubow(p, ile):
    z = zlacze(p)
    if z.ciezki:
        return T("Przeguby: {0} × śruba {1}×{2} z nakrętką, dwie drukowane wkładki z zębami i dwa pokrętła. Zęby blokują ramię co 18°, a po przełożeniu wkładek w oknach co 6°. Żeby zmienić kąt, odkręć pokrętło o trzy obroty; nie obracaj ramienia na dociśniętych zębach.").format(ile, z.sruba, z.dlugosc_sruby)
    return T("Złącza: {0} × śruba M5×45 z nakrętką, dwiema tulejkami dystansowymi Ø10×10 mm (otwór Ø5,3) i dwoma pokrętłami. Palce 3 mm, otwór 5 mm, promień 7,5 mm.").format(ile)


def opis_podstawy(p):
    mocowanie = {MOCOWANIA_SYS[0]: T('do statywu metalowy nypel G 1/2.'), MOCOWANIA_SYS[1]: T('nakrętka 1/4-20 wsuwana z boku stopy.'),
                 MOCOWANIA_SYS[2]: T('do zacisku śruba M6×{0} od spodu górnego ramienia i nakrętka M6 wsuwana z boku stopy.')}[p['MocowanieSys']]
    if p['MocowanieSys'] == MOCOWANIA_SYS[2]:
        mocowanie = mocowanie.format(max(20, 5*math.ceil((wymiary_zacisku(p)['gora']+4)/5)))
    return T('Podstawa: śruba M5×20 z tulejką dystansową Ø10×7 mm i nakrętką wsuwaną od spodu głowicy dociska czop; ')+mocowanie


def opis_sruby_zacisku(p):
    g = SRUBY_ZACISKU[p['SrubaZacisku']]
    if 'skok' not in g:
        return (T("śruba stalowa M{0:g}×{1} z łbem sześciokątnym i nakrętka M{2:g}; drukowane są pokrętło na łeb, kostka z gniazdem nakrętki i stopka.").format(g['d'], dlugosc_sruby_stalowej(p), g['d']))
    w = wymiary_zacisku(p)
    sruba = T("śruba drukowana w całości, gwint Ø{0:g} × {1} mm, długość gwintu {2:g} mm.").format(g['d'], przecinek(f"{g['skok']:g}"), w['Lg'])
    if w['L'] > w['Lg']:
        sruba += T(" Trzon przy główce jest gładki na {0:g} mm, więc najcieńszy blat to ok. {1:g} mm.").format(w['L']-w['Lg'], w['L']-w['Lg']+WYS_STOPKI)
    return sruba


def opis_zacisku(p):
    w = wymiary_zacisku(p)
    ochrona = (T(' Przyklej wydrukowane okładziny TPU do szczęki i stopki. Dokręcaj z wyczuciem.') if p['GumaBlatu'] else
               T(' Pod górne ramię i stopkę podłóż filc. Siły docisku nikt nie mierzył: dokręcaj z wyczuciem.'))
    return [T("Zacisk: blat do {0:g} mm, głębokość {1:g} mm; ").format(p['GruboscBlatu'], p['GlebokoscZacisku'])+opis_sruby_zacisku(p)+ochrona,
            T('Rama zacisku: {0}, szerokość {1:g}, szczęka górna {2:g}, grzbiet {3:g} mm.').format(T(w['profil']), w['szer'], w['gora'], w['grzbiet'])]


def opis_telefonu(p):
    w = wymiary_uchwytu(p)
    miekkie = T('W kliny szczęk wklej wydrukowane nakładki z TPU.') if ze_wstawkami(p) else T('Szczęki są gołe: podklej je pianką lub filcem.')
    if przekladnia(p):
        sruba = 'M5×20' if p['BudowaSys'] == BUDOWY_SYS[1] else 'M5×16'
        return T("Uchwyt z przekładnią: telefon {0:g}–{1:g} mm. Jedna śruba {2} z łbem sześciokątnym przechodzi przez pokrywę, koło zębate i korpus do nakrętki w łapie. Obie szczęki to ta sama część; włóż je tak, żeby były jednakowo wysunięte. Wkręć dwa wkręty M3×8 z niskim łbem do pokrywy; końce śrub wchodzą w podłużne otwory listew i ograniczają skrajny ruch. Ściska je gumka recepturka założona w rowki dookoła obu szczęk. Siły chwytu nikt nie mierzył.").format(w['W']-12, w['W']+6, sruba)+' '+miekkie
    return T("Uchwyt: telefon {0:g}–{1:g} mm; szczęka na śrubie {2} z pokrętłem pod płytą, łapa na śrubie M5×10 i nakrętce.").format(w['W']-12, w['W']+6, sruba_szczeki(p))+' '+miekkie


def opis_przejsciowki(p):
    sruba = p['GoraPrzejsciowki'] in SRUBY_PRZEJSCIOWKI
    gora = (T('Śrubę {0} z łbem sześciokątnym wsuń z boku w szczelinę i nakręć na nią sprzęt aż do oporu.').format(SRUBY_PRZEJSCIOWKI[p['GoraPrzejsciowki']][3]) if sruba else
            T('Gwint drukuj warstwą 0,12–0,16 mm; gdy idzie za ciężko, zmień luz gwintu. Przewód mieści się w środku trzpienia.'))
    if not sruba:
        gora += ' '+T('Pod ciężki albo drogi mikrofon weź przejściówkę metalową: wytrzymałości drukowanego gwintu nikt nie mierzył.')
    if p['PodwyzszeniePrz'] >= 30:
        gora += ' '+T('Wysoka szyjka stoi w druku na wąskim końcu gwintu, więc dodaj w slicerze obrzeże (brim).')
    if p['RodzajSys'] == PRZEJSCIOWKA and p['DolPrzejsciowki'] != OD_PRZEGUBU:
        return T('Przejściówka: nałóż pierścień oporowy na stożek i wkręć ją w gniazdo G 1/2 statywu. ')+gora
    return T('Przejściówka na przegub: dno sprzętu opiera się {0:g} mm od osi przegubu. ').format(wysokosc_gwintu(p))+gora


def opis_systemu(p):
    """Lista okuć i uwagi montażowe, od przegubów po ograniczenia."""
    p, uwagi = sprawdz_system(p)
    rodzaj, n = p['RodzajSys'], int(p['LiczbaWys'])
    zestaw = rodzaj in ZESTAWY
    od_statywu = rodzaj == PRZEJSCIOWKA and p['DolPrzejsciowki'] != OD_PRZEGUBU
    wiersze = []
    if rodzaj != ZACISK and not od_statywu:
        wiersze.append(opis_przegubow(p, n+1 if zestaw else 1))
    if zestaw or rodzaj == PODSTAWA:
        wiersze.append(opis_podstawy(p))
    if rodzaj in (ZESTAW_TELEFON, TELEFON):
        wiersze.append(opis_telefonu(p))
    if rodzaj in (ZESTAW_KOSZ, KOSZ):
        wiersze.append(T('Kosz: gumka okrągła 2–2,5 mm przeplatana między nacięciami obręczy i tulei, osobno u góry i u dołu. '
                         'Mikrofon stoi na progu tulei; owiń go paskiem pianki.'))
    if rodzaj in (ZESTAW_GWINT, PRZEJSCIOWKA):
        wiersze.append(opis_przejsciowki(p))
    if rodzaj == WYSIEGNIK or zestaw and n:
        profil, szer, wys = przekroj_ramienia(p)
        wiersze.append(T('Wysięgnik: {0}, przekrój {1:g} × {2:g} mm.').format(T(profil), szer, wys))
    if rodzaj == ZACISK or zestaw and p['MocowanieSys'] == MOCOWANIA_SYS[2]:
        wiersze += opis_zacisku(p)
    if ze_wstawkami(p) and rodzaj != PRZEJSCIOWKA:
        wiersze.append(OPIS_WSTAWEK)
    if zestaw and n:
        wiersze.append(T("Wysięg {0} × {1:g} mm. Nośności nikt nie mierzył: zacznij od krótkiego ramienia i lekkiego ładunku. Ładunek wysunięty w bok poza stopki przewróci statyw, więc do długich ramion bierz wariant z dużymi stopkami.").format(n, p['DlugoscWys']))
    return wiersze+([T('Program dopasował: ')+', '.join(uwagi)] if uwagi else [])


# ---------------------------------------------------------------- dokument

NASTAWY_SYS = dict(parametry=PARAMETRY_SYS, opcje=OPCJE_SYS, domyslne=DOMYSLNE_SYS, etykiety=ETYKIETY_SYS, podpowiedzi=PODPOWIEDZI_SYS,
                   teksty=TEKSTY_SYS, calkowite=('LiczbaWys',))


def zachowaj_dawne_przekroje(obj):
    """Projekt sprzed 3.1 zostaje przy swoich wymiarach: ktoś mógł już wydrukować połowę części.

    Do 3.0 ramię miało zawsze 15 × 15 mm, a rama zacisku 34 mm szerokości, 12 mm u góry i 14 mm w grzbiecie.
    """
    wzmocniona = str(obj.BudowaSys) == BUDOWY_SYS[1]
    dawne = {'SzerRamienia': 15., 'WysRamienia': 15., 'ZebroBelki': 4.5, 'SzerZacisku': 34., 'GrGoryZacisku': 12., 'GrGrzbietuZacisku': 14.,
             'ProfilWys': PROFILE_WYS[4 if wzmocniona else 2], 'ProfilZac': PROFILE_ZAC[2]}
    for k, v in dawne.items():
        setattr(obj, k, v)


class ModelSystemu:
    def __init__(self, obj):
        obj.Proxy = self
        uzupelnij_wlasciwosci(obj, T('Elementy systemowe'), **NASTAWY_SYS)
        obj.addProperty('App::PropertyString', 'Stan', 'Diagnostyka', T('Lista okuć i uwagi montażowe'))
        obj.setEditorMode('Stan', 1)

    def onDocumentRestored(self, obj):
        sprzed_3_1 = not hasattr(obj, 'ProfilWys')
        uzupelnij_wlasciwosci(obj, T('Elementy systemowe'), **NASTAWY_SYS)
        if sprzed_3_1:
            zachowaj_dawne_przekroje(obj)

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
            **{k: str(getattr(obj, k)) for k in [*OPCJE_SYS, *TEKSTY_SYS]}}


def ustaw_system(obj, p):
    for k, v in sprawdz_system(p)[0].items():
        setattr(obj, k, int(v) if k == 'LiczbaWys' else v)
