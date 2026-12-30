# SPDX-License-Identifier: MIT
"""Obudowa mikrofonu na gotową wkładkę. Jednostki: mm. Oś Z to oś mikrofonu, dno leży na z = 0.

Styl studyjny: korpus, kosz i uchwyt wkładki. Uchwyt siedzi na progu w korpusie i jest zarazem
łącznikiem, na który nasuwa się kosz.
Styl butelka: korpus z dwóch skorup, szyjka i okrągła głowica z siatkami, w której wkładka patrzy w bok.
W obu części łączą się na wcisk, bez drukowanych gwintów i śrub.
"""
import math
from dataclasses import replace
from functools import lru_cache

import FreeCAD as App
import Part

from stw_geometria_stara import bryla
from stw_produkcja import Czesc, stoly_czesci
from statywy import wytnij_gwint, obrocony, GWINT_DZ
from statywy_wymiary import MATERIALY, OPCJE, SCIANKA_MUFY, LUZY_GWINTU, OPIS_LUZU_GWINTU, luz_gwintu
from stw_jezyk import T

V = App.Vector
OS_X, OS_Y, OS_Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

WKLADKI = {'Elektret 9,7 mm': 9.7, 'Elektret 6 mm': 6., 'Wkładka 14 mm': 14., 'Wkładka 16 mm': 16.,
           'Wkładka 25 mm': 25., 'Własna średnica': None}
STYLE_MIK = ['Studyjny – prosty', 'Butelka z okrągłą głowicą']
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
             'MaterialMik': MATERIALY, 'MaterialUchwytuMik': MATERIALY, 'GrupowanieMik': OPCJE['Grupowanie']}
ETYKIETY_MIK = {'StylMik': T('Styl obudowy'), 'RodzajWkladkiMik': T('Wkładka'), 'UstawienieMik': T('Ustawienie wkładki'), 'MocowanieMik': T('Mocowanie'), 'LuzGwintuMik': T('Luz gwintu'),
                'MaterialMik': T('Materiał obudowy'), 'MaterialUchwytuMik': T('Materiał uchwytu wkładki'),
                'GrupowanieMik': T('Grupowanie druku')}
PODPOWIEDZI_MIK = {
    **{k: v[4] for k, v in PARAMETRY_MIK.items()},
    'StylMik': T('Studyjny: prosta rura z ażurowym koszem. Butelka: obły korpus z dwóch skorup, szyjka i okrągła głowica z siatkami po obu stronach.'),
    'RodzajWkladkiMik': T('Typowa średnica gotowej wkładki. Elektret 9,7 mm jest najtańszy i wystarcza do rozmów.'),
    'UstawienieMik': T('Z boku: mikrofon stoi pionowo na statywie i mówi się do jego boku. Z góry: mówi się w czubek kosza. W butelce wkładka zawsze patrzy w bok.'),
    'MocowanieMik': T('G 1/2 łączy się ze statywem metalowym nyplem, 1/4-20 pasuje do statywów foto, płaskie dno stoi samo.'),
    'LuzGwintuMik': OPIS_LUZU_GWINTU,
    'MaterialMik': T('Materiał korpusu i kosza.'),
    'MaterialUchwytuMik': T('Materiał uchwytu wkładki, a w butelce łącznika skorup. TPU tłumi stuki przenoszone przez biurko; sztywny materiał wymaga luzu pasowania.'),
    'GrupowanieMik': T('Jak rozdzielić części na stoły i pliki 3MF.'),
}
DOMYSLNE_MIK = {**{k: v[0] for k, v in PARAMETRY_MIK.items()}, **{k: v[0] for k, v in OPCJE_MIK.items()},
                'MaterialUchwytuMik': 'TPU'}
KORPUS, KOSZ, UCHWYT, WKLADKA = (.20, .22, .25), (.75, .79, .82), (.9, .35, .08), (.65, .67, .69)
JASNY, ZLOTY = (.93, .90, .82), (.85, .65, .2)
SZYJKA_DOL, SZYJKA_GORA, SZYJKA_WYS, CZOP, CZOP_WYS, PRZEWOD = 9., 6.5, 16., 10., 10., 2.6
SCIANKA_GLOWICY, SIATKA = 2.4, 1.6

