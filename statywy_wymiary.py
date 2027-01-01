# SPDX-License-Identifier: MIT
"""Parametry statywu i dopasowanie wymiarów. Bez FreeCAD-a, żeby okno liczyło je na bieżąco.

Zasada: zły wymiar program przesuwa na najbliższy poprawny i mówi o tym, zamiast przerywać pracę.
"""
import math
from types import SimpleNamespace

from stw_kolory import KOLORY
from stw_zlacza import LBY, NAKRETKI, dobierz, najkrotsza, najmniejsze_ucho
from stw_jezyk import T

WERSJA = '4.2'
PROFILE = ['Wycinek walca (klasyczny)', 'Okrągły / owalny', 'Trójkątny zaokrąglony', 'Prostokątny zaokrąglony']
KONSTRUKCJE = ['Pełna', 'Heavy duty – pełna wzmocniona', 'Żebrowana – kompromis', 'Lekka – cienkościenna żebrowana']
PRZEBIEGI = ['Prosta', 'Zwężana ku stopce']
# Luz promieniowy gwintu G 1/2 w trzech stopniach; „Własny” bierze wartość z pola obok.
LUZY_GWINTU = {'Normalny – 0,20 mm': .2, 'Ciasny – 0,10 mm': .1, 'Luźny – 0,30 mm': .3, 'Własny – z pola': None}
LUZ_WLASNY = 'Własny – z pola'
OPIS_LUZU_GWINTU = (T('Normalny sprawdził się w dotychczasowych wydrukach. Ciasny, gdy gwint chodzi za luźno, '
                    'luźny, gdy wkręca się za ciężko. „Własny” bierze wartość z pola luzu promieniowego.'))


def luz_gwintu(wybor, wlasny):
    """Luz promieniowy w mm dla wybranego stopnia; nieznany wybór traktuje jak normalny."""
    wartosc = LUZY_GWINTU.get(wybor, .2)
    return wlasny if wartosc is None else wartosc

