# SPDX-License-Identifier: MIT
"""Dwie klasyczne obudowy mikrofonu: prosta studyjna i butelka z okrągłą głowicą. Jednostki: mm, oś mikrofonu to Z, dno na z = 0.

Studyjna: korpus, kosz i uchwyt wkładki. Uchwyt siedzi na progu w korpusie i jest zarazem łącznikiem, na który nasuwa się kosz.
Butelka: korpus z dwóch skorup, szyjka i okrągła głowica z siatkami, w której wkładka patrzy w bok.
W obu części łączą się na wcisk, bez drukowanych gwintów i śrub. Opcja „Detale” dokłada kolorowy pierścień na łączeniu korpusu.
"""
import math

import Part

from stw_bryly import V, OS_X, OS_Y, bryla, graniastoslup, obrocony, obrotowa, prostokat, walec, warstwy
from stw_mikrofony_wymiary import (DNO_KOSZA, MOCOWANIA_MIK, PIERSCIEN, PROG, SCIANKA_GLOWICY, SZYJKA_DOL, USTAWIENIA, WPUST,
                                   grubosc_dna, promien_stopy, srednica_wkladki)
from stw_gwinty import gniazdo_nakretki_foto, wytnij_gwint
from stw_pokretla import karby
from statywy_wymiary import GWINT_DZ, luz_gwintu
from stw_jezyk import T

SZYJKA_GORA, SZYJKA_WYS, CZOP, CZOP_WYS, PRZEWOD = 6.5, 16., 10., 10., 2.6
SIATKA, SCIANKA_KOSZA = 1.6, 1.6
PIERSCIEN_POL = 3.2                            # połowa wysokości ozdobnego pierścienia


def promien_lacznika(p):
    """Promień otworu, w którym siedzi łącznik: wspólny dla korpusu i kosza."""
    return p['SrednicaMik']/2-max(p['SciankaMik'], SCIANKA_KOSZA)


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
        s = s.cut(gniazdo_nakretki_foto(dno))
    return s


def wciecie_pierscienia(p):
    """Głębokość, na jaką pierścień wchodzi w ściankę; od środka podpiera ją w tym miejscu łącznik."""
    return min(1.2, p['SrednicaMik']/2-promien_lacznika(p)-1.)


def miejsce_na_pierscien(p, z):
    """Narzędzie do obu części, które stykają się na wysokości `z`: wcięcie pod pierścień i po jednym rowku z każdej strony."""
    R, g, h = p['SrednicaMik']/2, wciecie_pierscienia(p), PIERSCIEN_POL+.1
    # Skosy 45° po obu stronach, bo górna część drukuje się krawędzią na stole, a dolna krawędzią do góry.
    wciecie = obrotowa([(R-g, z-h+g), (R, z-h), (R+4, z-h), (R+4, z+h), (R, z+h), (R-g, z+h-g)])
    return [wciecie]+[rowek(R, z+znak*(h+3)) for znak in (-1, 1)]


def rowek(R, z, glebokosc=.6):
    return obrotowa([(R-glebokosc, z), (R+.2, z-glebokosc-.2), (R+.2, z+glebokosc+.2)])


def pierscien_zlacza(p, z):
    """Karbowany pierścień uwięziony między dwiema częściami korpusu. Druk: płasko, bez podpór."""
    R, g, h, luz = p['SrednicaMik']/2, wciecie_pierscienia(p), PIERSCIEN_POL, .12
    s = obrotowa([(R-g+luz, z-h+g), (R+luz, z-h), (R+.4, z-h), (R+1, z-h+.6), (R+1, z+h-.6), (R+.4, z+h), (R+luz, z+h), (R-g+luz, z+h-g)])
    return bryla(s.cut(karby(R+1, 2*h+2, round(2*math.pi*R/3.2), .7).translated(V(0, 0, z-h-1))), T('pierścień'))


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
    s = s.cut([walec(rk, R, 0, 1, max(dno, w['zc1'])+rk+2, OS_Y), *detale(p, w['szew'])])
    return bryla(s, T('dolna skorupa'))


def detale(p, z):
    return miejsce_na_pierscien(p, z) if p['DetaleMik'] == 'Tak' else []


def ramie_butelki(p, w):
    """Punkty zarysu od pełnej średnicy do szyjki: skos 45° albo łuk. Łuk leży na zewnątrz skosu, więc ścianka nigdzie nie robi się cieńsza."""
    if p['DetaleMik'] != 'Tak':
        return [(w['R'], w['zc2']), (SZYJKA_DOL, w['L'])]
    r = (w['R']-SZYJKA_DOL)/math.sqrt(2)
    return [(w['R'], w['zc2']), (SZYJKA_DOL+r, w['zc2']+r, SZYJKA_DOL, w['L'])]