PROG = .8          # wysokość pierścieniowego progu w korpusie, na którym siada łącznik
WPUST = 6.         # na tyle łącznik wchodzi w korpus i w kosz
PIERSCIEN = 2.     # ścianka łącznika
DNO_KOSZA = 1.6
SCIANKA_KOSZA = 1.6


def srednica_wkladki(p):
    return WKLADKI[p['RodzajWkladkiMik']] or p['WkladkaMik']


def sprawdz_mikrofon(p):
    """Zwraca poprawione wymiary i listę zmian, tak jak okno statywu: bez przerywania pracy."""
    p = {**DOMYSLNE_MIK, **p}
    uwagi = []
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

    def podnies(k, minimum, powod):
        minimum = math.ceil(minimum*10-1e-6)/10
        if p[k] < minimum:
            uwagi.append(f'{PARAMETRY_MIK[k][3]}: {p[k]:g} → {minimum:g} ({powod})')
            p[k] = minimum

    rc = srednica_wkladki(p)/2+p['LuzMik']
    # Wkładka z 4 mm ścianką gniazda musi przejść przez środek łącznika.
    podnies('SrednicaMik', 2*(rc+4+PIERSCIEN+p['LuzMik']+p['SciankaMik']), T('miejsce na wkładkę'))
    if p['MocowanieMik'] == MOCOWANIA_MIK[0]:
        podnies('SrednicaMik', GWINT_DZ+.4+2*SCIANKA_MUFY+2, T('ścianka przy gwincie G 1/2'))
    if p['StylMik'] == STYLE_MIK[1]:
        R = p['SrednicaMik']/2
        podnies('KoszMik', 2*(rc+1.6+3+SCIANKA_GLOWICY), T('wkładka w głowicy'))
        podnies('DlugoscMik', 4+(R-promien_stopy(p))+(R-SZYJKA_DOL)+2*(WPUST+2*PROG+4)+grubosc_dna(p)*.5, T('miejsce na łącznik skorup'))
    elif p['UstawienieMik'] == USTAWIENIA[0]:
        podnies('KoszMik', 2*(rc+WPUST/2+DNO_KOSZA+2), T('wkładka w środku kosza'))
    return p, uwagi


def obrotowa(punkty):
    """Bryła obrotowa wokół osi Z z listy punktów (promień, wysokość)."""
    pts = [V(r, 0, z) for r, z in punkty]
    return Part.Face(Part.makePolygon(pts+[pts[0]])).revolve(V(), OS_Z, 360)


def walec(r, h, x=0., y=0., z=0., os=OS_Z):
    return Part.makeCylinder(r, h, V(x, y, z), os)


def grubosc_dna(p):
    return {MOCOWANIA_MIK[0]: 14., MOCOWANIA_MIK[1]: 10., MOCOWANIA_MIK[2]: 3.}[p['MocowanieMik']]


def promien_lacznika(p):
    """Promień otworu, w którym siedzi łącznik: wspólny dla korpusu i kosza."""
    return p['SrednicaMik']/2-max(p['SciankaMik'], SCIANKA_KOSZA)


def promien_stopy(p):
    """Promień płaskiej stopy butelki: mieści gwint G 1/2 ze ścianką, ale nie jest szerszy niż korpus."""
    return min(p['SrednicaMik']/2, max(GWINT_DZ/2+.2+SCIANKA_MUFY+2, .62*p['SrednicaMik']/2))


def mocowanie_w_dnie(s, p, dokladny):
    """Gwint G 1/2 albo gniazdo nakrętki 1/4-20 w dnie; wspólne dla obu stylów."""
    dno, typ = grubosc_dna(p), p['MocowanieMik']
    luz = luz_gwintu(p['LuzGwintuMik'], p['GwintMik'])
    if typ == MOCOWANIA_MIK[0]:
        if dokladny:
            # Narzędzie jest długie; bez ograniczenia przewierciłoby cały mikrofon.
            s = wytnij_gwint(s, luz, 0, dno, walec(GWINT_DZ/2+2, dno+.01))
        else:
            s = s.cut(walec(GWINT_DZ/2+luz, dno+1, z=-.5))
    elif typ == MOCOWANIA_MIK[1]:
        r = 11.45/math.sqrt(3)
        gniazdo = Part.Face(Part.makePolygon([V(r*math.cos(i*math.pi/3), r*math.sin(i*math.pi/3), dno-5.8) for i in range(7)]))
        s = s.cut(gniazdo.extrude(V(0, 0, 6))).cut(walec(3.4, dno+1, z=-.5))
    return s


