# SPDX-License-Identifier: MIT
"""Nastawy smukłego statywu na śrubach M6 albo M8: wymiary, opcje, gotowe odmiany i dopasowanie. Bez geometrii. Jednostki: mm."""
import math

from stw_kolory import KOLORY
from statywy_wymiary import GWINT_DZ, LUZY_GWINTU, MATERIALY, OPCJE, OPIS_LUZU_GWINTU, SCIANKA_MUFY
from stw_jezyk import T

PANEL, KRATOWNICA = BUDOWY = ['Pełna z wkładkami', 'Kratownica']
ZDERZAK, ZEBY = ZAWIASY = ['Zderzak – jeden pewny kąt', 'Zęby – kąt co 6°']
G12, UNC14, UNC38 = GORY = ['Gniazdo G 1/2', 'Śruba 1/4"-20 z tarczą', 'Śruba 3/8"-16 z tarczą']
KONCOWKA, KOLCE, PLYTA = STOPKI = ['Gumowa końcówka', 'Gumowa z kolcami', 'Obrotowa płyta']
MOLETOWANE, RAMIENNE, SAMOHAMOWNA = NAKRETKI = ['Pokrętło moletowane', 'Pokrętło ramienne', 'Nakrętka samohamowna']
KARBOWANA, OSMIOKATNA = TARCZE = ['Okrągła karbowana', 'Ośmiokątna']
# Szerokość nogi i grubość ucha głowicy, promień ucha, odległość osi od ściany zderzaka. Szerokość to zarazem pióro mocnego przegubu.
SRUBY = {'M6': dict(d=6., klucz=10., leb=4., nakretka=5.2, hamowna=6., B=12., ucho=7., r=11., a=14., przegub='Mocne – zęby, śruba M6'),
         'M8': dict(d=8., klucz=13., leb=5.3, nakretka=6.8, hamowna=8., B=15., ucho=8.5, r=13.5, a=16.5, przegub='Bardzo mocne – zęby, śruba M8')}
# Śruba w środku głowicy: średnica, szerokość i wysokość łba, wysokość nakrętki, długość handlowa.
# Nad tarczę ma wystawać 5 i 9 mm: gniazdo 1/4 cala w aparacie bywa głębokie tylko na 5,5 mm, a 3/8 cala na około 10 mm.
SRUBY_GORY = {UNC14: dict(d=6.35, klucz=11.11, leb=4.3, nakretka=5.6, dlugosc=19.05, nazwa='1/4"-20 × 3/4"'),
              UNC38: dict(d=9.525, klucz=14.29, leb=6.2, nakretka=8.3, dlugosc=25.4, nazwa='3/8"-16 × 1"')}

