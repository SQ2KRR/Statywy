# SPDX-License-Identifier: MIT
"""Nastawy elementów systemowych: rodzaje, wymiary, opcje, kolory i sprawdzanie wartości. Jednostki: mm."""
import math

from stw_kolory import KOLORY, tlo_tabliczki
from stw_napisy_znaki import bez_nieznanych
from stw_przegub import STALOWE, ZLACZA, zlacze
from statywy_wymiary import LUZY_GWINTU, MATERIALY, OPCJE, OPIS_LUZU_GWINTU
from stw_jezyk import T

RODZAJE = ['Zestaw z uchwytem telefonu', 'Zestaw z koszem mikrofonu', 'Podstawa obrotowa', 'Wysięgnik',
           'Uchwyt telefonu', 'Kosz mikrofonu', 'Zacisk stołowy', 'Przejściówka do gwintu', 'Zestaw z przejściówką']
ZESTAW_TELEFON, ZESTAW_KOSZ, PODSTAWA, WYSIEGNIK, TELEFON, KOSZ, ZACISK, PRZEJSCIOWKA, ZESTAW_GWINT = RODZAJE
ZESTAWY = (ZESTAW_TELEFON, ZESTAW_KOSZ, ZESTAW_GWINT)
MOCOWANIA_SYS = ['G 1/2 – łącznik metalowy', '1/4-20 – nakrętka metalowa', 'Zacisk stołowy – śruba M6']
# Śruba dociskowa zacisku: (średnica, skok, głębokość zarysu, płaski wierzchołek, kąt zbocza od promienia) albo śruba stalowa.
# Gwint „trapezowy do druku” ma zbocza 45° zamiast 15° z normy, bo śruba drukuje się na stojąco i strome zbocze by wisiało.
SRUBY_ZACISKU = {'Drukowana trapezowa 16×4': dict(d=16., skok=4., h=1.4, wierzch=.7, zbocze=45.),
                 'Drukowana M12×1,75': dict(d=12., skok=1.75, h=1.07, wierzch=.22, zbocze=30.),
                 'Stalowa M8': STALOWE['M8'], 'Stalowa M6': STALOWE['M6']}