KSZTALTY_STOPKI = ['Wycinek – masywna', 'Prostokątna – klasyczna', 'Taktyczna – duża']
PARAMETRY = [
    ('Srednica', 50., T('Średnica podstawy'), T('Średnica górnej płyty i złożonego statywu. Kołnierz Twojej anteny ma 47,4 mm.')),
    ('Plyta', 4.5, T('Grubość płyty'), T('Grubość płyty, na której siada antena.')),
    ('Mufa', 28., T('Średnica mufy'), T('Zewnętrzna średnica gniazda G 1/2 pod płytą.')),
    ('Gwint', 15., T('Głębokość gwintu'), T('Długość gwintu G 1/2 razem z płytą. Gniazdo jest przelotowe, żeby przeszedł przewód.')),
    ('Kompensacja', .2, T('Luz promieniowy gwintu'), T('Działa przy wyborze „Własny” w polu „Luz gwintu”. Zwiększ o 0,05–0,1 mm, jeśli antena wkręca się za ciężko.')),
    ('Dlugosc', 40., T('Długość nogi'), T('Długość sztywnej nogi między końcami zawiasów.')),
    ('Szerokosc', 60., T('Największa szerokość nogi'), T('Duża wartość daje pełny wycinek walca. Zmniejsz, żeby dostać wąskie nogi.')),
    ('ZwezenieNogi', 30., T('Zwężenie przy stopce'), T('Procent zmniejszenia szerokości profilu; zawias zachowuje minimalną szerokość.')),
    ('SciankaNogi', 2.4, T('Nominalna ścianka nogi'), T('Wariant lekki stosuje 75% (minimum 1,2 mm).')),
    ('ZebroNogi', 2.4, T('Nominalna grubość żeber'), T('Żebra poprzeczne między kieszeniami; w lekkim wariancie 75%.')),
    ('RozstawZeber', 14., T('Rozstaw żeber'), T('Orientacyjna długość kieszeni; w lekkim wariancie o 50% większa.')),
    ('Grubosc', 10., T('Grubość zawiasu'), T('Wysokość języka i uszu wokół śruby.')),
    ('Jezyk', 12., T('Szerokość języka górnego'), T('Szerokość nogi między uszami podstawy.')),
    ('Ucho', 5., T('Największa grubość ucha górnego'), T('Program zmniejszy ucho, jeśli śruba jest krótsza.')),
    ('Luz', .25, T('Luz boczny zawiasu'), T('Szczelina po każdej stronie języka.')),
    ('Podzialka', 2.5, T('Podziałka moletu'), T('Odległość między wierzchołkami rombów.')),
    ('Relief', .6, T('Wysokość moletu'), T('Wysokość rombów. Wierzchołki leżą na średnicy podstawy.')),
    ('Ramka', 1.5, T('Gładka ramka moletu'), T('Gładki pas wokół moletu.')),
    ('Kat', 65., T('Rozstaw nóg od pionu'), T('Przy tym kącie noga opiera się o zderzak w podstawie. Po zmianie wydrukuj nową podstawę.')),
    ('StopkaSzer', 44., T('Szerokość stopki'), T('Wymiar wzdłuż śruby. Stopka w kształcie wycinka i tak nie wyjdzie poza obrys złożonego statywu, więc duża wartość daje najszerszą możliwą.')),
    ('StopkaDl', 20., T('Długość stopki'), T('Wymiar w poprzek śruby. W wycinku liczony od zewnętrznej krawędzi w stronę środka statywu.')),
    ('StopkaGr', 5., T('Grubość uchwytu stopki'), T('Grubość sztywnej płytki stopki.')),
    ('TPU', 4., T('Grubość nakładki TPU'), T('Grubość miękkiej podeszwy bez pióra.')),
    ('PioroSzer', 8., T('Szerokość pióra'), T('Szerokość szyjki pióra, na które wsuwa się podeszwę. Podstawa pióra jest szersza o 1,2 jego wysokości.')),
    ('PioroWys', 2.5, T('Wysokość pióra'), T('Jak głęboko pióro wchodzi w płytkę. Nad wpustem zostaje co najmniej 1,5 mm płytki.')),
    ('JezykDol', 10., T('Szerokość języka dolnego'), T('Szerokość nogi między uszami stopki.')),
    ('UchoDol', 5., T('Największa grubość ucha dolnego'), T('Program zmniejszy ucho, jeśli śruba jest krótsza.')),
    ('SrubaGora', 3., T('Śruba górna M'), T('3 oznacza M3, 4 oznacza M4.')),
    ('DlugoscGora', 25., T('Długość śruby górnej'), T('Za krótką śrubę program zamieni na najkrótszą pasującą.')),
    ('SrubaDol', 3., T('Śruba dolna M'), T('3 oznacza M3, 4 oznacza M4.')),
    ('DlugoscDol', 25., T('Długość śruby dolnej'), T('Za krótką śrubę program zamieni na najkrótszą pasującą.')),
    ('Podkladka', .5, T('Grubość podkładki'), T('Jedna podkładka pod nakrętką lub motylkiem.')),
    ('KatStopki', 0., T('Pochylenie stopki'), T('Pochylenie stopki w widoku rozłożonym. Nie zmienia części.')),
    ('LuzNakretki', .15, T('Luz gniazda nakrętki'), T('Luz na stronę w gnieździe nakrętki i łba.')),
    ('MotylekSzer', 20., T('Średnica pokręteł górnych'), T('Rozpiętość motylka albo średnica pokrętła. Oś zawiasu odsuwa się od płyty tak, żeby dało się nim obrócić.')),
    ('MotylekSzerDol', 20., T('Średnica pokręteł dolnych'), T('Rozpiętość motylka albo średnica pokrętła przy stopce. Oś stopki odsuwa się od płytki tak, żeby dało się nim obrócić.')),
    ('PokretloGr', 2., T('Grubość dna pokrętła'), T('Ile materiału zostaje pod nakrętką. Grubsze pokrętło jest mocniejsze, ale zabiera długość śruby; program zmniejszy je, jeśli śruba jest za krótka.')),
    ('PokretloZeby', 0., T('Liczba zębów pokrętła'), T('Liczba zębów pokrętła moletowanego albo żeber żebrowanego. Zero dobiera ją samo: 36 zębów albo 12 żeber.')),
    ('PokretloRelief', 0., T('Głębokość zębów pokrętła'), T('Głębokość moletu albo żeber na obwodzie pokrętła. Zero dobiera ją samo.')),
    ('BieznikPodzialka', 0., T('Podziałka bieżnika'), T('Odstęp rowków, wypustek albo klocków na spodzie podeszwy. Zero dobiera go do rodzaju bieżnika.')),
    ('BieznikGlebokosc', 0., T('Głębokość bieżnika'), T('Zero dobiera ją samo. Program nie tnie głębiej niż do 40 % grubości podeszwy, żeby guma się nie rozdarła.')),
    ('Szczelina', .5, T('Szczelina między nogami'), T('Najmniejszy odstęp złożonych nóg.')),
    ('KatNawisu', 45., T('Kąt nawisu od pionu'), T('Cel optymalizacji FDM; nie gwarantuje wydruku bez podpór.')),
    ('StolDl', 220., T('Długość pola druku'), T('Długość stołu drukarki.')),
    ('OdstepDruku', 5., T('Odstęp między częściami'), T('Margines od brzegu i odstęp między modelami.')),
    ('Stol', 220., T('Szerokość pola druku'), T('Części w widoku „Do druku” zmieszczą się w tej szerokości.')),
]
OPIS = {k: opis for k, _, opis, _ in PARAMETRY}
WZOR_MECH, WZOR_PANEL, WZOR_KRATA = 'Mech – pancerz', 'Panel – gładkie płyty', 'Kratownica'
PLASKIE = (WZOR_MECH, WZOR_PANEL, WZOR_KRATA)      # wzory, w których zamiast łuku noga ma trzy płaskie płyty
MOLETY = ('Rombowy', 'Skośny', 'Prążkowany')
OPCJE = {'LuzGwintu': list(LUZY_GWINTU), 'Wzor': ['Rombowy', 'Skośny', 'Gładki', WZOR_MECH, 'Prążkowany', WZOR_PANEL, WZOR_KRATA],
         'Detale': ['Nie', 'Tak'], 'StylPlyty': ['Gładka', 'Kręgi', 'Szprychy'], 'KieszenieStopek': ['Nie', 'Tak'], 'MoletPodstawy': ['Nie', 'Tak'], 'MoletStopek': ['Nie', 'Tak'], 'Wzmocnienie': ['Nie', 'Tak'],
         'Bieznik': ['Rowki poprzeczne', 'Gładki', 'Wypustki', 'Jodełka', 'Kostka terenowa',
                     'Maksymalny chwyt – romby', 'Przyssawki', 'Agresywny – głęboka jodełka', 'Agresywny – klocki',
                     'Szczotka – kołki w okręgach', 'Kolce'], 'Widok': ['Rozłożony', 'Złożony', 'Do druku'],
         'TypStopki': ['Płaska', 'Półokrągła'], 'KsztaltStopki': KSZTALTY_STOPKI,
         'LebGora': ['Sześciokątny', 'Imbusowy', 'Kulisty'], 'LebDol': ['Sześciokątny', 'Imbusowy', 'Kulisty'],
         'NakretkaGora': ['Motylek', 'Zwykła', 'Samohamowna'], 'NakretkaDol': ['Motylek', 'Zwykła', 'Samohamowna']}
POKRETLA = ['Motylek', 'Dwuramienny', 'Trójramienny', 'Pięcioramienny', 'Moletowany', 'Żebrowany']
MATERIALY = ['PETG', 'PLA', 'ASA', 'ABS', 'TPU', 'PA', 'PC', 'Inny']
for k in ('NakretkaGora', 'NakretkaDol'):
    OPCJE[k] += POKRETLA[1:]
OPCJE.update({k: MATERIALY for k in ('MaterialKonstrukcji', 'MaterialPokretel', 'MaterialPodeszew')})
OPCJE.update(ProfilNogi=PROFILE, BudowaNogi=KONSTRUKCJE, PrzebiegNogi=PRZEBIEGI)
OPCJE['Grupowanie'] = ['Według materiału', 'Wspólny stół', 'Według koloru', 'Według materiału i koloru']
TRYBY = ['Klasyczna', 'Ograniczone podpory', 'Bez podpór (cel)']
CZESCI = {'Podstawa': (T('Podstawa'), 'Konstrukcji'), 'Nogi': (T('Nogi'), 'Konstrukcji'),
          'Stopki': (T('Uchwyty stopek'), 'Konstrukcji'), 'Podeszwy': (T('Podeszwy'), 'Podeszew'),
          'PokretlaGora': (T('Pokrętła górne'), 'Pokretel'), 'PokretlaDol': (T('Pokrętła dolne'), 'Pokretel'),
          'Pierscien': (T('Pierścień podstawy'), 'Pokretel'), 'Wstawki': (T('Wstawki nóg'), 'Pokretel')}