# Klucz: (wartość, najmniej, najwięcej, opis, podpowiedź)
PARAMETRY_SMU = {
    'DlugoscSmu': (95., 60., 200., T('Długość nogi'), T('Od osi zawiasu do końca nogi. Dłuższa noga daje wyższy i szerszy statyw.')),
    'WysokoscSmu': (22., 16., 40., T('Wysokość przekroju nogi'), T('Wymiar nogi w płaszczyźnie zginania; od niego najbardziej zależy sztywność.')),
    'KatSmu': (36., 20., 60., T('Rozstaw nóg od pionu'), T('Kąt nogi po rozłożeniu. Przy zawiasie z zębami program wybiera najbliższy kąt podzielny przez 6°.')),
    'SrednicaSmu': (60., 56., 110., T('Średnica głowicy'), T('Średnica płyty, w której są zawiasy i gwint. Program powiększy ją, jeśli zawiasy się nie zmieszczą.')),
    'TarczaSmu': (34., 26., 70., T('Średnica tarczy zaciskowej'), T('Nakrętka w tarczy mocuje śrubę do głowicy, a sprzęt opiera się na wierzchu tarczy. Szersza trzyma pewniej.')),
    'ZebroSmu': (3.2, 2., 7., T('Grubość żeber kratownicy'), T('Grubsze żebra to cięższa, ale mocniejsza noga.')),
    'PlytaSmu': (38., 30., 80., T('Długość płyty stopki'), T('Dotyczy stopki z obrotową płytą. Szerokość dobiera się sama.')),
    'GumaSmu': (3., 2., 6., T('Grubość gumy'), T('Ścianka gumowej końcówki albo podkładka pod obrotową płytą.')),
    'LuzSmu': (.25, .1, .6, T('Luz zawiasu na stronę'), T('Szczelina między nogą a uszami głowicy. Zwiększ, jeśli noga po wydruku nie wchodzi.')),
    'GwintSmu': (.2, 0., .6, T('Luz promieniowy gwintu'), T('Działa przy wyborze „Własny” w polu „Luz gwintu”. Dotyczy gniazda G 1/2.')),
    'StolSmu': (220., 100., 500., T('Szerokość stołu'), T('Szerokość pola druku do rozmieszczenia części.')),
    'StolDlSmu': (220., 100., 500., T('Długość stołu'), T('Długość pola druku do rozmieszczenia części.')),
}
OPCJE_SMU = {'BudowaSmu': BUDOWY, 'ZawiasSmu': ZAWIASY, 'SrubaSmu': list(SRUBY), 'NakretkaSmu': NAKRETKI, 'GoraSmu': GORY, 'TarczaKsztaltSmu': TARCZE, 'StopkaSmu': STOPKI,
             'LuzGwintuSmu': list(LUZY_GWINTU), 'KolorGlowicySmu': list(KOLORY), 'KolorNogSmu': list(KOLORY), 'KolorDetaliSmu': list(KOLORY), 'KolorWstawekSmu': list(KOLORY),
             'KolorGumySmu': list(KOLORY), 'MaterialSmu': MATERIALY, 'MaterialPokretelSmu': MATERIALY, 'MaterialGumySmu': MATERIALY, 'GrupowanieSmu': OPCJE['Grupowanie']}
ETYKIETY_SMU = {'BudowaSmu': T('Budowa nogi'), 'ZawiasSmu': T('Blokada zawiasu'), 'SrubaSmu': T('Śruby zawiasów'), 'NakretkaSmu': T('Dokręcanie zawiasów'), 'GoraSmu': T('Mocowanie sprzętu'),
                'TarczaKsztaltSmu': T('Kształt tarczy'), 'StopkaSmu': T('Stopka'), 'LuzGwintuSmu': T('Luz gwintu'), 'KolorGlowicySmu': T('Kolor głowicy i stopek'),
                'KolorNogSmu': T('Kolor nóg'), 'KolorDetaliSmu': T('Kolor pokręteł i pierścienia'), 'KolorWstawekSmu': T('Kolor wkładek i tarczy'), 'KolorGumySmu': T('Kolor gumy'),
                'MaterialSmu': T('Materiał konstrukcji'), 'MaterialPokretelSmu': T('Materiał pokręteł'), 'MaterialGumySmu': T('Materiał gumy'), 'GrupowanieSmu': T('Grupowanie druku')}