USTAWIENIA_TEL = ['Poziomo', 'Pionowo']
MECHANIZMY_TEL = ['Śruba w szczelinie', 'Przekładnia zębata i gumka']
BUDOWY_SYS = ['Zwykła', 'Wzmocniona – terenowa', 'Filigranowa']
PROFILE_WYS = ['Automatyczny', 'Pełny', 'Rombowy', 'Okrągłe otwory', 'Żebrowany Mech', 'Dwa żebra – Mech']
PROFILE_ZAC = ['Automatyczny', 'Filigranowy', 'Warsztatowy', 'Terenowy Mech']
STYLE_KOSZA = ['Pełna obręcz', 'Ażurowa klatka']
OD_PRZEGUBU, OD_STATYWU = DOLY_PRZEJSCIOWKI = ['Przegub wysięgnika', 'Statyw – gwint G 1/2']
GORY_PRZEJSCIOWKI = ['Gwint G 1/2 – mikrofony i anteny', 'Gwint 5/8"-27 – uchwyty mikrofonów', 'Śruba 3/8"-16 – statywy studyjne', 'Śruba 1/4"-20 – sprzęt foto']
# Klucz: (wartość, najmniej, najwięcej, opis, podpowiedź)
PARAMETRY_SYS = {
    'ZebroBelki': (5., 2., 10., T('Wysokość żeber ramienia'), T('Żebra zwężają się przy nasadach przegubów.')),
    # Od 14 mm żebro zahacza o pokrętło obracanej głowicy.
    'ZebroRamy': (9., 3., 13., T('Wysokość żeber zacisku'), T('Dwa żebra po bokach podstawy obrotowej. Powyżej 13 mm zahaczałyby o pokrętło głowicy.')),
    'GumaBlatu': (0., 0., 4., T('Okładziny TPU na blat'), T('Grubość każdej z dwóch naklejanych okładzin. 0 wyłącza druk TPU.')),
    'SzerRamienia': (0., 0., 30., T('Szerokość ramienia'), T('0 = automatycznie, zależnie od budowy i przegubów; najmniej 15 mm.')),
    'WysRamienia': (0., 0., 35., T('Wysokość ramienia'), T('0 = automatycznie, zależnie od budowy i przegubów; najmniej 15 mm.')),
    'SzerZacisku': (0., 0., 80., T('Szerokość zacisku'), T('0 = z profilu; minimum 34 mm.')),
    'GrGoryZacisku': (0., 0., 35., T('Grubość górnej szczęki'), T('0 = z profilu; minimum 12 mm.')),
    'GrGrzbietuZacisku': (0., 0., 35., T('Grubość grzbietu zacisku'), T('0 = z profilu; minimum 12 mm.')),
    'DlugoscWys': (120., 30., 220., T('Długość wysięgnika'), T('Odległość między osiami złączy na końcach. Dłuższe ramię mocniej ugina się pod ciężarem.')),
    'LiczbaWys': (2., 0., 4., T('Liczba wysięgników'), T('Ile jednakowych wysięgników ma zestaw. Zero łączy uchwyt wprost z podstawą.')),
    'SzerokoscTelSys': (76., 55., 110., T('Szerokość telefonu z etui'), T('Zmierz telefon razem z etui. Szczęka przesuwa się 12 mm w dół i 6 mm w górę od tej wartości.')),
    'GruboscTelSys': (11., 6., 18., T('Grubość telefonu z etui'), T('Od grubości zależy rozwarcie klinowych szczęk.')),
    'SrednicaMikSys': (46., 20., 80., T('Średnica mikrofonu'), T('Średnica korpusu mikrofonu, który ma stać w koszu. Tuleja jest o 1,2 mm luźniejsza na piankę.')),
    'WysokoscKosza': (40., 25., 80., T('Wysokość kosza'), T('Wysokość zewnętrznej obręczy. Tuleja na mikrofon jest o 10 mm dłuższa.')),
    'PodwyzszeniePrz': (0., 0., 120., T('Podwyższenie przejściówki'), T('O ile wyżej ma stać sprzęt. Mikrofon w koszyku antywibracyjnym potrzebuje na statywie około 40 mm, żeby koszyk nie opierał się o płytę i nogi.')),
    'GwintSys': (.2, 0., .6, T('Luz promieniowy gwintu'), T('Działa przy wyborze „Własny” w polu „Luz gwintu”. Dotyczy gwintu G 1/2 w stopie podstawy.')),
    'GruboscBlatu': (40., 10., 80., T('Największa grubość blatu'), T('Zacisk obejmie blat do tej grubości. Większy zakres to dłuższa śruba i wyższa rama.')),
    'GlebokoscZacisku': (55., 45., 100., T('Głębokość zacisku'), T('Jak daleko ramiona sięgają od krawędzi blatu. Głębszy trzyma pewniej, ale mocniej się odgina.')),
    'LuzSys': (.15, .05, .4, T('Luz złączy'), T('Luz na stronę między palcami złącza i w gnieździe podstawy. Zwiększ, jeśli części wchodzą za ciasno.')),
    'StolSys': (220., 100., 500., T('Szerokość stołu'), T('Szerokość pola druku do rozmieszczenia części.')),
    'StolDlSys': (220., 100., 500., T('Długość stołu'), T('Długość pola druku do rozmieszczenia części.')),
}
OPCJE_SYS = {'RodzajSys': RODZAJE, 'BudowaSys': BUDOWY_SYS, 'ZlaczeSys': list(ZLACZA), 'ChwytSys': ['Ramiona', 'Molet rombowy'], 'ProfilWys': PROFILE_WYS,
             'ProfilZac': PROFILE_ZAC, 'MechanizmTelSys': MECHANIZMY_TEL, 'StylKosza': STYLE_KOSZA, 'DolPrzejsciowki': DOLY_PRZEJSCIOWKI,
             'GoraPrzejsciowki': GORY_PRZEJSCIOWKI, 'MocowanieSys': MOCOWANIA_SYS, 'SrubaZacisku': list(SRUBY_ZACISKU), 'LuzGwintuSys': list(LUZY_GWINTU),
             'UstawienieTelSys': USTAWIENIA_TEL, 'WstawkiSys': ['Nie', 'Tak'],
             'KolorSys': list(KOLORY), 'KolorRuchomychSys': list(KOLORY), 'KolorPokretelSys': list(KOLORY), 'KolorWstawekSys': list(KOLORY), 'KolorGumySys': list(KOLORY),
             'MaterialSys': MATERIALY, 'MaterialPokretelSys': MATERIALY, 'GrupowanieSys': OPCJE['Grupowanie']}