DETALE = ('Pierscien', 'Wstawki')         # części, które są tylko przy włączonych kolorowych wstawkach
# Rola w zestawie kolorów → pola; ta sama mapa jest w każdym rodzaju projektu.
KOLORY_ROL = {'korpus': ('KolorPodstawa', 'KolorStopki'), 'ruchome': ('KolorNogi',), 'akcent': ('KolorPokretlaGora', 'KolorPokretlaDol', 'KolorPierscien'),
              'wstawki': ('KolorWstawki',), 'guma': ('KolorPodeszwy',)}
KOLORY_DOMYSLNE = {k: 'Pomarańczowy' for k in CZESCI}
KOLORY_DOMYSLNE.update(Nogi='Jasnoszary', Podeszwy='Czarny')
OPCJE['Priorytet'] = TRYBY
OPCJE['OrientacjaDruku'] = ['Zalecana', 'Szukaj mniejszych nawisów']
OPCJE['PodgladNawisow'] = ['Kolory części', 'Czerwone nawisy']
for k in CZESCI:
    OPCJE['Tryb'+k] = ['Jak globalny'] + TRYBY
    if k != 'Podeszwy':
        OPCJE['Material'+k] = ['Jak grupa'] + MATERIALY
    OPCJE['Kolor'+k] = list(KOLORY)

OPIS_OPCJI = {'LuzGwintu': (T('Luz gwintu'), OPIS_LUZU_GWINTU),
              'Wzor': (T('Powierzchnia nogi'), T('Molet rombowy, skośny albo prążkowany (krótkie listwy wzdłuż nogi), gładka noga albo jedna z odmian z płaskich płyt: pancerz mecha z liniami podziału i nitami, gładki panel w ramce albo kratownica z trójkątnymi kieszeniami.')),
              'Detale': (T('Kolorowe wstawki'), T('Karbowany pierścień na krawędzi podstawy i wstawka na każdej nodze. To osobne części w swoim kolorze, wklejane w gotowe gniazda; zawiasy i składanie się nie zmieniają. Wstawki są tylko na pełnych nogach o klasycznym przekroju.')),
              'StylPlyty': (T('Wierzch podstawy'), T('Gładki, z dwoma współśrodkowymi rowkami albo z kieszeniami między szprychami. Kieszenie są płytkie, więc płyta zostaje sztywna.')),
              'KieszenieStopek': (T('Kieszenie w stopkach'), T('Zagłębienia na wierzchu dużej, taktycznej stopki: jest lżejsza, a żebra dalej niosą ciężar. Inne stopki są na nie za małe.')),
              'MoletPodstawy': (T('Molet na obrzeżu podstawy'), T('Pionowe rowki na obwodzie płyty, za którą trzymasz statyw przy wkręcaniu anteny. Podziałka i głębokość jak w molecie nóg.')),
              'Wzmocnienie': (T('Konstrukcja wzmocniona'), T('Dodaje wsporniki u nasady uszu podstawy, czyli tam, gdzie wydruki najczęściej pękają wzdłuż warstw, i nie pozwala na płytę ani płytkę stopki cieńszą niż 6 mm.')),
              'Bieznik': (T('Bieżnik podeszwy'), T('Spód gumowej podeszwy. Na gładki stół: przyssawki albo gładki. Na wszystko po trochu: szczotka z kołków jak w silikonowej myjce, romby maksymalnego chwytu, rowki, wypustki, jodełka. Na trawę, ziemię i żwir: kostka terenowa, kolce albo bieżniki agresywne, cięte do 40 % grubości gumy.')),
              'MoletStopek': (T('Molet na krawędzi stopek'), T('Takie same rowki na łukowej krawędzi stopek-wycinków, więc złożony walec jest moletowany od góry do dołu. Działa tylko ze stopką „Wycinek”.')),
              'Widok': (T('Widok'), T('Rozłożony, złożony albo ułożony na stole drukarki.')),
              'TypStopki': (T('Podeszwa stopki'), T('Płaska na równe podłoże, półokrągła na nierówne. Półokrągła działa tylko ze stopką prostokątną.')),
              'KsztaltStopki': (T('Kształt stopki'), T('Wycinek: szeroka stopka, która po złożeniu zamyka koniec walca. Prostokątna: mała stopka z wersji 0.8, chowana do środka. Taktyczna: dużo większa, kanciasta, z dwoma pazurami, żebrami i grubym bieżnikiem; po złożeniu odchyla się na zewnątrz nóg i wystaje poza walec.')),
              'LebGora': (T('Łeb śruby górnej'), T('Łeb chowa się w uchu. Sześciokątny nie obraca się przy dokręcaniu motylka.')),
              'LebDol': (T('Łeb śruby dolnej'), T('Łeb chowa się w uchu stopki.')),
              'NakretkaGora': (T('Nakrętka górna'), T('Motylek pozwala składać nogi bez klucza.')),
              'NakretkaDol': (T('Nakrętka dolna'), T('Motylek dokręca się palcami; samohamowna daje stały opór, a stopka sama układa się do podłoża.'))}
OPIS_OPCJI.update({
    'ProfilNogi': (T('Przekrój nogi'), T('Klasyczny domyka walec; nowe profile mieszczą się w jego obwiedni i są gładkie.')),
    'BudowaNogi': (T('Konstrukcja nogi'), T('Pełna, heavy duty o szerszym pełnym trzonie, żebrowana lub lekka. Bez obliczeń MES.')),
    'PrzebiegNogi': (T('Kształt wzdłuż nogi'), T('Stały lub zwężający się ku stopce, z pełnymi strefami zawiasów.')),
    'MaterialKonstrukcji': (T('Materiał konstrukcji'), T('Podstawa, nogi i uchwyty stopek.')),
    'MaterialPokretel': (T('Materiał pokręteł'), T('Wszystkie drukowane pokrętła.')),
    'MaterialPodeszew': (T('Materiał podeszew'), T('Domyślnie elastyczny TPU.')),
    'Grupowanie': (T('Rozmieszczenie'), T('Każdy stół trafia do osobnego 3MF. Grupowanie według materiału (domyślnie PETG, PLA, TPU), koloru, ich pary lub wspólnego stołu.')),
})
OPIS_OPCJI['OrientacjaDruku'] = (T('Orientacja FDM'), T('Zalecana zachowuje kierunek warstw; wyszukiwanie testuje również inne położenia ortogonalne tylko w trybach FDM.'))
OPIS_OPCJI['PodgladNawisow'] = (T('Podgląd nawisów'), T('Czerwone powierzchnie tylko w osobnym modelu produkcyjnym i tylko dla trybów FDM.'))
OPIS_OPCJI['Priorytet'] = (T('Priorytet konstrukcji'), T('Klasyczna: bez dodatkowej analizy; pozostałe: miejscowe poprawki i diagnostyka.'))
for k, (opis, grupa) in CZESCI.items():
    OPIS_OPCJI['Tryb'+k] = (T('Tryb – ')+opis, T('Niezależna optymalizacja geometryczna tej części.'))
    if k != 'Podeszwy':
        OPIS_OPCJI['Material'+k] = (T('Materiał – ')+opis, T('Osobny materiał lub dziedziczenie z grupy.'))
    OPIS_OPCJI['Kolor'+k] = (T('Kolor – ')+opis, T('Kolor modelu i obiektu 3MF.'))

