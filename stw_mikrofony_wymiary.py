# SPDX-License-Identifier: MIT
"""Nastawy obudów mikrofonu i dopasowanie wymiarów. Bez FreeCAD-a.

Zasada jak w statywie: zły wymiar program przesuwa na najbliższy poprawny i mówi o tym, zamiast przerywać pracę.
"""
import math

from stw_kolory import KOLORY
from statywy_wymiary import GWINT_DZ, LUZY_GWINTU, MATERIALY, OPCJE, OPIS_LUZU_GWINTU, SCIANKA_MUFY
from stw_jezyk import T

WKLADKI = {'Elektret 9,7 mm': 9.7, 'Elektret 6 mm': 6., 'Wkładka 14 mm': 14., 'Wkładka 16 mm': 16.,
           'Wkładka 25 mm': 25., 'Własna średnica': None}
STUDYJNY, BUTELKA = STYLE_MIK = ['Studyjny – prosty', 'Butelka z okrągłą głowicą']
USTAWIENIA = ['Z boku – mikrofon stoi pionowo', 'Z góry – mikrofon celuje w usta']
MOCOWANIA_MIK = ['G 1/2 – łącznik metalowy', '1/4-20 – nakrętka metalowa', 'Bez – płaskie dno']
# Klucz: (wartość, najmniej, najwięcej, opis, podpowiedź)
PARAMETRY_MIK = {
    'SrednicaMik': (46., 30., 90., T('Średnica obudowy'), T('Zewnętrzna średnica korpusu i kosza.')),
    'DlugoscMik': (110., 40., 220., T('Długość korpusu'), T('Część pod koszem albo pod szyjką butelki. W środku mieści się przewód i mała płytka.')),
    'KoszMik': (45., 25., 100., T('Wysokość kosza / średnica głowicy'), T('Studyjny: wysokość ażurowego kosza. Butelka: średnica okrągłej głowicy. Program powiększy ją, jeśli wkładka się nie zmieści.')),
    'SciankaMik': (2.4, 1.6, 4., T('Grubość ścianki'), T('Ścianka korpusu. Kosz ma zawsze 1,6 mm.')),
    'WkladkaMik': (9.7, 4., 40., T('Średnica własnej wkładki'), T('Używana tylko przy wyborze „Własna średnica”. Zmierz wkładkę suwmiarką.')),
    'GniazdoMik': (6., 3., 15., T('Głębokość gniazda wkładki'), T('Jak długi odcinek wkładki obejmuje uchwyt.')),
    'KabelMik': (6., 3., 12., T('Otwór na przewód'), T('Średnica otworu z tyłu korpusu, tuż nad dnem.')),
    'SzczelinaMik': (2.2, 1.2, 4., T('Szerokość szczelin kosza'), T('Węższe szczeliny lepiej chronią wkładkę, szersze mniej tłumią dźwięk.')),
    'GwintMik': (.2, 0., .6, T('Luz promieniowy gwintu'), T('Działa przy wyborze „Własny” w polu „Luz gwintu”. Dotyczy gwintu G 1/2 w dnie.')),
    'LuzMik': (.15, 0., .5, T('Luz pasowania'), T('Luz na stronę między uchwytem a korpusem i koszem. Dla uchwytu z TPU ustaw 0.')),
    'StolMik': (220., 100., 500., T('Szerokość stołu'), T('Szerokość pola druku do rozmieszczenia części.')),
    'StolDlMik': (220., 100., 500., T('Długość stołu'), T('Długość pola druku do rozmieszczenia części.')),
}
OPCJE_MIK = {'StylMik': STYLE_MIK, 'RodzajWkladkiMik': list(WKLADKI), 'UstawienieMik': USTAWIENIA, 'MocowanieMik': MOCOWANIA_MIK, 'LuzGwintuMik': list(LUZY_GWINTU),
             'DetaleMik': ['Nie', 'Tak'], 'KolorKorpusuMik': list(KOLORY), 'KolorDetaliMik': list(KOLORY), 'KolorPierscieniaMik': list(KOLORY), 'KolorUchwytuMik': list(KOLORY),
             'MaterialMik': MATERIALY, 'MaterialUchwytuMik': MATERIALY, 'GrupowanieMik': OPCJE['Grupowanie']}