def prog_lacznika(ri, rl, z):
    """Punkty profilu od krawędzi skorupy w dół: gniazdo łącznika, próg ze skosami 45° i powrót do ścianki."""
    return [(rl, z), (rl, z-WPUST), (rl-PROG, z-WPUST-PROG), (rl-PROG, z-WPUST-PROG-1), (ri, z-WPUST-PROG-1-(ri-rl+PROG))]


def wymiary_butelki(p):
    R, L, t = p['SrednicaMik']/2, p['DlugoscMik'], p['SciankaMik']
    rb = promien_stopy(p)
    zc1, zc2 = 4+R-rb, L-(R-SZYJKA_DOL)          # początek i koniec walcowej części korpusu
    szew = round((max(zc1, grubosc_dna(p))+zc2)/2)
    rh = p['KoszMik']/2
    gl = max(16., p['GniazdoMik']+8)             # głębokość głowicy
    z_kolnierza = L+SZYJKA_WYS
    return dict(R=R, L=L, t=t, rb=rb, zc1=zc1, zc2=zc2, szew=szew, rh=rh, gl=gl, zk=z_kolnierza,
                zg=z_kolnierza+12+rh-2, ri=R-t, rl=promien_lacznika(p))


def butelka_dol(p, dokladny):
    """Dolna skorupa: płaska stopa, skos 45° do pełnej średnicy i walec do szwu. Druk stopą na stole."""
    w, dno, t = wymiary_butelki(p), grubosc_dna(p), p['SciankaMik']
    R, rb, ri = w['R'], w['rb'], w['ri']
    # Wnętrze biegnie równolegle do skosu, o grubość ścianki w głąb.
    r0 = max(2., min(ri, rb+max(0., dno-4)-math.sqrt(2)*t))
    srodek = [(ri, dno)] if r0 >= ri-1e-6 else [(ri, max(dno+ri-r0, w['zc1']+.42*t)), (r0, dno)]
    s = obrotowa([(0, 0), (rb-1, 0), (rb, 1), (rb, 4), (R, w['zc1']), (R, w['szew'])]
                 + prog_lacznika(ri, w['rl'], w['szew'])+srodek+[(0, dno)])
    s = mocowanie_w_dnie(s, p, dokladny)
    rk = p['KabelMik']/2
    # Przewód wychodzi z tyłu (głowica patrzy w stronę −Y).
    s = s.cut(walec(rk, R, 0, 1, max(dno, w['zc1'])+rk+2, OS_Y))
    return bryla(s, T('dolna skorupa'))


def butelka_gora(p):
    """Górna skorupa z ramieniem 45°, szyjką i czopem pod głowicę. Druk krawędzią szwu na stole."""
    w, t = wymiary_butelki(p), p['SciankaMik']
    R, L, ri, rl, szew, zc2 = w['R'], w['L'], w['ri'], w['rl'], w['szew'], w['zc2']
    z_kanalu = zc2+R-math.sqrt(2)*t-PRZEWOD        # tu wewnętrzny stożek zwęża się do kanału przewodu
    s = obrotowa([(rl, szew), (R, szew), (R, zc2), (SZYJKA_DOL, L), (SZYJKA_GORA, w['zk']), (PRZEWOD, w['zk']),
                  (PRZEWOD, z_kanalu), (ri, zc2-.42*t), (ri, szew+WPUST+1+ri-rl), (rl, szew+WPUST+1)])
    czop = Part.makeBox(CZOP, CZOP, CZOP_WYS+1, V(-CZOP/2, -CZOP/2, w['zk']-1)).cut(walec(PRZEWOD, CZOP_WYS+3, z=w['zk']-2))
    return bryla(s.fuse(czop), T('górna skorupa'))