def tryb_czesci(o, k):
    tryb = o.get('Tryb'+k, 'Jak globalny')
    return o.get('Priorytet', TRYBY[0]) if tryb == 'Jak globalny' else tryb

def kolor_czesci(o, k):
    return KOLORY[o.get('Kolor'+k, KOLORY_DOMYSLNE[k])]

def material_czesci(o, k):
    grupa = CZESCI[k][1]
    if k == 'Podeszwy':
        return o.get('MaterialPodeszew', 'TPU')
    material = o.get('Material'+k, 'Jak grupa')
    return o.get('Material'+grupa, DOMYSLNE['Material'+grupa]) if material == 'Jak grupa' else material

DOMYSLNE = {**{k: v[0] for k, v in OPCJE.items()}, 'MaterialPokretel': 'PLA', 'MaterialPodeszew': 'TPU', **{'Kolor'+k:v for k,v in KOLORY_DOMYSLNE.items()}}

LUZ_RUCHU = 1.          # odstęp części, które obracają się obok siebie
DNO_MOTYLKA = 2.
GWINT_DZ, GWINT_SKOK = 20.955, 25.4/14   # G 1/2 według ISO 228-1
SCIANKA_MUFY = 2.4
LIMIT_MOLETU = 1200     # powyżej tej liczby FreeCAD liczy nogę dłużej niż kilkanaście sekund
PIERW3 = math.sqrt(3)

ZAKRESY = {'ZwezenieNogi': (0,60), 'SciankaNogi': (1.2,8), 'ZebroNogi': (1.2,8), 'RozstawZeber': (5,45), 'Srednica': (30, 200), 'Plyta': (3, 20), 'Gwint': (8, 60), 'Kompensacja': (0, .6), 'Dlugosc': (20, 400),
           'Szerokosc': (6, 400), 'Grubosc': (8, 30), 'Jezyk': (6, 40), 'Ucho': (3, 15), 'Luz': (.1, 1),
           'Podzialka': (1.2, 12), 'Ramka': (0, 10), 'Kat': (15, 80), 'StopkaDl': (10, 150), 'StopkaGr': (3, 12),
           'TPU': (2, 10), 'PioroSzer': (3, 30), 'PioroWys': (1, 5), 'JezykDol': (6, 40), 'UchoDol': (3, 15), 'DlugoscGora': (10, 100), 'DlugoscDol': (10, 100),
           'Podkladka': (0, 2), 'LuzNakretki': (0, .6), 'Szczelina': (.3, 5), 'Stol': (100, 1000), 'StolDl': (100, 1000), 'OdstepDruku': (2, 20), 'KatNawisu': (30, 60),
           'PokretloGr': (2, 8), 'PokretloZeby': (0, 72), 'PokretloRelief': (0, 2), 'BieznikPodzialka': (0, 12), 'BieznikGlebokosc': (0, 3)}


def ogranicz(q, klucz, dol, gora, uwagi, powod=''):
    """Przesuwa wymiar do przedziału i zapisuje powód."""
    stara, gora = q[klucz], max(dol, gora)
    if dol-1e-6 <= stara <= gora+1e-6:
        return
    # Zaokrąglenie do 0,1 mm w głąb przedziału; w zbyt wąskim przedziale ważniejsza jest dolna granica.
    w_gore, w_dol = math.ceil(dol*10-1e-6)/10, math.floor(gora*10+1e-6)/10
    nowa = w_gore if stara < dol else max(w_gore, w_dol)
    if abs(nowa-stara) < 1e-6:
        return
    q[klucz] = nowa
    uwagi[klucz] = powod


def klucz_pokretla(strona):
    return 'MotylekSzerDol' if strona == 'Dol' else 'MotylekSzer'


def promien_nakretki(q, m, rodzaj, strona='Gora'):
    """Promień koła, które zatacza nakrętka lub motylek."""
    klucz = NAKRETKI[m][1]
    if rodzaj in POKRETLA:
        return math.hypot(q[klucz_pokretla(strona)]/2, 2.5)
    return klucz/PIERW3+.3


def najmniejszy_motylek(m):
    return 2*(NAKRETKI[m][1]/PIERW3+1.5)+4


def dane_zlacza(q, o, strona):
    """Argumenty funkcji dobierz() dla zawiasu „Gora” albo „Dol”."""
    m = int(q['Sruba'+strona])
    dol = 'Dol' if strona == 'Dol' else ''
    return m, dict(jezyk=q['Jezyk'+dol], ucho=q['Ucho'+dol], luz=q['Luz'], podkladka=q['Podkladka'],
                   samohamowna=o['Nakretka'+strona] == 'Samohamowna', leb=LBY[o['Leb'+strona]][m][1], podkladki=1)


def zlacze(q, o, strona):
    m, dane = dane_zlacza(q, o, strona)
    motylek = o['Nakretka'+strona] in POKRETLA
    dno = q['PokretloGr'] if motylek else 0.
    z = dobierz(m, q['Dlugosc'+strona]-dno, **dane)
    z.update(rodzaj=o['Nakretka'+strona], motylek=motylek, leb=o['Leb'+strona], leb_szer=LBY[o['Leb'+strona]][m][0], leb_wys=dane['leb'],
             dlugosc=q['Dlugosc'+strona], wys=z['nak']+dno, promien=promien_nakretki(q, m, o['Nakretka'+strona], strona),
             szer=q[klucz_pokretla(strona)], zeby=q['PokretloZeby'], relief=q['PokretloRelief'])
    z['koniec'] = z['pakiet']/2+q['Podkladka']+z['wys']
    return z