PODPOWIEDZI_SMU = {
    **{k: v[4] for k, v in PARAMETRY_SMU.items()},
    'BudowaSmu': T('Pełna ma po obu stronach moletowane wkładki do chwytania, kratownica jest lżejsza i pokazuje żebra. Obie drukuje się na boku, bez podpór, warstwami wzdłuż nogi.'),
    'ZawiasSmu': T('Zderzak: noga opiera się piętą o głowicę zawsze pod tym samym kątem, śruba tylko ją trzyma. Zęby: drukowane wkładki blokują nogę w kącie, który wybierzesz.'),
    'SrubaSmu': T('Ze śrubą rośnie cały zawias: noga i uszy głowicy.'),
    'NakretkaSmu': T('Pokrętłem składa się nogi bez klucza. Nakrętka samohamowna daje stały opór i niczego nie trzeba dokręcać.'),
    'GoraSmu': T('Gniazdo G 1/2 na nasze anteny, uchwyty i mikrofony z przejściówką. Śruba 1/4 cala na sprzęt foto, 3/8 cala na sprzęt studyjny.'),
    'TarczaKsztaltSmu': T('Oba kształty mają w środku gniazdo na nakrętkę.'),
    'StopkaSmu': T('Końcówka z TPU wciska się na nogę. Kolce to ta sama końcówka z głębokim bieżnikiem na trawę i ziemię. Płyta obraca się na śrubie M5 i sama układa do podłoża.'),
    'LuzGwintuSmu': OPIS_LUZU_GWINTU,
    'KolorGlowicySmu': T('Głowica i płyty stopek.'), 'KolorNogSmu': T('Trzy nogi.'), 'KolorDetaliSmu': T('Pokrętła zawiasów, pierścień głowicy i wkładki zawiasów z zębami.'),
    'KolorWstawekSmu': T('Wkładki w nogach i tarcza zaciskowa.'), 'KolorGumySmu': T('Końcówki nóg albo podkładki pod płytami.'),
    'MaterialSmu': T('Materiał głowicy, nóg, wkładek i płyt stopek.'), 'MaterialPokretelSmu': T('Materiał pokręteł, tarczy i pierścienia.'),
    'MaterialGumySmu': T('Miękki materiał końcówek; domyślnie TPU.'),
    'GrupowanieSmu': T('Jak rozdzielić części na stoły i pliki 3MF. „Według materiału i koloru” daje osobny plik na każdy filament.'),
}
DOMYSLNE_SMU = {**{k: v[0] for k, v in PARAMETRY_SMU.items()}, **{k: v[0] for k, v in OPCJE_SMU.items()}, 'GoraSmu': UNC14, 'MaterialGumySmu': 'TPU',
                'GrupowanieSmu': 'Według materiału i koloru', 'KolorGlowicySmu': 'Grafitowy', 'KolorNogSmu': 'Jasnoszary', 'KolorDetaliSmu': 'Pomarańczowy', 'KolorWstawekSmu': 'Pomarańczowy',
                'KolorGumySmu': 'Czarny'}
# Rola w zestawie kolorów → pola; ta sama mapa jest w każdym rodzaju projektu.
KOLORY_ROL_SMU = {'korpus': ('KolorGlowicySmu',), 'ruchome': ('KolorNogSmu',), 'akcent': ('KolorDetaliSmu',), 'wstawki': ('KolorWstawekSmu',), 'guma': ('KolorGumySmu',)}
ODMIANY_SMU = {
    'Standardowy': {'DlugoscSmu': 120., 'WysokoscSmu': 22., 'KatSmu': 36., 'SrednicaSmu': 60., 'TarczaSmu': 36., 'BudowaSmu': PANEL, 'ZawiasSmu': ZDERZAK, 'SrubaSmu': 'M6',
                    'NakretkaSmu': MOLETOWANE, 'GoraSmu': UNC14, 'TarczaKsztaltSmu': KARBOWANA, 'StopkaSmu': KONCOWKA},
    'Mech': {'DlugoscSmu': 125., 'WysokoscSmu': 26., 'ZebroSmu': 3.2, 'KatSmu': 36., 'SrednicaSmu': 64., 'TarczaSmu': 40., 'BudowaSmu': KRATOWNICA, 'ZawiasSmu': ZEBY, 'SrubaSmu': 'M6',
             'NakretkaSmu': RAMIENNE, 'GoraSmu': UNC14, 'TarczaKsztaltSmu': OSMIOKATNA, 'StopkaSmu': PLYTA, 'PlytaSmu': 40.},
    'Taktyczny': {'DlugoscSmu': 105., 'WysokoscSmu': 26., 'KatSmu': 38., 'SrednicaSmu': 64., 'TarczaSmu': 40., 'BudowaSmu': PANEL, 'ZawiasSmu': ZDERZAK, 'SrubaSmu': 'M6',
                  'NakretkaSmu': SAMOHAMOWNA, 'GoraSmu': UNC14, 'TarczaKsztaltSmu': KARBOWANA, 'StopkaSmu': KOLCE, 'GumaSmu': 4.},
    'Super heavy duty': {'DlugoscSmu': 140., 'WysokoscSmu': 34., 'ZebroSmu': 5., 'KatSmu': 38., 'SrednicaSmu': 84., 'TarczaSmu': 52., 'BudowaSmu': KRATOWNICA, 'ZawiasSmu': ZDERZAK,
                         'SrubaSmu': 'M8', 'NakretkaSmu': SAMOHAMOWNA, 'GoraSmu': UNC38, 'TarczaKsztaltSmu': KARBOWANA, 'StopkaSmu': PLYTA, 'PlytaSmu': 54., 'GumaSmu': 4.},
}