def lacznik(p):
    w, luz = wymiary_butelki(p), p['LuzMik']
    rz = w['rl']-luz
    return bryla(walec(rz, 2*WPUST, z=w['szew']-WPUST).cut(walec(rz-PIERSCIEN, 2*WPUST+2, z=w['szew']-WPUST-1)), T('łącznik skorup'))


def otwory_siatki(r, z, wys):
    """Otwory Ø2,4 w siatce sześciokątnej, w kole o promieniu r."""
    krok, wynik = 3.6, []
    n = int(r/krok)+2
    for i in range(-n, n+1):
        for j in range(-n, n+1):
            x, y = krok*(i+j/2), krok*j*math.sqrt(3)/2
            if math.hypot(x, y) <= r-1.2:
                wynik.append(walec(1.2, wys, x, y, z))
    return Part.Compound(wynik)


def ustaw_glowice(s, w):
    """Z układu druku (oś głowicy = Z, tył na stole, szyjka w stronę −Y) na miejsce na mikrofonie."""
    t = obrocony(s, 90, OS_X)
    t.translate(V(0, w['gl']/2, w['zg']))
    return t


def glowica(p):
    """Okrągła głowica z tylną siatką, gniazdem wkładki i kołnierzem na czop szyjki. Druk tyłem na stole."""
    w, luz, g = wymiary_butelki(p), p['LuzMik'], p['GniazdoMik']
    rh, gl = w['rh'], w['gl']
    rw, rc = rh-SCIANKA_GLOWICY, srednica_wkladki(p)/2+luz
    s = walec(rh, gl).cut(walec(rw, gl, z=1.2)).cut(walec(rw+.8, SIATKA+1, z=gl-SIATKA))
    s = s.cut(otwory_siatki(rw, -1, 3))
    # Gniazdo wkładki stoi na tylnej siatce; szczelina od strony szyjki przepuszcza przewody.
    gniazdo = walec(rc+1.6, g, z=1.).cut(walec(rc, g+1, z=1.2)).cut(Part.makeBox(3, rc+3, g+1, V(-1.5, -rc-3, 1.2)))
    # Kołnierz ma głębokość głowicy, więc leży na stole razem z nią i nie potrzebuje podpór.
    yk = -(rh-2)-12
    kolnierz = Part.makeBox(16, 12, gl, V(-8, yk, 0)).cut(walec(rw, gl+2, z=-1))
    bok = CZOP/2+luz
    kolnierz = kolnierz.cut(Part.makeBox(2*bok, CZOP_WYS+.5, 2*bok, V(-bok, yk, gl/2-bok)))
    s = s.fuse([gniazdo, kolnierz]).cut(walec(PRZEWOD, 14, 0, yk+CZOP_WYS, gl/2, OS_Y))
    s = s.cut(walec(rw+.8, SIATKA+1, z=gl-SIATKA))   # wytoczenie na siatkę także w kołnierzu
    return ustaw_glowice(bryla(s, T('głowica')), w)


def siatka_przednia(p):
    w = wymiary_butelki(p)
    r = w['rh']-SCIANKA_GLOWICY+.8-p['LuzMik']
    s = walec(r, SIATKA, z=w['gl']-SIATKA).cut(otwory_siatki(r-1, w['gl']-SIATKA-1, SIATKA+2))
    return ustaw_glowice(bryla(s, T('siatka przednia')), w)


def korpus(p, dokladny):
    """Rura z dnem. Druk: dnem na stole, bez podpór; próg pod łącznik ma skosy 45° z obu stron."""
    R, L, t, dno = p['SrednicaMik']/2, p['DlugoscMik'], p['SciankaMik'], grubosc_dna(p)
    ri, rl = R-t, promien_lacznika(p)
    s = obrotowa([(0, 0), (R-1, 0), (R, 1), (R, L), (rl, L), (rl, L-WPUST), (rl-PROG, L-WPUST-PROG),
                  (rl-PROG, L-WPUST-PROG-1), (ri, L-WPUST-PROG-1-(ri-rl+PROG)), (ri, dno), (0, dno)])
    s = mocowanie_w_dnie(s, p, dokladny)
    # Przewód wychodzi z tyłu, nad dnem, żeby nie kolidował z mocowaniem.
    rk = p['KabelMik']/2
    s = s.cut(walec(rk, R, 0, -R-1, dno+rk+2, OS_Y))
    return bryla(s, T('korpus mikrofonu'))