def dopasuj_sruby(q, o, uwagi):
    for strona in ('Gora', 'Dol'):
        k = 'Sruba'+strona
        m = 4 if q[k] >= 3.5 else 3
        ogranicz(q, k, m, m, uwagi)
        ogranicz(q, 'Ucho'+('Dol' if strona == 'Dol' else ''), najmniejsze_ucho(m), 1e9, uwagi, T("wytrzymałość przy M{0}").format(m))
        m, dane = dane_zlacza(q, o, strona)
        pokretlo = o['Nakretka'+strona] in POKRETLA
        # Grubsze dno pokrętła nie może wymusić dłuższej śruby: śruby kupuje się, pokrętło drukuje.
        while pokretlo and q['PokretloGr'] > DNO_MOTYLKA and najkrotsza(m, dno=q['PokretloGr'], **dane) > max(q['Dlugosc'+strona], najkrotsza(m, dno=DNO_MOTYLKA, **dane)):
            q['PokretloGr'] = max(DNO_MOTYLKA, round(q['PokretloGr']-.5, 1))
            uwagi['PokretloGr'] = T('długość śruby')
        dno = q['PokretloGr'] if pokretlo else 0.
        szer_lba = LBY[o['Leb'+strona]][m][0]*(2/PIERW3 if o['Leb'+strona] == 'Sześciokątny' else 1)
        ogranicz(q, 'Grubosc', math.ceil(szer_lba+2*q['LuzNakretki']+2.4), 1e9, uwagi, T("miejsce na łeb M{0}").format(m))
        ogranicz(q, 'Dlugosc'+strona, najkrotsza(m, dno=dno, **dane), 1e9, uwagi, T('za krótka'))


def potrzebna_srednica(q, g, d, o):
    """Najmniejsza średnica, przy której złożone nogi, stopki i śruby mijają się wzajemnie."""
    grub = q['Grubosc']
    def z_plecow(rb, zapas=1.):
        return max(2*rb, rb+grub*zapas)
    # 1,0412: narożnik skosu na końcu nogi sięga 4 % dalej niż pół grubości zawiasu.
    if not stopka_klasyczna(o):
        # Wycinek leży za końcami nóg, taktyczna na zewnątrz; w obrysie muszą się zmieścić tylko uszy.
        stopki = grub+(d['pakiet']/2+q['Szczelina'])/PIERW3
    else:
        stopki = z_plecow(.5+q['StopkaGr']+q['TPU']+(d['pakiet']/2+q['Szczelina'])/PIERW3, 1.0412)
    jezyk = z_plecow((max(g['jezyk'], d['jezyk'])/2+q['Szczelina'])/PIERW3)
    sruby = 0.
    for z in (g, d):
        r = najmniejszy_motylek(z['m'])/2+.4 if z['motylek'] else z['promien']
        nakretka = (z['koniec']+1)/PIERW3+r
        czubek = (z['koniec']+z['wystawanie']+.5)/PIERW3+z['m']/2
        sruby = max(sruby, nakretka+grub/2, czubek+grub/2)
    mufa = najmniejsza_mufa(q)/2+1
    return max((2*stopki, T('miejsce na uszy stopek') if not stopka_klasyczna(o) else T('miejsce na złożone stopki')), (2*jezyk, T('miejsce na języki nóg')),
               (2*sruby, T('miejsce na śruby i nakrętki')), (2*mufa, T('miejsce na gniazdo G 1/2')))


def najmniejsza_mufa(q):
    return GWINT_DZ+2*q['Kompensacja']+2*SCIANKA_MUFY


def dopasuj_walec(q, o, uwagi):
    g, d = zlacze(q, o, 'Gora'), zlacze(q, o, 'Dol')
    srednica, powod = potrzebna_srednica(q, g, d, o)
    ogranicz(q, 'Srednica', srednica, 1e9, uwagi, powod)
    ogranicz(q, 'Mufa', najmniejsza_mufa(q), q['Srednica']-2, uwagi, T('ścianka gniazda'))
    ogranicz(q, 'Gwint', q['Plyta'], 60, uwagi, T('nie mniej niż płyta'))
    os_ = (q['Srednica']-q['Grubosc'])/2
    for z, strona in ((g, 'Gora'), (d, 'Dol')):
        if not z['motylek']:
            continue
        r = os_-(z['koniec']+1)/PIERW3
        if strona == 'Gora':
            # Mniejszy motylek jest lepszy niż oś zawiasu odsunięta poniżej mufy.
            r = min(r, os_-math.sqrt(max(0, (q['Mufa']/2+.5)**2-poczatek_nakretki(q, g)**2)))
        ogranicz(q, klucz_pokretla(strona), najmniejszy_motylek(z['m']), 2*math.sqrt(max(0, r*r-6.25)), uwagi, T('obrót pokrętła'))


def stopka_wycinek(o):
    return o.get('KsztaltStopki', KSZTALTY_STOPKI[0]) == KSZTALTY_STOPKI[0]


def stopka_taktyczna(o):
    return o.get('KsztaltStopki') == KSZTALTY_STOPKI[2]


def stopka_klasyczna(o):
    return o.get('KsztaltStopki', KSZTALTY_STOPKI[0]) == KSZTALTY_STOPKI[1]


def typ_podeszwy(o):
    """Nowe kształty drukują się tylko na płasko, więc półokrągła podeszwa zostaje przy stopce prostokątnej."""
    return o['TypStopki'] if stopka_klasyczna(o) else 'Płaska'


def zasieg_taktycznej(q):
    """Jak daleko duża stopka sięga od osi śruby do środka statywu i na zewnątrz. Więcej na zewnątrz: szerszy rozstaw."""
    return .4*q['StopkaDl'], .6*q['StopkaDl']


def pol_szerokosci_stopki(q, w, x):
    """Połowa szerokości wycinka w odległości x od osi śruby (x rośnie na zewnątrz statywu)."""
    ro = x+w.os
    return min(q['StopkaSzer']/2, PIERW3*ro-q['Szczelina'], math.sqrt(max(0., w.R**2-ro**2)))


def wzor_nogi(o):
    return o['Wzor'] if o.get('ProfilNogi', PROFILE[0]) == PROFILE[0] and o.get('PrzebiegNogi', PRZEBIEGI[0]) == PRZEBIEGI[0] else 'Gładki'

def ma_molet(o):
    return wzor_nogi(o) in MOLETY


