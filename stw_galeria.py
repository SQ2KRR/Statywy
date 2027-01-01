# SPDX-License-Identifier: MIT
"""Galeria: co można zaprojektować. Jeden spis kart dla panelu i dla menu FreeCAD."""
from pathlib import Path

from stw_jezyk import T

KATALOG = Path(__file__).with_name('ikony') / 'galeria'
_STATYW = {'Detale': 'Tak', 'Grupowanie': 'Według materiału i koloru'}
_SYSTEM = {'WstawkiSys': 'Tak', 'StylKosza': 'Ażurowa klatka', 'ProfilWys': 'Pełny', 'ProfilZac': 'Warsztatowy', 'GrupowanieSys': 'Według materiału i koloru'}
_MIKROFON = {'DetaleMik': 'Tak', 'GrupowanieMik': 'Według materiału i koloru'}
_UCHWYT = {'WstawkiTel': 'Tak', 'GrupowanieTel': 'Według materiału i koloru'}

# Klucz (zarazem nazwa obrazka), rodzaj projektu, zmiany względem nastaw domyślnych, nazwa i opis karty.
# „wariant” to nazwa gotowych wymiarów, a „zestaw” kolory z obrazka; obowiązują, dopóki użytkownik nie wybierze swoich.
GALERIA = (
    ('Statywy składane w walec', (
        ('statyw_mini', 'statyw', {'wariant': 'Mini – do anteny', **_STATYW}, 'Statyw mini', 'Lekki, składany statyw do anteny z gwintem G 1/2.'),
        ('statyw_standard', 'statyw', {'wariant': 'Standardowy', 'zestaw': 'Biel i złoto', **_STATYW}, 'Standardowy Ø80', 'Gładkie panele o ściętych krawędziach, moletowane pokrętła i dwa kręgi na podstawie.'),
        ('statyw_heavy', 'statyw', {'wariant': 'Heavy duty – cały moletowany', 'zestaw': 'Krem i złoto', **_STATYW}, 'Heavy duty', 'Ø80, śruby M4, wzmocnienia i molet na wszystkich częściach.'),
        ('statyw_mech', 'statyw', {'wariant': 'Mech', 'zestaw': 'Żółty i czarny', **_STATYW}, 'Mech', 'Nogi z pancerzem w stylu mecha.'),
        ('statyw_krata', 'statyw', {'wariant': 'Mech – kratownica', **_STATYW}, 'Mech – kratownica', 'Kieszenie kratownicy na nogach i szprychy na podstawie Ø80.'),
        ('statyw_wojskowy', 'statyw', {'wariant': 'Wojskowy', 'zestaw': 'Oliwka i piasek', **_STATYW}, 'Wojskowy', 'Krótki i masywny: gruby molet, motylki i podeszwy z kolcami.'),
        ('statyw_taktyczny', 'statyw', {'wariant': 'Taktyczny', 'zestaw': 'Czerń i srebro', **_STATYW}, 'Taktyczny', 'Duże stopki z grubym bieżnikiem.'),
        ('statyw_super', 'statyw', {'wariant': 'Super heavy duty', 'zestaw': 'Grafit i złoto', **_STATYW}, 'Super heavy duty Ø80', 'Najszerszy rozstaw: kratownica, szprychy i stopki 96 × 72 mm z kieszeniami.'))),
    ('Statywy smukłe na śrubach M6 i M8', (
        ('smukly_standard', 'smukly', {'wariant': 'Standardowy', 'zestaw': 'Biel i złoto'}, 'Standardowy', 'Pełne nogi z moletowanymi wkładkami, pokrętła M6 i gumowe końcówki. U góry śruba 1/4 cala z tarczą albo gniazdo G 1/2.'),
        ('smukly_mech', 'smukly', {'wariant': 'Mech', 'zestaw': 'Grafit i pomarańcz'}, 'Mech M6', 'Nogi z kratownicy, zawiasy blokowane zębami co 6° i obrotowe płyty stopek.'),
        ('smukly_taktyczny', 'smukly', {'wariant': 'Taktyczny', 'zestaw': 'Oliwka i piasek'}, 'Taktyczny M6', 'Krótsze, masywne nogi z moletem, nakrętki samohamowne i gumowe końcówki z kolcami.'),
        ('smukly_heavy', 'smukly', {'wariant': 'Super heavy duty', 'zestaw': 'Grafit i złoto'}, 'Super heavy duty', 'Śruby M8, gruba kratownica, duże płyty stopek i śruba 3/8 cala z szeroką tarczą.'))),
    ('Mikrofony', (
        ('mik_soyuz', 'model', {'ModelMikrofonu': 'Soyuz 017 Tube'}, 'Soyuz 017', 'Model mikrofonu w koszyku antywibracyjnym. Wstaw go do dokumentu i sprawdź, jak stoi na statywie albo wysięgniku.'),
        ('mik_shure', 'model', {'ModelMikrofonu': 'Shure Super 55'}, 'Shure Super 55', 'Model mikrofonu z obracaną główką. Wstaw go do dokumentu i sprawdź, jak stoi na statywie albo wysięgniku.'),
        ('mik_studyjny', 'mikrofon', {'StylMik': 'Studyjny – prosty', **_MIKROFON}, 'Obudowa studyjna', 'Prosta rura z ażurowym koszem na gotową wkładkę.'),
        ('mik_soyuz_druk', 'soyuz', {}, 'Soyuz 017 – obudowa', 'Obudowa do druku z wymienną kapsułą, płytką w środku i gwintem G 1/2 do statywu. Wymaga prób na prawdziwym druku.'),
        ('mik_ramie', 'system', {'RodzajSys': 'Zestaw z przejściówką', **_SYSTEM}, 'Mikrofon na wysięgniku', 'Zacisk na blat, wysięgniki i przejściówka z gwintem, na którą nakręca się mikrofon.'),
        ('mik_kosz', 'system', {'RodzajSys': 'Zestaw z koszem mikrofonu', **_SYSTEM}, 'Kosz na wysięgniku', 'Kosz na gumkach do gotowego mikrofonu, na zacisku stołowym z wysięgnikami.'))),
    ('Uchwyty telefonu', (
        ('tel_przekladnia', 'system', {'RodzajSys': 'Zestaw z uchwytem telefonu', 'MechanizmTelSys': 'Przekładnia zębata i gumka', **_SYSTEM},
         'Z przekładnią zębatą', 'Obie szczęki rozsuwają się równo dzięki kołu zębatemu i dwóm listwom. Na zacisku stołowym z wysięgnikami.'),
        ('tel_sruba', 'system', {'RodzajSys': 'Zestaw z uchwytem telefonu', 'MechanizmTelSys': 'Śruba w szczelinie', **_SYSTEM},
         'Ze śrubą', 'Jedna szczęka dosuwana i dokręcana pokrętłem. Na zacisku stołowym z wysięgnikami.'),
        ('tel_statyw', 'uchwyt', _UCHWYT, 'Na statyw', 'Uchwyt z suwakiem i sprężynami albo śrubą, mocowany na statywie.'))),
    ('Pojedyncze elementy', (
        ('sys_zacisk', 'system', {'RodzajSys': 'Zacisk stołowy', **_SYSTEM}, 'Zacisk stołowy', 'Zacisk na blat ze śrubą drukowaną albo stalową.'),
        ('sys_wysiegnik', 'system', {'RodzajSys': 'Wysięgnik', **_SYSTEM}, 'Wysięgnik', 'Ramię z przegubami na obu końcach: lekkimi M5 albo mocnymi z zębami.'),
        ('sys_podstawa', 'system', {'RodzajSys': 'Podstawa obrotowa', **_SYSTEM}, 'Podstawa obrotowa', 'Obrotowa podstawa pod wysięgnik, uchwyt albo kosz.'),
        ('sys_przejsciowka', 'system', {'RodzajSys': 'Przejściówka do gwintu', 'DolPrzejsciowki': 'Statyw – gwint G 1/2', **_SYSTEM},
         'Przejściówka', 'Łączy statyw albo wysięgnik z mikrofonem, uchwytem lub anteną: gwinty G 1/2, 5/8, 3/8 i 1/4 cala.'),
        ('sys_kosz', 'system', {'RodzajSys': 'Kosz mikrofonu', **_SYSTEM}, 'Kosz mikrofonu', 'Sam kosz na mikrofon, bez zacisku.'))),
)
SKROTY_GRUP = ('Składane', 'Smukłe', 'Mikrofony', 'Telefon', 'Elementy')      # przyciski nad galerią, w kolejności grup
KARTY = {karta[0]: karta for _, karty in GALERIA for karta in karty}


def obrazek(klucz):
    return str(KATALOG / f'{klucz}.png')


def pasuje(klucz, tekst):
    """Czy karta zawiera szukany tekst w nazwie, opisie albo nazwie swojej grupy."""
    _, _, _, nazwa, opis = KARTY[klucz]
    grupa = next(g for g, karty in GALERIA if any(k[0] == klucz for k in karty))
    return tekst.lower() in ' '.join(T(x) for x in (nazwa, opis, grupa)).lower()
