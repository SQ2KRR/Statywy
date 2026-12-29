# SPDX-License-Identifier: MIT
"""Parametry statywu i dopasowanie wymiarów. Bez FreeCAD-a, żeby okno liczyło je na bieżąco.

Zasada: zły wymiar program przesuwa na najbliższy poprawny i mówi o tym, zamiast przerywać pracę.
"""
import math
from types import SimpleNamespace

from zlacza import LBY, NAKRETKI, dobierz, najkrotsza, najmniejsze_ucho

WERSJA = '0.8.0'
PROFILE = ['Wycinek walca (klasyczny)', 'Okrągły / owalny', 'Trójkątny zaokrąglony', 'Prostokątny zaokrąglony']
KONSTRUKCJE = ['Pełna', 'Heavy duty – pełna wzmocniona', 'Żebrowana – kompromis', 'Lekka – cienkościenna żebrowana']
PRZEBIEGI = ['Prosta', 'Zwężana ku stopce']
PARAMETRY = [
    ('Srednica', 50., 'Średnica podstawy', 'Średnica górnej płyty i złożonego statywu. Kołnierz Twojej anteny ma 47,4 mm.'),
    ('Plyta', 4.5, 'Grubość płyty', 'Grubość płyty, na której siada antena.'),
    ('Mufa', 28., 'Średnica mufy', 'Zewnętrzna średnica gniazda G 1/2 pod płytą.'),
    ('Gwint', 15., 'Głębokość gwintu', 'Długość gwintu G 1/2 razem z płytą. Gniazdo jest przelotowe, żeby przeszedł przewód.'),
    ('Kompensacja', .2, 'Luz promieniowy gwintu', 'Poprawka na druk. Zwiększ o 0,05–0,1 mm, jeśli antena wkręca się za ciężko.'),
    ('Dlugosc', 40., 'Długość nogi', 'Długość sztywnej nogi między końcami zawiasów.'),
    ('Szerokosc', 60., 'Największa szerokość nogi', 'Duża wartość daje pełny wycinek walca. Zmniejsz, żeby dostać wąskie nogi.'),
    ('ZwezenieNogi', 30., 'Zwężenie przy stopce', 'Procent zmniejszenia szerokości profilu; zawias zachowuje minimalną szerokość.'),
    ('SciankaNogi', 2.4, 'Nominalna ścianka nogi', 'Wariant lekki stosuje 75% (minimum 1,2 mm).'),
    ('ZebroNogi', 2.4, 'Nominalna grubość żeber', 'Żebra poprzeczne między kieszeniami; w lekkim wariancie 75%.'),
    ('RozstawZeber', 14., 'Rozstaw żeber', 'Orientacyjna długość kieszeni; w lekkim wariancie o 50% większa.'),
    ('Grubosc', 10., 'Grubość zawiasu', 'Wysokość języka i uszu wokół śruby.'),
    ('Jezyk', 12., 'Szerokość języka górnego', 'Szerokość nogi między uszami podstawy.'),
    ('Ucho', 5., 'Największa grubość ucha górnego', 'Program zmniejszy ucho, jeśli śruba jest krótsza.'),
    ('Luz', .25, 'Luz boczny zawiasu', 'Szczelina po każdej stronie języka.'),
    ('Podzialka', 2.5, 'Podziałka moletu', 'Odległość między wierzchołkami rombów.'),
    ('Relief', .6, 'Wysokość moletu', 'Wysokość rombów. Wierzchołki leżą na średnicy podstawy.'),
    ('Ramka', 1.5, 'Gładka ramka moletu', 'Gładki pas wokół moletu.'),
    ('Kat', 65., 'Rozstaw nóg od pionu', 'Przy tym kącie noga opiera się o zderzak w podstawie. Po zmianie wydrukuj nową podstawę.'),
    ('StopkaSzer', 21., 'Szerokość stopki', 'Wymiar stopki wzdłuż śruby.'),
    ('StopkaDl', 16., 'Długość stopki', 'Wymiar stopki w poprzek śruby.'),
    ('StopkaGr', 3., 'Grubość uchwytu stopki', 'Grubość sztywnej płytki stopki.'),
    ('TPU', 2.5, 'Grubość nakładki TPU', 'Grubość miękkiej podeszwy bez jaskółczego ogona.'),
    ('JezykDol', 8., 'Szerokość języka dolnego', 'Szerokość nogi między uszami stopki.'),
    ('UchoDol', 4., 'Największa grubość ucha dolnego', 'Program zmniejszy ucho, jeśli śruba jest krótsza.'),
    ('SrubaGora', 3., 'Śruba górna M', '3 oznacza M3, 4 oznacza M4.'),
    ('DlugoscGora', 25., 'Długość śruby górnej', 'Za krótką śrubę program zamieni na najkrótszą pasującą.'),
    ('SrubaDol', 3., 'Śruba dolna M', '3 oznacza M3, 4 oznacza M4.'),
    ('DlugoscDol', 20., 'Długość śruby dolnej', 'Za krótką śrubę program zamieni na najkrótszą pasującą.'),
    ('Podkladka', .5, 'Grubość podkładki', 'Jedna podkładka pod nakrętką lub motylkiem.'),
    ('KatStopki', 0., 'Pochylenie stopki', 'Pochylenie stopki w widoku rozłożonym. Nie zmienia części.'),
    ('LuzNakretki', .15, 'Luz gniazda nakrętki', 'Luz na stronę w gnieździe nakrętki i łba.'),
    ('MotylekSzer', 20., 'Rozpiętość motylka', 'Oś zawiasu odsuwa się od płyty tak, żeby motylek dał się obrócić.'),
    ('Szczelina', .5, 'Szczelina między nogami', 'Najmniejszy odstęp złożonych nóg.'),
    ('KatNawisu', 45., 'Kąt nawisu od pionu', 'Cel optymalizacji FDM; nie gwarantuje wydruku bez podpór.'),
    ('StolDl', 220., 'Długość pola druku', 'Długość stołu drukarki.'),
    ('OdstepDruku', 5., 'Odstęp między częściami', 'Margines od brzegu i odstęp między modelami.'),
    ('Stol', 220., 'Szerokość pola druku', 'Części w widoku „Do druku” zmieszczą się w tej szerokości.'),
]
OPIS = {k: opis for k, _, opis, _ in PARAMETRY}
OPCJE = {'Wzor': ['Rombowy', 'Skośny', 'Gładki'], 'Widok': ['Rozłożony', 'Złożony', 'Do druku'],
         'TypStopki': ['Płaska', 'Półokrągła'],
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
CZESCI = {'Podstawa': ('Podstawa', 'Konstrukcji'), 'Nogi': ('Nogi', 'Konstrukcji'),
          'Stopki': ('Uchwyty stopek', 'Konstrukcji'), 'Podeszwy': ('Podeszwy', 'Podeszew'),
          'PokretlaGora': ('Pokrętła górne', 'Pokretel'), 'PokretlaDol': ('Pokrętła dolne', 'Pokretel')}
KOLORY = {'Pomarańczowy': (.9,.35,.08), 'Jasnoszary': (.75,.79,.82), 'Czarny': (.2,.2,.2),
          'Biały': (1.,1.,1.), 'Szary': (.5,.5,.5), 'Czerwony': (.85,.12,.1),
          'Niebieski': (.1,.35,.8), 'Zielony': (.15,.65,.25), 'Żółty': (.95,.8,.1),
          'Brązowy': (.45,.25,.12), 'Fioletowy': (.55,.25,.72), 'Różowy': (.92,.44,.63),
          'Turkusowy': (.05,.7,.7), 'Beżowy': (.82,.73,.56)}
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

OPIS_OPCJI = {'Wzor': ('Wzór moletu', 'Rombowy, skośny lub gładka noga.'),
              'Widok': ('Widok', 'Rozłożony, złożony albo ułożony na stole drukarki.'),
              'TypStopki': ('Podeszwa stopki', 'Płaska na równe podłoże, półokrągła na nierówne.'),
              'LebGora': ('Łeb śruby górnej', 'Łeb chowa się w uchu. Sześciokątny nie obraca się przy dokręcaniu motylka.'),
              'LebDol': ('Łeb śruby dolnej', 'Łeb chowa się w uchu stopki.'),
              'NakretkaGora': ('Nakrętka górna', 'Motylek pozwala składać nogi bez klucza.'),
              'NakretkaDol': ('Nakrętka dolna', 'Samohamowna daje opór, a stopka sama układa się do podłoża.')}
OPIS_OPCJI.update({
    'ProfilNogi': ('Przekrój nogi', 'Klasyczny domyka walec; nowe profile mieszczą się w jego obwiedni i są gładkie.'),
    'BudowaNogi': ('Konstrukcja nogi', 'Pełna, heavy duty o szerszym pełnym trzonie, żebrowana lub lekka. Bez obliczeń MES.'),
    'PrzebiegNogi': ('Kształt wzdłuż nogi', 'Stały lub zwężający się ku stopce, z pełnymi strefami zawiasów.'),
    'MaterialKonstrukcji': ('Materiał konstrukcji', 'Podstawa, nogi i uchwyty stopek.'),
    'MaterialPokretel': ('Materiał pokręteł', 'Wszystkie drukowane pokrętła.'),
    'MaterialPodeszew': ('Materiał podeszew', 'Domyślnie elastyczny TPU.'),
    'Grupowanie': ('Rozmieszczenie', 'Każdy stół trafia do osobnego 3MF. Grupowanie według materiału (domyślnie PETG, PLA, TPU), koloru, ich pary lub wspólnego stołu.'),
})
OPIS_OPCJI['OrientacjaDruku'] = ('Orientacja FDM', 'Zalecana zachowuje kierunek warstw; wyszukiwanie testuje również inne położenia ortogonalne tylko w trybach FDM.')
OPIS_OPCJI['PodgladNawisow'] = ('Podgląd nawisów', 'Czerwone powierzchnie tylko w osobnym modelu produkcyjnym i tylko dla trybów FDM.')
OPIS_OPCJI['Priorytet'] = ('Priorytet konstrukcji', 'Klasyczna: bez dodatkowej analizy; pozostałe: miejscowe poprawki i diagnostyka.')
for k, (opis, grupa) in CZESCI.items():
    OPIS_OPCJI['Tryb'+k] = ('Tryb – '+opis, 'Niezależna optymalizacja geometryczna tej części.')
    if k != 'Podeszwy':
        OPIS_OPCJI['Material'+k] = ('Materiał – '+opis, 'Osobny materiał lub dziedziczenie z grupy.')
    OPIS_OPCJI['Kolor'+k] = ('Kolor – '+opis, 'Kolor modelu i obiektu 3MF.')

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

# Stopka ma się układać sama, więc na dole domyślnie nakrętka, której nie trzeba dokręcać co rozłożenie.
DOMYSLNE = {**{k: v[0] for k, v in OPCJE.items()}, 'NakretkaDol': 'Samohamowna', 'MaterialPokretel': 'PLA', 'MaterialPodeszew': 'TPU', **{'Kolor'+k:v for k,v in KOLORY_DOMYSLNE.items()}}

LUZ_RUCHU = 1.          # odstęp części, które obracają się obok siebie
DNO_MOTYLKA = 2.
GWINT_DZ, GWINT_SKOK = 20.955, 25.4/14   # G 1/2 według ISO 228-1
SCIANKA_MUFY = 2.4
LIMIT_MOLETU = 1200     # powyżej tej liczby FreeCAD liczy nogę dłużej niż kilkanaście sekund
PIERW3 = math.sqrt(3)

ZAKRESY = {'ZwezenieNogi': (0,60), 'SciankaNogi': (1.2,8), 'ZebroNogi': (1.2,8), 'RozstawZeber': (5,45), 'Srednica': (30, 200), 'Plyta': (3, 20), 'Gwint': (8, 60), 'Kompensacja': (0, .6), 'Dlugosc': (20, 400),
           'Szerokosc': (6, 400), 'Grubosc': (8, 30), 'Jezyk': (6, 40), 'Ucho': (3, 15), 'Luz': (.1, 1),
           'Podzialka': (1.2, 12), 'Ramka': (0, 10), 'Kat': (15, 80), 'StopkaDl': (10, 60), 'StopkaGr': (3, 12),
           'TPU': (2, 10), 'JezykDol': (6, 40), 'UchoDol': (3, 15), 'DlugoscGora': (10, 100), 'DlugoscDol': (10, 100),
           'Podkladka': (0, 2), 'LuzNakretki': (0, .6), 'Szczelina': (.3, 5), 'Stol': (100, 1000), 'StolDl': (100, 1000), 'OdstepDruku': (2, 20), 'KatNawisu': (30, 60)}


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


def promien_nakretki(q, m, rodzaj):
    """Promień koła, które zatacza nakrętka lub motylek."""
    klucz = NAKRETKI[m][1]
    if rodzaj in POKRETLA:
        return math.hypot(q['MotylekSzer']/2, 2.5)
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
    dno = DNO_MOTYLKA if motylek else 0.
    z = dobierz(m, q['Dlugosc'+strona]-dno, **dane)
    z.update(rodzaj=o['Nakretka'+strona], motylek=motylek, leb=o['Leb'+strona], leb_szer=LBY[o['Leb'+strona]][m][0], leb_wys=dane['leb'],
             dlugosc=q['Dlugosc'+strona], wys=z['nak']+dno, promien=promien_nakretki(q, m, o['Nakretka'+strona]))
    z['koniec'] = z['pakiet']/2+q['Podkladka']+z['wys']
    return z


def dopasuj_sruby(q, o, uwagi):
    for strona in ('Gora', 'Dol'):
        k = 'Sruba'+strona
        m = 4 if q[k] >= 3.5 else 3
        ogranicz(q, k, m, m, uwagi)
        ogranicz(q, 'Ucho'+('Dol' if strona == 'Dol' else ''), najmniejsze_ucho(m), 1e9, uwagi, f'wytrzymałość przy M{m}')
        m, dane = dane_zlacza(q, o, strona)
        dno = DNO_MOTYLKA if o['Nakretka'+strona] in POKRETLA else 0.
        szer_lba = LBY[o['Leb'+strona]][m][0]*(2/PIERW3 if o['Leb'+strona] == 'Sześciokątny' else 1)
        ogranicz(q, 'Grubosc', math.ceil(szer_lba+2*q['LuzNakretki']+2.4), 1e9, uwagi, f'miejsce na łeb M{m}')
        ogranicz(q, 'Dlugosc'+strona, najkrotsza(m, dno=dno, **dane), 1e9, uwagi, 'za krótka')


def potrzebna_srednica(q, g, d):
    """Najmniejsza średnica, przy której złożone nogi, stopki i śruby mijają się wzajemnie."""
    grub = q['Grubosc']
    def z_plecow(rb, zapas=1.):
        return max(2*rb, rb+grub*zapas)
    # 1,0412: narożnik skosu na końcu nogi sięga 4 % dalej niż pół grubości zawiasu.
    stopki = z_plecow(.5+q['StopkaGr']+q['TPU']+(d['pakiet']/2+q['Szczelina'])/PIERW3, 1.0412)
    jezyk = z_plecow((max(g['jezyk'], d['jezyk'])/2+q['Szczelina'])/PIERW3)
    sruby = 0.
    for z in (g, d):
        r = najmniejszy_motylek(z['m'])/2+.4 if z['motylek'] else z['promien']
        nakretka = (z['koniec']+1)/PIERW3+r
        czubek = (z['koniec']+z['wystawanie']+.5)/PIERW3+z['m']/2
        sruby = max(sruby, nakretka+grub/2, czubek+grub/2)
    mufa = najmniejsza_mufa(q)/2+1
    return max((2*stopki, 'miejsce na złożone stopki'), (2*jezyk, 'miejsce na języki nóg'),
               (2*sruby, 'miejsce na śruby i nakrętki'), (2*mufa, 'miejsce na gniazdo G 1/2'))


def najmniejsza_mufa(q):
    return GWINT_DZ+2*q['Kompensacja']+2*SCIANKA_MUFY


def dopasuj_walec(q, o, uwagi):
    g, d = zlacze(q, o, 'Gora'), zlacze(q, o, 'Dol')
    srednica, powod = potrzebna_srednica(q, g, d)
    ogranicz(q, 'Srednica', srednica, 1e9, uwagi, powod)
    ogranicz(q, 'Mufa', najmniejsza_mufa(q), q['Srednica']-2, uwagi, 'ścianka gniazda')
    ogranicz(q, 'Gwint', q['Plyta'], 60, uwagi, 'nie mniej niż płyta')
    motylki = [z for z in (g, d) if z['motylek']]
    if not motylki:
        return
    os_ = (q['Srednica']-q['Grubosc'])/2
    r = min(os_-(z['koniec']+1)/PIERW3 for z in motylki)
    if g['motylek']:
        # Mniejszy motylek jest lepszy niż oś zawiasu odsunięta poniżej mufy.
        r = min(r, os_-math.sqrt(max(0, (q['Mufa']/2+.5)**2-poczatek_nakretki(q, g)**2)))
    ogranicz(q, 'MotylekSzer', max(najmniejszy_motylek(z['m']) for z in motylki),
             2*math.sqrt(max(0, r*r-6.25)), uwagi, 'obrót motylka')


def wzor_nogi(o):
    return o['Wzor'] if o.get('ProfilNogi', PROFILE[0]) == PROFILE[0] and o.get('PrzebiegNogi', PRZEBIEGI[0]) == PRZEBIEGI[0] else 'Gładki'

def dopasuj_ramke(q, o, uwagi):
    """Wzór i ramka nie mogą być szersze niż noga, bo molet zniknąłby bez śladu."""
    if wzor_nogi(o) == 'Gładki':
        return
    szerokosc = min(max(q['Szerokosc'], q['Jezyk']+2, q['JezykDol']+2), .8*q['Srednica'])
    ogranicz(q, 'Podzialka', 0, szerokosc/3.6, uwagi, 'szerokość nogi')
    ogranicz(q, 'Ramka', 0, (szerokosc-3.5*q['Podzialka'])/2, uwagi, 'miejsce na molet')


def dopasuj_noge_i_stopke(q, o, uwagi):
    g, d = zlacze(q, o, 'Gora'), zlacze(q, o, 'Dol')
    x_g, x_d = poczatek_ramion(q, g), poczatek_ramion(q, d)
    ogranicz(q, 'Dlugosc', math.ceil(x_g+x_d+6+q['Grubosc']), 400, uwagi, 'miejsce na zawiasy')
    if wzor_nogi(o) != 'Gładki':
        pas = 2*q['Ramka']+3*q['Podzialka']
        ogranicz(q, 'Dlugosc', math.ceil(2*(q['Grubosc']+LUZ_RUCHU)+pas), 400, uwagi, 'miejsce na molet')
    ogranicz(q, 'Szerokosc', max(g['jezyk'], d['jezyk'])+2, 400, uwagi, 'nie mniej niż język')
    ogranicz(q, 'StopkaDl', q['Grubosc']+2, q['Dlugosc']-q['Grubosc'], uwagi, 'rozstaw zawiasów')
    os_, _, zs = polozenie_plecow(q)
    zlozona = 2*(PIERW3*(os_-zs-q['StopkaGr']-q['TPU'])-q['Szczelina'])
    if d['motylek']:
        ogranicz(q, 'StopkaSzer', d['pakiet'], d['pakiet'], uwagi, 'obrót dolnego motylka')
    else:
        ogranicz(q, 'StopkaSzer', d['pakiet'], zlozona, uwagi, 'miejsce po złożeniu')
    ogranicz(q, 'KatStopki', -45, 90-q['Kat'], uwagi, 'stopka oprze się o nogę')


def dopasuj_molet(q, o, uwagi):
    if wzor_nogi(o) == 'Gładki':
        return
    pole = (q['Dlugosc']-q['Grubosc'])*min(q['Szerokosc'], q['Srednica'])
    na_wzor = 2 if o['Wzor'] == 'Rombowy' else 2/3
    ogranicz(q, 'Podzialka', math.sqrt(na_wzor*pole/LIMIT_MOLETU), 12, uwagi, 'za dużo wzorów')
    ogranicz(q, 'Relief', .2, .4*q['Podzialka'], uwagi, 'wzór musi mieć wierzchołek')


def poczatek_nakretki(q, z):
    return z['pakiet']/2+q['Podkladka']


def poczatek_ramion(q, z):
    """Odległość od osi zawiasu, w której noga może mieć pełną szerokość."""
    return max(q['Grubosc']/2, z['promien'] if z['motylek'] else 0)+LUZ_RUCHU


def dopasuj(p, o=None):
    """Zwraca poprawione wymiary i listę zmian."""
    o = {**DOMYSLNE, **(o or {})}
    if not all(math.isfinite(v) for v in p.values()):
        raise ValueError('Wymiary muszą być liczbami.')
    p = {**{k: v for k, v, *_ in PARAMETRY}, **p}
    q, uwagi = dict(p), {}
    for k, (dol, gora) in ZAKRESY.items():
        ogranicz(q, k, dol, gora, uwagi)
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
    relief = q['Relief'] if wzor_nogi(o) != 'Gładki' else 0.
    os_, plecy, zs = polozenie_plecow(q)
    l = q['Dlugosc']-2*a
    y = min(PIERW3*plecy-q['Szczelina'], math.sqrt((R-relief)**2-(plecy+.6)**2), q['Szerokosc']/2)
    return SimpleNamespace(
        g=g, d=d, a=a, R=R, os=os_, l=l, relief=relief, z_plecow=plecy-os_, y=y,
        zg=glebokosc_osi(q, g, os_), zs=zs,
        x0=a+LUZ_RUCHU, x1=l-a-LUZ_RUCHU, xg=poczatek_ramion(q, g), xd=l-poczatek_ramion(q, d),
        yg=min(y, g['pakiet']/2), yd=min(y, d['pakiet']/2),
        r_obrysu=max(R, math.hypot(g['pakiet']/2, os_+g['otwor']/2+2.4)))


def opis_statywu(q, w):
    """Najważniejsze wymiary i lista zakupów w jednym zdaniu na element."""
    kat = math.radians(q['Kat'])
    wysokosc = q['Plyta']+w.zg+w.l*math.cos(kat)+w.zs+q['StopkaGr']+q['TPU']
    zlozony = q['Plyta']+w.zg+w.l+max(q['StopkaDl']/2, w.a)
    return [f'Wysokość {wysokosc:.0f} mm, rozstaw stopek na okręgu Ø{2*(w.os+w.l*math.sin(kat)):.0f} mm',
            f'Po złożeniu Ø{2*w.r_obrysu:.0f} × {zlozony:.0f} mm',
            f'Śruby 3 × M{w.g["m"]}×{w.g["dlugosc"]:g} na górze i 3 × M{w.d["m"]}×{w.d["dlugosc"]:g} na dole']