def dopasuj_ramke(q, o, uwagi):
    """Wzór i ramka nie mogą być szersze niż noga, bo molet zniknąłby bez śladu."""
    if not ma_molet(o):
        return
    szerokosc = min(max(q['Szerokosc'], q['Jezyk']+2, q['JezykDol']+2), .8*q['Srednica'])
    ogranicz(q, 'Podzialka', 0, szerokosc/3.6, uwagi, T('szerokość nogi'))
    ogranicz(q, 'Ramka', 0, (szerokosc-3.5*q['Podzialka'])/2, uwagi, T('miejsce na molet'))


def dopasuj_noge_i_stopke(q, o, uwagi):
    g, d = zlacze(q, o, 'Gora'), zlacze(q, o, 'Dol')
    x_g, x_d = poczatek_ramion(q, g), poczatek_ramion(q, d)
    ogranicz(q, 'Dlugosc', math.ceil(x_g+x_d+6+q['Grubosc']), 400, uwagi, T('miejsce na zawiasy'))
    if ma_molet(o):
        pas = 2*q['Ramka']+3*q['Podzialka']
        ogranicz(q, 'Dlugosc', math.ceil(2*(q['Grubosc']+LUZ_RUCHU)+pas), 400, uwagi, T('miejsce na molet'))
    ogranicz(q, 'Szerokosc', max(g['jezyk'], d['jezyk'])+2, 400, uwagi, T('nie mniej niż język'))
    os_, _, zs = polozenie_plecow(q)
    if stopka_taktyczna(o):
        # Ma być wyraźnie większa od reszty, więc sam wybór kształtu podnosi wymiary co najmniej do średnicy statywu.
        ogranicz(q, 'StopkaDl', max(2.5*q['Grubosc']+3, .8*q['Srednica']), 150, uwagi, T('stopka taktyczna'))
        ogranicz(q, 'StopkaSzer', max(d['pakiet']+6, q['Srednica']), 400, uwagi, T('stopka taktyczna'))
    elif stopka_wycinek(o):
        # Zewnętrzna krawędź leży na obrysie walca, wewnętrzna zostawia 3 mm wolnego środka.
        ogranicz(q, 'StopkaDl', q['Grubosc']+2, q['Srednica']/2-3, uwagi, T('promień statywu'))
        ogranicz(q, 'StopkaSzer', d['pakiet'], 400, uwagi, T('nie mniej niż uszy'))
    else:
        ogranicz(q, 'StopkaDl', q['Grubosc']+2, q['Dlugosc']-q['Grubosc'], uwagi, T('rozstaw zawiasów'))
    ogranicz(q, 'PioroWys', 1, q['StopkaGr']-1.5, uwagi, T('grubość płytki'))
    # W taktycznej pióro musi zmieścić się na prostym odcinku boku, między ścięciami naroży.
    ogranicz(q, 'PioroSzer', 3, (.56 if stopka_taktyczna(o) else 1)*q['StopkaDl']-4-1.2*q['PioroWys'], uwagi, T('długość stopki'))
    zlozona = 2*(PIERW3*(os_-zs-q['StopkaGr']-q['TPU'])-q['Szczelina'])
    if not stopka_klasyczna(o):
        pass
    elif d['motylek']:
        ogranicz(q, 'StopkaSzer', d['pakiet'], d['pakiet'], uwagi, T('obrót dolnego motylka'))
    else:
        ogranicz(q, 'StopkaSzer', d['pakiet'], zlozona, uwagi, T('miejsce po złożeniu'))
    ogranicz(q, 'KatStopki', -45, 90-q['Kat'], uwagi, T('stopka oprze się o nogę'))


def dopasuj_molet(q, o, uwagi):
    if not ma_molet(o):
        return
    pole = (q['Dlugosc']-q['Grubosc'])*min(q['Szerokosc'], q['Srednica'])
    na_wzor = 2 if o['Wzor'] == 'Rombowy' else 2/3
    ogranicz(q, 'Podzialka', math.sqrt(na_wzor*pole/LIMIT_MOLETU), 12, uwagi, T('za dużo wzorów'))
    ogranicz(q, 'Relief', .2, .4*q['Podzialka'], uwagi, T('wzór musi mieć wierzchołek'))


def poczatek_nakretki(q, z):
    return z['pakiet']/2+q['Podkladka']


def poczatek_ramion(q, z):
    """Odległość od osi zawiasu, w której noga może mieć pełną szerokość."""
    return max(q['Grubosc']/2, z['promien'] if z['motylek'] else 0)+LUZ_RUCHU


def dopasuj(p, o=None):
    """Zwraca poprawione wymiary i listę zmian."""
    o = {**DOMYSLNE, **(o or {})}
    if not all(math.isfinite(v) for v in p.values()):
        raise ValueError(T('Wymiary muszą być liczbami.'))
    p = {**{k: v for k, v, *_ in PARAMETRY}, **p}
    q, uwagi = dict(p), {}
    for k, (dol, gora) in ZAKRESY.items():
        ogranicz(q, k, dol, gora, uwagi)
    # Stopień luzu to wybór użytkownika, nie korekta programu, więc nie trafia do listy zmian.
    q['Kompensacja'] = p['Kompensacja'] = luz_gwintu(o.get('LuzGwintu'), q['Kompensacja'])
    if o.get('Wzmocnienie') == 'Tak':
        for k in ('Plyta', 'StopkaGr'):
            ogranicz(q, k, 6, 1e9, uwagi, T('konstrukcja wzmocniona'))
    # Wymiary zależą od siebie w obie strony (np. podziałka i długość nogi), więc powtarza do ustalenia.
    for _ in range(5):
        przed = dict(q)
        for krok in (dopasuj_sruby, dopasuj_walec, dopasuj_ramke, dopasuj_noge_i_stopke, dopasuj_molet):
            krok(q, o, uwagi)
        if q == przed:
            break
    return q, [f'{OPIS[k]}: {p[k]:g} → {q[k]:g}'+(f' ({powod})' if powod else '')
               for k, powod in uwagi.items() if abs(p[k]-q[k]) > 1e-6]


def polozenie_plecow(q):
    """Promień osi zawiasu, promień płaskich pleców nogi i odległość stopki od osi dolnej.

    Plecy w połowie promienia: trzy nogi domykają walec, a każda leży całą powierzchnią na stole.
    """
    R, a = q['Srednica']/2, q['Grubosc']/2
    os_, plecy = R-a, min(R/2, R-2*a)
    glebokosc = os_-plecy
    naroznik = min(glebokosc-a*math.sqrt(2), 0)
    return os_, plecy, math.hypot(naroznik, glebokosc)+.5