def kosz(p):
    """Ażurowa głowica. Druk: do góry dnem; szczeliny kończą się daszkiem, więc nie potrzebują podpór."""
    R, L, H, sz = p['SrednicaMik']/2, p['DlugoscMik'], p['KoszMik'], p['SzczelinaMik']
    ri, z0, z1 = R-SCIANKA_KOSZA, L, L+H
    # Przy krawędzi kosz ma ten sam otwór co korpus, żeby łącznik siedział w obu jednakowo ciasno.
    rl = promien_lacznika(p)
    s = obrotowa([(R, z0), (R, z1-2), (R-2, z1), (0, z1), (0, z1-DNO_KOSZA), (ri-1.2, z1-DNO_KOSZA), (ri, z1-DNO_KOSZA-1.2),
                  (ri, z0+WPUST+1+ri-rl), (rl, z0+WPUST+1), (rl, z0)])
    # Szczeliny zaczynają się nad łącznikiem; daszek 45° jest od strony krawędzi, która w druku leży najwyżej.
    zd, zg = z0+WPUST+2.5+ri-rl, z1-DNO_KOSZA-3.5
    n = max(6, int(2*math.pi*R/(sz+2.6)))
    wzor = Part.Face(Part.makePolygon([V(0, -sz/2, zd+sz/2), V(0, 0, zd), V(0, sz/2, zd+sz/2), V(0, sz/2, zg), V(0, -sz/2, zg),
                                       V(0, -sz/2, zd+sz/2)])).extrude(V(R+2, 0, 0))
    otwory = [obrocony(wzor, i*360/n) for i in range(n)]
    # Czubek: wieniec otworów i jeden w środku, dla wkładki skierowanej w górę.
    m = max(6, int(2*math.pi*R*.55/5.5))
    otwory += [walec(1.5, 4, R*.55*math.cos(i*2*math.pi/m), R*.55*math.sin(i*2*math.pi/m), z1-3) for i in range(m)]
    otwory.append(walec(2., 4, z=z1-3))
    return bryla(s.cut(Part.Compound(otwory)), T('kosz mikrofonu'))


def uchwyt_wkladki(p):
    """Łącznik korpusu z koszem i gniazdo wkładki w jednej części."""
    R, L, t, luz, g = p['SrednicaMik']/2, p['DlugoscMik'], p['SciankaMik'], p['LuzMik'], p['GniazdoMik']
    rc = srednica_wkladki(p)/2+luz
    rz = promien_lacznika(p)-luz
    rw = rz-PIERSCIEN+.5                   # wypełnienie zachodzi 0,5 mm w ściankę łącznika zamiast się z nią stykać
    z0, z1 = L-WPUST, L+WPUST
    s = walec(rz, z1-z0, z=z0).cut(walec(rz-PIERSCIEN, z1-z0+2, z=z0-1))
    if p['UstawienieMik'] == USTAWIENIA[0]:
        # Słupek z otwartym od góry gniazdem: wkładkę wciska się z góry, a łuk powyżej połowy ją trzyma.
        zc = L+p['KoszMik']/2
        belka = Part.makeBox(2*rz-1, g, z1-z0, V(-rz+.5, -g/2, z0)).common(walec(rw, z1-z0, z=z0))
        slupek = Part.makeBox(2*rc+8, g, zc+.714*rc-z0, V(-rc-4, -g/2, z0))
        s = s.fuse([belka, slupek]).cut(walec(rc, g+2, 0, -g/2-1, zc, OS_Y))
        s = s.cut(Part.makeBox(1.4*rc, g+2, rc+1, V(-.7*rc, -g/2-1, zc)))
    else:
        # Tarcza u góry łącznika z gniazdem w środku i czterema oknami na dźwięk i przewody.
        tarcza = walec(rw, g, z=z1-g).cut(walec(rc, g+2, z=z1-g-1))
        wewn, zewn = rc+2.5, rz-PIERSCIEN-.6
        ro, rs = (zewn-wewn)/2, (zewn+wewn)/2
        if ro >= 1.5:
            tarcza = tarcza.cut(Part.Compound([walec(ro, g+2, rs*math.cos(a), rs*math.sin(a), z1-g-1)
                                               for a in (math.pi/4, 3*math.pi/4, 5*math.pi/4, 7*math.pi/4)]))
        s = s.fuse(tarcza)
    return bryla(s, T('uchwyt wkładki'))