ETYKIETY_MIK = {'StylMik': T('Styl obudowy'), 'RodzajWkladkiMik': T('Wkładka'), 'UstawienieMik': T('Ustawienie wkładki'), 'MocowanieMik': T('Mocowanie'), 'LuzGwintuMik': T('Luz gwintu'),
                'DetaleMik': T('Kolorowy pierścień i rowki'), 'KolorKorpusuMik': T('Kolor korpusu'), 'KolorDetaliMik': T('Kolor kosza i siatki'), 'KolorPierscieniaMik': T('Kolor pierścienia'),
                'KolorUchwytuMik': T('Kolor uchwytu wkładki'), 'MaterialMik': T('Materiał obudowy'), 'MaterialUchwytuMik': T('Materiał uchwytu wkładki'),
                'GrupowanieMik': T('Grupowanie druku')}
PODPOWIEDZI_MIK = {
    **{k: v[4] for k, v in PARAMETRY_MIK.items()},
    'StylMik': T('Studyjny: prosta rura z ażurowym koszem. Butelka: obły korpus z dwóch skorup, szyjka i okrągła głowica z siatkami po obu stronach.'),
    'RodzajWkladkiMik': T('Typowa średnica gotowej wkładki. Elektret 9,7 mm jest najtańszy i wystarcza do rozmów.'),
    'UstawienieMik': T('Z boku: mikrofon stoi pionowo na statywie i mówi się do jego boku. Z góry: mówi się w czubek kosza. W butelce wkładka zawsze patrzy w bok.'),
    'MocowanieMik': T('G 1/2 łączy się ze statywem drukowaną przejściówką albo metalowym nyplem, 1/4-20 pasuje do statywów foto, płaskie dno stoi samo.'),
    'LuzGwintuMik': OPIS_LUZU_GWINTU,
    'DetaleMik': T('Karbowany pierścień w miejscu, gdzie części korpusu się stykają, rowki obok niego i łagodniejsze krawędzie. Pierścień nakłada się przy składaniu i nie trzeba go kleić.'),
    'KolorKorpusuMik': T('Korpus, a w butelce obie jego skorupy.'),
    'KolorPierscieniaMik': T('Pierścień na łączeniu korpusu. Widać go po włączeniu „Kolorowy pierścień i rowki”.'),
    'KolorDetaliMik': T('Kosz albo głowica z siatką.'),
    'KolorUchwytuMik': T('Część w środku, widać ją przez siatkę.'),
    'MaterialMik': T('Materiał korpusu i kosza.'),
    'MaterialUchwytuMik': T('Materiał uchwytu wkładki, a w butelce łącznika skorup. TPU tłumi stuki przenoszone przez biurko; sztywny materiał wymaga luzu pasowania.'),
    'GrupowanieMik': T('Jak rozdzielić części na stoły i pliki 3MF. „Według materiału i koloru” daje osobny plik na każdy filament.'),
}
DOMYSLNE_MIK = {**{k: v[0] for k, v in PARAMETRY_MIK.items()}, **{k: v[0] for k, v in OPCJE_MIK.items()},
                'MaterialUchwytuMik': 'TPU', 'KolorKorpusuMik': 'Grafitowy', 'KolorDetaliMik': 'Jasnoszary',
                'KolorPierscieniaMik': 'Pomarańczowy', 'KolorUchwytuMik': 'Pomarańczowy'}
# Rola w zestawie kolorów → pole; ta sama mapa jest w każdym rodzaju projektu.
KOLORY_ROL_MIK = {'korpus': ('KolorKorpusuMik',), 'ruchome': ('KolorDetaliMik',), 'akcent': ('KolorPierscieniaMik',), 'guma': ('KolorUchwytuMik',)}