TEKSTY_SYS = {'NapisSys': ('SQ2KRR', T('Napis na tabliczce'), T('Znak wywoławczy, nazwa albo inicjały; do dziesięciu znaków. Tabliczka jest na grzbiecie zacisku.'))}
ETYKIETY_SYS = {'RodzajSys': T('Co zbudować'), 'BudowaSys': T('Budowa'), 'ZlaczeSys': T('Przeguby'), 'ChwytSys': T('Chwyt pokręteł'),
                'ProfilWys': T('Konstrukcja wysięgnika'), 'ProfilZac': T('Konstrukcja zacisku'), 'MechanizmTelSys': T('Mechanizm uchwytu'),
                'StylKosza': T('Wygląd kosza'), 'DolPrzejsciowki': T('Przejściówka od strony'), 'GoraPrzejsciowki': T('Przejściówka na'),
                'MocowanieSys': T('Mocowanie podstawy'), 'SrubaZacisku': T('Śruba zacisku'), 'LuzGwintuSys': T('Luz gwintu'),
                'UstawienieTelSys': T('Ustawienie telefonu'), 'WstawkiSys': T('Kolorowe wstawki'),
                'KolorSys': T('Kolor elementów'), 'KolorRuchomychSys': T('Kolor części ruchomych'), 'KolorPokretelSys': T('Kolor pokręteł'),
                'KolorWstawekSys': T('Kolor wstawek'), 'KolorGumySys': T('Kolor gumy'),
                'MaterialSys': T('Materiał elementów'), 'MaterialPokretelSys': T('Materiał pokręteł'), 'GrupowanieSys': T('Grupowanie druku'),
                **{k: v[1] for k, v in TEKSTY_SYS.items()}}