@lru_cache(maxsize=8)
def _generuj(dane, dokladny):
    p = dict(dane)
    if p['StylMik'] == STYLE_MIK[1]:
        w, g = wymiary_butelki(p), p['GniazdoMik']
        czesci = [Czesc('Korpus_dolny', p['MaterialMik'], butelka_dol(p, dokladny), JASNY),
                  Czesc('Korpus_gorny', p['MaterialMik'], butelka_gora(p), JASNY),
                  Czesc('Lacznik', p['MaterialUchwytuMik'], lacznik(p), ZLOTY),
                  Czesc('Glowica', p['MaterialMik'], glowica(p), ZLOTY),
                  Czesc('Siatka', p['MaterialMik'], siatka_przednia(p), ZLOTY)]
        wkladka = Part.makeCylinder(srednica_wkladki(p)/2, g, V(0, 0, 1.2))
        return czesci, ustaw_glowice(wkladka, w)
    czesci = [Czesc('Korpus', p['MaterialMik'], korpus(p, dokladny), KORPUS),
              Czesc('Kosz', p['MaterialMik'], kosz(p), KOSZ),
              Czesc('Uchwyt_wkladki', p['MaterialUchwytuMik'], uchwyt_wkladki(p), UCHWYT)]
    # Wkładka tylko do podglądu.
    d, g = srednica_wkladki(p), p['GniazdoMik']
    if p['UstawienieMik'] == USTAWIENIA[0]:
        wkladka = walec(d/2, g, 0, -g/2, p['DlugoscMik']+p['KoszMik']/2, OS_Y)
    else:
        wkladka = walec(d/2, g, z=p['DlugoscMik']+WPUST-g)
    return czesci, wkladka


def generuj_mikrofon(p, dokladny=True):
    p, uwagi = sprawdz_mikrofon(p)
    czesci, wkladka = _generuj(tuple(p.items()), bool(dokladny))
    return czesci, wkladka, uwagi


def plan_mikrofonu(p, dokladny=True):
    """Korpus dnem na stole, kosz do góry dnem, uchwyt stroną bez nawisów."""
    p, _ = sprawdz_mikrofon(p)
    elementy = []
    for c in generuj_mikrofon(p, dokladny)[0]:
        s = c.bryla
        if c.nazwa == 'Kosz' or (c.nazwa == 'Uchwyt_wkladki' and p['UstawienieMik'] == USTAWIENIA[1]):
            s = obrocony(s, 180, OS_X)
        elif c.nazwa in ('Glowica', 'Siatka'):
            s = obrocony(s, -90, OS_X)   # z powrotem osią do góry, tyłem na stół
        elementy.append(replace(c, bryla=s))
    return stoly_czesci({'Stol': p['StolMik'], 'StolDl': p['StolDlMik'], 'OdstepDruku': 5.},
                        {'Grupowanie': p['GrupowanieMik']}, elementy)