SZYJKA_DOL, WPUST = 9., 6.                     # butelka: promień szyjki u dołu; na tyle łącznik wchodzi w korpus i w kosz
SCIANKA_GLOWICY, PROG = 2.4, .8                # butelka: ścianka głowicy; próg w korpusie, na którym siada łącznik
PIERSCIEN, DNO_KOSZA = 2., 1.6                 # ścianka łącznika i dno kosza


def srednica_wkladki(p):
    return WKLADKI[p['RodzajWkladkiMik']] or p['WkladkaMik']


def grubosc_dna(p):
    return {MOCOWANIA_MIK[0]: 14., MOCOWANIA_MIK[1]: 10., MOCOWANIA_MIK[2]: 3.}[p['MocowanieMik']]


def promien_stopy(p):
    """Promień płaskiej stopy butelki: mieści gwint G 1/2 ze ścianką, ale nie jest szerszy niż korpus."""
    return min(p['SrednicaMik']/2, max(GWINT_DZ/2+.2+SCIANKA_MUFY+2, .62*p['SrednicaMik']/2))


def _w_zakresie(p, uwagi):
    for k, (_, dol, gora, opis, _) in PARAMETRY_MIK.items():
        if not math.isfinite(p[k]):
            raise ValueError(T("{0}: wpisz liczbę.").format(opis))
        nowa = min(gora, max(dol, p[k]))
        if nowa != p[k]:
            uwagi.append(f'{opis}: {p[k]:g} → {nowa:g}')
            p[k] = nowa
    for k, v in OPCJE_MIK.items():
        if p[k] not in v:
            raise ValueError(T('Nieznana opcja: ')+k)


def najmniejsze_wymiary(p):
    """[(pole, najmniejsza wartość, powód)] zależnie od stylu, wkładki i mocowania."""
    d = srednica_wkladki(p)
    rc = d/2+p['LuzMik']
    wynik = []
    if p['MocowanieMik'] == MOCOWANIA_MIK[0]:
        wynik.append(('SrednicaMik', GWINT_DZ+.4+2*SCIANKA_MUFY+2, T('ścianka przy gwincie G 1/2')))
    # Wkładka z 4 mm ścianką gniazda musi przejść przez środek łącznika.
    wynik.insert(0, ('SrednicaMik', 2*(rc+4+PIERSCIEN+p['LuzMik']+p['SciankaMik']), T('miejsce na wkładkę')))
    if p['StylMik'] == BUTELKA:
        R = max(p['SrednicaMik'], *(m for k, m, _ in wynik if k == 'SrednicaMik'))/2
        wynik.append(('KoszMik', 2*(rc+1.6+3+SCIANKA_GLOWICY), T('wkładka w głowicy')))
        wynik.append(('DlugoscMik', 4+(R-promien_stopy({**p, 'SrednicaMik': 2*R}))+(R-SZYJKA_DOL)+2*(WPUST+2*PROG+4)+grubosc_dna(p)*.5, T('miejsce na łącznik skorup')))
    elif p['UstawienieMik'] == USTAWIENIA[0]:
        wynik.append(('KoszMik', 2*(rc+WPUST/2+DNO_KOSZA+2), T('wkładka w środku kosza')))
    return wynik


def sprawdz_mikrofon(p):
    """Zwraca poprawione nastawy i listę zmian."""
    p, uwagi = {**DOMYSLNE_MIK, **p}, []
    _w_zakresie(p, uwagi)
    for k, minimum, powod in najmniejsze_wymiary(p):
        minimum = math.ceil(minimum*10-1e-6)/10
        if p[k] < minimum:
            uwagi.append(f'{PARAMETRY_MIK[k][3]}: {p[k]:g} → {minimum:g} ({powod})')
            p[k] = minimum
    return p, uwagi