PODPOWIEDZI_SYS = {
    'ZlaczeSys': T('Lekkie trzymają kąt tarciem palców. Mocne i bardzo mocne mają zęby, które blokują ramię co 18° (co 6° po przełożeniu wkładek). Wszystkie elementy zestawu muszą mieć ten sam rodzaj przegubu.'),
    'ChwytSys': T('Wypukły molet krzyżowy na pokrętłach przegubów i głowicy.'),
    'ProfilWys': T('Pełny, rombowy, okrągłe otwory lub żebrowany Mech. Przeguby wybiera się osobno.'),
    'ProfilZac': T('Filigranowy, warsztatowy albo terenowy: zmienia przekroje nośne, nie tylko wygląd.'),
    **{k: v[4] for k, v in PARAMETRY_SYS.items()}, **{k: v[2] for k, v in TEKSTY_SYS.items()},
    'RodzajSys': T('Zestaw daje wszystkie części od podstawy do uchwytu i pokazuje je złożone. Pojedynczy element przydaje się do rozbudowy.'),
    'MocowanieSys': T('Zacisk stołowy trzyma się krawędzi blatu jak imadło. G 1/2 wkręca się w statyw przez metalowy nypel, 1/4-20 pasuje do statywów foto.'),
    'SrubaZacisku': T('Drukowana w całości (trapezowa albo M12) razem z gwintowaną kostką, albo zwykła stalowa M6 lub M8, do której drukujesz pokrętło, kostkę na nakrętkę i stopkę. Kostki są wymienne, rama zostaje ta sama.'),
    'LuzGwintuSys': OPIS_LUZU_GWINTU+T(' W drukowanym gwincie zacisku dochodzi do tego 0,1 mm, bo obie części są z druku.'),
    'UstawienieTelSys': T('Poziomo albo pionowo. Zmienia się je po poluzowaniu śruby pod telefonem.'),
    'MaterialSys': T('Materiał podstawy, wysięgników, uchwytu i kosza.'),
    'MaterialPokretelSys': T('Materiał drukowanych pokręteł.'),
    'GrupowanieSys': T('Jak rozdzielić części na stoły i pliki 3MF. „Według koloru” daje osobną planszę na każdy kolor filamentu.'),
    'BudowaSys': T('Wzmocniona ma grubsze płyty, żebra i pełne wysięgniki z grzbietem; filigranowa jest cieńsza i ażurowa. Elementy różnej budowy pasują do siebie, jeśli mają ten sam rodzaj przegubów.'),
    'MechanizmTelSys': T('Śruba w szczelinie: jedną szczękę przesuwa się i dokręca pokrętłem. Przekładnia: obie szczęki rozsuwają się równo dzięki kołu zębatemu i dwóm listwom, a ściska je gumka recepturka.'),
    'KolorSys': T('Kolor podstawy, zacisku, pleców i korpusu uchwytu. Od koloru zależy podział na plansze przy grupowaniu według koloru.'),
    'KolorRuchomychSys': T('Kolor wysięgników, szczęk, pokrywy, koła zębatego i stopki zacisku.'),
    'KolorPokretelSys': T('Kolor pokręteł, pierścieni i napisu na tabliczce.'),
    'KolorWstawekSys': T('Kolor listew w ramionach i zacisku oraz tła tabliczki.'),
    'KolorGumySys': T('Kolor miękkich nakładek i okładzin z TPU.'),
    'WstawkiSys': T('Listwy w ramionach, wstawki i tabliczka na zacisku, pierścień z podziałką na podstawie i nakładki szczęk. Każda jest osobną częścią w jednym kolorze: drukuje się na płasko i wkleja w gotowe gniazdo.'),
    'StylKosza': T('Klatka jest lżejsza i ma duże okna, pełna obręcz sztywniejsza. Gumki i tuleja są takie same.'),
    'DolPrzejsciowki': T('Co ma być pod przejściówką: przegub ramienia albo gniazdo G 1/2 statywu.'),
    'GoraPrzejsciowki': T('Co ma się na nią nakręcić. Gwinty G 1/2 i 5/8 cala są drukowane; śrubę 3/8 albo 1/4 cala wsuwa się z boku, bo tak cienki plastik by pękł.'),
}
DOMYSLNE_SYS = {**{k: v[0] for k, v in PARAMETRY_SYS.items()}, **{k: v[0] for k, v in OPCJE_SYS.items()}, **{k: v[0] for k, v in TEKSTY_SYS.items()},
                'MaterialPokretelSys': 'PLA', 'MocowanieSys': MOCOWANIA_SYS[2], 'KolorSys': 'Czarny', 'KolorRuchomychSys': 'Jasnoszary',
                'KolorPokretelSys': 'Pomarańczowy', 'KolorWstawekSys': 'Pomarańczowy', 'KolorGumySys': 'Czarny'}
# Rola w zestawie kolorów → pola; ta sama mapa jest w każdym rodzaju projektu.
KOLORY_ROL_SYS = {'korpus': ('KolorSys',), 'ruchome': ('KolorRuchomychSys',), 'akcent': ('KolorPokretelSys',), 'wstawki': ('KolorWstawekSys',), 'guma': ('KolorGumySys',)}
KORPUS, RUCHOME, AKCENT, WSTAWKI, TLO, GUMA = 'korpus', 'ruchome', 'akcent', 'wstawki', 'tlo', 'guma'