def opis_mikrofonu(p):
    p, uwagi = sprawdz_mikrofon(p)
    d = srednica_wkladki(p)
    mocowanie = {MOCOWANIA_MIK[0]: T('Do statywu: metalowy nypel dwustronny G 1/2.'),
                 MOCOWANIA_MIK[1]: T('Do statywu foto: nakrętka 1/4-20 wkładana od środka w dno.'),
                 MOCOWANIA_MIK[2]: T('Stoi na płaskim dnie.')}[p['MocowanieMik']]
    butelka = p['StylMik'] == STYLE_MIK[1]
    wysokosc = wymiary_butelki(p)['zg']+p['KoszMik']/2 if butelka else p['DlugoscMik']+p['KoszMik']
    wiersze = [T("Mikrofon Ø{0:g} × {1:.0f} mm na wkładkę Ø{2:g} mm.").format(p['SrednicaMik'], wysokosc, d),
               mocowanie,
               (T('Skorupy korpusu łączy pierścień na wcisk, głowica wchodzi kołnierzem na kwadratowy czop szyjki, siatka przednia w wytoczenie głowicy. '
                'Przewód biegnie przez szyjkę; wkładkę owiń paskiem taśmy piankowej, żeby siedziała ciasno.')) if butelka else
               T('Części łączą się na wcisk: uchwyt wkładki na próg w korpusie, na niego kosz.'),
               T('Plastik nie ekranuje: użyj przewodu ekranowanego, a przy przydźwięku wyklej korpus taśmą miedzianą połączoną z masą.'),
               T('Do kosza włóż krążek gąbki lub cienkiej tkaniny jako osłonę przed podmuchem.')]
    return wiersze+([T('Program dopasował: ')+', '.join(uwagi)] if uwagi else [])


def uzupelnij_wlasciwosci(obj, grupa, parametry, opcje, domyslne, etykiety, podpowiedzi, calkowite=()):
    """Dodaje dokumentowi ze starszej wersji brakujące właściwości z wartościami domyślnymi, nie ruszając istniejących."""
    for k, (wartosc, _, _, opis, podpowiedz) in parametry.items():
        if not hasattr(obj, k):
            obj.addProperty('App::PropertyInteger' if k in calkowite else 'App::PropertyLength', k, grupa, f'{opis}. {podpowiedz}')
            setattr(obj, k, int(wartosc) if k in calkowite else wartosc)
    for k, lista in opcje.items():
        stara = str(getattr(obj, k)) if hasattr(obj, k) else domyslne[k]
        if not hasattr(obj, k):
            obj.addProperty('App::PropertyEnumeration', k, grupa, f'{etykiety[k]}. {podpowiedzi[k]}')
        setattr(obj, k, lista)
        setattr(obj, k, stara if stara in lista else domyslne[k])


class ModelMikrofonu:
    def __init__(self, obj):
        obj.Proxy = self
        for k, (wartosc, _, _, opis, podpowiedz) in PARAMETRY_MIK.items():
            obj.addProperty('App::PropertyLength', k, T('Mikrofon'), f'{opis}. {podpowiedz}')
            setattr(obj, k, wartosc)
        for k, opcje in OPCJE_MIK.items():
            obj.addProperty('App::PropertyEnumeration', k, T('Mikrofon'), f'{ETYKIETY_MIK[k]}. {PODPOWIEDZI_MIK[k]}')
            setattr(obj, k, opcje)
            setattr(obj, k, DOMYSLNE_MIK[k])
        obj.addProperty('App::PropertyString', 'Stan', 'Diagnostyka', T('Wymiary, mocowanie i uwagi montażowe'))
        obj.setEditorMode('Stan', 1)

    def onDocumentRestored(self, obj):
        uzupelnij_wlasciwosci(obj, T('Mikrofon'), PARAMETRY_MIK, OPCJE_MIK, DOMYSLNE_MIK, ETYKIETY_MIK, PODPOWIEDZI_MIK)

    def execute(self, obj):
        p = odczytaj_mikrofon(obj)
        czesci, _, _ = generuj_mikrofon(p, True)
        obj.Shape = Part.Compound([c.bryla for c in czesci])
        if App.GuiUp:
            obj.ViewObject.DiffuseColor = [c.kolor for c in czesci for _ in c.bryla.Faces]
        obj.Stan = ' '.join(opis_mikrofonu(p))

    def dumps(self):
        return None

    def loads(self, state):
        pass


def odczytaj_mikrofon(obj):
    return {**{k: float(getattr(obj, k).Value) for k in PARAMETRY_MIK},
            **{k: str(getattr(obj, k)) for k in OPCJE_MIK}}


def ustaw_mikrofon(obj, p):
    for k, v in sprawdz_mikrofon(p)[0].items():
        setattr(obj, k, v)