def butelka_gora(p):
    """Górna skorupa z ramieniem, szyjką i czopem pod głowicę. Druk krawędzią szwu na stole."""
    w, t = wymiary_butelki(p), p['SciankaMik']
    R, ri, rl, szew, zc2 = w['R'], w['ri'], w['rl'], w['szew'], w['zc2']
    z_kanalu = zc2+R-math.sqrt(2)*t-PRZEWOD        # tu wewnętrzny stożek zwęża się do kanału przewodu
    s = obrotowa([(rl, szew), (R, szew), *ramie_butelki(p, w), (SZYJKA_GORA, w['zk']), (PRZEWOD, w['zk']),
                  (PRZEWOD, z_kanalu), (ri, zc2-.42*t), (ri, szew+WPUST+1+ri-rl), (rl, szew+WPUST+1)])
    czop = Part.makeBox(CZOP, CZOP, CZOP_WYS+1, V(-CZOP/2, -CZOP/2, w['zk']-1)).cut(walec(PRZEWOD, CZOP_WYS+3, z=w['zk']-2))
    s = s.fuse(czop)
    return bryla(s.cut(detale(p, szew)) if p['DetaleMik'] == 'Tak' else s, T('górna skorupa'))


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
    f = 1.2 if p['DetaleMik'] == 'Tak' else 0.
    pelna = obrotowa([(0, 0), (rh-f, 0), (rh, f), (rh, gl-f), (rh-f, gl), (0, gl)]) if f else walec(rh, gl)
    s = pelna.cut(walec(rw, gl, z=1.2)).cut(walec(rw+.8, SIATKA+1, z=gl-SIATKA))
    s = s.cut(otwory_siatki(rw, -1, 3))
    # Gniazdo wkładki stoi na tylnej siatce; szczelina od strony szyjki przepuszcza przewody.
    gniazdo = walec(rc+1.6, g, z=1.).cut(walec(rc, g+1, z=1.2)).cut(Part.makeBox(3, rc+3, g+1, V(-1.5, -rc-3, 1.2)))
    # Kołnierz ma głębokość głowicy, więc leży na stole razem z nią i nie potrzebuje podpór.
    yk = -(rh-2)-12
    kolnierz = warstwy(prostokat(16, gl, 2.4*f), [(0, -f), (f, 0), (12, 0)]) if f else Part.makeBox(16, gl, 12, V(-8, -gl/2, 0))
    kolnierz = obrocony(kolnierz, -90, OS_X).translated(V(0, yk, gl/2)).cut(walec(rw, gl+2, z=-1))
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
    s = s.cut([walec(rk, R, 0, -R-1, dno+rk+2, OS_Y), *detale(p, L)])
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
    # Szczeliny zaczynają się tuż za ścianką, a nie na osi: zachodzące na siebie narzędzia wydłużały cięcie kilka razy.
    otwory = [obrocony(szczelina(ri-2, R+2, sz, a, b), i*360/n) for a, b in rzedy_szczelin(p, zd, zg) for i in range(n)]
    # Czubek: wieniec otworów i jeden w środku, dla wkładki skierowanej w górę.
    m = max(6, int(2*math.pi*R*.55/5.5))
    otwory += [walec(1.5, 4, R*.55*math.cos(i*2*math.pi/m), R*.55*math.sin(i*2*math.pi/m), z1-3) for i in range(m)]
    otwory.append(walec(2., 4, z=z1-3))
    s = s.cut(Part.Compound(otwory))
    return bryla(s.cut(detale(p, L)) if p['DetaleMik'] == 'Tak' else s, T('kosz mikrofonu'))


def rzedy_szczelin(p, zd, zg):
    """Szczeliny w jednym rzędzie, a w wykończonym, dość wysokim koszu w dwóch: obręcz w połowie usztywnia pręty."""
    if p['DetaleMik'] != 'Tak' or zg-zd < 22:
        return [(zd, zg)]
    srodek = (zd+zg)/2
    return [(zd, srodek-1.5), (srodek+1.5, zg)]


def szczelina(r0, r1, sz, zd, zg):
    """Narzędzie na jedną szczelinę, wzdłuż osi X od promienia r0 do r1, z daszkiem od strony `zd`."""
    return graniastoslup([V(r0, -sz/2, zd+sz/2), V(r0, 0, zd), V(r0, sz/2, zd+sz/2), V(r0, sz/2, zg), V(r0, -sz/2, zg)], V(r1-r0, 0, 0))


def uchwyt_wkladki(p):
    """Łącznik korpusu z koszem i gniazdo wkładki w jednej części."""
    L, luz, g = p['DlugoscMik'], p['LuzMik'], p['GniazdoMik']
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