PIETA = 7.                                     # długość pięty, którą noga opiera się o głowicę
NAD_OSIA = 1.5                                 # luz między piętą złożonej nogi a płytą głowicy
PLYTA_GLOWICY = 8.


def kat_nogi(p):
    return 6.*round(p['KatSmu']/6) if p['ZawiasSmu'] == ZEBY else p['KatSmu']


def promien_rdzenia(p):
    """Najmniejszy promień środka głowicy: mieści gwint G 1/2 ze ścianką albo gniazdo na łeb śruby."""
    if p['GoraSmu'] == G12:
        return GWINT_DZ/2+.4+SCIANKA_MUFY
    return SRUBY_GORY[p['GoraSmu']]['klucz']/math.sqrt(3)+2.5


def promien_osi(p):
    """Odległość osi zawiasów od środka: tyle, żeby zmieścił się rdzeń, a uszy i pokrętła sąsiednich nóg nie zachodziły na siebie."""
    g = SRUBY[p['SrubaSmu']]
    pol_zawiasu = g['B']/2+p['LuzSmu']+g['ucho']
    return max(promien_rdzenia(p)+g['a'], (pol_zawiasu+g['nakretka']+4)/math.tan(math.radians(60))+g['r']*.75, p['SrednicaSmu']/2-g['r']*.35)


def sprawdz_smukly(p):
    """Poprawione nastawy i lista zmian, bez przerywania pracy."""
    p, uwagi = {**DOMYSLNE_SMU, **p}, []

    def popraw(k, wartosc, powod=''):
        if abs(wartosc-p[k]) > 1e-9:
            uwagi.append(f'{PARAMETRY_SMU[k][3]}: {p[k]:g} → {wartosc:g}'+(f' ({powod})' if powod else ''))
            p[k] = wartosc
    for k, (_, dol, gora, opis, _) in PARAMETRY_SMU.items():
        if not math.isfinite(p[k]):
            raise ValueError(T('{0}: wpisz liczbę.').format(opis))
        popraw(k, min(gora, max(dol, p[k])))
    for k, v in OPCJE_SMU.items():
        if p[k] not in v:
            raise ValueError(T('Nieznana opcja: ')+k)
    popraw('KatSmu', kat_nogi(p), T('podziałka zębów'))
    g = SRUBY[p['SrubaSmu']]
    popraw('WysokoscSmu', max(p['WysokoscSmu'], 1.7*g['r']), T('ucho zawiasu'))
    najmniejsza = math.ceil(2*max(promien_rdzenia(p)+g['a'], (g['B']/2+p['LuzSmu']+g['ucho']+g['nakretka']+4)/math.tan(math.radians(60))+g['r']*.75)+.7*g['r'])
    popraw('SrednicaSmu', max(p['SrednicaSmu'], float(najmniejsza)), T('miejsce na zawiasy'))
    if p['GoraSmu'] in SRUBY_GORY:
        popraw('TarczaSmu', min(max(p['TarczaSmu'], SRUBY_GORY[p['GoraSmu']]['klucz']*1.16+8), p['SrednicaSmu']-4), T('głowica i nakrętka'))
    return p, uwagi