def glebokosc_osi(q, g, os_):
    """Jak nisko pod płytą leży oś górnego zawiasu.

    Mieszczą się tam: obracający się motylek oraz język, który mija dolną krawędź mufy.
    """
    a, mufa = q['Grubosc']/2, q['Mufa']/2
    pod_plyta = max(q['Gwint']-q['Plyta'], 0)
    odstep = os_-mufa-.5
    if odstep >= a*math.sqrt(2):
        mijanie = 0
    elif odstep >= a/math.sqrt(2):
        mijanie = a*math.sqrt(2)-odstep
    else:
        mijanie = math.sqrt(a*a-max(odstep, 0)**2) if odstep > 0 else a+.5
    osie = [a+LUZ_RUCHU, g['promien']+LUZ_RUCHU, pod_plyta+mijanie if pod_plyta else 0]
    if math.hypot(os_-g['promien'], poczatek_nakretki(q, g)) < mufa+.45:
        osie.append(pod_plyta+g['promien']+.5)
    return max(osie)


def wylicz(q, o):
    """Wymiary pochodne wspólne dla wszystkich części. Układ nogi: X wzdłuż, Y oś śruby, Z na zewnątrz."""
    g, d = zlacze(q, o, 'Gora'), zlacze(q, o, 'Dol')
    a, R = q['Grubosc']/2, q['Srednica']/2
    relief = q['Relief'] if ma_molet(o) else 0.
    os_, plecy, zs = polozenie_plecow(q)
    wycinek, taktyczna = stopka_wycinek(o), stopka_taktyczna(o)
    if taktyczna:
        # Po złożeniu płytka leży na zewnątrz nogi, obok górnego pokrętła, a jej łby śrub pod plecami nogi.
        zs = max(zs+1.5, g['promien']+LUZ_RUCHU if g['motylek'] else 0.)
    if (wycinek or taktyczna) and d['motylek']:
        # Motylek obraca się nad szeroką płytką, więc oś zawiasu musi leżeć wyżej niż jego promień.
        zs = max(zs, d['promien']+LUZ_RUCHU)
    l = q['Dlugosc']-2*a
    y = min(PIERW3*plecy-q['Szczelina'], math.sqrt((R-relief)**2-(plecy+.6)**2), q['Szerokosc']/2)
    return SimpleNamespace(
        g=g, d=d, a=a, R=R, os=os_, l=l, relief=relief, z_plecow=plecy-os_, y=y,
        zg=glebokosc_osi(q, g, os_), zs=zs, wycinek=wycinek, taktyczna=taktyczna,
        x0=a+LUZ_RUCHU, x1=l-a-LUZ_RUCHU, xg=poczatek_ramion(q, g), xd=l-poczatek_ramion(q, d),
        yg=min(y, g['pakiet']/2), yd=min(y, d['pakiet']/2),
        # Łuk, do którego przycinane są naroża uszu: zostawia 2,4 mm ścianki przy otworze śruby.
        r_obrysu=max([R, math.hypot(g['pakiet']/2, os_+g['otwor']/2+2.4)]
                     +([math.hypot(d['pakiet']/2, os_+d['otwor']/2+2.4)] if wycinek else [])))


def opis_statywu(q, w):
    """Najważniejsze wymiary i lista zakupów w jednym zdaniu na element."""
    kat = math.radians(q['Kat'])
    wysokosc = q['Plyta']+w.zg+w.l*math.cos(kat)+w.zs+q['StopkaGr']+q['TPU']
    zlozony = q['Plyta']+w.zg+w.l+(w.zs+q['StopkaGr']+q['TPU'] if w.wycinek else max(q['StopkaDl']/2, w.a))
    r_zlozony = w.r_obrysu
    if w.taktyczna:
        # Stopki odchylone na zewnątrz nóg: obrys wyznaczają naroża ich podeszew.
        zlozony = q['Plyta']+w.zg+w.l+zasieg_taktycznej(q)[0]
        r_zlozony = math.hypot(w.os+w.zs+q['StopkaGr']+q['TPU'], q['StopkaSzer']/2)
    return [T("Wysokość {0:.0f} mm, rozstaw stopek na okręgu Ø{1:.0f} mm").format(wysokosc, 2*(w.os+w.l*math.sin(kat))),
            T("Po złożeniu Ø{0:.0f} × {1:.0f} mm").format(2*r_zlozony, zlozony),
            T("Śruby 3 × M{0}×{1:g} na górze i 3 × M{2}×{3:g} na dole").format(w.g["m"], w.g["dlugosc"], w.d["m"], w.d["dlugosc"])]