# Które pola dotyczą którego wyboru; okno pokazuje tylko potrzebne.
POLA_WSPOLNE = {'WstawkiSys', 'KolorSys', 'KolorRuchomychSys', 'KolorPokretelSys', 'KolorWstawekSys', 'KolorGumySys', 'GrupowanieSys'}
POLA_ZACISKU = {'GumaBlatu', 'ZebroRamy', 'SrubaZacisku', 'GruboscBlatu', 'GlebokoscZacisku', 'ProfilZac', 'SzerZacisku', 'GrGoryZacisku', 'GrGrzbietuZacisku', 'NapisSys'}
POLA_PRZEGUBU = {'ZlaczeSys', 'ChwytSys'}
POLA_WYS = {'ZebroBelki', 'ProfilWys', 'SzerRamienia', 'WysRamienia'}
POLA_RAMION = {'DlugoscWys', 'LiczbaWys', 'MocowanieSys', 'BudowaSys'} | POLA_ZACISKU | POLA_WYS | POLA_PRZEGUBU
POLA_TELEFONU = {'SzerokoscTelSys', 'GruboscTelSys', 'UstawienieTelSys', 'MechanizmTelSys'}
POLA_KOSZA = {'SrednicaMikSys', 'WysokoscKosza', 'StylKosza'}
POLA_RODZAJU = {
    ZESTAW_TELEFON: POLA_RAMION | POLA_TELEFONU,
    ZESTAW_KOSZ: POLA_RAMION | POLA_KOSZA,
    ZESTAW_GWINT: POLA_RAMION | {'GoraPrzejsciowki', 'PodwyzszeniePrz'},
    PODSTAWA: {'MocowanieSys'} | POLA_PRZEGUBU,
    ZACISK: POLA_ZACISKU,
    WYSIEGNIK: {'DlugoscWys', 'BudowaSys'} | POLA_WYS | POLA_PRZEGUBU,
    TELEFON: POLA_TELEFONU | {'BudowaSys'} | POLA_PRZEGUBU,
    KOSZ: POLA_KOSZA | POLA_PRZEGUBU,
    PRZEJSCIOWKA: {'DolPrzejsciowki', 'GoraPrzejsciowki', 'PodwyzszeniePrz'} | POLA_PRZEGUBU,
}


def ze_wstawkami(p):
    return p.get('WstawkiSys') == 'Tak'


def kolory_rol(p):
    """{rola części: kolor}; części powstają z nazwą roli, a kolor dostają na końcu, bo nie zmienia on brył."""
    nazwy = {rola: p[pola[0]] for rola, pola in KOLORY_ROL_SYS.items()}
    nazwy[TLO] = tlo_tabliczki(nazwy[WSTAWKI], nazwy[AKCENT], nazwy[KORPUS])
    return {rola: KOLORY[nazwa] for rola, nazwa in nazwy.items()}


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
    p['NapisSys'] = bez_nieznanych(p['NapisSys'])[:10]
    if p['DlugoscWys'] < zlacze(p).najkrotsze:
        p['DlugoscWys'] = zlacze(p).najkrotsze
        uwagi.append(T('najkrótszy wysięgnik z tym przegubem ma {0:g} mm').format(p['DlugoscWys']))
    if 0 < p['GumaBlatu'] < .6:
        p['GumaBlatu'] = .6
        uwagi.append(T('okładzina TPU ma co najmniej 0,6 mm'))
    if p['ProfilZac']==PROFILE_ZAC[3] or (p['ProfilZac']==PROFILE_ZAC[0] and p['BudowaSys']==BUDOWY_SYS[1]):
        if 0 < p['SzerZacisku'] < 46:
            p['SzerZacisku'] = 46.
            uwagi.append(T('zacisk z żebrami ma co najmniej 46 mm szerokości'))
    return p, uwagi