# Gotowe zestawy nastaw. Okno wpisuje je w pola, a dalej każdy wymiar można zmienić ręcznie.
WARIANTY = {
    'Mini – do anteny': ({k: v for k, v, *_ in PARAMETRY if k not in ('Stol', 'StolDl', 'OdstepDruku', 'KatNawisu')},
                         {'Wzor': 'Rombowy', 'NakretkaGora': 'Motylek', 'NakretkaDol': 'Motylek', 'BudowaNogi': KONSTRUKCJE[0],
                          'MoletPodstawy': 'Nie', 'MoletStopek': 'Nie', 'Wzmocnienie': 'Nie', 'Bieznik': 'Rowki poprzeczne',
                          'KsztaltStopki': KSZTALTY_STOPKI[0], **{'Kolor'+k: v for k, v in KOLORY_DOMYSLNE.items()}}),
    'Heavy duty – cały moletowany': (dict(Srednica=80., Plyta=6., Mufa=32., Gwint=18., Dlugosc=90., Grubosc=14., Jezyk=14., Ucho=6.,
                              JezykDol=14., UchoDol=6., SrubaGora=4., DlugoscGora=35., SrubaDol=4., DlugoscDol=35.,
                              StopkaDl=30., StopkaGr=6., TPU=5., PioroSzer=12., PioroWys=3., MotylekSzer=26., Kat=60.,
                              Podzialka=3., Relief=.8),
                         {'Wzor': 'Rombowy', 'NakretkaGora': 'Moletowany', 'NakretkaDol': 'Moletowany',
                          'MoletPodstawy': 'Tak', 'MoletStopek': 'Tak', 'Wzmocnienie': 'Tak',
                          'BudowaNogi': KONSTRUKCJE[0], 'KsztaltStopki': KSZTALTY_STOPKI[0]}),
    'Mech': (dict(Srednica=64., Plyta=5., Dlugosc=75., Grubosc=12., Jezyk=12., Ucho=5., JezykDol=12., UchoDol=5.,
                  SrubaGora=4., DlugoscGora=30., SrubaDol=4., DlugoscDol=30., StopkaDl=26., StopkaGr=6., TPU=4.,
                  PioroSzer=10., PioroWys=3., MotylekSzer=22., Kat=55.),
             {'Wzor': WZOR_MECH, 'NakretkaGora': 'Trójramienny', 'NakretkaDol': 'Trójramienny',
              'BudowaNogi': KONSTRUKCJE[0], 'KsztaltStopki': KSZTALTY_STOPKI[0],
              'KolorPodstawa': 'Szary', 'KolorNogi': 'Żółty', 'KolorStopki': 'Szary', 'KolorPodeszwy': 'Czarny',
              'KolorPokretlaGora': 'Czarny', 'KolorPokretlaDol': 'Czarny'}),
    'Taktyczny': (dict(Srednica=64., Plyta=5., Dlugosc=80., Grubosc=12., Jezyk=12., Ucho=5., JezykDol=12., UchoDol=5.,
                       SrubaGora=4., DlugoscGora=30., SrubaDol=4., DlugoscDol=30., StopkaSzer=74., StopkaDl=58.,
                       StopkaGr=6., TPU=5., PioroSzer=14., PioroWys=3., MotylekSzer=22., Kat=55.),
                  {'Wzor': WZOR_MECH, 'NakretkaGora': 'Trójramienny', 'NakretkaDol': 'Trójramienny',
                   'BudowaNogi': KONSTRUKCJE[0], 'KsztaltStopki': KSZTALTY_STOPKI[2],
                   'KolorPodstawa': 'Czarny', 'KolorNogi': 'Oliwkowy', 'KolorStopki': 'Czarny', 'KolorPodeszwy': 'Czarny',
                   'KolorPokretlaGora': 'Pomarańczowy', 'KolorPokretlaDol': 'Pomarańczowy'}),
}
# Cztery odmiany na tych samych, sprawdzonych zawiasach co warianty powyżej.
WARIANTY.update({
    'Standardowy': (dict(WARIANTY['Heavy duty – cały moletowany'][0]),
                    {'Wzor': WZOR_PANEL, 'NakretkaGora': 'Moletowany', 'NakretkaDol': 'Moletowany', 'MoletPodstawy': 'Nie', 'MoletStopek': 'Nie', 'Wzmocnienie': 'Tak',
                     'BudowaNogi': KONSTRUKCJE[0], 'KsztaltStopki': KSZTALTY_STOPKI[0], 'StylPlyty': 'Kręgi'}),
    'Mech – kratownica': (dict(WARIANTY['Heavy duty – cały moletowany'][0]),
                          {'Wzor': WZOR_KRATA, 'NakretkaGora': 'Trójramienny', 'NakretkaDol': 'Trójramienny', 'MoletPodstawy': 'Nie', 'MoletStopek': 'Nie', 'Wzmocnienie': 'Tak',
                           'BudowaNogi': KONSTRUKCJE[0], 'KsztaltStopki': KSZTALTY_STOPKI[0], 'StylPlyty': 'Szprychy'}),
    'Wojskowy': (dict(Srednica=66., Plyta=6., Dlugosc=62., Grubosc=12., Jezyk=12., Ucho=5., JezykDol=12., UchoDol=5., SrubaGora=4., DlugoscGora=30., SrubaDol=4., DlugoscDol=30.,
                      StopkaDl=28., StopkaGr=6., TPU=6., PioroSzer=10., PioroWys=3., MotylekSzer=26., Kat=58., Podzialka=3.4, Relief=1.),
                 {'Wzor': 'Rombowy', 'NakretkaGora': 'Motylek', 'NakretkaDol': 'Motylek', 'MoletPodstawy': 'Nie', 'MoletStopek': 'Nie', 'Wzmocnienie': 'Tak',
                  'BudowaNogi': KONSTRUKCJE[0], 'KsztaltStopki': KSZTALTY_STOPKI[0], 'StylPlyty': 'Szprychy', 'Bieznik': 'Kolce'}),
    'Super heavy duty': (dict(WARIANTY['Heavy duty – cały moletowany'][0], Dlugosc=105., StopkaSzer=96., StopkaDl=72., StopkaGr=7., TPU=6., PioroSzer=16.),
                         {'Wzor': WZOR_KRATA, 'NakretkaGora': 'Trójramienny', 'NakretkaDol': 'Trójramienny', 'MoletPodstawy': 'Nie', 'MoletStopek': 'Nie', 'Wzmocnienie': 'Tak',
                          'BudowaNogi': KONSTRUKCJE[0], 'KsztaltStopki': KSZTALTY_STOPKI[2], 'StylPlyty': 'Szprychy', 'KieszenieStopek': 'Tak', 'Bieznik': 'Agresywny – klocki'}),
})
OPIS_WARIANTOW = {
    'Mini – do anteny': T('Mały statyw Ø50 na śruby M3×25, jak w wersji 0.9.'),
    'Heavy duty – cały moletowany': T('Ø80, zawiasy 14 mm na śrubach M4×35, pełne nogi 90 mm i stopki z płytką 6 mm. Molet na nogach, obrzeżu podstawy, krawędziach stopek i pokrętłach. Bez obliczeń nośności.'),
    'Mech': T('Ø64, śruby M4×30, nogi 75 mm z pancerzem mecha i trójramienne pokrętła. Te same zawiasy i składanie co w pozostałych.'),
    'Standardowy': T('Zawiasy jak w Heavy duty, a nogi z gładkich płyt o ściętych krawędziach. Najłatwiejszy do wydrukowania i do utrzymania w czystości.'),
    'Mech – kratownica': T('Zawiasy jak w Heavy duty, kieszenie kratownicy na nogach i szprychy na podstawie.'),
    'Wojskowy': T('Krótki i masywny: Ø66, nogi 62 mm z grubym moletem, motylki i podeszwy z kolcami.'),
    'Super heavy duty': T('Najszerszy: nogi 105 mm z kratownicą i stopki 96 × 72 mm z kieszeniami. Bez obliczeń nośności.'),
    'Taktyczny': T('Jak Mech, ale z dużymi stopkami 74 × 58 mm: pazury, żebra, gruby bieżnik. Po złożeniu stopki odchylają się na zewnątrz i wystają poza walec.'),
}


# Warianty sprzed 1.7 miały jedną średnicę pokręteł; dolne dostają tę samą.
for _wymiary, _ in WARIANTY.values():
    if 'MotylekSzer' in _wymiary and _wymiary is not WARIANTY['Mini – do anteny'][0]:
        _wymiary.setdefault('MotylekSzerDol', _wymiary['MotylekSzer'])
